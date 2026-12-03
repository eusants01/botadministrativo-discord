"""Aplica mudanças pontuais no backend existente. Não recria tabelas nem apaga dados.
Execute na raiz do repositório: python aplicar_backend_royal.py
"""
from pathlib import Path
import ast
import shutil
from datetime import datetime

BASE = Path(__file__).resolve().parent
MARKER = '# ROYAL_STUDIO_WEB_V2'


def replace_once(text, before, after, label):
    if text.count(before) != 1:
        raise ValueError(f'Trecho inesperado: {label}. Nenhum backend será alterado.')
    return text.replace(before, after, 1)


def function_body(text, name, new_body):
    lines = text.splitlines(keepends=True)
    matches = [x for x in ast.walk(ast.parse(text)) if isinstance(x, ast.AsyncFunctionDef) and x.name == name]
    if len(matches) != 1:
        raise ValueError(f'Função {name} não encontrada de forma única.')
    node = matches[0]
    indent = ' ' * (node.col_offset + 4)
    start = node.body[0].lineno - 1
    end = node.end_lineno
    lines[start:end] = [indent + line + '\n' for line in new_body.splitlines()]
    return ''.join(lines)


def patch_features(text):
    if MARKER in text:
        return text
    # Freeze XP awards from messages and site actions, preserving all historical tables.
    text = function_body(text, 'award_message', '"""XP web desativado. Os registros históricos permanecem no banco."""\nreturn None')
    text = function_body(text, 'add_xp', 'return False  # XP web desativado')
    text = replace_once(text, '        earned=await badges(p,m.id,m.roles)\n', '', 'consulta de insígnias do perfil')
    text = replace_once(text, "        o['badges']=earned; o['stats']=await stats(p,m.id);o['followers']=counts['followers'];o['visits']=counts['visits']", "        o.pop('badge_slots',None); o.pop('badge_a',None); o.pop('badge_b',None)\n        o['followers']=counts['followers'];o['visits']=counts['visits']", 'payload público')
    text = replace_once(text, "        socials=d.get('socials',{});slots=d.get('badge_slots',[])", "        socials=d.get('socials',{});slots=profile_fields(old).get('badge_slots',[]) or []", 'manter seleção histórica de insígnias')
    start = text.index('        if not isinstance(slots,list) or len(slots)>3')
    end = text.index("        if not isinstance(d.get('is_public',True),bool)",start)
    text = text[:start] + text[end:]
    text = replace_once(text, '        activity=await p.fetch("SELECT created_at::date day,COUNT(*)::int total FROM royal_xp WHERE created_at>now()-interval \'14 days\' GROUP BY day ORDER BY day")', '        activity=[]  # XP web desativado', 'atividade de XP no painel')
    # Remove old endpoints, including mutations, without deleting any data.
    targets={'rankings','badges_catalog','create_badge','grant_badge','easter'}
    paths={'/api/kingdom/ranking','/api/kingdom/badges','/api/kingdom/admin/badge','/api/kingdom/admin/award','/api/kingdom/easter-egg'}
    lines=text.splitlines(keepends=True); found=set(); ranges=[]
    for node in ast.walk(ast.parse(text)):
        if not isinstance(node,ast.AsyncFunctionDef):continue
        for deco in node.decorator_list:
            if isinstance(deco,ast.Call) and deco.args and isinstance(deco.args[0],ast.Constant) and deco.args[0].value in paths:
                found.add(deco.args[0].value);ranges.append((min([node.lineno]+[d.lineno for d in node.decorator_list])-1,node.end_lineno));break
    if found!=paths:raise ValueError(f'Rotas web antigas diferentes do esperado: {paths-found}')
    for a,b in sorted(ranges,reverse=True):del lines[a:b]
    return ''.join(lines).rstrip()+'\n\n'+MARKER+'\n'


def patch_panel(text):
    if MARKER in text:return text
    # Avoid directory exposing a private or suspended profile. On fresh DB, initialize before query.
    text = replace_once(text, "        ids = list({int(m['id']) for m in members + influencers})", "        from royal_features import initialize as royal_initialize\n        await royal_initialize(pool)\n        ids = list({int(m['id']) for m in members + influencers})", 'inicialização dos perfis')
    text = replace_once(text, 'WHERE user_id=ANY($1::bigint[])\',ids)', "WHERE user_id=ANY($1::bigint[]) AND is_public=TRUE AND suspended=FALSE',ids)", 'privacidade dos perfis no diretório')
    # The home template has a new title; rich links still use the original profile handler.
    text = replace_once(text, "'<title>Família Royal | Um legado real</title>'", "'<title>Família ROYAL · Christmas Studio</title>'", 'título de compartilhamento')
    text = replace_once(text, 'content="Família Royal · Mais que uma família. Um legado real."', 'content="Família ROYAL · Christmas Studio"', 'título OpenGraph')
    text = replace_once(text, 'content="Honra · União · Lealdade · Fundada em 28.01.2026, com raízes no E.B do ALPHA."', 'content="Uma família, muitas histórias. Conheça a Royal neste Natal."', 'descrição OpenGraph')
    text = replace_once(text, 'content="/assets/royal_portal_banner.png"', 'content="/assets/royal-christmas/familia.webp"', 'imagem OpenGraph')
    text = replace_once(text, "else '/assets/royal_portal_banner.png'", "else '/assets/royal-christmas/familia.webp'", 'imagem padrão dos perfis')
    # Disable site's legacy badge catalog, not the Discord cog.
    # insignias is synchronous and called only by the portal; use its exact AST range.
    tree=ast.parse(text);matches=[n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='insignias']
    if len(matches)!=1:raise ValueError('Função insignias do portal não encontrada.')
    n=matches[0];lines=text.splitlines(keepends=True);lines[n.body[0].lineno-1:n.end_lineno]=['    return []  # Catálogo web desativado\n'];text=''.join(lines)
    return text.rstrip()+'\n\n'+MARKER+'\n'


def main():
    files={BASE/'royal_features.py':patch_features,BASE/'painel.py':patch_panel}
    results={}
    for path,fn in files.items():
        original=path.read_text(encoding='utf-8');patched=fn(original)
        compile(patched,str(path),'exec');results[path]=(original,patched)
    changed=[p for p,(a,b) in results.items() if a!=b]
    if not changed:
        print('Backend já atualizado.');return
    # Backup outside the Git repository; do not accidentally commit copies.
    backup=BASE.parent/('royal-backup-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'));backup.mkdir()
    for path in changed:shutil.copy2(path,backup/path.name)
    try:
        for path in changed:path.write_text(results[path][1],encoding='utf-8')
    except Exception:
        for path in changed:shutil.copy2(backup/path.name,path)
        raise
    print('Backend atualizado. Backup:',backup)
    print('Arquivos alterados:',', '.join(p.name for p in changed))

if __name__=='__main__':
    try:main()
    except (OSError,ValueError,SyntaxError) as exc:raise SystemExit('Atualização interrompida: '+str(exc))

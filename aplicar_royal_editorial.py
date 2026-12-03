"""Run in the root of the CURRENT Royal Noel repository. Safe, repeatable, no Git writes."""
from pathlib import Path
import re
import ast
import shutil
from datetime import datetime

ROOT=Path(__file__).resolve().parent
VERSION='2026.12.03-editorial.1'
HTML=ROOT/'royal_site.html'
FUN=ROOT/'assets/royal-noel-fun.js'
CSS=ROOT/'assets/royal-noel.css'
MAIN=ROOT/'main.py'
PANEL=ROOT/'painel.py'


def exact_replace(s,old,new,label):
    if old not in s:raise ValueError(f'Trecho não encontrado: {label}. Nenhuma alteração aplicada.')
    return s.replace(old,new,1)


def patch_html(s):
    if 'id="card-form"' not in s or 'id="card-canvas"' not in s or 'royal-noel-fun.js' not in s:
        raise ValueError('O HTML não corresponde ao portal Noel atual. Use o repositório atualizado, não o ZIP de outubro.')
    s=re.sub(r'&amp;family=Pixelify\+Sans:[^&"\s]+','',s)
    s=re.sub(r'&family=Pixelify\+Sans:[^&"\s]+','',s)
    # Keep the existing form IDs, replace the pixel option with the Bruna model.
    if 'value="pixel"' in s:
        s,n=re.subn(r'<label\b[^>]*>\s*<input\b[^>]*\bname="tpl"[^>]*\bvalue="pixel"[^>]*>\s*<span\b[^>]*></span>\s*Pixel\s*</label>',
            '<label class="tpl"><input name="tpl" type="radio" value="bruna"/><span class="tpl-swatch sw-bruna"></span>Bruna</label>',s,count=1,flags=re.I)
        if n!=1:raise ValueError('Modelo Pixel não encontrado no formato esperado.')
    for old,new in [('Crie um cartão e baixe.','Personalize e envie pelo Discord.'),('Crie e baixe o seu','Envie para alguém especial'),('Monte, baixe e poste no Discord.','Escreva e entregue pelo Correio Royal.'),('Escolha um modelo, escreva a mensagem e baixe em PNG.','Crie e envie seu cartão pelo Correio Royal.'),('Tudo funciona direto no navegador, sem precisar de login.','Explore as atrações. Entre com Discord para enviar cartinhas.'),('Escolha um modelo, escreva sua mensagem e baixe a imagem para postar no Discord ou mandar para alguém especial.','Escolha um modelo, escreva sua mensagem e envie pelo Correio Royal — ou baixe em PNG.')]:s=s.replace(old,new)
    marker='<!-- ROYAL-EDITORIAL-ASSETS -->'
    if marker not in s:
        tags=f'''{marker}\n<link rel="stylesheet" href="/assets/royal-editorial.css?v={VERSION}">\n<script defer src="/assets/royal-editorial.js?v={VERSION}"></script>\n<script defer src="/assets/royal-mail.js?v={VERSION}"></script>\n'''
        s=exact_replace(s,'</head>',tags+'</head>','head')
    # Cache bust the edited legacy assets (they stay in use, their features preserved).
    s=re.sub(r'(/assets/royal-noel(?:-fun)?\.(?:js|css))\?v=[^"\']+',lambda m:m.group(1)+'?v='+VERSION,s)
    return s


def patch_fun(s):
    if 'function drawCard()' not in s or 'function renderPixels()' not in s:raise ValueError('royal-noel-fun.js incompatível.')
    if 'ROYAL_EDITORIAL_VECTOR' in s:return s
    # renderPixels is called by the existing router and resize handlers; retain its contract.
    s,n=re.subn(r'function renderPixels\(\)\{.*?\n\}', 'function renderPixels(){/* ROYAL_EDITORIAL_VECTOR — artwork now supplied by royal-editorial.js */}',s,count=1,flags=re.S)
    if n!=1:raise ValueError('Função renderPixels incompatível.')
    # drawGrid was used by the old mascot in the game and the card. Draw a smooth mascot instead.
    vector='''function drawGrid(ctx,rows,x,y,s){
      const w=16*s,h=16*s;ctx.save();ctx.translate(x,y);ctx.scale(w/96,h/96);
      ctx.fillStyle='#fff3e5';ctx.strokeStyle='#614952';ctx.lineWidth=3;
      ctx.beginPath();ctx.ellipse(48,65,29,24,0,0,Math.PI*2);ctx.fill();ctx.stroke();
      ctx.beginPath();ctx.arc(48,33,23,0,Math.PI*2);ctx.fill();ctx.stroke();
      ctx.fillStyle='#ad4057';ctx.beginPath();ctx.roundRect(23,45,50,12,6);ctx.fill();
      ctx.beginPath();ctx.roundRect(60,52,12,22,5);ctx.fill();
      ctx.fillStyle='#ad4057';ctx.beginPath();ctx.moveTo(22,28);ctx.quadraticCurveTo(30,-1,62,9);ctx.lineTo(72,28);ctx.closePath();ctx.fill();
      ctx.fillStyle='#fff3e5';ctx.beginPath();ctx.roundRect(22,24,51,9,4);ctx.fill();
      ctx.beginPath();ctx.arc(65,11,8,0,Math.PI*2);ctx.fill();ctx.fillStyle='#263333';
      for(const ex of [40,56]){ctx.beginPath();ctx.arc(ex,36,2.8,0,Math.PI*2);ctx.fill()}
      ctx.strokeStyle='#263333';ctx.lineWidth=2;ctx.beginPath();ctx.arc(48,40,7,0,Math.PI);ctx.stroke();ctx.restore();
    }'''
    s,n=re.subn(r'(?m)^function drawGrid\(ctx,rows,x,y,s\)\{[^\n]*\}',lambda _:vector,s,count=1)
    if n!=1:raise ValueError('Função drawGrid incompatível.')
    s,n=re.subn(r'(?m)^\s*if\(tpl===\'pixel\'\)\{[^\n]*\}\s*\n','\n',s,count=1)
    if n!=1:raise ValueError('Renderizador do modelo Pixel incompatível.')
    s=s.replace('Pixelify Sans','Nunito').replace("tpl==='royal'||tpl==='pixel'","tpl==='royal'").replace("sticker==='floquinho'&&tpl!=='pixel'","sticker==='floquinho'")
    s=exact_replace(s,"if(tpl==='foto')photo=await loadImg('/assets/royal-christmas/familia.webp');","if(tpl==='foto')photo=await loadImg('/assets/royal-christmas/familia.webp');if(tpl==='bruna')photo=await loadImg('/assets/royal-studio-art/bruna-card.webp');",'arte Bruna')
    s=exact_replace(s,"if(tpl==='foto'){if(photo)","if(tpl==='foto'||tpl==='bruna'){if(photo)",'modelo Bruna')
    # Bruna uses the same photographic fallback; her dark background keeps text legible.
    return s


def patch_css(s):
    return s.replace('Pixelify Sans','Manrope').replace('image-rendering:pixelated','image-rendering:auto').replace('image-rendering:crisp-edges','image-rendering:auto').replace('shape-rendering:crispEdges','shape-rendering:auto')


def main():
    required=[HTML,FUN,CSS,MAIN,PANEL,ROOT/'cogs/cartinhas.py',ROOT/'assets/royal-editorial.css',ROOT/'assets/royal-editorial.js',ROOT/'assets/royal-mail.js']
    missing=[str(p.relative_to(ROOT)) for p in required if not p.is_file()]
    if missing:raise SystemExit('Arquivos ausentes: '+', '.join(missing)+'\nExtraia o pacote na raiz do repositório ATUAL.')
    # Validate existing integration before modifying anything.
    m=MAIN.read_text(encoding='utf-8');p=PANEL.read_text(encoding='utf-8')
    if 'load_extension(' not in m or 'from painel import start_painel' not in m or not all(x in p for x in ('def authenticated(', 'def profile_db(', 'GUILD_ID', 'app = FastAPI')):
        raise SystemExit('Backend diferente da versão consultada. Nenhuma alteração aplicada.')
    ast.parse((ROOT/'cogs/cartinhas.py').read_text(encoding='utf-8'))
    try: changes={f:fn(f.read_text(encoding='utf-8')) for f,fn in ((HTML,patch_html),(FUN,patch_fun),(CSS,patch_css))}
    except ValueError as e:raise SystemExit(str(e))
    changes={f:s for f,s in changes.items() if f.read_text(encoding='utf-8')!=s}
    if not changes:print('Atualização já aplicada.');return
    # Backup outside repository (no duplicate Python files, no secrets).
    backup=ROOT.parent/('royal-backup-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    for f in changes:
        dest=backup/f.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,dest)
    try:
        for f,s in changes.items():f.write_text(s,encoding='utf-8')
    except Exception:
        for f in changes:shutil.copy2(backup/f.relative_to(ROOT),f)
        raise
    print('Portal atualizado. Backup: '+str(backup))
    for f in changes:print('Alterado:',f.relative_to(ROOT))
    print('Configure CANAL_CARTINHAS no cog ou Railway e reinicie o bot.')

if __name__=='__main__':main()

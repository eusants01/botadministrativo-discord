import importlib


def modulo_tickets(bot):
    cog = bot.get_cog('TicketsCog')
    if cog is None:
        raise RuntimeError('TicketsCog não carregado')
    modulo = importlib.import_module(type(cog).__module__)
    obrigatorias = ('listar_tickets','ler_ticket','checar_pode_abrir','resolver_categoria',
                    'proximo_numero','salvar_estado','atualizar_card','cargos_para_notificar','registrar')
    faltam = [nome for nome in obrigatorias if not callable(getattr(modulo,nome,None))]
    if faltam:
        raise RuntimeError('Interface de tickets incompleta: '+', '.join(faltam))
    return modulo


def ticket_de_resgate(canal, estado):
    if not estado or estado.get('confidencial') or estado.get('cat') != 'outros':
        return False
    if estado.get('locked') or estado.get('status') in ('concluido','suspenso','fechado','encerrado'):
        return False
    if estado.get('lucky_resgate') is True or 'lucky=1' in (getattr(canal,'topic','') or '').split(';'):
        return True
    # Compatibilidade apenas com tickets de resgate explicitamente nomeados pelo bot antigo.
    return getattr(canal,'name','').startswith('resgate-lucky-') and any(
        isinstance(item,(list,tuple)) and len(item)==2 and str(item[0]).casefold()=='assunto' and str(item[1]).startswith('Resgate Lucky Block LB-')
        for item in (estado.get('respostas') or []))

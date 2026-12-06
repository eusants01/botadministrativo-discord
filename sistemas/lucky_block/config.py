CANAL_PAINEL = 1572785659108917439
CANAL_REGISTROS = 1577497673077096492
CANAL_ESTOQUE = 1568854250522546300  
ID_DONO_DISCORD = 925863471902503033 
CARGOS_VALIDADORES = (1561231585993293864,)  
CARGOS_ABASTECER_ESTOQUE = (1561231585993293864,)  
USUARIOS_ABASTECER_ESTOQUE = ()

# Destinatários padrão (mantidos da versão anterior).
CARGOS_ALERTA_ESTOQUE = CARGOS_VALIDADORES
USUARIOS_ALERTA_ESTOQUE = (1371486864791572555,1243928690795221123,1455061586082533410)
# Personalize separadamente os dois tipos de alerta, se desejar.
CARGOS_ALERTA_ESTOQUE_BAIXO = CARGOS_ALERTA_ESTOQUE
USUARIOS_ALERTA_ESTOQUE_BAIXO = USUARIOS_ALERTA_ESTOQUE
CARGOS_ALERTA_ESTOQUE_ESGOTADO = CARGOS_ALERTA_ESTOQUE
USUARIOS_ALERTA_ESTOQUE_ESGOTADO = USUARIOS_ALERTA_ESTOQUE
AVISAR_DONO_ESTOQUE_BAIXO = True
AVISAR_DONO_ESTOQUE_ESGOTADO = True
# ===============================================================
ABERTURAS_POR_CICLO = 10
HORAS_APOS_ULTIMA_ABERTURA = 4
BANNER_PAINEL = "assets/lucky_block/painel.png"
BANNER_CAIXA_VAZIA = "caixa_vazia"
BANNER_REPOSICAO = "reposicao_estoque"  # assets/lucky_block/reposicao_estoque.png
BANNER_PREMIO_SECRETO = "recompensa_secreta"  # assets/lucky_block/recompensa_secreta.png
BANNER_ABERTURA = "abertura_misteriosa"
BANNER_REVELACAO = "abertura_revelacao"
BANNER_ANUNCIO_PREMIO = "recompensa_encontrada"
BANNERS_RARIDADE = {"rare": "revelacao_rara", "epic": "revelacao_epica",
                     "legendary": "revelacao_lendaria", "secret": "revelacao_secreta"}
ATIVAR_ABERTURA_CINEMATOGRAFICA = False
SEGUNDOS_SUSPENSE = 0.8
# Progressão exclusivamente cosmética; sem compras, trocas ou chances extras.
FRAGMENTOS_POR_CAIXA_VAZIA = 1
SELOS_FRAGMENTOS = ((25, "Centelha Royal"), (100, "Guardião Royal"), (300, "Legado Royal"))
# Para trocar as artes de uma temporada, informe os nomes alternativos aqui.
# Chaves são os nomes base dos banners. Vazio = usa as artes existentes.
BANNERS_TEMPORADA = {
    "painel": "natal_painel", "colecao": "natal_colecao",
    "ranking": "natal_ranking", "meta_comunitaria": "natal_meta",
    "central_resgates": "natal_resgates", "reposicao_estoque": "natal_reposicao",
    "caixa_vazia": "natal_caixa_vazia",
}  # Se não houver arte natalina, mantém o banner original.
# Desafio gratuito opcional: não interfere nas chances nem concede prêmio de valor.
DESAFIO_ATIVO = True
DESAFIO_ID = "natal_2026"
DESAFIO_TITULO = "Enigma da Estrela Royal"
DESAFIO_PERGUNTA = "Qual enfeite tradicional fica no topo da árvore de Natal?"
DESAFIO_OPCOES = ("Estrela", "Sino", "Guirlanda")
DESAFIO_RESPOSTA = 0  # Índice da alternativa correta, iniciando em 0.
TEMA_TEMPORADA = "Natalina"  # Alterável sem apagar histórico.
# Marcos coletivos desbloqueiam selos comemorativos exibidos no perfil mensal.
BANNER_COLECAO = "colecao"                        # colecao.png
BANNER_RANKING = "ranking"                        # ranking.png
BANNER_META = "meta_comunitaria"                 # meta_comunitaria.png
BANNER_RESGATES = "central_resgates"             # central_resgates.png
INTERVALO_REENVIO_AVISOS = 60  # segundos; não afeta a abertura
LOTE_REENVIO_AVISOS = 20
META_COMUNITARIA_MENSAL = 300  # Meta apenas comemorativa: não dá prêmios automaticamente.
MARCOS_COMUNIDADE = ((50, "Primeira centelha"), (150, "Energia da Família"), (300, "Legado ROYAL"))
LIMIAR_ALERTA_ESTOQUE = 1  # Alertar a equipe ao chegar a 1 unidade e ao zerar.
EXIGIR_APROVACAO_ENTREGA_MANUAL = True  # Para prêmios de entrega manual.
AVISAR_EVERYONE_SECRETOS = True
CONCEDER_CARGOS_AUTOMATICAMENTE = True
# anunciar=True publica a vitória no canal de registros; False mantém apenas
# o resultado privado, a DM, o comprovante, o estoque e o histórico.
# Para prêmios cadastrados aqui, os campos de anúncio/alerta abaixo prevalecem sobre o editor.
# Prêmios criados pelo editor podem configurar o campo na tela de detalhes.
PREMIACOES = {

    # --------------------------------------------------------
    # 01 - CANDIDATO EM UMA DIVISAO
    # RARIDADE: EPICA | CHANCE: 0.013%
    # --------------------------------------------------------

    "candidato_divisao": dict(
        nome="Candidato em uma divisão",
        raridade="epic",
        chance="0.013",
        estoque=2,
        cargo_id=0,
        banner="candidato_divisao",
        ativo=True,
        anunciar=True,  # Anunciar no canal de registros?
        banner_anuncio="",  # Opcional: arte pública exclusiva
        mencionar_everyone=None,  # None = regra global para secretos
        notificar_equipe=True,  # Alertas de estoque desta recompensa
        descricao="Candidatura em divisão do E.B; requisitos sujeitos à validação da equipe.",
    ),

    # --------------------------------------------------------
    # 02 - FRUTA PERMANENTE
    # RARIDADE: LENDARIA | CHANCE: 0.010%
    # --------------------------------------------------------

    "fruta_permanente": dict(
        nome="Fruta Permanente",
        raridade="legendary",
        chance="0.010",
        estoque=1,
        cargo_id=0,
        banner="fruta_permanente",
        ativo=True,
        anunciar=True,  # Anunciar no canal de registros?
        banner_anuncio="",  # Opcional: arte pública exclusiva
        mencionar_everyone=None,  # None = regra global para secretos
        notificar_equipe=True,  # Alertas de estoque desta recompensa
        descricao="Fruta Permanente aleatória no Blox Fruit.",
    ),

    # --------------------------------------------------------
    # 03 - CANDIDATO CIGS
    # RARIDADE: LENDARIA | CHANCE: 0.030%
    # --------------------------------------------------------

    "Candidato_CIGS": dict(
        nome="Candidato CIGS",
        raridade="legendary",
        chance="0.030",
        estoque=1,
        cargo_id=0,
        banner="Candidato_CIGS",
        ativo=True,
        anunciar=True,  # Anunciar no canal de registros?
        banner_anuncio="",  # Opcional: arte pública exclusiva
        mencionar_everyone=None,  # None = regra global para secretos
        notificar_equipe=True,  # Alertas de estoque desta recompensa
        descricao="Candidato CIGS no E.B.",
    ),

    # --------------------------------------------------------
    # 04 - MINERIO ALEATORIO
    # RARIDADE: LENDARIA | CHANCE: 0.040%
    # --------------------------------------------------------

    "Minerio_aleatório": dict(
        nome="Minério Aleatório",
        raridade="legendary",
        chance="0.040",
        estoque=1,
        cargo_id=0,
        banner="Minerio_aleatório",
        ativo=True,
        anunciar=True,  # Anunciar no canal de registros?
        banner_anuncio="",  # Opcional: arte pública exclusiva
        mencionar_everyone=None,  # None = regra global para secretos
        notificar_equipe=True,  # Alertas de estoque desta recompensa
        descricao="Minério aleatório no servidor do E.B",
    ),

    # --------------------------------------------------------
    # 05 - DISCORD NITRO BASICO
    # RARIDADE: SECRETA | CHANCE: 0.008%
    # --------------------------------------------------------

    "nitro_basico": dict(
        nome="Discord Nitro Básico",
        raridade="secret",
        chance="0.008",
        estoque=1,
        cargo_id=0,
        banner="nitro_basico",
        ativo=True,
        anunciar=True,  # Anunciar no canal de registros?
        banner_anuncio="",  # Opcional: arte pública exclusiva
        mencionar_everyone=None,  # None = regra global para secretos
        notificar_equipe=True,  # Alertas de estoque desta recompensa
        descricao="Nitro Básico; resgate sujeito à elegibilidade e disponibilidade.",
    ),

    # --------------------------------------------------------
    # 06 - DISCORD NITRO NORMAL
    # RARIDADE: SECRETA | CHANCE: 0.003%
    # --------------------------------------------------------

    "nitro_normal": dict(
        nome="Discord Nitro Normal",
        raridade="secret",
        chance="0.003",
        estoque=1,
        cargo_id=0,
        banner="nitro_normal",
        ativo=True,
        anunciar=True,  # Anunciar no canal de registros?
        banner_anuncio="",  # Opcional: arte pública exclusiva
        mencionar_everyone=None,  # None = regra global para secretos
        notificar_equipe=True,  # Alertas de estoque desta recompensa
        descricao="Nitro Normal; resgate sujeito à elegibilidade e disponibilidade.",
    ),

    # --------------------------------------------------------
    # 07 - 500 ROBUX
    # RARIDADE: SECRETA | CHANCE: 0.001%
    # --------------------------------------------------------

    "500_robux": dict(
        nome="500 Robux",
        raridade="secret",
        chance="0.001",
        estoque=1,
        cargo_id=0,
        banner="500_robux",
        ativo=True,
        anunciar=True,  # Anunciar no canal de registros?
        banner_anuncio="",  # Opcional: arte pública exclusiva
        mencionar_everyone=None,  # None = regra global para secretos
        notificar_equipe=True,  # Alertas de estoque desta recompensa
        descricao="500 Robux; a forma de entrega será acertada no ticket.",
    ),

    # --------------------------------------------------------
    # 08 - CLOVER
    # RARIDADE: RARA | CHANCE: 30.00%
    # --------------------------------------------------------

    "clover": dict(
        nome="Clover",
        raridade="rare",
        chance="30.00",
        estoque=1,
        cargo_id=1572848152548085871,
        banner="clover",
        ativo=True,
        anunciar=True,  # Anunciar no canal de registros?
        banner_anuncio="",  # Opcional: arte pública exclusiva
        mencionar_everyone=None,  # None = regra global para secretos
        notificar_equipe=True,  # Alertas de estoque desta recompensa
        descricao="Cargo exclusivo Clover da Família ROYAL.",
    ),

    # --------------------------------------------------------
        # 09 - Netflix 7 dias
        # RARIDADE: LENDARIA | CHANCE: 0.040%
        # --------------------------------------------------------
    
        "Netflix_7_dias": dict(
            nome="Netflix 7 dias",
            raridade="legendary",
            chance="0.040",
            estoque=1,
            cargo_id=0,
            banner="netflix_7_dias",
            ativo=True,
            anunciar=True,  # Anunciar no canal de registros?
            banner_anuncio="",  # Opcional: arte pública exclusiva
            mencionar_everyone=None,  # None = regra global para secretos
            notificar_equipe=True,  # Alertas de estoque desta recompensa
            descricao="Netflix 7 dias.",
        ),

    # --------------------------------------------------------
    # 10 - DEMON NIGHT
    # RARIDADE: EPICA | CHANCE: 10.00%
    # --------------------------------------------------------

    "demon_night": dict(
        nome="Demon Night",
        raridade="epic",
        chance="10.00",
        estoque=1,
        cargo_id=1569948996573597726,
        banner="demon_night",
        ativo=True,
        anunciar=True,  # Anunciar no canal de registros?
        banner_anuncio="",  # Opcional: arte pública exclusiva
        mencionar_everyone=None,  # None = regra global para secretos
        notificar_equipe=True,  # Alertas de estoque desta recompensa
        descricao="Cargo exclusivo Demon Night da Família ROYAL.",
    ),

    # --------------------------------------------------------
        # 11 - 10x Keys Aleatórias Steam
        # RARIDADE: SECRETA | CHANCE: 0.005%
        # --------------------------------------------------------
    
        "keys_aleatorias_steam": dict(
            nome="10x Keys Aleatórias Steam",
            raridade="secret",
            chance="0.005",
            estoque=1,
            cargo_id=0,
            banner="keys_aleatorias_steam",
            ativo=True,
            anunciar=True,  # Anunciar no canal de registros?
            banner_anuncio="",  # Opcional: arte pública exclusiva
            mencionar_everyone=None,  # None = regra global para secretos
            notificar_equipe=True,  # Alertas de estoque desta recompensa
            descricao="10 keys aleatórias Steam; a forma de entrega será acertada no ticket.",
        ),

        # --------------------------------------------------------
            # 12 - Vaga na Família
            # RARIDADE: SECRETA | CHANCE: 0.001%
            # --------------------------------------------------------
        
            "Vaga na Família": dict(
                nome="Vaga na Família",
                raridade="secret",
                chance="0.001",
                estoque=1,
                cargo_id=0,
                banner="vaga_na_familia",
                ativo=True,
                anunciar=True,  # Anunciar no canal de registros?
                banner_anuncio="",  # Opcional: arte pública exclusiva
                mencionar_everyone=None,  # None = regra global para secretos
                notificar_equipe=True,  # Alertas de estoque desta recompensa
                descricao="Vaga na Família ROYAL: A forma de entrega será acertada no ticket."
            ),

    # --------------------------------------------------------
    # 13 - DECORACAO DE PERFIL
    # RARIDADE: LENDARIA | CHANCE: 0.040%
    # --------------------------------------------------------

    "decoracao_perfil": dict(
        nome="Decoração de Perfil Aleatória (Discord)",
        raridade="legendary",
        chance="0.040",
        estoque=1,
        cargo_id=0,
        banner="decoracao_perfil",
        ativo=True,
        anunciar=True,  # Anunciar no canal de registros?
        banner_anuncio="",  # Opcional: arte pública exclusiva
        mencionar_everyone=None,  # None = regra global para secretos
        notificar_equipe=True,  # Alertas de estoque desta recompensa
        descricao="Decoração de perfil aleatória.",
    ),

}


# CHRISTMAS EDITION — temporada cosmética independente dos sorteios.
NATAL_ANO = 2026
NATAL_ID = f"natal_{NATAL_ANO}"
CANAL_ARVORE_NATAL = 1572639152737091654  # ID opcional do canal da árvore existente; não altera outro cog.
CATALOGO_PRIVADO = True  # Só o proprietário consulta probabilidades pelo comando.
CATALOGO_PRIORIDADE = "banco"  # "codigo" prioriza campos dos prêmios definidos aqui.
DM_MAX_TENTATIVAS = 5
CACHE_ESTATISTICAS_SEGUNDOS = 15
BANNERS_NATAL = {k: "natal_"+k for k in ("perfil","calendario","oficina","arvore","colecao","resgates","festival")}
BANNERS_ANUNCIO_NATAL = {"rare":"natal_anuncio_raro", "epic":"natal_anuncio_epico", "legendary":"natal_anuncio_lendario", "secret":"natal_anuncio_secreto"}
# código: (nome, raridade visual, custo cosmético, banner)
ENFEITES = {
    "sino": ("Sino Royal", "Comum", 5, "enfeites/sino"),
    "floco": ("Floco Glacial", "Raro", 10, "enfeites/floco"),
    "esfera": ("Esfera Real", "Épico", 15, "enfeites/esfera"),
    "biscoito": ("Biscoito Real", "Épico", 15, "enfeites/biscoito"),
    "fenix": ("Fênix Dourada", "Lendário", 25, "enfeites/fenix"),
    "estrela": ("Estrela ROYAL", "Especial", 30, "enfeites/estrela"),
}
# Cada dia registra uma lembrança; dias anteriores ficam disponíveis até 31/12.
CALENDARIO = (
    ("Boas-vindas", "A Família ROYAL deseja um dezembro cheio de união.", None),
    ("Sino de Natal", "O primeiro enfeite da nossa árvore.", "sino"),
    ("Enigma natalino", "Experimente o enigma no menu Festival.", None),
    ("Cartão de Natal", "Compartilhe uma mensagem gentil com um amigo.", None),
    ("Neve Royal", "Um floco para a coleção.", "floco"),
    ("Decoração coletiva", "Escolha um enfeite na árvore comunitária.", None),
    ("Memórias", "Recorde um momento divertido com a Família.", None),
    ("Biscoitos", "Uma lembrança da oficina natalina.", "biscoito"),
    ("Amizade", "Envie uma saudação natalina, se desejar.", None),
    ("Festival de luzes", "Visite a árvore e veja as contribuições.", None),
    ("Esfera Real", "Mais uma peça para o álbum natalino.", "esfera"),
    ("Noite de inverno", "Uma pausa para celebrar as amizades.", None),
    ("Cartão Royal", "Uma lembrança da temporada 2026.", None),
    ("Oficina", "Confira os enfeites disponíveis por fragmentos.", None),
    ("Guirlanda", "A decoração é uma conquista compartilhada.", None),
    ("Arte de Natal", "Crie uma arte natalina, se quiser.", None),
    ("Presente simbólico", "O maior presente é a união.", None),
    ("Fênix Dourada", "Um símbolo da Família ROYAL.", "fenix"),
    ("Quiz de Natal", "Visite o desafio da temporada.", None),
    ("Celebração coletiva", "Confira a árvore e as metas da Família.", None),
    ("Álbum", "Reveja suas descobertas natalinas.", None),
    ("Mensagem especial", "Desejamos boas festas a toda a comunidade.", None),
    ("Estrela ROYAL", "A estrela final da nossa coleção.", "estrela"),
    ("Véspera de Natal", "Feliz Natal! Guarde esta lembrança da Família.", None),
)

# Banner opcional por dia (ex.: {1: "calendario/dia_01"}); sem imagem usa a mensagem normal.
CALENDARIO_BANNERS = {}

# Enigmas opcionais do festival (código: título, pergunta, opções, resposta correta).
FESTIVAL_ENIGMAS = {
    "luzes": ("Luzes de Natal", "Qual objeto costuma iluminar a árvore de Natal?", ("Pisca-pisca", "Relógio", "Chave"), 0),
    "guirlanda": ("Guirlanda Royal", "Qual enfeite costuma ficar pendurado na porta?", ("Sino de mão", "Guirlanda", "Meia"), 1),
    "renas": ("Renas de Natal", "Quais animais puxam o trenó nas histórias natalinas?", ("Pinguins", "Raposa", "Renas"), 2),
    "advento": ("Calendário Royal", "Em qual dia de dezembro se celebra a véspera de Natal?", ("24", "20", "31"), 0),
}

# ===============================================================
# LUCKY BLOCK ROYAL 4.0 — administração e integração web
# ===============================================================
BANNER_ADMINISTRATIVO = "assets/lucky_block/painel_admin.webp"  # arte administrativa; troque o arquivo quando desejar
CANAL_LOGS_RESGATES = 0  # canal PRIVADO; 0 mantém apenas auditoria no PostgreSQL
CANAL_LOGS_TECNICOS = 0  # canal PRIVADO; 0 mantém apenas os logs no Railway
PORTAL_RESGATES_ATIVO = True
# Atividades de Natal continuam em natal.py e nos comandos anteriores, fora do painel principal.

# Coleção opcional, independente das aberturas e das atividades da árvore.
COLECIONAVEIS_V4 = {
    "coroa": ("Coroa de Inverno", "👑"),
    "borboleta": ("Borboleta da Tatah", "🦋"),
    "melodia": ("Melodia da Kananda", "🎵"),
    "bruna": ("Lembrança da Bruna", "🐾"),
    "patinho": ("Patinho Natalino", "🦆"),
    "memorias": ("Memórias do Golgos", "📸"),
}

# ROYAL CHRISTMAS WORLD 2026: relatório da Fase B

- **Base:** a branch `fase-a-royal-christmas-world`, já com a Fase A.
- **Branch:** `fase-b-correio-notificacoes`.
- **Escopo autorizado:** Correio Natalino completo e central de notificações.
- **Produção:** nada foi publicado.

## 1. Correio Natalino

### Modelos

- **12 modelos oficiais:** Carta da Bruna, Vila Nevada, Noite Imperial, Aurora de Natal, Cartinha da Amizade, Memórias da Família, Correio dos Sonhos, Lareira Royal, Natal das Borboletas, Estrela Dourada, Presente Especial e Cartão Clássico.
- **Os 6 modelos antigos continuam disponíveis**, em “Mais modelos”: Dourado Royal, Pergaminho, Bengala Doce, Noite Feliz, Biscoito de Gengibre e Globo de Neve.
- **Sete modelos são novos:** a arte é própria, desenhada em canvas.
- **Cinco composições diferentes:**
  - texto à esquerda ou à direita da arte;
  - texto centralizado;
  - texto dentro de um papel, no Correio dos Sonhos;
  - texto dentro de uma etiqueta, no Presente Especial.
- **Prévias:** `previews/modelos-paisagem.webp` e `previews/modelos-retrato.webp`.

### Formatos e texto

| Formato | Tamanho | Composição |
|---|---|---|
| Paisagem | 1200×675 | a original |
| Retrato | 1080×1350 | a arte do modelo fica no topo e a carta embaixo, nas cores do modelo |

- **Sem cortes:** o texto diminui de 30 px até 19 px para caber inteiro na área. Só ganha reticências se nem em 19 px couber.
- **Teste:** um texto de 600 caracteres com acentos coube sem cortes nos 18 modelos, nos dois formatos.

### Fluxo de envio

1. **Modelo e formato.**
2. **Entrega:** canal, DM ou **ambos**, com banner de postagem opcional.
3. **Destinatário:** escolhido pela busca de membros reais.
4. **Mensagem:** livre ou pronta. Há 6 sugestões, incluindo uma nova, “Para a equipe”.
5. **Assinatura e anonimato.**
6. **Revisão:** uma janela mostra a prévia e o resumo antes de enviar.
7. **Confirmação:** a animação do envelope continua.

Depois do envio:
- **Resultado por destino.** Se um destino falhar, aparece o botão **“Tentar de novo o que falhou”**.
- **Caixa postal**, com três abas:
  - Enviadas, com link para o canal.
  - Recebidas. As cartas anônimas nunca mostram o remetente.
  - Rascunhos, até 5 por pessoa, guardados no PostgreSQL.
- **“Retribuir carinho”:** o botão do Discord abre o estúdio com o destinatário já preenchido. O parâmetro some da URL em seguida.

### Backend (`cogs/cartinhas.py`)

**Envio idempotente por destino**
- Cada cartinha tem uma `chave`. Cada destino ocupa uma linha própria, protegida por um índice único (`sender_id, request_key, mode`).
- Antes de enviar, o servidor reserva o destino de forma atômica. Quando o envio se repete com a mesma chave:
  - um destino já entregue não é reenviado;
  - um destino que falhou é tentado de novo;
  - um envio parado há mais de 2 minutos pode ser retomado.
- Uma chave reaproveitada com outra imagem recebe **409**.

**DM fechada:** a cartinha **nunca** é publicada no canal no lugar da DM, nem no modo “DM” nem no modo “ambos”.

**Mensagem no Discord em Components V2** (TextDisplay, Separator, MediaGallery e botões de link), sem content nem embeds:
- O texto segue o modelo do prompt.
- A carta e o banner, quando escolhido, vão numa MediaGallery.
- Os botões são **Retribuir carinho** e **Criar minha cartinha**.
- Exemplo serializado: `correio-v2-exemplo.json`.

**Menções**
- Desativadas para @everyone e cargos.
- No canal, só o destinatário recebe a notificação de menção.
- Na DM, ninguém recebe.

**Anonimato**
- O remetente fica oculto no texto, no botão “Retribuir”, que perde o `para=`, e na caixa postal.
- A equipe continua conseguindo consultar com `!cartinhasquem <id da mensagem>`. Isso funciona para as duas mensagens de um envio “ambos”.

**Validações**

| Item | Regra |
|---|---|
| Imagem | só PNG, JPEG ou WEBP, sempre recodificada (os metadados saem) e nas dimensões exatas do editor |
| Banner | só os arquivos do próprio projeto, escolhidos por chave |
| Assinatura | não pode usar o nome de outro integrante, para evitar que alguém se passe por outra pessoa |
| Origem | a requisição precisa vir do site (proteção CSRF) |
| Limites | contam cartinhas, não destinos: um envio “ambos” vale 1 |

**Migração**
- Incremental e idempotente, nada é apagado.
- Adiciona 4 colunas e 1 índice em `royal_cartinhas`.
- Cria a tabela `royal_cartinhas_rascunhos`.

## 2. Central de notificações

**No site:** área **Notificações**, no menu Família e no menu do celular, com um switch para cada um dos cinco cargos e os botões “Ativar todas” e “Desativar todas”.

**No backend:** `GET` e `POST /api/notificacoes`, dentro de `cogs/pings.py`.
- **Mesmo núcleo do painel do Discord:** o site e o painel usam o mesmo `PreferenceEngine.aplicar`, com o mesmo lock e o mesmo cooldown de 3 s.
- **Estado real:** o servidor lê os cargos direto do Discord e aplica só a diferença.
- **Sem IDs vindos do navegador:** o cliente envia só as chaves `sorteios`, `eventos`, `anuncios`, `videos` e `parcerias`. Um `role_id` enviado pelo navegador é rejeitado.
- **Cargos não relacionados** são preservados.
- **Falhas parciais** aparecem por categoria.
- **Escopo:** cada usuário só altera os próprios cargos.

## 3. Testes

### Backend: `tests/test_fase_b_backend.py`

- **Ambiente:** PostgreSQL isolado com Discord simulado (mocks identificados).
- **Resultado: 8/8 aprovados.** Com os testes da Fase A, o total é **12/12**.

O que foi coberto:
- **Formato da mensagem:** é V2, sem content nem embeds, e só o destinatário recebe a menção.
- **“Ambos” com DM fechada:** o canal recebe uma vez e a DM falha. Ao tentar de novo com a mesma chave, só a DM é reenviada e o canal não se repete.
- **Modo “DM” com DM fechada:** nada é publicado no canal.
- **Anonimato:** o remetente fica oculto na mensagem, no botão e na caixa postal.
- **Validações:** dimensões, assinatura, banner, chave, origem e chave reaproveitada.
- **Concorrência:** dois envios simultâneos com a mesma chave resultam em uma única entrega.
- **Rascunhos:** o limite de 5 funciona, e um usuário não apaga o rascunho de outro.
- **Notificações:**
  - só as 5 chaves são aceitas e IDs de cargo vindos do cliente são rejeitados;
  - falha parcial em Eventos é reportada;
  - um cargo não relacionado continua intacto;
  - o cooldown funciona.

### Interface: `tests/e2e_fase_b.py`

- **Ambiente:** Playwright com a API simulada (mocks identificados).
- **Resultado: 20/20 aprovados.**

O que foi coberto:
- Os 18 modelos aparecem, com os nomes pedidos.
- O “Retribuir” preenche o destinatário.
- O formato retrato gera uma imagem de 1080×1350.
- A revisão aparece antes do envio.
- A falha parcial mostra o resultado de cada destino, e a nova tentativa usa a mesma chave.
- Um conteúdo novo ganha uma chave nova.
- Rascunhos salvam e reabrem.
- A caixa postal mostra cartas anônimas sem remetente.
- Os switches de notificação funcionam.
- O Correio no celular de 390 px não tem rolagem horizontal.
- Não há erros de JavaScript.

### Regressão da Fase A

**44/44 aprovados** de novo.

## 4. Pendências e riscos

- **Envio real não testado.** Não enviei nenhuma mensagem ao Discord. Antes de liberar para todo mundo, vale fazer um envio de teste num canal privado, com uma conta de teste, para ver como a mensagem V2 aparece no aplicativo.
- **Assinatura desenhada.** O remetente real sempre aparece na mensagem do Discord, que é a fonte de verdade. Já a assinatura desenhada na imagem vem do navegador. O servidor bloqueia nomes de outros integrantes, mas não consegue ler os pixels da imagem.
- **Lock por remetente.** Ele vale dentro de um único processo. A reserva atômica no banco é o que protege contra envio duplicado, mesmo se houver mais de uma réplica.
- **Imagem:** a cartinha continua sem ser guardada no servidor; só o hash fica salvo. Por isso a caixa postal mostra o link do canal, e não a imagem.

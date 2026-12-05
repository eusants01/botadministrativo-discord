# ROYAL CHRISTMAS WORLD 2026: relatório da Fase C

- **Branch:** `fase-c-vila-3d`, por cima da Fase B.
- **Produção:** nada foi publicado.

## 1. O que foi feito no Blender

O trabalho foi feito no Blender 5.3 do seu PC, pelo MCP, na pasta `Documents\RoyalChristmasWorld3D`.

**A cena.** O script `blender/scripts/vila_royal.py` monta a vila inteira:
- as 8 construções do mapa 2D, nas mesmas posições:
  - Mansão (Início)
  - Agência do Correio
  - Câmara dos Tesouros (Lucky)
  - Salão do Conselho (Equipe)
  - Casas da Família
  - Estúdio Royal TV
  - Praça Central (Eventos)
  - Museu Royal (Galeria)
- a árvore central com enfeites e 26 pinheiros, todos usando a mesma malha;
- 7 postes, os caminhos e o terreno;
- materiais PBR, com janelas que emitem luz (`KHR_materials_emissive_strength`).

**Volume:** cerca de 9,7 mil triângulos, 69 draw calls e 4 texturas.

**Brasão:** é a imagem oficial aplicada num medalhão na torre da mansão, sem redesenho.

**Bruna:** o retrato oficial em 2D aparece num estandarte dourado ao lado da porta da mansão.
- **Ela não foi modelada em 3D.** Uma personagem fiel (rosto, olhos, mãos, cabelo e rig) não sai de um script com qualidade aceitável.
- O prompt pede para não inventar características físicas e revisar a anatomia. Um modelo malfeito seria pior do que a arte oficial.
- Esse trabalho precisa de modelagem manual a partir de referências aprovadas. Ficou registrado como pendência.

**Arquivos gerados**

| Arquivo | Detalhe |
|---|---|
| `vila_royal.blend` | 163 KB |
| GLB original | 1,29 MB |
| GLB otimizado | **280 KB**: quantização, texturas WebP de até 768 px e instâncias, sem juntar objetos |
| Renders EEVEE | `vila_geral` e `vila_mansao` |

**Validação:** o `gltf-transform validate` não encontrou erros nem avisos, e os 8 objetos selecionáveis continuam presentes depois da otimização.

## 2. Modo 3D do Mundo Royal (Three.js r171, licença MIT, embutido no projeto)

**Ativação**
- O botão **Vila 3D** fica ao lado do Mapa 2D, e a escolha é lembrada no navegador.
- O mapa 2D continua sendo o padrão e a navegação acessível.

**Carregamento**
- Three.js e o GLB só são baixados quando a pessoa pede o 3D. A home e as outras áreas não carregam nenhum byte de 3D.
- Total transferido ao ativar: cerca de 212 KB de JS comprimido + 280 KB de modelo.
- O progresso mostrado é real, em bytes. Se passar de 20 s, a vila volta ao 2D.

**Interação**
- Arrastar para girar, roda do mouse ou pinça para aproximar, sempre dentro de limites (distância, altura da câmera e giro de ±63°).
- Botões para girar, aproximar, afastar e recentralizar.
- Tocar ou clicar numa construção abre o mesmo painel do mapa 2D, com nome, descrição e o botão real de navegação, e um anel dourado marca a construção.
- O canvas fica oculto para leitores de tela. A lista de destinos e o painel continuam acessíveis pelo teclado.

**Desempenho**
- Densidade de pixels limitada a 1,5, ou 1 no celular e no modo econômico.
- A cena só é redesenhada quando algo muda.
- A neve 3D fica desligada no celular, com movimento reduzido e com economia de dados.
- A animação pausa quando a aba fica oculta.
- **Ao sair do Mundo**, o 3D é descartado e a memória de vídeo é liberada.

**Falhas**
- Se o navegador derrubar o contexto WebGL, a página volta ao 2D com um aviso.
- Se o modelo não carregar, também volta ao 2D.
- Sem WebGL, o botão 3D fica desabilitado e o mapa 2D tem tudo.

## 3. Testes

### `tests/e2e_fase_c.py`

- **Ambiente:** Chromium com WebGL por SwiftShader.
- **Resultado: 12/12 aprovados.**
- **Cobertura:**
  - Nada de 3D é baixado antes de pedir.
  - A vila carrega sob demanda, com as 8 construções selecionáveis.
  - O orçamento de render é respeitado: 9,7 mil triângulos e 69 draw calls.
  - O clique numa construção abre o painel certo.
  - Os controles de câmera funcionam sem erros.
  - Sair do Mundo descarta o 3D, e voltar reabre.
  - A perda de contexto e a falha do modelo voltam ao 2D.
  - O celular de 390 px não tem rolagem horizontal.
  - Sem WebGL, o botão fica desabilitado.

### Regressão

| Bloco | Resultado |
|---|---|
| Fase A, interface | 44/44 |
| Fase B, interface | 20/20 |
| Backend | 12/12 |

## 4. Pendências e limites honestos

- **Placa de vídeo real:** testei em GPU simulada (SwiftShader), não numa placa de verdade. Vale abrir o 3D no seu PC e num celular comum.
- **Personagens em 3D:** Bruna e os outros não foram modelados. Hoje ela aparece só pela arte oficial em 2D na mansão.
- **Animação da tela de abertura:** a cena B (câmera chegando à mansão) ainda não foi feita. A tela continua leve de propósito, porque baixar o 3D atrasaria o acesso. Uma opção futura é um vídeo curto pré-renderizado do Blender, tocado só em conexões boas.
- **Sombras:** a vila não tem sombras dinâmicas, para poupar placas fracas. A cena usa iluminação simples.

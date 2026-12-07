# Royal Radio: faixas e licenças

Todas as faixas do Royal Radio foram compostas, arranjadas e gravadas por programa, sem samples e sem gravações de terceiros. A Família Royal pode usar, alterar e distribuir livremente.

| Faixa | Arquivo | Origem | Direitos |
|---|---|---|---|
| Lofi de Natal | `../lofi-natal.mp3` | `ferramentas/compor_lofi.py` | Arranjo e gravação originais. As melodias usadas, o refrão de *Jingle Bells* (James Lord Pierpont, 1857) e a primeira frase de *Deck the Halls* (melodia galesa tradicional), estão em domínio público. |
| Lareira da Royal | `lareira-da-royal.mp3` | `ferramentas/compor_radio.py` | Composição e gravação originais. |
| Neve na Janela | `neve-na-janela.mp3` | `ferramentas/compor_radio.py` | Composição e gravação originais. |
| Cartinhas à Meia-Noite | `cartinhas-a-meia-noite.mp3` | `ferramentas/compor_radio.py` | Composição e gravação originais. |
| Café com Canela | `cafe-com-canela.mp3` | `ferramentas/compor_radio.py` | Composição e gravação originais. |
| Inverno Imperial | `inverno-imperial.mp3` | `ferramentas/compor_radio.py` | Composição e gravação originais. |
| Aurora da Família | `aurora-da-familia.mp3` | `ferramentas/compor_radio.py` | Composição e gravação originais. |
| Estrelas sobre a Mansão | `estrelas-sobre-a-mansao.mp3` | `ferramentas/compor_radio.py` | Composição e gravação originais. |
| Última Noite de Dezembro | `ultima-noite-de-dezembro.mp3` | `ferramentas/compor_radio.py` | Composição e gravação originais. |

**Como as faixas novas foram feitas:**
- **Melodias:** geradas por regras musicais a partir de uma semente fixa. Rodar o script de novo gera exatamente as mesmas faixas.
- **Sons:** todos sintetizados por código (piano elétrico, caixinha de música, celesta, flauta, cordas, bateria e guizos).

**Capas:** renders da vila no Blender (`blender/scripts/heroi_noite.py`, função `render_capas`), feitos pela própria Família Royal.

**Para gerar de novo:** `python ferramentas/compor_radio.py assets/royal26/audio/radio`. Precisa de numpy, scipy e ffmpeg.

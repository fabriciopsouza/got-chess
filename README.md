# A Dança dos Dragões — Xadrez de Westeros 🐉♟️

Xadrez 2D em Python temático de **A Casa do Dragão**. Os dois lados são as
facções da Dança dos Dragões:

| Lado (xadrez) | Facção            | Cores            |
|---------------|-------------------|------------------|
| Brancas       | Verdes (Aegon II) | verde / ouro     |
| Pretas        | Pretos (Rhaenyra) | negro / vermelho |

Mapeamento das peças (pedido do projeto):

| Peça    | No universo             | Exemplos                          |
|---------|-------------------------|-----------------------------------|
| Cavalo  | **Dragão**              | Vhagar, Caraxes, Syrax, Sunfyre   |
| Torre   | **Casa** (castelo)      | Hightower, Lannister, Velaryon, Stark |
| Bispo   | **Lorde**               | Criston Cole, Corlys Velaryon     |
| Rainha  | Campeão Targaryen       | Aemond, Daemon                    |
| Rei     | Pretendente ao Trono    | Aegon II, Rhaenyra                |
| Peão    | Personagem              | Jacaerys, Helaena, Alicent...     |

## Instalar e jogar

```bash
pip install -r requirements.txt
python main.py
```

As peças são **sprites em pixel art** temáticos (dragão no lugar do cavalo,
castelo no lugar da torre, coroa/espada para o rei…), desenhados em 16×16 e
escalados com fator inteiro para ficarem nítidos. Prévia: [`assets/preview.png`](assets/preview.png).

- **Clique** numa peça da vez para ver os lances legais (pontos = casa livre,
  anel = captura); **clique** no destino para mover.
- Passe o **mouse** sobre uma peça para ver seu nome no painel.
- **R** reinicia · **Esc** sai.

As regras (xeque, xeque-mate, roque, *en passant*, promoção) são do
[python-chess](https://python-chess.readthedocs.io/) — sólidas e completas.
A promoção é automática para Dama.

## Animações de captura (procedurais)

Sem sprites externos: tudo é desenhado em tempo real (partículas, polígonos,
*screen shake*). Há **5 efeitos** que se alternam a cada captura:

`fire` queima · `devour` mandíbulas de dragão · `slash` golpe de aço ·
`shockwave` onda de choque · `blood` impacto.

## Onde mexer

- **Nomes / cores do tema:** [`game/theme.py`](game/theme.py)
- **A política de "qual animação toca" (alternância):**
  [`game/animation_pool.py`](game/animation_pool.py) — `EffectSelector.choose()`
- **Novos efeitos de captura:** [`game/effects.py`](game/effects.py)
  (crie a classe, registre em `EFFECT_FACTORIES` / `EFFECT_KEYS`)
- **Arte das peças (pixel art):** edite os mapas em
  [`assets/gen_sprites.py`](assets/gen_sprites.py) e rode
  `python assets/gen_sprites.py` para regerar `assets/pieces/*.png`. Cada peça é
  um ícone 16×16 (contorno automático); só a paleta muda entre os lados.
- **Como as peças são desenhadas:** [`game/renderer.py`](game/renderer.py),
  método `_draw_piece` carrega o sprite e, se faltar o arquivo, cai no desenho de
  ficha (`_draw_token`) — o jogo nunca quebra por falta de arte.

## Arquitetura

```
main.py            laço do jogo (entrada -> regras -> animação -> render)
game/
  config.py        geometria/escala do tabuleiro
  theme.py         Westeros: nomes, papéis e cores (camada de TEMA)
  game_state.py    casca sobre python-chess (regras + nomes que viajam c/ a peça)
  renderer.py      desenha tabuleiro, peças e painel
  particles.py     motor de partículas (base das animações)
  effects.py       os 5 efeitos + diretor de animação + screen shake
  animation_pool.py  seletor de animação  <-- ponto de extensão autoral
assets/
  gen_sprites.py   gerador dos sprites (mapas de pixel art -> PNG)  <-- edite a arte aqui
  pieces/          12 sprites 16×16 (green_/black_ x 6 peças)
  preview.png      folha de contato das peças (clara + escura, 2 lados)
smoke_test.py      valida tudo sem abrir janela (SDL dummy)
```

A separação é proposital: **regras**, **render** e **animação** não se conhecem.
Dá para trocar a arte sem tocar nas regras — e vice-versa.

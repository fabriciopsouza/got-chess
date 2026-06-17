"""Camada de TEMA — onde Westeros encontra o xadrez.

Aqui (e SÓ aqui) vive o mapeamento entre peça de xadrez e o universo de
'A Casa do Dragão'. Troque livremente os nomes; nada na lógica do jogo depende
deles. As cores também moram aqui, para o visual ser editável sem caçar pelo
código de render.

MAPA DE LADOS (a Dança dos Dragões):
  chess.WHITE  -> Verdes (Aegon II)   — embaixo, peças douradas/verdes
  chess.BLACK  -> Pretos (Rhaenyra)   — em cima, peças vermelhas/negras

MAPA DE PEÇAS (pedido do dono):
  Cavalo  -> Dragão        Bispo -> Lorde
  Torre   -> Casa/Castelo  Rei/Rainha -> Targaryen (pretendente / campeão)
  Peão    -> Personagem
"""
import chess

# ---------------------------------------------------------------------------
# Glifos de xadrez (conjunto "preenchido" — recebe a cor do lado).
# Mantemos o glifo padrão para clareza de jogo (você reconhece a peça na hora);
# o tema vem pelo NOME (hover) e pelas ANIMAÇÕES de captura.
# ---------------------------------------------------------------------------
GLYPHS = {
    chess.PAWN:   "♟",   # ♟
    chess.KNIGHT: "♞",   # ♞  (o "dragão")
    chess.BISHOP: "♝",   # ♝
    chess.ROOK:   "♜",   # ♜  (o "castelo" da casa)
    chess.QUEEN:  "♛",   # ♛
    chess.KING:   "♚",   # ♚
}

# Papel temático de cada tipo (mostrado no painel ao passar o mouse).
ROLE = {
    chess.PAWN:   "Personagem",
    chess.KNIGHT: "Dragao",
    chess.BISHOP: "Lorde",
    chess.ROOK:   "Casa",
    chess.QUEEN:  "Campeao Targaryen",
    chess.KING:   "Pretendente ao Trono",
}

SIDE_NAME = {
    chess.WHITE: "Verdes (Aegon)",
    chess.BLACK: "Pretos (Rhaenyra)",
}

# ---------------------------------------------------------------------------
# Nomes por casa INICIAL. O GameState copia isto e "carrega" o nome junto com a
# peça quando ela anda (ver game_state.py). >>> EDITE À VONTADE <<<
# ---------------------------------------------------------------------------
INITIAL_NAMES = {
    # --- Verdes (WHITE), fileiras 1 e 2 ---
    chess.A1: "Casa Hightower",
    chess.B1: "Sunfyre",                # dragao de Aegon II
    chess.C1: "Ser Criston Cole",
    chess.D1: "Aemond Targaryen",       # rainha = campeao
    chess.E1: "Aegon II Targaryen",     # rei
    chess.F1: "Larys Strong",
    chess.G1: "Vhagar",                 # o maior dragao vivo
    chess.H1: "Casa Lannister",
    chess.A2: "Alicent Hightower",
    chess.B2: "Otto Hightower",
    chess.C2: "Helaena Targaryen",
    chess.D2: "Ser Arryk Cargyll",
    chess.E2: "Tyland Lannister",
    chess.F2: "Jasper Wylde",
    chess.G2: "Ser Gwayne Hightower",
    chess.H2: "Lorde Ormund",
    # --- Pretos (BLACK), fileiras 7 e 8 ---
    chess.A8: "Casa Velaryon",
    chess.B8: "Caraxes",                # dragao de Daemon
    chess.C8: "Lorde Corlys Velaryon",
    chess.D8: "Daemon Targaryen",       # rainha = campeao
    chess.E8: "Rhaenyra Targaryen",     # rei (a rainha que seria)
    chess.F8: "Lorde Bartimos Celtigar",
    chess.G8: "Syrax",                  # dragao de Rhaenyra
    chess.H8: "Casa Stark",
    chess.A7: "Jacaerys Velaryon",
    chess.B7: "Lucerys Velaryon",
    chess.C7: "Joffrey Velaryon",
    chess.D7: "Baela Targaryen",
    chess.E7: "Rhaena Targaryen",
    chess.F7: "Rhaenys Targaryen",
    chess.G7: "Addam de Hull",
    chess.H7: "Mysaria",
}

# ---------------------------------------------------------------------------
# Paleta. (R, G, B). Os dragoes (cavalos) ganham um anel de brasa para destacar.
# ---------------------------------------------------------------------------
_TOKEN_BASE = {
    chess.WHITE: (21, 83, 47),    # verde-floresta
    chess.BLACK: (24, 22, 28),    # quase-negro
}
_TOKEN_RING = {
    chess.WHITE: (212, 175, 55),  # ouro
    chess.BLACK: (170, 28, 42),   # vermelho-sangue
}
_GLYPH_COLOR = {
    chess.WHITE: (236, 214, 150),
    chess.BLACK: (230, 70, 70),
}
DRAGON_RING = (255, 122, 24)      # brasa — substitui o anel nos cavalos


def token_base(color):
    return _TOKEN_BASE[color]


def token_ring(color, piece_type):
    if piece_type == chess.KNIGHT:
        return DRAGON_RING
    return _TOKEN_RING[color]


def glyph_color(color):
    return _GLYPH_COLOR[color]

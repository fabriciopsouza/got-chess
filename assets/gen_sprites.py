"""Gerador dos sprites em PIXEL ART das pecas (tema: A Danca dos Dragoes).

Filosofia: "menos e mais". Cada peca e um icone de 16x16 desenhado a mao como
um mapa de caracteres, com CONTORNO gerado automaticamente. Nada de sprites
externos ou dependencias novas: usamos o proprio pygame para pintar e salvar.

    python assets/gen_sprites.py     # regenera assets/pieces/*.png e preview.png

Legenda do mapa:
    ' '  transparente
    'B'  corpo   (cor do lado)
    'A'  acento  (ouro nos Verdes / vermelho nos Pretos)
    'H'  brilho  (realce claro)
    'E'  brasa   (laranja — olho/fogo do dragao, igual nos dois lados)

Como os icones sao silhuetas, a mesma forma serve para os dois lados; so a
PALETA muda. Para criar/editar uma peca, mexa no mapa aqui — e so.
"""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import chess  # noqa: E402
import pygame  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pieces")

GRID = 16  # lado do icone, em "pixels" logicos

# ---------------------------------------------------------------------------
# Paletas por lado. (R, G, B)
# ---------------------------------------------------------------------------
PALETTES = {
    chess.WHITE: {  # Verdes (Aegon) — verde/ouro
        "B": (52, 130, 78),
        "A": (222, 184, 66),
        "H": (150, 214, 140),
        "E": (255, 138, 40),
        "outline": (13, 40, 24),
    },
    chess.BLACK: {  # Pretos (Rhaenyra) — negro/vermelho
        "B": (60, 56, 70),
        "A": (196, 46, 58),
        "H": (150, 146, 160),
        "E": (255, 138, 40),
        "outline": (10, 8, 14),
    },
}

# ---------------------------------------------------------------------------
# Os icones. 16 colunas x 16 linhas. Deixe 1px de margem para o contorno caber.
# ---------------------------------------------------------------------------
SPRITES = {
    # Peao -> Personagem (silhueta classica: cabeca, colarinho, base)
    chess.PAWN: [
        "                ",
        "      BBBB      ",
        "     BBBBBB     ",
        "     BHHBBB     ",
        "     BBBBBB     ",
        "      BBBB      ",
        "      BBBB      ",
        "     BBBBBB     ",
        "    BBBBBBBB    ",
        "    BBBBBBBB    ",
        "     BBBBBB     ",
        "    BBBBBBBB    ",
        "   BBBBBBBBBB   ",
        "   BBBBBBBBBB   ",
        "                ",
        "                ",
    ],
    # Cavalo -> Dragao (cabeca de perfil: chifre p/ tras, olho em brasa, dentes)
    chess.KNIGHT: [
        "                ",
        "     B      B   ",
        "     BB    BB   ",
        "     BBBBBBBB   ",
        "    BBBBBBBBB   ",
        "   BBBBBBBBBB   ",
        "  BBBEBBBBBBB   ",
        " BBBBBBBBBBBB   ",
        "BBBBBBBBBBB     ",
        "  EE   BBBBB    ",
        "  BBBBBBBBB     ",
        "      BBBBB     ",
        "       BBBB     ",
        "       BBBB     ",
        "        BB      ",
        "                ",
    ],
    # Bispo -> Lorde (mitra com fenda)
    chess.BISHOP: [
        "                ",
        "       BB       ",
        "      BBBB      ",
        "      BAAB      ",
        "     BBAABB     ",
        "     BBBBBB     ",
        "      BBBB      ",
        "     BBBBBB     ",
        "    BBBBBBBB    ",
        "   BBBBBBBBBB   ",
        "   BBBBBBBBBB   ",
        "   BBBBBBBBBB   ",
        "   BBBBBBBBBB   ",
        "   BBBBBBBBBB   ",
        "  BBBBBBBBBBBB  ",
        "                ",
    ],
    # Torre -> Casa/Castelo (ameias, seteiras e portao)
    chess.ROOK: [
        "                ",
        "   BB  BB  BB   ",
        "   BBBBBBBBBB   ",
        "   BBBBBBBBBB   ",
        "   BBAABBAABB   ",
        "   BBBBBBBBBB   ",
        "   BBBBBBBBBB   ",
        "   BBAABBAABB   ",
        "   BBBBBBBBBB   ",
        "   BBBBBBBBBB   ",
        "   BBBBBBBBBB   ",
        "   BBBBAABBBB   ",
        "   BBBAAAABBB   ",
        "   BBBAAAABBB   ",
        "  BBBBBBBBBBBB  ",
        "                ",
    ],
    # Rainha -> Campeao Targaryen (coroa de 5 pontas com gemas + faixa)
    chess.QUEEN: [
        "                ",
        "  A  A  A  A  A ",
        "  B  B  B  B  B ",
        "  BBBBBBBBBBBBB ",
        "  BBBBBBBBBBBBB ",
        "   BBBBBBBBBB   ",
        "   BBBBBBBBBB   ",
        "   BBBAAAABBB   ",
        "   BBBBBBBBBB   ",
        "   BBBBBBBBBB   ",
        "   BBBBBBBBBB   ",
        "  BBBBBBBBBBBB  ",
        "  BBBBBBBBBBBB  ",
        "                ",
        "                ",
        "                ",
    ],
    # Rei -> Pretendente ao Trono (coroa + espada em riste)
    chess.KING: [
        "       AA       ",
        "       AA       ",
        "       AA       ",
        "     AAAAAA     ",
        "       AA       ",
        "  B    AA    B  ",
        "  BB  BAAB  BB  ",
        "  BBBBBBBBBBBB  ",
        "  BBBBBBBBBBBB  ",
        "   BBBBBBBBBB   ",
        "   BBBBBBBBBB   ",
        "   BBBBBBBBBB   ",
        "   BBBBBBBBBB   ",
        "  BBBBBBBBBBBB  ",
        "  BBBBBBBBBBBB  ",
        "                ",
    ],
}

_NEIGHBORS = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]


def _validate(name, rows):
    assert len(rows) == GRID, f"{name}: {len(rows)} linhas (esperado {GRID})"
    for i, r in enumerate(rows):
        assert len(r) == GRID, f"{name}: linha {i} tem {len(r)} cols (esperado {GRID})"


def build_sprite(rows, palette):
    """Pinta o icone num Surface 16x16 RGBA e adiciona contorno automatico."""
    surf = pygame.Surface((GRID, GRID), pygame.SRCALPHA)
    filled = [[False] * GRID for _ in range(GRID)]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == " ":
                continue
            surf.set_at((x, y), palette[ch])
            filled[y][x] = True
    # contorno: todo transparente vizinho (8-conex) de um preenchido vira outline
    outline = palette["outline"]
    for y in range(GRID):
        for x in range(GRID):
            if filled[y][x]:
                continue
            for dx, dy in _NEIGHBORS:
                nx, ny = x + dx, y + dy
                if 0 <= nx < GRID and 0 <= ny < GRID and filled[ny][nx]:
                    surf.set_at((x, y), outline)
                    break
    return surf


COLOR_TAG = {chess.WHITE: "green", chess.BLACK: "black"}
PIECE_TAG = {
    chess.PAWN: "pawn", chess.KNIGHT: "knight", chess.BISHOP: "bishop",
    chess.ROOK: "rook", chess.QUEEN: "queen", chess.KING: "king",
}


def main():
    pygame.init()
    os.makedirs(OUT, exist_ok=True)
    for pt, rows in SPRITES.items():
        _validate(PIECE_TAG[pt], rows)

    for color in (chess.WHITE, chess.BLACK):
        for pt, rows in SPRITES.items():
            surf = build_sprite(rows, PALETTES[color])
            path = os.path.join(OUT, f"{COLOR_TAG[color]}_{PIECE_TAG[pt]}.png")
            pygame.image.save(surf, path)
    print(f"[ok] 12 sprites 16x16 salvos em {OUT}")

    _write_preview()
    pygame.quit()


def _write_preview():
    """Folha de contato: cada peca sobre casa clara E escura, escalada p/ ver."""
    scale, cell = 6, 16 * 6
    order = [chess.PAWN, chess.KNIGHT, chess.BISHOP, chess.ROOK,
             chess.QUEEN, chess.KING]
    LIGHT, DARK = (202, 183, 138), (107, 86, 65)
    cols, rows_n = len(order), 4  # 2 lados x (clara+escura) = 4 linhas
    sheet = pygame.Surface((cols * cell, rows_n * cell))
    line = 0
    for color in (chess.WHITE, chess.BLACK):
        for bg in (LIGHT, DARK):
            for c, pt in enumerate(order):
                x, y = c * cell, line * cell
                pygame.draw.rect(sheet, bg, (x, y, cell, cell))
                spr = build_sprite(SPRITES[pt], PALETTES[color])
                big = pygame.transform.scale(spr, (16 * scale, 16 * scale))
                sheet.blit(big, (x, y))
            line += 1
    path = os.path.join(HERE, "preview.png")
    pygame.image.save(sheet, path)
    print(f"[ok] preview salvo em {path}")


if __name__ == "__main__":
    main()

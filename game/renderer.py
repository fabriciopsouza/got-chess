"""Renderer: desenha o tabuleiro, as peças (sem sprites) e o painel lateral.

Peças são desenhadas como FICHAS: um disco na cor da casa + um anel + o glifo de
xadrez. Isso dá leitura instantânea (você sabe que é uma torre) e ainda carrega a
identidade visual dos lados. Os nomes temáticos aparecem no painel ao passar o
mouse, mantendo o tabuleiro limpo.
"""
import os

import chess
import pygame

from .config import SQUARE, BOARD_SIZE, BOARD_ORIGIN, PANEL_X, PANEL_W, \
    square_center_local
from . import theme

# Sprites em pixel art (assets/pieces/{green|black}_{peca}.png). Gerados por
# assets/gen_sprites.py. Se faltar algum arquivo, a peca cai no desenho de ficha.
ASSET_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         "assets", "pieces")
SPRITE_PX = 16                       # lado nativo do icone
_COLOR_TAG = {chess.WHITE: "green", chess.BLACK: "black"}
_PIECE_TAG = {
    chess.PAWN: "pawn", chess.KNIGHT: "knight", chess.BISHOP: "bishop",
    chess.ROOK: "rook", chess.QUEEN: "queen", chess.KING: "king",
}

LIGHT = (202, 183, 138)      # casa clara (pergaminho)
DARK = (107, 86, 65)         # casa escura (madeira velha)
SEL = (70, 130, 90)
LASTMOVE = (150, 140, 60)
DOT = (40, 70, 45)
CHECK = (185, 45, 45)
PANEL_BG = (28, 24, 30)
PANEL_EDGE = (70, 58, 40)
TXT = (228, 222, 210)
TXT_DIM = (150, 145, 138)
GOLD = (212, 175, 55)


def _load_symbol_font(size):
    """Carrega uma fonte que tenha os glifos de xadrez. Segoe UI Symbol existe no
    Windows; caímos para alternativas se necessário."""
    for name in ("Segoe UI Symbol", "segoeuisymbol", "DejaVu Sans",
                 "Arial Unicode MS"):
        try:
            return pygame.font.SysFont(name, size)
        except Exception:
            continue
    return pygame.font.SysFont(None, size)


def _overlay(surf, x, y, color, alpha):
    s = pygame.Surface((SQUARE, SQUARE), pygame.SRCALPHA)
    s.fill((*color, alpha))
    surf.blit(s, (x, y))


class Renderer:
    def __init__(self):
        self.piece_font = _load_symbol_font(int(SQUARE * 0.62))
        self.panel_glyph = _load_symbol_font(22)
        self.coord_font = pygame.font.SysFont("consolas", 14)
        self.title_font = pygame.font.SysFont("georgia", 22, bold=True)
        self.head_font = pygame.font.SysFont("georgia", 17, bold=True)
        self.font = pygame.font.SysFont("segoeui", 16)
        self.small = pygame.font.SysFont("segoeui", 13)
        self.sprites = self._load_sprites()

    def _load_sprites(self):
        """Carrega os sprites de pixel art escalados por fator INTEIRO (pixels
        nitidos). Peca sem arquivo simplesmente nao entra no dicionario e usa o
        fallback de ficha — o jogo nunca quebra por falta de arte."""
        factor = max(1, int(SQUARE * 0.86) // SPRITE_PX)
        size = SPRITE_PX * factor
        out = {}
        for color, ctag in _COLOR_TAG.items():
            for pt, ptag in _PIECE_TAG.items():
                path = os.path.join(ASSET_DIR, f"{ctag}_{ptag}.png")
                try:
                    img = pygame.image.load(path).convert_alpha()
                except (pygame.error, FileNotFoundError):
                    continue
                out[(pt, color)] = pygame.transform.scale(img, (size, size))
        return out

    # ----- tabuleiro (espaço LOCAL, 0..BOARD_SIZE) -----------------------
    def draw_board(self, surf, gs, hover_sq):
        b = gs.board
        check_sq = b.king(b.turn) if b.is_check() else None

        for row in range(8):
            for col in range(8):
                sq = chess.square(col, 7 - row)
                x, y = col * SQUARE, row * SQUARE
                pygame.draw.rect(surf, LIGHT if (row + col) % 2 == 0 else DARK,
                                 (x, y, SQUARE, SQUARE))
                if gs.last_move and sq in gs.last_move:
                    _overlay(surf, x, y, LASTMOVE, 70)
                if gs.selected == sq:
                    _overlay(surf, x, y, SEL, 110)
                if check_sq == sq:
                    _overlay(surf, x, y, CHECK, 120)

        # destinos legais: ponto para casa vazia, anel para captura
        for sq in gs.legal_targets:
            cx, cy = square_center_local(sq)
            if b.piece_at(sq) is not None:
                pygame.draw.circle(surf, DOT, (cx, cy), SQUARE // 2 - 4, 4)
            else:
                s = pygame.Surface((SQUARE, SQUARE), pygame.SRCALPHA)
                pygame.draw.circle(s, (*DOT, 160), (SQUARE // 2, SQUARE // 2), 12)
                surf.blit(s, (cx - SQUARE // 2, cy - SQUARE // 2))

        for sq in chess.SQUARES:
            piece = b.piece_at(sq)
            if piece is not None:
                self._draw_piece(surf, sq, piece)

        if hover_sq is not None and b.piece_at(hover_sq) is not None:
            cx, cy = square_center_local(hover_sq)
            pygame.draw.circle(surf, (255, 255, 255), (cx, cy), SQUARE // 2 - 3, 2)

    def _draw_piece(self, surf, sq, piece):
        cx, cy = square_center_local(sq)
        spr = self.sprites.get((piece.piece_type, piece.color))
        if spr is None:
            self._draw_token(surf, cx, cy, piece)   # fallback: ficha + glifo
            return
        w, h = spr.get_size()
        # sombra rasa no chao, so para assentar a peca na casa
        shadow = pygame.Surface((w, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 70), (0, 0, w, 10))
        surf.blit(shadow, (cx - w // 2, cy + h // 2 - 9))
        surf.blit(spr, (cx - w // 2, cy - h // 2))

    def _draw_token(self, surf, cx, cy, piece):
        """Desenho procedural antigo (ficha + anel + glifo). Usado quando o sprite
        do tipo/cor nao esta disponivel."""
        r = int(SQUARE * 0.40)
        shadow = pygame.Surface((r * 2 + 8, r * 2 + 8), pygame.SRCALPHA)
        pygame.draw.circle(shadow, (0, 0, 0, 90), (r + 4, r + 6), r)
        surf.blit(shadow, (cx - r - 4, cy - r - 4))
        pygame.draw.circle(surf, theme.token_base(piece.color), (cx, cy), r)
        pygame.draw.circle(surf, theme.token_ring(piece.color, piece.piece_type),
                           (cx, cy), r, 3)
        glyph = self.piece_font.render(theme.GLYPHS[piece.piece_type], True,
                                       theme.glyph_color(piece.color))
        surf.blit(glyph, (cx - glyph.get_width() // 2,
                          cy - glyph.get_height() // 2 - 2))

    # ----- elementos na tela (estáticos, não tremem) ---------------------
    def draw_coords(self, screen):
        ox, oy = BOARD_ORIGIN
        for col in range(8):
            t = self.coord_font.render(chr(ord('a') + col), True, TXT_DIM)
            screen.blit(t, (ox + col * SQUARE + SQUARE - 13, oy + BOARD_SIZE + 6))
        for row in range(8):
            t = self.coord_font.render(str(8 - row), True, TXT_DIM)
            screen.blit(t, (ox - 17, oy + row * SQUARE + 5))

    def draw_panel(self, screen, gs, hover_sq):
        b = gs.board
        px = PANEL_X
        top = BOARD_ORIGIN[1]
        rect = pygame.Rect(px - 12, top - 12, PANEL_W + 22, BOARD_SIZE + 22)
        pygame.draw.rect(screen, PANEL_BG, rect, border_radius=10)
        pygame.draw.rect(screen, PANEL_EDGE, rect, width=2, border_radius=10)

        y = top + 2
        for line in ("A DANCA DOS", "DRAGOES"):
            t = self.title_font.render(line, True, GOLD)
            screen.blit(t, (px, y))
            y += 26
        y += 6

        # de quem é a vez
        sw = pygame.Rect(px, y + 3, 16, 16)
        pygame.draw.rect(screen, theme.token_base(b.turn), sw)
        pygame.draw.rect(screen, theme.token_ring(b.turn, chess.PAWN), sw, 2)
        screen.blit(self.head_font.render("Vez:", True, TXT), (px + 24, y))
        screen.blit(self.font.render(theme.SIDE_NAME[b.turn], True, TXT),
                    (px + 24, y + 20))
        y += 48

        # status (xeque / mate / empate)
        if gs.status:
            danger = ("Xeque" in gs.status or "mate" in gs.status)
            color = (235, 90, 80) if danger else TXT
            for chunk in _wrap(gs.status, 26):
                screen.blit(self.font.render(chunk, True, color), (px, y))
                y += 22
            y += 6

        # peça sob o mouse: nome temático + papel
        y = self._draw_hover(screen, gs, hover_sq, px, max(y, top + 150))

        # caídos
        y = max(y, top + 250)
        screen.blit(self.head_font.render("Caidos", True, GOLD), (px, y))
        y += 26
        y = self._draw_fallen(screen, gs, chess.BLACK, px, y)  # pretos perdidos
        y = self._draw_fallen(screen, gs, chess.WHITE, px, y)  # verdes perdidos

        # rodapé de controles
        fy = top + BOARD_SIZE - 44
        for line in ("Clique: selecionar / mover",
                     "R: reiniciar   Esc: sair"):
            screen.blit(self.small.render(line, True, TXT_DIM), (px, fy))
            fy += 18

    def _draw_hover(self, screen, gs, hover_sq, px, y):
        piece = gs.board.piece_at(hover_sq) if hover_sq is not None else None
        if piece is None:
            screen.blit(self.small.render("(passe o mouse numa peca)", True,
                                          TXT_DIM), (px, y))
            return y + 24
        name = gs.name_at(hover_sq) or "?"
        glyph = self.panel_glyph.render(theme.GLYPHS[piece.piece_type], True,
                                        theme.glyph_color(piece.color))
        screen.blit(glyph, (px, y - 2))
        screen.blit(self.font.render(name, True, TXT), (px + 30, y))
        role = f"{theme.ROLE[piece.piece_type]} - {theme.SIDE_NAME[piece.color]}"
        screen.blit(self.small.render(role, True, TXT_DIM), (px + 30, y + 20))
        return y + 44

    def _draw_fallen(self, screen, gs, color, px, y):
        label = "Verdes" if color == chess.WHITE else "Pretos"
        screen.blit(self.small.render(label + ":", True, TXT_DIM), (px, y))
        x = px + 56
        for pt in gs.captured[color]:
            g = self.small.render(theme.GLYPHS[pt], True, theme.glyph_color(color))
            screen.blit(g, (x, y - 2))
            x += 16
            if x > px + PANEL_W - 16:
                x = px + 56
                y += 16
        return y + 22


def _wrap(text, width):
    words, line, out = text.split(), "", []
    for w in words:
        if len(line) + len(w) + 1 > width:
            out.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    if line:
        out.append(line)
    return out

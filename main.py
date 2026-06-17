"""A Dança dos Dragões — xadrez 2D temático (A Casa do Dragão).

Laço principal: lê o clique, deixa o python-chess julgar a legalidade, e quando
há captura pede ao seletor de animações qual efeito procedural tocar.

    python main.py
"""
import sys

import chess
import pygame

from game.config import (WIDTH, HEIGHT, FPS, BOARD_ORIGIN, BOARD_SIZE, SQUARE,
                         square_center_local)
from game.game_state import GameState
from game.renderer import Renderer
from game.effects import (EFFECT_FACTORIES, EFFECT_KEYS, AnimationDirector,
                          CaptureContext)
from game.animation_pool import EffectSelector

BG = (18, 16, 20)


def square_at(mx, my):
    """Converte pixel da janela em casa do tabuleiro (ou None se fora)."""
    lx = mx - BOARD_ORIGIN[0]
    ly = my - BOARD_ORIGIN[1]
    if 0 <= lx < BOARD_SIZE and 0 <= ly < BOARD_SIZE:
        col = int(lx // SQUARE)
        row = int(ly // SQUARE)
        return chess.square(col, 7 - row)
    return None


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("A Danca dos Dragoes - Xadrez de Westeros")
    clock = pygame.time.Clock()
    board_surf = pygame.Surface((BOARD_SIZE, BOARD_SIZE))

    gs = GameState()
    renderer = Renderer()
    director = AnimationDirector()
    selector = EffectSelector()

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        hover_sq = square_at(*pygame.mouse.get_pos())

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    running = False
                elif ev.key == pygame.K_r:
                    gs.reset()
                    director.clear()
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                sq = square_at(*ev.pos)
                if sq is None or gs.game_over:
                    continue
                if gs.selected is None:
                    gs.select(sq)
                elif sq == gs.selected:
                    gs.clear_selection()
                else:
                    info = gs.try_move(sq)
                    if info is not None:
                        _spawn_capture(info, selector, director)

        director.update(dt)

        renderer.draw_board(board_surf, gs, hover_sq)
        director.draw(board_surf)

        screen.fill(BG)
        ox, oy = director.shake_offset()
        screen.blit(board_surf, (BOARD_ORIGIN[0] + ox, BOARD_ORIGIN[1] + oy))
        renderer.draw_coords(screen)
        renderer.draw_panel(screen, gs, hover_sq)
        pygame.display.flip()

    pygame.quit()
    sys.exit()


def _spawn_capture(info, selector, director):
    cx, cy = square_center_local(info["square"])
    ctx = CaptureContext(cx, cy, info["color"], info["piece_type"],
                         info["capturing_is_dragon"])
    key = selector.choose(ctx, EFFECT_KEYS)
    if key not in EFFECT_FACTORIES:      # blindagem contra chave inválida
        key = EFFECT_KEYS[0]
    director.spawn(EFFECT_FACTORIES[key](ctx, director))


if __name__ == "__main__":
    main()

"""Teste de fumaça — roda o jogo SEM janela (driver de vídeo 'dummy').

Valida que tudo importa, que um lance com captura dispara animação, que TODOS os
efeitos atualizam/desenham sem erro e que o jogo chega a um xeque-mate. Útil em
CI e como checagem rápida após mexer no código.

    python smoke_test.py
"""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import chess  # noqa: E402
import pygame  # noqa: E402

from game.config import BOARD_SIZE, square_center_local  # noqa: E402
from game.game_state import GameState  # noqa: E402
from game.renderer import Renderer  # noqa: E402
from game.effects import (EFFECT_FACTORIES, EFFECT_KEYS, AnimationDirector,  # noqa: E402
                          CaptureContext)
from game.animation_pool import EffectSelector  # noqa: E402


def run():
    pygame.init()
    pygame.display.set_mode((10, 10))
    surf = pygame.Surface((BOARD_SIZE, BOARD_SIZE))
    renderer = Renderer()
    director = AnimationDirector()
    selector = EffectSelector()

    # 1) Cada efeito deve atualizar e desenhar até terminar, sem erro.
    for key in EFFECT_KEYS:
        ctx = CaptureContext(200, 200, chess.WHITE, chess.PAWN, True)
        eff = EFFECT_FACTORIES[key](ctx, director)
        director.spawn(eff)
    frames = 0
    while director.effects and frames < 600:
        director.update(1 / 60)
        director.draw(surf)
        frames += 1
    assert not director.effects, "algum efeito nunca termina (loop infinito)"
    print(f"[ok] 5 efeitos rodaram e terminaram em {frames} frames")

    # 2) Mate do Pastor (Scholar's mate) — exercita captura + xeque-mate real.
    gs = GameState()
    moves = ["e2e4", "e7e5", "f1c4", "b8c6", "d1h5", "g8f6", "h5f7"]
    captured = 0
    for uci in moves:
        mv = chess.Move.from_uci(uci)
        gs.select(mv.from_square)
        info = gs.try_move(mv.to_square)
        if info is not None:
            captured += 1
            cx, cy = square_center_local(info["square"])
            ctx = CaptureContext(cx, cy, info["color"], info["piece_type"],
                                 info["capturing_is_dragon"])
            director.spawn(EFFECT_FACTORIES[selector.choose(ctx, EFFECT_KEYS)](ctx, director))
        renderer.draw_board(surf, gs, mv.to_square)
        director.update(1 / 60)
        director.draw(surf)

    assert captured == 1, f"esperava 1 captura no mate do pastor, vi {captured}"
    assert gs.board.is_checkmate(), "a sequencia deveria terminar em xeque-mate"
    assert "Xeque-mate" in gs.status, f"status inesperado: {gs.status!r}"
    print(f"[ok] partida ate xeque-mate; status = {gs.status!r}")

    # 3) Painel desenha sem erro.
    screen = pygame.display.get_surface()
    renderer.draw_panel(screen, gs, chess.E8)
    renderer.draw_coords(screen)
    print("[ok] painel e coordenadas desenharam")

    pygame.quit()
    print("\nSMOKE TEST OK")


if __name__ == "__main__":
    run()

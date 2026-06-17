"""Constantes de layout e geometria do tabuleiro.

Tudo que é "tamanho de tela" mora aqui — um único lugar para mexer na escala.
Mantemos coordenadas do tabuleiro em espaço LOCAL (0..BOARD_SIZE), independentes
de onde o tabuleiro é desenhado na janela. Isso deixa o 'screen shake' trivial:
basta blitar a superfície do tabuleiro com um deslocamento, sem recalcular nada.
"""
import chess

SQUARE = 80                      # lado de cada casa, em pixels
BOARD_SIZE = SQUARE * 8          # 640
BOARD_ORIGIN = (44, 44)          # canto superior-esquerdo do tabuleiro na janela

PANEL_X = BOARD_ORIGIN[0] + BOARD_SIZE + 32
PANEL_W = 250
WIDTH = PANEL_X + PANEL_W + 18
HEIGHT = BOARD_ORIGIN[1] + BOARD_SIZE + 44

FPS = 60


def square_center_local(square):
    """Centro (x, y) de uma casa no espaço LOCAL do tabuleiro.

    python-chess indexa casas como rank*8 + file, com rank 0 = fileira 1 (embaixo).
    Na tela, a fileira 8 fica em cima → a linha visual é (7 - rank).
    """
    f = chess.square_file(square)
    r = chess.square_rank(square)
    col = f
    row = 7 - r
    return (col * SQUARE + SQUARE // 2, row * SQUARE + SQUARE // 2)

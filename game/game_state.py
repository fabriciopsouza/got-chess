"""Estado do jogo: uma casca fina sobre python-chess.

python-chess já sabe TUDO sobre regras (xeque, xeque-mate, roque, en passant,
promoção, afogamento). Não reimplementamos nada disso — só:
  1) guardamos seleção e destinos legais para a UI;
  2) carregamos o NOME temático junto com a peça quando ela anda;
  3) extraímos a informação de captura para disparar a animação certa.
"""
import chess

from . import theme


class GameState:
    def __init__(self):
        self.reset()

    def reset(self):
        self.board = chess.Board()
        self.selected = None
        self.legal_targets = set()
        self.last_move = None                 # (from_sq, to_sq)
        self.status = ""
        # nomes mutáveis, indexados pela casa atual da peça
        self.names = dict(theme.INITIAL_NAMES)
        # tipos capturados, agrupados pela cor que PERDEU a peça
        self.captured = {chess.WHITE: [], chess.BLACK: []}

    # ----- consultas para a UI -------------------------------------------
    def name_at(self, square):
        return self.names.get(square)

    def clear_selection(self):
        self.selected = None
        self.legal_targets = set()

    def select(self, square):
        piece = self.board.piece_at(square)
        if piece is not None and piece.color == self.board.turn:
            self.selected = square
            self.legal_targets = {m.to_square for m in self.board.legal_moves
                                  if m.from_square == square}
        else:
            self.clear_selection()

    # ----- execução de jogada --------------------------------------------
    def try_move(self, to_square):
        """Tenta mover a peça selecionada para `to_square`.

        Retorna um dict com a captura (para animar) ou None. Se o destino não
        for um lance legal, tenta reselecionar lá (troca de peça).
        """
        if self.selected is None:
            return None
        move = self._match_move(self.selected, to_square)
        if move is None:
            self.select(to_square)
            return None

        b = self.board
        capture_info = None
        if b.is_capture(move):
            if b.is_en_passant(move):
                cap_sq = chess.square(chess.square_file(move.to_square),
                                      chess.square_rank(move.from_square))
            else:
                cap_sq = move.to_square
            victim = b.piece_at(cap_sq)
            mover = b.piece_at(move.from_square)
            capture_info = {
                "square": cap_sq,
                "color": victim.color,
                "piece_type": victim.piece_type,
                "capturing_is_dragon": mover.piece_type == chess.KNIGHT,
            }
            self.captured[victim.color].append(victim.piece_type)
            self.names.pop(cap_sq, None)

        # roque move a torre também: carregue o nome dela junto
        if b.is_castling(move):
            rank = chess.square_rank(move.from_square)
            if chess.square_file(move.to_square) == 6:      # lado do rei
                r_from, r_to = chess.square(7, rank), chess.square(5, rank)
            else:                                            # lado da dama
                r_from, r_to = chess.square(0, rank), chess.square(3, rank)
            rn = self.names.pop(r_from, None)
            if rn is not None:
                self.names[r_to] = rn

        # carrega o nome da peça que se move
        name = self.names.pop(move.from_square, None)
        b.push(move)
        if name is not None:
            self.names[move.to_square] = name

        self.last_move = (move.from_square, move.to_square)
        self.clear_selection()
        self._update_status()
        return capture_info

    def _match_move(self, frm, to):
        """Acha o lance legal de `frm` para `to`. Em promoção, prefere a dama."""
        cands = [m for m in self.board.legal_moves
                 if m.from_square == frm and m.to_square == to]
        if not cands:
            return None
        for m in cands:
            if m.promotion == chess.QUEEN:
                return m
        return cands[0]

    def _update_status(self):
        b = self.board
        if b.is_checkmate():
            winner = theme.SIDE_NAME[not b.turn]   # quem deu o mate
            self.status = f"Xeque-mate! {winner} vencem."
        elif b.is_stalemate():
            self.status = "Afogamento — empate."
        elif b.is_insufficient_material():
            self.status = "Empate: material insuficiente."
        elif b.can_claim_threefold_repetition():
            self.status = "Empate possivel (tripla repeticao)."
        elif b.is_check():
            self.status = "Xeque!"
        else:
            self.status = ""

    @property
    def game_over(self):
        return self.board.is_game_over()

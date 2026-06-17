"""Seletor de animações de captura — A POLÍTICA do 'nunca uma só, alternando'.

Esta é a peça de design mais autoral do jogo. O resto do código já está pronto e
chama `EffectSelector.choose(ctx, keys)` a cada captura:

    ctx.capturing_is_dragon  -> bool: quem capturou é um cavalo (dragão)?
    ctx.piece_type           -> tipo da peça capturada (chess.PAWN, ...)
    ctx.captured_color       -> cor de quem perdeu a peça
    keys                     -> lista de chaves disponíveis, ex.:
                                ["fire", "devour", "slash", "shockwave", "blood"]

Deve RETORNAR uma dessas chaves (string).
"""
import random


class EffectSelector:
    def __init__(self):
        # Histórico curto das últimas chaves tocadas — use à vontade na política.
        self.history = []

    def choose(self, ctx, keys):
        # =====================================================================
        # >>> SUA CONTRIBUIÇÃO (5–10 linhas) — implemente a política aqui. <<<
        #
        # Requisito do dono: NUNCA repetir sempre o mesmo efeito; alternar.
        # Trade-offs a considerar:
        #   • Não repetir a ÚLTIMA chave  -> alternância garantida, simples.
        #   • "Bolsa embaralhada" (bag)   -> cada efeito toca 1x antes de repetir
        #                                     = variedade máxima, distribuição justa.
        #   • Ponderar pelo CONTEXTO      -> se ctx.capturing_is_dragon, dar mais
        #                                     peso a "devour"/"fire" (dragão comендo).
        #
        # Dica: atualize self.history (ex.: self.history.append(escolha)) para a
        # próxima chamada conseguir evitar repetição.
        #
        # Fallback ingênuo abaixo: FUNCIONA, mas pode repetir e ignora o tema.
        # Troque-o pela sua lógica.
        # =====================================================================
        choice = random.choice(keys)
        self.history.append(choice)
        return choice

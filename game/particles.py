"""Sistema de partículas mínimo — o tijolo das animações 'procedurais'.

Sem sprites: cada partícula é um círculo translúcido que nasce, se move sob uma
gravidade opcional e desaparece (fade). Fogo, brasas, faíscas e respingos são
todos a MESMA partícula com parâmetros diferentes. Esse é o truque de animação
procedural: poucos primitivos + variação aleatória = riqueza visual.

Unidades: posição em pixels, velocidade em px/s, vida em segundos, dt em segundos.
"""
import pygame


class Particle:
    __slots__ = ("x", "y", "vx", "vy", "life", "max_life",
                 "size", "color", "gravity", "fade")

    def __init__(self, x, y, vx, vy, life, size, color, gravity=0.0, fade=True):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.size = size
        self.color = color
        self.gravity = gravity      # >0 cai, <0 sobe (fogo)
        self.fade = fade

    def update(self, dt):
        self.vy += self.gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

    @property
    def alive(self):
        return self.life > 0

    def draw(self, surf):
        # t vai de 1.0 (nova) a 0.0 (morrendo): controla alpha e encolhimento.
        t = max(0.0, self.life / self.max_life)
        alpha = int(255 * t) if self.fade else 255
        r = max(1, int(self.size * (0.4 + 0.6 * t)))
        glow = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*self.color, alpha), (r, r), r)
        surf.blit(glow, (self.x - r, self.y - r))

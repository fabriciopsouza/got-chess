"""Efeitos de captura (procedurais) + o 'diretor' que os orquestra.

Cada efeito é uma pequena máquina de estado com uma linha do tempo própria
(self.t cresce em segundos) e marca self.done quando termina. O AnimationDirector
guarda os efeitos ativos, propaga o tempo, desenha e administra o 'screen shake'.

São 5 efeitos com caráter distinto — para cumprir o pedido "nunca uma só,
sempre alternando":
    fire      -> FireBurst       (queimando: jato de fogo subindo)
    devour    -> DragonDevour    (devorando: mandíbulas de dragão fechando)
    slash     -> SlashStrike     (golpe: corte de aço + faíscas)
    shockwave -> EmberShockwave  (derrubada: onda de choque + brasas)
    blood     -> BloodSplatter   (impacto: respingo radial)

A ESCOLHA de qual toca a cada captura NÃO está aqui — está em animation_pool.py
(é a peça que você vai escrever).
"""
import math
import random
import pygame

from .config import SQUARE
from .particles import Particle

FIRE_COLORS = [(255, 214, 70), (255, 150, 36), (255, 86, 22), (214, 44, 12)]
SPARK_COLORS = [(255, 255, 214), (255, 224, 150), (205, 214, 235)]


# ---------------------------------------------------------------------------
# Contexto de uma captura — tudo que um efeito precisa saber sobre o golpe.
# ---------------------------------------------------------------------------
class CaptureContext:
    __slots__ = ("cx", "cy", "captured_color", "piece_type", "capturing_is_dragon")

    def __init__(self, cx, cy, captured_color, piece_type, capturing_is_dragon):
        self.cx = cx
        self.cy = cy
        self.captured_color = captured_color
        self.piece_type = piece_type
        self.capturing_is_dragon = capturing_is_dragon  # quem captura é um cavalo?


# ---------------------------------------------------------------------------
# Efeitos
# ---------------------------------------------------------------------------
class Effect:
    def __init__(self):
        self.done = False

    def update(self, dt):
        ...

    def draw(self, surf):
        ...


class FireBurst(Effect):
    """Queimando: dezenas de partículas de fogo sobem e se apagam."""

    def __init__(self, cx, cy):
        super().__init__()
        self.t = 0.0
        self.dur = 0.95
        self.particles = []
        for _ in range(48):
            ang = -math.pi / 2 + random.uniform(-0.7, 0.7)
            spd = random.uniform(60, 210)
            self.particles.append(Particle(
                cx + random.uniform(-14, 14), cy + random.uniform(-6, 16),
                math.cos(ang) * spd, math.sin(ang) * spd,
                life=random.uniform(0.4, 0.9), size=random.uniform(5, 13),
                color=random.choice(FIRE_COLORS), gravity=-45))

    def update(self, dt):
        self.t += dt
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.alive]
        if self.t >= self.dur and not self.particles:
            self.done = True

    def draw(self, surf):
        for p in self.particles:
            p.draw(surf)


class DragonDevour(Effect):
    """Devorando: duas mandíbulas (triângulos) fecham sobre a casa, dão o bote
    (flash + tremor) e cospem brasas."""

    def __init__(self, cx, cy, director):
        super().__init__()
        self.cx, self.cy = cx, cy
        self.director = director
        self.t = 0.0
        self.dur = 0.78
        self.close_t = 0.40        # tempo até as mandíbulas se fecharem
        self.half = SQUARE * 0.56
        self.snapped = False
        self.embers = []

    def update(self, dt):
        self.t += dt
        if self.t >= self.close_t and not self.snapped:
            self.snapped = True
            self.director.add_shake(11)
            for _ in range(30):
                ang = random.uniform(0, 2 * math.pi)
                spd = random.uniform(80, 230)
                self.embers.append(Particle(
                    self.cx, self.cy, math.cos(ang) * spd, math.sin(ang) * spd,
                    life=random.uniform(0.3, 0.7), size=random.uniform(4, 9),
                    color=random.choice(FIRE_COLORS), gravity=200))
        for p in self.embers:
            p.update(dt)
        self.embers = [p for p in self.embers if p.alive]
        if self.t >= self.dur and not self.embers:
            self.done = True

    def draw(self, surf):
        prog = min(1.0, self.t / self.close_t)
        gap = self.half * (1.0 - prog)
        jaw = (38, 12, 8)
        cx, cy = self.cx, self.cy
        upper = [(cx - self.half, cy - self.half),
                 (cx + self.half, cy - self.half), (cx, cy - gap)]
        lower = [(cx - self.half, cy + self.half),
                 (cx + self.half, cy + self.half), (cx, cy + gap)]
        pygame.draw.polygon(surf, jaw, upper)
        pygame.draw.polygon(surf, jaw, lower)
        if self.snapped:
            t2 = max(0.0, 1.0 - (self.t - self.close_t) / 0.32)
            if t2 > 0:
                s = pygame.Surface((SQUARE * 2, SQUARE * 2), pygame.SRCALPHA)
                pygame.draw.circle(s, (255, 200, 90, int(190 * t2)),
                                   (SQUARE, SQUARE), int(SQUARE * 0.72))
                surf.blit(s, (cx - SQUARE, cy - SQUARE))
        for p in self.embers:
            p.draw(surf)


class SlashStrike(Effect):
    """Golpe: um corte de aço diagonal varre a casa e estilhaça faíscas."""

    def __init__(self, cx, cy, director):
        super().__init__()
        self.cx, self.cy = cx, cy
        self.director = director
        self.t = 0.0
        self.dur = 0.5
        self.sparks = []
        self.spawned = False

    def update(self, dt):
        self.t += dt
        if self.t >= 0.12 and not self.spawned:
            self.spawned = True
            self.director.add_shake(6)
            for _ in range(24):
                ang = random.uniform(0, 2 * math.pi)
                spd = random.uniform(120, 270)
                self.sparks.append(Particle(
                    self.cx, self.cy, math.cos(ang) * spd, math.sin(ang) * spd,
                    life=random.uniform(0.2, 0.45), size=random.uniform(2, 5),
                    color=random.choice(SPARK_COLORS), gravity=140))
        for p in self.sparks:
            p.update(dt)
        self.sparks = [p for p in self.sparks if p.alive]
        if self.t >= self.dur and not self.sparks:
            self.done = True

    def draw(self, surf):
        L = SQUARE * 0.78
        reveal = min(1.0, self.t / 0.18)
        alpha = 255 if self.t <= 0.18 else int(255 * max(0.0, 1 - (self.t - 0.18) / 0.3))
        if alpha > 0:
            s = pygame.Surface((SQUARE * 2, SQUARE * 2), pygame.SRCALPHA)
            o = SQUARE  # origem local da superfície
            x0, y0 = o - L, o - L
            ex, ey = o - L + 2 * L * reveal, o - L + 2 * L * reveal
            pygame.draw.line(s, (255, 255, 235, alpha), (x0, y0), (ex, ey), 6)
            surf.blit(s, (self.cx - SQUARE, self.cy - SQUARE))
        for p in self.sparks:
            p.draw(surf)


class EmberShockwave(Effect):
    """Derrubada: anéis de choque se expandem com tremor e uma chuva de brasas."""

    def __init__(self, cx, cy, director):
        super().__init__()
        self.cx, self.cy = cx, cy
        self.t = 0.0
        self.dur = 0.7
        director.add_shake(8)
        self.embers = []
        for _ in range(26):
            ang = random.uniform(0, 2 * math.pi)
            spd = random.uniform(70, 200)
            self.embers.append(Particle(
                cx, cy, math.cos(ang) * spd, math.sin(ang) * spd,
                life=random.uniform(0.3, 0.65), size=random.uniform(3, 8),
                color=random.choice(FIRE_COLORS), gravity=220))

    def update(self, dt):
        self.t += dt
        for p in self.embers:
            p.update(dt)
        self.embers = [p for p in self.embers if p.alive]
        if self.t >= self.dur and not self.embers:
            self.done = True

    def draw(self, surf):
        for i, delay in enumerate((0.0, 0.12)):
            tt = self.t - delay
            if tt <= 0:
                continue
            prog = min(1.0, tt / 0.45)
            radius = int(SQUARE * 0.2 + SQUARE * 0.75 * prog)
            alpha = int(200 * (1 - prog))
            if alpha <= 0:
                continue
            s = pygame.Surface((radius * 2 + 4, radius * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 150, 50, alpha),
                               (radius + 2, radius + 2), radius, 4)
            surf.blit(s, (self.cx - radius - 2, self.cy - radius - 2))
        for p in self.embers:
            p.draw(surf)


class BloodSplatter(Effect):
    """Impacto: respingo radial escuro + cinzas — o baque seco da derrubada."""

    def __init__(self, cx, cy, director):
        super().__init__()
        self.t = 0.0
        self.dur = 0.55
        director.add_shake(5)
        self.particles = []
        palette = [(150, 22, 22), (110, 12, 12), (70, 66, 64)]
        for _ in range(30):
            ang = random.uniform(0, 2 * math.pi)
            spd = random.uniform(60, 190)
            self.particles.append(Particle(
                cx, cy, math.cos(ang) * spd, math.sin(ang) * spd,
                life=random.uniform(0.25, 0.55), size=random.uniform(3, 8),
                color=random.choice(palette), gravity=260))

    def update(self, dt):
        self.t += dt
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.alive]
        if self.t >= self.dur and not self.particles:
            self.done = True

    def draw(self, surf):
        for p in self.particles:
            p.draw(surf)


# ---------------------------------------------------------------------------
# Fábricas: mapeiam uma CHAVE de efeito -> instância pronta para o contexto.
# O seletor (animation_pool) decide a chave; aqui só construímos.
# ---------------------------------------------------------------------------
def _fire(ctx, director):
    return FireBurst(ctx.cx, ctx.cy)


def _devour(ctx, director):
    return DragonDevour(ctx.cx, ctx.cy, director)


def _slash(ctx, director):
    return SlashStrike(ctx.cx, ctx.cy, director)


def _shockwave(ctx, director):
    return EmberShockwave(ctx.cx, ctx.cy, director)


def _blood(ctx, director):
    return BloodSplatter(ctx.cx, ctx.cy, director)


EFFECT_FACTORIES = {
    "fire": _fire,
    "devour": _devour,
    "slash": _slash,
    "shockwave": _shockwave,
    "blood": _blood,
}
EFFECT_KEYS = ["fire", "devour", "slash", "shockwave", "blood"]


# ---------------------------------------------------------------------------
# Diretor: dono dos efeitos ativos e do tremor de tela.
# ---------------------------------------------------------------------------
class AnimationDirector:
    def __init__(self):
        self.effects = []
        self.shake = 0.0

    def spawn(self, effect):
        self.effects.append(effect)

    def add_shake(self, amount):
        self.shake = max(self.shake, float(amount))

    def update(self, dt):
        for e in self.effects:
            e.update(dt)
        self.effects = [e for e in self.effects if not e.done]
        self.shake = max(0.0, self.shake - dt * 45)

    def draw(self, surf):
        for e in self.effects:
            e.draw(surf)

    def shake_offset(self):
        if self.shake <= 0.3:
            return (0, 0)
        return (random.uniform(-self.shake, self.shake),
                random.uniform(-self.shake, self.shake))

    def clear(self):
        self.effects.clear()
        self.shake = 0.0

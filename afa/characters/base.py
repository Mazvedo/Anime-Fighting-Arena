"""CharacterData + fábricas de golpes básicos.

Para criar um personagem novo:
  1. crie characters/<id>.py com uma função build() que devolva CharacterData;
  2. adicione uma linha em characters/roster.py.
Nenhum sistema central precisa ser alterado."""
from dataclasses import dataclass, field
from typing import Dict

from attacks import AttackData


@dataclass
class CharacterData:
    id: str
    name: str
    anime: str
    title: str = ""
    accent: tuple = (255, 200, 60)
    max_health: int = 1800
    walk_speed: float = 152.0
    back_speed: float = 124.0
    dash_speed: float = 395.0
    dash_frames: int = 15
    backdash_speed: float = 330.0
    backdash_frames: int = 19
    backdash_invuln: int = 10
    jump_velocity: float = 475.0
    jump_forward: float = 135.0
    jump_back: float = 115.0
    gravity: float = 1150.0
    pushbox_w: float = 34.0
    stand_h: float = 78.0
    crouch_h: float = 48.0
    air_h: float = 60.0
    moves: Dict[str, AttackData] = field(default_factory=dict)
    rig: dict = field(default_factory=dict)        # aparência (sprites procedurais)
    poses: dict = field(default_factory=dict)      # poses próprias por slot
    ai: dict = field(default_factory=dict)         # perfil de IA (Etapa 4)

    def __post_init__(self):
        for slot, mv in self.moves.items():
            mv.slot = slot


def light_punch(**kw):
    p = dict(name="Soco Fraco", startup=4, active=3, recovery=7, damage=30,
             hitbox=(12, 62, 30, 14), level="high", hitstun=15, blockstun=11,
             knockback=90, hitstop=6, cancels=("lp", "lk", "hv", "sp", "sk", "ult"),
             max_repeat=2, spark="light")
    p.update(kw)
    return AttackData(**p)


def light_kick(**kw):
    p = dict(name="Chute Fraco", startup=5, active=3, recovery=9, damage=36,
             hitbox=(10, 40, 38, 16), level="mid", hitstun=17, blockstun=12,
             knockback=100, hitstop=6, cancels=("lk", "hv", "sp", "sk", "ult"),
             max_repeat=2, spark="light")
    p.update(kw)
    return AttackData(**p)


def heavy(**kw):
    p = dict(name="Ataque Forte", startup=10, active=4, recovery=17, damage=82,
             hitbox=(10, 66, 40, 22), level="mid", hitstun=24, blockstun=16,
             knockback=180, block_knockback=190, hitstop=10, move_vx=60,
             cancels=("sp", "sk", "ult"), spark="medium", shake=0.3)
    p.update(kw)
    return AttackData(**p)


def crouch_light_punch(**kw):
    p = dict(name="Soco Agachado", startup=4, active=3, recovery=8, damage=26,
             hitbox=(10, 38, 32, 14), level="mid", hitstun=15, blockstun=11,
             knockback=80, hitstop=6, cancels=("lp", "lk", "hv", "sp", "sk", "ult"),
             max_repeat=2, spark="light")
    p.update(kw)
    return AttackData(**p)


def crouch_light_kick(**kw):
    p = dict(name="Rasteira Fraca", startup=6, active=3, recovery=10, damage=32,
             hitbox=(12, 36, 76, 34), level="low", hitstun=17, blockstun=12,
             knockback=95, hitstop=6, cancels=("lk", "hv", "sp", "sk", "ult"),
             max_repeat=2, spark="light")
    p.update(kw)
    return AttackData(**p)


def crouch_heavy(**kw):
    p = dict(name="Golpe Ascendente", startup=8, active=4, recovery=22, damage=78,
             hitbox=(6, 84, 30, 52), level="mid", hitstun=20, blockstun=14,
             knockback=60, hitstop=10, launch=(70, 380), cancels=("sp", "sk", "ult"),
             spark="heavy", shake=0.4)
    p.update(kw)
    return AttackData(**p)


def air_light_punch(**kw):
    p = dict(name="Soco Aéreo", startup=4, active=6, recovery=8, damage=34,
             hitbox=(8, 56, 34, 24), level="overhead", hitstun=18, blockstun=12,
             knockback=80, hitstop=6, spark="light", land_lag=4)
    p.update(kw)
    return AttackData(**p)


def air_light_kick(**kw):
    p = dict(name="Chute Aéreo", startup=5, active=7, recovery=9, damage=40,
             hitbox=(4, 44, 40, 26), level="overhead", hitstun=19, blockstun=13,
             knockback=90, hitstop=7, spark="light", land_lag=5)
    p.update(kw)
    return AttackData(**p)


def air_heavy(**kw):
    p = dict(name="Golpe Aéreo Forte", startup=9, active=7, recovery=12, damage=76,
             hitbox=(6, 50, 40, 36), level="overhead", hitstun=24, blockstun=16,
             knockback=140, hitstop=10, knockdown=True, launch=(150, -120),
             spark="medium", shake=0.3, land_lag=7)
    p.update(kw)
    return AttackData(**p)


def throw(**kw):
    p = dict(name="Arremesso", startup=5, active=2, recovery=40, damage=115,
             is_throw=True, throw_range=44, throw_release=16, launch=(230, 250),
             spark="heavy")
    p.update(kw)
    return AttackData(**p)

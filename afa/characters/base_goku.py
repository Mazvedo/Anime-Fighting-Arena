"""Goku (Forma Base) - Mesmo moveset do Goku SSJ1, com menos vida, menos dano e cabelo próprio impecável."""
import copy
from characters import goku as _goku_ssj1_mod
from characters.base import CharacterData


def build():
    ssj1 = _goku_ssj1_mod.build()
    moves = {}
    for slot, mv in ssj1.moves.items():
        m_copy = copy.copy(mv)
        if getattr(m_copy, "damage", 0):
            m_copy.damage = max(1, int(round(m_copy.damage * 0.84)))
        if getattr(m_copy, "projectile", None) is not None:
            p_copy = copy.copy(m_copy.projectile)
            if getattr(p_copy, "damage", 0):
                p_copy.damage = max(1, int(round(p_copy.damage * 0.84)))
            m_copy.projectile = p_copy
        moves[slot] = m_copy

    rig = dict(ssj1.rig)
    rig.update(
        skin=(246, 194, 154),
        hair=(24, 24, 34),
        hair_style="base_goku",
        eye=(24, 22, 30),
        base_goku_attire=True,
        aura=(235, 246, 255),
    )

    return CharacterData(
        id="base_goku",
        name="Goku Base",
        anime="Dragon Ball",
        title="Forma Base · Guerreiro Saiyajin",
        accent=(255, 150, 35),
        moves=moves,
        rig=rig,
        walk_speed=ssj1.walk_speed,
        jump_velocity=ssj1.jump_velocity,
        max_health=1420,
    )

"""Vegeta (Forma Base) - Mesmo moveset do Vegeta SSJ1, com menos vida, menos dano e visual da forma base."""
import copy
from characters import vegeta as _vegeta_ssj1_mod
from characters.base import CharacterData


def build():
    ssj1 = _vegeta_ssj1_mod.build()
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
        skin=(244, 196, 156),
        hair=(24, 24, 34),
        hair_style="vegeta",
        eye=(24, 22, 30),
        base_vegeta_attire=True,
        vegeta_blue_attire=True,
        torso=(28, 76, 198),
        under=(28, 76, 198),
        belt=(236, 188, 46),
        arm_up=(28, 76, 198),
        arm_lo=(28, 76, 198),
        glove=(242, 244, 250),
        leg_up=(28, 76, 198),
        leg_lo=(28, 76, 198),
        boot=(242, 244, 250),
        armor=dict(color=(242, 244, 250), shoulder=(236, 188, 46)),
        aura=(215, 235, 255),
        canvas_w=180,
    )

    return CharacterData(
        id="base_vegeta",
        name="Vegeta Base",
        anime="Dragon Ball",
        title="Forma Base · Príncipe dos Saiyajins",
        accent=(56, 118, 235),
        moves=moves,
        rig=rig,
        walk_speed=ssj1.walk_speed,
        jump_velocity=ssj1.jump_velocity,
        max_health=1380,
    )

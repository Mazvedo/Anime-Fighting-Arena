"""Freeza Forma Final (Final Form Frieza) - Moveset do Freeza Dourado com menos vida e dano e visual clássico branco e roxo."""
import copy
from characters import golden_frieza as _golden_mod
from characters.base import CharacterData


def build():
    gf = _golden_mod.build()
    dmg_mult = 0.84

    moves = {}
    for slot, mv in gf.moves.items():
        m_copy = copy.copy(mv)
        if getattr(m_copy, "damage", 0):
            m_copy.damage = max(1, int(round(m_copy.damage * dmg_mult)))
        if getattr(m_copy, "projectile", None) is not None:
            p_copy = copy.copy(m_copy.projectile)
            if getattr(p_copy, "damage", 0):
                p_copy.damage = max(1, int(round(p_copy.damage * dmg_mult)))
            m_copy.projectile = p_copy
        moves[slot] = m_copy

    rig = dict(gf.rig)
    rig.pop("golden_frieza_attire", None)
    rig.pop("golden_aura", None)
    rig.update(
        skin=(236, 240, 244),
        hair=(236, 240, 244),
        eye=(220, 32, 48),
        final_form_frieza_attire=True,
        torso=(236, 240, 244),
        under=(212, 218, 226),
        belt=(236, 240, 244),
        arm_up=(236, 240, 244),
        arm_lo=(236, 240, 244),
        glove=None,
        leg_up=(236, 240, 244),
        leg_lo=(236, 240, 244),
        boot=(236, 240, 244),
        armor=None,
        aura=(168, 72, 224),
        canvas_w=176,
    )

    return CharacterData(
        id="final_form_frieza",
        name="Freeza Forma Final",
        anime="Dragon Ball Z",
        title="Tirano do Universo · Forma Final",
        accent=(168, 72, 224),
        moves=moves,
        rig=rig,
        poses=dict(gf.poses),
        walk_speed=gf.walk_speed,
        back_speed=gf.back_speed,
        dash_speed=gf.dash_speed,
        jump_velocity=gf.jump_velocity,
        max_health=1580,
    )

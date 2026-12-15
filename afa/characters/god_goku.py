"""Goku Super Saiyajin God - Moveset do Goku Blue sem Kaioken, com ataque que paralisa por 3s com aura vermelha e ordem Base < SSJ1 < God < Blue."""
import copy
from characters import goku_blue as _goku_blue_mod
from characters.base import CharacterData


def P(**kw):
    return kw


def build():
    blue = _goku_blue_mod.build()
    dmg_mult = 1.08 / 1.16
    moves = {}
    for slot, mv in blue.moves.items():
        if slot == "sk_ult":
            m_copy = copy.copy(mv)
            m_copy.name = "God Bind: Red Aura"
            m_copy.damage = max(1, int(round((mv.damage or 75) * dmg_mult)))
            m_copy.hitbox = (14, 84, 108, 56)
            m_copy.projectile = None
            m_copy.god_paralyze_ticks = 180
            m_copy.hitstun = 180
            m_copy.blockstun = 20
            m_copy.knockback = 0.0
            m_copy.block_knockback = 140.0
            m_copy.launch = None
            m_copy.knockdown = False
            m_copy.spark = "ultimate"
            m_copy.shake = 0.85
            m_copy.flash = True
            moves[slot] = m_copy
            continue

        m_copy = copy.copy(mv)
        if getattr(m_copy, "damage", 0):
            m_copy.damage = max(1, int(round(m_copy.damage * dmg_mult)))
        if getattr(m_copy, "projectile", None) is not None:
            p_copy = copy.copy(m_copy.projectile)
            if getattr(p_copy, "damage", 0):
                p_copy.damage = max(1, int(round(p_copy.damage * dmg_mult)))
            m_copy.projectile = p_copy
        moves[slot] = m_copy

    poses = dict(blue.poses)
    poses["sk_ult"] = [
        P(lean=-8, arm_f=(65, 130), arm_b=(55, 120)),
        P(lean=20, hip=(3, 0), arm_f=(89, 90), stretch_f=1.24),
        P(lean=20, hip=(3, 0), arm_f=(89, 90), stretch_f=1.24),
        P(lean=8),
    ]

    rig = dict(blue.rig)
    rig.update(
        skin=(244, 194, 156),
        hair=(226, 36, 68),
        hair_style="goku",
        eye=(235, 32, 62),
        goku_blue_attire=True,
        aura=(235, 42, 68),
    )

    return CharacterData(
        id="god_goku",
        name="Goku God",
        anime="Dragon Ball Super",
        title="Super Saiyajin God · Paralisia Escarlate",
        accent=(235, 45, 72),
        moves=moves,
        rig=rig,
        poses=poses,
        walk_speed=blue.walk_speed,
        back_speed=blue.back_speed,
        dash_speed=blue.dash_speed,
        jump_velocity=blue.jump_velocity,
        max_health=1680,
    )

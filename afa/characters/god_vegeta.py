"""Vegeta Super Saiyajin God - Moveset do Vegeta Blue com Prominence Flash (rajada avermelhada/laranja no L+I) e ordem Base < SSJ1 < God < Blue."""
import copy
from attacks import ProjectileData
from characters import vegeta_blue as _vegeta_blue_mod
from characters.base import CharacterData


def P(**kw):
    return kw


PROMINENCE_BEAM_COLORS = ((255, 195, 110), (235, 48, 24))


def build():
    blue = _vegeta_blue_mod.build()
    dmg_mult = 1.07 / 1.15

    prominence_flash_beam = ProjectileData(
        name="Prominence Flash",
        damage=max(1, int(round(38 * dmg_mult))),
        speed=0.0,
        size=(760, 86),
        spawn=(36, 48),
        lifetime=78,
        power=10,
        kind="beam",
        colors=PROMINENCE_BEAM_COLORS,
        hitstun=20,
        blockstun=14,
        knockback=36,
        block_knockback=28,
        hitstop=2,
        rehit=4,
        extend_speed=3600.0,
        knockdown=True,
        launch=(395, 295),
        spark="ultimate",
        shake=1.15,
        flash=True,
        scaling_floor=0.72,
        chip=0.06,
    )

    moves = {}
    for slot, mv in blue.moves.items():
        m_copy = copy.copy(mv)
        if getattr(m_copy, "damage", 0):
            m_copy.damage = max(1, int(round(m_copy.damage * dmg_mult)))
        if getattr(m_copy, "projectile", None) is not None:
            p_copy = copy.copy(m_copy.projectile)
            if getattr(p_copy, "damage", 0):
                p_copy.damage = max(1, int(round(p_copy.damage * dmg_mult)))
            m_copy.projectile = p_copy
        moves[slot] = m_copy

    if "sp_ult" in moves:
        pf_mv = copy.copy(moves["sp_ult"])
        pf_mv.name = "Prominence Flash"
        pf_mv.projectile = prominence_flash_beam
        moves["sp_ult"] = pf_mv

    poses = dict(blue.poses)
    poses["sp_ult"] = [
        P(lean=-10, arm_f=(52, 145), arm_b=(48, 140)),
        P(lean=20, hip=(4, 0), arm_f=(89, 90), arm_b=(84, 89)),
        P(lean=20, hip=(4, 0), arm_f=(89, 90), arm_b=(84, 89)),
        P(lean=10),
    ]

    rig = dict(blue.rig)
    rig.update(
        skin=(244, 196, 156),
        hair=(226, 36, 68),
        hair_style="vegeta",
        eye=(235, 32, 62),
        vegeta_blue_attire=True,
        aura=(235, 42, 68),
    )

    return CharacterData(
        id="god_vegeta",
        name="Vegeta God",
        anime="Dragon Ball Super",
        title="Super Saiyajin God · Prominence Flash",
        accent=(235, 45, 72),
        moves=moves,
        rig=rig,
        poses=poses,
        walk_speed=blue.walk_speed,
        back_speed=blue.back_speed,
        dash_speed=blue.dash_speed,
        jump_velocity=blue.jump_velocity,
        max_health=1620,
    )

"""Gohan Místico (Ultimate Gohan) - Moveset do Gohan Beast com menos vida e dano, Masenko Gigante no lugar do Makankosappo e contorno branco fino e opaco."""
import copy
from attacks import ProjectileData
from characters import gohan_beast as _beast_mod
from characters.base import CharacterData


def P(**kw):
    return kw


GIANT_MASENKO_COLORS = ((255, 250, 195), (255, 148, 28))


def build():
    beast = _beast_mod.build()
    dmg_mult = 0.84

    giant_masenko_proj = ProjectileData(
        name="Masenko Gigante",
        damage=max(1, int(round(68 * dmg_mult))),
        speed=0.0,
        size=(780, 128),
        spawn=(44, 54),
        lifetime=76,
        power=10,
        kind="beam",
        colors=GIANT_MASENKO_COLORS,
        hitstun=22,
        blockstun=15,
        knockback=48,
        block_knockback=38,
        hitstop=3,
        rehit=4,
        extend_speed=3900.0,
        knockdown=True,
        launch=(420, 315),
        spark="ultimate",
        shake=1.25,
        flash=True,
        scaling_floor=0.72,
        chip=0.06,
    )

    moves = {}
    for slot, mv in beast.moves.items():
        m_copy = copy.copy(mv)
        if slot == "sk_ult":
            m_copy.name = "Masenko Gigante"
            m_copy.projectile = giant_masenko_proj
            m_copy.damage = 0
            m_copy.hitbox = None
            moves[slot] = m_copy
            continue

        if getattr(m_copy, "damage", 0):
            m_copy.damage = max(1, int(round(m_copy.damage * dmg_mult)))
        if getattr(m_copy, "projectile", None) is not None:
            p_copy = copy.copy(m_copy.projectile)
            if "makankosappo" in (p_copy.name or "").lower():
                p_copy = copy.copy(giant_masenko_proj)
            elif getattr(p_copy, "damage", 0):
                p_copy.damage = max(1, int(round(p_copy.damage * dmg_mult)))
            m_copy.projectile = p_copy
        moves[slot] = m_copy

    poses = dict(beast.poses)
    poses["sk_ult"] = [
        P(lean=-10, arm_f=(168, 174), arm_b=(162, 170), mystic_masenko_charge=True),
        P(lean=22, hip=(4, 0), arm_f=(90, 90), stretch_f=1.28, mystic_masenko_charge=True),
        P(lean=22, hip=(4, 0), arm_f=(90, 90), stretch_f=1.28, mystic_masenko_charge=True),
        P(lean=10),
    ]

    rig = dict(beast.rig)
    rig.pop("gohan_beast_attire", None)
    rig.pop("beast_aura", None)
    rig.update(
        skin=(244, 196, 158),
        hair=(24, 24, 34),
        hair_style="mystic_gohan",
        eye=(24, 22, 30),
        mystic_gohan_attire=True,
        ssj1_classic_gi=True,
        blue_tone=(28, 66, 174),
        orange_tone=(242, 114, 24),
        torso=(242, 114, 24),
        under=(242, 114, 24),
        belt=(28, 66, 174),
        arm_up=(28, 66, 174),
        arm_lo=(244, 196, 158),
        glove=None,
        leg_up=(242, 114, 24),
        leg_lo=(242, 114, 24),
        boot=(28, 66, 174),
        armor=None,
        aura=(235, 245, 255),
        canvas_w=180,
    )

    return CharacterData(
        id="mystic_gohan",
        name="Gohan Místico",
        anime="Dragon Ball Z",
        title="Potencial Despertado · Masenko Gigante",
        accent=(245, 165, 45),
        moves=moves,
        rig=rig,
        poses=poses,
        walk_speed=beast.walk_speed,
        back_speed=beast.back_speed,
        dash_speed=beast.dash_speed,
        jump_velocity=beast.jump_velocity,
        max_health=1650,
    )

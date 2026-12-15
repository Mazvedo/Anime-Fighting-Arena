"""Joseph Joestar - tricky Hamon fighter inspired by the reference MUGEN video."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData

BASE = dict(
    lean=-1,
    head=(0, 0),
    hip=(0, 0),
    leg_f=(20, -3),
    leg_b=(-26, -10),
    arm_f=(22, 120),
    arm_b=(-25, 112),
)

ROWS = [
    ('lp','Quick Jab','punch',1),('lk','Front Kick','kick',1),('hv','Upper Trick','rise',2),('sp','Clacker Volley','clacker',4),('sk','Tommy Gun Burst','gun',7),('ult','Hamon Shoulder Rush','wave',8),
    ('f_lp','Sneaky Jab','dashpunch',1),('f_lk','Sliding Kick','kick',2),('f_hv','Rope Trick Rush','rush',5),('f_sp','Clacker Boomerang','clacker',5),('f_sk','Tommy Gun Sweep','gun',9),('f_ult','Hamon Beatdown','superrush',18),
    ('cr_lp','Low Jab','punch',1),('cr_lk','Leg Sweep','kick',1),('cr_hv','Rising Knee','rise',2),('cr_sp','Low Clacker Toss','clacker',4),('cr_sk','Counter Stance','orbit',4),('cr_ult','Ground Ripple Burst','pillar',10),
    ('air_lp','Air Jab','punch',1),('air_lk','Flying Kick','kick',1),('air_hv','Aerial Knee','rise',2),('air_d_hv','Falling Crusher','slam',3),('air_sp','Air Clacker Toss','clacker',4),('air_sk','Air Gun Burst','gun',6),('air_ult','Sky Ripple Dive','wave',10),
    ('air_d_lp','Downward Jab','punch',1),('air_d_lk','Downward Kick','kick',2),('air_d_sp','Falling Clacker Ring','clacker',4),('air_d_sk','Dive Rush','rush',7),('air_d_ult','Overdrive Descent','pillar',12),('throw','Mind Game Throw','orbit',2),
    ('sp_ult','Your Next Line...!','superrush',30),('sk_ult','Clacker Boomerang Storm','superwave',24),('hv_ult','Hamon Trick Finale','pillar',16),('air_sp_ult','Aerial Trick Barrage','superrush',20),('air_sk_ult','Air Clacker Storm','superwave',22),('air_hv_ult','Joseph Dive Breaker','orbit',14),
]
ALIASES = {'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBOS = {
    'combo_lp_1':('Quick Jab','punch',1),
    'combo_lp_2':('Backfist','punch',1),
    'combo_lp_3':('Knee Feint','kick',1),
    'combo_lp_4':('Upper Trick','rise',1),
    'combo_lk_1':('Front Kick','kick',1),
    'combo_lk_2':('Roundhouse Kick','kick',1),
    'combo_lk_3':('Sweep Finish','kick',1),
}
TABLE = {r[0]: r[1:] for r in ROWS}

def spec(slot):
    return COMBOS[slot] if slot in COMBOS else TABLE[ALIASES.get(slot, slot)]


def _proj(name, damage, width=110, speed=340, life=26, heavy=False, ultimate=False, gun=False):
    colors = ((255, 248, 212), (255, 224, 90)) if not gun else ((255, 240, 215), (255, 180, 70))
    kind = 'beam' if gun or heavy or ultimate else 'ball'
    return ProjectileData(
        name=name,
        damage=damage,
        speed=speed,
        size=(width, 32 if gun else 44 if not heavy else 58),
        spawn=(46, 82),
        lifetime=life,
        power=2 if not ultimate else 3,
        kind=kind,
        colors=colors,
        hitstun=18 if gun else 20 if not ultimate else 28,
        blockstun=12 if gun else 14 if not ultimate else 20,
        knockback=120 if gun else 165 if not ultimate else 240,
        block_knockback=105 if gun else 135 if not ultimate else 210,
        hitstop=5 if gun else 7 if not ultimate else 10,
        launch=(130, 130) if gun else (160, 170) if heavy or ultimate else None,
        knockdown=heavy or ultimate,
        spark='heavy' if heavy or gun else 'medium',
        shake=0.18 if gun else 0.15 if not ultimate else 0.45,
        flash=ultimate,
        rehit=3 if gun and ultimate else 0 if not ultimate else 4,
        extend_speed=220 if heavy or ultimate or gun else 0,
    )


def animation(slot, u, m):
    _, style, hits = spec(slot)
    u = max(0.0, min(1.0, u))
    air = slot.startswith('air_') or slot == 'd_air_hv'
    low = slot.startswith(('cr_', 'air_d_'))
    active = 1/3 <= u < 2/3
    q = max(0.0, min(1.0, (u - 1/3) * 3))
    power = max(0.0, min(1.0, u * 6, (1 - u) * 6))
    phase = q * max(1, m.active)
    sway = math.sin(u * math.tau)
    settle = math.sin(q * math.pi) if active else 0.0
    rush = style in ('rush', 'superrush', 'superwave', 'gun')
    kick = style == 'kick'
    stationary = style in ('wave', 'pillar', 'orbit', 'superwave', 'clacker')
    p = dict(
        BASE,
        ground=not air,
        lean=(18 if style in ('dash','dashpunch') else -8 if stationary else 7) * power + (1.6 * sway if not stationary else 0.5 * sway),
        head=(0.7 * sway, -0.6 * power - 0.7 * settle),
        hip=(3.0 * power + 1.1 * settle, 0.6 * settle),
        arm_f=(25 + 13 * power + 4 * settle, 118 - 2 * settle),
        arm_b=(-24 - 2 * settle, 112 + 1.2 * settle),
        sp_hover_x=22 + 12 * power,
        sp_hover_y=-18 - 2 * settle,
        sp_punch=active and style not in ('kick', 'wave', 'pillar', 'orbit', 'superwave', 'clacker', 'gun'),
        sp_kick=active and kick,
        ora_barrage=active and rush and style != 'gun',
        sp_ext=9 + 6 * power,
        sp_kick_ext=12 * power,
        ora_phase=phase * 0.75,
        j_power=power,
        j_style=style,
        j_phase=phase,
        j_active=active,
        j_u=u,
    )
    if low:
        p.update(hip=(2, 8), leg_f=(60, -28), leg_b=(-36, -24), sp_hover_y=-8)
    if air:
        p.update(leg_f=(40, -34), leg_b=(-32, -46))
    if style in ('rise', 'pillar'):
        p.update(sp_hover_y=-28, arm_f=(58, 150), lean=-11)
    if style == 'slam':
        p.update(sp_hover_y=-4, lean=18, arm_f=(52, 40))
    if style in ('wave', 'superwave', 'orbit'):
        p.update(arm_f=(76, 94), arm_b=(-32, 138), sp_hover_x=34)
    if style == 'clacker':
        p.update(arm_f=(84, 80), arm_b=(-46, 152), sp_hover_x=38, sp_hover_y=-24, lean=-6)
    if style == 'gun':
        p.update(arm_f=(94, 86), arm_b=(64, 142), lean=10, sp_hover_x=30, head=(0.9 * sway, -0.7 * power - 0.4 * settle), hip=(3.2 * power, 0.2))
    if style == 'dashpunch':
        p.update(arm_f=(70, 108), leg_f=(34, -3), leg_b=(-36, -8), lean=14)
    return p


def build():
    moves = {}
    poses = {}
    for slot, name, style, hits in ROWS:
        air = slot.startswith('air_')
        low = slot.startswith('cr_') and slot.endswith(('lp', 'lk', 'sp'))
        cost = 75 if slot.endswith(('sp_ult', 'sk_ult', 'hv_ult')) else 50 if slot.endswith('ult') else 25 if slot.endswith(('sp', 'sk')) else 0
        gap = 2 if hits >= 24 else 4 if hits >= 8 else 5
        start = 10 if cost >= 50 else 7 if cost else 5
        rec = 24 if cost >= 50 else 14 if cost else 9
        active = (hits - 1) * gap + 1 if hits > 1 else 5
        reach = 170 if cost else 110
        if style in ('hamon', 'wave', 'superwave', 'pillar', 'orbit', 'clacker'):
            reach = 230
        damage = 5 if hits >= 24 else 8 if hits >= 16 else 16 if hits >= 8 else 28 if hits > 1 else 56
        adv = 280 if style in ('dash', 'dashpunch') and not air else 0
        proj = None
        proj_frame = 0
        if style == 'clacker':
            proj = _proj(name + ' Clacker', 24 if cost == 0 else 34, width=90 if cost == 0 else 120, speed=340 if not air else 300, heavy=cost>0)
            proj_frame = max(2, start // 2)
        elif style == 'wave':
            proj = _proj(name + ' Ripple', 42 if cost == 0 else 60, width=170 if cost == 0 else 220, speed=365, life=32, heavy=True, ultimate=cost>=50)
            proj_frame = max(3, start // 2)
        elif style == 'superwave':
            proj = _proj(name + ' Storm', 28, width=190, speed=380, life=40, heavy=True, ultimate=True)
            proj_frame = max(3, start // 2)
        elif style == 'gun':
            proj = _proj(name + ' Bullets', 18 if cost == 0 else 24, width=150 if cost == 0 else 180, speed=520, life=20, heavy=cost>0, gun=True, ultimate=cost>=50)
            proj_frame = max(2, start // 2)
        m = AttackData(
            name=name,
            startup=start,
            active=active,
            recovery=rec,
            damage=damage,
            hitbox=(-18, 48 if low else 112, reach, 48 if low else 112),
            level='low' if low else 'overhead' if air else 'mid',
            hitstun=24,
            blockstun=14,
            knockback=180 if cost else 95,
            block_knockback=8 if hits > 1 else 55,
            hitstop=0 if hits >= 24 else 1 if hits > 1 else 5,
            rehit=gap if hits > 1 else 0,
            move_vx=adv,
            move_window=(0, start) if adv else None,
            launch=(155, 165) if cost else ((85, 320) if style == 'rise' else None),
            knockdown=bool(cost or style in ('slam', 'pillar', 'wave', 'superwave', 'gun')),
            hover_air=air,
            cost=cost,
            spark='ultimate' if cost >= 75 else 'heavy' if cost else 'medium',
            shake=.45 if cost >= 50 else .18,
            scaling_floor=.5,
            cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else (),
            projectile=proj,
            projectile_frame=proj_frame,
        )
        moves[slot] = m
        poses[slot] = [animation(slot, u, m) for u in (0, 1/3, .55, 1)]
    for dst, src in ALIASES.items():
        moves[dst] = replace(moves[src])
        poses[dst] = [animation(dst, u, moves[dst]) for u in (0, 1/3, .55, 1)]
    poses['idle'] = [BASE, dict(BASE, head=(0,-1), arm_f=(24,118), arm_b=(-18,110))]
    poses['intro'] = [dict(BASE, arm_f=(76,146), arm_b=(-35,55), lean=-3), dict(BASE, arm_f=(118,166), arm_b=(-56,46), lean=-8, head=(1,-1)), dict(BASE, arm_f=(82,102), arm_b=(38,150), lean=10, head=(1,-1))]
    poses['win'] = [dict(BASE, arm_f=(82,94), arm_b=(56,156), lean=7, head=(1,-1)), dict(BASE, arm_f=(94,86), arm_b=(66,162), lean=10, head=(1,-1))]
    rig = dict(
        scale=1.04,
        joseph_sprite=True,
        tz_style_finish=True,
        canvas_w=320,
        skin=(237, 206, 172),
        hair=(92, 66, 48),
        eye=(80, 160, 170),
        torso=(68, 78, 58),
        under=(68, 78, 58),
        belt=(118, 86, 60),
        arm_up=(237, 206, 172),
        arm_lo=(48, 48, 52),
        glove=(48, 48, 52),
        leg_up=(90, 120, 150),
        leg_lo=(84, 112, 142),
        boot=(50, 50, 56),
        aura=(255, 225, 88),
        scarf_a=(114, 178, 116),
        scarf_b=(232, 214, 118),
    )
    return CharacterData(
        'joseph', 'Joseph Joestar', "JoJo's Bizarre Adventure", 'Trickster Hamon',
        accent=(152, 214, 118), max_health=2150, walk_speed=170, back_speed=136,
        dash_speed=435, jump_velocity=480, moves=moves, poses=poses, rig=rig,
    )

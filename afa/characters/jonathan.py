"""Jonathan Joestar - Hamon brawler with close-range pressure and yellow ripple VFX."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData


# Neutral base pose inspired by Jonathan's proud upright stance.
BASE = dict(
    lean=-2,
    head=(0, 0),
    hip=(0, 0),
    leg_f=(24, -5),
    leg_b=(-24, -6),
    arm_f=(18, 118),
    arm_b=(-18, 116),
)

ROWS = [
    ('lp','Hamon Jab','punch',1),('lk','Knee Kick','kick',1),('hv','Overdrive Upper','rise',2),('sp','Sendo Hamon','hamon',3),('sk','Zoom Punch','dash',4),('ult','Scarlet Overdrive','wave',8),
    ('f_lp','Advancing Jab','dashpunch',1),('f_lk','Shoulder Kick','kick',2),('f_hv','Luck & Pluck Rush','rush',5),('f_sp','Metal Silver Overdrive','hamon',5),('f_sk','Zoom Barrage','rush',9),('f_ult','Sunlight Yellow Overdrive','superrush',18),
    ('cr_lp','Low Body Jab','punch',1),('cr_lk','Low Sweep','kick',1),('cr_hv','Rising Hamon','rise',3),('cr_sp','Ripple Guard Break','hamon',4),('cr_sk','Hamon Spiral','orbit',6),('cr_ult','Ground Ripple Burst','pillar',10),
    ('air_lp','Air Jab','punch',1),('air_lk','Air Knee','kick',1),('air_hv','Hamon Elbow','rise',2),('air_d_hv','Falling Crusher','slam',3),('air_sp','Aerial Ripple Shot','hamon',4),('air_sk','Falling Zoom Punch','rush',7),('air_ult','Sunlight Dive','wave',10),
    ('air_d_lp','Downward Jab','punch',1),('air_d_lk','Downward Kick','kick',2),('air_d_sp','Falling Ripple Ring','hamon',4),('air_d_sk','Ripple Drop Rush','rush',8),('air_d_ult','Overdrive Descent','pillar',12),('throw','Joestar Throw','orbit',2),
    ('sp_ult','Sunlight Yellow Overdrive 62 Hits','superrush',62),('sk_ult','Final Ripple Combo','superwave',42),('hv_ult','Scarlet Ripple Burst','pillar',18),('air_sp_ult','Aerial Overdrive','superrush',24),('air_sk_ult','Celestial Ripple Spiral','superwave',26),('air_hv_ult','Jonathan Dive Breaker','orbit',16),
]
BARRAGE_SLOTS = ('sp_ult', 'il_ult')
BARRAGE_PAUSE_START = 62
BARRAGE_PAUSE_FRAMES = 90
BARRAGE_HOLD_STUN = 90

def barrage_pause(slot, active_frame):
    return slot in BARRAGE_SLOTS and BARRAGE_PAUSE_START <= active_frame < BARRAGE_PAUSE_START + BARRAGE_PAUSE_FRAMES

ALIASES = {'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBOS = {
    'combo_lp_1':('Hamon Jab','punch',1),
    'combo_lp_2':('Cross Counter','punch',1),
    'combo_lp_3':('Ripple Palm','hamon',1),
    'combo_lp_4':('Upper Finish','rise',1),
    'combo_lk_1':('Front Kick','kick',1),
    'combo_lk_2':('Roundhouse','kick',1),
    'combo_lk_3':('Knee Launcher','rise',1),
}
TABLE = {r[0]: r[1:] for r in ROWS}

def spec(slot):
    return COMBOS[slot] if slot in COMBOS else TABLE[ALIASES.get(slot, slot)]


def _hamon_projectile(name, damage, width=150, speed=340, life=26, heavy=False, ultimate=False):
    return ProjectileData(
        name=name,
        damage=damage,
        speed=speed,
        size=(width, 48 if not heavy else 62),
        spawn=(42, 86),
        lifetime=life,
        power=2 if not ultimate else 3,
        kind='beam' if heavy or ultimate else 'ball',
        colors=((255, 248, 208), (255, 225, 88)),
        hitstun=20 if not ultimate else 28,
        blockstun=14 if not ultimate else 20,
        knockback=160 if not ultimate else 240,
        block_knockback=135 if not ultimate else 210,
        hitstop=7 if not ultimate else 10,
        launch=(160, 170) if heavy or ultimate else None,
        knockdown=heavy or ultimate,
        spark='heavy' if heavy else 'medium',
        shake=0.15 if not ultimate else 0.45,
        flash=ultimate,
        rehit=0 if not ultimate else 4,
        extend_speed=220 if heavy or ultimate else 0,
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
    rush = style in ('rush', 'superrush', 'superwave')
    kick = style == 'kick'
    stationary = style in ('wave', 'pillar', 'orbit', 'superwave')
    p = dict(
        BASE,
        ground=not air,
        lean=(18 if style in ('dash','dashpunch') else -8 if stationary else 6) * power + (1.8 * sway if not stationary else 0.6 * sway),
        head=(0.6 * sway, -0.6 * power - 0.8 * settle),
        hip=(3 * power + 1.2 * settle, 0.7 * settle),
        arm_f=(24 + 14 * power + 4 * settle, 116 - 2 * settle),
        arm_b=(-20 - 2 * settle, 116 + 1.2 * settle),
        sp_hover_x=22 + 10 * power,
        sp_hover_y=-16 - 2 * settle,
        sp_punch=active and not kick and style not in ('wave','pillar','orbit','superwave'),
        sp_kick=active and kick,
        ora_barrage=active and rush,
        sp_ext=8 + 6 * power,
        sp_kick_ext=11 * power,
        ora_phase=phase * 0.8,
        j_power=power,
        j_style=style,
        j_phase=phase,
        j_active=active,
        j_u=u,
    )
    if low:
        p.update(hip=(2, 8), leg_f=(56, -30), leg_b=(-34, -24), sp_hover_y=-8)
    if air:
        p.update(leg_f=(42, -36), leg_b=(-30, -48))
    if style in ('rise', 'pillar'):
        p.update(sp_hover_y=-28, arm_f=(60, 148), lean=-10)
    if style == 'slam':
        p.update(sp_hover_y=-4, lean=16, arm_f=(52, 42))
    if style in ('wave', 'superwave', 'orbit'):
        p.update(arm_f=(72, 92), arm_b=(-28, 132), sp_hover_x=34)
    if style == 'hamon':
        p.update(arm_f=(78, 88), arm_b=(-26, 112))
    if style == 'dashpunch':
        p.update(arm_f=(64, 110), leg_f=(34, -3), leg_b=(-36, -8), lean=14)
    if slot in BARRAGE_SLOTS and active:
        frame = min(m.active - 1, int(q * m.active + 1e-6))
        if barrage_pause(slot, frame):
            p.update(ora_barrage=False, sp_punch=False, j_raise=1.0, lean=-7 + 0.4 * math.sin(frame * 0.18), head=(0.2, -2.0))
        else:
            p.update(ora_phase=(frame - (BARRAGE_PAUSE_FRAMES if frame >= BARRAGE_PAUSE_START + BARRAGE_PAUSE_FRAMES else 0)) * .8)
    return p


def build():
    moves = {}
    poses = {}
    for slot, name, style, hits in ROWS:
        air = slot.startswith('air_')
        low = slot.startswith('cr_') and slot.endswith(('lp', 'lk', 'sp'))
        cost = 75 if slot.endswith(('sp_ult', 'sk_ult', 'hv_ult')) else 50 if slot.endswith('ult') else 25 if slot.endswith(('sp', 'sk')) else 0
        gap = 2 if hits >= 30 else 4 if hits >= 8 else 5
        start = 10 if cost >= 50 else 7 if cost else 5
        rec = 24 if cost >= 50 else 14 if cost else 9
        active = (hits - 1) * gap + 1 if hits > 1 else 5
        if slot in BARRAGE_SLOTS:
            active += BARRAGE_PAUSE_FRAMES
        reach = 175 if cost else 110
        if style in ('hamon', 'wave', 'superwave', 'pillar', 'orbit'):
            reach = 235
        damage = 4 if hits >= 40 else 7 if hits >= 24 else 16 if hits >= 8 else 29 if hits > 1 else 58
        adv = 270 if style in ('dash', 'dashpunch') and not air else 0
        proj = None
        proj_frame = 0
        if style == 'hamon':
            proj = _hamon_projectile(name + ' Onda', 24 if cost == 0 else 36, width=120 if cost == 0 else 150, speed=330 if not air else 300, heavy=cost>0)
            proj_frame = max(2, start // 2)
        elif style == 'wave':
            proj = _hamon_projectile(name + ' Onda', 42 if cost == 0 else 60, width=175 if cost == 0 else 220, speed=360, life=32, heavy=True, ultimate=cost>=50)
            proj_frame = max(3, start // 2)
        elif style == 'superwave':
            proj = _hamon_projectile(name + ' Onda', 26, width=190, speed=385, life=42, heavy=True, ultimate=True)
            proj_frame = max(3, start // 2)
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
            launch=(150, 160) if cost else ((80, 320) if style == 'rise' else None),
            knockdown=bool(cost or style in ('slam', 'pillar', 'wave', 'superwave')),
            hover_air=air,
            cost=cost,
            spark='ultimate' if cost >= 75 else 'heavy' if cost else 'medium',
            shake=.45 if cost >= 50 else .16,
            scaling_floor=.48,
            cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else (),
            projectile=proj,
            projectile_frame=proj_frame,
        )
        moves[slot] = m
        poses[slot] = [animation(slot, u, m) for u in (0, 1/3, .55, 1)]
    for dst, src in ALIASES.items():
        moves[dst] = replace(moves[src])
        poses[dst] = [animation(dst, u, moves[dst]) for u in (0, 1/3, .55, 1)]
    poses['idle'] = [BASE, dict(BASE, head=(0,-1), arm_f=(20,118))]
    poses['intro'] = [dict(BASE, arm_f=(42,156), arm_b=(-18,62), lean=-5), dict(BASE, arm_f=(94,168), arm_b=(-40,58), lean=-9, head=(1,-1)), dict(BASE, arm_f=(126,174), arm_b=(-56,54), lean=-11, head=(1,-1))]
    poses['win'] = [dict(BASE, arm_f=(118,170), arm_b=(-48,56), lean=-10, head=(1,-1)), dict(BASE, arm_f=(132,178), arm_b=(-58,52), lean=-12, head=(1,-1))]
    rig = dict(
        scale=1.06,
        jonathan_sprite=True,
        tz_style_finish=True,
        canvas_w=320,
        skin=(236, 201, 168),
        hair=(52, 86, 178),
        hair_style='wild',
        eye=(54, 98, 176),
        torso=(104, 132, 232),
        under=(104, 132, 232),
        belt=(196, 146, 78),
        arm_up=(236, 201, 168),
        arm_lo=(138, 104, 76),
        glove=(138, 104, 76),
        armor=None,
        leg_up=(218, 220, 226),
        leg_lo=(218, 220, 226),
        boot=(138, 104, 76),
        aura=(255, 225, 88),
    )
    return CharacterData(
        'jonathan', 'Jonathan Joestar', "JoJo's Bizarre Adventure", 'Hamon Overdrive',
        accent=(255, 220, 92), max_health=2050, walk_speed=168, back_speed=132,
        dash_speed=430, jump_velocity=485, moves=moves, poses=poses, rig=rig,
    )
"""Bakugo: fast explosive rushdown inspired by MUGEN showcase footage."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS, ALIASES
from stand_motion import smooth

BASE = dict(lean=6, hip=(0,0), head=(0,0), arm_f=(34,138), arm_b=(-22,104), leg_f=(24,-8), leg_b=(-28,-10), ground=True)

ROWS = [
    ('Soco explosivo','jab',1),('Chute curto','kick',1),('Rajada explosiva','rush',4),('AP Shot','ap',4),('Stun Grenade','grenade',5),('Howitzer Impact','howitzer',14),
    ('Jab em avanço','dash',1),('Joelhada em avanço','kick',1),('Ascensão explosiva','rise',3),('Rajada AP','ap',6),('Cluster Burst','cluster',8),('Howitzer Cluster','howitzer',18),
    ('Soco baixo','jab',1),('Rasteira','sweep',1),('Upper explosivo','rise',3),('Mina explosiva','mine',4),('Granada rasteira','grenade',5),('Explosão subterrânea','cluster',8),
    ('Soco aéreo','jab',1),('Chute aéreo','kick',1),('Bombardeio descendente','slam',3),('Mergulho explosivo','slam',4),('AP Shot aéreo','ap',5),('Stun Grenade aérea','grenade',5),('Howitzer aéreo','howitzer',14),
    ('Soco diagonal','cross',1),('Chute diagonal','kick',1),('Tiro diagonal','ap',4),('Rajada Cluster','cluster',6),('Explosão diagonal','howitzer',10),('Agarrão explosivo','throw',1),
    ('AP Machine Burst','ap',20),('Cluster Rain','cluster',16),('Howitzer Impact — 30 acertos','howitzer',30),('AP Machine Burst aéreo','ap',16),('Cluster Rain aérea','cluster',14),('Howitzer Finish aéreo','howitzer',18),
    ('Soco um','jab',1),('Soco dois','cross',1),('Explosão curta','rush',1),('Passo explosivo','dash',1),('Chute baixo','sweep',1),('Joelhada alta','rise',1),('Final explosivo','slam',1),
]
assert len(ROWS) == len(SLOTS)
TABLE = dict(zip(SLOTS, ROWS))

PROJ = {
    'ap': dict(speed=880, size=(120,44), gap=5, life=58, colors=((255,248,214),(255,138,36)), fire=True),
    'grenade': dict(speed=0, size=(170,130), gap=6, life=40, colors=((255,248,230),(255,170,56)), fire=True),
    'cluster': dict(speed=0, size=(250,160), gap=4, life=52, colors=((255,250,240),(255,120,42)), fire=True),
    'mine': dict(speed=0, size=(130,92), gap=7, life=34, colors=((255,245,220),(255,144,52)), fire=True),
    'howitzer': dict(speed=0, size=(300,220), gap=3, life=66, colors=((255,250,240),(255,110,28)), fire=True),
}


def spec(slot):
    return TABLE.get(ALIASES.get(slot, slot), ROWS[0])


def pose_at(slot, u, m):
    from sprites import full, lerp_pose
    _, kind, hits = spec(slot)
    u = max(0.0, min(1.0, u))
    air = slot.startswith('air')
    low = slot.startswith('cr') or slot.startswith('air_d') or kind == 'sweep'
    sup = 'ult' in slot
    a = dict(BASE, ground=not air)
    b = dict(a, lean=-8, arm_f=(24,152), arm_b=(-30,96), leg_f=(28,-12), leg_b=(-30,-14))
    c = dict(a, lean=22, hip=(3,0), arm_f=(96,92), arm_b=(-34,58), leg_f=(42,-2), leg_b=(-36,-16))
    d = dict(a)

    if kind in ('kick','sweep'):
        b.update(leg_f=(74,-36), lean=-11, arm_f=(40,132))
        c.update(lean=-18, leg_f=(104,92), arm_f=(34,122), arm_b=(-38,58))
        if kind == 'sweep':
            c.update(hip=(0,10), leg_f=(98,84), leg_b=(42,-58), lean=23)
    elif kind in ('rise',):
        b.update(hip=(0,6), arm_f=(-28,-6), arm_b=(30,146), leg_f=(34,-12))
        c.update(lean=-14, arm_f=(150,170), arm_b=(18,146), leg_f=(56,-16))
    elif kind in ('slam',):
        b.update(arm_f=(144,170), arm_b=(126,162), lean=-4)
        c.update(lean=34, hip=(0,8), arm_f=(44,28), arm_b=(62,36), leg_f=(64,-26), leg_b=(-34,-22))
    elif kind in ('dash','rush'):
        b.update(lean=35, arm_f=(-40,24), arm_b=(-50,34), leg_f=(54,-24), leg_b=(-48,-18))
        c.update(lean=30, arm_f=(96,90), arm_b=(34,126), leg_f=(38,-6), leg_b=(-32,-16))
    elif kind in ('ap',):
        b.update(lean=-2, arm_f=(48,146), arm_b=(56,140), leg_f=(30,-8))
        c.update(lean=8, arm_f=(144,88), arm_b=(60,136), leg_f=(34,-4), leg_b=(-30,-12))
    elif kind in ('grenade','mine','cluster'):
        b.update(lean=-4, arm_f=(54,145), arm_b=(70,144))
        c.update(lean=-2, arm_f=(138,162), arm_b=(124,154), leg_f=(28,-9), leg_b=(-26,-12))
    elif kind in ('howitzer',):
        b.update(lean=-16, arm_f=(56,148), arm_b=(58,148), leg_f=(50,-18), leg_b=(-46,-20))
        c.update(ground=False, hip=(0,-3), lean=30, arm_f=(36,34), arm_b=(144,146), leg_f=(92,78), leg_b=(-22,-40))
    elif kind == 'cross':
        c.update(arm_f=(28,144), arm_b=(94,92))
    elif kind == 'throw':
        b.update(lean=-5, arm_f=(62,142), arm_b=(22,124))
        c.update(lean=10, arm_f=(106,94), arm_b=(86,108), leg_f=(36,-2))

    if u < 1/3:
        q = u * 3
        p = lerp_pose(full(a), full(b), smooth(q*2)) if q < .5 else lerp_pose(full(b), full(c), smooth(q*2 - 1))
    elif u < 2/3:
        p = full(c)
        q = (u - 1/3) * 3
        pulse = q * max(1, hits)
        w = math.sin(pulse * math.tau)
        if kind in ('rush','dash'):
            p.update(lean=28 + w * 7, arm_f=(98,90) if w >= 0 else (24,138), arm_b=(30,126) if w >= 0 else (92,92))
        elif kind in ('ap','grenade','mine','cluster'):
            p.update(lean=c['lean'] + w * 3)
            p['bakugo_palms'] = True
        elif kind == 'howitzer':
            spin = q
            ang = spin * math.tau * min(8, max(2, hits // 2))
            p.update(ground=False, lean=34 + math.sin(ang) * 12,
                     arm_f=(48 + math.sin(ang)*25, 44),
                     arm_b=(132 + math.cos(ang)*18, 142),
                     leg_f=(84 + math.cos(ang)*18, 78),
                     leg_b=(-16 + math.sin(ang)*12, -42))
            p['bakugo_spin'] = True
            p['bakugo_palms'] = True
        else:
            p['lean'] += w * 2
    else:
        q = (u - 2/3) * 3
        if kind in PROJ and q < .72:
            p = full(c)
            p['lean'] += math.sin(q * hits * math.tau) * 2
            p['bakugo_palms'] = True
        else:
            p = lerp_pose(full(c), full(d), smooth(max(0, (q-.72)/.28) if kind in PROJ else q))

    if low:
        p.update(hip=(0,9), leg_f=(66,-34), leg_b=(35,-60))
    if air:
        p.update(ground=False, leg_f=(46,-30), leg_b=(-28,-42))
    if kind in ('dash','rush'):
        p['bakugo_trail'] = True
    if kind in ('ap','grenade','mine','cluster','howitzer'):
        p['bakugo_palms'] = True
    p.update(bakugo_kind=kind, bakugo_phase=u, bakugo_super=sup)
    return full(p)



def build():
    moves, poses = {}, {}
    for slot, (name, kind, hits) in TABLE.items():
        air = slot.startswith('air')
        low = slot.startswith('cr') or slot.startswith('air_d') or kind == 'sweep'
        sup = 'ult' in slot
        combo = slot.startswith('combo')
        last = slot in ('combo_lp_4', 'combo_lk_3')
        level = 'overhead' if air else 'low' if low else 'mid'
        gap = 4 if hits > 1 else 0
        if kind in ('jab','kick','cross'):
            start = 5
        elif kind in ('dash','rush'):
            start = 7
        elif kind in ('rise','slam'):
            start = 9
        elif kind in ('ap',):
            start = 11
        elif kind in ('grenade','mine'):
            start = 13
        else:
            start = 17
        if sup:
            start += 5
        reach = 124 if kind in ('rush','dash') else 104 if kind in ('jab','cross','kick') else 112
        damage = 42 if hits == 1 else 24
        if kind in ('howitzer','cluster'): damage = 30 if hits > 1 else 68
        m = AttackData(
            name, start, (hits-1)*gap + 5, 19 if sup else 12,
            damage=damage, hitbox=(-10, 54 if low else 84, reach, 54 if low else 78), level=level,
            hitstun=25, blockstun=14, knockback=30 if hits > 1 else 170, block_knockback=8 if hits > 1 else 38,
            hitstop=0 if hits > 1 else 4, rehit=gap,
            move_vx=1050 if kind == 'rush' else 820 if kind == 'dash' else 0,
            move_window=(0, start+2) if kind in ('rush','dash') else None,
            launch=(250, 190) if kind in ('rise','slam') or sup else None,
            knockdown=sup or kind in ('slam','cluster','howitzer'), hover_air=air or kind == 'howitzer',
            spark='ultimate' if sup else 'heavy' if hits > 1 or kind in ('rise','slam') else 'medium', scaling_floor=.58, shake=.9 if kind == 'howitzer' else (.45 if sup else .22),
            cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ()
        )
        if kind == 'throw':
            m = AttackData(name, 5, 2, 35, damage=118, is_throw=True, throw_range=46, throw_release=16, launch=(240,230), spark='heavy', shake=.25)
        if kind in PROJ and not combo:
            cfg = PROJ[kind]
            life = (hits-1) * cfg['gap'] + cfg['life']
            pstart = 13 if kind == 'mine' else 16 if kind == 'ap' else 28 if kind == 'grenade' else 34 if kind == 'cluster' else 44
            if sup:
                pstart += 6
            pd = ProjectileData(
                f'bakugo:{kind}:{slot}', 66 if sup else 52, cfg['speed'], cfg['size'], (64 if kind != 'howitzer' else 82, 48),
                lifetime=life, power=8 if sup else 4, colors=cfg['colors'], hitstun=max(24, cfg['gap'] + 18), blockstun=15,
                knockback=0 if hits > 1 else 178, block_knockback=0, hitstop=0 if hits > 1 else 4,
                rehit=cfg['gap'] if hits > 1 else 0, launch=(270,180) if kind in ('cluster','howitzer') else None,
                knockdown=kind in ('grenade','cluster','howitzer','mine'), scaling_floor=.58, spark='ultimate' if sup else 'heavy', level=level,
                shake=1.0 if kind == 'howitzer' else .45, flash=False, fire_blast=False
            )
            m = AttackData(name, pstart, 1, life + 24, projectile=pd, projectile_frame=pstart, hover_air=air or kind == 'howitzer', spark='ultimate' if sup else 'heavy', shake=1.0 if kind == 'howitzer' else .28)
        moves[slot] = m
        poses[slot] = [pose_at(slot, u, m) for u in (0, .17, .33, .5, .67, .84, 1)]

    for dst, src in ALIASES.items():
        moves[dst] = replace(moves[src])
        poses[dst] = poses[src]

    poses['idle'] = [dict(BASE, hip=(0,y), head=(0,.3*y), bakugo_phase=i/4.0) for i, y in enumerate((0,.5,0,-.5))]
    poses['intro'] = [dict(BASE, arm_f=(26,42), arm_b=(-4,110)), dict(BASE, arm_f=(68,142), arm_b=(12,122)), dict(BASE)]
    poses['win'] = [dict(BASE, lean=-2, arm_f=(60,144), arm_b=(-8,108)), dict(BASE, lean=4, arm_f=(42,132), arm_b=(14,112))]

    rig = dict(
        bakugo_sprite=True,
        hair=(236, 223, 191), hair_dark=(118, 102, 72), hair_hi=(252, 244, 220),
        eye=(170, 60, 48), skin=(236, 196, 166),
        torso=(29, 31, 38), under=(18, 20, 26), belt=(72, 74, 82),
        arm_up=(30, 32, 39), arm_lo=(25, 27, 34), glove=(24, 26, 30),
        leg_up=(26, 28, 34), leg_lo=(23, 25, 31), boot=(32, 34, 40),
        aura=(255, 136, 38), scale=1.08, canvas_w=300
    )
    return CharacterData(
        id='bakugo', name='Bakugo', anime='My Hero Academia', title='Explosion', accent=(255,136,38),
        rig=rig, moves=moves, poses=poses, stand_h=82, crouch_h=49, air_h=61, pushbox_w=35,
        walk_speed=205, back_speed=165, dash_speed=780, jump_velocity=575, jump_forward=162, jump_back=136
    )

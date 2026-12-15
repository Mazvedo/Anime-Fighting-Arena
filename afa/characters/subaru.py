"""Subaru Natsuki: original procedural adaptation inspired by the reference video.
Includes 10% revive chance handled in combat.py."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
from characters.ninja_rework import SLOTS, ALIASES

BASE = dict(lean=4, hip=(0,0), head=(0,0), arm_f=(34,136), arm_b=(-24,88), leg_f=(20,-6), leg_b=(-24,-8), ground=True)

ROWS = [
 ('lp','Soco rápido','jab',1),('lk','Chute lateral','kick',1),('hv','Sequência desesperada','rush',4),('sp','Investida de Rem','rem',4),('sk','Cristal de gelo da Emilia','emilia',4),('ult','Espada do Reinhard','reinhard',10),
 ('f_lp','Soco em avanço','dash',1),('f_lk','Chute giratório','spin',1),('f_hv','Golpe do chicote','whip',4),('f_sp','Ataque de Ram','ram',4),('f_sk','Porta de Beatrice','beatrice',5),('f_ult','Contramão da bruxa','echidna',8),
 ('cr_lp','Golpe baixo','jab',1),('cr_lk','Rasteira','sweep',1),('cr_hv','Impacto ascendente','rise',2),('cr_sp','Rem rasteira','rem',3),('cr_sk','Gelo rasteiro da Emilia','emilia',4),('cr_ult','Explosão de mana da Beatrice','beatrice',6),
 ('air_lp','Soco aéreo','jab',1),('air_lk','Chute aéreo','kick',1),('air_hv','Queda brutal','drop',2),('air_d_hv','Mergulho de Subaru','slam',2),('air_sp','Rem aérea','rem',4),('air_sk','Geada aérea','emilia',4),('air_ult','Investida sagrada','reinhard',8),
 ('air_d_lp','Soco diagonal','jab',1),('air_d_lk','Chute descendente','kick',1),('air_d_sp','Ram diagonal','ram',4),('air_d_sk','Mão sombria','echidna',4),('air_d_ult','Portal esmagador','beatrice',7),('throw','Agarrão improvisado','throw',1),
 ('sp_ult','Rem e Ram em conjunto','duo',14),('sk_ult','Emilia: erupção glacial','emilia_big',16),('hv_ult','Beatrice: escuridão espiral','beatrice_big',18),('air_sp_ult','Echidna: mãos da bruxa','echidna_big',14),('air_sk_ult','Reinhard: corte celeste','reinhard_big',16),('air_hv_ult','Tempestade do retorno','return',12),
 ('combo_lp_1','Jab direto','jab',1),('combo_lp_2','Cruzado','cross',1),('combo_lp_3','Gancho','whip',1),('combo_lp_4','Empurrão final','slam',1),('combo_lk_1','Chute curto','kick',1),('combo_lk_2','Joelhada','rise',1),('combo_lk_3','Chute final','spin',1),
]

TABLE = {r[0]: r[1:] for r in ROWS}
KINDS = {slot: kind for slot, _, kind, _ in ROWS}
HITS = {slot: hits for slot, _, _, hits in ROWS}

PROJ = {
    'rem':       dict(interval=7,size=(150,110),speed=0,color=((220,235,255),(124,174,255))),
    'ram':       dict(interval=7,size=(150,110),speed=420,color=((245,240,255),(255,170,235))),
    'emilia':    dict(interval=8,size=(160,140),speed=0,color=((245,255,255),(150,226,255))),
    'beatrice':  dict(interval=9,size=(175,150),speed=0,color=((248,236,255),(198,122,255))),
    'echidna':   dict(interval=8,size=(170,145),speed=280,color=((235,216,255),(144,85,212))),
    'reinhard':  dict(interval=7,size=(185,145),speed=0,color=((255,247,220),(255,210,108))),
    'duo':       dict(interval=6,size=(220,160),speed=0,color=((244,244,255),(158,204,255))),
    'emilia_big':dict(interval=8,size=(250,240),speed=0,color=((245,255,255),(170,230,255))),
    'beatrice_big':dict(interval=7,size=(240,200),speed=0,color=((255,244,255),(180,104,255))),
    'echidna_big':dict(interval=8,size=(245,210),speed=0,color=((242,223,255),(137,76,200))),
    'reinhard_big':dict(interval=6,size=(265,190),speed=0,color=((255,248,226),(255,208,92))),
    'return':    dict(interval=6,size=(230,210),speed=0,color=((245,228,255),(162,94,225))),
}


def style(slot):
    return KINDS.get(slot, KINDS.get(ALIASES.get(slot, slot), 'jab'))


def spec(slot):
    slot = ALIASES.get(slot, slot)
    name, kind, hits = TABLE.get(slot, ('Golpe', 'jab', 1))
    return name, kind, hits


def pose_at(slot, u, m):
    from sprites import full, lerp_pose
    _, kind, hits = spec(slot)
    u = max(0.0, min(1.0, u))
    air = slot.startswith('air') or slot == 'd_air_hv'
    low = slot.startswith('cr') or slot.startswith('air_d')
    a = dict(BASE, ground=not air)
    b = dict(a, lean=-10, arm_f=(20,150), arm_b=(-28,95), leg_f=(36,-12), leg_b=(-30,-12))
    c = dict(a, lean=22, hip=(3,0), arm_f=(95,92), arm_b=(-35,64), leg_f=(40,1), leg_b=(-34,-14))

    if kind in ('kick', 'spin', 'sweep'):
        b.update(leg_f=(72,-28), lean=-12)
        c.update(lean=-18, leg_f=(102,92), arm_f=(40,128), arm_b=(-40,58))
        if kind == 'spin':
            c.update(leg_f=(34,-8), leg_b=(102,92))
        if kind == 'sweep':
            c.update(hip=(0,9), lean=26, leg_f=(92,82))
    if kind in ('rise', 'drop', 'slam'):
        b.update(arm_f=(128,165), lean=-8)
        c.update(arm_f=(124,164), arm_b=(40,128), leg_f=(52,-14))
        if kind == 'drop':
            c.update(lean=30, arm_f=(42,22), arm_b=(58,36), leg_f=(58,-34))
        if kind == 'slam':
            c.update(lean=36, hip=(3,8), arm_f=(28,18), leg_f=(70,-34))
    if kind in ('dash', 'rush', 'whip', 'cross', 'throw'):
        b.update(lean=18, arm_f=(-20,96), arm_b=(22,130), leg_f=(46,-20), leg_b=(-42,-14))
        c.update(lean=26, arm_f=(94,90), arm_b=(-36,98))
        if kind == 'cross':
            c.update(arm_b=(92,90), arm_f=(26,140))
        if kind == 'throw':
            c.update(arm_f=(106,102), arm_b=(72,110), leg_f=(58,-8))
    if kind in PROJ:
        b.update(lean=0, arm_f=(56,146), arm_b=(60,143), leg_f=(34,-20), leg_b=(-34,-20))
        c.update(lean=8 if kind in ('beatrice','beatrice_big','return') else 16,
                 arm_f=(66,142), arm_b=(72,145), leg_f=(36,-18), leg_b=(-34,-22))
        if kind in ('reinhard','reinhard_big'):
            c.update(lean=-2, arm_f=(132,166), arm_b=(118,154))
        if kind in ('echidna','echidna_big','return'):
            c.update(lean=6, arm_f=(120,155), arm_b=(90,148))

    if u < 1/3:
        q = u * 3
        p = lerp_pose(full(a), full(b), smooth(min(1, q * 1.7))) if q < .6 else lerp_pose(full(b), full(c), smooth((q-.6)/.4))
    elif u < 2/3:
        q = (u * 3 - 1)
        p = dict(c)
        pulse = q * max(1, hits)
        w = math.sin(pulse * math.tau)
        if kind in ('rush','whip'):
            p.update(arm_f=(88+12*w, 88+10*w), arm_b=(42-50*w, 104-28*w), lean=20+4*w)
            if int(pulse) % 2:
                p.update(arm_f=(30,136), arm_b=(92,90))
        elif kind in PROJ:
            p['lean'] += w * 1.5
            p['subaru_cast'] = kind
        else:
            p['lean'] += w * 2.0
    else:
        q = u * 3 - 2
        if m.projectile and kind in PROJ:
            hold = 1 - 14 / max(16, m.recovery)
            p = full(c) if q < hold else lerp_pose(full(c), full(a), smooth((q-hold)/max(.001,1-hold)))
        else:
            p = lerp_pose(full(c), full(a), smooth(q))

    if low:
        p.update(hip=(2,8), leg_f=(68,-36), leg_b=(34,-60))
    if air:
        p.update(ground=False, leg_f=(44,-26), leg_b=(-28,-44))
    p = full(p)
    p['subaru_style'] = kind
    p['subaru_phase'] = u
    p['subaru_active'] = .18 < u < .78
    return p


def build():
    moves, poses = {}, {}
    for slot, (name, kind, hits) in TABLE.items():
        air = slot.startswith('air')
        low = slot.startswith('cr') or slot.startswith('air_d')
        sup = 'ult' in slot
        combo = slot.startswith('combo')
        last = slot in ('combo_lp_4','combo_lk_3')
        level = 'overhead' if air else 'low' if low else 'mid'
        gap = 6 if hits > 1 else 0
        reach = 116 if kind in ('whip','rush','dash') else 100
        start = 9 if combo else 18 if sup else 7
        active = (hits-1)*gap+5 if hits > 1 else 5
        m = AttackData(name, start, active, 18 if sup else 12,
            damage=34 if hits > 1 else 70 if kind in ('slam','drop') else 46,
            hitbox=(-8, 86 if not low else 54, reach, 82 if not low else 52),
            level=level, hitstun=24, blockstun=13,
            knockback=34 if combo and not last else 175,
            block_knockback=9 if hits > 1 else 38, hitstop=0 if hits > 1 else 4,
            rehit=gap, move_vx=750 if kind in ('dash','rush') else 0,
            move_window=(1, start) if kind in ('dash','rush') else None,
            launch=(230,160) if sup or kind in ('rise','slam') else None,
            knockdown=sup or kind in ('slam','drop'), hover_air=air,
            shake=.55 if sup else .25, spark='ultimate' if sup else 'heavy' if hits > 1 or last else 'medium',
            scaling_floor=.58, cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ())
        if kind in PROJ and not combo:
            cfg = PROJ[kind]
            life = (hits-1) * cfg['interval'] + 6
            start = 42 if kind in ('duo','emilia_big','beatrice_big','echidna_big','return') else 32 if sup else 18
            pd = ProjectileData(
                f'subaru:{kind}:{slot}', 65, cfg['speed'], cfg['size'], (48, 44),
                lifetime=life + (80 if cfg['speed'] else 0), power=8 if sup else 4,
                colors=cfg['color'], hitstun=max(24, cfg['interval'] + 12),
                blockstun=14, knockback=0 if hits > 1 else 145, block_knockback=0,
                hitstop=0, rehit=cfg['interval'] if hits > 1 else 0,
                launch=(250,170), knockdown=True, scaling_floor=.58, spark='heavy', level=level)
            m = AttackData(name, start, 1, life + 52, projectile=pd, projectile_frame=start, hover_air=air, spark='ultimate' if sup else 'heavy')
        moves[slot] = m
        poses[slot] = [pose_at(slot, u, m) for u in (0,.16,.32,.48,.64,.82,1)]
    for dst, src in ALIASES.items():
        moves[dst] = replace(moves[src])
        poses[dst] = poses[src]
    poses['idle'] = [dict(BASE, hip=(0, .8*math.sin(i*math.tau/8)), arm_f=(34+1.5*math.sin(i*math.tau/8),136)) for i in range(8)]
    poses['intro'] = [dict(BASE, arm_f=(10,145), arm_b=(-10,70)), dict(BASE, arm_f=(48,148), arm_b=(0,95)), dict(BASE)]
    poses['win'] = [dict(BASE, lean=-4, arm_f=(18,42), arm_b=(68,150)), dict(BASE, lean=-4, arm_f=(18,42), arm_b=(74,152))]
    rig = dict(
        subaru_sprite=True, char_id='subaru', tz_style_finish=True,
        skin=(236,195,158), hair=(40,41,52), eye=(48,76,108),
        jacket_dark=(35,38,49), jacket_light=(232,236,240), stripe=(248,154,52),
        shirt=(23,23,28), pants=(50,52,60), shoe=(243,176,58), sole=(245,245,245),
        aura=(144,85,212), scale=1.0, canvas_w=420)
    return CharacterData(id='subaru', name='Subaru Natsuki', anime='Re:Zero', title='Retorno pela morte', accent=(144,85,212), max_health=2450, walk_speed=162, back_speed=130, dash_speed=455, jump_velocity=490, stand_h=78, crouch_h=48, air_h=60, moves=moves, rig=rig, poses=poses)

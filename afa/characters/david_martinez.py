"""David Martinez: fast cyberpunk rushdown built from the supplied match video."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS, ALIASES
from stand_motion import smooth

BASE = dict(lean=5, hip=(0,0), head=(0,0), arm_f=(39,-6), arm_b=(-28,-8), leg_f=(24,-8), leg_b=(-28,-10), ground=True)

ROWS = [
    ('Soco cromado','jab',1),('Chute curto','kick',1),('Combo Sandevistan','rush',4),('Investida Sandevistan','dashrush',6),('Impacto cibernético','pillar',4),('Canhão de braço','cannon',12),
    ('Jab em avanço','dash',1),('Joelhada em avanço','kick',1),('Lançador cibernético','rise',3),('Blitz fantasma','slice',8),('Coluna neural','pillar',6),('Singularidade negra','singularity',10),
    ('Soco baixo','jab',1),('Rasteira baixa','sweep',1),('Upper de metal','rise',2),('Rajada da pistola','gun',3),('Choque rasteiro','pillar',5),('Canhão rasteiro','cannon',10),
    ('Soco aéreo','jab',1),('Chute aéreo','kick',1),('Impacto descendente','slam',2),('Mergulho Sandevistan','slam',3),('Rajada aérea','slice',5),('Pilar aéreo','pillar',5),('Canhão aéreo','cannon',12),
    ('Cruzado diagonal','cross',1),('Chute diagonal','kick',1),('Tiro descendente','gun',3),('Rastro fantasma','dashrush',6),('Singularidade aérea','singularity',10),('Agarrão violento','throw',1),
    ('Massacre Sandevistan','rush',20),('Blackwall Overflow','singularity',12),('Canhão total — 41 acertos','cannon',41),('Massacre aéreo','rush',15),('Lança-coluna aérea','pillar',10),('Canhão aéreo total','cannon',18),
    ('Soco um','jab',1),('Soco dois','cross',1),('Cotovelada','rush',1),('Fechamento rápido','dash',1),('Chute baixo','kick',1),('Chute alto','rise',1),('Chute final','slam',1),
]
assert len(ROWS) == len(SLOTS)
TABLE = dict(zip(SLOTS, ROWS))

PROJ = {
    'gun': dict(speed=980, size=(95,26), gap=6, life=55, colors=((255,249,224),(100,255,172))),
    'pillar': dict(speed=0, size=(150,220), gap=6, life=40, colors=((250,255,255),(120,135,255))),
    'cannon': dict(speed=0, size=(280,150), gap=3, life=56, colors=((255,242,236),(255,76,76))),
    'singularity': dict(speed=0, size=(180,180), gap=5, life=52, colors=((236,248,255),(65,170,255))),
}

def spec(slot):
    return TABLE.get(ALIASES.get(slot, slot), ROWS[0])

def pose_at(slot,u,m):
    from sprites import full, lerp_pose
    _, kind, hits = spec(slot)
    u=max(0,min(1,u))
    air=slot.startswith('air')
    low=slot.startswith('cr') or slot.startswith('air_d')
    a=dict(BASE, ground=not air)
    b=dict(a,lean=-8,arm_f=(28,150),arm_b=(-24,110),leg_f=(30,-14),leg_b=(-30,-18))
    c=dict(a,lean=22,hip=(3,0),arm_f=(96,92),arm_b=(-32,60),leg_f=(42,-2),leg_b=(-35,-14))
    d=dict(a)
    if kind in ('kick','sweep'):
        b.update(leg_f=(74,-34),lean=-10,arm_f=(48,130))
        c.update(lean=-16,leg_f=(104,90),arm_f=(42,122),arm_b=(-36,55))
        if kind=='sweep': c.update(hip=(0,10), leg_f=(96,84), leg_b=(44,-58), lean=22)
    elif kind in ('rise',):
        b.update(hip=(0,5), arm_f=(-20,-8), arm_b=(30,140), leg_f=(36,-10))
        c.update(lean=-14, arm_f=(146,168), arm_b=(22,145), leg_f=(54,-18))
    elif kind in ('slam',):
        b.update(arm_f=(142,168), arm_b=(128,160), lean=-5)
        c.update(lean=34, hip=(0,8), arm_f=(44,28), arm_b=(62,36), leg_f=(62,-26), leg_b=(-34,-22))
    elif kind in ('dash','rush','dashrush','slice'):
        b.update(lean=32, arm_f=(-42,26), arm_b=(-54,34), leg_f=(56,-26), leg_b=(-46,-18))
        c.update(lean=28, arm_f=(96,90), arm_b=(42,122), leg_f=(36,-6), leg_b=(-32,-16))
    elif kind in ('gun',):
        b.update(lean=-2, arm_f=(54,145), arm_b=(-18,96))
        c.update(lean=6, arm_f=(150,88), arm_b=(56,132), leg_f=(34,-6), leg_b=(-30,-12))
    elif kind in ('cannon',):
        b.update(lean=-4, arm_f=(58,145), arm_b=(72,146))
        c.update(lean=-2, arm_f=(86,90), arm_b=(55,125), leg_f=(30,-8), leg_b=(-28,-12))
    elif kind in ('pillar','singularity'):
        b.update(lean=-4, arm_f=(62,144), arm_b=(78,146))
        c.update(lean=-4, arm_f=(148,164), arm_b=(132,160), leg_f=(26,-10), leg_b=(-26,-12))
    elif kind=='cross':
        c.update(arm_f=(28,142), arm_b=(94,92))
    if u < 1/3:
        q=u*3
        p=lerp_pose(full(a),full(b),smooth(q*2)) if q<.5 else lerp_pose(full(b),full(c),smooth(q*2-1))
    elif u < 2/3:
        p=full(c)
        q=(u-1/3)*3; pulse=q*max(1,hits); w=math.sin(pulse*math.tau)
        if kind in ('rush','dashrush','slice'):
            p.update(lean=24+w*7,arm_f=(98+12*w,90),arm_b=(40-30*w,125))
            if int(pulse)%2:p.update(arm_f=(25,133),arm_b=(94,92))
        elif kind in ('cannon','singularity','pillar','gun'):
            p.update(lean=c['lean']+w*3,arm_f=(c['arm_f'][0]+w*5,c['arm_f'][1]))
    else:
        q=(u-2/3)*3
        if kind in PROJ and q<.72:
            p=full(c);p['lean']+=math.sin(q*hits*math.tau)*2
        else:
            p=lerp_pose(full(c),full(d),smooth(max(0,(q-.72)/.28) if kind in PROJ else q))
    if low:
        p.update(hip=(0,9), leg_f=(66,-34), leg_b=(35,-60))
    if air:
        p.update(ground=False, leg_f=(45,-30), leg_b=(-27,-42))
    if kind in ('rush','dashrush','slice'):
        p['david_glow']=True
    p.update(david_kind=kind, david_phase=u)
    return full(p)


def build():
    moves, poses = {}, {}
    for slot,(name,kind,hits) in TABLE.items():
        air=slot.startswith('air')
        low=slot.startswith('cr') or slot.startswith('air_d') or kind=='sweep'
        sup='ult' in slot
        combo=slot.startswith('combo')
        last=slot in ('combo_lp_4','combo_lk_3')
        level='overhead' if air else 'low' if low else 'mid'
        gap=4 if hits > 1 else 0
        start = 6 if kind in ('jab','kick','cross') else 8 if kind in ('rush','dash','dashrush','slice') else 10 if kind in ('rise','slam','gun') else 16
        if sup: start += 5
        reach = 120 if kind in ('rush','dash','dashrush','slice') else 98 if kind in ('jab','cross') else 104
        damage = 40 if hits == 1 else 24
        if kind in ('cannon','singularity','pillar'): damage = 32 if hits > 1 else 62
        m = AttackData(name,start,(hits-1)*gap+5,18 if sup else 11,
            damage=damage, hitbox=(-10,54 if low else 84,reach,54 if low else 78), level=level, hitstun=24, blockstun=13,
            knockback=28 if hits > 1 else 168, block_knockback=8 if hits > 1 else 38, hitstop=0 if hits > 1 else 4, rehit=gap,
            move_vx=1100 if kind in ('dashrush','slice') else 780 if kind in ('dash','rush') else 0, move_window=(0,start+2) if kind in ('dash','rush','dashrush','slice') else None,
            launch=(250,170) if kind in ('rise','slam','pillar') or sup else None, knockdown=sup or kind in ('slam','pillar','cannon'), hover_air=air,
            spark='ultimate' if sup else 'heavy' if hits > 1 or kind in ('rise','slam') else 'medium', scaling_floor=.58, shake=.65 if sup else .22,
            cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ())
        if kind in PROJ and not combo:
            cfg=PROJ[kind]
            life=(hits-1)*cfg['gap'] + cfg['life']
            pstart = 14 if kind=='gun' else 28 if kind=='pillar' else 34 if kind=='singularity' else 26
            if sup and kind != 'gun':
                pstart += 8
            pd=ProjectileData(f'david:{kind}:{slot}', 62 if sup else 50, cfg['speed'], cfg['size'], (64,48),
                lifetime=life, power=8 if sup else 4, colors=cfg['colors'], hitstun=max(24,cfg['gap']+18), blockstun=15, knockback=0 if hits > 1 else 176, block_knockback=0,
                hitstop=0 if hits > 1 else 4, rehit=cfg['gap'] if hits > 1 else 0, launch=(260,170) if kind != 'gun' else None, knockdown=kind != 'gun', scaling_floor=.58, spark='ultimate' if sup else 'heavy', level=level, shake=.8 if kind in ('cannon','singularity') else .3)
            m=AttackData(name,pstart,1,life+22,projectile=pd,projectile_frame=pstart,hover_air=air,spark='ultimate' if sup else 'heavy',shake=.8 if kind in ('cannon','singularity') else .25)
        moves[slot]=m
        poses[slot]=[pose_at(slot,u,m) for u in (0,.17,.33,.5,.67,.84,1)]
    for dst,src in ALIASES.items():
        moves[dst]=replace(moves[src])
        poses[dst]=poses[src]
    poses['idle']=[dict(BASE, hip=(0, y), head=(0, .3*y)) for y in (0,.6,0,-.5)]
    poses['intro']=[dict(BASE,arm_f=(26,28),arm_b=(14,105)),dict(BASE,arm_f=(70,144),arm_b=(20,120)),dict(BASE)]
    poses['win']=[dict(BASE,lean=-2,arm_f=(62,144),arm_b=(-10,105)),dict(BASE,lean=4,arm_f=(42,132),arm_b=(16,110))]
    rig=dict(
        david_sprite=True, hair_style='david', hair=(48,40,44), hair_dark=(20,18,22), hair_hi=(88,84,90), eye=(82,172,238), skin=(240,194,165),
        torso=(246,230,60), under=(38,40,46), belt=(164,176,186), arm_up=(246,230,60), arm_lo=(232,236,240),
        leg_up=(92,118,146), leg_lo=(78,102,132), boot=(120,124,132), aura=(108,255,190), scale=1.08, canvas_w=180,
        has_chain=True, glove=None, armor=None, headband=None, whiskers=None, scar=None
    )
    return CharacterData(id='david_martinez', name='David Martinez', anime='Cyberpunk: Edgerunners', title='Sandevistan', accent=(108,255,190),
        rig=rig, moves=moves, poses=poses, stand_h=82, crouch_h=48, air_h=60, pushbox_w=34, walk_speed=265, back_speed=210, dash_speed=960, jump_velocity=570, jump_forward=168, jump_back=138)


def run_poses(n=12):
    from sprites import full
    for i in range(n):
        a=i*math.tau/n;f=math.sin(a);back=math.sin(a+math.pi)
        yield full(dict(BASE,lean=21,hip=(1,-1.1*abs(math.cos(a))),head=(1,0),
            leg_f=(43*f,34*f-42*max(0,math.cos(a))),leg_b=(43*back,34*back-42*max(0,math.cos(a+math.pi))),
            arm_f=(12-48*f,75-29*f),arm_b=(12-48*back,75-29*back)))

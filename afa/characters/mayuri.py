"""Mayuri Kurotsuchi — venenos, agulhas e Konjiki Ashisogi Jizō."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
from characters.ninja_rework import SLOTS, ALIASES

ROWS=[
 ('Estocada de bisturi', 'slash', 1),
 ('Chute lateral', 'kick', 1),
 ('Sequência de lâmina', 'rush', 5),
 ('Névoa venenosa', 'poison', 6),
 ('Ashisogi Jizō: estocada tóxica', 'lance', 5),
 ('Konjiki Ashisogi Jizō', 'goddess', 18),
 ('Passo e corte', 'dash', 1),
 ('Golpe de retorno', 'reverse', 1),
 ('Corte ascendente', 'rise', 3),
 ('Dardos nervosos', 'needle', 8),
 ('Círculo de toxinas', 'field', 10),
 ('Soro devastador', 'serum', 12),
 ('Corte rasteiro', 'low', 1),
 ('Rasteira', 'kick', 1),
 ('Agulhas ascendentes', 'needle', 6),
 ('Poison mist rente ao solo', 'poison', 5),
 ('Selo tóxico', 'field', 8),
 ('Explosão venenosa', 'burst', 12),
 ('Corte aéreo', 'slash', 1),
 ('Chute aéreo', 'kick', 1),
 ('Lâmina ascendente aérea', 'rise', 3),
 ('Mergulho com bisturi', 'drop', 3),
 ('Rajada de agulhas aérea', 'needle', 7),
 ('Névoa aérea', 'poison', 5),
 ('Konjiki aérea', 'goddess', 16),
 ('Corte diagonal', 'drop', 1),
 ('Chute descendente', 'kick', 1),
 ('Lança de Ashisogi diagonal', 'lance', 6),
 ('Campo tóxico aéreo', 'field', 8),
 ('Serum dive', 'serum', 12),
 ('Shunpo de dissecação', 'dash', 2),
 ('Mar de veneno', 'burst', 18),
 ('Konjiki: rainha dourada', 'goddess', 24),
 ('Laboratório das toxinas', 'field', 18),
 ('Rajada aérea de veneno', 'burst', 18),
 ('Konjiki aérea suprema', 'goddess', 24),
 ('Laboratório aéreo', 'field', 18),
 ('Toque curto', 'slash', 1),
 ('Cotovelada venenosa', 'reverse', 1),
 ('Joelhada', 'kick', 1),
 ('Estocada para cima', 'rise', 1),
 ('Corte horizontal amplo', 'slash', 1),
 ('Passo de pressão', 'dash', 1),
 ('Perfuração final', 'drop', 1),
]
TABLE=dict(zip(SLOTS,ROWS))
PROJ={
 'poison':(6,(150,110),350),
 'needle':(5,(170,90),620),
 'field':(7,(220,160),0),
 'serum':(6,(190,130),0),
 'burst':(6,(220,170),0),
 'goddess':(7,(260,220),0),
 'lance':(6,(165,85),540),
}
BASE=dict(lean=2,hip=(0,4),head=(0,0),arm_f=(24,34),arm_b=(-18,52),leg_f=(13,-3),leg_b=(-20,0),ground=True,sword_angle=88.,sword_len=52.,coat_wind=0.)

def spec(slot):
    return TABLE.get(ALIASES.get(slot,slot), ROWS[0])

def count(name):
    return spec(name.split(':',2)[2])[2]

def pose_at(slot,u,m):
    from sprites import full, lerp_pose
    _,k,n=spec(slot);u=max(0,min(1,u))
    a=dict(BASE)
    b=dict(a,lean=-8,arm_f=(-35,120),arm_b=(-12,102),sword_angle=-110.,coat_wind=4.)
    c=dict(a,lean=20,hip=(4,2),arm_f=(86,92),arm_b=(-26,62),leg_f=(33,-2),leg_b=(-33,-15),sword_angle=10.,coat_wind=12.)
    if k=='reverse':
        b.update(sword_angle=70.,arm_f=(18,44));c.update(sword_angle=-36.,arm_f=(94,116),lean=-8)
    if k=='low':
        b.update(hip=(1,12),sword_angle=150.);c.update(hip=(5,12),sword_angle=26.,arm_f=(72,58),lean=27)
    if k=='rise':
        b.update(sword_angle=122.,arm_f=(20,34));c.update(sword_angle=-74.,arm_f=(138,166),lean=-14)
    if k=='drop':
        b.update(sword_angle=-102.,arm_f=(130,162));c.update(sword_angle=60.,arm_f=(63,38),lean=33)
    if k in ('rush','dash'):
        b.update(lean=34,arm_f=(-34,26),sword_angle=155.,leg_f=(42,-24),leg_b=(-42,-23));c.update(lean=28,sword_angle=-20.)
    if k=='kick':
        b.update(lean=-12,leg_f=(60,-28),arm_f=(22,88));c.update(lean=-18,leg_f=(102,92),arm_f=(30,108),arm_b=(-20,60))
    if k in PROJ:
        b.update(lean=-5,arm_f=(40,142),arm_b=(34,118),sword_angle=96.);c.update(lean=16,arm_f=(90,90),arm_b=(30,102),coat_wind=18.)
    if k=='needle':
        b.update(lean=0,arm_f=(38,145),arm_b=(45,130));c.update(lean=10,arm_f=(98,86),arm_b=(62,100))
    if k=='poison':
        b.update(arm_f=(30,146),arm_b=(40,128));c.update(lean=6,arm_f=(84,98),arm_b=(65,108))
    if k=='field':
        b.update(lean=2,arm_f=(46,150),arm_b=(56,145),sword_angle=108.);c.update(lean=-4,hip=(2,8),arm_f=(122,168),arm_b=(108,160),sword_angle=-6.)
    if k=='goddess':
        b.update(lean=-2,arm_f=(56,154),arm_b=(66,150),sword_angle=100.);c.update(lean=2,hip=(1,6),arm_f=(136,176),arm_b=(124,168),sword_angle=0.)
    if k=='serum':
        b.update(lean=-6,arm_f=(126,164),arm_b=(-5,50),sword_angle=-80.);c.update(lean=36,hip=(4,16),arm_f=(70,36),arm_b=(35,22),sword_angle=64.)
    if k=='lance':
        b.update(lean=4,arm_f=(20,138),arm_b=(60,126),sword_angle=86.);c.update(lean=22,arm_f=(118,94),arm_b=(40,100),sword_angle=2.)
    if u<1/3:
        p=lerp_pose(full(a),full(b),smooth(u*6)) if u<1/6 else lerp_pose(full(b),full(c),smooth(u*6-1))
    elif u<2/3:
        p=dict(c)
        w=math.sin((u*3-1)*math.tau*max(1,n if k not in PROJ else 2))
        p.update(sword_angle=c['sword_angle']+w*(54 if k in ('rush','dash') else 16),lean=c['lean']+w*4,arm_f=(c['arm_f'][0]+w*10,c['arm_f'][1]+w*9))
    else:
        q=(u-2/3)*3
        p=dict(c) if k in PROJ and q<.72 else lerp_pose(full(c),full(a),smooth((q-.72)/.28 if k in PROJ else q))
    if slot.startswith('cr'):
        p.update(hip=(2,10),leg_f=(66,-34),leg_b=(34,-58))
    if slot.startswith('air') or slot=='d_air_hv':
        p.update(ground=False,leg_f=(46,-32),leg_b=(-28,-45))
    p['mayuri_poison']=1 if k in ('poison','field','burst','goddess') and .18<u<.86 else 0
    p['mayuri_coat']=1
    p['mayuri_draw']=k in ('slash','reverse','low','rise','drop','rush','dash','lance') and .10<u<.91
    p['coat_wind']=p.get('coat_wind',0)+math.sin(u*math.tau*3)*2
    return full(p)

def build():
    moves={};poses={}
    for slot,(name,k,n) in TABLE.items():
        air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;combo=slot.startswith('combo');last=slot in ('combo_lp_4','combo_lk_3')
        level='overhead' if air else 'low' if low else 'mid';gap=6 if n>1 else 0;start=9 if k in ('rush','dash') else 6
        m=AttackData(name,start,(n-1)*gap+5,17 if last else 10,damage=45 if n==1 else 28,hitbox=(-10,85 if not low else 55,125,80 if not low else 54),level=level,hitstun=25,blockstun=14,knockback=30 if combo and not last else 170,block_knockback=10 if n>1 else 38,hitstop=0 if n>1 else 4,rehit=gap,move_vx=1000 if k in ('rush','dash') else 0,move_window=(1,start) if k in ('rush','dash') else None,hover_air=air,spark='heavy' if n>1 or last else 'medium',scaling_floor=.6,cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ())
        if k in PROJ:
            gap,size,speed=PROJ[k];life=(n-1)*gap+5
            start=125 if k=='goddess' else 60 if k in ('burst','field') and sup else 34 if k in ('serum','field','burst') else 14
            pd=ProjectileData(f'mayuri_video:{k}:{slot}',65,speed,size,(48,44),lifetime=life+(90 if speed else 0),power=8 if sup else 4,colors=((245,252,214),(125,228,86)) if k in ('poison','field') else ((233,248,255),(76,196,255)),hitstun=max(26,gap+14),blockstun=16,knockback=0,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,launch=(250,150),knockdown=True,scaling_floor=.60,spark='heavy',level=level)
            m=AttackData(name,start,1,life+36,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
        moves[slot]=m
        poses[slot]=[pose_at(slot,u,m) for u in (0,.15,.33,.5,.66,.85,1)]
    for dst,src in ALIASES.items():
        moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(BASE,hip=(0,i),coat_wind=j) for i,j in ((0,0),(.7,2),(0,1),(-.6,-1))]
    poses['intro']=[dict(BASE,hip=(0,0),arm_f=(18,70),arm_b=(-10,40),sword_angle=88.),dict(BASE,hip=(0,0),arm_f=(75,146),arm_b=(35,120),sword_angle=-40.,coat_wind=12.),dict(BASE,hip=(0,0),arm_f=(32,38),arm_b=(-12,52),sword_angle=88.)]
    poses['win']=[dict(BASE,hip=(0,0),arm_f=(12,80),arm_b=(-12,52),sword_angle=88.,coat_wind=4.),dict(BASE,hip=(0,0),arm_f=(12,80),arm_b=(-12,52),sword_angle=88.,coat_wind=0.)]
    rig=dict(mayuri_sprite=True,mayuri_skin='base',skin=(245,245,245),hair=(46,77,188),eye=(249,203,74),torso=(24,24,32),under=(16,16,22),belt=(238,240,243),arm_up=(240,240,240),arm_lo=(240,240,240),glove=(245,245,245),leg_up=(22,22,29),leg_lo=(22,22,29),boot=(236,236,230),armor=None,aura=(105,232,86),canvas_w=640,scale=1.13)
    return CharacterData(id='mayuri',name='Mayuri Kurotsuchi',anime='Bleach',title='Ashisogi Jizō · Venenos · Konjiki',accent=(134,219,74),moves=moves,rig=rig,poses=poses,walk_speed=182,back_speed=146,dash_speed=620,jump_velocity=500)

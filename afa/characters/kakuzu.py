"""Kakuzu: elemental and thread techniques."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
BASE=dict(lean=2,hip=(0,0),head=(0,0),arm_f=(34,125),arm_b=(-25,40),leg_f=(23,-5),leg_b=(-27,-9),ground=True)
ROWS=[
('lp','Palma de fios','jab',1),('lk','Chute lateral','kick',1),('hv','Sequência de fios','thread',3),('sp','Katon: esfera flamejante','fire',2),('sk','Doton: erupção','earth',2),('ult','Fūton: turbilhão','wind',8),
('f_lp','Palma em avanço','jab',1),('f_lk','Chute em avanço','kick',1),('f_hv','Investida de fios','rush',5),('f_sp','Raiton: descarga azul','lightning',6),('f_sk','Fios ascendentes','thread',5),('f_ult','Katon: tempestade','fire',12),
('cr_lp','Palma baixa','jab',1),('cr_lk','Rasteira','sweep',1),('cr_hv','Fios ascendentes','rise',2),('cr_sp','Doton: pilares','earth',3),('cr_sk','Rede negra','thread',4),('cr_ult','Erupção de fios','thread',8),
('air_lp','Palma aérea','jab',1),('air_lk','Chute aéreo','kick',1),('air_hv','Avanço aéreo','rush',3),('air_d_hv','Queda de terra','drop',2),('air_sp','Katon aéreo','fire',3),('air_sk','Raiton aéreo','lightning',5),('air_ult','Turbilhão aéreo','wind',9),
('air_d_lp','Palma diagonal','jab',1),('air_d_lk','Chute descendente','sweep',1),('air_d_sp','Katon diagonal','fire',4),('air_d_sk','Fios descendentes','thread',4),('air_d_ult','Doton aéreo','earth',6),('throw','Arremesso de fios','jab',1),
('sp_ult','Fogo e vento: rajada combinada','combo',30),('sk_ult','Máscaras: tempestade elemental','storm',50),('hv_ult','Rede de fios','thread',12),('air_sp_ult','Rajada combinada aérea','combo',30),('air_sk_ult','Tempestade elemental aérea','storm',50),('air_hv_ult','Rede de fios aérea','thread',12),
('combo_lp_1','Palma breve','jab',1),('combo_lp_2','Palma cruzada','cross',1),('combo_lp_3','Passo veloz','rush',1),('combo_lp_4','Palma ascendente','rise',1),('combo_lk_1','Chute lateral','kick',1),('combo_lk_2','Rasteira','sweep',1),('combo_lk_3','Chute ascendente','rise',1)]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
TABLE={s:(n,k,h) for s,n,k,h in ROWS}
PROJECTILES={'fire':(8,(132,110),420),'earth':(12,(150,120),0),'thread':(7,(135,120),0),'wind':(6,(175,115),470),'lightning':(6,(152,100),520),'combo':(4,(240,135),0),'storm':(4,(220,160),0)}
TECH={s:(k,h,*PROJECTILES[k]) for s,_,k,h in ROWS if k in PROJECTILES}
def style(slot):return TABLE.get(ALIASES.get(slot,slot),('', 'slash',1))[1]
def pose_at(slot,u,m):
    from sprites import full,lerp_pose
    k=style(slot);u=max(0,min(1,u));air=slot.startswith('air') or slot=='d_air_hv';low=slot.startswith('cr')
    g=dict(BASE,ground=not air);prep=dict(g,lean=-14,arm_f=(-36,116),arm_b=(35,130),scythe_angle=-145);hit=dict(g,lean=24,arm_f=(88,91),arm_b=(-28,110),hip=(3,0),scythe_angle=8)
    if k in ('kick','sweep'):
        prep.update(leg_f=(70,-40),scythe_angle=-95);hit.update(lean=-13,leg_f=(103,93),arm_f=(35,130),scythe_angle=-110)
        if k=='sweep':hit.update(lean=24,hip=(0,8),leg_f=(86,80),leg_b=(-38,-35))
    elif k=='jab':hit.update(arm_b=(94,90),arm_f=(20,120),scythe_angle=-85)
    elif k=='rise':prep.update(hip=(0,6),scythe_angle=45);hit.update(lean=-12,arm_f=(138,165),scythe_angle=-115)
    elif k=='drop':prep.update(arm_f=(150,166),scythe_angle=-105);hit.update(lean=32,arm_f=(45,18),scythe_angle=50)
    elif k=='seal':prep.update(lean=1,arm_f=(32,134),arm_b=(48,142),scythe_angle=-75);hit.update(lean=0,arm_f=(26,145),arm_b=(40,143),scythe_angle=-75)
    elif k=='rush':prep.update(lean=32,leg_f=(45,-22),leg_b=(-42,-18),scythe_angle=-125)
    if k in PROJECTILES:
        prep.update(lean=3,arm_f=(43,150),arm_b=(48,143));hit.update(lean=12,arm_f=(88,91),arm_b=(15,125))
        if k=='earth':hit.update(lean=36,hip=(2,6),arm_f=(50,18),arm_b=(34,30))
        if k in ('combo','storm'):hit.update(lean=-5,arm_f=(65,121),arm_b=(-48,75))
    if k=='cross':hit.update(arm_f=(26,135),arm_b=(91,90))
    if low:
        prep.update(hip=(0,8),leg_f=(65,-42),leg_b=(35,-60));hit.update(hip=(2,8),leg_b=(35,-60))
    if u<1/3:
        q=u*3;p=lerp_pose(full(g),full(prep),smooth(min(1,q*1.6))) if q<.65 else lerp_pose(full(prep),full(hit),smooth((q-.65)/.35))
    elif u<2/3:
        q=u*3-1;p=dict(hit);w=math.sin(q*math.tau*max(1,m.active/max(1,m.rehit or m.active)))
        if k in ('spin','rush','return','storm'):p.update(scythe_angle=-140+q*360*max(1,m.active/max(1,m.rehit or m.active)),arm_f=(78+16*w,88+8*w),lean=18+9*w)
        if k=='rush':p.update(leg_f=(32+25*w,-12),leg_b=(-32-25*w,-12))
    else:
        q=u*3-2;hold=.7 if m.projectile else 0;p=full(hit) if q<hold else lerp_pose(full(hit),full(g),smooth((q-hold)/max(.001,1-hold)))
    p=full(p);p.pop('kakuzu_form',None)
    return p

def build():
    moves={};poses={}
    for slot,name,k,h in ROWS:
        air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;gap=7 if h>1 else 0
        start=20 if k=='rush' else 13 if k=='unused' else 6; rush=k=='rush'; combo=slot.startswith('combo_');last=slot in ('combo_lp_4','combo_lk_3')
        cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ()
        m=AttackData(name,start,(h-1)*gap+3 if h>1 else 5,12 if not last else 17,damage=42 if h==1 else 28,hitbox=(-8,85 if not low else 55,88,78 if not low else 50),level='overhead' if air else 'low' if low else 'mid',hitstun=23,blockstun=13,knockback=165 if not combo or last else 25,block_knockback=12 if h>1 else 40,hitstop=0 if h>1 else 5,rehit=gap,move_vx=1200 if rush else 0,move_window=(3,start) if rush else None,teleport=(start-2,38) if k=='unused' else None,hover_air=air,spark='heavy' if h>1 else 'medium',shake=.30,scaling_floor=.6,cancels=cancels)
        if k in PROJECTILES:
            interval,size,speed=PROJECTILES[k];life=(h-1)*interval+3 if h>1 else 3;start=32 if k in ('combo','storm') else 18
            # Travel time is excluded from the hit budget and capped on contact.
            pd=ProjectileData(f'kakuzu:{k}:{slot}',65,speed,size,(50,44),lifetime=life+(90 if speed else 0),power=7 if sup else 4,colors=((255,245,245),(225,35,62)),hitstun=max(24,interval+10),blockstun=14,knockback=0,block_knockback=10,hitstop=0,rehit=interval if h>1 else 0,launch=(210,160),knockdown=True,scaling_floor=.60,spark='heavy',level='overhead' if air else 'low' if low else 'mid')
            m=AttackData(name,start,1,life+24,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
        moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.15,.3,.4,.5,.6,.75,1)]
    for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(BASE,hip=(0,i)) for i in (0,.8,0,-.6)]
    rig=dict(skin=(193,156,118),hair=(43,44,37),hair_style='kakuzu',eye=(97,217,133),itachi_attire=True,kakuzu_attire=True,torso=(26,28,32),under=(26,28,32),belt=(26,28,32),arm_up=(26,28,32),arm_lo=(26,28,32),glove=None,leg_up=(42,44,52),leg_lo=(227,228,226),boot=(42,82,168),armor=None,aura=(73,180,155),canvas_w=440)
    return CharacterData(id='kakuzu',name='Kakuzu',anime='Naruto',title='Akatsuki · Fios e máscaras elementais',accent=(83,160,137),moves=moves,rig=rig,poses=poses,walk_speed=147,back_speed=120,dash_speed=400,jump_velocity=470,max_health=2200)

def final_form(f):
    return f.data.id=='kakuzu' and 0 < f.health <= f.data.max_health/3

def form_data(data):
    from copy import copy
    c=copy(data);c.rig=dict(data.rig,kakuzu_form=True,itachi_attire=False,torso=(41,42,48),under=(41,42,48),arm_up=data.rig['skin'],arm_lo=data.rig['skin'],belt=(218,216,193),leg_up=(63,70,89))
    return c

def damage_multiplier(a,d):
    return (1.25 if final_form(a) else 1.)*(1.30 if final_form(d) else 1.)

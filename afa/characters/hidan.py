"""Hidan: procedural arcade adaptation."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
BASE=dict(lean=-3,hip=(0,0),head=(0,0),arm_f=(26,122),arm_b=(-18,30),leg_f=(24,-5),leg_b=(-28,-9),ground=True,scythe_angle=-67.)
ROWS=[
('lp','Golpe curto','jab',1),('lk','Chute lateral','kick',1),('hv','Foice tripla: sequência','spin',3),('sp','Foice: arco carmesim','arc',3),('sk','Foice: retorno','return',5),('ult','Espiral carmesim','storm',8),
('f_lp','Avanço da foice','slash',1),('f_lk','Chute em avanço','kick',1),('f_hv','Giro em avanço','rush',4),('f_sp','Foice: arco distante','arc',4),('f_sk','Retorno circular','return',5),('f_ult','Tempestade de arcos','storm',12),
('cr_lp','Golpe baixo','jab',1),('cr_lk','Rasteira','sweep',1),('cr_hv','Foice ascendente','rise',2),('cr_sp','Arco rasteiro','arc',3),('cr_sk','Giro rasteiro','spin',4),('cr_ult','Campo carmesim','seal',6),
('air_lp','Golpe aéreo','slash',1),('air_lk','Chute aéreo','kick',1),('air_hv','Giro aéreo','spin',3),('air_d_hv','Queda da foice','drop',2),('air_sp','Arco aéreo','arc',3),('air_sk','Retorno aéreo','return',4),('air_ult','Espiral aérea','storm',8),
('air_d_lp','Golpe diagonal','slash',1),('air_d_lk','Chute descendente','sweep',1),('air_d_sp','Arco diagonal','arc',3),('air_d_sk','Giro descendente','drop',3),('air_d_ult','Campo carmesim aéreo','seal',6),('throw','Arremesso circular','spin',1),
('sp_ult','Forma carmesim: campo de chakra','seal',8),('sk_ult','Foice tripla: tempestade final','storm',14),('hv_ult','Dança da foice','rush',7),('air_sp_ult','Campo de chakra aéreo','seal',8),('air_sk_ult','Tempestade final aérea','storm',14),('air_hv_ult','Dança aérea','rush',7),
('combo_lp_1','Foice curta','slash',1),('combo_lp_2','Palma','jab',1),('combo_lp_3','Giro lateral','spin',1),('combo_lp_4','Arco ascendente','rise',1),('combo_lk_1','Chute lateral','kick',1),('combo_lk_2','Rasteira','sweep',1),('combo_lk_3','Giro final','spin',1)]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
TABLE={s:(n,k,h) for s,n,k,h in ROWS}
PROJECTILES={'arc':(9,(126,100),420),'return':(8,(158,112),380),'storm':(7,(186,156),0),'seal':(13,(180,145),0)}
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
    p=full(p);p['hidan_form']=k=='seal' and .20<u<.92
    return p

def build():
    moves={};poses={}
    for slot,name,k,h in ROWS:
        air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;gap=7 if h>1 else 0
        start=20 if k=='rush' else 13 if k=='unused' else 6; rush=k=='rush'; combo=slot.startswith('combo_');last=slot in ('combo_lp_4','combo_lk_3')
        cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ()
        m=AttackData(name,start,(h-1)*gap+3 if h>1 else 5,12 if not last else 17,damage=42 if h==1 else 28,hitbox=(-8,85 if not low else 55,88,78 if not low else 50),level='overhead' if air else 'low' if low else 'mid',hitstun=23,blockstun=13,knockback=165 if not combo or last else 25,block_knockback=12 if h>1 else 40,hitstop=0 if h>1 else 5,rehit=gap,move_vx=1200 if rush else 0,move_window=(3,start) if rush else None,teleport=(start-2,38) if k=='unused' else None,hover_air=air,spark='heavy' if h>1 else 'medium',shake=.30,scaling_floor=.6,cancels=cancels)
        if k in PROJECTILES:
            interval,size,speed=PROJECTILES[k];life=(h-1)*interval+3 if h>1 else 3;start=32 if k in ('seal','storm') else 18
            # Travel time is excluded from the hit budget and capped on contact.
            pd=ProjectileData(f'hidan:{k}:{slot}',65,speed,size,(50,44),lifetime=life+(90 if speed else 0),power=7 if sup else 4,colors=((255,245,245),(225,35,62)),hitstun=max(24,interval+10),blockstun=14,knockback=0,block_knockback=10,hitstop=0,rehit=interval if h>1 else 0,launch=(210,160),knockdown=True,scaling_floor=.60,spark='heavy',level='overhead' if air else 'low' if low else 'mid')
            m=AttackData(name,start,1,life+24,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
        moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.15,.3,.4,.5,.6,.75,1)]
    for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(BASE,hip=(0,i)) for i in (0,.8,0,-.6)]
    rig=dict(skin=(236,190,159),hair=(193,195,201),hair_style='hidan',eye=(48,38,47),itachi_attire=True,hidan_attire=True,torso=(26,28,32),under=(26,28,32),belt=(26,28,32),arm_up=(26,28,32),arm_lo=(26,28,32),glove=None,leg_up=(42,44,52),leg_lo=(227,228,226),boot=(42,82,168),armor=None,aura=(220,38,65),canvas_w=440)
    return CharacterData(id='hidan',name='Hidan',anime='Naruto',title='Akatsuki · Foice tripla · Regeneração',accent=(205,43,65),moves=moves,rig=rig,poses=poses,walk_speed=148,back_speed=120,dash_speed=410,jump_velocity=470,max_health=2600)

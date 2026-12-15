"""Konan — procedural paper techniques inspired by reference gameplay."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
BASE=dict(lean=-2,hip=(0,0),head=(0,0),arm_f=(42,124),arm_b=(-32,112),leg_f=(17,-2),leg_b=(-20,-7),ground=True)
ROWS=[
('lp','Palma de papel','palm',1),('lk','Chute curto','kick',1),('hv','Sequência de folhas','fan',5),('sp','Disco de origami','disc',3),('sk','Leque de papel','fan',4),('ult','Tempestade de papel','column',14),
('f_lp','Palma em avanço','cross',1),('f_lk','Chute em avanço','kick',1),('f_hv','Investida de origami','rush',3),('f_sp','Disco de papel veloz','disc',10),('f_sk','Rajada de folhas','stream',5),('f_ult','Vórtice de origami','vortex',22),
('cr_lp','Palma baixa','palm',1),('cr_lk','Rasteira','sweep',1),('cr_hv','Ascensão de folhas','rise',2),('cr_sp','Papel rasteiro','stream',3),('cr_sk','Cortina de papel','fan',4),('cr_ult','Coluna de origami','column',15),
('air_lp','Palma aérea','palm',1),('air_lk','Chute aéreo','kick',1),('air_hv','Giro de papel','fan',3),('air_d_hv','Queda de origami','drop',2),('air_sp','Disco aéreo','disc',3),('air_sk','Asas de origami','wings',8),('air_ult','Chuva de folhas','rain',14),
('air_d_lp','Palma descendente','palm',1),('air_d_lk','Chute descendente','sweep',1),('air_d_sp','Rajada diagonal','stream',5),('air_d_sk','Asas descendentes','wings',8),('air_d_ult','Cascata de papel','rain',15),('throw','Passagem de origami','cross',1),
('sp_ult','Anjo de papel: tempestade','cinema',22),('sk_ult','Dança do Shikigami','vortex',23),('hv_ult','Asas: chuva de origami','rain',18),('air_sp_ult','Anjo de papel aéreo','cinema',22),('air_sk_ult','Dança aérea do Shikigami','vortex',23),('air_hv_ult','Chuva de origami aérea','rain',18),
('combo_lp_1','Palma de papel','palm',1),('combo_lp_2','Palma cruzada','cross',1),('combo_lp_3','Leque ascendente','rise',1),('combo_lp_4','Rajada breve','cross',1),('combo_lk_1','Chute lateral','kick',1),('combo_lk_2','Rasteira','sweep',1),('combo_lk_3','Chute ascendente','rise',1)]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
TABLE={s:(n,k,h) for s,n,k,h in ROWS}
PROJECTILES={'fan':(7,(124,104),0),'disc':(6,(78,78),510),'stream':(7,(125,100),450),'column':(6,(160,260),0),'vortex':(5,(170,220),0),'wings':(6,(180,150),0),'rain':(6,(220,220),0),'cinema':(6,(255,270),0)}
TECH={s:(k,h,*PROJECTILES[k]) for s,_,k,h in ROWS if k in PROJECTILES}
def style(slot):return TABLE.get(ALIASES.get(slot,slot),('', 'palm',1))[1]
def pose_at(slot,u,m):
    from sprites import full,lerp_pose
    k=style(slot);u=max(0,min(1,u));air=slot.startswith('air') or slot=='d_air_hv';low=slot.startswith('cr')
    g=dict(BASE,ground=not air);prep=dict(g,lean=-7,arm_f=(24,156),arm_b=(-44,130));hit=dict(g,lean=5,arm_f=(76,120),arm_b=(35,150))
    if k in ('kick','sweep'):
        prep.update(leg_f=(70,-40));hit.update(lean=-13,leg_f=(103,93),arm_f=(35,130))
        if k=='sweep':hit.update(lean=24,hip=(0,8),leg_f=(86,80),leg_b=(-38,-35))
    elif k=='rise':hit.update(arm_f=(105,164),lean=-10)
    elif k=='drop':hit.update(arm_f=(65,35),lean=22)
    elif k=='cross':hit.update(arm_f=(42,145),arm_b=(84,100))
    elif k=='rush':prep.update(lean=32,arm_f=(-42,25),arm_b=(-35,18),leg_f=(48,-24),leg_b=(-47,-18));hit.update(lean=25,arm_f=(90,98),arm_b=(-30,70))
    if k in PROJECTILES:
        prep.update(lean=-5,arm_f=(38,162),arm_b=(-35,152));hit.update(lean=3,arm_f=(88,118),arm_b=(-38,116))
        if k in ('column','vortex'):hit.update(arm_f=(85,130),arm_b=(-60,145))
        if k in ('cinema','rain','wings'):hit.update(arm_f=(88,108),arm_b=(-75,-95),lean=-5)
    if low:prep.update(hip=(0,8),leg_f=(65,-42),leg_b=(35,-60));hit.update(hip=(2,8),leg_b=(35,-60))
    if u<1/3:
        q=u*3;p=lerp_pose(full(g),full(prep),smooth(min(1,q*1.6))) if q<.65 else lerp_pose(full(prep),full(hit),smooth((q-.65)/.35))
    elif u<2/3:
        p=dict(hit);w=math.sin((u*3-1)*math.tau*2);p.update(arm_f=(hit['arm_f'][0]+5*w,hit['arm_f'][1]+7*w),arm_b=(hit['arm_b'][0]-6*w,hit['arm_b'][1]+5*w))
    else:
        q=u*3-2;hold=.82 if m.projectile else 0;p=full(hit) if q<hold else lerp_pose(full(hit),full(g),smooth((q-hold)/max(.001,1-hold)))
    p=full(p);p.update(konan_u=u,konan_style=k,konan_wings=k in ('cinema','rain','wings') and .18<u<.96);return p

def build():
    moves={};poses={}
    for slot,name,k,h in ROWS:
        air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;gap=7 if h>1 else 0
        start=20 if k=='rush' else 13 if k=='unused' else 6; rush=k=='rush'; combo=slot.startswith('combo_');last=slot in ('combo_lp_4','combo_lk_3')
        cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ()
        m=AttackData(name,start,(h-1)*gap+3 if h>1 else 5,12 if not last else 17,damage=42 if h==1 else 28,hitbox=(-8,85 if not low else 55,108,78 if not low else 50),level='overhead' if air else 'low' if low else 'mid',hitstun=23,blockstun=13,knockback=165 if not combo or last else 25,block_knockback=12 if h>1 else 40,hitstop=0 if h>1 else 5,rehit=gap,move_vx=1200 if rush else 0,move_window=(3,start) if rush else None,teleport=(start-2,38) if k=='unused' else None,hover_air=air,spark='heavy' if h>1 else 'medium',shake=.30,scaling_floor=.6,cancels=cancels)
        if k in PROJECTILES:
            interval,size,speed=PROJECTILES[k];life=(h-1)*interval+3 if h>1 else 3;start=32 if k in ('cinema','rain','wings') else 18
            # Travel time is excluded from the hit budget and capped on contact.
            pd=ProjectileData(f'konan:{k}:{slot}',65,speed,size,(50,44),lifetime=life+(90 if speed else 0),power=7 if sup else 4,colors=((246,249,255),(88,151,236)),hitstun=max(24,interval+10),blockstun=14,knockback=0,block_knockback=10,hitstop=0,rehit=interval if h>1 else 0,launch=(210,160),knockdown=True,scaling_floor=.60,spark='heavy',level='overhead' if air else 'low' if low else 'mid')
            m=AttackData(name,start,1,life+32,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
        moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.15,.3,.4,.5,.6,.75,1)]
    for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(BASE,hip=(0,i)) for i in (0,.8,0,-.6)]
    rig=dict(skin=(238,199,174),hair=(107,113,166),hair_style='konan',eye=(166,111,63),itachi_attire=True,konan_attire=True,torso=(26,28,32),under=(26,28,32),belt=(26,28,32),arm_up=(26,28,32),arm_lo=(26,28,32),glove=None,leg_up=(42,44,52),leg_lo=(76,81,108),boot=(48,55,81),armor=None,aura=(104,170,255),canvas_w=440)
    return CharacterData(id='konan',name='Konan',anime='Naruto',title='Akatsuki · Dança do Shikigami',accent=(132,142,209),moves=moves,rig=rig,poses=poses,walk_speed=149,back_speed=125,dash_speed=415,jump_velocity=480,max_health=2625)

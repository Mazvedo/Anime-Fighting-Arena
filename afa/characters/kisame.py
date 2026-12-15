"""Kisame: original water and Samehada game techniques."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
BASE=dict(lean=2,hip=(0,0),head=(0,0),arm_f=(34,125),arm_b=(-25,40),leg_f=(23,-5),leg_b=(-27,-9),ground=True,samehada_angle=-148)
ROWS=[
('lp','Samehada: golpe curto','slash',1),('lk','Chute lateral','kick',1),('hv','Samehada: sequência','spin',3),('sp','Suiton: onda crescente','wave',3),('sk','Samehada: giro em avanço','rush',4),('ult','Suiton: tubarão de água','shark',4),
('f_lp','Samehada: corte em avanço','slash',1),('f_lk','Chute em avanço','kick',1),('f_hv','Samehada: impacto ascendente','rise',3),('f_sp','Suiton: projétil de tubarão','shark',3),('f_sk','Samehada: retorno','spin',4),('f_ult','Suiton: dragão de água','dragon',5),
('cr_lp','Samehada: arco baixo','slash',1),('cr_lk','Rasteira','sweep',1),('cr_hv','Samehada: levantamento','rise',2),('cr_sp','Suiton: coluna de água','pillar',3),('cr_sk','Samehada: giro baixo','spin',3),('cr_ult','Suiton: onda explosiva','wave',6),
('air_lp','Samehada: arco aéreo','slash',1),('air_lk','Chute aéreo','kick',1),('air_hv','Samehada: giro aéreo','spin',3),('air_d_hv','Samehada: impacto descendente','drop',2),('air_sp','Suiton: tubarão aéreo','shark',3),('air_sk','Samehada: avanço aéreo','rush',4),('air_ult','Suiton: dragão aéreo','dragon',5),
('air_d_lp','Samehada: corte diagonal','slash',1),('air_d_lk','Chute descendente','sweep',1),('air_d_sp','Suiton: onda diagonal','wave',4),('air_d_sk','Samehada: giro descendente','spin',4),('air_d_ult','Suiton: coluna descendente','pillar',5),('throw','Arremesso','jab',1),
('sp_ult','Suiton: grande prisão de água','ocean',4),('sk_ult','Fusão Samehada: cardume de tubarões','school',8),('hv_ult','Samehada: tempestade de arcos','spin',7),('air_sp_ult','Grande prisão de água aérea','ocean',4),('air_sk_ult','Fusão Samehada: cardume aéreo','school',8),('air_hv_ult','Samehada: tempestade aérea','spin',7),
('combo_lp_1','Samehada: golpe breve','slash',1),('combo_lp_2','Samehada: giro','spin',1),('combo_lp_3','Samehada: avanço','rush',1),('combo_lp_4','Samehada: arco ascendente','rise',1),('combo_lk_1','Chute lateral','kick',1),('combo_lk_2','Rasteira','sweep',1),('combo_lk_3','Chute ascendente','kick',1)]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
TABLE={s:(n,k,h) for s,n,k,h in ROWS}
PROJECTILES={'wave':(9,(164,110),460),'shark':(11,(155,95),490),'dragon':(9,(190,145),450),'pillar':(10,(145,150),0),'ocean':(15,(310,180),0),'school':(12,(300,155),0)}
TECH={s:(k,h,*PROJECTILES[k]) for s,_,k,h in ROWS if k in PROJECTILES}
def style(slot):return TABLE.get(ALIASES.get(slot,slot),('', 'slash',1))[1]
def pose_at(slot,u,m):
    from sprites import full,lerp_pose
    k=style(slot);u=max(0,min(1,u));air=slot.startswith('air') or slot=='d_air_hv';low=slot.startswith('cr')
    g=dict(BASE,ground=not air);prep=dict(g,lean=-14,arm_f=(-36,116),arm_b=(35,130),samehada_angle=-145);hit=dict(g,lean=24,arm_f=(88,91),arm_b=(-28,110),hip=(3,0),samehada_angle=8)
    if k in ('kick','sweep'):
        prep.update(leg_f=(70,-40),samehada_angle=-95);hit.update(lean=-13,leg_f=(103,93),arm_f=(35,130),samehada_angle=-110)
        if k=='sweep':hit.update(lean=24,hip=(0,8),leg_f=(86,80),leg_b=(-38,-35))
    elif k=='jab':hit.update(arm_b=(94,90),arm_f=(20,120),samehada_angle=-85)
    elif k=='rise':prep.update(hip=(0,6),samehada_angle=45);hit.update(lean=-12,arm_f=(138,165),samehada_angle=-115)
    elif k=='drop':prep.update(arm_f=(150,166),samehada_angle=-105);hit.update(lean=32,arm_f=(45,18),samehada_angle=50)
    elif k=='seal':prep.update(lean=1,arm_f=(32,134),arm_b=(48,142),samehada_angle=-75);hit.update(lean=0,arm_f=(26,145),arm_b=(40,143),samehada_angle=-75)
    elif k=='rush':prep.update(lean=32,leg_f=(45,-22),leg_b=(-42,-18),samehada_angle=-125)
    if k in PROJECTILES:
        prep.update(lean=3,arm_f=(43,150),arm_b=(48,143));hit.update(lean=12,arm_f=(88,91),arm_b=(15,125))
        if k=='pillar':hit.update(lean=36,hip=(2,6),arm_f=(50,18),arm_b=(34,30))
        if k in ('ocean','school'):hit.update(lean=-5,arm_f=(65,121),arm_b=(-48,75))
    if k in ('slash','spin','rush','rise','drop'):hit.update(arm_f=(88,91) if k in ('slash','spin','rush') else hit['arm_f'])
    if k=='cross':hit.update(arm_f=(26,135),arm_b=(91,90))
    if low:
        prep.update(hip=(0,8),leg_f=(65,-42),leg_b=(35,-60));hit.update(hip=(2,8),leg_b=(35,-60))
    if u<1/3:
        q=u*3;p=lerp_pose(full(g),full(prep),smooth(min(1,q*1.6))) if q<.65 else lerp_pose(full(prep),full(hit),smooth((q-.65)/.35))
    elif u<2/3:
        q=u*3-1;p=dict(hit);w=math.sin(q*math.tau*max(1,m.active/max(1,m.rehit or m.active)))
        if k in ('spin','rush'):p.update(samehada_angle=-140+q*360*max(1,m.active/max(1,m.rehit or m.active)),arm_f=(78+16*w,88+8*w),lean=18+9*w)
        if k=='rush':p.update(leg_f=(32+25*w,-12),leg_b=(-32-25*w,-12))
    else:
        q=u*3-2;hold=.7 if m.projectile else 0;p=full(hit) if q<hold else lerp_pose(full(hit),full(g),smooth((q-hold)/max(.001,1-hold)))
    p=full(p);p['kisame_fusion']=k in ('ocean','school') and .28<u<.88
    return p

def build():
    moves={};poses={}
    for slot,name,k,h in ROWS:
        air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;gap=7 if h>1 else 0
        start=20 if k=='rush' else 13 if k=='unused' else 6; rush=k=='rush'; combo=slot.startswith('combo_');last=slot in ('combo_lp_4','combo_lk_3')
        cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ()
        m=AttackData(name,start,(h-1)*gap+3 if h>1 else 5,12 if not last else 17,damage=42 if h==1 else 28,hitbox=(-8,85 if not low else 55,108,78 if not low else 50),level='overhead' if air else 'low' if low else 'mid',hitstun=23,blockstun=13,knockback=165 if not combo or last else 25,block_knockback=12 if h>1 else 40,hitstop=0 if h>1 else 5,rehit=gap,move_vx=1200 if rush else 0,move_window=(3,start) if rush else None,teleport=(start-2,38) if k=='unused' else None,hover_air=air,spark='heavy' if h>1 else 'medium',shake=.30,scaling_floor=.6,cancels=cancels)
        if k in PROJECTILES:
            interval,size,speed=PROJECTILES[k];life=(h-1)*interval+3 if h>1 else 3;start=32 if k in ('ocean','school') else 18
            # Travel time is excluded from the hit budget and capped on contact.
            pd=ProjectileData(f'kisame:{k}:{slot}',65,speed,size,(50,44),lifetime=life+(90 if speed else 0),power=7 if sup else 4,colors=((242,255,255),(55,160,250)),hitstun=max(24,interval+10),blockstun=14,knockback=0,block_knockback=10,hitstop=0,rehit=interval if h>1 else 0,launch=(210,160),knockdown=True,scaling_floor=.60,spark='heavy',level='overhead' if air else 'low' if low else 'mid')
            m=AttackData(name,start,1,life+24,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
        moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.15,.3,.4,.5,.6,.75,1)]
    for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(BASE,hip=(0,i)) for i in (0,.8,0,-.6)]
    rig=dict(skin=(117,169,195),hair=(35,61,85),hair_style='kisame',eye=(226,235,232),itachi_attire=True,kisame_attire=True,torso=(26,28,32),under=(26,28,32),belt=(26,28,32),arm_up=(26,28,32),arm_lo=(26,28,32),glove=None,leg_up=(42,44,52),leg_lo=(227,228,226),boot=(42,82,168),armor=None,aura=(65,163,242),canvas_w=440)
    return CharacterData(id='kisame',name='Kisame Hoshigaki',anime='Naruto',title='Akatsuki · Samehada e Suiton',accent=(78,163,214),moves=moves,rig=rig,poses=poses,walk_speed=147,back_speed=120,dash_speed=400,jump_velocity=470,max_health=2700)

SAMEHADA=frozenset(s for s,n,k,h in ROWS if k in ("slash","spin","rush","rise","drop"))

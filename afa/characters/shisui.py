"""Shisui: original arcade choreography inspired by the supplied gameplay."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
BASE=dict(lean=2,hip=(0,0),head=(0,0),arm_f=(10,35),arm_b=(-18,22),leg_f=(19,-3),leg_b=(-24,-8),ground=True,shisui_blade=-120)
ROWS=[
('lp','Palma relâmpago','palm',1),('lk','Chute curto','kick',1),('hv','Sequência do Shunshin','rush',3),('sp','Katon: esfera flamejante','fire',2),('sk','Shunshin: passagem veloz','blink',3),('ult','Círculo carmesim','red',6),
('f_lp','Palma em avanço','cross',1),('f_lk','Chute giratório','spin',1),('f_hv','Corte em avanço','rush',4),('f_sp','Katon: rajada de fogo','fire',4),('f_sk','Rastro do corpo instantâneo','after',5),('f_ult','Susanoo: arco esmeralda','green',7),
('cr_lp','Palma baixa','palm',1),('cr_lk','Rasteira','sweep',1),('cr_hv','Corte ascendente','rise',2),('cr_sp','Katon rasteiro','fire',3),('cr_sk','Corte circular','arc',3),('cr_ult','Círculo do Sharingan','red',6),
('air_lp','Palma aérea','palm',1),('air_lk','Chute aéreo','kick',1),('air_hv','Corte aéreo','arc',3),('air_d_hv','Queda veloz','drop',2),('air_sp','Katon aéreo','fire',3),('air_sk','Shunshin aéreo','blink',3),('air_ult','Susanoo aéreo','green',7),
('air_d_lp','Palma descendente','palm',1),('air_d_lk','Chute descendente','sweep',1),('air_d_sp','Rajada diagonal','fire',4),('air_d_sk','Rastro descendente','after',5),('air_d_ult','Círculo aéreo','red',6),('throw','Passagem Uchiha','cross',1),
('sp_ult','Kotoamatsukami: clarão carmesim','cinema',5),('sk_ult','Susanoo: tempestade esmeralda','susanoo',12),('hv_ult','Susanoo: rajada espiral','green',10),('air_sp_ult','Clarão carmesim aéreo','cinema',5),('air_sk_ult','Susanoo aéreo supremo','susanoo',12),('air_hv_ult','Rajada espiral aérea','green',10),
('combo_lp_1','Soco veloz','palm',1),('combo_lp_2','Corte instantâneo','rise',1),('combo_lp_3','Soco fantasma','cross',1),('combo_lp_4','Corte giratório','arc',1),('combo_lk_1','Chute circular','spin',1),('combo_lk_2','Rasteira curta','sweep',1),('combo_lk_3','Corte ascendente','rise',1)]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
TABLE={s:(n,k,h) for s,n,k,h in ROWS}
PROJECTILES={'fire':(7,(85,75),490),'arc':(7,(125,105),0),'after':(6,(145,100),0),'red':(7,(175,145),0),'green':(7,(195,160),0),'cinema':(9,(220,240),0),'susanoo':(7,(240,205),0)}
KOTO_FLASH_START=44
KOTO_BEAM_FRAMES=(250,265,280,295)
KOTO_FINAL_FRAME=370
KOTO_END_FLASH=430
KOTO_TOTAL=530
TECH={s:(k,h,*PROJECTILES[k]) for s,_,k,h in ROWS if k in PROJECTILES}
def style(slot):return TABLE.get(ALIASES.get(slot,slot),('', 'palm',1))[1]
def pose_at(slot,u,m):
    from sprites import full,lerp_pose
    k=style(slot);u=max(0,min(1,u));air=slot.startswith('air') or slot=='d_air_hv';low=slot.startswith('cr')
    g=dict(BASE,ground=not air);prep=dict(g,lean=-8,arm_f=(-32,136),arm_b=(24,124));hit=dict(g,lean=17,arm_f=(90,91),arm_b=(-22,112))
    if k in ('kick','sweep','spin'):
        prep.update(lean=-12,leg_f=(65,-36),arm_f=(36,118));hit.update(lean=-14,leg_f=(108,95),arm_f=(25,130),arm_b=(-28,62))
        if k=='sweep':hit.update(lean=22,hip=(0,8),leg_f=(86,80),leg_b=(-38,-35))
        if k=='spin':hit.update(leg_b=(103,90),leg_f=(27,-12))
    elif k=='cross':hit.update(arm_f=(36,144),arm_b=(92,91))
    elif k in ('rise','drop'):hit.update(arm_f=(132,165) if k=='rise' else (60,32),lean=-9 if k=='rise' else 32,shisui_draw=True,shisui_blade=-66 if k=='rise' else 50)
    elif k in ('rush','blink','after','arc'):
        prep.update(lean=32,arm_f=(-38,20),arm_b=(-40,22),leg_f=(45,-23),leg_b=(-43,-20));hit.update(lean=23,arm_f=(92,88),arm_b=(-28,66),shisui_draw=True,shisui_blade=0)
    elif k=='fire':prep.update(arm_f=(38,157),arm_b=(42,146));hit.update(lean=16,arm_f=(56,152),arm_b=(42,142))
    elif k in ('red','cinema','green','susanoo'):
        prep.update(arm_f=(45,156),arm_b=(40,147));hit.update(lean=0,arm_f=(48,135),arm_b=(-20,40))
        if k in ('green','susanoo'):hit.update(arm_f=(82,90),arm_b=(27,110))
    if low:prep.update(hip=(0,8),leg_f=(65,-42),leg_b=(35,-60));hit.update(hip=(2,8),leg_b=(35,-60))
    if u<1/3:
        q=u*3;p=lerp_pose(full(g),full(prep),smooth(min(1,q*1.6))) if q<.65 else lerp_pose(full(prep),full(hit),smooth((q-.65)/.35))
        if k=='rush' and q<.8:
            w=math.sin(q*math.tau*3);p.update(leg_f=(35+39*w,-15+19*w),leg_b=(35-39*w,-15-19*w))
    elif u<2/3:
        p=dict(hit);w=math.sin((u*3-1)*math.tau*max(1,m.active/max(1,m.rehit or 7)));p.update(arm_f=(hit['arm_f'][0]+7*w,hit['arm_f'][1]+8*w),arm_b=(hit['arm_b'][0]-7*w,hit['arm_b'][1]+5*w))
        if k in ('rush','blink','after','arc','rise'):p.update(shisui_draw=True,shisui_blade=-20+85*w)
    else:
        q=u*3-2;hold=.80 if m.projectile else 0;p=full(hit) if q<hold else lerp_pose(full(hit),full(g),smooth((q-hold)/max(.001,1-hold)))
    p=full(p);p.update(shisui_u=u,shisui_style=k);return p
def build():
    moves={};poses={}
    for slot,name,k,h in ROWS:
        air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;gap=7 if h>1 else 0
        start=12 if k=='rush' else 8 if k in ('blink','after') else 8 if k=='fire' else 6; rush=k=='rush'; combo=slot.startswith('combo_');last=slot in ('combo_lp_4','combo_lk_3');
        if sup:start+=4
        cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ()
        m=AttackData(name,start,(h-1)*gap+3 if h>1 else 5,12 if not last else 17,damage=42 if h==1 else 28,hitbox=(-8,85 if not low else 55,108,78 if not low else 50),level='overhead' if air else 'low' if low else 'mid',hitstun=23,blockstun=13,knockback=165 if not combo or last else 25,block_knockback=12 if h>1 else 40,hitstop=0 if h>1 else 5,rehit=gap,move_vx=1180 if rush else 0,move_window=(2,start) if rush else None,teleport=(max(2,start-2),42) if k=='blink' else None,hover_air=air,spark='heavy' if h>1 else 'medium',shake=.30,scaling_floor=.6,cancels=cancels)
        if k in PROJECTILES:
            interval,size,speed=PROJECTILES[k];life=(h-1)*interval+3 if h>1 else 3;start=24 if k in ('cinema','susanoo','green') else 14
            # Travel time is excluded from the hit budget and capped on contact.
            pd=ProjectileData(f'shisui:{k}:{slot}',65,speed,size,(50,44),lifetime=life+(90 if speed else 0),power=7 if sup else 4,colors=((255,233,153),(255,80,28)) if k=='fire' else ((218,255,217),(73,220,99)) if k in ('green','susanoo') else ((255,222,214),(213,38,53)) if k in ('red','cinema') else ((246,249,255),(88,151,236)),hitstun=max(24,interval+10),blockstun=14,knockback=0,block_knockback=10,hitstop=0,rehit=interval if h>1 else 0,launch=(210,160),knockdown=True,scaling_floor=.60,spark='heavy',level='overhead' if air else 'low' if low else 'mid')
            m=AttackData(name,start,1,life+32,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
        if k=='cinema':
            m=replace(m,startup=KOTO_FINAL_FRAME,projectile_frame=KOTO_FINAL_FRAME,recovery=KOTO_TOTAL-KOTO_FINAL_FRAME-1)
        moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.15,.3,.4,.5,.6,.75,1)]
    for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(BASE,hip=(0,i)) for i in (0,.8,0,-.6)]
    rig=dict(shisui_sprite=True,skin=(232,190,155),hair=(30,35,46),eye=(197,40,48),torso=(51,52,66),under=(40,41,49),belt=(45,48,61),arm_up=(51,52,66),arm_lo=(232,190,155),glove=None,leg_up=(42,46,57),leg_lo=(223,223,216),boot=(30,45,70),armor=None,aura=(88,231,108),canvas_w=440)
    return CharacterData(id='shisui',name='Shisui Uchiha',anime='Naruto',title='Shunshin · Sharingan · Susanoo',accent=(89,213,112),moves=moves,rig=rig,poses=poses,walk_speed=210,back_speed=176,dash_speed=610,jump_velocity=505,max_health=2675)

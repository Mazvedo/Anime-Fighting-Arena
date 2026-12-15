"""Sasori — procedural adaptation of the supplied puppet gameplay."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
BASE=dict(lean=-2,hip=(0,0),head=(0,0),arm_f=(42,124),arm_b=(-32,112),leg_f=(17,-2),leg_b=(-20,-7),ground=True)
ROWS=[
('lp','Marionete: toque','palm',1),('lk','Chute curto','kick',1),('hv','Kazekage: sequência','puppet',3),('sp','Satetsu: bloco de ferro','cube',3),('sk','Kazekage: investida','puppet',5),('ult','Satetsu: pirâmides','pyramid',2),
('f_lp','Marionete: avanço','cross',1),('f_lk','Chute em avanço','kick',1),('f_hv','Kazekage: elevação','puppet',3),('f_sp','Satetsu: projéteis','rain',5),('f_sk','Marionete: passagem','puppet',3),('f_ult','Satetsu: rede de ferro','web',6),
('cr_lp','Toque baixo','palm',1),('cr_lk','Rasteira','sweep',1),('cr_hv','Kazekage: ascensão','puppet',2),('cr_sp','Satetsu: coluna','pyramid',2),('cr_sk','Satetsu: chuva','rain',6),('cr_ult','Satetsu: campo de ferro','web',12),
('air_lp','Marionete: toque aéreo','palm',1),('air_lk','Chute aéreo','kick',1),('air_hv','Kazekage: giro aéreo','puppet',3),('air_d_hv','Marionete: queda','drop',2),('air_sp','Satetsu: bloco aéreo','cube',3),('air_sk','Kazekage: avanço aéreo','puppet',4),('air_ult','Satetsu: chuva aérea','rain',8),
('air_d_lp','Toque descendente','palm',1),('air_d_lk','Chute descendente','sweep',1),('air_d_sp','Satetsu: chuva diagonal','rain',5),('air_d_sk','Kazekage: queda','puppet',4),('air_d_ult','Satetsu: rede aérea','web',6),('throw','Controle da marionete','cross',1),
('sp_ult','Satetsu: rede colossal','web',15),('sk_ult','Performance das cem marionetes','army',12),('hv_ult','Forma de marionete: rotores','core',8),('air_sp_ult','Satetsu: rede colossal aérea','web',15),('air_sk_ult','Cem marionetes aéreas','army',12),('air_hv_ult','Forma de marionete aérea','core',8),
('combo_lp_1','Toque da marionete','palm',1),('combo_lp_2','Passagem do Kazekage','cross',1),('combo_lp_3','Marionete ascendente','rise',1),('combo_lp_4','Avanço do Kazekage','cross',1),('combo_lk_1','Chute lateral','kick',1),('combo_lk_2','Rasteira','sweep',1),('combo_lk_3','Chute ascendente','rise',1)]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
TABLE={s:(n,k,h) for s,n,k,h in ROWS}
PROJECTILES={'puppet':(8,(126,114),0),'cube':(11,(115,100),480),'pyramid':(14,(145,144),0),'rain':(7,(155,135),0),'web':(8,(245,190),0),'army':(9,(295,185),0),'core':(8,(220,135),0)}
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
    if k in PROJECTILES:
        prep.update(lean=-5,arm_f=(38,162),arm_b=(-35,152));hit.update(lean=3,arm_f=(88,118),arm_b=(-38,116))
        if k=='web':hit.update(arm_f=(85,130),arm_b=(-60,145))
        if k in ('army','core'):hit.update(arm_f=(145,165),arm_b=(-100,150),lean=-5)
    if low:prep.update(hip=(0,8),leg_f=(65,-42),leg_b=(35,-60));hit.update(hip=(2,8),leg_b=(35,-60))
    if u<1/3:
        q=u*3;p=lerp_pose(full(g),full(prep),smooth(min(1,q*1.6))) if q<.65 else lerp_pose(full(prep),full(hit),smooth((q-.65)/.35))
    elif u<2/3:
        p=dict(hit);w=math.sin((u*3-1)*math.tau*2);p.update(arm_f=(hit['arm_f'][0]+5*w,hit['arm_f'][1]+7*w),arm_b=(hit['arm_b'][0]-6*w,hit['arm_b'][1]+5*w))
    else:
        q=u*3-2;hold=.82 if m.projectile else 0;p=full(hit) if q<hold else lerp_pose(full(hit),full(g),smooth((q-hold)/max(.001,1-hold)))
    p=full(p);p.update(sasori_u=u,sasori_style=k,sasori_form=k in ('army','core') and .28<u<.94);return p

def build():
    moves={};poses={}
    for slot,name,k,h in ROWS:
        air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;gap=7 if h>1 else 0
        start=20 if k=='rush' else 13 if k=='unused' else 6; rush=k=='rush'; combo=slot.startswith('combo_');last=slot in ('combo_lp_4','combo_lk_3')
        cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ()
        m=AttackData(name,start,(h-1)*gap+3 if h>1 else 5,12 if not last else 17,damage=42 if h==1 else 28,hitbox=(-8,85 if not low else 55,108,78 if not low else 50),level='overhead' if air else 'low' if low else 'mid',hitstun=23,blockstun=13,knockback=165 if not combo or last else 25,block_knockback=12 if h>1 else 40,hitstop=0 if h>1 else 5,rehit=gap,move_vx=1200 if rush else 0,move_window=(3,start) if rush else None,teleport=(start-2,38) if k=='unused' else None,hover_air=air,spark='heavy' if h>1 else 'medium',shake=.30,scaling_floor=.6,cancels=cancels)
        if k in PROJECTILES:
            interval,size,speed=PROJECTILES[k];life=(h-1)*interval+3 if h>1 else 3;start=32 if k in ('army','core') else 18
            # Travel time is excluded from the hit budget and capped on contact.
            pd=ProjectileData(f'sasori:{k}:{slot}',65,speed,size,(50,44),lifetime=life+(90 if speed else 0),power=7 if sup else 4,colors=((220,238,255),(114,71,178)),hitstun=max(24,interval+10),blockstun=14,knockback=0,block_knockback=10,hitstop=0,rehit=interval if h>1 else 0,launch=(210,160),knockdown=True,scaling_floor=.60,spark='heavy',level='overhead' if air else 'low' if low else 'mid')
            m=AttackData(name,start,1,life+24,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
        moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.15,.3,.4,.5,.6,.75,1)]
    for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(BASE,hip=(0,i)) for i in (0,.8,0,-.6)]
    rig=dict(skin=(238,195,165),hair=(190,62,72),hair_style='sasori',eye=(104,75,58),itachi_attire=True,sasori_attire=True,torso=(26,28,32),under=(26,28,32),belt=(26,28,32),arm_up=(26,28,32),arm_lo=(26,28,32),glove=None,leg_up=(42,44,52),leg_lo=(220,220,211),boot=(48,65,100),armor=None,aura=(88,167,255),canvas_w=440)
    return CharacterData(id='sasori',name='Sasori',anime='Naruto',title='Akatsuki · Marionetes e Satetsu',accent=(197,65,83),moves=moves,rig=rig,poses=poses,walk_speed=145,back_speed=120,dash_speed=395,jump_velocity=470,max_health=2650)

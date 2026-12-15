"""Naruto clássico: coreografia arcade recriada a partir do vídeo de referência."""
import math
from dataclasses import replace
from attacks import AttackData
from characters.base import CharacterData
from stand_motion import smooth
BASE=dict(lean=5,hip=(0,0),head=(0,0),arm_f=(38,130),arm_b=(-24,100),leg_f=(24,-8),leg_b=(-28,-8),ground=True)
# command, name, choreography, hit count, interval
ROWS=[
('lp','Soco rápido','jab',1,0),('lk','Chute giratório','kick',1,0),('hv','Combo de quatro golpes','clone',4,9),('sp','Rasengan','rasengan',16,5),('sk','Kage Bunshin','clone',4,9),('ult','Rasengan dos clones','rasengan',16,5),
('f_lp','Soco em avanço','dash',1,0),('f_lk','Chute em avanço','kick',1,0),('f_hv','Combo ascendente dos clones','lift',6,8),('f_sp','Rasengan em corrida','rasengan',16,5),('f_sk','Naruto Rendan','lift',6,8),('f_ult','Naruto Rendan Supremo','lift',6,9),
('cr_lp','Soco baixo','jab',1,0),('cr_lk','Varredura','kick',1,0),('cr_hv','Ascensão dos clones','lift',4,8),('cr_sp','Rasengan rasteiro','rasengan',8,5),('cr_sk','Clone surpresa','clone',2,10),('cr_ult','Rendan ascendente','lift',5,9),
('air_lp','Soco aéreo','jab',1,0),('air_lk','Chute aéreo','kick',1,0),('air_hv','Impacto aéreo','slam',1,0),('air_d_hv','Queda dos clones','slam',2,10),('air_sp','Rasengan aéreo','rasengan',8,5),('air_sk','Clones aéreos','lift',5,8),('air_ult','Rasengan descendente','rasengan',16,5),
('air_d_lp','Soco diagonal','jab',1,0),('air_d_lk','Chute descendente','kick',1,0),('air_d_sp','Rasengan diagonal','rasengan',8,5),('air_d_sk','Rendan descendente','clone',4,8),('air_d_ult','Rasengan final aéreo','rasengan',16,5),('throw','Investida dos clones','clone',2,8),
('sp_ult','Rasengan: 51 hits','cinematic',51,5),('sk_ult','Rasengan: 16 hits','rasengan',16,5),('hv_ult','Uzumaki Rendan','lift',6,9),('air_sp_ult','Rasengan: 51 hits aéreo','cinematic',51,5),('air_sk_ult','Rasengan aéreo: 16 hits','rasengan',16,5),('air_hv_ult','Rendan aéreo','lift',6,8)]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBOS={'combo_lp_1':('Soco rápido','jab',1,0),'combo_lp_2':('Soco cruzado','cross',1,0),'combo_lp_3':('Chute de Naruto','kick',1,0),'combo_lp_4':('Impacto do clone','clone',1,0),'combo_lk_1':('Chute lateral','kick',1,0),'combo_lk_2':('Chute alternado','backkick',1,0),'combo_lk_3':('Chute ascendente','lift',1,0)}
TABLE={s:(n,k,h,g) for s,n,k,h,g in ROWS}
def spec(slot):return COMBOS.get(slot) or TABLE[ALIASES.get(slot,slot)]
def mix(a,b,t):
    return {key:(tuple(x+(y-x)*t for x,y in zip(v,b.get(key,v))) if isinstance(v,tuple) else v+(b.get(key,v)-v)*t if isinstance(v,(int,float)) and not isinstance(v,bool) else b.get(key,v)) for key,v in a.items()}
def animation(slot,u,m):
    _,k,hits,gap=spec(slot);u=max(0.,min(1.,u));q=max(0.,min(1.,3*u-1));active=1/3<=u<2/3
    phase=q*m.active;power=smooth(min(1.,u*3,(1-u)*3));wave=math.sin(phase*math.tau/max(1,gap or 8));air=slot.startswith('air_') or slot=='d_air_hv';low=slot.startswith('cr_')
    prep=dict(BASE,lean=-8,arm_f=(25,148),arm_b=(-38,65))
    hit=dict(BASE,lean=24,hip=(4,0),arm_f=(91,92),arm_b=(-40,45),leg_f=(36,4),leg_b=(-35,-12))
    if k=='cross':hit.update(arm_b=(92,90),arm_f=(25,138),lean=20)
    if k in ('kick','backkick'):prep.update(leg_f=(65,-35));hit.update(lean=-19,leg_f=(108,95),leg_b=(-17,-7),arm_f=(46,130),arm_b=(-38,50));
    if k=='backkick':hit.update(leg_b=(100,90),leg_f=(12,-8))
    if k=='lift':hit.update(lean=-14,arm_f=(143,155),arm_b=(30,105),leg_f=(55,-20),leg_b=(-28,-15))
    if k=='slam':hit.update(lean=31,arm_f=(62,50),arm_b=(65,45),leg_f=(38,-25),leg_b=(-24,-40))
    if k=='clone':hit.update(arm_f=(80,95),arm_b=(70,90),lean=16)
    if k in ('rasengan','cinematic'):
        prep.update(lean=3,arm_f=(58,135),arm_b=(65,145),leg_f=(23,-8),leg_b=(-28,-8));hit.update(lean=32,arm_f=(90,87),arm_b=(-50,-10),leg_f=(48,-8),leg_b=(-46,-10))
    if u<1/3:
        t=u*3;p=mix(BASE,prep,smooth(min(1,t*2))) if t<.55 else mix(prep,hit,smooth((t-.55)/.45))
    elif active:
        p=dict(hit);p['hip']=(4+wave*1.5,0);p['lean']+=wave*2
        if k=='clone':p['arm_f']=(91,92) if int(phase/max(1,gap))%2==0 else (35,130);p['arm_b']=(-25,70) if int(phase/max(1,gap))%2==0 else (92,92)
    else:p=mix(hit,BASE,smooth((u-2/3)*3))
    if low:p.update(hip=(3,8),leg_f=(66,-32),leg_b=(-43,-25))
    if air:p.update(ground=False,leg_f=(45,-32),leg_b=(-28,-46))
    p.update(nk_style=k,nk_u=u,nk_power=power,nk_phase=phase,nk_active=active)
    return p

def build():
    moves={};poses={}
    for slot,name,k,hits,gap in ROWS:
        air=slot.startswith('air_');low=slot.startswith('cr_');superm='ult' in slot;cost=75 if superm and any(v in slot for v in ('sp_','sk_','hv_')) else 50 if superm else 25 if slot.endswith(('sp','sk')) else 0
        start=38 if k=='cinematic' else 22 if k=='rasengan' else 13 if k in ('clone','lift') else 6
        active=(hits-1)*gap+1 if hits>1 else 5;rec=22 if superm else 14 if k in ('rasengan','clone','lift') else 10
        dmg=5 if hits==51 else 12 if hits>=16 else 24 if hits>=4 else 35 if hits>1 else 52
        reach=108 if k in ('clone','lift','cinematic','rasengan') else 70
        mv=AttackData(name,start,active,rec,damage=dmg,hitbox=(-12,84 if not low else 52,reach,76 if not low else 48),level='low' if low else 'overhead' if air else 'mid',hitstun=22,blockstun=13,knockback=300 if superm else 180 if hits>1 else 105,block_knockback=8 if hits>1 else 50,hitstop=1 if hits>1 else 5,rehit=gap,move_vx=310 if k in ('rasengan','cinematic','dash') and not air else 0,move_window=(start-9 if start>=9 else 0,start) if k in ('rasengan','cinematic','dash') and not air else None,launch=(220,290) if k in ('lift','slam') else (300,170) if k in ('rasengan','cinematic') else None,knockdown=k in ('lift','slam','rasengan','cinematic'),hover_air=air,cost=cost,spark='ultimate' if superm else 'heavy' if hits>1 else 'medium',shake=.45 if superm else .18,scaling_floor=.55,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
        moves[slot]=mv;poses[slot]=[animation(slot,u,mv) for u in (0,.15,.29,.34,.45,.55,.65,.8,1)]
    for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(BASE,head=(0,-.6*math.sin(i*math.pi/4))) for i in range(8)]
    poses['win']=[dict(BASE,arm_f=(155,175),lean=-8),dict(BASE,arm_f=(165,170),lean=-5),BASE]
    rig = dict(
        skin=(244, 196, 156),
        hair=(250, 215, 55),
        hair_style="naruto",
        naruto_attire=True,
        eye=(45, 115, 225),
        headband=(36, 98, 212),
        whiskers=(180, 65, 45),
        torso=(242, 112, 28),
        under=(28, 30, 38),
        belt=(36, 98, 212),
        arm_up=(32, 92, 204),
        arm_lo=(255, 136, 34),
        glove=None,
        leg_up=(242, 112, 28),
        leg_lo=(242, 112, 28),
        scale=0.84,
        naruto_kid_attire=True,
        boot=(32, 92, 204),
        armor=None,
        aura=(255, 165, 55),
        canvas_w=300,
    )

    return CharacterData(
        id="naruto_kid",
        name="Naruto (Criança)",
        anime="Naruto",
        title="Jinchūriki de Konoha · Clássico",
        accent=(255, 136, 34),
        moves=moves,
        rig=rig,
        poses=poses,
        stand_h=66.0,
        crouch_h=40.0,
        air_h=52.0,
        walk_speed=142,
        back_speed=118,
        dash_speed=385,
        jump_velocity=465,
        max_health=1250,
    )

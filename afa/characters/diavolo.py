"""Diavolo / King Crimson: original procedural arcade adaptation."""
import math
from dataclasses import replace
from attacks import AttackData
from characters.base import CharacterData
from stand_motion import smooth
BASE=dict(lean=-3,head=(0,0),hip=(0,0),arm_f=(24,136),arm_b=(-24,100),leg_f=(20,-6),leg_b=(-24,-8))
# slot, name, choreography, hit count
ROWS=[('lp','Crimson Jab','jab',1),('lk','Crimson Kick','kick',1),('hv','King Crimson Uppercut','rise',1),('sp','Crimson Combination','cross',4),('sk','Epitaph','epitaph',0),('ult','Crimson Rush','rush',5),('f_lp','Step Strike','cross',1),('f_lk','Advance Kick','kick',1),('f_hv','Crimson Chop','chop',1),('f_sp','Crimson Five','rush',5),('f_sk','Time Skip','skip',3),('f_ult','King Crimson: 15 Hits','barrage',15),('cr_lp','Low Jab','jab',1),('cr_lk','Low Sweep','kick',1),('cr_hv','Rising Crimson','rise',1),('cr_sp','Crimson Low Rush','rush',4),('cr_sk','Epitaph Guard','epitaph',0),('cr_ult','Crimson Descent','slam',3),('air_lp','Air Jab','jab',1),('air_lk','Air Kick','kick',1),('air_hv','Air Crimson','chop',1),('air_d_hv','Crimson Drop','slam',1),('air_sp','Aerial Rush','rush',4),('air_sk','Aerial Skip','skip',3),('air_ult','Aerial Crimson','rush',5),('air_d_lp','Dive Jab','jab',1),('air_d_lk','Dive Kick','kick',1),('air_d_sp','Crimson Dive','chop',1),('air_d_sk','Epitaph Air','epitaph',0),('air_d_ult','Crimson Descent','slam',3),('throw','King Crimson Grip','cross',1),('sp_ult','King Crimson: 15 Hits','barrage',15),('sk_ult','Time Erasure','erase',3),('hv_ult','Crimson Finale','chop',1),('air_sp_ult','Aerial King Crimson: 15 Hits','barrage',15),('air_sk_ult','Aerial Time Erasure','erase',3),('air_hv_ult','Crimson Finale Air','slam',3)]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
TABLE={s:(n,k,h) for s,n,k,h in ROWS}
COMBOS={'combo_lp_1':('Jab','jab',1),'combo_lp_2':('Cross','cross',1),'combo_lp_3':('Crimson Chop','chop',1),'combo_lp_4':('Uppercut','rise',1),'combo_lk_1':('Kick','kick',1),'combo_lk_2':('Sweep','kick',1),'combo_lk_3':('Rising Kick','rise',1)}
def spec(slot):return COMBOS.get(slot) or TABLE.get(ALIASES.get(slot,slot),('Crimson Strike','jab',1))
def animation(slot,u,m):
    _,k,hits=spec(slot);u=max(0.,min(1.,u));active=1/3<=u<2/3;q=max(0.,min(1.,u*3-1));phase=q*m.active
    power=smooth(min(1.,u*3,(1-u)*3));wave=math.sin(math.tau*phase/max(4,m.rehit or 8));air=slot.startswith('air_') or slot=='d_air_hv';low=slot.startswith('cr_')
    p=dict(BASE,ground=not air,lean=-3+power*(10 if k in ('rush','barrage','cross','jab') else -5)+2*wave*power,hip=(2*power,8*power if low else 0),head=(.5*wave*power,-power),arm_f=(24+22*power,136+18*power),arm_b=(-24-7*power,100+20*power),diav_u=u,diav_style=k,diav_power=power,diav_active=active,diav_phase=phase,diav_wave=wave,stand_u=u)
    if low:p.update(leg_f=(20+47*power,-6-25*power),leg_b=(-24-16*power,-8-24*power))
    if air:p.update(leg_f=(40,-35),leg_b=(-27,-45))
    if k in ('epitaph','skip','erase'):
        p.update(arm_f=(24+40*power,136+28*power),arm_b=(-24-10*power,100+42*power),lean=-6*power,stand_u=u if active or u>2/3 else u*.25)
    if k=='slam':p.update(lean=18*power,arm_f=(45,60))
    return p

def build():
    moves={};poses={}
    for slot,name,k,hits in ROWS:
        air=slot.startswith('air_');low=slot.startswith('cr_') and k in ('jab','kick');cost=75 if slot.endswith(('sp_ult','sk_ult','hv_ult')) else 50 if slot.endswith('ult') else 25 if slot.endswith(('sp','sk')) else 0
        gap=5 if k=='barrage' else 7 if k=='erase' else 6;start=150 if k=='erase' else 28 if k=='skip' else 8 if cost else 5;active=36 if k=='epitaph' else (hits-1)*gap+1 if hits>1 else 5;rec=24 if cost>=50 else 12
        dmg=14 if hits>=15 else 24 if hits>=4 else 43 if hits>1 else 82 if cost else 54
        m=AttackData(name=name,startup=start,active=active,recovery=rec,damage=dmg if hits else 0,hitbox=None if not hits else (-10,46 if low else 99,130 if k in ('jab','cross','kick','rise','chop') else 156,46 if low else 96),level='low' if low else 'overhead' if air else 'mid',hitstun=28,blockstun=15,knockback=240 if cost else 120,block_knockback=10 if hits>1 else 55,hitstop=1 if hits>1 else 6,rehit=gap if hits>1 else 0,move_vx=170 if slot.startswith('f_') and k not in ('erase','skip') else 0,move_window=(0,start) if slot.startswith('f_') and k not in ('erase','skip') else None,launch=(210,180) if cost>=50 or k in ('rise','slam') else None,knockdown=cost>=50 or k=='slam',hover_air=air,cost=cost,spark='ultimate' if cost>=75 else 'heavy' if cost else 'medium',shake=.42 if cost>=50 else .15,scaling_floor=.55,teleport=(start-2,38) if k in ('skip','erase') else None,invuln=(0,start+active-1) if k in ('epitaph','skip','erase') else None,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
        moves[slot]=m;poses[slot]=[animation(slot,u,m) for u in (0,.22,.34,.43,.53,.63,.8,1)]
    for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(BASE,head=(0,-.6*math.sin(i*math.pi/4)),arm_f=(24+math.sin(i*math.pi/4)*2,136)) for i in range(8)]
    poses['intro']=[dict(BASE,arm_f=(95,96),arm_b=(-35,125)),BASE];poses['win']=[dict(BASE,arm_f=(50,165),arm_b=(-25,120)),BASE]
    rig=dict(scale=1.06,diavolo_stand=True,canvas_w=320,tz_style_finish=True,skin=(237,192,161),hair=(210,48,114),torso=(44,29,51),leg_up=(76,43,145),leg_lo=(68,39,128),boot=(35,22,54),aura=(236,24,74))
    return CharacterData('diavolo','Diavolo',"JoJo's Bizarre Adventure",'King Crimson',accent=(235,43,93),max_health=2450,walk_speed=164,back_speed=135,dash_speed=445,jump_velocity=470,moves=moves,poses=poses,rig=rig)

"""Kira and Killer Queen, stylized supernatural arcade combat."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
BASE=dict(lean=-3,head=(0,0),hip=(0,0),arm_f=(15,128),arm_b=(-18,100),leg_f=(16,-5),leg_b=(-22,-7))
# Move labels and timing adapted to AFA controls, not extracted MUGEN assets.
ROWS=[('lp','Queen Jab','jab',1),('lk','Queen Kick','kick',1),('hv','Queen Uppercut','rise',3),('sp','First Bomb','burst',4),('sk','Sheer Heart Attack','orb',6),('ult','Killer Queen Detonation','burst',9),
('f_lp','Step Jab','jab',1),('f_lk','Advance Kick','kick',2),('f_hv','Queen Rush','rush',5),('f_sp','Violet Contact','burst',5),('f_sk','Sheer Heart Pursuit','orb',7),('f_ult','Queen Beatdown','rush',18),
('cr_lp','Low Jab','jab',1),('cr_lk','Sweep','kick',1),('cr_hv','Rising Queen','rise',3),('cr_sp','Low Violet Flash','burst',4),('cr_sk','Queen Guard','guard',3),('cr_ult','Ripple of Destruction','burst',10),
('air_lp','Air Jab','jab',1),('air_lk','Air Kick','kick',1),('air_hv','Air Queen Rush','rush',4),('air_d_hv','Descending Queen','slam',3),('air_sp','Air Violet Flash','burst',4),('air_sk','Air Heart Attack','orb',5),('air_ult','Aerial Detonation','burst',8),
('air_d_lp','Dive Jab','jab',1),('air_d_lk','Dive Kick','kick',1),('air_d_sp','Violet Descent','burst',4),('air_d_sk','Falling Rush','rush',5),('air_d_ult','Queen Descent','slam',8),('throw','Queen Grab','jab',1),
('sp_ult','Killer Queen: 18 Hits','rush',18),('sk_ult','Last Arc: 13 Hits','lastarc',13),('hv_ult','Violet Finale','burst',9),('air_sp_ult','Aerial Queen Barrage','rush',18),('air_sk_ult','Aerial Last Arc','lastarc',13),('air_hv_ult','Queen Drop','slam',8)]
TABLE={s:(n,k,h) for s,n,k,h in ROWS}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBOS={'combo_lp_1':('Jab','jab',1),'combo_lp_2':('Cross','cross',1),'combo_lp_3':('Queen Palm','burst',1),'combo_lp_4':('Uppercut','rise',1),'combo_lk_1':('Low Kick','kick',1),'combo_lk_2':('Side Kick','kick',1),'combo_lk_3':('Rising Kick','rise',1)}
def spec(slot):return COMBOS.get(slot) or TABLE.get(ALIASES.get(slot,slot),('Queen Strike','jab',1))
def animation(slot,u,m):
    name,k,h=spec(slot);u=max(0.,min(1.,u)); active=1/3<=u<2/3;q=max(0.,min(1.,3*u-1));power=smooth(min(1.,u*3,(1-u)*3)); phase=q*max(1,m.active)
    rhythm=math.sin(math.tau*phase/max(4,m.rehit or 6)); low=slot.startswith('cr_');air=slot.startswith('air_') or slot=='d_air_hv'
    p=dict(BASE,ground=not air,lean=-3+power*(6 if k in ('rush','jab','cross') else -3)+2*rhythm*power,head=(.7*rhythm*power,-power),hip=(2*power,8*power if low else 0),arm_f=(15+power*22,128+power*28),arm_b=(-18-8*power,100+10*power),kira_u=u,kira_power=power,kira_active=active,kira_style=k,kira_phase=phase,kira_pulse=(.5+.5*rhythm),stand_u=u)
    if low:p.update(leg_f=(16+44*power,-5-26*power),leg_b=(-22-15*power,-7-20*power))
    if air:p.update(leg_f=(28,-34),leg_b=(-27,-45))
    if k in ('burst','lastarc','orb'):p.update(arm_f=(15+48*power,128+35*power),arm_b=(-18,100-35*power))
    if k=='guard':p.update(arm_f=(35,160),arm_b=(25,140))
    if k=='slam':p.update(lean=18*power,arm_f=(55,40))
    return p

def build():
    moves={};poses={}
    for slot,name,k,hits in ROWS:
        air=slot.startswith('air_');low=slot.startswith('cr_') and k in ('jab','kick');cost=75 if slot.endswith(('sp_ult','sk_ult','hv_ult')) else 50 if slot.endswith('ult') else 25 if slot.endswith(('sp','sk')) else 0
        gap=5 if hits>=8 else 6;start=12 if cost>=50 else 8 if cost else 5;active=(hits-1)*gap+1 if hits>1 else 5; rec=24 if cost>=50 else 13
        dmg=12 if hits>=13 else 18 if hits>=6 else 29 if hits>1 else 58
        proj=None
        if k=='orb':
            proj=ProjectileData(name='Kira: Sheer Heart Attack',damage=22,speed=235,size=(44,36),spawn=(46,26),lifetime=110,power=4,kind='ball',colors=((255,219,244),(161,50,233)),hitstun=20,blockstun=14,knockback=18,hitstop=1,rehit=12,spark='medium')
        m=AttackData(name=name,startup=start,active=active,recovery=rec,damage=dmg,hitbox=None if k=='orb' else (-10,48 if low else 94,112 if k in ('jab','cross','kick','rise') else 156,48 if low else 90),level='low' if low else 'overhead' if air else 'mid',hitstun=28,blockstun=15,knockback=235 if cost else 115,block_knockback=12 if hits>1 else 50,hitstop=1 if hits>1 else 5,rehit=gap if hits>1 else 0,move_vx=190 if slot.startswith('f_') and k!='orb' else 0,move_window=(0,start) if slot.startswith('f_') and k!='orb' else None,launch=(210,185) if cost>=50 or k in ('rise','slam') else None,knockdown=cost>=50 or k=='slam',hover_air=air,cost=cost,spark='ultimate' if cost>=75 else 'heavy' if cost else 'medium',shake=.4 if cost>=50 else .15,scaling_floor=.52,projectile=proj,projectile_frame=start,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
        moves[slot]=m;poses[slot]=[animation(slot,u,m) for u in (0,1/3,.55,1)]
    for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(BASE,head=(0,-math.sin(i*math.pi/4)*.6)) for i in range(8)]
    poses['intro']=[dict(BASE,arm_f=(35,152),arm_b=(30,135)),BASE];poses['win']=[dict(BASE,arm_f=(48,148),arm_b=(40,145)),BASE]
    rig=dict(scale=1.04,kira_stand=True,canvas_w=320,tz_style_finish=True,skin=(239,201,169),hair=(224,197,92),torso=(188,115,212),leg_up=(173,99,200),leg_lo=(154,86,184),boot=(128,86,45),aura=(197,57,255))
    return CharacterData('kira','Yoshikage Kira',"JoJo's Bizarre Adventure",'Killer Queen',accent=(215,128,239),max_health=2300,walk_speed=158,back_speed=130,dash_speed=415,jump_velocity=465,moves=moves,poses=poses,rig=rig)

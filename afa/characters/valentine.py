"""Funny Valentine / D4C procedural arcade adaptation."""
import math
from dataclasses import replace
from attacks import AttackData
from characters.base import CharacterData
from stand_motion import smooth

BASE=dict(lean=-2,head=(0,0),hip=(0,0),arm_f=(20,152),arm_b=(-28,102),leg_f=(18,-7),leg_b=(-24,-8))
ROWS=[
('lp','Valentine Jab','jab',1),('lk','Heel Kick','kick',1),('hv','D4C Upper','upper',2),('sp','Dimension Stitch','slash',4),('sk','Flag Slide','portal',0),('ult','D4C Rush','rush',8),
('f_lp','Step Jab','jab',1),('f_lk','Advance Heel','kick',1),('f_hv','D4C Lunge','upper',2),('f_sp','Parallel Split','clone',4),('f_sk','Dimensional Warp','portal',3),('f_ult','D4C: 16 Hits','rush',16),
('cr_lp','Low Jab','jab',1),('cr_lk','Low Sweep','kick',1),('cr_hv','Rising Seam','upper',2),('cr_sp','Kneeling Stitch','slash',4),('cr_sk','Low Slide','portal',0),('cr_ult','Love Train Break','love',6),
('air_lp','Air Jab','jab',1),('air_lk','Air Heel','kick',1),('air_hv','Aerial Seam','slash',2),('air_d_hv','Falling D4C','slam',2),('air_sp','Aerial Split','clone',4),('air_sk','Aerial Warp','portal',0),('air_ult','Aerial Rush','rush',8),
('air_d_lp','Dive Jab','jab',1),('air_d_lk','Dive Kick','kick',1),('air_d_sp','Dive Stitch','slash',3),('air_d_sk','Dive Slide','portal',0),('air_d_ult','Love Train Dive','love',5),('throw','D4C Throw','throw',2),
('sp_ult','D4C: 18 Hits','rush',18),('sk_ult','Love Train','love',8),('hv_ult','Parallel Execution','execute',3),('air_sp_ult','Aerial D4C: 12 Hits','rush',12),('air_sk_ult','Aerial Love Train','love',6),('air_hv_ult','Aerial Execution','execute',3)]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
TABLE={s:(n,k,h) for s,n,k,h in ROWS}
COMBOS={'combo_lp_1':('Ribbon Jab','jab',1),'combo_lp_2':('Coat Chop','slash',1),'combo_lp_3':('D4C Palm','upper',1),'combo_lp_4':('Finish Seam','slash',1),'combo_lk_1':('Heel Tap','kick',1),'combo_lk_2':('Hook Kick','kick',1),'combo_lk_3':('Sweep Ender','kick',1)}

def spec(slot):
    return COMBOS.get(slot) or TABLE.get(ALIASES.get(slot,slot),('Valentine Strike','jab',1))

def animation(slot,u,m):
    _,k,hits=spec(slot)
    u=max(0.,min(1.,u));active=1/3<=u<2/3;q=max(0.,min(1.,u*3-1));phase=q*m.active
    power=smooth(min(1.,u*3,(1-u)*3));wave=math.sin(math.tau*phase/max(4,m.rehit or 8))
    air=slot.startswith('air_') or slot=='d_air_hv';low=slot.startswith('cr_')
    p=dict(BASE,ground=not air,lean=-2+power*(9 if k in ('rush','clone','jab','slash') else -6)+1.5*wave*power,
           hip=(2*power,8*power if low else 0),head=(.3*wave*power,-power),arm_f=(20+24*power,152+18*power),arm_b=(-28-6*power,102+16*power),
           val_u=u,val_style=k,val_power=power,val_active=active,val_phase=phase,val_wave=wave,stand_u=u)
    if low:p.update(leg_f=(24+40*power,-10-22*power),leg_b=(-26-14*power,-10-18*power))
    if air:p.update(leg_f=(42,-32),leg_b=(-26,-45))
    if k in ('portal','love'):
        p.update(arm_f=(48+20*power,132+24*power),arm_b=(-16,70+30*power),lean=-7*power,stand_u=u if active or u>2/3 else u*.25)
    if k=='upper':
        p.update(arm_f=(38+16*power,80+20*power),arm_b=(-20,110),lean=10*power)
    if k=='slam':
        p.update(lean=17*power,arm_f=(46,60))
    if k=='execute':
        p.update(arm_f=(65,148),arm_b=(-28,35),lean=-10*power)
    return p


def build():
    moves={};poses={}
    for slot,name,k,hits in ROWS:
        air=slot.startswith('air_');low=slot.startswith('cr_')
        cost=75 if slot.endswith(('sp_ult','sk_ult','hv_ult')) else 50 if slot.endswith('ult') else 25 if slot.endswith(('sp','sk')) else 0
        gap=4 if k=='rush' else 7 if k in ('clone','love','execute') else 6
        start=16 if k=='love' else 14 if k=='portal' else 10 if cost>=50 else 7 if cost else 5
        active=34 if k=='portal' and hits==0 else ((hits-1)*gap+1 if hits>1 else 5)
        rec=24 if cost>=50 else 14 if cost else 10
        dmg=12 if hits>=16 else 15 if hits>=8 else 24 if hits>=4 else 40 if hits>1 else (0 if k=='portal' and hits==0 else 56)
        reach=150 if k in ('clone','love','execute') else 130 if k in ('slash','upper','rush') else 104
        m=AttackData(name=name,startup=start,active=active,recovery=rec,damage=dmg if hits else 0,
            hitbox=None if not hits else (-16,48 if low else 102,reach,48 if low else 102),
            level='low' if low else 'overhead' if air else 'mid',
            hitstun=30,blockstun=16,knockback=245 if cost else 125,block_knockback=10 if hits>1 else 55,
            hitstop=1 if hits>1 else 6,rehit=gap if hits>1 else 0,
            move_vx=165 if slot.startswith('f_') and k not in ('love','portal','execute') else 0,
            move_window=(0,start) if slot.startswith('f_') and k not in ('love','portal','execute') else None,
            launch=(190,180) if cost>=50 or k in ('upper','slam','execute') else None,
            knockdown=cost>=50 or k in ('slam','execute'),hover_air=air,cost=cost,
            spark='ultimate' if cost>=75 else 'heavy' if cost else 'medium',shake=.45 if cost>=50 else .14,
            scaling_floor=.52,teleport=(start-2,38) if k in ('portal','love') else None,
            invuln=(0,start+active-1) if k in ('portal','love') else None,
            cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
        moves[slot]=m;poses[slot]=[animation(slot,u,m) for u in (0,.22,.34,.43,.53,.63,.8,1)]
    for dst,src in ALIASES.items():
        moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(BASE,head=(0,-.6*math.sin(i*math.pi/4)),arm_f=(20+math.sin(i*math.pi/4)*2,152)) for i in range(8)]
    poses['intro']=[dict(BASE,arm_f=(55,150),arm_b=(-12,20),lean=-9),BASE]
    poses['win']=[dict(BASE,arm_f=(62,152),arm_b=(-20,42),lean=-8),dict(BASE,arm_f=(65,150),arm_b=(-16,40),lean=-9)]
    rig=dict(scale=1.08,valentine_stand=True,canvas_w=320,tz_style_finish=True,
             skin=(241,201,182),hair=(232,220,156),coat=(233,124,181),coat_dark=(186,77,138),pants=(134,71,198),
             glove=(184,111,234),boot=(80,52,114),aura=(248,218,93))
    return CharacterData('valentine','Funny Valentine',"JoJo's Bizarre Adventure",'D4C',accent=(241,142,205),max_health=2300,walk_speed=156,back_speed=130,dash_speed=420,jump_velocity=468,moves=moves,poses=poses,rig=rig)

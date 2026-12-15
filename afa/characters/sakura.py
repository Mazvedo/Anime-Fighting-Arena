"""Sakura Haruno (War). Original AFA moves, adapted from video reference."""
import math
from dataclasses import replace
from attacks import AttackData
from characters.base import CharacterData
from characters.kakashi import build as kakashi
from stand_motion import smooth

BASE=dict(lean=3,hip=(0,0),head=(1,0),arm_f=(52,28),arm_b=(-78,15),leg_f=(14,29),leg_b=(-40,-12),ground=True)
# slot, name, VFX family, hits
ROWS=[('lp','Toque de chakra','jab',1),('lk','Chute lateral','kick',1),('hv','Combo de impacto','rush',5),('sp','Punho de chakra','chakra',1),('sk','Investida de chakra','dash',5),('ult','Impacto da flor de cerejeira','ground',5),
('f_lp','Golpe em avanço','cross',1),('f_lk','Chute giratório','spin',1),('f_hv','Sequência ascendente','rise',3),('f_sp','Onda de chakra','chakra',2),('f_sk','Corrida luminosa','dash',7),('f_ult','Impacto sísmico','ground',6),
('cr_lp','Golpe baixo','jab',1),('cr_lk','Rasteira','sweep',1),('cr_hv','Impacto ascendente','rise',1),('cr_sp','Pulso de chakra','chakra',2),('cr_sk','Onda rasteira','ground',3),('cr_ult','Erupção de chakra','burst',5),
('air_lp','Toque aéreo','jab',1),('air_lk','Chute aéreo','kick',1),('air_hv','Impacto aéreo','rise',2),('air_d_hv','Queda de impacto','ground',1),('air_sp','Punho de chakra aéreo','chakra',2),('air_sk','Investida aérea','dash',5),('air_ult','Explosão aérea','burst',5),
('air_d_lp','Golpe diagonal','cross',1),('air_d_lk','Chute descendente','sweep',1),('air_d_sp','Pulso descendente','chakra',2),('air_d_sk','Queda sísmica','ground',3),('air_d_ult','Erupção descendente','burst',5),('throw','Arremesso','spin',1),
('sp_ult','Sakura: corrida cinematográfica','cinema',5),('sk_ult','Explosão rosa de chakra','burst',6),('hv_ult','Sequência de impacto','rush',7),('air_sp_ult','Corrida cinematográfica aérea','cinema',5),('air_sk_ult','Explosão rosa aérea','burst',6),('air_hv_ult','Impacto aéreo final','ground',7)]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO={'combo_lp_1':'jab','combo_lp_2':'cross','combo_lp_3':'kick','combo_lp_4':'chakra','combo_lk_1':'backkick','combo_lk_2':'rise','combo_lk_3':'ground'}
TABLE={r[0]:r[1:] for r in ROWS}
def style(slot):return COMBO.get(slot,TABLE.get(ALIASES.get(slot,slot),('', 'jab',1))[1])
def pose_at(slot,u,m):
    from sprites import full,lerp_pose
    k=style(slot); u=max(0,min(1,u)); a=slot.startswith('air') or slot=='d_air_hv'; low=slot.startswith('cr')
    g=dict(BASE,ground=not a); prep=dict(g,lean=-9,arm_f=(-42,126),arm_b=(26,135)); hit=dict(g,lean=24,arm_f=(92,89),arm_b=(-26,123),hip=(3,0))
    if k=='cross':hit.update(arm_b=(94,88),arm_f=(30,145))
    if k in ('kick','spin','sweep','backkick'):
        prep.update(lean=-13,leg_f=(70,-24));hit.update(lean=-18,leg_f=(100,91),arm_f=(43,120),arm_b=(-40,60))
        if k=='backkick':hit.update(leg_f=(16,-4),leg_b=(101,94),arm_b=(-48,60))
        if k=='sweep':hit.update(lean=26,hip=(2,7),leg_f=(80,76))
    if k=='rise':prep.update(hip=(0,8),arm_f=(18,20));hit.update(lean=-9,arm_f=(130,166),arm_b=(24,120))
    if k=='ground':prep.update(arm_f=(138,165),lean=-12);hit.update(lean=43,hip=(3,9),arm_f=(25,12),arm_b=(50,142),leg_f=(62,-38),leg_b=(-38,-16))
    if k=='burst':prep.update(arm_f=(41,145),arm_b=(65,142));hit.update(lean=6,arm_f=(83,84),arm_b=(65,95))
    if k in ('rush','dash','cinema'):prep.update(lean=30,arm_f=(-52,-15),arm_b=(30,140),leg_f=(50,-24),leg_b=(-45,-14));hit.update(lean=30,arm_f=(92,89),arm_b=(-36,119))
    if low:prep.update(hip=(0,8),leg_f=(70,-48),leg_b=(35,-60));hit.update(hip=(2,8),leg_b=(35,-60))
    if a:
        for p in (g,prep,hit):p.update(ground=False)
    if u<1/3:
        q=u*3
        if k in ('dash','cinema') and q>.45:
            wave=math.sin(q*math.tau*3);p=dict(prep,leg_f=(35+45*wave,-15+24*wave),leg_b=(35-45*wave,-15-24*wave))
        else:p=lerp_pose(full(g),full(prep),smooth(min(1,q*1.6))) if q<.65 else lerp_pose(full(prep),full(hit),smooth((q-.65)/.35))
    elif u<2/3:
        q=(u*3-1); p=dict(hit); pulse=q*m.active/max(1,m.rehit or m.active); w=math.sin(pulse*math.tau)
        if k in ('rush','dash','cinema'):
            p.update(arm_f=(82+10*w,78+10*w),arm_b=(35-50*w,115-30*w),lean=25+5*w)
            if int(pulse)%2:p.update(arm_f=(32,135),arm_b=(93,88))
        elif k in ('chakra','burst','ground'):p['lean']+=w*2
    else:p=lerp_pose(full(hit),full(g),smooth((u*3-2)))
    p=full(p);p['sakura_mark']=k in ('cinema','burst') and .1<u<.9
    return p

def build():
    # Same flak-vest material values as Kakashi. No generated bitmap assets.
    rig=dict(kakashi().rig);rig.pop('kakashi_sprite',None)
    rig.update(sakura_sprite=True,hair_style='sakura',hair=(225,115,140),skin=(241,192,168),eye=(65,139,107),scale=.94,canvas_w=320,aura=(75,189,255),char_id='sakura')
    moves={};poses={}
    for slot,name,k,hits in ROWS:
        air=slot.startswith('air'); low=slot.startswith('cr') or slot.startswith('air_d'); sup='ult' in slot; gap=6 if hits>1 else 0
        rush=k in ('dash','cinema'); start=30 if rush else 18 if sup else 12 if k in ('ground','chakra','burst') else 6
        active=(hits-1)*gap+3 if hits>1 else 5
        moves[slot]=m=AttackData(name,start,active,20 if sup else 12,damage=38 if hits>1 else 86 if k in ('ground','chakra') else 48,hitbox=(-8,90 if not low else 54,145 if k in ('ground','burst','cinema') else 110 if rush else 76,90 if not low else 52),level='overhead' if air else 'low' if low else 'mid',hitstun=23,blockstun=13,knockback=300 if sup else 160,block_knockback=12 if hits>1 else 80,hitstop=1 if hits>1 else 6,rehit=gap,move_vx=1200 if rush else 0,move_window=(9,start) if rush else None,launch=(230,175) if sup or k in ('rise','ground') else None,knockdown=sup or k=='ground',hover_air=air,shake=.6 if sup else .25,spark='ultimate' if sup else 'heavy' if hits>1 else 'medium',scaling_floor=.55,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
        poses[slot]=[pose_at(slot,u,m) for u in (0,.16,.3,.4,.5,.6,.75,1)]
    for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(BASE,hip=(0,.5*math.sin(i*math.tau/8)),arm_f=(52+2*math.sin(i*math.tau/8),28)) for i in range(8)]
    poses['intro']=[dict(BASE,arm_f=(25,165)),dict(BASE,arm_f=(40,155)),BASE]
    poses['win']=[dict(BASE,lean=-3,arm_f=(150,165),arm_b=(-15,25)),dict(BASE,lean=-3,arm_f=(155,169),arm_b=(-15,25))]
    return CharacterData(id='sakura',name='Sakura Haruno',anime='Naruto',title='Guerra Ninja · Punho de chakra',accent=(236,115,167),max_health=2800,walk_speed=160,back_speed=128,dash_speed=430,jump_velocity=490,stand_h=78,crouch_h=48,air_h=60,moves=moves,rig=rig,poses=poses)

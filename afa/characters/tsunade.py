"""Tsunade: original procedural adaptation of the reference match."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from characters.kakashi import build as kakashi
from stand_motion import smooth

BASE=dict(lean=5,hip=(0,0),head=(1,0),arm_f=(28,116),arm_b=(-34,103),leg_f=(28,-8),leg_b=(-31,-12),ground=True)
# slot, name, VFX family, hits
ROWS=[('lp','Palma rápida','jab',1),('lk','Chute de Tsunade','kick',1),('hv','Sequência de força','rush',3),('sp','Punho que rompe o chão','ground',1),('sk','Katsuyu: investida','slug',1),('ult','Queda celeste','heel',2),
('f_lp','Palma em avanço','cross',1),('f_lk','Chute em avanço','kick',1),('f_hv','Combo de força','dash',3),('f_sp','Punho de chakra azul','chakra',3),('f_sk','Katsuyu: esferas douradas','orbs',2),('f_ult','Erupção de rochas','rocks',3),
('cr_lp','Palma baixa','jab',1),('cr_lk','Rasteira','sweep',1),('cr_hv','Impacto ascendente','rise',1),('cr_sp','Fissura de chakra','ground',1),('cr_sk','Katsuyu: impacto baixo','slug',1),('cr_ult','Solo fragmentado','rocks',3),
('air_lp','Palma aérea','jab',1),('air_lk','Chute aéreo','kick',1),('air_hv','Impacto aéreo','rise',2),('air_d_hv','Calcanhar descendente','heel',1),('air_sp','Punho aéreo de chakra','chakra',2),('air_sk','Investida aérea','dash',3),('air_ult','Queda de chakra','heel',3),
('air_d_lp','Palma diagonal','cross',1),('air_d_lk','Chute descendente','kick',1),('air_d_sp','Punho descendente','ground',1),('air_d_sk','Queda sísmica','heel',2),('air_d_ult','Erupção de terra','rocks',3),('throw','Arremesso da Hokage','spin',1),
('sp_ult','Byakugō: sequência sísmica','cinema',3),('sk_ult','Byakugō: ascensão e impacto azul','final',3),('hv_ult','Tsunade: força dos cem','rush',5),('air_sp_ult','Sequência sísmica aérea','cinema',3),('air_sk_ult','Impacto azul aéreo','final',3),('air_hv_ult','Força dos cem aérea','rush',5)]
TECH={'sk':('slug',1,8,(144,100),0),'f_sk':('orbs',2,14,(92,72),470),'cr_sk':('slug',1,8,(144,100),0),'f_ult':('rocks',3,10,(176,135),0),'cr_ult':('rocks',3,10,(176,135),0),'air_d_ult':('rocks',3,10,(176,135),0)}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO={'combo_lp_1':'jab','combo_lp_2':'cross','combo_lp_3':'rush','combo_lp_4':'kick','combo_lk_1':'rise','combo_lk_2':'heel','combo_lk_3':'ground'}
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
    if k in ('ground','heel','cinema','final'):prep.update(arm_f=(138,165),lean=-12);hit.update(lean=43,hip=(3,9),arm_f=(25,12),arm_b=(50,142),leg_f=(62,-38),leg_b=(-38,-16))
    if k=='burst':prep.update(arm_f=(41,145),arm_b=(65,142));hit.update(lean=6,arm_f=(83,84),arm_b=(65,95))
    if k in ('rush','dash'):prep.update(lean=30,arm_f=(-52,-15),arm_b=(30,140),leg_f=(50,-24),leg_b=(-45,-14));hit.update(lean=30,arm_f=(92,89),arm_b=(-36,119))
    if k in ('slug','orbs','rocks'):prep.update(lean=12,arm_f=(45,145),arm_b=(30,135));hit.update(lean=35,hip=(1,7),arm_f=(50,20),arm_b=(34,142))
    if k in ('heel','final'):prep.update(lean=-15,leg_f=(135,150),arm_f=(48,150));hit.update(lean=31,leg_f=(22,5),arm_f=(42,27),hip=(2,4))
    if low:prep.update(hip=(0,8),leg_f=(70,-48),leg_b=(35,-60));hit.update(hip=(2,8),leg_b=(35,-60))
    if a:
        for p in (g,prep,hit):p.update(ground=False)
    if u<1/3:
        q=u*3
        if k in ('dash','cinema','final') and q>.45:
            wave=math.sin(q*math.tau*3);p=dict(prep,leg_f=(35+45*wave,-15+24*wave),leg_b=(35-45*wave,-15-24*wave))
        else:p=lerp_pose(full(g),full(prep),smooth(min(1,q*1.6))) if q<.65 else lerp_pose(full(prep),full(hit),smooth((q-.65)/.35))
    elif u<2/3:
        q=(u*3-1); p=dict(hit); pulse=q*m.active/max(1,m.rehit or m.active); w=math.sin(pulse*math.tau)
        if k in ('rush','dash'):
            p.update(arm_f=(82+10*w,78+10*w),arm_b=(35-50*w,115-30*w),lean=25+5*w)
            if int(pulse)%2:p.update(arm_f=(32,135),arm_b=(93,88))
        elif k in ('cinema','final','heel'):
            # Three distinct beats: ground impact, rising pose, descending finish.
            if pulse<1:p.update(lean=42,hip=(4,9),arm_f=(40,10),leg_f=(55,-35))
            elif pulse<2:p.update(lean=-12,hip=(0,-5),arm_f=(125,166),leg_f=(65,-35))
            else:p.update(lean=32,hip=(3,6),leg_f=(18,5),arm_f=(90,84))
        elif k in ('chakra','burst','ground'):p['lean']+=w*2
    else:p=lerp_pose(full(hit),full(g),smooth((u*3-2)))
    p=full(p);p['tsunade_mark']=k in ('cinema','final') and .08<u<.96
    return p

def build():
    # Same flak-vest material values as Kakashi. No generated bitmap assets.
    rig=dict(kakashi().rig);rig.pop('kakashi_sprite',None)
    rig.update(tsunade_sprite=True,hair_style='tsunade',hair=(225,200,148),skin=(242,198,164),eye=(139,100,55),scale=.99,canvas_w=360,aura=(75,189,255),char_id='tsunade')
    moves={};poses={}
    for slot,name,k,hits in ROWS:
        air=slot.startswith('air'); low=slot.startswith('cr') or slot.startswith('air_d'); sup='ult' in slot; gap=(12 if k in ('cinema','final','heel') else 6) if hits>1 else 0
        rush=k in ('dash','cinema','final'); start=30 if rush else 18 if sup else 12 if k in ('ground','chakra','burst') else 6
        active=(hits-1)*gap+3 if hits>1 else 5
        moves[slot]=m=AttackData(name,start,active,20 if sup else 12,damage=38 if hits>1 else 86 if k in ('ground','chakra') else 48,hitbox=(-8,90 if not low else 54,145 if k in ('ground','burst','cinema') else 110 if rush else 88,90 if not low else 52),level='overhead' if air else 'low' if low else 'mid',hitstun=23,blockstun=13,knockback=300 if sup else 160,block_knockback=12 if hits>1 else 80,hitstop=1 if hits>1 else 6,rehit=gap,move_vx=1200 if rush else 0,move_window=(5,start) if rush else None,launch=(230,175) if sup or k in ('rise','ground') else None,knockdown=sup or k=='ground',hover_air=air,shake=.6 if sup else .25,spark='ultimate' if sup else 'heavy' if hits>1 else 'medium',scaling_floor=.55,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
        if slot in TECH:
            kind,n,interval,size,speed=TECH[slot]; life=(n-1)*interval+3
            proj=ProjectileData(f'tsunade:{kind}:{slot}',65,speed,size,(65,45),lifetime=life+(50 if speed else 0),power=6,colors=((255,255,226),(225,184,35)),hitstun=25,blockstun=13,knockback=0,block_knockback=10,hitstop=0,rehit=interval if n>1 else 0,launch=(260,190),knockdown=True,scaling_floor=.55,spark='heavy')
            if n==1:proj.lifetime=22
            moves[slot]=m=AttackData(name,18,1,life+15,projectile=proj,projectile_frame=18,hover_air=air,spark='heavy')
        poses[slot]=[pose_at(slot,u,m) for u in (0,.16,.3,.4,.5,.6,.75,1)]
    for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(BASE,hip=(0,.5*math.sin(i*math.tau/8)),arm_f=(28+2*math.sin(i*math.tau/8),116)) for i in range(8)]
    poses['intro']=[dict(BASE,arm_f=(25,165)),dict(BASE,arm_f=(40,155)),BASE]
    poses['win']=[dict(BASE,lean=-3,arm_f=(150,165),arm_b=(-15,25)),dict(BASE,lean=-3,arm_f=(155,169),arm_b=(-15,25))]
    return CharacterData(id='tsunade',name='Tsunade',anime='Naruto',title='Quinta Hokage · Byakugō e Katsuyu',accent=(111,167,125),max_health=2725,walk_speed=160,back_speed=128,dash_speed=430,jump_velocity=490,stand_h=78,crouch_h=48,air_h=60,moves=moves,rig=rig,poses=poses)

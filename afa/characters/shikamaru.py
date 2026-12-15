"""Shikamaru: original procedural adaptation of the reference match."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from characters.kakashi import build as kakashi
from stand_motion import smooth

BASE=dict(lean=3,hip=(0,0),head=(0,0),arm_f=(37,142),arm_b=(-22,42),leg_f=(17,-7),leg_b=(-22,-10),ground=True)
ROWS=[('lp','Golpe rápido','jab',1),('lk','Chute lateral','kick',1),('hv','Sequência Nara','rush',3),('sp','Possessão das sombras','bind',1),('sk','Sombra ascendente','spikes',3),('ult','Campo de sombras','flash',4),
('f_lp','Palma em avanço','cross',1),('f_lk','Chute giratório','spin',1),('f_hv','Investida Nara','dash',3),('f_sp','Costura das sombras','spikes',3),('f_sk','Clarão de chakra','flash',4),('f_ult','Rede de sombras','bind',6),
('cr_lp','Golpe baixo','jab',1),('cr_lk','Rasteira','sweep',1),('cr_hv','Impacto ascendente','rise',1),('cr_sp','Sombra rasteira','bind',1),('cr_sk','Espinhos de sombra','spikes',3),('cr_ult','Campo sombrio','spikes',6),
('air_lp','Palma aérea','jab',1),('air_lk','Chute aéreo','kick',1),('air_hv','Sequência aérea','rise',2),('air_d_hv','Queda Nara','ground',1),('air_sp','Sombra diagonal','bind',2),('air_sk','Investida aérea','dash',3),('air_ult','Clarão aéreo','flash',4),
('air_d_lp','Palma diagonal','cross',1),('air_d_lk','Chute descendente','kick',1),('air_d_sp','Sombra descendente','spikes',2),('air_d_sk','Pulso descendente','flash',3),('air_d_ult','Rede de sombra aérea','bind',6),('throw','Arremesso Nara','spin',1),
('sp_ult','Tempestade luminosa: 42 hits','storm',42),('sk_ult','Rede de sombras: final dourado','trap',4),('hv_ult','Sequência Nara','rush',7),('air_sp_ult','Tempestade luminosa aérea','storm',42),('air_sk_ult','Rede de sombras aérea','trap',4),('air_hv_ult','Sequência aérea Nara','rush',7)]
TECH={slot:(k,h,4 if k=='storm' else 12,(190,140) if k in ('storm','trap') else (128,105),560 if k=='bind' else 0) for slot,name,k,h in ROWS if k in ('bind','spikes','flash','storm','trap')}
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
    if k in ('bind','spikes','flash','storm','trap'):
        prep.update(lean=6,arm_f=(47,150),arm_b=(61,145));hit.update(lean=12,hip=(0,5),arm_f=(45,150),arm_b=(65,145),leg_f=(38,-22),leg_b=(-37,-23))
        if k=='flash':hit.update(arm_f=(92,88),arm_b=(-20,45))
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
    else:
        q=u*3-2
        if m.projectile and k in ('bind','spikes','storm','trap'):
            hold=1-12/max(12,m.recovery)
            p=full(hit) if q<hold else lerp_pose(full(hit),full(g),smooth((q-hold)/max(.001,1-hold)))
        else:p=lerp_pose(full(hit),full(g),smooth(q))
    p=full(p);p['shadow_seal']=k in ('bind','spikes','storm','trap') and .08<u<.96
    return p

def build():
    # Same flak-vest material values as Kakashi. No generated bitmap assets.
    rig=dict(kakashi().rig);rig.pop('kakashi_sprite',None)
    rig.update(shikamaru_sprite=True,hair_style='shikamaru',hair=(35,37,29),skin=(231,189,151),eye=(55,39,28),scale=.99,canvas_w=420,aura=(83,94,132),char_id='shikamaru',vest=(120,140,99),shirt=(51,55,43),pants=(64,67,53),boot=(39,42,35))
    moves={};poses={}
    for slot,name,k,hits in ROWS:
        air=slot.startswith('air'); low=slot.startswith('cr') or slot.startswith('air_d'); sup='ult' in slot; gap=(12 if k in ('cinema','final','heel') else 6) if hits>1 else 0
        rush=k in ('dash','cinema','final'); start=30 if rush else 18 if sup else 12 if k in ('ground','chakra','burst') else 6
        active=(hits-1)*gap+3 if hits>1 else 5
        moves[slot]=m=AttackData(name,start,active,20 if sup else 12,damage=38 if hits>1 else 86 if k in ('ground','chakra') else 48,hitbox=(-8,90 if not low else 54,145 if k in ('ground','burst','cinema') else 110 if rush else 88,90 if not low else 52),level='overhead' if air else 'low' if low else 'mid',hitstun=23,blockstun=13,knockback=300 if sup else 160,block_knockback=12 if hits>1 else 80,hitstop=1 if hits>1 else 6,rehit=gap,move_vx=1200 if rush else 0,move_window=(5,start) if rush else None,launch=(230,175) if sup or k in ('rise','ground') else None,knockdown=sup or k=='ground',hover_air=air,shake=.6 if sup else .25,spark='ultimate' if sup else 'heavy' if hits>1 else 'medium',scaling_floor=.55,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
        if slot in TECH:
            kind,n,interval,size,speed=TECH[slot]; life=(n-1)*interval+3
            proj=ProjectileData(f'shikamaru:{kind}:{slot}',65,speed,size,(75,45),lifetime=life+(50 if speed else 0),power=6,colors=((255,255,226),(225,184,35)),hitstun=25,blockstun=13,knockback=0,block_knockback=10,hitstop=0,rehit=interval if n>1 else 0,launch=(260,190),knockdown=True,scaling_floor=.55,spark='heavy')
            if n==1:proj.lifetime=22
            start=30 if k in ('storm','trap') else 18
            moves[slot]=m=AttackData(name,start,1,life+15,projectile=proj,projectile_frame=start,hover_air=air,spark='heavy')
        poses[slot]=[pose_at(slot,u,m) for u in (0,.16,.3,.4,.5,.6,.75,1)]
    for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(BASE,hip=(0,.5*math.sin(i*math.tau/8)),arm_f=(37+2*math.sin(i*math.tau/8),142)) for i in range(8)]
    poses['intro']=[dict(BASE,arm_f=(25,165)),dict(BASE,arm_f=(40,155)),BASE]
    poses['win']=[dict(BASE,lean=-3,arm_f=(150,165),arm_b=(-15,25)),dict(BASE,lean=-3,arm_f=(155,169),arm_b=(-15,25))]
    return CharacterData(id='shikamaru',name='Shikamaru',anime='Naruto',title='Clã Nara · Técnicas de sombra',accent=(120,140,99),max_health=2600,walk_speed=160,back_speed=128,dash_speed=430,jump_velocity=490,stand_h=78,crouch_h=48,air_h=60,moves=moves,rig=rig,poses=poses)

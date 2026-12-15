"""Gear 5: original game animation inspired by supplied 91-second footage."""
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
G=dict(lean=-8,arm_f=(24,115),arm_b=(-30,85),leg_f=(29,-8),leg_b=(-34,-12),hip=(0,0))
P={
 'idle':G,
 'laugh':dict(G,lean=-20,arm_f=(45,165),arm_b=(-38,155),head=(1,-2)),
 'punch':dict(G,lean=23,arm_f=(90,90),stretch_f=2.8,fist_f=6),
 'cross':dict(G,lean=17,arm_b=(90,90),stretch_b=2.3,fist_b=6),
 'kick':dict(G,lean=-22,leg_f=(100,98),stretch_lf=2.1),
 'bounce':dict(G,lean=-12,hip=(0,7),leg_f=(67,-48),leg_b=(-64,-38)),
 'dash':dict(G,lean=42,arm_f=(26,14),arm_b=(-48,-12),leg_f=(46,-30),leg_b=(-48,-18)),
 'rise':dict(G,lean=-9,arm_f=(145,168),stretch_f=1.6,fist_f=5),
 'slam':dict(G,lean=30,arm_f=(62,48),arm_b=(52,48),stretch_f=2.4,fist_f=9),
 'giant':dict(G,lean=-8,arm_f=(112,120),arm_b=(-95,-98),stretch_f=2.4,stretch_b=2.4,fist_f=12,fist_b=12),
 'spin':dict(G,lean=14,arm_f=(85,90),arm_b=(-85,-90),stretch_f=1.6,stretch_b=1.6),
 'low':dict(G,lean=32,hip=(3,10),leg_f=(70,70),leg_b=(-48,-23),arm_f=(30,130)),
 'sky':dict(G,lean=-18,arm_f=(170,177),stretch_f=3.3,fist_f=9),
 'down':dict(G,lean=36,arm_f=(12,14),stretch_f=2.6,fist_f=10),
}
WHITE=((255,255,246),(195,213,255)); GOLD=((255,250,210),(255,190,60)); BLACK=((230,190,255),(40,15,60))
def build():
    moves={};poses={}
    def keys(slot,seq):poses[slot]=[dict(P[k],ground=not slot.startswith('air_')) for k in ['idle']+seq+['idle']]
    def melee(slot,name,seq,count=1,gap=5,damage=65,cost=0,reach=100,start=6,advance=0,finish=None,low=False):
        air=slot.startswith('air_');moves[slot]=AttackData(name=name,startup=start,active=(count-1)*gap+1 if count>1 else 5,recovery=14,damage=damage,hitbox=(-9,50 if low else 86,reach,42 if low else 74),level='low' if low else 'overhead' if air else 'mid',hitstun=22,blockstun=14,knockback=240 if finish else 95,block_knockback=12 if count>1 else 80,hitstop=2 if count>1 else 7,rehit=gap if count>1 else 0,move_vx=advance,move_window=(0,start+1) if advance else None,hover_air=air,launch=finish,knockdown=bool(finish),cost=cost,spark='heavy' if finish else 'medium',shake=.5 if finish else .15,scaling_floor=.5,cancels=('hv','sp','sk','ult') if slot in ('lp','lk','f_lp','f_lk') else ())
        keys(slot,seq)
    def effect(slot,name,style,count,gap,size,damage,cost,seq,start=12,finish=(300,170),colors=WHITE):
        air=slot.startswith('air_');life=(count-1)*gap+2 if count>1 else 15
        p=ProjectileData(name=f'g5:{style}:{name}',damage=damage,speed=0,size=size,spawn=(30,45),lifetime=life,power=10 if cost>=60 else 5,kind='ball',colors=colors,rehit=gap if count>1 else 0,hitstun=24,blockstun=15,knockback=3 if count>1 else 230,block_knockback=5,hitstop=1 if count>1 else 7,launch=finish,knockdown=bool(finish),spark='ultimate' if cost>=60 else 'heavy',shake=.25 if count>1 else .5,scaling_floor=.5)
        moves[slot]=AttackData(name=name,startup=start,active=life,recovery=18,damage=0,hitbox=None,projectile=p,projectile_frame=start,cost=cost,hover_air=air,spark='heavy');keys(slot,seq)
    melee('lp','Toque elástico',['punch'],damage=44,reach=78,start=4)
    melee('lk','Chute elástico',['kick'],damage=70,reach=95)
    melee('hv','Rajada elástica',['punch','cross','kick'],3,6,48,reach=125,finish=(235,180))
    effect('sp','Gomu Gomu — chicote branco','whip',2,9,(156,120),85,20,['spin','kick'],start=9)
    effect('sk','Pulo e impacto no chão','ground',2,12,(210,130),94,25,['bounce','slam'],start=14)
    effect('ult','Giant — pisão colossal','stomp',3,12,(230,240),116,65,['bounce','giant','down'],start=22,finish=(360,240))
    melee('f_lp','Avanço elástico',['dash','punch'],damage=53,advance=320,reach=110)
    melee('f_lk','Chute em avanço',['dash','kick'],damage=78,advance=260,reach=120)
    melee('f_hv','Sequência giratória',['spin','cross','kick'],4,5,46,advance=180,reach=125,finish=(250,180))
    effect('f_sp','Punho gigante','fist',2,11,(200,160),105,25,['punch','giant'],start=14)
    effect('f_sk','Giant — braços enormes','double',2,12,(230,165),115,30,['giant','slam'],start=18)
    effect('f_ult','Rajada de impactos dourados','rush',14,4,(220,190),32,70,['punch','cross','spin','slam'],start=15,colors=GOLD)
    melee('cr_lp','Toque baixo',['low'],damage=42,low=True,reach=65,start=4)
    melee('cr_lk','Varredura elástica',['low','kick'],damage=62,low=True,reach=105,finish=(155,100))
    melee('cr_hv','Salto ascendente',['bounce','rise'],damage=105,finish=(170,365),reach=105)
    effect('cr_sp','Onda do chão elástico','ground',2,10,(225,115),83,20,['low','slam'])
    moves['cr_sk']=AttackData(name='Ritmo da liberdade',startup=4,active=60,recovery=8,damage=0,hitbox=None,spark='light');keys('cr_sk',['laugh','bounce','laugh'])
    effect('cr_ult','Redemoinho branco','tornado',5,8,(220,270),68,65,['spin','spin','giant'],start=18)
    melee('air_lp','Toque aéreo',['punch'],damage=46,reach=88,start=4)
    melee('air_lk','Chute aéreo',['kick'],damage=67,reach=110)
    melee('air_hv','Combo aéreo elástico',['punch','cross','kick'],4,5,45,reach=125,finish=(240,120))
    effect('air_d_hv','Pisão aéreo','stomp',2,10,(200,210),90,0,['bounce','down'],start=10)
    effect('air_sp','Gomu Gomu — chicote aéreo','whip',2,9,(160,160),80,20,['spin','kick'])
    effect('air_sk','Nuvem de confusão','cloud',2,16,(210,190),112,25,['bounce','spin'],start=12)
    effect('air_ult','Giant aéreo','double',3,12,(235,230),104,65,['giant','slam'],start=18)
    effect('throw','Nuvem de confusão — estrelas','cloud',2,18,(180,170),100,0,['spin','bounce'],start=8)
    effect('sk_ult','Giant — redemoinho e impacto','tornado',8,8,(265,300),60,85,['spin','giant','slam'],start=23)
    effect('sp_ult','Bajrang Gun — punho colossal','bajrang',6,12,(360,360),130,100,['sky','sky','giant','down'],start=40,finish=(450,180),colors=BLACK)
    effect('air_sk_ult','Redemoinho aéreo','tornado',8,8,(265,300),58,85,['spin','giant'],start=18)
    effect('air_sp_ult','Bajrang Gun aéreo','bajrang',6,12,(360,360),125,100,['sky','giant','down'],start=32,finish=(450,120),colors=BLACK)
    for dst,src in [('il_ult','sp_ult'),('air_il_ult','air_sp_ult'),('d_air_hv','air_d_hv')]:moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(G,hip=(0,math_y),lean=-8+math_y) for math_y in (0,1,2,1,0,-1,-2,-1)]
    skin=(227,171,115);white=(235,240,246)
    rig=dict(gear5_sprite=True,skin=skin,hair=white,hair_style='luffy',eye=(70,42,38),torso=white,under=skin,belt=(117,50,161),arm_up=white,arm_lo=skin,glove=None,leg_up=white,leg_lo=skin,boot=(65,42,25),armor=None,aura=(245,250,255),canvas_w=320)
    return CharacterData(id='luffy_gear5',name='Luffy Gear 5',anime='One Piece',title='Gear 5 · Nika',accent=(237,239,255),max_health=3800,walk_speed=178,back_speed=142,dash_speed=485,jump_velocity=535,jump_forward=200,jump_back=170,moves=moves,poses=poses,rig=rig)

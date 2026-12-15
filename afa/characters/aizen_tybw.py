"""Original game adaptation of the supplied Aizen TYBW footage."""
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData

G=dict(lean=-4,arm_f=(22,12),arm_b=(-19,-11),leg_f=(14,1),leg_b=(-18,-3),sword_angle=48,sword_len=39)
P={
 'idle':G,
 'draw':dict(G,arm_f=(55,125),sword_angle=-25),
 'cut':dict(G,lean=15,arm_f=(92,90),sword_angle=7),
 'rise':dict(G,lean=-7,arm_f=(115,158),sword_angle=-60),
 'down':dict(G,lean=18,arm_f=(63,42),sword_angle=63),
 'dash':dict(G,lean=30,arm_f=(-12,12),arm_b=(-42,-16),leg_f=(44,-19),leg_b=(-45,-19),sword_angle=40),
 'point':dict(G,arm_f=(20,12),arm_b=(90,90),sword_angle=48),
 'point_up':dict(G,arm_f=(20,12),arm_b=(115,133),sword_angle=48),
 'open':dict(G,arm_f=(56,54),arm_b=(-67,-65),sword_angle=35),
 'low':dict(G,lean=22,hip=(3,8),leg_f=(65,-40),leg_b=(-37,-45),arm_f=(80,70),sword_angle=15),
 'kick':dict(G,lean=-16,leg_f=(99,97),arm_f=(23,14)),
}
BLUE=((242,255,255),(65,175,255)); PURPLE=((255,232,255),(166,44,255)); DARK=((195,104,250),(29,10,48))

def build():
    moves={};poses={}
    def keys(slot,seq):
        poses[slot]=[dict(P[k],ground=not slot.startswith('air_')) for k in ['idle']+seq+['idle']]
    def melee(slot,name,seq,count=1,gap=5,damage=55,cost=0,reach=93,start=6,advance=0,teleport=None,launch=None,low=False):
        air=slot.startswith('air_'); moves[slot]=AttackData(name=name,startup=start,active=(count-1)*gap+1 if count>1 else 4,recovery=14,damage=damage,hitbox=(-10,50 if low else 88,reach,43 if low else 78),level='low' if low else 'overhead' if air else 'mid',hitstun=22,blockstun=14,knockback=260 if launch else 105,block_knockback=15 if count>1 else 80,hitstop=1 if count>1 else 7,rehit=gap if count>1 else 0,move_vx=advance,move_window=(0,start+1) if advance else None,teleport=teleport,hover_air=air,launch=launch,knockdown=bool(launch),cost=cost,spark='heavy' if launch else 'medium',shake=.35,scaling_floor=.40,cancels=('hv','sp','sk','ult') if slot in ('lp','lk','f_lp','f_lk') else ())
        keys(slot,seq)
    def effect(slot,name,style,count,gap,size,damage,cost,seq,start=12,finish=(280,170),colors=PURPLE):
        air=slot.startswith('air_'); life=(count-1)*gap+2 if count>1 else 13
        # The narrow ray, coffin and lightning are generated at the target's position; no generic ball.
        proj=ProjectileData(name=f'tybw:{style}:{name}',damage=damage,speed=0,size=size,spawn=(38,45),lifetime=life,power=10 if cost>=60 else 6,kind='ball',colors=colors,rehit=gap if count>1 else 0,hitstun=24,blockstun=15,knockback=3 if count>1 else 220,block_knockback=6,hitstop=1 if count>1 else 7,launch=finish,knockdown=bool(finish),spark='heavy',shake=.15 if count>1 else .45,scaling_floor=.45)
        moves[slot]=AttackData(name=name,startup=start,active=life,recovery=16,damage=0,hitbox=None,projectile=proj,projectile_frame=start,cost=cost,hover_air=air,spark='heavy')
        keys(slot,seq)
    melee('lp','Corte veloz',['draw','cut'],damage=52,reach=77,start=4)
    melee('lk','Corte diagonal',['draw','down'],damage=70,start=6)
    melee('hv','Sequência de lâminas — 4 acertos',['cut','rise','down','cut'],4,5,45,launch=(230,160))
    effect('sp','Byakurai — feixe diagonal','ray',6,4,(98,130),34,20,['point_up'],colors=BLUE)
    melee('sk','Shunpo ilusório — 3 acertos',['dash','cut','down'],3,7,55,20,reach=108,start=10,teleport=(8,44),launch=(260,150))
    effect('ult','Pressão espiritual azul — 15 acertos','blue',15,4,(132,140),31,60,['point','open'],colors=BLUE)
    melee('f_lp','Corte em avanço',['dash','cut'],damage=56,advance=340)
    melee('f_lk','Passo e corte descendente',['dash','down'],damage=83,advance=320)
    melee('f_hv','Cortes cruzados — 6 acertos',['cut','rise','down','cut'],6,5,36,reach=108,teleport=(4,42),launch=(270,200))
    effect('f_sp','Raio de pressão azul — 10 acertos','ray',10,4,(104,150),30,25,['point_up','point'],colors=BLUE)
    effect('f_sk','Duplicatas de Kyōka Suigetsu','clones',4,9,(160,120),55,25,['open','idle'],start=10)
    effect('f_ult','Ilusão carmesim — 23 acertos','cross',23,5,(230,185),27,75,['open','point'],start=18)
    melee('cr_lp','Corte rente ao chão',['low'],damage=44,low=True,reach=79,start=4)
    melee('cr_lk','Corte baixo em arco',['low','down'],damage=69,low=True,launch=(150,105))
    melee('cr_hv','Corte ascendente',['low','rise'],damage=105,launch=(145,360))
    effect('cr_sp','Esfera de reiatsu violeta','orb',3,6,(98,110),50,20,['point'])
    moves['cr_sk']=AttackData(name='Concentração de reiatsu',startup=4,active=60,recovery=8,damage=0,hitbox=None,spark='light');keys('cr_sk',['open','idle'])
    effect('cr_ult','Hadō #90 — Kurohitsugi','coffin',12,6,(130,228),40,65,['point','idle'],start=22,colors=DARK)
    melee('air_lp','Corte aéreo',['cut'],damage=48,start=4)
    melee('air_lk','Corte aéreo descendente',['down'],damage=68,start=6)
    melee('air_hv','Sequência aérea',['rise','cut','down'],4,5,43,launch=(220,100))
    melee('air_d_hv','Queda ilusória',['rise','down'],damage=105,launch=(220,100))
    effect('air_sp','Byakurai descendente','ray',6,4,(112,160),33,20,['point'],colors=BLUE)
    melee('air_sk','Shunpo aéreo',['dash','cut','down'],3,6,52,20,teleport=(3,42),launch=(260,100))
    effect('air_ult','Pressão espiritual aérea','blue',15,4,(150,170),29,65,['open'],colors=BLUE)
    effect('throw','Reflexo ilusório — vidro quebrado','glass',2,8,(130,115),82,0,['idle','point'],start=8)
    effect('sk_ult','Kurohitsugi — caixão negro','coffin',16,6,(180,260),43,85,['open','point'],start=24,colors=DARK)
    effect('sp_ult','Last Arc Finish — 37 acertos','final',37,5,(360,360),26,100,['open','idle','open','idle'],start=30,finish=(350,190))
    effect('air_sk_ult','Kurohitsugi aéreo','coffin',16,6,(180,260),41,85,['open'],start=20,colors=DARK)
    effect('air_sp_ult','Last Arc Finish aéreo — 37 acertos','final',37,5,(360,360),25,100,['open','idle'],start=22,finish=(350,120))
    for dst,src in [('il_ult','sp_ult'),('air_il_ult','air_sp_ult'),('hv_ult','f_ult'),('air_hv_ult','air_ult'),('d_air_hv','air_d_hv')]:
        moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    rig=dict(aizen_final_sprite=True,skin=(231,188,159),hair=(51,37,35),hair_style='aizen',eye=(94,62,57),torso=(13,28,33),under=(12,22,29),belt=(16,30,35),arm_up=(14,28,33),arm_lo=(12,23,28),glove=(12,22,28),leg_up=(11,22,26),leg_lo=(13,25,30),boot=(9,16,22),armor=None,aura=(158,69,255),canvas_w=192)
    return CharacterData(id='aizen_tybw',name='Aizen (TYBW)',anime='Bleach',title='Kyōka Suigetsu · Kurohitsugi · Last Arc',accent=(165,105,255),moves=moves,rig=rig,poses=poses,walk_speed=166,back_speed=140,dash_speed=452,jump_velocity=485,max_health=1840)

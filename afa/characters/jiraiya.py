"""Jiraiya: original articulated sprites and reference-inspired techniques."""
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
GUARD=dict(lean=12,arm_f=(46,144),arm_b=(-24,118),leg_f=(32,-12),leg_b=(-34,-14))
P={
'guard':GUARD,'seal':dict(GUARD,lean=4,arm_f=(48,144),arm_b=(52,146)),
'palm':dict(GUARD,lean=24,arm_f=(90,90),arm_b=(18,135)),
'cross':dict(GUARD,lean=29,arm_b=(95,90),arm_f=(21,135)),
'kick':dict(GUARD,lean=-18,leg_f=(106,94),arm_f=(20,130)),
'rise':dict(GUARD,lean=-9,arm_f=(148,165)),
'dash':dict(GUARD,lean=39,arm_f=(10,32),arm_b=(-55,20),leg_f=(46,-25),leg_b=(-40,-20)),
'low':dict(GUARD,lean=32,hip=(4,8),arm_f=(83,90),leg_f=(63,-40),leg_b=(-45,-18)),
'sweep':dict(GUARD,lean=34,hip=(5,8),leg_f=(88,80),leg_b=(-40,-24)),
'rasengan':dict(GUARD,lean=14,arm_f=(66,94),arm_b=(43,116)),
'fire':dict(GUARD,lean=28,arm_f=(35,160),arm_b=(28,150)),
'hair':dict(GUARD,lean=24,arm_f=(78,95),arm_b=(-37,90)),
'summon':dict(GUARD,lean=40,hip=(4,8),arm_f=(27,8),arm_b=(35,128),leg_f=(50,-35),leg_b=(-40,-15)),
'spread':dict(GUARD,lean=-6,arm_f=(83,105),arm_b=(-80,-90)),
'slam':dict(GUARD,lean=40,arm_f=(42,22),arm_b=(30,42)),
}
def build():
    moves={};poses={}
    def anim(slot,seq,air=False,sage=False,fx=''):
        poses[slot]=[dict(P[k],ground=not air,jir_sage=sage and k!='guard',jir_fx=fx if k!='guard' else '') for k in ('guard',*seq,'guard')]
    def normal(slot,name,seq,damage=55,reach=76,hits=1,air=False,low=False,advance=0,fin=None):
        gap=5;start=5 if hits==1 else 8
        moves[slot]=AttackData(name,start,(hits-1)*gap+2 if hits>1 else 5,13,damage=damage,hitbox=(-6,46 if low else 83,reach,42 if low else 73),level='low' if low else 'overhead' if air else 'mid',hitstun=22,blockstun=14,knockback=0 if hits>1 else 140,block_knockback=12,hitstop=1 if hits>1 else 6,rehit=gap if hits>1 else 0,move_vx=advance,move_window=(0,start+2) if advance else None,launch=fin,knockdown=bool(fin),hover_air=air,spark='heavy' if fin else 'medium',shake=.3,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
        anim(slot,seq,air)
    def tech(slot,style,name,hits,gap,damage,size,cost,seq,air=False,sage=False,beam=False,speed=0,start=11):
        life=(hits-1)*gap+3+(14 if beam else 0)
        pd=ProjectileData(name=f'jiraiya:{style}:{name}',damage=damage,speed=speed,size=size,spawn=(25,52),lifetime=life,power=8 if cost>=65 else 4,kind='beam' if beam else 'ball',colors=((255,250,236),(74,178,255)),hitstun=24,blockstun=15,knockback=0 if hits>1 else 175,block_knockback=0,hitstop=0 if hits>1 else 7,rehit=gap if hits>1 else 0,extend_speed=1800 if beam else 0,launch=(210,145),knockdown=True,spark='ultimate' if cost>=65 else 'heavy',shake=.18,scaling_floor=.55)
        moves[slot]=AttackData(name,start,1,life+8,cost=cost,projectile=pd,projectile_frame=start,hover_air=air,spark='heavy')
        anim(slot,seq+(seq[-1],)*6,air,sage,style)
    normal('lp','Palma do Sannin',('palm',),36,65)
    normal('lk','Chute do Sannin',('kick',),53,78)
    normal('hv','Combo do Sannin',('palm','cross','kick','rise'),33,94,4,advance=100,fin=(180,175))
    tech('sp','rasengan','Rasengan',15,4,29,(100,100),20,('seal','rasengan','dash','palm'))
    tech('sk','fire','Katon: rajada de fogo',13,4,27,(440,86),25,('seal','fire'),beam=True)
    tech('ult','toad','Invocação: Gamaken',5,9,90,(230,155),55,('seal','summon','spread'))
    normal('f_lp','Palma em avanço',('dash','palm'),43,76,advance=280)
    normal('f_lk','Chute em avanço',('dash','kick'),65,85,advance=240)
    normal('f_hv','Sequência de taijutsu',('dash','palm','cross','kick','rise'),30,104,8,advance=140,fin=(160,235))
    tech('f_sp','hair','Agulhas de cabelo',23,3,17,(380,95),25,('seal','hair'),beam=True)
    tech('f_sk','smalltoad','Invocação: sapo de ataque',3,8,75,(160,100),25,('seal','summon'))
    tech('f_ult','giant','Chō Ōdama Rasengan',28,3,24,(270,235),75,('seal','rasengan','palm'),sage=True)
    normal('cr_lp','Palma baixa',('low',),33,62,low=True)
    normal('cr_lk','Rasteira',('sweep',),52,82,low=True,fin=(130,100))
    normal('cr_hv','Palma ascendente',('low','rise'),86,80,fin=(100,330))
    tech('cr_sp','shield','Jizō de agulhas',4,6,43,(108,112),20,('seal','hair'))
    moves['cr_sk']=AttackData('Concentração de chakra sábio',6,60,10);anim('cr_sk',('seal',)*6,sage=True,fx='charge')
    tech('cr_ult','stomach','Prisão do estômago do sapo',20,4,29,(550,210),65,('seal','summon'),sage=False)
    normal('air_lp','Palma aérea',('palm',),39,65,air=True)
    normal('air_lk','Chute aéreo',('kick',),58,76,air=True)
    normal('air_hv','Combo aéreo',('cross','kick','slam'),43,90,3,air=True,fin=(190,90))
    normal('air_d_hv','Impacto descendente',('rise','slam'),95,100,air=True,fin=(160,100))
    tech('air_sp','rasengan','Rasengan aéreo',8,4,32,(110,108),20,('rasengan','slam'),air=True)
    tech('air_sk','hair','Rajada de cabelo aérea',12,3,22,(330,90),25,('seal','hair'),air=True,beam=True)
    tech('air_ult','giant','Ōdama Rasengan descendente',28,3,23,(270,235),70,('rasengan','slam'),air=True,sage=True)
    normal('throw','Contra-ataque do Sannin',('palm','cross','slam'),105,59,fin=(220,140))
    tech('sk_ult','sound','Modo Sábio: canto dos sapos',129,2,6,(450,145),90,('seal','spread'),sage=True,beam=True,start=18)
    tech('sp_ult','giant','Senpō: Chō Ōdama Rasengan',35,3,24,(300,255),100,('seal','rasengan','palm'),sage=True,start=18)
    tech('hv_ult','oilfire','Senpō: óleo e fogo dos sapos',23,4,29,(500,125),85,('seal','fire'),sage=True,beam=True,start=16)
    for dst,src in [('air_sk_ult','sk_ult'),('air_sp_ult','sp_ult'),('air_hv_ult','hv_ult'),('il_ult','sp_ult'),('air_il_ult','air_sp_ult'),('d_air_hv','air_d_hv')]:
        moves[dst]=replace(moves[src],hover_air=dst.startswith('air_'));poses[dst]=[dict(p,ground=not dst.startswith('air_')) for p in poses[src]]
    poses['idle']=[dict(GUARD,lean=12+i) for i in (0,1,0,-1)]
    rig=dict(jiraiya_sprite=True,skin=(230,186,145),hair=(242,242,234),hair_style='aizen',eye=(44,36,30),torso=(135,142,104),under=(108,119,81),belt=(61,64,48),arm_up=(135,142,104),arm_lo=(80,83,76),glove=None,leg_up=(135,142,104),leg_lo=(79,82,77),boot=(140,52,43),armor=None,aura=(83,189,255),canvas_w=220,scale=1.05)
    return CharacterData('jiraiya','Jiraiya','Naruto','Sannin lendário · Modo Sábio',accent=(192,72,58),max_health=3200,walk_speed=155,dash_speed=425,jump_velocity=490,moves=moves,rig=rig,poses=poses)

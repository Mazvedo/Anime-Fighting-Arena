"""Hashirama: reference-video inspired Mokuton, gates and giant summons."""
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from characters.madara import build as madara_build

GUARD=dict(lean=4,arm_f=(48,142),arm_b=(-27,130),leg_f=(31,-9),leg_b=(-33,-12))
P={
 'guard':GUARD,
 'seal':dict(GUARD,lean=0,arm_f=(43,143),arm_b=(34,139)),
 'palm':dict(GUARD,lean=17,arm_f=(89,95),arm_b=(-23,135)),
 'cross':dict(GUARD,lean=24,arm_b=(91,96),arm_f=(20,140)),
 'elbow':dict(GUARD,lean=22,arm_f=(95,173),arm_b=(-20,130)),
 'kick':dict(GUARD,lean=-13,leg_f=(95,91),arm_f=(25,130)),
 'rise':dict(GUARD,lean=-12,arm_f=(150,169)),
 'low':dict(GUARD,lean=32,hip=(3,8),leg_f=(72,60),leg_b=(-40,-18),arm_f=(68,90)),
 'sweep':dict(GUARD,lean=32,hip=(3,8),leg_f=(91,87),leg_b=(-38,-20),arm_f=(50,120)),
 'dash':dict(GUARD,lean=38,hip=(4,3),leg_f=(46,-22),leg_b=(-49,-18),arm_f=(10,30),arm_b=(-42,25)),
 'ground':dict(GUARD,lean=36,hip=(3,8),arm_f=(22,10),arm_b=(38,138),leg_f=(58,-34),leg_b=(-30,-30)),
 'summon':dict(GUARD,lean=-5,arm_f=(55,155),arm_b=(53,152)),
 'spread':dict(GUARD,lean=-8,arm_f=(85,85),arm_b=(-73,-83)),
 'slam':dict(GUARD,lean=28,arm_f=(42,30),arm_b=(32,41)),
}

def build():
    moves={}; poses={}
    def pose(slot,seq,air=False):
        poses[slot]=[dict(P[k],ground=not air) for k in ('guard',*seq,'guard')]
    def normal(slot,name,seq,count=1,damage=55,reach=80,air=False,low=False,advance=0,fin=None):
        gap=6; start=5 if count==1 else 7
        moves[slot]=AttackData(name,start,(count-1)*gap+2 if count>1 else 5,13,damage=damage,
            hitbox=(-8,48 if low else 82,reach,40 if low else 70),level='low' if low else 'overhead' if air else 'mid',
            hitstun=22,blockstun=14,knockback=10 if count>1 else 140,block_knockback=10,hitstop=2 if count>1 else 7,
            rehit=gap if count>1 else 0,move_vx=advance,move_window=(0,start+2) if advance else None,
            launch=fin,knockdown=bool(fin),hover_air=air,spark='heavy' if fin else 'medium',shake=.3,
            cancels=('hv','sp','sk','ult','f_sp','f_sk') if slot.endswith(('lp','lk')) else ())
        pose(slot,seq,air)
    def wood(slot,style,label,hits,gap,dmg,size,cost,start=12,air=False,seq=('seal','ground','palm'),speed=0,finish=(240,160),delay=10):
        life=delay+(hits-1)*gap+2
        proj=ProjectileData(name=f'hashirama:{style}:{label}',damage=dmg,speed=speed,size=size,spawn=(46,46),lifetime=life,
            power=9 if cost>=65 else 5,kind='ball',colors=((239,213,151),(118,91,55)),hitstun=24,blockstun=16,
            knockback=5 if hits>1 else 180,block_knockback=5,hitstop=1 if hits>1 else 9,rehit=gap if hits>1 else 0,
            launch=finish,knockdown=bool(finish),spark='ultimate' if cost>=65 else 'heavy',shake=.10 if hits>1 else .55,scaling_floor=.45)
        moves[slot]=AttackData(label,start,1,life+6,cost=cost,projectile=proj,projectile_frame=start,hover_air=air,spark='heavy')
        # Long invocation holds the seal; recovery follows the VFX.
        pose(slot,seq+('palm',)*5,air)
    normal('lp','Palma Senju',('palm',),damage=38,reach=60)
    normal('lk','Chute Senju',('kick',),damage=58,reach=74)
    normal('hv','Combo Senju – 6 acertos',('palm','cross','elbow','kick','palm','rise'),6,34,96,advance=120,fin=(180,210))
    wood('sp','roots','Mokuton: raízes',5,6,32,(135,110),20,seq=('seal','ground','palm'))
    wood('sk','branch','Mokuton: galho ascendente',4,6,39,(140,150),25,seq=('seal','rise','palm'))
    wood('ult','dome','Mokuton: cúpula de madeira',5,6,44,(176,158),50,seq=('seal','ground','spread'))
    normal('f_lp','Palma em avanço',('dash','palm'),damage=48,reach=76,advance=300)
    normal('f_lk','Chute em avanço',('dash','kick'),damage=70,reach=85,advance=240)
    normal('f_hv','Sequência ascendente – 8 acertos',('dash','palm','cross','elbow','kick','rise','palm','rise'),8,28,104,advance=140,fin=(160,300))
    wood('f_sp','tree','Mokuton: árvore gigante',6,6,42,(176,235),30,seq=('seal','ground','rise'))
    wood('f_sk','dragon','Mokuton: dragão de madeira',7,6,43,(210,165),35,seq=('seal','summon','palm'))
    wood('f_ult','forest','Jukai Kōtan – floresta',18,5,27,(460,175),75,seq=('seal','ground','spread'),delay=14)
    normal('cr_lp','Palma baixa',('low',),damage=35,reach=64,low=True)
    normal('cr_lk','Rasteira',('sweep',),damage=54,reach=83,low=True,fin=(130,110))
    normal('cr_hv','Ataque ascendente',('low','rise'),damage=90,reach=80,fin=(100,370))
    wood('cr_sp','roots','Raízes rasteiras',5,6,30,(164,90),20,seq=('ground','seal','ground'))
    moves['cr_sk']=AttackData('Concentração de chakra',5,60,9,spark='light');pose('cr_sk',('seal','seal','seal','seal','seal'))
    wood('cr_ult','gates','Invocação: Rashōmon',4,9,72,(270,235),65,seq=('seal','ground','summon'),delay=15)
    normal('air_lp','Palma aérea',('palm',),damage=40,reach=64,air=True)
    normal('air_lk','Chute aéreo',('kick',),damage=60,reach=75,air=True)
    normal('air_hv','Combo aéreo',('cross','kick','slam'),3,45,90,air=True,fin=(200,90))
    normal('air_d_hv','Impacto descendente',('rise','slam'),damage=104,reach=100,air=True,fin=(160,100))
    wood('air_sp','branch','Galho aéreo',4,6,35,(155,145),20,air=True,seq=('seal','slam','palm'))
    wood('air_sk','dragon','Dragão de madeira aéreo',7,6,39,(210,170),30,air=True)
    wood('air_ult','golem','Mokujin: golpe do gigante',9,6,48,(265,240),65,air=True,seq=('seal','summon','slam'),delay=16)
    normal('throw','Contra-ataque Senju',('palm','cross','slam'),damage=120,reach=58,fin=(250,160))
    wood('sk_ult','flowers','Kōkajukai Kōrin – floresta florida',22,5,30,(560,220),85,seq=('seal','ground','spread'),delay=18)
    wood('sp_ult','buddha','Senpō: Shinsuusenju',85,3,12,(640,400),100,seq=('seal','summon','spread'),delay=24)
    wood('air_sk_ult','golem','Mokujin: dragão e gigante – 22 acertos',22,5,29,(500,270),85,air=True,seq=('seal','summon','slam'),delay=18)
    wood('air_sp_ult','buddha','Shinsuusenju aéreo',85,3,12,(640,400),100,air=True,seq=('seal','summon','spread'),delay=24)
    wood('hv_ult','golem','Mokujin: dragão e gigante – 22 acertos',22,5,29,(500,270),85,seq=('seal','summon','slam'),delay=18)
    for dst,src in [('il_ult','sp_ult'),('air_il_ult','air_sp_ult'),('d_air_hv','air_d_hv'),('air_hv_ult','air_sk_ult')]:
        moves[dst]=replace(moves[src]);poses[dst]=[dict(x,ground=not dst.startswith('air_')) for x in poses[src]]
        if not dst.startswith('air_'):moves[dst].hover_air=False
    poses['idle']=[dict(GUARD,lean=4+i) for i in (0,1,0,-1)]
    rig=madara_build().rig.copy()
    rig.update(hashirama_hair=True,hair=(35,37,29),eye=(55,39,28),skin=(231,189,151),glove=None,aura=(181,83,245))
    return CharacterData('hashirama','Hashirama Senju','Naruto','Primeiro Hokage · Mokuton',accent=(155,90,61),max_health=3500,walk_speed=153,back_speed=124,dash_speed=412,jump_velocity=478,moves=moves,rig=rig,poses=poses)

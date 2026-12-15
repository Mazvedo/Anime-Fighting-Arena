"""Gaara: sand techniques, adapted to the engine from the reference video."""
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData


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
        moves[slot]=AttackData(name,start,(count-1)*gap+5 if count>1 else 5,13,damage=damage,
            hitbox=(-8,48 if low else 82,reach,40 if low else 70),level='low' if low else 'overhead' if air else 'mid',
            hitstun=22,blockstun=14,knockback=10 if count>1 else 140,block_knockback=10,hitstop=2 if count>1 else 7,
            rehit=gap if count>1 else 0,move_vx=advance,move_window=(0,start+2) if advance else None,
            launch=fin,knockdown=bool(fin),hover_air=air,spark='heavy' if fin else 'medium',shake=.3,
            cancels=('hv','sp','sk','ult','f_sp','f_sk') if slot.endswith(('lp','lk')) else ())
        pose(slot,seq,air)
    def sand(slot,style,label,hits,gap,dmg,size,cost,start=12,air=False,seq=('seal','ground','palm'),speed=0,finish=(240,160),delay=8):
        life=delay+(hits-1)*gap+3 if hits>1 else 38
        proj=ProjectileData(name=f'gaara:{style}:{label}',damage=dmg,speed=speed,size=size,spawn=(46,46),lifetime=life,
            power=9 if cost>=65 else 5,kind='ball',colors=((243,222,183),(155,111,79)),hitstun=24,blockstun=16,
            knockback=3 if hits>1 else 180,block_knockback=5,hitstop=1 if hits>1 else 9,rehit=gap if hits>1 else 0,
            launch=finish,knockdown=bool(finish),spark='ultimate' if cost>=65 else 'heavy',shake=.10 if hits>1 else .55,scaling_floor=.45)
        moves[slot]=AttackData(label,start,1,life+6,cost=cost,projectile=proj,projectile_frame=start,hover_air=air,spark='heavy')
        # Long invocation holds the seal; recovery follows the VFX.
        pose(slot,seq+('palm',)*4,air)
    normal('lp','Palma de areia',('palm',),damage=38,reach=60)
    normal('lk','Golpe curto',('kick',),damage=57,reach=73)
    normal('hv','Sequência do deserto – 12 acertos',('palm','cross','elbow','palm','kick','rise','palm','slam'),12,19,105,advance=105,fin=(180,160))
    sand('sp','stream','Rajada de areia',5,5,33,(150,105),20,seq=('seal','palm','palm'))
    sand('sk','pillar','Coluna ascendente de areia',3,7,53,(110,170),25,seq=('seal','rise','palm'))
    sand('ult','coffin','Sabaku Kyū — caixão de areia',14,5,22,(130,160),55,seq=('seal','summon','palm'))
    normal('f_lp','Palma em avanço',('dash','palm'),damage=48,reach=76,advance=300)
    normal('f_lk','Chute em avanço',('dash','kick'),damage=68,reach=85,advance=240)
    normal('f_hv','Sequência ascendente – 9 acertos',('dash','palm','cross','rise','kick','rise'),9,25,102,advance=140,fin=(160,270))
    sand('f_sp','hand','Braço gigante de areia',4,7,48,(235,125),25,seq=('seal','palm','spread'))
    sand('f_sk','spikes','Espinhos de areia',5,6,37,(200,150),30,seq=('seal','ground','rise'))
    sand('f_ult','tsunami','Ryūsa Bakuryū — avalanche',25,5,21,(470,180),75,seq=('seal','palm','ground'),delay=12)
    normal('cr_lp','Palma baixa',('low',),damage=35,reach=64,low=True)
    normal('cr_lk','Varredura',('sweep',),damage=54,reach=83,low=True,fin=(130,110))
    normal('cr_hv','Erupção ascendente',('low','rise'),damage=87,reach=80,fin=(100,350))
    sand('cr_sp','pillar','Erupção de areia',5,6,33,(140,145),20,seq=('ground','seal','rise'))
    moves['cr_sk']=AttackData('Carregamento de chakra',5,60,9,spark='light');pose('cr_sk',('seal','seal','seal','seal'))
    sand('cr_ult','burial','Sabaku Taisō — soterramento',2,12,136,(410,150),65,seq=('seal','spread','ground'),delay=14)
    normal('air_lp','Palma aérea',('palm',),damage=40,reach=64,air=True)
    normal('air_lk','Chute aéreo',('kick',),damage=60,reach=75,air=True)
    normal('air_hv','Combo aéreo',('cross','kick','slam'),3,44,90,air=True,fin=(200,90))
    normal('air_d_hv','Impacto descendente',('rise','slam'),damage=100,reach=100,air=True,fin=(160,100))
    sand('air_sp','stream','Rajada de areia aérea',4,6,34,(160,130),20,air=True,seq=('seal','slam','palm'))
    sand('air_sk','hand','Mão de areia aérea',4,6,45,(235,150),30,air=True)
    sand('air_ult','coffin','Caixão de areia aéreo',11,5,28,(170,190),65,air=True)
    normal('throw','Contra-ataque de areia',('palm','cross','slam'),damage=120,reach=58,fin=(250,160))
    sand('sk_ult','tsunami','Grande avalanche de areia',25,5,25,(490,220),85,seq=('seal','spread','ground'),delay=12)
    sand('sp_ult','pyramid','Grande Mausoléu do Deserto — pirâmide',45,5,18,(240,300),100,seq=('seal','summon','spread'),delay=12)
    sand('air_sk_ult','tsunami','Avalanche aérea',25,5,25,(490,250),85,air=True,delay=12)
    sand('air_sp_ult','pyramid','Grande Mausoléu aéreo',45,5,18,(240,300),100,air=True,delay=12)
    sand('hv_ult','hand','Braço de areia supremo',4,12,95,(280,180),75,seq=('seal','palm','spread'))
    for dst,src in [('il_ult','sp_ult'),('air_il_ult','air_sp_ult'),('d_air_hv','air_d_hv'),('air_hv_ult','air_sk_ult')]:
        moves[dst]=replace(moves[src]);poses[dst]=[dict(x,ground=not dst.startswith('air_')) for x in poses[src]]
    poses['idle']=[dict(GUARD,lean=2+i,arm_f=(42,148),arm_b=(30,145)) for i in (0,1,0,-1)]
    rig=dict(gaara_sprite=True,skin=(237,208,184),hair=(145,30,47),eye=(100,182,154),torso=(105,30,67),armor=None,canvas_w=196,aura=(246,173,70))
    return CharacterData('gaara','Gaara','Naruto','Kazekage · Areia Absoluta',accent=(188,154,104),max_health=3100,walk_speed=142,back_speed=118,dash_speed=372,jump_velocity=458,moves=moves,rig=rig,poses=poses)

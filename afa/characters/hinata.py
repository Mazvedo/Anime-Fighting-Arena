"""Hinata Hyuga: based on the supplied fighting-game video, adapted to this engine."""
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
import math
GUARD=dict(lean=5,arm_f=(105,116),arm_b=(-28,142),leg_f=(31,-7),leg_b=(-36,-14))
KEYS={
 'guard':GUARD,
 'palm':dict(GUARD,lean=23,arm_f=(93,92),arm_b=(23,146)),
 'reverse':dict(GUARD,lean=28,arm_b=(92,90),arm_f=(35,145)),
 'low':dict(GUARD,lean=32,hip=(4,7),arm_f=(76,72),arm_b=(30,140),leg_f=(60,-39),leg_b=(-40,-17)),
 'rise':dict(GUARD,lean=-8,arm_f=(136,145),arm_b=(48,115)),
 'kick':dict(GUARD,lean=-14,leg_f=(103,91),arm_f=(22,126)),
 'sweep':dict(GUARD,lean=34,leg_f=(83,79),leg_b=(-25,-14),hip=(3,8)),
 'dash':dict(GUARD,lean=45,arm_f=(-48,20),arm_b=(-65,15),leg_f=(40,-30),leg_b=(-53,-24)),
 'seal':dict(GUARD,lean=0,arm_f=(42,155),arm_b=(53,148)),
 'spread':dict(GUARD,lean=-5,arm_f=(99,95),arm_b=(-100,-95),leg_f=(45,-16),leg_b=(-45,-18)),
 'turn':dict(GUARD,lean=7,arm_f=(70,104),arm_b=(-72,-102),leg_f=(16,-6),leg_b=(-18,-11)),
 'double':dict(GUARD,lean=26,arm_f=(92,90),arm_b=(86,89),leg_f=(45,-15),leg_b=(-41,-20)),
 'drop':dict(GUARD,lean=42,arm_f=(48,25),arm_b=(62,54),leg_f=(52,-34),leg_b=(-33,-24)),
}
# Name, startup, hits, interval, damage, energy, style, animation, advance.
SPECS={
 'lp':('Palma suave',4,1,4,42,0,'palm',('palm',),0),
 'lk':('Chute lateral suave',6,1,4,55,0,'normal',('kick',),0),
 'hv':('Sequência gentil do clã Hyuga',7,6,5,34,0,'palm',('palm','reverse','low','palm','reverse','double'),110),
 'sp':('Jūken: Palma de Ar',9,1,4,118,20,'vacuum',('seal','palm'),0),
 'sk':('Barreira Giratória do Chakra',10,10,5,28,25,'rotation',('spread','turn','spread','turn'),0),
 'ult':('Punhos de Leões Gêmeos',15,16,4,24,55,'hakke',('low','palm','reverse','double'),220),
 'f_lp':('Passo de palma',5,1,4,48,0,'palm',('dash','palm'),280),
 'f_lk':('Passo e chute',7,1,4,65,0,'normal',('dash','kick'),240),
 'f_hv':('Investida de oito palmas',8,6,5,38,0,'palm',('palm','reverse','low','rise','reverse','double'),340),
 'f_sp':('Golpe duplo de chakra',11,1,4,155,28,'vacuum_double',('seal','double'),0),
 'f_sk':('Investida do Punho Suave',8,6,4,43,25,'rush',('palm','reverse','low','palm','rise','double'),400),
 'f_ult':('Impacto de chakra da Hinata',15,8,5,52,65,'burst',('low','palm','reverse','double'),300),
 'cr_lp':('Palma baixa suave',4,1,4,35,0,'palm',('low',),0),
 'cr_lk':('Varredura baixa',6,1,4,52,0,'normal',('sweep',),0),
 'cr_hv':('Palma ascendente',8,3,5,38,0,'palm',('low','palm','rise'),0),
 'cr_sp':('Palma rasteira',8,3,5,43,20,'palm',('low','reverse','double'),260),
 'cr_ult':('Barreira Suprema',16,10,5,47,65,'rotation',('spread','turn','spread','turn'),0),
 'air_lp':('Palma aérea',4,1,4,42,0,'palm',('palm',),0),
 'air_lk':('Chute aéreo',5,1,4,57,0,'normal',('kick',),0),
 'air_hv':('Três palmas aéreas',6,3,5,44,0,'palm',('palm','reverse','drop'),0),
 'air_d_hv':('Palma descendente',8,1,4,90,0,'palm',('drop',),0),
 'air_sp':('Palma de ar aérea',8,1,4,110,20,'vacuum',('seal','palm'),0),
 'air_sk':('Rotação aérea de chakra',9,6,5,32,25,'rotation',('turn','spread','turn'),0),
 'air_ult':('Impacto aéreo de chakra',12,6,5,57,60,'burst',('palm','reverse','drop'),0),
 'throw':('Contra-ataque Hyuga',7,1,4,110,0,'palm',('low','double'),0),
 'sk_ult':('Oito Trigramas: Sessenta e Quatro Palmas',24,64,4,12,100,'hakke',('low','palm','reverse','palm','reverse','double'),0),
 'sp_ult':('Oito Trigramas: Cento e Vinte e Oito Palmas',24,128,2,8,100,'hakke',('low','palm','reverse','rise','palm','reverse','double'),0),
 'hv_ult':('Sequência final de impacto',18,12,4,38,80,'burst',('palm','reverse','rise','low','double'),320),
}
ALIASES={'il_ult':'sp_ult','d_air_hv':'air_d_hv','air_sk_ult':'sk_ult','air_sp_ult':'sp_ult','air_hv_ult':'hv_ult','air_il_ult':'sp_ult'}
def spec(slot):return SPECS.get(ALIASES.get(slot,slot))
def animation(slot,u):
    cfg=spec(slot);air=slot.startswith('air_')
    if slot=='cr_sk':
        return dict(KEYS['seal'],ground=True,neji_style='charge',neji_u=u,neji_power=math.sin(math.pi*u),neji_byakugan=True,neji_phase='prep')
    name,start,hits,gap,dmg,cost,style,seq,adv=cfg
    if u<1/3:
        q=u*3;k='seal' if cost else 'guard'
        if style in ('rush','hakke','burst') and q>.5:k='low' if style=='hakke' else 'dash'
        if style=='rotation' and q>.5:k='spread'
        power=math.sin(q*math.pi/2);phase='prep';idx=0
    elif u<2/3:
        q=(u-1/3)*3;idx=min(hits-1,int(q*hits));phase='hit';power=1
        if style=='rotation':k=seq[int(q*hits*3)%len(seq)]
        elif style=='hakke' and hits in (64,128):k=seq[-1] if idx==hits-1 else ('low','palm','reverse','palm','reverse')[idx%5] if hits==64 or idx<64 else ('palm','reverse','rise','reverse','palm')[idx%5]
        else:k=seq[min(len(seq)-1,int(q*len(seq))) if hits==1 else idx%len(seq)]
        if idx==hits-1 and style not in ('rotation','normal'):k=seq[-1]
    else:
        q=(u-2/3)*3;k=seq[-1] if q<.23 else 'guard';phase='end';power=max(0,1-q*2.3);idx=hits-1
    return dict(KEYS[k],ground=not air,neji_style=style,neji_phase=phase,neji_u=u,neji_power=power,neji_idx=idx,neji_byakugan=bool(cost),neji_back=(style=='rotation' and phase=='hit' and int(u*hits*9)%3==1),neji_hand='b' if k=='reverse' else 'f')
def build():
    moves={};poses={}
    for slot,cfg in SPECS.items():
        name,start,hits,gap,dmg,cost,style,seq,adv=cfg;air=slot.startswith('air_');low=slot.startswith('cr_') and slot in ('cr_lp','cr_lk','cr_sp')
        rec=22 if cost>=55 else 14 if cost else 10
        if style.startswith('vacuum'):
            big=style=='vacuum_super';size=(156 if big else 90 if style=='vacuum_double' else 68,100 if big else 60)
            pd=ProjectileData(name='hinata:'+style,damage=dmg,speed=420 if big else 510,size=size,spawn=(36,53),lifetime=62,power=9 if big else 4,colors=((244,255,255),(66,169,248)),hitstun=27,blockstun=18,knockback=300 if big else 220,hitstop=10,launch=(270,155),knockdown=True,spark='heavy',shake=.6)
            moves[slot]=AttackData(name,start,1,rec,cost=cost,projectile=pd,projectile_frame=start,hover_air=air)
        else:
            hitbox=(-83,100,166,96) if style=='rotation' else (-6,48 if low else 94,106 if cost else 78,42 if low else 86)
            moves[slot]=AttackData(name,start,(hits-1)*gap+1 if hits>1 else 5,rec,damage=dmg,hitbox=hitbox,level='low' if low else 'overhead' if air else 'mid',hitstun=25,blockstun=15,knockback=285 if cost else 150,block_knockback=8 if hits>1 else 80,hitstop=1 if hits>1 else 6,rehit=gap if hits>1 else 0,move_vx=adv,move_window=(0,start+1) if adv else None,launch=(220,145) if cost or slot.endswith('hv') else None,knockdown=bool(cost or slot.endswith('hv')),hover_air=air,cost=cost,spark='heavy' if cost or hits>1 else 'medium',shake=.45 if cost else .18,scaling_floor=.55,invuln=(0,start+((hits-1)*gap+1)) if style=='rotation' else None,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
        poses[slot]=[animation(slot,0),animation(slot,.5),animation(slot,1)]
    moves['cr_sk']=AttackData('Byakugan: concentração de chakra',6,65,10);poses['cr_sk']=[animation('cr_sk',u) for u in (0,.5,1)]
    for dst,src in ALIASES.items():
        moves[dst]=replace(moves[src],hover_air=dst.startswith('air_'),startup=min(9,moves[src].startup) if dst.startswith('air_') else moves[src].startup,projectile_frame=min(9,moves[src].projectile_frame) if dst.startswith('air_') else moves[src].projectile_frame);poses[dst]=[animation(dst,u) for u in (0,.5,1)]
    poses['idle']=[dict(GUARD,lean=5+i) for i in (0,1,0,-1)]
    rig=dict(neji_sprite=True,hinata_variant=True,skin=(233,197,176),hair=(32,38,84),hair_style='aizen',eye=(231,228,242),torso=(205,196,232),under=(224,224,230),belt=(108,106,132),arm_up=(224,224,230),arm_lo=(205,196,232),leg_up=(90,102,160),leg_lo=(104,112,176),boot=(34,40,62),glove=None,armor=None,aura=(165,200,255),canvas_w=220,scale=1.0)
    return CharacterData('hinata','Hinata Hyuga','Naruto','Byakugan · Punho Suave',accent=(174,164,255),max_health=2780,walk_speed=166,dash_speed=450,jump_velocity=490,moves=moves,rig=rig,poses=poses)

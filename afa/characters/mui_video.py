"""Recriação procedural das sequências da referência de vídeo (40–130 s)."""
from dataclasses import replace
from attacks import ProjectileData

# Quantidades de acertos observadas; comandos adaptados ao teclado do AFA.
RUSHES = {'hv':7,'sk':5,'ult':10,'f_hv':4,'f_sp':3,'f_sk':7,'f_ult':20,'cr_ult':21,'air_hv':5,'air_sk':7,'air_sk_ult':22,'sk_ult':29,'sp_ult':68,'air_sp_ult':22}
BEAM_PHASE = {'sp_ult':32,'air_sp_ult':11,'air_sk_ult':11}
ORB_PHASE = {'sk_ult':10}
BLUE=( (245,255,255),(25,152,255) )

def install(moves,poses):
    def rush(slot,count):
        m=moves[slot]; gap=3 if count>=20 else 5
        aerial=slot.startswith('air_'); start=9 if count>=20 else 5
        moves[slot]=replace(m,name={ 'hv':'Barragem de sete punhos','sk':'Dança relâmpago de cinco chutes','ult':'Combo ascendente — 10 acertos','f_ult':'Rajada invisível — 20 acertos','cr_ult':'Reflexos prateados — 21 acertos','sk_ult':'Esfera prateada — 29 acertos','sp_ult':'Last Arc Finish — 68 acertos','air_sp_ult':'Kamehameha diagonal — 22 acertos','air_sk_ult':'Combo aéreo — 22 acertos'}.get(slot,m.name),startup=start,active=count*gap,recovery=15 if count<20 else 24,rehit=gap,damage=18 if count>=20 else 29,hitbox=(-10,96,110,88),hitstun=19,blockstun=12,hitstop=1,knockback=330,block_knockback=22,launch=(350,-190 if aerial else 200),knockdown=True,move_vx=0,move_window=None,teleport=None,projectile=None,hover_air=aerial,invuln=(0,start+count*gap-1) if count>=20 else None,flash=False,shake=.25,scaling_floor=.42,spark='medium')
    for slot,n in RUSHES.items(): rush(slot,n)
    pressure=ProjectileData(name='Onda de pressão branca',damage=38,speed=980,size=(160,30),spawn=(45,52),lifetime=32,power=4,kind='beam',colors=((255,255,255),(190,225,255)),rehit=3,hitstun=16,knockback=16,hitstop=2,spark='heavy',shake=.45)
    kame=ProjectileData(name='Kamehameha azul',damage=43,speed=0,size=(1280,100),spawn=(35,45),lifetime=44,power=8,kind='beam',colors=BLUE,extend_speed=76800,rehit=4,hitstop=2,hitstun=20,knockback=30,knockdown=True,launch=(340,170),spark='heavy',shake=.65)
    moves['sp']=replace(moves['sp'],name=pressure.name,hitbox=None,damage=0,projectile=pressure,projectile_frame=8,startup=8,active=1,recovery=16,move_vx=0,teleport=None,invuln=None)
    moves['cr_sp']=replace(moves['cr_sp'],name=kame.name,hitbox=None,damage=0,projectile=kame,projectile_frame=14,startup=14,active=1,recovery=46,move_vx=0,teleport=None)
    moves['air_sp']=replace(moves['air_sp'],projectile=replace(moves['air_sp'].projectile,colors=BLUE,size=(130,65),speed=400,vy=440),name='Kamehameha aéreo')
    # Especiais de passagem rápida, mantendo a pose relaxada fora do ataque.
    moves['cr_sk']=replace(moves['cr_sk'],name='Investida azul ascendente',move_vx=570,move_window=(0,10),startup=5,active=9,recovery=13)
    moves['throw']=replace(moves['throw'],name='Desvio e contra-ataque instantâneo',startup=3,active=6,recovery=12)
    # Cadências próprias sem alterar a quantidade de acertos.
    moves['hv']=replace(moves['hv'],startup=5,recovery=12,launch=(285,145))
    moves['sk']=replace(moves['sk'],startup=8,recovery=19,launch=(390,110))
    moves['ult']=replace(moves['ult'],startup=11,recovery=23,launch=(190,350))
    guard=dict(lean=3,arm_f=(32,115),arm_b=(-12,80),leg_f=(19,3),leg_b=(-22,-4),mui_aura=False)
    prep=dict(guard,lean=-10,arm_f=(32,155),arm_b=(25,130))
    jab=dict(guard,lean=22,arm_f=(90,90),arm_b=(25,140),stretch_f=1.22)
    cross=dict(guard,lean=16,arm_b=(90,90),arm_f=(28,130),stretch_b=1.22)
    kick=dict(guard,lean=-20,leg_f=(91,91),leg_b=(-12,0),arm_f=(22,110))
    rise=dict(guard,lean=8,arm_f=(145,160),leg_f=(40,-15),arm_b=(25,110))
    low_punch=dict(jab,hip=(3,2),lean=30,arm_f=(67,72),arm_b=(12,140))
    high_punch=dict(cross,lean=10,arm_b=(108,112),arm_f=(26,140))
    punch_finish=dict(jab,lean=29,stretch_f=1.40,fist_f=5.1,arm_f=(94,94))
    low_kick=dict(kick,lean=-8,leg_f=(55,67),leg_b=(-18,-6))
    back_kick=dict(kick,lean=-28,leg_f=(14,-7),leg_b=(89,94),arm_b=(15,140))
    high_kick=dict(kick,lean=-28,leg_f=(125,135),leg_b=(-13,0))
    knee=dict(guard,lean=13,leg_f=(119,-14),leg_b=(-24,-4),arm_f=(65,130))
    kick_finish=dict(kick,lean=-33,leg_f=(102,105),stretch_lf=1.15,arm_f=(-15,80),arm_b=(15,135))
    palm=dict(jab,lean=28,arm_f=(105,109),fist_f=3.1,arm_b=(-6,110))
    rising_finish=dict(rise,lean=-9,arm_f=(159,175),arm_b=(25,130),leg_f=(48,8),fist_f=5.2)
    distinct={
        'hv':[prep,jab,cross,low_punch,high_punch,jab,cross,punch_finish,guard],
        'sk':[dict(prep,lean=-22,leg_f=(54,-28)),low_kick,back_kick,high_kick,knee,kick_finish,guard],
        'ult':[dict(prep,hip=(1,3),lean=19,leg_f=(58,-32),leg_b=(-42,20)),palm,knee,cross,low_punch,back_kick,jab,knee,high_punch,rise,rising_finish,guard],
    }
    for slot,m in moves.items():
        if slot=='idle':continue
        air=slot.startswith('air_')
        if slot in distinct: seq=distinct[slot]
        elif slot in RUSHES: seq=[prep,jab,cross,kick,rise,guard]
        elif slot in ('sp','cr_sp','air_sp'): seq=[prep,dict(guard,lean=15,arm_f=(87,90),arm_b=(85,90)),dict(guard,lean=15,arm_f=(87,90),arm_b=(85,90)),guard]
        elif slot in ('lk','f_lk','cr_lk','air_lk','cr_sk','air_d_hv'):seq=[prep,kick,kick,guard]
        else:seq=[prep,jab,rise,guard]
        poses[slot]=[dict(p,ground=not air) for p in seq]

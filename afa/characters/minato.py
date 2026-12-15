"""Minato: Flying Raijin, marked kunai, Rasengan and chakra cloak."""
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import (
    CharacterData,
    light_punch, light_kick, heavy,
    crouch_light_punch, crouch_light_kick, crouch_heavy,
    air_light_punch, air_light_kick, air_heavy, throw,
)

GOLD=((255,255,218),(255,201,35))
BLUE=((239,255,255),(45,177,255))
RED=((255,237,154),(255,69,36))


def build():
    moves={}; poses={}
    rig=dict(
        char_id="minato", enhanced_sprite_pack=True, minato_sprite=True,
        skin=(218,184,154), hair=(237,196,43), vest=(99,132,88),
        shirt=(25,65,109), pants=(23,56,94), glove=(25,49,86),
        boot=(30,47,74), canvas_w=196,
    )
    chakra_rig=dict(
        rig,
        minato_chakra=True, minato_kurama=True,
        skin=(255,224,156), hair=(255,226,121), vest=(255,177,72),
        shirt=(236,112,52), pants=(244,135,58), glove=(246,150,75),
        boot=(255,229,201), chakra_glow=((255,255,220),(255,185,54),(255,90,24)),
    )

    idle=dict(lean=2, arm_f=(42,136), arm_b=(8,108), leg_f=(18,8), leg_b=(-14,-6), minato_fx='none', minato_power=0.0)
    poses['idle']=[dict(idle, hip=(0, i)) for i in (0,0.8,0,-0.8)]

    normal=[
        ('lp',light_punch,'Kunai rápido'),('lk',light_kick,'Chute relâmpago'),('hv',heavy,'Corte dourado'),
        ('f_lp',light_punch,'Investida rápida'),('f_lk',light_kick,'Chute em avanço'),('f_hv',heavy,'Corte ascendente'),
        ('cr_lp',crouch_light_punch,'Kunai baixo'),('cr_lk',crouch_light_kick,'Rasteira'),('cr_hv',crouch_heavy,'Ascensão relâmpago'),
        ('air_lp',air_light_punch,'Kunai aéreo'),('air_lk',air_light_kick,'Chute aéreo'),('air_hv',air_heavy,'Corte aéreo'),('air_d_hv',air_heavy,'Mergulho relâmpago')
    ]
    for slot,fn,name in normal:
        air=slot.startswith('air'); low=slot.startswith('cr'); kick='lk' in slot; strong='hv' in slot
        moves[slot]=fn(name=name,move_vx=122 if slot.startswith('f_') else 45)
        base=dict(idle,ground=not air)
        if air:
            base.update(ground=False, hip=(0,0), leg_f=(38,18), leg_b=(-24,-14), lean=-4)
        if low:
            base.update(hip=(0,0), leg_f=(84,-46), leg_b=(52,-72), lean=16)
        wind=dict(base, arm_f=(18,150), arm_b=(24,124), lean=-10)
        strike=dict(base, lean=18, minato_fx='slash', minato_power=1.0, arm_f=(92,90), arm_b=(22,128))
        if kick:
            strike.update(lean=-16, leg_f=(108,92), leg_b=(-18,-6), arm_f=(40,138), arm_b=(8,110), minato_fx='none')
        if strong:
            strike.update(arm_f=(124,142), arm_b=(-10,80), minato_power=1.38)
        if slot in ('f_lp','f_hv'):
            strike.update(lean=24, leg_f=(36,8), leg_b=(-34,-14), arm_b=(-16,62))
        if slot == 'f_lk':
            strike.update(leg_f=(118,100), leg_b=(-26,-18), lean=-20)
        if slot == 'cr_hv':
            strike.update(leg_f=(68,-12), leg_b=(35,-54), arm_f=(118,128), minato_fx='flash')
        if slot == 'air_hv':
            strike.update(ground=False, lean=14, leg_f=(56,26), leg_b=(-44,-24), arm_f=(126,118), minato_fx='slash')
        if slot == 'air_d_hv':
            strike.update(ground=False, lean=24, leg_f=(76,104), leg_b=(-20,6), arm_f=(108,80), arm_b=(-22,60), minato_fx='flash')
        poses[slot]=[base, wind, strike, dict(strike, minato_power=max(0.6, strike.get('minato_power',1.0)*0.8)), base]

    def proj(style,damage,speed,size,spawn,**kw):
        return ProjectileData(
            name='minato:'+style, damage=damage, speed=speed, size=size, spawn=spawn,
            colors=BLUE if style in ('rasengan','chakra') else GOLD, **kw
        )

    def special(slot,name,fx,damage,*,cost=25,tele=False,air=False,low=False,projectile=None,ultimate=False,red=False):
        start=15 if ultimate else 9
        active=24 if ultimate else 7
        rec=22 if ultimate else 13
        hit=(8,91,100,91) if ultimate else (10,76,66,68)
        if low:
            hit=(5,49,80,49)
        moves[slot]=AttackData(
            name=name, startup=start, active=active, recovery=rec,
            damage=damage if projectile is None else 0,
            hitbox=hit if projectile is None else None,
            cost=cost,
            teleport=(start-2,36.) if tele else None,
            invuln=(0,start+3) if tele else None,
            move_vx=0 if projectile else 118,
            move_window=(start,start+active),
            projectile=projectile, projectile_frame=start,
            hitstun=23 if not ultimate else 30, blockstun=16,
            knockback=95 if ultimate else 180,
            hitstop=8, rehit=6 if ultimate and not projectile else 0,
            knockdown=not ultimate, launch=None if ultimate else (170,135),
            spark='ultimate' if ultimate else 'heavy', shake=.95 if ultimate else .4,
            flash=ultimate, hover_air=air, land_lag=7,
            cancels=() if ultimate else ('ult','sp_ult','sk_ult'),
            temp_rig=dict(chakra_rig) if red else None,
        )
        base=dict(idle,ground=not air)
        if air:
            base.update(ground=False, hip=(0,0), leg_f=(34,18), leg_b=(-24,-14))
        if low:
            base.update(leg_f=(84,-46), leg_b=(52,-72), lean=18)
        prep=dict(base, lean=-12, arm_f=(44,148), arm_b=(22,128), minato_fx=fx, minato_power=.38)
        hitpose=dict(base, lean=24, arm_f=(92,90), arm_b=(-30,22), leg_f=(42,12), leg_b=(-38,-18), minato_fx=fx, minato_power=1.45 if ultimate else 1.0)
        recoil=dict(hitpose, lean=10, arm_f=(110,120), arm_b=(-20,58), minato_power=.72 if not ultimate else 1.0)
        poses[slot]=[base,prep,dict(prep,minato_power=.72),hitpose,recoil,dict(recoil,minato_power=.42),base]

    kunai=proj('kunai',65,665,(32,18),(35,56),lifetime=74,power=3)
    airkunai=replace(kunai,vy=180,spawn=(32,46))
    seal=proj('seal',100,0,(126,104),(50,48),lifetime=38,power=5,rehit=10,hitstun=22,knockback=65)
    burst=proj('rasengan',250,0,(170,150),(55,60),lifetime=32,power=8,rehit=8,hitstun=24,knockback=80,spark='ultimate',shake=.75)
    chakra=proj('chakra',300,0,(236,188),(70,80),lifetime=42,power=9,rehit=8,hitstun=26,knockback=70,spark='ultimate',shake=1.1)

    special('sp','Kunai Hiraishin','kunai',0,projectile=kunai)
    special('sk','Hiraishin: relâmpago amarelo','flash',112,tele=True)
    special('ult','Rasengan: relâmpago amarelo','rasengan',240,cost=100,tele=True,ultimate=True,projectile=burst)
    special('f_sp','Rasengan em avanço','rasengan',132,tele=True)
    special('f_sk','Hiraishin: corte instantâneo','slash',118,tele=True)
    special('f_ult','Hiraishin: sequência relâmpago','flash',115,cost=100,tele=True,ultimate=True)
    special('cr_sp','Kunai baixa','kunai',0,low=True,projectile=replace(kunai,spawn=(28,22)))
    special('cr_sk','Fórmula de selamento','seal',0,low=True,projectile=seal)
    special('cr_ult','Grande selo Hiraishin','seal',0,cost=100,low=True,tele=True,ultimate=True,projectile=replace(seal,damage=220,size=(186,150),spawn=(40,65)))
    special('air_sp','Kunai aérea','kunai',0,air=True,projectile=airkunai)
    special('air_sk','Hiraishin aéreo','flash',125,air=True,tele=True)
    special('air_ult','Rasengan aéreo','rasengan',0,cost=100,air=True,tele=True,ultimate=True,projectile=burst)
    special('sp_ult','Modo chakra: Rasengan colossal','chakra',0,cost=100,tele=True,ultimate=True,red=True,projectile=chakra)
    special('sk_ult','Modo chakra: Hiraishin frenético','chakra',105,cost=100,tele=True,ultimate=True,red=True)
    special('air_sp_ult','Modo chakra: Rasengan aéreo','chakra',0,cost=100,air=True,tele=True,ultimate=True,red=True,projectile=chakra)
    special('air_sk_ult','Modo chakra: mergulho','chakra',110,cost=100,air=True,tele=True,ultimate=True,red=True)
    moves['throw']=throw(name='Marca do relâmpago',damage=110)

    base_idle=dict(idle, ground=True)
    crouch_idle=dict(idle, ground=True, leg_f=(84,-46), leg_b=(52,-72), lean=16)
    air_idle=dict(idle, ground=False, hip=(0,0), leg_f=(34,16), leg_b=(-22,-12))

    poses['sp']=[
        base_idle,
        dict(base_idle, lean=-8, arm_f=(18,154), arm_b=(26,128), minato_fx='kunai', minato_power=.2),
        dict(base_idle, lean=10, arm_f=(88,102), arm_b=(-10,84), leg_f=(28,4), minato_fx='kunai', minato_power=.55),
        dict(base_idle, lean=16, arm_f=(112,86), arm_b=(-28,60), leg_f=(36,8), minato_fx='kunai', minato_power=.85),
        dict(base_idle, lean=6, arm_f=(72,118), arm_b=(0,104)),
        base_idle,
    ]
    poses['cr_sp']=[
        crouch_idle,
        dict(crouch_idle, arm_f=(18,154), arm_b=(18,128), minato_fx='kunai', minato_power=.2),
        dict(crouch_idle, lean=24, arm_f=(82,98), arm_b=(-8,72), minato_fx='kunai', minato_power=.7),
        dict(crouch_idle, lean=12, arm_f=(100,88), arm_b=(-18,62), minato_fx='kunai', minato_power=.95),
        crouch_idle,
    ]
    poses['air_sp']=[
        air_idle,
        dict(air_idle, arm_f=(24,150), arm_b=(18,126), minato_fx='kunai', minato_power=.25),
        dict(air_idle, lean=12, leg_f=(48,30), leg_b=(-30,-20), arm_f=(96,92), arm_b=(-14,72), minato_fx='kunai', minato_power=.82),
        dict(air_idle, lean=4, arm_f=(114,100), arm_b=(-18,46), minato_fx='kunai', minato_power=.55),
        air_idle,
    ]
    poses['sk']=[
        base_idle,
        dict(base_idle, lean=-14, arm_f=(38,154), arm_b=(16,126), minato_fx='flash', minato_power=.35),
        dict(base_idle, lean=20, arm_f=(94,88), arm_b=(-36,34), leg_f=(46,14), leg_b=(-46,-24), minato_fx='flash', minato_power=1.0),
        dict(base_idle, lean=28, arm_f=(124,76), arm_b=(-28,50), leg_f=(54,18), minato_fx='slash', minato_power=1.18),
        dict(base_idle, lean=10, arm_f=(96,122), arm_b=(-18,72), minato_fx='flash', minato_power=.5),
        base_idle,
    ]
    poses['f_sk']=[
        base_idle,
        dict(base_idle, lean=-16, arm_f=(32,154), arm_b=(12,130), minato_fx='flash', minato_power=.4),
        dict(base_idle, lean=24, arm_f=(104,86), arm_b=(-42,24), leg_f=(58,18), leg_b=(-50,-26), minato_fx='flash', minato_power=1.0),
        dict(base_idle, lean=32, arm_f=(126,78), arm_b=(-32,44), leg_f=(64,20), leg_b=(-44,-16), minato_fx='slash', minato_power=1.2),
        dict(base_idle, lean=14, arm_f=(110,116), arm_b=(-22,68), minato_fx='slash', minato_power=.65),
        base_idle,
    ]
    poses['f_sp']=[
        base_idle,
        dict(base_idle, lean=-12, arm_f=(20,148), arm_b=(24,124), minato_fx='rasengan', minato_power=.35),
        dict(base_idle, lean=10, arm_f=(52,120), arm_b=(4,108), minato_fx='rasengan', minato_power=.72),
        dict(base_idle, lean=26, arm_f=(96,84), arm_b=(-26,60), leg_f=(60,18), leg_b=(-44,-20), minato_fx='rasengan', minato_power=1.05),
        dict(base_idle, lean=14, arm_f=(118,82), arm_b=(-16,86), leg_f=(38,10), minato_fx='rasengan', minato_power=.72),
        base_idle,
    ]
    poses['ult']=[
        base_idle,
        dict(base_idle, lean=-10, arm_f=(24,148), arm_b=(20,126), minato_fx='rasengan', minato_power=.45),
        dict(base_idle, lean=2, arm_f=(46,126), arm_b=(8,110), minato_fx='rasengan', minato_power=.85),
        dict(base_idle, lean=22, arm_f=(88,88), arm_b=(-28,52), leg_f=(44,14), leg_b=(-36,-16), minato_fx='rasengan', minato_power=1.25),
        dict(base_idle, lean=30, arm_f=(122,80), arm_b=(-20,76), leg_f=(56,20), leg_b=(-40,-14), minato_fx='rasengan', minato_power=1.55),
        dict(base_idle, lean=14, arm_f=(110,110), arm_b=(-10,92), minato_fx='flash', minato_power=.6),
        base_idle,
    ]
    poses['air_ult']=[
        air_idle,
        dict(air_idle, arm_f=(24,150), arm_b=(18,128), minato_fx='rasengan', minato_power=.45),
        dict(air_idle, lean=-8, leg_f=(24,12), leg_b=(-16,-6), arm_f=(48,122), arm_b=(10,104), minato_fx='rasengan', minato_power=.78),
        dict(air_idle, lean=16, leg_f=(68,36), leg_b=(-36,-18), arm_f=(90,90), arm_b=(-18,56), minato_fx='rasengan', minato_power=1.18),
        dict(air_idle, lean=26, leg_f=(58,84), leg_b=(-28,10), arm_f=(120,82), arm_b=(-22,62), minato_fx='rasengan', minato_power=1.55),
        air_idle,
    ]
    poses['cr_sk']=[
        crouch_idle,
        dict(crouch_idle, arm_f=(36,152), arm_b=(24,126), minato_fx='seal', minato_power=.38),
        dict(crouch_idle, lean=10, arm_f=(58,132), arm_b=(12,112), minato_fx='seal', minato_power=.72),
        dict(crouch_idle, lean=18, arm_f=(86,100), arm_b=(-8,86), minato_fx='seal', minato_power=1.1),
        dict(crouch_idle, lean=6, arm_f=(72,118), minato_fx='seal', minato_power=.65),
        crouch_idle,
    ]
    poses['cr_ult']=[
        crouch_idle,
        dict(crouch_idle, arm_f=(30,152), arm_b=(24,126), minato_fx='seal', minato_power=.45),
        dict(crouch_idle, lean=8, arm_f=(48,134), arm_b=(8,114), minato_fx='seal', minato_power=.85),
        dict(crouch_idle, lean=18, arm_f=(80,104), arm_b=(-10,86), minato_fx='seal', minato_power=1.18),
        dict(crouch_idle, lean=12, arm_f=(100,98), arm_b=(-18,74), minato_fx='seal', minato_power=1.55),
        dict(crouch_idle, minato_fx='flash', minato_power=.6),
        crouch_idle,
    ]
    poses['f_ult']=[
        base_idle,
        dict(base_idle, lean=-14, arm_f=(30,152), arm_b=(18,126), minato_fx='flash', minato_power=.4),
        dict(base_idle, lean=24, arm_f=(98,88), arm_b=(-34,34), leg_f=(50,16), leg_b=(-46,-24), minato_fx='flash', minato_power=1.05),
        dict(base_idle, lean=28, arm_f=(126,76), arm_b=(-30,48), leg_f=(64,20), leg_b=(-52,-28), minato_fx='slash', minato_power=1.18),
        dict(base_idle, lean=20, arm_f=(96,86), arm_b=(-18,66), leg_f=(32,8), minato_fx='flash', minato_power=1.0),
        dict(base_idle, lean=30, arm_f=(128,78), arm_b=(-32,46), leg_f=(68,22), leg_b=(-42,-16), minato_fx='slash', minato_power=1.25),
        dict(base_idle, lean=10, arm_f=(108,112), arm_b=(-16,72), minato_fx='flash', minato_power=.62),
        base_idle,
    ]
    poses['sp_ult']=[
        base_idle,
        dict(base_idle, lean=-12, arm_f=(22,148), arm_b=(20,126), minato_fx='chakra', minato_power=.48),
        dict(base_idle, lean=0, arm_f=(46,124), arm_b=(8,108), minato_fx='chakra', minato_power=.92),
        dict(base_idle, lean=18, arm_f=(84,94), arm_b=(-24,56), leg_f=(40,12), leg_b=(-34,-16), minato_fx='chakra', minato_power=1.18),
        dict(base_idle, lean=26, arm_f=(116,84), arm_b=(-18,84), leg_f=(56,20), minato_fx='chakra', minato_power=1.55),
        dict(base_idle, lean=12, arm_f=(104,112), arm_b=(-8,92), minato_fx='chakra', minato_power=.84),
        base_idle,
    ]
    poses['sk_ult']=[
        base_idle,
        dict(base_idle, lean=-14, arm_f=(34,152), arm_b=(20,128), minato_fx='chakra', minato_power=.42),
        dict(base_idle, lean=22, arm_f=(96,88), arm_b=(-34,34), leg_f=(50,16), leg_b=(-48,-24), minato_fx='flash', minato_power=1.0),
        dict(base_idle, lean=28, arm_f=(126,76), arm_b=(-30,46), leg_f=(64,20), leg_b=(-52,-28), minato_fx='chakra', minato_power=1.18),
        dict(base_idle, lean=18, arm_f=(92,88), arm_b=(-16,66), leg_f=(30,6), minato_fx='flash', minato_power=1.0),
        dict(base_idle, lean=30, arm_f=(128,78), arm_b=(-30,46), leg_f=(68,24), leg_b=(-42,-14), minato_fx='chakra', minato_power=1.28),
        dict(base_idle, lean=10, arm_f=(108,112), arm_b=(-12,72), minato_fx='chakra', minato_power=.62),
        base_idle,
    ]
    poses['air_sk']=[
        air_idle,
        dict(air_idle, arm_f=(30,152), arm_b=(18,126), minato_fx='flash', minato_power=.32),
        dict(air_idle, lean=18, leg_f=(52,34), leg_b=(-34,-18), arm_f=(96,90), arm_b=(-26,48), minato_fx='flash', minato_power=1.0),
        dict(air_idle, lean=24, leg_f=(64,76), leg_b=(-20,0), arm_f=(122,80), arm_b=(-18,62), minato_fx='slash', minato_power=1.16),
        dict(air_idle, lean=10, arm_f=(96,116), arm_b=(-12,68), minato_fx='flash', minato_power=.52),
        air_idle,
    ]
    poses['air_sp_ult']=[
        air_idle,
        dict(air_idle, arm_f=(24,148), arm_b=(18,126), minato_fx='chakra', minato_power=.5),
        dict(air_idle, lean=-8, arm_f=(48,122), arm_b=(10,104), minato_fx='chakra', minato_power=.92),
        dict(air_idle, lean=16, leg_f=(66,34), leg_b=(-36,-18), arm_f=(90,90), arm_b=(-18,56), minato_fx='chakra', minato_power=1.2),
        dict(air_idle, lean=26, leg_f=(58,84), leg_b=(-28,10), arm_f=(120,82), arm_b=(-22,62), minato_fx='chakra', minato_power=1.58),
        air_idle,
    ]
    poses['air_sk_ult']=[
        air_idle,
        dict(air_idle, arm_f=(30,152), arm_b=(18,126), minato_fx='chakra', minato_power=.45),
        dict(air_idle, lean=14, leg_f=(48,28), leg_b=(-32,-18), arm_f=(96,90), arm_b=(-26,48), minato_fx='flash', minato_power=1.0),
        dict(air_idle, lean=28, leg_f=(74,98), leg_b=(-16,10), arm_f=(122,78), arm_b=(-16,64), minato_fx='chakra', minato_power=1.2),
        dict(air_idle, lean=18, leg_f=(48,62), leg_b=(-18,-4), arm_f=(96,108), arm_b=(-10,76), minato_fx='flash', minato_power=.68),
        air_idle,
    ]

    # Alternating airborne approaches and sweeping gold strokes visible in the video.
    for slot in ('f_ult','sk_ult','air_sk_ult'):
        base=air_idle if slot.startswith('air') else base_idle
        keys=[base,dict(base,lean=-9,arm_f=(26,148),arm_b=(8,110),minato_fx='charge',minato_power=.65)]
        for j in range(4):
            keys += [dict(base,lean=46,arm_f=(-24,38),arm_b=(-75,-48),leg_f=(47,-20),leg_b=(-62,-37),minato_fx='flash',minato_power=1.0),
                     dict(base,lean=14 if j%2 else -18,arm_f=(98,112) if j%2 else (150,106),arm_b=(-35,58),leg_f=(65,31) if j%2 else (20,-12),leg_b=(-36,-21),minato_fx='slash',minato_power=1.35)]
        keys += [dict(base,lean=14,arm_f=(85,90),minato_fx='flash',minato_power=.5),base]
        poses[slot]=keys
    for slot in ('ult','f_sp','air_ult','sp_ult','air_sp_ult'):
        seq=poses[slot]
        for j,k in enumerate(seq):
            if k.get('minato_fx')=='chakra': k['minato_fx']='rasengan'
            if 0<j<len(seq)-1 and j<=2: k.update(arm_f=(26,147),arm_b=(42,137),minato_power=.35+.35*j)
            elif j>=3 and j<len(seq)-1: k.update(arm_f=(88,88),arm_b=(-42,-12),lean=40 if j==3 else 25,leg_f=(50,6),leg_b=(-55,-24))
    # Keep the phase continuous when interpolating pose keyframes.
    for slot,seq in poses.items():
        for j,k in enumerate(seq): k['minato_phase']=j*5.0

    for dst,src in [('il_ult','sp_ult'),('air_il_ult','air_sp_ult'),('d_air_hv','air_d_hv')]:
        moves[dst]=replace(moves[src]); poses[dst]=poses[src]

    return CharacterData(
        id='minato', name='Minato Namikaze', anime='Naruto',
        title='Relâmpago Amarelo de Konoha', accent=(255,207,60),
        walk_speed=182, back_speed=154, dash_speed=520, dash_frames=13,
        jump_velocity=490, max_health=3200,
        moves=moves, poses=poses, rig=rig,
        ai={'preferred_range':112,'aggression':1.28,'fireball_weight':.9},
    )

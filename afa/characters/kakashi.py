
"""Kakashi Hatake — kit inspirado no vídeo com taijutsu, kunais e várias técnicas de raiton."""
from dataclasses import replace

from attacks import AttackData, ProjectileData
from characters.base import CharacterData


def P(**kw):
    return kw


GUARD = dict(lean=8, arm_f=(38, 138), arm_b=(-20, 120), leg_f=(26, -10), leg_b=(-28, -10))
POSE = {
    'guard': GUARD,
    'jab': dict(GUARD, lean=15, arm_f=(86, 100), arm_b=(16, 132)),
    'cross': dict(GUARD, lean=20, arm_f=(24, 144), arm_b=(88, 96)),
    'hook': dict(GUARD, lean=16, arm_f=(74, 114), arm_b=(-8, 132)),
    'kick': dict(GUARD, lean=-16, leg_f=(98, 98), arm_f=(30, 126)),
    'round': dict(GUARD, lean=-22, leg_f=(128, 124), arm_b=(-36, 96)),
    'rise': dict(GUARD, lean=-8, arm_f=(146, 160), leg_f=(34, -8)),
    'low': dict(GUARD, lean=34, hip=(4, 8), leg_f=(70, 66), leg_b=(-42, -18), arm_f=(64, 94)),
    'sweep': dict(GUARD, lean=40, hip=(5, 9), leg_f=(78, 78), leg_b=(-34, -18), arm_f=(84, 84)),
    'dash': dict(GUARD, lean=42, hip=(6, 5), leg_f=(52, -24), leg_b=(-50, -22), arm_f=(8, 34), arm_b=(-48, 26)),
    'cast': dict(GUARD, lean=4, arm_f=(52, 154), arm_b=(-20, 104)),
    'seal': dict(GUARD, lean=2, arm_f=(44, 126), arm_b=(38, 124)),
    'charge': dict(GUARD, lean=-10, arm_f=(18, 50), arm_b=(-12, 110), leg_f=(18, -10), leg_b=(-36, -6)),
    'slash': dict(GUARD, lean=12, arm_f=(112, 80), arm_b=(24, 132)),
    'slam': dict(GUARD, lean=38, arm_f=(66, 44), arm_b=(54, 60), leg_f=(40, -10)),
    'air_cast': dict(GUARD, ground=False, lean=-4, arm_f=(126, 162), arm_b=(10, 118)),
}

LIGHTNING = ((238, 250, 255), (72, 166, 255))
STEEL = ((240, 244, 248), (82, 92, 118))
EARTH = ((228, 208, 166), (100, 80, 58))
DOG = ((236, 242, 255), (70, 155, 255))


def build():
    moves = {}
    poses = {}

    kunai = ProjectileData(
        name='kakashi:kunai:Kunai', damage=74, speed=620.0, size=(54, 18), spawn=(40, 48),
        lifetime=94, power=3, kind='beam', colors=STEEL, hitstun=20, blockstun=14,
        knockback=165, block_knockback=150, hitstop=7, spark='medium')

    lightning_blade = ProjectileData(
        name='kakashi:blade:Lightning Blade', damage=128, speed=420.0, size=(96, 58), spawn=(44, 46),
        lifetime=72, power=6, kind='beam', colors=LIGHTNING, hitstun=26, blockstun=17,
        knockback=255, block_knockback=235, hitstop=12, spark='heavy', shake=0.55,
        launch=(290, 195), knockdown=True, flash=True)

    raiden = ProjectileData(
        name='kakashi:raiden:Raiden', damage=136, speed=470.0, size=(132, 48), spawn=(42, 52),
        lifetime=88, power=7, kind='beam', colors=LIGHTNING, hitstun=28, blockstun=18,
        knockback=278, block_knockback=248, hitstop=13, spark='heavy', shake=0.60,
        launch=(310, 205), knockdown=True, flash=True)

    hounds = ProjectileData(
        name='kakashi:hounds:Ninken', damage=32, speed=0.0, size=(170, 120), spawn=(0, 0),
        lifetime=56, power=8, kind='ball', colors=DOG, rehit=5, hitstun=18, blockstun=12,
        knockback=8, block_knockback=6, hitstop=2, spark='heavy', shake=0.35,
        scaling_floor=0.50, launch=(245, 150), knockdown=True)

    beast = ProjectileData(
        name='kakashi:beast:Lightning Beast Tracking Fang', damage=310, speed=300.0, size=(220, 128), spawn=(48, 54),
        lifetime=96, power=9, kind='ball', colors=LIGHTNING, hitstun=40, blockstun=26,
        knockback=375, block_knockback=340, hitstop=19, spark='ultimate', shake=0.95,
        launch=(390, 255), knockdown=True, flash=True, scaling_floor=0.58, chip=0.16)

    field = ProjectileData(
        name='kakashi:field:Raikiri Burst', damage=28, speed=0.0, size=(168, 250), spawn=(0, 0),
        lifetime=64, power=9, kind='beam', colors=LIGHTNING, rehit=4, hitstun=19, blockstun=13,
        knockback=10, block_knockback=6, hitstop=2, spark='ultimate', shake=0.70,
        scaling_floor=0.48, flash=True, launch=(320, 220), knockdown=True)

    mud_wall = ProjectileData(
        name='kakashi:mud:Earth Wall', damage=26, speed=0.0, size=(132, 210), spawn=(0, 0),
        lifetime=44, power=6, kind='beam', colors=EARTH, rehit=6, hitstun=16, blockstun=12,
        knockback=6, block_knockback=4, hitstop=2, spark='medium', shake=0.25, scaling_floor=0.55)

    def add(slot, name, seq, count=1, gap=5, damage=62, cost=0, start=6,
            recovery=13, advance=0, launch=None, low=False, air=False, reach=82,
            invuln=None, teleport=None, level=None, hit_h=None):
        active = (count - 1) * gap + (1 if count > 1 else 5)
        lvl = level or ('low' if low else 'overhead' if air else 'mid')
        h_top = 54 if low else (76 if air else 88)
        h_box = hit_h or (40 if low else (54 if air else 72))
        moves[slot] = AttackData(
            name=name,
            startup=start,
            active=active,
            recovery=recovery,
            damage=damage,
            hitbox=(-8, h_top, reach, h_box),
            level=lvl,
            hitstun=22 if not launch else 24,
            blockstun=14,
            knockback=270 if launch else 150,
            block_knockback=20 if count > 1 else 88,
            hitstop=2 if count > 1 else 7,
            rehit=gap if count > 1 else 0,
            move_vx=advance,
            move_window=(0, start + 2) if advance else None,
            launch=launch,
            knockdown=bool(launch),
            cost=cost,
            hover_air=air,
            invuln=invuln,
            teleport=teleport,
            spark='heavy' if launch or damage >= 100 else 'medium',
            shake=.50 if launch else .2,
            cancels=('hv', 'sp', 'sk', 'ult') if slot in ('lp', 'lk', 'f_lp', 'f_lk', 'cr_lp', 'cr_lk') else (),
            scaling_floor=.66,
        )
        poses[slot] = [dict(POSE[k], ground=not air) for k in ['guard'] + seq + ['guard']]

    def shoot(slot, name, proj, seq=('cast', 'cast'), cost=20, start=10, air=False, recovery=None):
        moves[slot] = AttackData(
            name=name,
            startup=start,
            active=1,
            recovery=(proj.lifetime + 4) if proj.speed == 0 else (recovery if recovery is not None else 18),
            damage=0,
            hitbox=None,
            projectile=proj,
            projectile_frame=start,
            cost=cost,
            hover_air=air,
            spark='heavy' if cost >= 60 else 'medium',
            scaling_floor=.60,
        )
        poses[slot] = [dict(POSE[k], ground=not air) for k in ['guard'] + list(seq) + ['guard']]

    add('lp', 'Corte leve', ['jab'], damage=38, start=4, reach=54)
    add('lk', 'Chute pesado', ['kick'], damage=66, start=6, reach=72)
    add('hv', 'Combo do Kakashi', ['jab', 'cross', 'hook', 'kick', 'rise'], count=5, gap=5, damage=32, launch=(250, 170), reach=92)
    shoot('sp', 'Kunai', kunai, seq=('cast', 'slash'), cost=10, start=8)
    add('sk', 'Raikiri Step', ['charge', 'dash', 'hook'], count=2, gap=7, damage=68, cost=20,
        start=9, recovery=14, advance=255, invuln=(0, 8), teleport=(7, 34), launch=(300, 170), reach=90)
    shoot('ult', 'Lightning Blade', lightning_blade, seq=('charge', 'cast'), cost=55, start=11)

    add('f_lp', 'Entrada veloz', ['dash', 'jab'], damage=46, start=5, advance=360, reach=68)
    add('f_lk', 'Chute em avanço', ['dash', 'kick'], damage=74, start=7, advance=260, reach=82)
    add('f_hv', 'Sequência ascendente', ['cross', 'hook', 'kick', 'rise'], count=4, gap=6, damage=40,
        advance=110, launch=(170, 370), reach=94)
    shoot('f_sp', 'Raiden', raiden, seq=('charge', 'cast', 'cast'), cost=28, start=12)
    add('f_sk', 'Clone Relâmpago', ['charge', 'dash', 'jab', 'cross', 'rise'], count=5, gap=5, damage=30,
        cost=35, start=10, recovery=16, advance=220, invuln=(0, 10), teleport=(8, 38), launch=(280, 175), reach=96)
    shoot('f_ult', 'Lightning Beast Tracking Fang', beast, seq=('charge', 'cast', 'cast'), cost=75, start=16, recovery=24)

    add('cr_lp', 'Poke baixo', ['low'], damage=36, start=4, low=True, reach=56)
    add('cr_lk', 'Rasteira', ['sweep'], damage=58, start=7, low=True, reach=82, launch=(130, 100))
    add('cr_hv', 'Upper guardião', ['low', 'rise'], damage=88, start=8, launch=(120, 370), reach=70)
    shoot('cr_sp', 'Doton: Doryūheki', mud_wall, seq=('seal', 'cast'), cost=18, start=10)
    moves['cr_sk'] = AttackData(name='Foco do Sharingan', startup=5, active=40, recovery=8, damage=0, hitbox=None, spark='light')
    poses['cr_sk'] = [dict(POSE['guard']), dict(POSE['seal']), dict(POSE['seal']), dict(POSE['guard'])]
    shoot('cr_ult', 'Invocação: Ninken', hounds, seq=('seal', 'cast'), cost=65, start=13)

    add('air_lp', 'Toque aéreo', ['jab'], damage=40, start=4, air=True, reach=54)
    add('air_lk', 'Chute aéreo', ['kick'], damage=60, start=5, air=True, reach=70)
    add('air_hv', 'Combo aéreo', ['jab', 'cross', 'kick'], count=3, gap=6, damage=42, air=True, launch=(220, 90), reach=84)
    add('air_d_hv', 'Impacto descendente', ['slam'], damage=100, air=True, start=9, launch=(130, 100), reach=90)
    shoot('air_sp', 'Kunai aéreo', kunai, seq=('air_cast', 'air_cast'), cost=10, start=8, air=True)
    add('air_sk', 'Raikiri Dive', ['charge', 'dash', 'slam'], count=2, gap=8, damage=66, cost=20,
        air=True, start=8, recovery=14, advance=235, invuln=(0, 8), teleport=(7, 34), launch=(250, 90), reach=88)
    shoot('air_ult', 'Raiden aéreo', raiden, seq=('air_cast', 'air_cast'), cost=55, start=11, air=True)

    add('throw', 'Contra-ataque do Sharingan', ['jab', 'cross'], damage=106, start=7, invuln=(0, 8), launch=(280, 175), reach=52)
    shoot('sk_ult', 'Raikiri Burst', field, seq=('charge', 'cast', 'cast'), cost=85, start=15)
    shoot('sp_ult', 'Lightning Beast Tracking Fang EX', beast, seq=('charge', 'cast', 'cast'), cost=100, start=20, recovery=26)
    shoot('air_sk_ult', 'Raikiri Burst aéreo', field, seq=('air_cast', 'air_cast'), cost=85, start=12, air=True)
    shoot('air_sp_ult', 'Lightning Beast aérea', beast, seq=('air_cast', 'air_cast'), cost=100, start=16, air=True)

    # Recriações das sequências visíveis no vídeo. Comandos adaptados ao AFA.
    POSE.update({
        'cut': dict(GUARD, lean=15, arm_f=(95,83), arm_b=(-16,112), kakashi_cut=True),
        'cut_up': dict(GUARD, lean=-5, arm_f=(140,172), arm_b=(30,110), kakashi_cut=True),
        'cut_down': dict(GUARD, lean=33, arm_f=(62,47), arm_b=(25,135), kakashi_cut=True),
        'raikiri': dict(GUARD, lean=34, hip=(4,3), arm_f=(88,92), arm_b=(-46,20), leg_f=(48,-24), leg_b=(-48,-16)),
        'raikiri_charge': dict(GUARD, lean=24, hip=(1,6), arm_f=(36,28), arm_b=(45,75), leg_f=(48,-22), leg_b=(-44,-15)),
        'kneel': dict(GUARD, lean=34, hip=(2,9), arm_f=(15,10), arm_b=(42,110), leg_f=(75,-35), leg_b=(45,-65)),
        'eye': dict(GUARD, lean=-3, arm_f=(55,173), arm_b=(-15,15), kakashi_eye=True),
    })
    def fx(style, name, hits=1, gap=5, size=(135,110), damage=55, speed=0, finish=(250,160), colors=LIGHTNING, life=None):
        return ProjectileData(name=f'kakashi:{style}:{name}',damage=damage,speed=speed,size=size,spawn=(42,46),
            lifetime=life or ((hits-1)*gap+3 if hits>1 else 75), power=8 if hits>5 else 4,kind='ball',colors=colors,
            rehit=gap if hits>1 else 0,hitstun=19,blockstun=13,knockback=4 if hits>1 else 180,block_knockback=7,
            hitstop=1 if hits>1 else 8,launch=finish,knockdown=bool(finish),spark='heavy',shake=.18 if hits>1 else .55,scaling_floor=.45)
    dogs=fx('dogs','Ninken',8,5,(166,105),34)
    water=fx('water','Suiton: dragão de água',12,5,(190,210),27)
    fire=fx('fire','Katon: grande rajada',16,5,(196,122),23, speed=390, colors=((255,235,132),(255,72,15)),life=140)
    pillar=fx('pillar','Colunas de Raiton',5,8,(142,300),66)
    arc=fx('arc','Raikiri ascendente',8,5,(160,300),42)
    kamui=fx('kamui','Kamui: Last Arc',2,18,(228,210),190,life=23)
    air_water=replace(water,name='kakashi:water:Suiton aéreo',lifetime=58)
    fire_small=fx('fireball','Katon aéreo',1,size=(105,80),damage=110,speed=385,colors=((255,235,132),(255,72,15)))
    add('hv','Sequência de taijutsu e cortes — 7 acertos',['jab','cross','kick','cut','cut_up','round','cut_down'],7,5,30,start=5,advance=100,reach=96,launch=(240,190))
    shoot('sp','Kunai',kunai,('cast','cut'),10,8)
    add('sk','Raikiri — investida de 12 acertos',['raikiri_charge','raikiri','raikiri','cut_up'],12,4,25,25,start=13,recovery=16,reach=118,launch=(280,180))
    shoot('ult','Invocação dos Ninken',dogs,('seal','kneel','kneel'),60,12)
    add('f_hv','Cortes ascendentes — 6 acertos',['dash','cut','cut_up','kick','cut_down'],6,5,35,start=7,reach=100,advance=130,launch=(220,240))
    add('f_sk','Raikiri com rastro azul — 12 acertos',['raikiri_charge','dash','raikiri','raikiri','cut_up'],12,4,28,30,start=15,recovery=17,reach=120,launch=(280,180))
    shoot('f_sp','Suiton: dragão de água',water,('seal','cast','cast'),30,12)
    shoot('f_ult','Katon — grande rajada de 16 acertos',fire,('seal','cast','cast','cast'),75,15,recovery=65)
    add('cr_hv','Corte ascendente',['low','cut_up'],damage=88,start=7,reach=75,launch=(140,380))
    shoot('cr_sp','Invocação dos Ninken',dogs,('seal','kneel'),30,11)
    moves['cr_sk']=AttackData(name='Carregamento de chakra',startup=5,active=65,recovery=8,damage=0,hitbox=None,spark='light')
    poses['cr_sk']=[dict(POSE['guard']),dict(POSE['raikiri_charge']),dict(POSE['raikiri_charge']),dict(POSE['guard'])]
    shoot('cr_ult','Raiton — colunas de relâmpago',pillar,('raikiri_charge','cast','cast'),65,15)
    add('air_hv','Cortes aéreos — 3 acertos',['cut','kick','cut_down'],3,6,44,air=True,reach=86,launch=(210,90))
    add('air_d_hv','Corte descendente',['cut_up','cut_down'],damage=98,air=True,start=7,reach=90,launch=(170,-160))
    shoot('air_sp','Katon aéreo',replace(fire_small,vy=170),('air_cast','cast'),20,9,air=True)
    add('air_sk','Raikiri aéreo',['raikiri_charge','raikiri','cut_down'],5,5,38,25,start=12,air=True,reach=115,launch=(270,-160))
    shoot('air_ult','Suiton aéreo',air_water,('air_cast','cast'),65,12,air=True)
    add('throw','Contra-ataque com corte',['cut','cut_up'],damage=112,start=6,invuln=(0,7),reach=62,launch=(260,180))
    shoot('sk_ult','Raikiri ascendente — 8 acertos',arc,('raikiri_charge','raikiri','cut_up','cast'),85,15)
    shoot('air_sk_ult','Raikiri ascendente aéreo',arc,('raikiri_charge','raikiri','cut_up'),85,12,air=True)
    shoot('sp_ult','Kamui — Last Arc Finish',kamui,('eye','eye','kneel','cast'),100,24)
    shoot('air_sp_ult','Kamui aéreo — Last Arc',kamui,('eye','eye','cast'),100,20,air=True)

    for slot in ('hv','sk','f_sk','f_hv','air_hv','air_sk'):
        moves[slot].active += 2
    for dst, src in [('il_ult', 'sp_ult'), ('air_il_ult', 'air_sp_ult'), ('d_air_hv', 'air_d_hv')]:
        moves[dst] = replace(moves[src])
        poses[dst] = poses[src]

    poses['idle'] = [
        P(lean=1, hip=(0, 0), arm_f=(17,57), arm_b=(-16,20), leg_f=(20,-5),leg_b=(-24,-7)),
        P(lean=2, hip=(0, 0.7), arm_f=(19,59), arm_b=(-16,20),leg_f=(20,-5),leg_b=(-24,-7)),
    ]

    rig = dict(
        kakashi_sprite=True, hair_style="kakashi", torso=(117,130,109), under=(42,48,72), belt=(77,88,72), arm_up=(42,48,72), arm_lo=(42,48,72), leg_up=(34,40,65), leg_lo=(34,40,65),
        skin=(218, 184, 154),
        hair=(206, 212, 224),
        eye=(48, 48, 54),
        vest=(126, 138, 120),
        shirt=(42, 48, 84),
        pants=(34, 40, 76),
        glove=(24, 28, 54),
        mask=(28, 34, 64),
        band=(182, 188, 196),
        boot=(28, 34, 72),
        armor=None,
        aura=(88, 170, 255),
        canvas_w=190,
    )

    return CharacterData(
        id='kakashi',
        name='Kakashi Hatake',
        anime='Naruto',
        title='Raiton · Suiton · Kamui',
        accent=(148, 164, 188),
        max_health=1840,
        walk_speed=160,
        back_speed=128,
        dash_speed=418,
        jump_velocity=490,
        jump_forward=170,
        jump_back=145,
        stand_h=80,
        crouch_h=49,
        air_h=62,
        moves=moves,
        rig=rig,
        poses=poses,
    )

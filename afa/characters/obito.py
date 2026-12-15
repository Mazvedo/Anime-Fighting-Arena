"""Obito Uchiha — adaptação do vídeo de referência com Kamui, Katon, Mokuton e grandes especiais."""
from dataclasses import replace

from attacks import AttackData, ProjectileData
from characters.base import CharacterData


def P(**kw):
    return kw


GUARD = dict(lean=10, arm_f=(42, 142), arm_b=(-24, 122), leg_f=(24, -8), leg_b=(-30, -10))
POSE = {
    'guard': GUARD,
    'jab': dict(GUARD, lean=18, arm_f=(88, 90), arm_b=(24, 138)),
    'cross': dict(GUARD, lean=24, arm_f=(26, 140), arm_b=(94, 94)),
    'hook': dict(GUARD, lean=18, arm_f=(78, 120), arm_b=(-8, 132)),
    'kick': dict(GUARD, lean=-16, leg_f=(100, 98), arm_f=(40, 118)),
    'round': dict(GUARD, lean=-24, leg_f=(128, 126), arm_b=(-40, 92)),
    'rise': dict(GUARD, lean=-8, arm_f=(148, 164), leg_f=(36, -10)),
    'low': dict(GUARD, lean=36, hip=(4, 8), leg_f=(72, 66), leg_b=(-44, -20), arm_f=(66, 92)),
    'sweep': dict(GUARD, lean=42, hip=(5, 9), leg_f=(78, 78), leg_b=(-35, -18), arm_f=(86, 82)),
    'dash': dict(GUARD, lean=42, hip=(6, 5), leg_f=(52, -24), leg_b=(-50, -22), arm_f=(8, 34), arm_b=(-48, 26)),
    'phase': dict(GUARD, lean=-22, hip=(-2, 4), arm_f=(18, 20), arm_b=(-18, 128), leg_f=(14, -10), leg_b=(-34, -6)),
    'cast': dict(GUARD, lean=5, arm_f=(58, 154), arm_b=(-28, 108)),
    'seal': dict(GUARD, lean=2, arm_f=(46, 126), arm_b=(40, 124)),
    'slam': dict(GUARD, lean=38, arm_f=(68, 46), arm_b=(56, 62), leg_f=(42, -10)),
    'air_cast': dict(GUARD, ground=False, lean=-6, arm_f=(128, 162), arm_b=(12, 118)),
}

FIRE = ((255, 243, 186), (255, 95, 28))
KAMUI = ((224, 230, 242), (34, 36, 48))
ROD = ((238, 240, 246), (46, 46, 62))
WOOD = ((221, 208, 168), (74, 108, 62))
TSUKUYOMI = ((255, 246, 170), (255, 222, 74))
LIGHTNING = ((236, 248, 255), (72, 136, 255))


def build():
    moves = {}
    poses = {}

    fireball = ProjectileData(
        name="Katon: Goukakyuu no Jutsu",
        damage=116,
        speed=420.0,
        size=(84, 74),
        spawn=(42, 52),
        lifetime=120,
        power=5,
        kind="ball",
        colors=FIRE,
        fire_blast=True,
        hitstun=24,
        blockstun=16,
        knockback=250,
        block_knockback=230,
        hitstop=12,
        knockdown=True,
        launch=(260, 220),
        spark="heavy",
        shake=0.55,
    )
    fireball_big = ProjectileData(
        name="Katon: Explosive Flame",
        damage=132,
        speed=455.0,
        size=(104, 88),
        spawn=(44, 50),
        lifetime=118,
        power=6,
        kind="ball",
        colors=FIRE,
        fire_blast=True,
        hitstun=26,
        blockstun=17,
        knockback=275,
        block_knockback=245,
        hitstop=13,
        knockdown=True,
        launch=(290, 235),
        spark="heavy",
        shake=0.65,
        flash=True,
    )
    black_rod = ProjectileData(
        name="Black Rod",
        damage=86,
        speed=620.0,
        size=(56, 18),
        spawn=(36, 54),
        lifetime=92,
        power=4,
        kind="beam",
        colors=ROD,
        hitstun=21,
        blockstun=14,
        knockback=185,
        block_knockback=170,
        hitstop=9,
        spark="medium",
    )
    kamui_vortex = ProjectileData(
        name="duo:vortex:Kamui",
        damage=28,
        speed=0.0,
        size=(176, 176),
        spawn=(0, 0),
        lifetime=64,
        power=8,
        kind="ball",
        colors=KAMUI,
        rehit=3,
        hitstun=18,
        blockstun=12,
        knockback=6,
        block_knockback=4,
        hitstop=2,
        spark="heavy",
        shake=0.4,
        scaling_floor=0.56,
    )
    wood_spears = ProjectileData(
        name="duo:pillar:Mokuton Spears",
        damage=30,
        speed=0.0,
        size=(128, 280),
        spawn=(0, 0),
        lifetime=54,
        power=8,
        kind="beam",
        colors=WOOD,
        rehit=3,
        hitstun=20,
        blockstun=13,
        knockback=12,
        block_knockback=8,
        hitstop=2,
        spark="heavy",
        shake=0.45,
        scaling_floor=0.55,
    )
    blue_pillar = ProjectileData(
        name="duo:pillar:Kamui Judgement",
        damage=34,
        speed=0.0,
        size=(156, 320),
        spawn=(0, 0),
        lifetime=62,
        power=9,
        kind="beam",
        colors=LIGHTNING,
        rehit=2,
        hitstun=20,
        blockstun=14,
        knockback=16,
        block_knockback=10,
        hitstop=3,
        spark="ultimate",
        shake=0.7,
        scaling_floor=0.52,
        flash=True,
    )
    tsukuyomi_burst = ProjectileData(
        name="duo:sun:Infinite Tsukuyomi",
        damage=388,
        speed=0.0,
        size=(420, 420),
        spawn=(0, 0),
        lifetime=92,
        power=10,
        kind="ball",
        colors=TSUKUYOMI,
        hitstun=44,
        blockstun=28,
        knockback=390,
        block_knockback=360,
        hitstop=20,
        knockdown=True,
        launch=(420, 280),
        spark="ultimate",
        shake=1.05,
        scaling_floor=0.55,
        chip=0.20,
        flash=True,
    )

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
            shake=.55 if launch else .2,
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

    add('lp', 'Toque Uchiha', ['jab'], damage=40, start=4, reach=54)
    add('lk', 'Chute curto', ['kick'], damage=64, start=6, reach=68)
    add('hv', 'Combo Uchiha', ['jab', 'cross', 'hook', 'rise'], count=4, gap=6, damage=40, launch=(260, 180))
    shoot('sp', 'Katon: Goukakyuu', fireball, seq=('seal', 'cast'), cost=20, start=10)
    add('sk', 'Kamui Step', ['phase', 'dash', 'hook'], count=2, gap=8, damage=72, cost=20,
        start=9, recovery=14, advance=260, invuln=(0, 10), teleport=(8, 38), launch=(300, 150), reach=88)
    shoot('ult', 'Kamui Vortex', kamui_vortex, seq=('phase', 'cast'), cost=65, start=14)

    add('f_lp', 'Entrada veloz', ['dash', 'jab'], damage=46, start=5, advance=380, reach=66)
    add('f_lk', 'Chute em avanço', ['dash', 'kick'], damage=72, start=7, advance=265, reach=80)
    add('f_hv', 'Barragem ascendente', ['cross', 'hook', 'kick', 'rise'], count=4, gap=6, damage=44,
        advance=120, launch=(180, 390), reach=92)
    shoot('f_sp', 'Katon: Bakufu Ranbu', fireball_big, seq=('seal', 'cast', 'cast'), cost=28, start=12)
    add('f_sk', 'Investida Kamui', ['phase', 'dash', 'jab', 'cross', 'hook'], count=5, gap=5, damage=36,
        cost=35, start=10, recovery=16, advance=250, invuln=(0, 11), teleport=(9, 34), launch=(320, 170), reach=94)
    add('f_ult', 'Ataque do Jinchūriki', ['jab', 'cross', 'kick', 'hook', 'rise', 'slam'], count=12, gap=4,
        damage=22, cost=75, start=8, recovery=18, advance=175, launch=(340, 220), reach=106)

    add('cr_lp', 'Poke baixo', ['low'], damage=38, start=4, low=True, reach=56)
    add('cr_lk', 'Varredura', ['sweep'], damage=60, start=7, low=True, reach=82, launch=(140, 110))
    add('cr_hv', 'Upper de madeira', ['low', 'rise'], damage=90, start=8, launch=(130, 380), reach=70)
    shoot('cr_sp', 'Haste Negra', black_rod, seq=('cast', 'cast'), cost=18, start=9)
    moves['cr_sk'] = AttackData(name='Concentração do Kamui', startup=5, active=60, recovery=8, damage=0, hitbox=None, spark='light')
    poses['cr_sk'] = [dict(POSE['guard']), dict(POSE['phase']), dict(POSE['phase']), dict(POSE['guard'])]
    shoot('cr_ult', 'Mokuton: Spears', wood_spears, seq=('seal', 'cast'), cost=65, start=13)

    add('air_lp', 'Toque aéreo', ['jab'], damage=42, start=4, air=True, reach=54)
    add('air_lk', 'Chute aéreo', ['kick'], damage=62, start=5, air=True, reach=70)
    add('air_hv', 'Combo aéreo', ['jab', 'cross', 'kick'], count=3, gap=6, damage=44, air=True, launch=(220, 90), reach=84)
    add('air_d_hv', 'Impacto descendente', ['slam'], damage=102, air=True, start=9, launch=(130, 100), reach=90)
    shoot('air_sp', 'Katon aéreo', fireball, seq=('air_cast', 'air_cast'), cost=20, start=10, air=True)
    add('air_sk', 'Kamui Dive', ['phase', 'dash', 'slam'], count=2, gap=8, damage=68, cost=20,
        air=True, start=8, recovery=14, advance=250, invuln=(0, 10), teleport=(7, 36), launch=(260, 90), reach=88)
    shoot('air_ult', 'Kamui Vortex aéreo', kamui_vortex, seq=('air_cast', 'phase'), cost=65, start=12, air=True)

    add('throw', 'Contra-ataque intangível', ['phase', 'cross'], damage=112, start=7, invuln=(0, 8), launch=(290, 180), reach=52)
    shoot('sk_ult', 'Pilar do Kamui', blue_pillar, seq=('phase', 'cast', 'cast'), cost=85, start=14)
    shoot('sp_ult', 'Infinite Tsukuyomi', tsukuyomi_burst, seq=('seal', 'cast', 'cast'), cost=100, start=22, recovery=24)
    shoot('air_sk_ult', 'Pilar do Kamui aéreo', blue_pillar, seq=('air_cast', 'air_cast'), cost=85, start=12, air=True)
    shoot('air_sp_ult', 'Infinite Tsukuyomi aéreo', tsukuyomi_burst, seq=('air_cast', 'air_cast'), cost=100, start=10, air=True)

    # Rebuild the video-specific sequences; each effect has its own renderer.
    def effect(style, label, hits, gap, size, damage, speed=0, vy=0, finish=None):
        return ProjectileData(name=f'obito:{style}:{label}', damage=damage, speed=speed, vy=vy,
            size=size, spawn=(37,47), lifetime=(hits-1)*gap+2 if hits>1 else 95,
            power=9 if hits>=19 else 5, kind='ball', colors=KAMUI, rehit=gap if hits>1 else 0,
            hitstun=20, blockstun=13, knockback=3 if hits>1 else 180, block_knockback=5,
            hitstop=1 if hits>1 else 8, launch=finish, knockdown=bool(finish), spark='medium',
            scaling_floor=.30, shake=.12 if hits>1 else .45)
    # 9-hit advancing sequence; 10-hit black vortex rush; distinct 3/5-hit Kamui steps.
    add('hv','Sequência Uchiha — 9 acertos',['jab','cross','kick','hook','rise','round','slam'],9,5,24,reach=106,launch=(240,170))
    add('sk','Passo do Kamui — 3 acertos',['phase','dash','cross','rise'],3,6,42,20,start=10,advance=190,invuln=(0,9),teleport=(8,38),reach=106,launch=(280,180))
    add('f_sk','Kamui — sequência de 5 acertos',['phase','dash','cross','kick','rise'],5,5,28,25,start=11,advance=200,invuln=(0,10),teleport=(9,38),reach=108,launch=(270,170))
    shoot('ult','Kamui — vórtice de 10 acertos',effect('kamui','Vórtice',10,4,(148,100),25,finish=(300,180)),('phase','cast'),60,10)
    shoot('sp','Katon — bola de fogo',effect('fire','Katon',1,1,(98,98),120,speed=380,finish=(240,160)),('seal','cast'),20,9)
    shoot('f_sp','Kamui — absorção',effect('kamui','Absorção',5,5,(128,128),34,finish=(210,180)),('phase','cast'),25,11)
    shoot('f_ult','Mokuton e Katon — 50 acertos',effect('woodfire','Madeira e fogo',50,3,(192,194),13,finish=(290,215)),('seal','cast','cast','phase'),75,12)
    shoot('cr_ult','Mokuton — raízes',effect('wood','Raízes',5,6,(164,170),42,finish=(180,230)),('seal','cast'),60,10)
    shoot('air_sp','Katon aéreo',effect('fire','Katon aéreo',1,1,(90,90),108,speed=330,vy=150,finish=(230,120)),('air_cast','air_cast'),20,9,air=True)
    shoot('air_ult','Mokuton e Katon aéreo — 19 acertos',effect('airfire','Madeira e fogo aéreo',19,4,(170,180),24,finish=(290,190)),('air_cast','cast'),65,11,air=True)
    shoot('sk_ult','Dimensão do Kamui — relâmpagos',effect('lightning','Relâmpagos',15,4,(176,360),33,finish=(300,200)),('phase','cast','cast'),85,24)
    shoot('sp_ult','Gedō Mazō — 85 acertos',effect('statue','Gedō Mazō',85,2,(640,400),10,finish=(360,200)),('seal','cast','cast'),100,30)
    shoot('air_sk_ult','Dimensão do Kamui aérea',effect('lightning','Relâmpagos aéreos',15,4,(176,360),30,finish=(280,120)),('air_cast','phase'),85,18,air=True)
    shoot('air_sp_ult','Gedō Mazō aéreo — 85 acertos',effect('statue','Gedō Mazō aéreo',85,2,(640,400),10,finish=(340,160)),('air_cast','cast'),100,22,air=True)

    for dst, src in [('il_ult', 'sp_ult'), ('air_il_ult', 'air_sp_ult'), ('d_air_hv', 'air_d_hv')]:
        moves[dst] = replace(moves[src])
        poses[dst] = poses[src]

    poses['idle'] = [
        P(lean=9, hip=(0, 0)),
        P(lean=10, hip=(0, 0.8)),
        P(lean=9, hip=(0, 0)),
        P(lean=8, hip=(0, -0.5)),
    ]

    rig = dict(
        obito_attire=True,
        skin=(227, 183, 147),
        hair=(44, 61, 57),
        hair_style='obito',
        eye=(166, 44, 46),
        torso=(78, 78, 92),
        under=(218, 214, 188),
        belt=(168, 154, 206),
        arm_up=(78, 78, 92),
        arm_lo=(236, 236, 228),
        glove=(84, 70, 52),
        leg_up=(44, 46, 48),
        leg_lo=(242, 242, 238),
        boot=(34, 34, 38),
        armor=None,
        aura=(84, 112, 196),
        canvas_w=190,
    )

    return CharacterData(
        id='obito',
        name='Obito Uchiha',
        anime='Naruto',
        title='Kamui · Katon · Mokuton',
        accent=(110, 82, 170),
        max_health=1880,
        walk_speed=154,
        back_speed=126,
        dash_speed=412,
        jump_velocity=486,
        jump_forward=168,
        jump_back=142,
        stand_h=80,
        crouch_h=49,
        air_h=62,
        moves=moves,
        rig=rig,
        poses=poses,
    )

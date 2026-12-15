"""Rock Lee — lutador focado em taijutsu com golpes inspirados no vídeo de referência."""
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from dataclasses import replace

GUARD = dict(lean=18, arm_f=(48, 152), arm_b=(-40, 158), leg_f=(41, -13), leg_b=(-39, -16), headband=None)
POSE = {
    'guard': GUARD,
    'jab': dict(GUARD, lean=24, arm_f=(94, 97), arm_b=(34, 144)),
    'cross': dict(GUARD, lean=28, arm_f=(36, 138), arm_b=(96, 86)),
    'kick': dict(GUARD, lean=-16, leg_f=(104, 104), arm_f=(31, 112)),
    'high': dict(GUARD, lean=-26, leg_f=(138, 138), arm_b=(-48, 98)),
    'round': dict(GUARD, lean=-20, leg_f=(126, 88), arm_b=(-44, 118), arm_f=(20, 92)),
    'rise': dict(GUARD, lean=-6, arm_b=(144, 170), leg_f=(52, -10)),
    'knee': dict(GUARD, lean=16, leg_f=(112, 10), arm_f=(52, 140)),
    'low': dict(GUARD, lean=40, hip=(4, 8), leg_f=(78, -36), leg_b=(-48, -22), arm_f=(94, 90)),
    'sweep': dict(GUARD, lean=42, hip=(5, 9), leg_f=(79, 79), leg_b=(-31, -14), arm_b=(-44, 132)),
    'dash': dict(GUARD, lean=50, hip=(7, 5), leg_f=(56, -24), leg_b=(-52, -21), arm_f=(18, 42), arm_b=(-52, 25)),
    'entry': dict(GUARD, lean=36, arm_f=(54, 138), arm_b=(-10, 108), leg_f=(126, 96), leg_b=(-40, -8)),
    'twirl': dict(GUARD, lean=10, arm_f=(64, 126), arm_b=(-44, 132), leg_f=(118, 80), leg_b=(-20, -6)),
    'lotus': dict(GUARD, lean=18, arm_f=(62, 92), arm_b=(56, 84), leg_f=(60, -6), leg_b=(-24, -8), head=(0, -1)),
    'gates': dict(GUARD, lean=2, arm_f=(60, 150), arm_b=(-34, 146), leg_f=(42, -15), leg_b=(-41, -18), head=(0,-1), rocklee_aura='none'),
    'burst': dict(GUARD, lean=58, hip=(10, 4), arm_f=(100, 72), arm_b=(84, 78), leg_f=(56, -12), leg_b=(-54, -22), rocklee_aura='none'),
    'slam': dict(GUARD, lean=52, hip=(6,6), arm_f=(62, 32), arm_b=(56, 46), leg_f=(38, -10), leg_b=(-30,-18), rocklee_aura='none'),
}

AURA_BLUE = ProjectileData(
    name='Gates Burst', damage=28, speed=0.0, size=(118, 78), spawn=(22, 88), lifetime=22,
    kind='ball', colors=((255, 255, 255), (90, 195, 255)), spark='ultimate', knockback=140.0,
    hitstun=14, blockstun=9, chip=0.03, shake=0.32, flash=True, rehit=2
)
AURA_GREEN = ProjectileData(
    name='Taijutsu Shockwave', damage=22, speed=360.0, size=(82, 42), spawn=(38, 86), lifetime=16,
    kind='ball', colors=((255, 248, 220), (120, 220, 118)), spark='heavy', knockback=135.0,
    hitstun=12, blockstun=8, chip=0.02, shake=0.16, slash_wave=True
)


def build():
    moves = {}
    poses = {}

    def add(slot, name, seq, count=1, gap=5, damage=68, cost=0, start=6, recovery=13,
            advance=0, launch=None, low=False, air=False, reach=80, invuln=None,
            projectile=None, projectile_frame=0, level=None, pose_extra=None):
        active = (count - 1) * gap + (1 if count > 1 else 5)
        final_level = level or ('low' if low else 'overhead' if air else 'mid')
        moves[slot] = AttackData(
            name=name, startup=start, active=active, recovery=recovery, damage=damage,
            hitbox=(-8, 88 if not low else 49, reach, 73 if not low else 43), level=final_level,
            hitstun=23, blockstun=14, knockback=285 if launch else 155,
            block_knockback=18 if count > 1 else 90, hitstop=2 if count > 1 else 7,
            rehit=gap if count > 1 else 0, move_vx=advance,
            move_window=(0, start + 2) if advance else None, launch=launch,
            knockdown=bool(launch), cost=cost, hover_air=air, invuln=invuln,
            projectile=projectile, projectile_frame=projectile_frame,
            spark='heavy' if launch or damage > 100 else 'medium',
            shake=.6 if launch else .18, cancels=('hv', 'sp', 'sk', 'ult')
            if slot in ('lp', 'lk', 'f_lp', 'f_lk', 'cr_lp', 'cr_lk') else (),
            scaling_floor=.68
        )
        anim = []
        for k in ['guard'] + seq + ['guard']:
            frame = dict(POSE[k], ground=not air)
            if pose_extra and k in pose_extra:
                frame.update(pose_extra[k])
            anim.append(frame)
        poses[slot] = anim

    add('lp', 'Punho veloz', ['jab'], damage=42, start=4, reach=54)
    add('lk', 'Chute curto', ['kick'], damage=66, start=7, reach=68)
    add('hv', 'Konoha Reppū', ['jab', 'cross', 'kick', 'round'], 4, 5, 44, launch=(250, 180), projectile=AURA_GREEN, projectile_frame=2, advance=65)
    add('sp', 'Dynamic Entry', ['dash', 'entry', 'kick'], 3, 6, 72, 20, advance=680, reach=96, launch=(380, 180), projectile=AURA_GREEN, projectile_frame=1)
    add('sk', 'Leaf Rising Wind', ['low', 'rise', 'knee'], count=3, gap=6, damage=54, cost=20, start=8, launch=(185, 440), reach=78, projectile=AURA_GREEN, projectile_frame=1)
    add('ult', 'Portão Inicial', ['gates', 'burst', 'guard'], count=3, gap=5, damage=68, cost=55, start=12, recovery=16, advance=260, reach=102, launch=(400, 220), projectile=AURA_BLUE, projectile_frame=0)

    add('f_lp', 'Entrada rápida', ['dash', 'jab'], damage=46, start=5, advance=400, reach=66)
    add('f_lk', 'Chute em avanço', ['dash', 'kick'], damage=74, advance=280)
    add('f_hv', 'Konoha Senpū', ['cross', 'kick', 'twirl', 'round', 'rise'], 5, 4, 46, advance=220, launch=(185, 420), projectile=AURA_GREEN, projectile_frame=1)
    add('f_sp', 'Front Lotus', ['dash', 'rise', 'knee', 'slam'], 4, 6, 68, 24, advance=700, reach=94, launch=(390, 210), projectile=AURA_GREEN, projectile_frame=1)
    add('f_sk', 'Primary Lotus', ['rise', 'lotus', 'kick', 'slam'], 10, 3, 24, 38, start=11, advance=210, reach=102, launch=(360, 260), projectile=AURA_BLUE, projectile_frame=0)
    add('f_ult', 'Hidden Lotus Rush', ['gates', 'burst', 'kick', 'round', 'rise', 'slam'], 28, 2, 18, 80, start=8, advance=250, reach=110, launch=(430, 245), projectile=AURA_BLUE, projectile_frame=0)

    add('cr_lp', 'Pancada baixa', ['low'], damage=36, start=4, low=True, reach=56)
    add('cr_lk', 'Varredura', ['sweep'], damage=60, low=True, launch=(145, 95), reach=70)
    add('cr_hv', 'Ascensão folha', ['low', 'rise'], damage=92, launch=(145, 400), reach=76)
    add('cr_sp', 'Deslize rasteiro', ['low', 'dash', 'kick'], damage=112, cost=20, start=8, recovery=15, advance=610, low=True, reach=96, launch=(300, 150), projectile=AURA_GREEN, projectile_frame=1)
    moves['cr_sk'] = AttackData(name='Abrir limite', startup=5, active=60, recovery=8, damage=0, hitbox=None, cost=0, spark='light')
    poses['cr_sk'] = [dict(POSE['guard'], ground=True), dict(POSE['gates'], ground=True), dict(POSE['gates'], ground=True), dict(POSE['guard'], ground=True)]
    add('cr_ult', 'Reverse Lotus', ['gates', 'burst', 'lotus', 'knee', 'slam'], 9, 6, 66, 68, start=10, recovery=18, launch=(280, 460), projectile=AURA_BLUE, projectile_frame=0)

    add('air_lp', 'Golpe aéreo', ['jab'], damage=43, start=4, air=True)
    add('air_lk', 'Chute aéreo', ['kick'], damage=63, air=True)
    add('air_hv', 'Rajada aérea', ['jab', 'kick', 'knee', 'round'], 4, 4, 44, air=True, launch=(240, 105), projectile=AURA_GREEN, projectile_frame=1)
    add('air_d_hv', 'Machado descendente', ['slam'], damage=106, air=True, launch=(120, 110), reach=86, level='overhead')
    add('air_sp', 'Dynamic Entry aéreo', ['entry', 'kick', 'round'], count=3, gap=5, damage=44, cost=20, air=True, advance=340, launch=(310, 128), projectile=AURA_GREEN, projectile_frame=0)
    add('air_sk', 'Lotus aéreo', ['lotus', 'kick', 'slam'], 4, 5, 48, 20, air=True, launch=(250, 95), projectile=AURA_BLUE, projectile_frame=0)
    add('air_ult', 'Hidden Lotus aéreo', ['gates', 'burst', 'kick', 'round', 'slam'], 8, 5, 48, 65, air=True, launch=(330, 130), projectile=AURA_BLUE, projectile_frame=0)

    add('throw', 'Agarrão e joelhada', ['dash', 'knee'], damage=110, start=8, recovery=18, invuln=(0, 7), launch=(290, 180), reach=52)
    add('sk_ult', 'Quinto Portão Combo', ['gates', 'burst', 'jab', 'cross', 'kick', 'round', 'rise'], 22, 2, 20, 85, start=10, reach=114, advance=200, launch=(400, 220), projectile=AURA_BLUE, projectile_frame=0)
    add('sp_ult', 'Reverse Lotus Final', ['gates', 'burst', 'lotus', 'knee', 'kick', 'slam'], 36, 2, 18, 100, start=14, recovery=20, reach=118, advance=150, launch=(250, 540), projectile=AURA_BLUE, projectile_frame=0)
    add('air_sk_ult', 'Combo aéreo dos portões', ['gates', 'kick', 'round', 'rise', 'slam'], 18, 2, 18, 85, air=True, reach=110, launch=(345, 130), projectile=AURA_BLUE, projectile_frame=0)
    add('air_sp_ult', 'Final aéreo dos portões', ['gates', 'burst', 'lotus', 'kick', 'slam'], 30, 2, 20, 100, start=7, air=True, reach=118, launch=(295, 138), projectile=AURA_BLUE, projectile_frame=0)

    from lee_supers import install
    install(moves, poses, GUARD)

    for dst, src in [('il_ult', 'sp_ult'), ('air_il_ult', 'air_sp_ult'), ('d_air_hv', 'air_d_hv')]:
        moves[dst] = replace(moves[src])
        poses[dst] = poses[src]

    skin = (232, 198, 166)
    rig = dict(
        rocklee_attire=True,
        headband=None,
        skin=skin,
        hair=(22, 22, 28),
        hair_style='rocklee',
        eye=(34, 30, 24),
        torso=(123, 146, 90),
        under=(58, 108, 72),
        belt=(84, 92, 58),
        arm_up=(123, 146, 90),
        arm_lo=(222, 224, 214),
        glove=None,
        leg_up=(56, 108, 72),
        leg_lo=(56, 108, 72),
        boot=(232, 170, 86),
        armor=None,
        aura=(108, 196, 255),
        canvas_w=300,
    )
    return CharacterData(
        id='rock_lee', name='Rock Lee', anime='Naruto', title='Rock Lee', accent=(98, 190, 92),
        max_health=2680, walk_speed=176, back_speed=144, dash_speed=495,
        jump_velocity=520, jump_forward=208, jump_back=180,
        stand_h=83, crouch_h=51, moves=moves, rig=rig, poses=poses
    )

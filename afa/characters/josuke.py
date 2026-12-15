"""Josuke Higashikata e Crazy Diamond - golpes terrestres, variações e combinações."""
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import (
    CharacterData,
    light_punch,
    light_kick,
    heavy,
    crouch_light_punch,
    crouch_light_kick,
    crouch_heavy,
    air_light_punch,
    air_light_kick,
    air_heavy,
)


def P(**kw):
    return kw


CROUCH = P(
    lean=18,
    hip=(1, 0),
    leg_f=(85, -40),
    leg_b=(55, -70),
    arm_f=(48, 118),
    arm_b=(10, 95),
    head=(2, 1),
)

STAR_FINGER_PROJ = ((240, 220, 255), (155, 85, 235))
STAR_WAVE_PROJ = ((235, 248, 255), (140, 95, 245))


def build():
    star_finger_proj = ProjectileData(
        name="Star Finger",
        damage=112,
        speed=520,
        size=(96, 24),
        spawn=(48, 52),
        lifetime=70,
        power=6,
        kind="beam",
        colors=STAR_FINGER_PROJ,
        hitstun=24,
        blockstun=16,
        knockback=230,
        block_knockback=215,
        hitstop=11,
        knockdown=True,
        launch=(250, 210),
        spark="heavy",
        shake=0.5,
    )

    star_finger_rush_proj = ProjectileData(
        name="Star Finger Rush",
        damage=122,
        speed=560,
        size=(106, 26),
        spawn=(52, 52),
        lifetime=75,
        power=6,
        kind="beam",
        colors=STAR_FINGER_PROJ,
        hitstun=25,
        blockstun=17,
        knockback=250,
        hitstop=12,
        knockdown=True,
        launch=(270, 220),
        spark="heavy",
        shake=0.55,
    )

    low_star_finger_proj = ProjectileData(
        name="Low Star Finger",
        damage=108,
        speed=500,
        size=(92, 20),
        spawn=(48, 22),
        lifetime=70,
        power=5,
        kind="beam",
        colors=STAR_FINGER_PROJ,
        level="low",
        hitstun=22,
        blockstun=15,
        knockback=210,
        hitstop=10,
        knockdown=True,
        launch=(230, 195),
        spark="heavy",
        shake=0.45,
    )

    air_star_finger_proj = ProjectileData(
        name="Aerial Star Finger",
        damage=114,
        speed=480,
        vy=175,
        size=(94, 24),
        spawn=(44, 42),
        lifetime=75,
        power=6,
        kind="beam",
        colors=STAR_FINGER_PROJ,
        level="overhead",
        hitstun=24,
        blockstun=16,
        knockback=235,
        hitstop=11,
        knockdown=True,
        launch=(250, -140),
        spark="heavy",
        shake=0.5,
    )

    
    time_stop_effect = ProjectileData(
        name="Crazy Diamond: Restoration Burst",
        damage=138,
        speed=0.0,
        size=(118, 76),
        spawn=(52, 44),
        lifetime=20,
        power=9,
        kind="ball",
        colors=((255, 190, 224), (146, 226, 255)),
        hitstun=30,
        blockstun=18,
        knockback=285,
        hitstop=13,
        knockdown=True,
        launch=(275, -165),
        spark="ultimate",
        shake=0.75,
    )

    ground_smash_wave = ProjectileData(
        name="Ground Smash",
        damage=92,
        speed=340,
        size=(88, 28),
        spawn=(52, 16),
        lifetime=55,
        power=5,
        kind="ball",
        colors=STAR_WAVE_PROJ,
        level="low",
        hitstun=22,
        blockstun=15,
        knockback=215,
        hitstop=10,
        knockdown=True,
        launch=(225, 205),
        spark="heavy",
        shake=0.5,
    )

    moves = {
        # 1. Golpes terrestres
        "lp": light_punch(
            name="Star Jab",
            startup=3,
            active=5,
            recovery=7,
            damage=42,
            hitbox=(12, 66, 76, 26),
            cancels=("lp", "f_lp", "lk", "f_lk", "hv", "f_hv", "sp", "f_sp", "cr_sp", "sk", "f_sk", "ult", "cr_ult", "f_ult", "sk_ult", "sp_ult"),
        ),
        "lk": light_kick(
            name="Star Kick",
            startup=4,
            active=6,
            recovery=8,
            damage=48,
            hitbox=(10, 48, 78, 28),
            level="mid",
            cancels=("lk", "f_lk", "hv", "f_hv", "sp", "f_sp", "cr_sp", "sk", "f_sk", "ult", "cr_ult", "f_ult", "sk_ult", "sp_ult"),
        ),
        "hv": heavy(
            name="Ora Punch",
            startup=8,
            active=6,
            recovery=16,
            damage=104,
            hitbox=(14, 70, 66, 28),
            level="mid",
            hitstun=24,
            blockstun=16,
            knockback=245,
            block_knockback=225,
            hitstop=12,
            move_vx=140,
            launch=(250, 235),
            knockdown=True,
            cancels=("sp", "f_sp", "sk", "f_sk", "ult", "cr_ult", "f_ult", "sk_ult", "sp_ult"),
            spark="heavy",
            shake=0.55,
        ),
        "sp": AttackData(
            name="Star Finger",
            startup=9,
            active=8,
            recovery=16,
            cost=25,
            damage=106,
            hitbox=(14, 70, 96, 22),
            level="mid",
            hitstun=24,
            blockstun=16,
            knockback=235,
            block_knockback=215,
            hitstop=11,
            knockdown=True,
            launch=(250, 210),
            spark="heavy",
            shake=0.5,
            cancels=("ult", "sk_ult", "sp_ult"),
        ),
        "sk": AttackData(
            name="Ora Rush",
            startup=7,
            active=22,
            recovery=16,
            cost=25,
            damage=28,
            hitbox=(14, 72, 74, 34),
            level="mid",
            hitstun=18,
            blockstun=12,
            knockback=110,
            hitstop=4,
            rehit=4,
            move_vx=175,
            launch=(240, 230),
            knockdown=True,
            spark="heavy",
            shake=0.45,
            cancels=("sp", "f_sp", "ult", "sk_ult", "sp_ult"),
        ),
        "ult": AttackData(
            name="Crazy Diamond Smash",
            startup=14,
            active=8,
            recovery=24,
            cost=100,
            damage=325,
            hitbox=(16, 82, 92, 46),
            level="mid",
            hitstun=42,
            blockstun=28,
            knockback=420,
            block_knockback=380,
            hitstop=20,
            move_vx=320,
            move_window=(4, 18),
            invuln=(0, 28),
            knockdown=True,
            launch=(430, 310),
            spark="ultimate",
            shake=1.05,
            flash=True,
            scaling_floor=0.60,
            chip=0.18,
        ),

        # 2. Golpes para frente (D)
        "f_lp": AttackData(
            name="Advancing Jab",
            startup=5,
            active=4,
            recovery=9,
            damage=48,
            hitbox=(14, 66, 78, 26),
            level="mid",
            hitstun=18,
            blockstun=12,
            knockback=145,
            hitstop=8,
            move_vx=250,
            move_window=(1, 9),
            cancels=("lk", "f_lk", "hv", "f_hv", "sp", "f_sp", "sk", "f_sk", "ult", "sk_ult"),
            spark="medium",
        ),
        "f_lk": AttackData(
            name="Knee Strike",
            startup=6,
            active=5,
            recovery=10,
            damage=58,
            hitbox=(12, 56, 78, 28),
            level="mid",
            hitstun=20,
            blockstun=14,
            knockback=175,
            hitstop=9,
            move_vx=260,
            move_window=(2, 10),
            cancels=("hv", "f_hv", "sp", "f_sp", "sk", "f_sk", "ult", "sk_ult"),
            spark="medium",
        ),
        "f_hv": AttackData(
            name="Heavy Ora Punch",
            startup=9,
            active=7,
            recovery=18,
            damage=116,
            hitbox=(16, 72, 74, 30),
            level="mid",
            hitstun=26,
            blockstun=17,
            knockback=295,
            block_knockback=270,
            hitstop=13,
            move_vx=220,
            knockdown=True,
            launch=(300, 240),
            spark="heavy",
            shake=0.65,
            cancels=("sp", "f_sp", "sk", "f_sk", "ult", "sk_ult", "sp_ult"),
        ),
        "f_sp": AttackData(
            name="Star Finger Rush",
            startup=11,
            active=1,
            recovery=19,
            cost=25,
            damage=48,
            hitbox=(12, 66, 56, 24),
            projectile=star_finger_rush_proj,
            projectile_frame=9,
            move_vx=260,
            move_window=(2, 12),
            spark="heavy",
            shake=0.55,
            cancels=("ult", "sk_ult", "sp_ult"),
        ),
        "f_sk": AttackData(
            name="Ora Combo",
            startup=8,
            active=24,
            recovery=18,
            cost=25,
            damage=32,
            hitbox=(14, 74, 78, 36),
            level="mid",
            hitstun=20,
            blockstun=14,
            knockback=230,
            hitstop=5,
            rehit=4,
            move_vx=225,
            launch=(285, 255),
            knockdown=True,
            spark="ultimate",
            shake=0.6,
            cancels=("ult", "sk_ult", "sp_ult"),
        ),
        "f_ult": AttackData(
            name="Crazy Diamond Overdrive",
            startup=12,
            active=26,
            recovery=24,
            cost=100,
            damage=36,
            hitbox=(14, 80, 92, 44),
            level="mid",
            hitstun=22,
            blockstun=15,
            knockback=160,
            hitstop=4,
            rehit=4,
            move_vx=390,
            move_window=(2, 34),
            invuln=(0, 32),
            knockdown=True,
            launch=(410, 310),
            spark="ultimate",
            shake=1.1,
            flash=True,
            scaling_floor=0.60,
            chip=0.18,
        ),

        # 3. Golpes agachados (S)
        "cr_lp": crouch_light_punch(
            name="Low Jab",
            hitbox=(12, 34, 74, 22),
            cancels=("cr_lp", "cr_lk", "cr_hv", "hv", "sp", "f_sp", "cr_sp", "sk", "cr_sk", "ult", "cr_ult"),
        ),
        "cr_lk": crouch_light_kick(
            name="Sweep Kick",
            hitbox=(12, 22, 78, 22),
            knockdown=True,
            launch=(150, 190),
            cancels=("cr_lk", "cr_hv", "hv", "sp", "f_sp", "cr_sp", "sk", "cr_sk", "ult", "cr_ult"),
        ),
        "cr_hv": crouch_heavy(
            name="Ground Smash",
            hitbox=(12, 46, 68, 30),
            level="low",
            projectile=ground_smash_wave,
            projectile_frame=7,
            launch=(140, 260),
            cancels=("sp", "f_sp", "cr_sp", "sk", "cr_sk", "ult", "cr_ult"),
        ),
        "cr_sp": AttackData(
            name="Low Star Finger",
            startup=9,
            active=8,
            recovery=16,
            cost=25,
            damage=102,
            hitbox=(14, 38, 94, 20),
            level="low",
            hitstun=22,
            blockstun=15,
            knockback=215,
            block_knockback=200,
            hitstop=10,
            knockdown=True,
            launch=(230, 195),
            spark="heavy",
            shake=0.45,
            cancels=("ult", "cr_ult", "sk_ult"),
        ),
        "cr_sk": AttackData(
            name="Rising Ora",
            startup=8,
            active=20,
            recovery=18,
            cost=25,
            damage=28,
            hitbox=(12, 78, 68, 46),
            level="mid",
            hitstun=18,
            blockstun=12,
            knockback=120,
            hitstop=4,
            rehit=4,
            move_vx=165,
            launch=(160, 385),
            knockdown=True,
            spark="heavy",
            shake=0.55,
            cancels=("ult", "cr_ult", "sk_ult"),
        ),
        "cr_ult": AttackData(
            name="Ground Ora Rush",
            startup=12,
            active=26,
            recovery=24,
            cost=100,
            damage=34,
            hitbox=(12, 54, 84, 38),
            level="low",
            hitstun=22,
            blockstun=15,
            knockback=150,
            hitstop=4,
            rehit=4,
            move_vx=290,
            move_window=(2, 34),
            invuln=(0, 30),
            knockdown=True,
            launch=(380, 295),
            spark="ultimate",
            shake=1.05,
            flash=True,
            scaling_floor=0.60,
            chip=0.18,
        ),

        # 4. Golpes aéreos
        "air_lp": air_light_punch(
            name="Aerial Jab",
            hitbox=(10, 58, 74, 28),
            cancels=("air_lk", "air_hv", "air_sp", "air_sk", "air_ult", "air_sk_ult", "air_sp_ult"),
        ),
        "air_lk": air_light_kick(
            name="Aerial Kick",
            hitbox=(8, 48, 76, 28),
            cancels=("air_hv", "air_sp", "air_sk", "air_ult", "air_sk_ult", "air_sp_ult"),
        ),
        "air_hv": AttackData(
            name="Crazy Diamond Drop",
            startup=8,
            active=14,
            recovery=14,
            damage=96,
            hitbox=(10, 54, 62, 38),
            level="overhead",
            hitstun=24,
            blockstun=16,
            knockback=190,
            hitstop=11,
            move_vx=180,
            knockdown=True,
            launch=(220, -150),
            spark="heavy",
            shake=0.5,
            land_lag=6,
            cancels=("air_sp", "air_sk", "air_ult", "air_sk_ult", "air_sp_ult"),
        ),
        "air_d_hv": AttackData(
            name="Meteor Smash",
            startup=8,
            active=16,
            recovery=12,
            damage=112,
            hitbox=(8, 48, 66, 46),
            level="overhead",
            hitstun=26,
            blockstun=17,
            knockback=215,
            hitstop=12,
            move_vx=220,
            knockdown=True,
            launch=(240, -175),
            spark="heavy",
            shake=0.6,
            land_lag=7,
            cancels=("air_sp", "air_sk", "air_ult"),
        ),
        "air_sp": AttackData(
            name="Aerial Star Finger",
            startup=9,
            active=9,
            recovery=15,
            cost=25,
            damage=108,
            hitbox=(12, 60, 96, 24),
            level="overhead",
            hitstun=24,
            blockstun=16,
            knockback=235,
            block_knockback=215,
            hitstop=11,
            knockdown=True,
            launch=(250, -140),
            land_lag=7,
            spark="heavy",
            shake=0.5,
            cancels=("air_ult", "air_sk_ult", "air_sp_ult"),
        ),
        "air_sk": AttackData(
            name="Aerial Ora Rush",
            startup=8,
            active=20,
            recovery=14,
            cost=25,
            damage=26,
            hitbox=(10, 62, 72, 38),
            level="overhead",
            hitstun=18,
            blockstun=12,
            knockback=120,
            hitstop=4,
            rehit=4,
            move_vx=210,
            knockdown=True,
            launch=(230, -145),
            spark="heavy",
            shake=0.5,
            land_lag=6,
            cancels=("air_ult", "air_sk_ult", "air_sp_ult"),
        ),
        "air_ult": AttackData(
            name="Crazy Diamond Dive",
            startup=12,
            active=18,
            recovery=18,
            cost=100,
            damage=42,
            hitbox=(10, 62, 86, 52),
            level="overhead",
            hitstun=24,
            blockstun=16,
            knockback=150,
            hitstop=5,
            rehit=5,
            move_vx=340,
            invuln=(0, 28),
            knockdown=True,
            launch=(380, -190),
            spark="ultimate",
            shake=1.05,
            flash=True,
            scaling_floor=0.60,
            chip=0.18,
            land_lag=9,
        ),

        # 5. Combinações
        "throw": AttackData(
            name="Crazy Diamond Counter",
            startup=4,
            active=10,
            recovery=18,
            damage=124,
            hitbox=(12, 68, 70, 28),
            level="mid",
            hitstun=26,
            blockstun=16,
            knockback=250,
            hitstop=13,
            move_vx=240,
            move_window=(2, 10),
            invuln=(0, 18),
            knockdown=True,
            launch=(280, 240),
            spark="heavy",
            shake=0.65,
        ),
        "sk_ult": AttackData(
            name="DORA DORA DORA!",
            startup=12,
            active=32,
            recovery=24,
            cost=100,
            damage=35,
            hitbox=(14, 84, 98, 48),
            level="mid",
            hitstun=22,
            blockstun=15,
            knockback=140,
            hitstop=4,
            rehit=4,
            move_vx=330,
            move_window=(2, 40),
            invuln=(0, 36),
            knockdown=True,
            launch=(430, 315),
            spark="ultimate",
            shake=1.15,
            flash=True,
            scaling_floor=0.65,
            chip=0.20,
        ),
        "air_sk_ult": AttackData(
            name="Aerial DORA DORA",
            startup=12,
            active=30,
            recovery=20,
            cost=100,
            damage=34,
            hitbox=(10, 72, 92, 50),
            level="overhead",
            hitstun=22,
            blockstun=15,
            knockback=130,
            hitstop=4,
            rehit=4,
            move_vx=260,
            hover_air=True,
            invuln=(0, 34),
            knockdown=True,
            launch=(360, -220),
            spark="ultimate",
            shake=1.1,
            flash=True,
            scaling_floor=0.65,
            chip=0.20,
            land_lag=10,
        ),
        "sp_ult": AttackData(
            name="Crazy Diamond: Restoration Burst",
            startup=6,
            active=1,
            recovery=14,
            cost=100,
            projectile=time_stop_effect,
            projectile_frame=4,
            invuln=(0, 30),
            spark="ultimate",
            shake=1.0,
            flash=True,
        ),
        "air_sp_ult": AttackData(
            name="Restoration Burst: Aerial Execution",
            startup=10,
            active=18,
            recovery=20,
            cost=100,
            damage=128,
            hitbox=(10, 62, 88, 52),
            level="overhead",
            hitstun=44,
            blockstun=28,
            knockback=390,
            hitstop=20,
            teleport=(6, 38),
            move_vx=320,
            hover_air=True,
            invuln=(0, 36),
            knockdown=True,
            launch=(410, -200),
            spark="ultimate",
            shake=1.15,
            flash=True,
            scaling_floor=0.65,
            chip=0.20,
            land_lag=10,
        ),
    }

    poses = {
        "idle": [
            P(lean=4, hip=(0, 0.0), sp_hover_y=-16.0, sp_hover_x=28.0),
            P(lean=5, hip=(0, 0.8), sp_hover_y=-18.5, sp_hover_x=29.0),
            P(lean=4, hip=(0, 0.0), sp_hover_y=-16.0, sp_hover_x=28.0),
            P(lean=3, hip=(0, -0.6), sp_hover_y=-14.0, sp_hover_x=27.0),
        ],
        "lp": [
            P(lean=4, sp_punch=True, sp_ext=8.0, sp_hover_x=30.0, sp_hover_y=-15.0),
            P(lean=6, sp_punch=True, sp_ext=18.0, sp_hover_x=33.0, sp_hover_y=-14.0),
            P(lean=6, sp_punch=True, sp_ext=18.0, sp_hover_x=33.0, sp_hover_y=-14.0),
            P(lean=4, sp_hover_x=28.0, sp_hover_y=-16.0),
        ],
        "lk": [
            P(lean=3, sp_kick=True, sp_kick_ext=8.0, sp_hover_x=30.0, sp_hover_y=-15.0),
            P(lean=6, sp_kick=True, sp_kick_ext=22.0, sp_hover_x=35.0, sp_hover_y=-14.0),
            P(lean=6, sp_kick=True, sp_kick_ext=22.0, sp_hover_x=35.0, sp_hover_y=-14.0),
            P(lean=4, sp_hover_x=28.0, sp_hover_y=-16.0),
        ],
        "cr_lk": [
            dict(CROUCH, sp_kick=True, sp_kick_ext=8.0, sp_hover_x=30.0, sp_hover_y=-12.0),
            dict(CROUCH, sp_kick=True, sp_kick_ext=22.0, sp_hover_x=35.0, sp_hover_y=-11.0),
            dict(CROUCH, sp_kick=True, sp_kick_ext=22.0, sp_hover_x=35.0, sp_hover_y=-11.0),
            CROUCH,
        ],
        "air_lk": [
            P(ground=False, lean=2, sp_kick=True, sp_kick_ext=10.0, sp_hover_x=32.0, sp_hover_y=-14.0),
            P(ground=False, lean=6, sp_kick=True, sp_kick_ext=22.0, sp_hover_x=36.0, sp_hover_y=-13.0),
            P(ground=False, lean=6, sp_kick=True, sp_kick_ext=22.0, sp_hover_x=36.0, sp_hover_y=-13.0),
            P(ground=False, sp_hover_x=28.0, sp_hover_y=-16.0),
        ],
        "hv": [
            P(lean=3, sp_punch=True, sp_ext=6.0, sp_hover_x=28.0, sp_hover_y=-17.0),
            P(lean=8, hip=(2, 0), leg_f=(32, 8), leg_b=(-28, -12), sp_punch=True, sp_ext=24.0, sp_hover_x=36.0, sp_hover_y=-13.0),
            P(lean=8, hip=(2, 0), leg_f=(32, 8), leg_b=(-28, -12), sp_punch=True, sp_ext=24.0, sp_hover_x=36.0, sp_hover_y=-13.0),
            P(lean=4, sp_hover_x=28.0, sp_hover_y=-16.0),
        ],
        "sp": [
            P(lean=4, sp_punch=True, sp_ext=12.0, sp_hover_x=30.0, sp_hover_y=-15.0, star_finger_len=10.0),
            P(lean=7, hip=(2, 0), sp_punch=True, sp_ext=22.0, sp_hover_x=35.0, sp_hover_y=-14.0, star_finger_len=22.0),
            P(lean=7, hip=(2, 0), sp_punch=True, sp_ext=22.0, sp_hover_x=35.0, sp_hover_y=-14.0, star_finger_len=22.0),
            P(lean=4, sp_hover_x=28.0, sp_hover_y=-16.0),
        ],
        "cr_sp": [
            dict(CROUCH, sp_punch=True, sp_ext=12.0, sp_hover_x=30.0, sp_hover_y=-12.0, star_finger_len=10.0),
            dict(CROUCH, sp_punch=True, sp_ext=22.0, sp_hover_x=35.0, sp_hover_y=-11.0, star_finger_len=22.0),
            dict(CROUCH, sp_punch=True, sp_ext=22.0, sp_hover_x=35.0, sp_hover_y=-11.0, star_finger_len=22.0),
            CROUCH,
        ],
        "air_sp": [
            P(ground=False, lean=3, sp_punch=True, sp_ext=12.0, sp_hover_x=30.0, sp_hover_y=-15.0, star_finger_len=10.0),
            P(ground=False, lean=7, sp_punch=True, sp_ext=22.0, sp_hover_x=35.0, sp_hover_y=-14.0, star_finger_len=22.0),
            P(ground=False, lean=7, sp_punch=True, sp_ext=22.0, sp_hover_x=35.0, sp_hover_y=-14.0, star_finger_len=22.0),
            P(ground=False, sp_hover_x=28.0, sp_hover_y=-16.0),
        ],
        "sk": [
            P(lean=6, sp_punch=True, sp_ext=16.0, sp_hover_x=34.0, sp_hover_y=-15.0, ora_barrage=True),
            P(lean=8, sp_punch=True, sp_ext=20.0, sp_hover_x=36.0, sp_hover_y=-14.0, ora_barrage=True),
            P(lean=8, sp_punch=True, sp_ext=18.0, sp_hover_x=35.0, sp_hover_y=-15.0, ora_barrage=True),
            P(lean=4, sp_hover_x=28.0, sp_hover_y=-16.0),
        ],
        "ult": [
            P(lean=3, sp_punch=True, sp_ext=8.0, sp_hover_x=30.0, sp_hover_y=-18.0),
            P(lean=9, hip=(3, 0), leg_f=(34, 10), leg_b=(-30, -14), sp_punch=True, sp_ext=26.0, sp_hover_x=38.0, sp_hover_y=-12.0),
            P(lean=9, hip=(3, 0), leg_f=(34, 10), leg_b=(-30, -14), sp_punch=True, sp_ext=26.0, sp_hover_x=38.0, sp_hover_y=-12.0),
            P(lean=4, sp_hover_x=28.0, sp_hover_y=-16.0),
        ],
        "sk_ult": [
            P(lean=5, sp_punch=True, sp_ext=16.0, sp_hover_x=35.0, sp_hover_y=-16.0, ora_barrage=True),
            P(lean=8, sp_punch=True, sp_ext=22.0, sp_hover_x=38.0, sp_hover_y=-14.0, ora_barrage=True, jo_back=True),
            P(lean=8, sp_punch=True, sp_ext=20.0, sp_hover_x=37.0, sp_hover_y=-15.0, ora_barrage=True, jo_back=True),
            P(lean=4, sp_hover_x=28.0, sp_hover_y=-16.0),
        ],
        "f_sk": [
            P(lean=5, sp_punch=True, sp_ext=14.0, sp_hover_x=34.0, sp_hover_y=-15.0, ora_barrage=True),
            P(lean=8, hip=(2, 0), sp_punch=True, sp_ext=24.0, sp_hover_x=38.0, sp_hover_y=-13.5, ora_barrage=True),
            P(lean=8, hip=(2, 0), sp_punch=True, sp_ext=22.0, sp_hover_x=37.0, sp_hover_y=-14.0, ora_barrage=True),
            P(lean=4, sp_hover_x=28.0, sp_hover_y=-16.0),
        ],
        "f_ult": [
            P(lean=6, sp_punch=True, sp_ext=16.0, sp_hover_x=35.0, sp_hover_y=-15.5, ora_barrage=True),
            P(lean=9, hip=(3, 0), leg_f=(34, 10), leg_b=(-30, -14), sp_punch=True, sp_ext=26.0, sp_hover_x=39.0, sp_hover_y=-13.0, ora_barrage=True),
            P(lean=9, hip=(3, 0), leg_f=(34, 10), leg_b=(-30, -14), sp_punch=True, sp_ext=24.0, sp_hover_x=38.0, sp_hover_y=-13.5, ora_barrage=True),
            P(lean=4, sp_hover_x=28.0, sp_hover_y=-16.0),
        ],
        "sp_ult": [
            P(lean=5, sp_punch=True, sp_ext=16.0, sp_hover_x=35.0, sp_hover_y=-16.0, ora_barrage=True),
            P(lean=9, sp_punch=True, sp_ext=24.0, sp_hover_x=38.0, sp_hover_y=-14.0, ora_barrage=True),
            P(lean=9, sp_punch=True, sp_ext=22.0, sp_hover_x=37.0, sp_hover_y=-15.0, ora_barrage=True),
            P(lean=4, sp_hover_x=28.0, sp_hover_y=-16.0),
        ],
    }

    # Video-inspired sequences: distinct height, reach and visual rhythm.
    rushes = {'sk':(12,3,18),'f_sk':(22,3,14),'f_ult':(22,3,21),'cr_sk':(9,4,22),
              'cr_ult':(15,3,23),'air_sk':(9,4,18),'air_ult':(15,3,23),
              'sk_ult':(48,3,11),'air_sk_ult':(22,3,18)}
    for slot,(hits,gap,dmg) in rushes.items():
        m=moves[slot]; air=slot.startswith('air'); low=slot.startswith('cr')
        moves[slot]=replace(m,active=hits*gap,rehit=gap,damage=dmg,hitstop=1,hitstun=24,
            move_vx=0,move_window=None,knockback=m.knockback,hover_air=air,
            hitbox=(10,88 if not low else 66,102,76 if not low else 55),flash=False)
        base=P(ground=not air,lean=-3,sp_hover_x=25.,sp_hover_y=-14.,ora_barrage=False,sp_punch=False,jo_power=0.)
        prep=dict(base,lean=-7,sp_hover_x=30.,jo_power=.7)
        hit=dict(base,lean=3,sp_hover_x=37.,sp_hover_y=-9. if low else -16.,sp_punch=True,ora_barrage=True,sp_ext=20.,jo_power=1.,jo_y=-8. if slot=="cr_sk" else 10. if low else 5. if air else 0.)
        if slot=="sk_ult":
            hit["jo_back"]=True; base["jo_back"]=False; prep["jo_back"]=False
        end=dict(hit,ora_barrage=False,sp_ext=30.,jo_y=-13. if slot=='cr_sk' else 0.)
        poses[slot]=[base,prep,prep,hit,dict(hit,sp_hover_x=42.),dict(hit,sp_hover_x=33.),hit,end,dict(end,jo_power=.3),base]
    for slot,m in moves.items():
        if slot in rushes:continue
        air=slot.startswith('air'); low=slot.startswith('cr'); kick='lk' in slot
        base=P(ground=not air,lean=-3,sp_hover_x=25.,sp_hover_y=-16.,sp_punch=False,sp_kick=False,sp_ext=0.,sp_kick_ext=0.,star_finger_len=0.,jo_power=0.,jo_y=0.,jo_point=False)
        if low:base.update(leg_f=(75,-40),leg_b=(50,-65))
        if slot in ('sp_ult','air_sp_ult'):
            point=dict(base,jo_point=True,arm_f=(90,90),jo_power=1.,sp_hover_x=25.)
            poses[slot]=[base,dict(point,jo_power=.3),point,point,dict(point,jo_power=.5),base]
        else:
            power=.85 if m.cost>=25 else .0; finger=22. if slot in ('sp','f_sp','cr_sp','air_sp') else 0.
            prep=dict(base,lean=-7,sp_hover_x=22.,sp_punch=not kick,sp_kick=kick,jo_power=power*.5)
            hit=dict(base,lean=5,sp_hover_x=39.,sp_punch=not kick,sp_kick=kick,sp_ext=26. if m.cost or 'hv' in slot else 17.,sp_kick_ext=22.,star_finger_len=finger,jo_power=power,jo_y=-17. if slot=='cr_hv' else 16. if slot=='air_d_hv' else 0.)
            poses[slot]=[base,prep,hit,dict(hit,sp_ext=hit['sp_ext']*.8),base]
    moves['air_sp_ult']=replace(moves['sp_ult'],name='Restoration Burst aéreo',hover_air=True,land_lag=8)
    for dst,src in [('il_ult','sp_ult'),('air_il_ult','air_sp_ult'),('d_air_hv','air_d_hv')]:
        moves[dst]=replace(moves[src]);poses[dst]=poses[src]

    # Restoration Burst + 155-hit DORA combo (U + L): Josuke dashes first; if the dash connects,
    # the opponent is frozen, Josuke turns his back and the 155-hit barrage begins.
    moves['hv_ult'] = AttackData(name='Crazy Diamond: DORA 155', startup=10,
        active=310, recovery=22, damage=12, hitbox=(10,98,118,102),
        rehit=2, hitstop=0, hitstun=30, blockstun=20, knockback=320,
        move_vx=520, move_window=(1, 10), cost=100,
        invuln=(0,320), spark='ultimate', shake=.7,
        launch=(330,255), knockdown=True, scaling_floor=.60, flash=False)
    dash = P(lean=-18, hip=(4,0), leg_f=(42,9), leg_b=(-31,-12), sp_hover_x=16., sp_hover_y=-15., sp_punch=False, ora_barrage=False, sp_ext=0., jo_y=0., jo_dash=True)
    backrush = P(lean=-5,sp_hover_x=38.,sp_hover_y=-16.,sp_punch=True,ora_barrage=True,sp_ext=22.,jo_power=1.,jo_y=0.,jo_back=True)
    high = dict(backrush,sp_hover_y=-25.,jo_y=-14.)
    finish = dict(high,ora_barrage=False,sp_ext=34.,jo_y=-18.)
    rest = P(lean=-3,sp_hover_x=25.,sp_hover_y=-16.,sp_punch=False,ora_barrage=False,sp_ext=0.,jo_y=0.)
    poses['hv_ult'] = [rest,dash,backrush,backrush,high,high,finish,rest]

    # Rework: no Star Finger or time stop; all attacks are Crazy Diamond techniques.
    names={'lp':'Toque rápido','lk':'Chute lateral','hv':'Crazy Diamond: impacto','sp':'DORA: impacto restaurador','sk':'DORA DORA: rajada','ult':'Diamante: esmagamento','f_lp':'Passo e golpe','f_lk':'Joelhada','f_hv':'Punho de diamante','f_sp':'Fragmento restaurado','f_sk':'Investida DORA','f_ult':'Crazy Diamond: Overdrive','cr_lp':'Toque baixo','cr_lk':'Varredura','cr_hv':'Impacto no solo','cr_sp':'Pulso restaurador baixo','cr_sk':'DORA ascendente','cr_ult':'Tempestade DORA','air_lp':'Toque aéreo','air_lk':'Chute aéreo','air_hv':'Queda de diamante','air_d_hv':'Mergulho do Stand','air_sp':'Pulso restaurador aéreo','air_sk':'DORA aéreo','air_ult':'Diamante celeste','throw':'Contra-ataque de Crazy Diamond','sk_ult':'DORA DORA: 111','air_sk_ult':'DORA celeste','sp_ult':'Restauração explosiva','air_sp_ult':'Restauração celeste','il_ult':'Restauração explosiva','air_il_ult':'Restauração celeste','d_air_hv':'Mergulho do Stand','hv_ult':'Crazy Diamond: DORA 212'}
    for slot,m in list(moves.items()):
        projectile=m.projectile
        if projectile:
            projectile=replace(projectile,name='Crazy Diamond: Fragmento restaurado' if 'Finger' in projectile.name else 'Crazy Diamond: Restoration Burst',colors=((255,237,192),(173,55,248)),kind='ball')
        moves[slot]=replace(m,name=names.get(slot,m.name),projectile=projectile)
    for dst,src,n in [('air_d_lp','air_lp','Toque diagonal'),('air_d_lk','air_lk','Chute descendente'),('air_d_sp','air_sp','Pulso descendente'),('air_d_sk','air_sk','DORA descendente'),('air_d_ult','air_ult','Impacto restaurador no solo'),('air_hv_ult','air_sk_ult','DORA: tempestade aérea')]:
        moves[dst]=replace(moves[src],name=n,hover_air=True,land_lag=8)
    # Long barrages use real repeated collision, reduced per-hit damage, no time-stop.
    for slot,hits,damage in [('sk_ult',111,5),('hv_ult',212,3),('air_hv_ult',48,12)]:
        m=moves[slot];moves[slot]=replace(m,startup=10,active=hits*2,rehit=2,recovery=24,damage=damage,hitstop=0,hitstun=24,move_vx=0,move_window=None,hitbox=(8,98,128,100),invuln=None,knockback=320,launch=(280,180),knockdown=True,flash=False,hover_air=slot.startswith('air'),scaling_floor=.65)
    # A real aerial hit, instead of an offset stationary projectile.
    moves['air_sp_ult']=replace(moves['air_sp_ult'],projectile=None,damage=310,hitbox=(8,96,120,94),startup=12,active=8,recovery=20,hover_air=True,knockdown=True,launch=(290,-130))
    moves['air_il_ult']=replace(moves['air_sp_ult'])
    poses['intro']=[P(lean=-7,arm_f=(40,165),arm_b=(-10,20)),P(lean=-3,arm_f=(60,155),arm_b=(-5,24)),P(lean=-5,arm_f=(20,30),arm_b=(-15,20))]
    poses['win']=[P(lean=-9,arm_f=(45,163),arm_b=(-10,20)),P(lean=-7,arm_f=(43,160),arm_b=(-10,20))]
    # Josuke Kujo é o sprite principal (maior que os outros personagens: scale=1.08), com seus pés no chão se movendo,
    # acompanhado pelo Crazy Diamond voando ao lado/acima sem tocar no chão (jotaro_stand=True)
    rig = dict(
        scale=1.08,
        skin=(242, 194, 156),
        hair=(26, 26, 36),
        hair_style="josuke_pompadour",
        eye=(56, 158, 138),
        josuke_stand=True,
        josuke_attire=True,
        torso=(16, 18, 48),
        under=(26, 50, 112),
        belt=(214, 186, 86),
        arm_up=(30, 30, 40),
        arm_lo=(30, 30, 40),
        glove=None,
        leg_up=(28, 28, 38),
        leg_lo=(26, 26, 36),
        boot=(22, 22, 30),
        armor=None,
        aura=(168, 56, 244),
        canvas_w=300,
    )

    return CharacterData(
        id="josuke",
        name="Josuke",
        anime="JoJo's Bizarre Adventure",
        title="Josuke Higashikata & Crazy Diamond",
        accent=(174, 72, 249),
        moves=moves,
        rig=rig,
        poses=poses,
        walk_speed=152,
        back_speed=124,
        dash_speed=405,
        jump_velocity=475,
        max_health=1650,
    )


def animation(slot,u,m):
    import math
    air=slot.startswith('air') or slot=='d_air_hv'; low=slot.startswith('cr') or slot.startswith('air_d')
    q=max(0.,min(1.,(u-1/3)*3)); active=1/3<=u<2/3
    strength=min(1.,u*5,(1-u)*5); rush=m.rehit>0 and m.active>=12
    kick='lk' in slot or ('combo_lk' in slot and not rush); dash=slot.startswith('f_') or slot=='hv_ult'
    sweep=slot in ('cr_hv','air_d_hv','d_air_hv','air_d_ult','ult')
    style='rush' if rush else 'kick' if kick else 'restore' if 'sp' in slot or 'il_ult' in slot else 'slam' if sweep else 'dash' if dash else 'punch'
    if m.cost>=75:style='superrush' if rush else 'superrestore'
    p=P(ground=not air,lean=(-8 if not active else 7 if dash else 1)*strength,hip=(2*strength,0),leg_f=(28,-7),leg_b=(-27,-10),arm_f=(22,45),arm_b=(-12,24),sp_hover_x=26+13*strength,sp_hover_y=-15+(10 if low else 0),sp_punch=active and not kick,sp_kick=active and kick,ora_barrage=active and rush,sp_ext=18+12*strength,sp_kick_ext=24*strength,ora_phase=q*m.active/2,jo_power=strength,jo_hide_stand=False,jo_style=style,jo_u=u,jo_phase=q*m.active,jo_active=active)
    if low:p.update(leg_f=(65,-45),leg_b=(43,-65),lean=15*strength)
    if air:p.update(leg_f=(46,-35),leg_b=(-32,-55))
    if sweep and active:p.update(sp_hover_y=-4,lean=16,sp_ext=30)
    if slot.startswith('combo_'):
        step=int(slot.rsplit('_',1)[1]); leg=slot.startswith('combo_lk')
        if (leg and step==3) or (not leg and step==3):
            p.update(ora_barrage=active,sp_punch=active,sp_kick=False,jo_style='rush',ora_phase=q*10)
        elif not leg and step==4:
            p.update(sp_hover_y=-28,sp_ext=22,lean=-7,arm_f=(45,150))
        elif leg and step==2:
            p.update(sp_kick=active,sp_punch=False,sp_kick_ext=28,lean=-12,sp_hover_y=-10)
        else:
            p.update(sp_ext=13+step*6,lean=step*3*strength)
    if slot=='throw':p.update(arm_f=(85,90),sp_ext=11)
    return p

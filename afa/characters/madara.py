"""Madara Uchiha - fiery Uchiha pressure, wood style and Susanoo-powered finishers."""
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
    throw,
)


def P(**kw):
    return kw


CROUCH = P(
    lean=16,
    hip=(1, 0),
    leg_f=(85, -42),
    leg_b=(56, -70),
    arm_f=(46, 120),
    arm_b=(8, 94),
    head=(1, 1),
)

BLUE = ((242, 252, 255), (82, 174, 255))
FIRE = ((255, 245, 204), (255, 112, 34))
WOOD = ((210, 238, 152), (120, 92, 48))
METEOR = ((255, 232, 182), (255, 118, 48))


def build():
    fireball_proj = ProjectileData(
        name='madara:fireball', damage=108, speed=460.0, size=(124, 82), spawn=(48, 62),
        lifetime=56, power=5, kind='ball', colors=FIRE, hitstun=24, blockstun=16,
        knockback=210, block_knockback=180, hitstop=11, knockdown=True,
        launch=(225, 170), spark='heavy', shake=0.55, flash=True, fire_blast=True)

    flame_wave_proj = ProjectileData(
        name='madara:flamewave', damage=132, speed=360.0, size=(200, 116), spawn=(58, 70),
        lifetime=54, power=6, kind='ball', colors=FIRE, hitstun=26, blockstun=17,
        knockback=250, block_knockback=220, hitstop=12, knockdown=True,
        launch=(290, 180), spark='heavy', shake=0.72, flash=True, fire_blast=True)

    wood_dragon_proj = ProjectileData(
        name='madara:wooddragon', damage=124, speed=330.0, size=(196, 108), spawn=(56, 56),
        lifetime=66, power=6, kind='ball', colors=WOOD, hitstun=26, blockstun=18,
        knockback=205, block_knockback=190, hitstop=12, launch=(235, 190),
        knockdown=True, spark='heavy', shake=0.62, flash=True)

    susanoo_wave_proj = ProjectileData(
        name='madara:susanoowave', damage=136, speed=520.0, size=(170, 110), spawn=(54, 62),
        lifetime=46, power=6, kind='ball', colors=BLUE, hitstun=26, blockstun=18,
        knockback=255, block_knockback=222, hitstop=12, knockdown=True,
        launch=(295, 205), spark='heavy', shake=0.75, flash=True)

    susanoo_burst_proj = ProjectileData(
        name='madara:susanooburst', damage=152, speed=0.0, size=(150, 130), spawn=(22, 64),
        lifetime=26, power=7, kind='ball', colors=BLUE, hitstun=28, blockstun=18,
        knockback=280, block_knockback=250, hitstop=13, knockdown=True,
        launch=(305, 220), spark='heavy', shake=0.85, flash=True)

    meteor_proj = ProjectileData(
        name='madara:meteor', damage=318, speed=120.0, vy=-55.0, size=(255, 235), spawn=(118, 200),
        lifetime=100, power=10, kind='ball', colors=METEOR, hitstun=44, blockstun=28,
        knockback=420, block_knockback=380, hitstop=22, knockdown=True,
        launch=(435, 330), spark='ultimate', shake=1.45, flash=True, scaling_floor=0.60, chip=0.20)

    meteor_big_proj = ProjectileData(
        name='madara:meteorbig', damage=360, speed=92.0, vy=-50.0, size=(290, 270), spawn=(134, 216),
        lifetime=110, power=11, kind='ball', colors=METEOR, hitstun=48, blockstun=30,
        knockback=450, block_knockback=400, hitstop=24, knockdown=True,
        launch=(455, 350), spark='ultimate', shake=1.65, flash=True, scaling_floor=0.62, chip=0.22)

    giant_susanoo_proj = ProjectileData(
        name='madara:giantsusanoo', damage=286, speed=0.0, size=(265, 215), spawn=(108, 170),
        lifetime=82, power=10, kind='ball', colors=BLUE, hitstun=40, blockstun=26,
        knockback=360, block_knockback=330, hitstop=20, knockdown=True,
        launch=(395, 295), spark='ultimate', shake=1.30, flash=True, scaling_floor=0.56, chip=0.18)

    moves = {
        'lp': light_punch(name='Uchiha Jab', damage=36, hitbox=(12, 62, 34, 16), move_vx=24,
                          cancels=('lp','lk','hv','sp','sk','ult','f_lp','f_hv','f_sp')),
        'lk': light_kick(name='Roundhouse Kick', damage=44, hitbox=(14, 42, 48, 18), move_vx=42,
                         knockback=112, cancels=('lk','hv','sp','sk','ult','f_hv','f_sp','f_sk')),
        'hv': heavy(name='Armor Breaker', startup=9, active=4, recovery=16, damage=88,
                    hitbox=(10, 66, 44, 26), move_vx=74, knockback=185,
                    spark='heavy', shake=0.40, cancels=('sp','sk','ult','f_sp','f_sk')),
        'sp': AttackData(name='Majestic Destroyer Flame', startup=12, active=1, recovery=22, cost=25,
                         projectile=fireball_proj, projectile_frame=9, spark='heavy',
                         cancels=('ult','sp_ult','sk_ult')),
        'sk': AttackData(name='Wood Dragon', startup=13, active=1, recovery=20, cost=25,
                         projectile=wood_dragon_proj, projectile_frame=10, spark='heavy',
                         cancels=('ult','f_ult','sp_ult')),
        'ult': AttackData(name='Susanoo Shockwave', startup=15, active=1, recovery=24, cost=100,
                          projectile=susanoo_burst_proj, projectile_frame=11, invuln=(0,24),
                          spark='ultimate'),

        'f_lp': light_punch(name='Dash Elbow', damage=40, hitbox=(18, 62, 40, 16), move_vx=72,
                            knockback=115, spark='light', cancels=('lk','hv','sp','sk','ult','f_sp','f_sk')),
        'f_lk': light_kick(name='Advancing Knee', damage=48, hitbox=(18, 54, 42, 18), move_vx=96,
                           knockback=126, spark='medium', cancels=('hv','sp','sk','ult','f_sp','f_sk')),
        'f_hv': AttackData(name='Launcher Kick', startup=10, active=5, recovery=16, damage=96,
                           hitbox=(18, 82, 44, 54), level='overhead', hitstun=24, blockstun=16,
                           knockback=185, hitstop=11, move_vx=135, knockdown=True, launch=(245, 215),
                           spark='heavy', shake=0.52, cancels=('sp','sk','ult','f_sp','f_sk')),
        'f_sp': AttackData(name='Dragon Flame Loud Singing', startup=13, active=1, recovery=22, cost=25,
                           projectile=flame_wave_proj, projectile_frame=10, spark='heavy',
                           cancels=('ult','f_ult','sp_ult')),
        'f_sk': AttackData(name='Susanoo Blade', startup=14, active=1, recovery=22, cost=30,
                           projectile=susanoo_wave_proj, projectile_frame=10, invuln=(0,14), spark='heavy',
                           cancels=('ult','f_ult','sp_ult')),
        'f_ult': AttackData(name='Tengai Shinsei', startup=22, active=1, recovery=30, cost=100,
                            projectile=meteor_proj, projectile_frame=17, invuln=(0,34), spark='ultimate'),

        'cr_lp': crouch_light_punch(name='Low Palm', hitbox=(12, 38, 40, 16),
                                    cancels=('cr_lp','cr_lk','cr_hv','hv','sp','sk','ult','cr_sp','cr_sk')),
        'cr_lk': crouch_light_kick(name='Low Sweep', hitbox=(12, 34, 82, 30),
                                   cancels=('cr_lk','cr_hv','hv','sp','sk','ult','cr_sp','cr_sk')),
        'cr_hv': crouch_heavy(name='Rising Slash', hitbox=(10, 92, 36, 54), launch=(80, 398),
                              cancels=('sp','sk','ult','cr_sp','cr_sk','cr_ult')),
        'cr_sp': AttackData(name='Ground Firestorm', startup=12, active=1, recovery=21, cost=20,
                            projectile=fireball_proj, projectile_frame=9, spark='heavy',
                            cancels=('ult','cr_ult','sp_ult')),
        'cr_sk': AttackData(name='Ribcage Susanoo', startup=13, active=1, recovery=22, cost=25,
                            projectile=susanoo_burst_proj, projectile_frame=10, invuln=(0,16), spark='heavy',
                            cancels=('ult','cr_ult','sp_ult')),
        'cr_ult': AttackData(name='Heavenly Meteors', startup=20, active=1, recovery=28, cost=100,
                             projectile=meteor_big_proj, projectile_frame=15, invuln=(0,36), spark='ultimate'),

        'air_lp': air_light_punch(name='Aerial Punch', hitbox=(8, 58, 38, 22),
                                  cancels=('air_lk','air_hv','air_sp','air_sk','air_ult')),
        'air_lk': air_light_kick(name='Aerial Kick', hitbox=(6, 46, 42, 24),
                                 cancels=('air_hv','air_sp','air_sk','air_ult')),
        'air_hv': air_heavy(name='Aerial Slam', startup=8, active=10, recovery=12, damage=88,
                            hitbox=(8, 54, 48, 34), move_vx=98, knockdown=True, launch=(190,-145),
                            spark='heavy', shake=0.44, cancels=('air_sp','air_sk','air_ult')),
        'air_d_hv': AttackData(name='Descend Heel', startup=9, active=12, recovery=12, damage=98,
                               hitbox=(8,50,56,44), level='overhead', hitstun=24, blockstun=16,
                               knockback=182, hitstop=10, move_vx=135, knockdown=True, launch=(225,-160),
                               spark='heavy', shake=0.52, land_lag=7, cancels=('air_sp','air_sk','air_ult')),
        'air_sp': AttackData(name='Aerial Fire Release', startup=11, active=1, recovery=18, cost=25,
                             projectile=fireball_proj, projectile_frame=8, hover_air=True,
                             spark='heavy', land_lag=7),
        'air_sk': AttackData(name='Aerial Susanoo Slash', startup=12, active=1, recovery=18, cost=30,
                             projectile=susanoo_wave_proj, projectile_frame=8, hover_air=True,
                             spark='heavy', land_lag=7),
        'air_ult': AttackData(name='Aerial Wood Dragon', startup=16, active=1, recovery=22, cost=100,
                              projectile=wood_dragon_proj, projectile_frame=12, hover_air=True,
                              invuln=(0,26), spark='ultimate', land_lag=10),

        'throw': throw(name='War Fan Throw', damage=126, throw_release=18, launch=(255,245), spark='heavy'),
        'sk_ult': AttackData(name='Perfect Susanoo', startup=18, active=1, recovery=28, cost=100,
                             projectile=giant_susanoo_proj, projectile_frame=14, invuln=(0,32), spark='ultimate'),
        'sp_ult': AttackData(name='Great Meteor', startup=18, active=1, recovery=30, cost=100,
                             projectile=meteor_big_proj, projectile_frame=14, invuln=(0,36), spark='ultimate'),
        'air_sk_ult': AttackData(name='Aerial Perfect Susanoo', startup=18, active=1, recovery=26, cost=100,
                                 projectile=giant_susanoo_proj, projectile_frame=14, hover_air=True,
                                 invuln=(0,32), spark='ultimate', land_lag=10),
        'air_sp_ult': AttackData(name='Aerial Great Meteor', startup=18, active=1, recovery=28, cost=100,
                                 projectile=meteor_big_proj, projectile_frame=14, hover_air=True,
                                 invuln=(0,32), spark='ultimate', land_lag=10),
    }

    poses = {
        'idle': [
            P(lean=4, hip=(0,0.0), arm_f=(48,150), arm_b=(8,95)),
            P(lean=5, hip=(0,0.8), arm_f=(48,150), arm_b=(8,95)),
            P(lean=4, hip=(0,0.0), arm_f=(48,150), arm_b=(8,95)),
            P(lean=3, hip=(0,-0.6), arm_f=(48,150), arm_b=(8,95)),
        ],
        'sp': [P(lean=-4, arm_f=(30,110), arm_b=(12,96)), P(lean=8, arm_f=(12,22), arm_b=(36,132), madara_channel='fire'), P(lean=8, arm_f=(12,22), arm_b=(36,132), madara_channel='fire'), P()],
        'sk': [P(lean=-2, arm_f=(36,122), arm_b=(16,108)), P(lean=10, arm_f=(58,162), arm_b=(26,128), madara_channel='wood'), P(lean=10, arm_f=(58,162), arm_b=(26,128), madara_channel='wood'), P()],
        'ult': [P(lean=-10, arm_f=(58,160), arm_b=(44,150)), P(lean=18, arm_f=(88,90), arm_b=(88,90), madara_channel='susanoo'), P(lean=18, arm_f=(88,90), arm_b=(88,90), madara_channel='susanoo'), P()],
        'f_sp': [P(lean=-8, arm_f=(22,100), arm_b=(8,96)), P(lean=16, arm_f=(6,15), arm_b=(36,134), madara_channel='fire'), P(lean=16, arm_f=(6,15), arm_b=(36,134), madara_channel='fire'), P()],
        'f_sk': [P(lean=-8, arm_f=(-60,-25), arm_b=(16,115)), P(lean=18, arm_f=(78,70), arm_b=(32,130), madara_channel='susanoo'), P(lean=18, arm_f=(78,70), arm_b=(32,130), madara_channel='susanoo'), P()],
        'f_ult': [P(lean=-12, arm_f=(60,160), arm_b=(56,156)), P(lean=18, arm_f=(90,90), arm_b=(90,90), madara_channel='meteor'), P(lean=18, arm_f=(90,90), arm_b=(90,90), madara_channel='meteor'), P()],
        'cr_sk': [dict(CROUCH, arm_f=(-18,-8)), P(lean=14, arm_f=(154,170), arm_b=(100,150), madara_channel='susanoo'), P(lean=14, arm_f=(154,170), arm_b=(100,150), madara_channel='susanoo'), P()],
        'cr_ult': [dict(CROUCH, arm_f=(-16,-6)), P(lean=16, arm_f=(154,170), arm_b=(96,150), madara_channel='meteor'), P(lean=16, arm_f=(154,170), arm_b=(96,150), madara_channel='meteor'), P()],
        'air_sp': [P(ground=False, lean=-10, arm_f=(166,175)), P(ground=False, lean=18, arm_f=(70,68), arm_b=(42,140), madara_channel='fire'), P(ground=False, lean=18, arm_f=(70,68), arm_b=(42,140), madara_channel='fire'), P(ground=False)],
        'air_sk': [P(ground=False, lean=-10, arm_f=(-64,-30)), P(ground=False, lean=18, arm_f=(88,90), arm_b=(44,140), madara_channel='susanoo'), P(ground=False, lean=18, arm_f=(88,90), arm_b=(44,140), madara_channel='susanoo'), P(ground=False)],
        'sk_ult': [P(lean=-10, arm_f=(62,160), arm_b=(46,150)), P(lean=18, arm_f=(88,90), arm_b=(88,90), madara_channel='susanoo'), P(lean=18, arm_f=(88,90), arm_b=(88,90), madara_channel='susanoo'), P()],
        'sp_ult': [P(lean=-10, arm_f=(56,154), arm_b=(40,146)), P(lean=16, arm_f=(88,90), arm_b=(88,90), madara_channel='meteor'), P(lean=16, arm_f=(88,90), arm_b=(88,90), madara_channel='meteor'), P()],
    }

    rig = dict(
        skin=(235, 204, 173), hair=(30,37,33), hair_style='madara', eye=(153, 39, 44),
        madara_attire=True, torso=(55, 57, 62), under=(52, 54, 58), belt=(48, 48, 50),
        arm_up=(56, 58, 62), arm_lo=(58, 58, 62), leg_up=(58,58,62), leg_lo=(52,52,56),
        boot=(32,32,35), glove=(36,36,40), armor=None,
        aura=(92, 142, 255), canvas_w=196,
    )

    return CharacterData(
        id='madara', name='Madara', anime='Naruto', title='Uchiha · Edo Tensei', accent=(165, 72, 56),
        moves=moves, rig=rig, poses=poses, walk_speed=146, back_speed=120, dash_speed=398,
        jump_velocity=470, max_health=1780,
        ai={'preferred_range': 170, 'fireball_weight': 1.35, 'aggression': 1.18}
    )

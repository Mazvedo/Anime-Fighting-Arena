"""Vegeta (Super Saiyajin) - variações completas: Supernova Aérea (Pulo+L), Final Flash nas Costas (O+L), Gamma Burst Flash (I+L) e Explosão Final (Frente+L)."""
from attacks import AttackData, ProjectileData
from characters.base import *

KI_PURPLE = ((250, 235, 255), (170, 90, 255))
KI_YELLOW = ((255, 255, 235), (255, 230, 80))
KI_CYAN = ((230, 255, 255), (80, 210, 255))


def build():
    big_bang = ProjectileData(
        name="Big Bang Attack", damage=105, speed=250, size=(42, 42), spawn=(30, 46),
        lifetime=170, power=4, kind="ball", colors=KI_YELLOW, hitstun=24, blockstun=17,
        knockback=220, block_knockback=240, hitstop=12, knockdown=True,
        launch=(220, 260), spark="heavy", shake=0.5)
    galick = ProjectileData(
        name="Galick Gun", damage=90, speed=370, size=(64, 24), spawn=(34, 46),
        lifetime=140, power=3, kind="beam", colors=KI_PURPLE, hitstun=24, blockstun=17,
        knockback=210, block_knockback=230, hitstop=11, knockdown=True,
        launch=(240, 220), spark="heavy", shake=0.5)
    final_impact = ProjectileData(
        name="Final Impact", damage=88, speed=480, size=(48, 16), spawn=(34, 52),
        lifetime=110, power=3, kind="beam", colors=KI_CYAN, hitstun=22, blockstun=15,
        knockback=230, block_knockback=240, hitstop=11, knockdown=True,
        launch=(250, 200), spark="heavy", shake=0.45)
    final_flash = ProjectileData(
        name="Final Flash", damage=33, speed=0, size=(700, 76), spawn=(34, 46),
        lifetime=76, power=8, kind="beam", colors=KI_YELLOW, hitstun=18, blockstun=14,
        knockback=30, block_knockback=25, hitstop=2, knockdown=True,
        launch=(360, 270), spark="ultimate", shake=0.9, flash=True, scaling_floor=0.72,
        chip=0.04, rehit=4, extend_speed=3300.0)
    warp_final_flash = ProjectileData(
        name="Final Flash Instantâneo", damage=35, speed=0, size=(700, 78), spawn=(34, 46),
        lifetime=76, power=9, kind="beam", colors=KI_YELLOW, hitstun=18, blockstun=14,
        knockback=30, block_knockback=25, hitstop=2, knockdown=True,
        launch=(370, 280), spark="ultimate", shake=0.95, flash=True, scaling_floor=0.75,
        chip=0.04, rehit=4, extend_speed=3550.0)
    gamma_burst = ProjectileData(
        name="Gamma Burst Flash", damage=36, speed=0, size=(700, 86), spawn=(34, 46),
        lifetime=76, power=9, kind="beam", colors=KI_CYAN, hitstun=18, blockstun=14,
        knockback=35, block_knockback=28, hitstop=2, knockdown=True,
        launch=(380, 280), spark="ultimate", shake=1.0, flash=True, scaling_floor=0.75,
        chip=0.05, rehit=4, extend_speed=3600.0)
    super_galick = ProjectileData(
        name="Super Galick Gun", damage=32, speed=0, size=(700, 70), spawn=(34, 46),
        lifetime=76, power=8, kind="beam", colors=KI_PURPLE, hitstun=18, blockstun=14,
        knockback=30, block_knockback=25, hitstop=2, knockdown=True,
        launch=(350, 280), spark="ultimate", shake=0.9, flash=True, scaling_floor=0.72,
        chip=0.04, rehit=4, extend_speed=3250.0)
    supernova_big_bang = ProjectileData(
        name="Super Big Bang Gigante", damage=345, speed=270, vy=215, size=(128, 128), spawn=(36, 90),
        lifetime=195, power=9, kind="ball", colors=KI_YELLOW, hitstun=44, blockstun=29,
        knockback=350, block_knockback=330, hitstop=22, knockdown=True,
        launch=(350, 280), spark="ultimate", shake=1.0, flash=True, scaling_floor=0.60,
        chip=0.20)

    moves = {
        # --- NORMAIS EM PÉ ---
        "lp": light_punch(
            damage=32,
            cancels=("lp", "lk", "hv", "f_hv", "sp", "f_sp", "cr_sp", "sk", "f_sk", "ult", "cr_ult", "f_ult", "sk_ult", "sp_ult"),
        ),
        "lk": light_kick(
            damage=38,
            cancels=("lk", "hv", "f_hv", "sp", "f_sp", "cr_sp", "sk", "f_sk", "ult", "cr_ult", "f_ult", "sk_ult", "sp_ult"),
        ),
        "hv": heavy(
            name="Cotovelada", damage=88, startup=11, hitbox=(8, 68, 40, 24),
            cancels=("f_hv", "sp", "f_sp", "cr_sp", "sk", "f_sk", "ult", "cr_ult", "f_ult", "sk_ult", "sp_ult"),
        ),
        "f_hv": AttackData(
            name="Chute Giratório", startup=16, active=4, recovery=19,
            damage=74, hitbox=(8, 74, 48, 30), level="overhead", hitstun=22,
            blockstun=15, knockback=130, hitstop=10,
            cancels=("sp", "f_sp", "sk", "f_sk", "ult", "cr_ult", "f_ult", "sk_ult", "sp_ult"),
            spark="medium", shake=0.3),

        # --- NORMAIS AGACHADOS ---
        "cr_lp": crouch_light_punch(
            cancels=("cr_lp", "cr_lk", "cr_hv", "hv", "sp", "f_sp", "cr_sp", "sk", "ult", "cr_ult", "sk_ult"),
        ),
        "cr_lk": crouch_light_kick(
            cancels=("cr_lk", "cr_hv", "hv", "sp", "f_sp", "cr_sp", "sk", "ult", "cr_ult", "sk_ult"),
        ),
        "cr_hv": crouch_heavy(
            name="Chute Ascendente",
            cancels=("sp", "f_sp", "sk", "ult", "cr_ult", "sk_ult"),
        ),

        # --- GOLPES AÉREOS ---
        "air_lp": air_light_punch(cancels=("air_lk", "air_hv", "air_sp", "air_sk", "air_ult")),
        "air_lk": air_light_kick(cancels=("air_hv", "air_sp", "air_sk", "air_ult")),
        "air_hv": air_heavy(name="Martelo Aéreo", cancels=("air_sp", "air_sk", "air_ult")),
        "air_d_hv": AttackData(
            name="Joelhada Meteoro Aérea", startup=8, active=14, recovery=12,
            damage=80, hitbox=(8, 44, 42, 38), level="overhead", hitstun=22,
            blockstun=15, knockback=160, hitstop=10, move_vx=185,
            knockdown=True, launch=(190, -160), spark="heavy", shake=0.35, land_lag=6,
            cancels=("air_sp", "air_sk", "air_ult")),

        # --- ARREMESSO ---
        "throw": throw(name="Joelhada e Arremesso"),

        # --- ESPECIAIS (I) ---
        "sp": AttackData(
            name="Big Bang Attack", startup=22, active=1, recovery=30, cost=30,
            projectile=big_bang, projectile_frame=20, spark="heavy",
            cancels=("ult", "sk_ult", "sp_ult")),
        "f_sp": AttackData(
            name="Final Impact", startup=14, active=1, recovery=22, cost=25,
            projectile=final_impact, projectile_frame=12, spark="heavy",
            cancels=("ult", "cr_ult", "sk_ult", "sp_ult")),
        "cr_sp": AttackData(
            name="Galick Gun", startup=20, active=1, recovery=26, cost=25,
            projectile=galick, projectile_frame=18, spark="heavy",
            cancels=("ult", "sk_ult")),
        "air_sp": AttackData(
            name="Galick Gun Aéreo", startup=12, active=1, recovery=16,
            cost=25, projectile=galick, projectile_frame=10, land_lag=8,
            cancels=("air_ult",)),

        # --- HABILIDADES (O) ---
        "sk": AttackData(
            name="Rajada Saiyajin", startup=11, active=24, recovery=20, cost=25,
            damage=20, hitbox=(8, 66, 46, 36), level="mid", hitstun=14,
            blockstun=10, knockback=70, hitstop=4, rehit=6, move_vx=150,
            launch=(160, 240), knockdown=True, spark="medium", shake=0.2,
            cancels=("f_sp", "ult", "cr_ult", "sk_ult")),
        "f_sk": AttackData(
            name="Atomic Blast", startup=13, active=5, recovery=22, cost=30,
            damage=98, hitbox=(10, 74, 58, 44), level="mid", hitstun=24,
            blockstun=16, knockback=260, hitstop=12, move_vx=90,
            launch=(280, 230), knockdown=True, spark="heavy", shake=0.65,
            flash=True, cancels=("ult", "sk_ult")),
        "air_sk": AttackData(
            name="Explosão Saiyajin", startup=9, active=16, recovery=14, cost=25,
            damage=22, hitbox=(8, 56, 48, 36), level="overhead", hitstun=15,
            blockstun=11, knockback=85, hitstop=4, rehit=5,
            launch=(180, -140), knockdown=True, spark="heavy", shake=0.3, land_lag=6,
            cancels=("air_ult",)),

        # --- VARIAÇÕES DE SUPREMO (L) ---
        # L: Final Flash (rajada contínua dourada)
        "ult": AttackData(
            name="Final Flash", startup=46, active=1, recovery=82, cost=100,
            projectile=final_flash, projectile_frame=44, invuln=(0, 58),
            spark="ultimate"),
        # Pulo + L: Super Big Bang Gigante lançado do céu!
        "air_ult": AttackData(
            name="Super Big Bang Gigante", startup=34, active=1, recovery=46, cost=100,
            projectile=supernova_big_bang, projectile_frame=32, invuln=(0, 38),
            spark="ultimate", land_lag=10),
        # O + L juntos: Final Flash Instantâneo nas costas do inimigo!
        "sk_ult": AttackData(
            name="Final Flash Instantâneo", startup=34, active=1, recovery=82, cost=100,
            teleport=(14, 56), projectile=warp_final_flash, projectile_frame=32,
            invuln=(0, 40), spark="ultimate"),
        # I + L juntos: Gamma Burst Flash (rajada ciano colossal)
        "sp_ult": AttackData(
            name="Gamma Burst Flash", startup=38, active=1, recovery=82, cost=100,
            projectile=gamma_burst, projectile_frame=36, invuln=(0, 46),
            spark="ultimate"),
        # Frente + L: Explosão Final (Final Explosion — cúpula massiva ao redor do corpo)
        "f_ult": AttackData(
            name="Explosão Final", startup=26, active=18, recovery=36, cost=100,
            damage=325, hitbox=(-85, 135, 204, 135), level="mid",
            hitstun=40, blockstun=26, knockback=360, hitstop=20,
            launch=(360, 310), knockdown=True, invuln=(0, 34),
            spark="ultimate", shake=1.0, flash=True, scaling_floor=0.55, chip=0.18),
        # Baixo + L: Super Galick Gun (rajada contínua roxa)
        "cr_ult": AttackData(
            name="Super Galick Gun", startup=44, active=1, recovery=82, cost=100,
            projectile=super_galick, projectile_frame=42, invuln=(0, 56),
            spark="ultimate"),
    }
    rig = dict(
        skin=(244, 196, 156), hair=(252, 218, 48), hair_style="vegeta", eye=(38, 178, 92),
        torso=(28, 76, 198), under=(28, 76, 198), belt=(236, 188, 46),
        arm_up=(28, 76, 198), arm_lo=(28, 76, 198), glove=(240, 240, 244),
        leg_up=(28, 76, 198), leg_lo=(28, 76, 198), boot=(240, 240, 244),
        vegeta_blue_attire=True,
        armor=dict(color=(236, 236, 242), shoulder=(236, 190, 50)), aura=(255, 220, 70))
    return CharacterData(id="vegeta", name="Vegeta", anime="Dragon Ball",
                         title="Super Saiyajin", accent=(70, 110, 230), moves=moves, rig=rig,
                         walk_speed=122, jump_velocity=455, max_health=1530)

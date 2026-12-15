"""Goku (Super Saiyajin) - variações completas: Genki Dama Aérea, Kamehameha com Teleporte (O+L), Kaioken Kamehameha (I+L) e mais."""
from attacks import AttackData, ProjectileData
from characters.base import *

KI_GOLD = ((255, 255, 230), (255, 215, 70))
KI_BLUE = ((235, 250, 255), (70, 170, 255))
KI_RED = ((255, 235, 230), (255, 65, 50))


def build():
    kamehameha = ProjectileData(
        name="Kamehameha", damage=115, speed=340, size=(56, 28), spawn=(34, 46),
        lifetime=150, power=3, kind="beam", colors=KI_BLUE, hitstun=26, blockstun=18,
        knockback=240, block_knockback=260, hitstop=12, knockdown=True,
        launch=(260, 230), spark="heavy", shake=0.6)
    ki_blast = ProjectileData(
        name="Rajada de Ki", damage=34, speed=390, size=(15, 15), spawn=(28, 48),
        lifetime=100, power=1, kind="ball", colors=KI_GOLD, hitstun=17, blockstun=11,
        knockback=100, spark="light")
    air_blast = ProjectileData(
        name="Ki Diagonal", damage=40, speed=270, size=(16, 16), spawn=(24, 30),
        lifetime=70, vy=240, power=1, kind="ball", colors=KI_GOLD, hitstun=18,
        blockstun=12, level="overhead", spark="light")
    super_kame = ProjectileData(
        name="Super Kamehameha", damage=32, speed=0, size=(700, 72), spawn=(34, 46),
        lifetime=76, power=8, kind="beam", colors=KI_BLUE, hitstun=18, blockstun=14,
        knockback=30, block_knockback=25, hitstop=2, knockdown=True,
        launch=(360, 270), spark="ultimate", shake=0.85, flash=True, scaling_floor=0.72,
        chip=0.04, rehit=4, extend_speed=3200.0)
    warp_kame = ProjectileData(
        name="Kamehameha Instantâneo", damage=34, speed=0, size=(700, 76), spawn=(34, 46),
        lifetime=76, power=9, kind="beam", colors=KI_BLUE, hitstun=18, blockstun=14,
        knockback=30, block_knockback=25, hitstop=2, knockdown=True,
        launch=(370, 280), spark="ultimate", shake=0.95, flash=True, scaling_floor=0.75,
        chip=0.04, rehit=4, extend_speed=3500.0)
    kaioken_kame = ProjectileData(
        name="Kaioken x20 Kamehameha", damage=35, speed=0, size=(700, 82), spawn=(34, 46),
        lifetime=76, power=9, kind="beam", colors=KI_RED, hitstun=18, blockstun=14,
        knockback=35, block_knockback=28, hitstop=2, knockdown=True,
        launch=(380, 280), spark="ultimate", shake=1.0, flash=True, scaling_floor=0.75,
        chip=0.05, rehit=4, extend_speed=3600.0)
    genki_dama = ProjectileData(
        name="Genki Dama", damage=310, speed=210, vy=135, size=(94, 94), spawn=(34, 130),
        lifetime=190, power=7, kind="ball", colors=KI_BLUE, hitstun=42, blockstun=28,
        knockback=320, block_knockback=310, hitstop=20, knockdown=True,
        launch=(330, 270), spark="ultimate", shake=1.0, flash=True, scaling_floor=0.55,
        chip=0.18)
    super_genki_dama = ProjectileData(
        name="Super Genki Dama Gigante", damage=350, speed=250, vy=90, size=(136, 136), spawn=(36, 95),
        lifetime=220, power=9, kind="ball", colors=KI_BLUE, hitstun=45, blockstun=30,
        knockback=360, block_knockback=340, hitstop=22, knockdown=True,
        launch=(360, 290), spark="ultimate", shake=1.0, flash=True, scaling_floor=0.60,
        chip=0.20, homing=7.5)

    moves = {
        # --- NORMAIS EM PÉ ---
        "lp": light_punch(
            cancels=("lp", "lk", "hv", "f_hv", "sp", "f_sp", "cr_sp", "sk", "f_sk", "ult", "cr_ult", "f_ult", "sk_ult", "sp_ult"),
        ),
        "lk": light_kick(
            cancels=("lk", "hv", "f_hv", "sp", "f_sp", "cr_sp", "sk", "f_sk", "ult", "cr_ult", "f_ult", "sk_ult", "sp_ult"),
        ),
        "hv": heavy(
            name="Soco Direto",
            damage=84,
            cancels=("f_hv", "sp", "f_sp", "cr_sp", "sk", "f_sk", "ult", "cr_ult", "f_ult", "sk_ult", "sp_ult"),
        ),
        "f_hv": AttackData(
            name="Martelo Duplo", startup=17, active=4, recovery=18,
            damage=72, hitbox=(8, 72, 36, 38), level="overhead", hitstun=22,
            blockstun=15, knockback=120, hitstop=10,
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
            name="Uppercut Saiyajin",
            cancels=("sp", "f_sp", "sk", "ult", "cr_ult", "sk_ult"),
        ),

        # --- GOLPES AÉREOS ---
        "air_lp": air_light_punch(cancels=("air_lk", "air_hv", "air_sp", "air_sk", "air_ult")),
        "air_lk": air_light_kick(cancels=("air_hv", "air_sp", "air_sk", "air_ult")),
        "air_hv": air_heavy(name="Martelada Aérea", cancels=("air_sp", "air_sk", "air_ult")),
        "air_d_hv": AttackData(
            name="Chute Meteoro Aéreo", startup=8, active=14, recovery=12,
            damage=78, hitbox=(8, 44, 42, 38), level="overhead", hitstun=22,
            blockstun=15, knockback=160, hitstop=10, move_vx=180,
            knockdown=True, launch=(190, -160), spark="heavy", shake=0.35, land_lag=6,
            cancels=("air_sp", "air_sk", "air_ult")),

        # --- ARREMESSO ---
        "throw": throw(name="Arremesso Saiyajin"),

        # --- ESPECIAIS (I) ---
        "sp": AttackData(
            name="Kamehameha", startup=24, active=1, recovery=28, cost=30,
            projectile=kamehameha, projectile_frame=22, pose="kamehameha",
            spark="heavy", cancels=("ult", "sk_ult", "sp_ult")),
        "f_sp": AttackData(
            name="Kaioken Attack", startup=11, active=20, recovery=20, cost=30,
            damage=24, hitbox=(10, 68, 48, 34), level="mid", hitstun=16,
            blockstun=12, knockback=85, hitstop=5, rehit=5, move_vx=215,
            launch=(240, 230), knockdown=True, spark="heavy", shake=0.45,
            flash=True, cancels=("ult", "cr_ult", "sk_ult", "sp_ult")),
        "cr_sp": AttackData(
            name="Rajada de Ki", startup=10, active=1, recovery=16, cost=10,
            projectile=ki_blast, projectile_frame=8, spark="light",
            cancels=("f_sp", "sk", "f_sk", "ult", "sk_ult")),
        "air_sp": AttackData(
            name="Ki Diagonal", startup=9, active=1, recovery=14, cost=10,
            projectile=air_blast, projectile_frame=8, land_lag=6,
            cancels=("air_ult",)),

        # --- HABILIDADES (O) ---
        "sk": AttackData(
            name="Teletransporte", startup=20, active=4, recovery=18, cost=25,
            damage=62, hitbox=(6, 60, 46, 26), level="mid", hitstun=22,
            blockstun=14, knockback=140, hitstop=9, teleport=(8, 52),
            invuln=(0, 10), spark="medium", shake=0.3,
            cancels=("sp", "f_sp", "ult", "sk_ult")),
        "f_sk": AttackData(
            name="Punho do Dragão", startup=12, active=6, recovery=22, cost=30,
            damage=96, hitbox=(10, 90, 44, 58), level="mid", hitstun=24,
            blockstun=16, knockback=110, hitstop=12, move_vx=130,
            launch=(150, 360), knockdown=True, invuln=(4, 14),
            spark="heavy", shake=0.6, cancels=("ult", "sk_ult")),
        "air_sk": AttackData(
            name="Combinação Meteoro", startup=8, active=18, recovery=14, cost=25,
            damage=20, hitbox=(8, 58, 46, 34), level="overhead", hitstun=15,
            blockstun=11, knockback=80, hitstop=4, rehit=5,
            launch=(190, -140), knockdown=True, spark="medium", shake=0.3, land_lag=6,
            cancels=("air_ult",)),

        # --- VARIAÇÕES DE SUPREMO (L) ---
        # L: Super Kamehameha (rajada contínua horizontal)
        "ult": AttackData(
            name="Super Kamehameha", startup=44, active=1, recovery=82,
            cost=100, projectile=super_kame, projectile_frame=42,
            pose="kamehameha", invuln=(0, 56), spark="ultimate"),
        # Pulo + L: Super Genki Dama Gigante lançada do céu (parado no ar + teleguiada)!
        "air_ult": AttackData(
            name="Super Genki Dama Gigante", startup=36, active=1, recovery=46,
            cost=100, projectile=super_genki_dama, projectile_frame=34,
            invuln=(0, 40), hover_air=True, spark="ultimate", land_lag=10),
        # O + L juntos: Kamehameha com Teleporte nas costas do inimigo!
        "sk_ult": AttackData(
            name="Kamehameha Instantâneo", startup=34, active=1, recovery=82,
            cost=100, teleport=(14, 56), projectile=warp_kame, projectile_frame=32,
            pose="kamehameha", invuln=(0, 40), spark="ultimate"),
        # I + L juntos: Kaioken x20 Kamehameha (rajada vermelha ultrarrápida)
        "sp_ult": AttackData(
            name="Kaioken x20 Kamehameha", startup=38, active=1, recovery=82,
            cost=100, projectile=kaioken_kame, projectile_frame=36,
            pose="kamehameha", invuln=(0, 46), spark="ultimate"),
        # Frente + L: Super Punho do Dragão (investida aérea devastadora)
        "f_ult": AttackData(
            name="Super Punho do Dragão", startup=22, active=12, recovery=30,
            cost=100, damage=315, hitbox=(10, 96, 62, 68), level="mid",
            hitstun=38, blockstun=25, knockback=240, hitstop=18,
            move_vx=290, move_window=(14, 32), launch=(260, 420),
            knockdown=True, invuln=(0, 28), spark="ultimate", shake=1.0,
            flash=True, scaling_floor=0.55, chip=0.15),
        # Baixo + L: Genki Dama Terrestre
        "cr_ult": AttackData(
            name="Genki Dama", startup=58, active=1, recovery=42,
            cost=100, projectile=genki_dama, projectile_frame=54,
            invuln=(0, 52), spark="ultimate"),
    }
    rig = dict(
        skin=(246, 194, 154), hair=(255, 228, 64), hair_style="goku", eye=(58, 194, 118),
        ssj1_classic_gi=True,
        blue_tone=(28, 66, 174), orange_tone=(242, 114, 24),
        torso=(242, 114, 24), under=(242, 114, 24), belt=(28, 66, 174),
        arm_up=(28, 66, 174), arm_lo=(246, 194, 154), glove=None,
        leg_up=(242, 114, 24), leg_lo=(242, 114, 24), boot=(28, 66, 174),
        armor=None, aura=(255, 224, 58),
        canvas_w=176)
    return CharacterData(id="goku", name="Goku", anime="Dragon Ball",
                         title="Super Saiyajin", accent=(255, 170, 30), moves=moves, rig=rig,
                         walk_speed=130, jump_velocity=450, max_health=1530)

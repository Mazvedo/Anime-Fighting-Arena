"""Dados de golpes e projéteis. Tudo aqui é puro (sem pygame)."""
from dataclasses import dataclass
from typing import Optional, Tuple

import settings
from geometry import Box

# Níveis de golpe:
#   high/mid -> bloqueados em pé ou agachado
#   low      -> precisa de bloqueio agachado
#   overhead -> precisa de bloqueio em pé
LEVELS = ("high", "mid", "low", "overhead")


@dataclass
class ProjectileData:
    name: str
    damage: int
    speed: float                       # px/s (para frente)
    size: Tuple[float, float]          # (largura máxima, altura) da hitbox
    spawn: Tuple[float, float]         # (offset à frente, altura do centro)
    lifetime: int = 120
    vy: float = 0.0
    power: int = 1                     # maior vence choques entre projéteis
    kind: str = "ball"                 # estilo visual: ball / beam / giant_beam
    colors: Tuple = ((255, 255, 255), (80, 180, 255))   # (núcleo, brilho)
    level: str = "mid"
    hitstun: int = 18
    blockstun: int = 12
    knockback: float = 130.0
    block_knockback: float = 150.0
    hitstop: int = 8
    launch: Optional[Tuple[float, float]] = None
    knockdown: bool = False
    chip: float = 0.08
    scaling_floor: float = 0.3
    spark: str = "medium"
    shake: float = 0.0
    flash: bool = False
    rehit: int = 0                     # >0: rajada contínua multi-hit (frames entre hits)
    extend_speed: float = 0.0          # >0: feixe ancorado no lutador que estica até size[0]
    homing: float = 0.0                # >0: projétil teleguiado em direção ao oponente
    shuriken: bool = False             # True: desenha shuriken giratória / Rasenshuriken
    bijuu_orb: bool = False            # True: desenha esfera preta e roxa da Bijuu Dama
    slash_wave: bool = False           # True: desenha onda de corte giratória/crescente (ex.: 1080 Pound Phoenix)
    amaterasu_flame: bool = False      # True: desenha chamas negras intensas do Amaterasu
    fire_blast: bool = False           # True: desenha chamas/línguas de fogo dinâmicas (Katon)
    kirin_dragon: bool = False
    golden_dragon_fist: bool = False
    ssj3_gold_aura_beam: bool = False         # True: desenha dragão de relâmpago do Kirin (sem Susanoo)
    vegetto_final_kamehameha: bool = False    # True: feixe gigante azul e dourado (Final Kamehameha)
    vegetto_spirit_sword: bool = False        # True: lâmina/onda gigante da Spirit Sword
    electric_web: bool = False         # True: projétil/campo de teias elétricas em volta do usuário (Chidori Nagashi)
    chibaku_tensei: bool = False       # True: bola gigante de pedra flutuando com fragmentos caindo e prendendo o oponente
    chibaku_explode_damage: int = 120  # Dano da explosão final quando o Chibaku Tensei estoura
    getsuga_cross: bool = False        # True: projétil em formato de cruz (Getsuga Jujisho)
    dark_getsuga: bool = False         # True: onda/feixe escuro de energia espiritual/Hollow
    sakura_petals: bool = False        # True: enxame de pétalas cortantes de Senbonzakura
    kageyoshi_blades: bool = False     # True: fileiras de lâminas gigantes convergindo (Senbonzakura Kageyoshi)
    yuji_blood: bool = False           # True: projétil de Blood Manipulation / Piercing Blood do Yuji
    yuji_dismantle: bool = False       # True: cortes amaldiçoados de Shrine: Dismantle do Yuji
    gojo_blue: bool = False            # True: esfera de atração Lapse: Blue / Maximum Output: Blue
    gojo_red: bool = False             # True: esfera/onda de repulsão Reversal: Red
    gojo_purple: bool = False          # True: esfera de energia roxa Hollow Purple
    gojo_domain: bool = False          # True: Domain Expansion: Unlimited Void (paralisa o oponente)
    tsukuyomi_domain: bool = False     # True: Tsukuyomi do Itachi (8s com cores invertidas + stun + dano contínuo)
    time_stop: bool = False            # True: The World / Time Stop (5s com cores invertidas -> P&B; Jotaro se move, oponente não)
    gon_nen_ball: bool = False         # True: esfera de aura do Jajanken: Paper / Adult Gon
    gon_nen_blade: bool = False        # True: lâmina de aura do Jajanken: Scissors
    gon_shockwave: bool = False        # True: onda de choque do Rock: Ground Impact
    killua_bolt: bool = False          # True: descarga/raio elétrico do Killua (Thunderbolt / Narukami)
    killua_storm: bool = False         # True: tempestade elétrica ao redor do Killua
    pull_strength: float = 0.0         # >0: puxa o oponente em direção ao centro do projétil
    hitkill_unblocked: bool = False    # True: se acertar sem ser bloqueado, derrota o oponente na hora
    dio_knives: bool = False           # True: desenha facas afiadas lançadas pelo DIO
    dio_stingy_eyes: bool = False      # True: desenha feixes finos/cortantes de Space Ripper Stingy Eyes
    time_stop_ticks: int = 300         # Duração do Time Stop em ticks (60 = 1s; 540 = 9s)
    freeze_in_time_stop: bool = False  # True: para no ar durante o Time Stop e retoma quando o tempo volta
    deku_wind: bool = False
    deku_smash_wave: bool = False
    deku_fajin_wave: bool = False
    deku_blackwhip: bool = False
    todoroki_ice: bool = False
    todoroki_flashfreeze: bool = False
    todoroki_dual_elemental: bool = False
    todoroki_fire_barrage: bool = False
    todoroki_ice_barrage: bool = False


    sukuna_fuga: bool = False
    sukuna_fuga_vertical_pillar: bool = False
    sukuna_domain: bool = False
    makankosappo_beam: bool = False
    frieza_purple_pink_orb: bool = False
    frieza_purple_stones: bool = False
    frieza_supernova: bool = False
    aizen_kurohitsugi: bool = False
    aizen_kurohitsugi_mega: bool = False
    aizen_kurohitsugi_celestial: bool = False
    aizen_sokatsui: bool = False
    aizen_byakurai: bool = False
    aizen_reiatsu_wave: bool = False
    aizen_kyoka_domain: bool = False
    aizen_illusion_world: bool = False
    wb_quake_wave: bool = False
    wb_quake_mega: bool = False
    wb_quake_air: bool = False
    wb_fissure_ground: bool = False
    wb_space_crack: bool = False
    gogeta_bbk_cone: bool = False
    majin_beam: bool = False
    human_extinction: bool = False
    vanishing_ball: bool = False
    planet_burst: bool = False
    majin_up_kamehameha: bool = False
    majin_rain_blasts: bool = False
    majin_rain_spawner: bool = False
    luffy_red_roc_explosion: bool = False
    luffy_conqueror_wave: bool = False
    g4_culverin: bool = False
    g4_king_kong_boom: bool = False
    g4_ground_quake: bool = False
    sn_snake_strike: bool = False
    sn_king_cobra: bool = False
    sn_stretching_arm: bool = False
    goku_black_lo_orb: bool = False
    zamasu_lo_orb: bool = False
    zamasu_ki_blast: bool = False
    zamasu_lightning_abs: bool = False
    zamasu_blades_judgment: bool = False
    zamasu_justice_pillar: bool = False
    aizen_hado_99: bool = False
    ichigo_tybw_getsuga: bool = False
    ichigo_tybw_jujisho: bool = False
    ichigo_tybw_horn_getsuga: bool = False
    ichigo_tybw_reiatsu_burst: bool = False
    ichigo_tybw_low_getsuga: bool = False
    ichigo_tybw_piercing_getsuga: bool = False
    rukia_ice_wave: bool = False
    rukia_tsukishiro: bool = False
    rukia_hakuren: bool = False
    rukia_shirafune: bool = False
    rukia_ice_prison: bool = False
    rukia_glacial_burst: bool = False
    rukia_bankai_togame: bool = False
    rukia_absolute_zero: bool = False
    ulquiorra_cero: bool = False
    ulquiorra_cero_oscuras: bool = False
    ulquiorra_low_cero: bool = False
    polnareff_rapier_thrust: bool = False
    polnareff_slash_wave: bool = False
    pucci_acid_blast: bool = False
    pucci_flying_disc: bool = False
    pucci_illusion_decoy: bool = False
    pucci_gunshot: bool = False
    cmoon_gravity_crush: bool = False
    cmoon_gravity_sphere: bool = False
    cmoon_inverted_area: bool = False
    mih_speed_wave: bool = False
    supreme_rasenshuriken: bool = False
    giant_shuriken: bool = False
    mk2_mini_bijuudama: bool = False
    mk2_bijuudama_shuriken: bool = False
    vl_cero_beam: bool = False
    vl_gran_rey_cero: bool = False
    uryu_arrow: bool = False
    uryu_explosive_arrow: bool = False
    uryu_licht_rain: bool = False
    uryu_sprenger_mine: bool = False
    uryu_vollstandig_arrow: bool = False
    uryu_supreme_arrow: bool = False
    bm_python_orb: bool = False
    bm_culverin_orb: bool = False
    bm_king_kong_ultimate: bool = False
    bm_python_serpent: bool = False
    sn_king_cobra_supreme: bool = False
    sage_toad_petrify: bool = False
    sage_goemon_fire: bool = False
    sage_cho_odama: bool = False
    sage_rasenshuriken: bool = False
    ulquiorra_prison: bool = False
    ulquiorra_reiatsu_burst: bool = False
    ulquiorra_murcielago_slash: bool = False
    ulquiorra_lanza: bool = False
    ulquiorra_segunda_etapa_cero: bool = False
    megumi_form: str = ""
    megumi_hold: bool = False
    megumi_divine_dog: bool = False
    megumi_nue: bool = False
    megumi_max_elephant: bool = False
    megumi_toad: bool = False
    megumi_shadow_hands: bool = False
    megumi_shadow_prison: bool = False
    megumi_nue_storm: bool = False
    megumi_flood_wave: bool = False
    megumi_ten_shadows_swarm: bool = False
    megumi_shikigami_combo: bool = False
    megumi_toad_pull: bool = False
    megumi_trunk_water_jet: bool = False
    megumi_nue_purple_lightning: bool = False
    megumi_toad_giant_capture: bool = False


@dataclass
class AttackData:
    name: str
    startup: int
    active: int
    recovery: int
    damage: int = 0
    # hitbox = (offset à frente do centro, altura do TOPO acima do chão, largura, altura)
    hitbox: Optional[Tuple[float, float, float, float]] = None
    level: str = "mid"
    hitstun: int = 15
    blockstun: int = 10
    knockback: float = 110.0
    block_knockback: float = 130.0
    hitstop: int = 7
    launch: Optional[Tuple[float, float]] = None      # (vx à frente, vy para cima)
    knockdown: bool = False
    cost: float = 0.0
    cancels: Tuple[str, ...] = ()                     # botões que podem cancelar após contato
    max_repeat: int = 1                               # vezes que pode aparecer na mesma corrente
    rehit: int = 0                                    # >0: golpe múltiplo, frames entre hits
    move_vx: float = 0.0                              # avanço (px/s) durante move_window
    move_window: Optional[Tuple[int, int]] = None
    projectile: Optional[ProjectileData] = None
    projectile_frame: int = 0
    teleport: Optional[Tuple[int, float]] = None      # (frame, distância atrás do oponente)
    invuln: Optional[Tuple[int, int]] = None          # frames invulneráveis (inclusivo)
    is_throw: bool = False
    throw_range: float = 44.0
    throw_release: int = 16                           # frames após o agarrão até soltar
    hurt: Tuple = ()                                  # hurtboxes extras (membro estendido)
    pose: str = ""                                    # chave de pose (animation)
    spark: str = "light"                              # light/medium/heavy/ultimate
    chip: float = 0.08
    scaling_floor: float = 0.3
    land_lag: int = 5
    shake: float = 0.0
    flash: bool = False
    hover_air: bool = False              # True: mantém o lutador parado no ar durante o golpe
    fly_up: float = 0.0
    self_hp_to_one: bool = False
    hitkill_unblocked: bool = False
    is_kawarimi: bool = False
    spawn_clone: bool = False
    clone_count: int = 1
    temp_rig: Optional[dict] = None
    amaterasu_bleed: bool = False      # True: olho sangra preto durante a execução do Amaterasu
    crit_chance: float = 0.0           # Chance de acerto crítico (Black Flash do Yuji)
    always_crit: bool = False          # True: golpe garantido como crítico (Black Flash)
    life_drain: float = 0.0            # Fração do dano convertida em recuperação de vida/energia
    deku_switch_style: Optional[str] = None
    ippo_pendulum: bool = False
    mui_auto_dodge: bool = False
    mui_heaven_impact: bool = False
    sukuna_slash: bool = False
    sukuna_black_flash: bool = False
    sukuna_fuga: bool = False
    sukuna_shrine: bool = False
    frieza_purple_flight: bool = False
    aizen_illusion_clone: bool = False
    aizen_swap_illusion: bool = False
    aizen_counter_stance: bool = False
    polnareff_counter_stance: bool = False
    polnareff_armor_off_trigger: bool = False
    polnareff_thousand_thrusts: bool = False
    polnareff_celestial_boom: bool = False
    polnareff_armor_off_multi_tp: bool = False
    pucci_counter_stance: bool = False
    pucci_disc_extract_type: str = ""
    cmoon_invert_gravity: bool = False
    cmoon_gravity_crush: bool = False
    cmoon_evolve_mih: bool = False
    mih_time_accel: bool = False
    mih_new_universe: bool = False
    naruto_taju_barrage: bool = False
    sage_frog_kumite: bool = False
    sage_kawazu_triple: bool = False
    sage_gamakichi_summon: bool = False
    sage_double_odama: bool = False
    mk2_chakra_arm: bool = False
    mk2_chakra_arm_count: int = 1
    mk2_chakra_trap: bool = False
    mk2_kurama_rush: bool = False
    mk2_chakra_sub: bool = False
    mk2_kurama_barrage: bool = False
    mk2_flash_punch: bool = False
    vl_sonido_front: bool = False
    vl_sonido_behind: bool = False
    vl_roar_wave: bool = False
    vl_tail_strike: bool = False
    vl_instinct_counter: bool = False
    vl_cero_barrage: bool = False
    uryu_triple_seq: bool = False
    uryu_triple_heights: bool = False
    uryu_flurry_barrage: bool = False
    uryu_blut_vene: bool = False
    uryu_antithesis: bool = False
    uryu_vollstandig_form: bool = False
    bm_haki_punch: bool = False
    bm_elastic_kick: bool = False
    bm_kong_gun: bool = False
    bm_kong_organ: bool = False
    bm_king_kong_gun: bool = False
    bm_dash_punch: bool = False
    bm_ricochet_kick: bool = False
    bm_kong_dash: bool = False
    bm_kong_organ_dash: bool = False
    bm_culverin_ricochet: bool = False
    bm_low_punch: bool = False
    bm_low_elastic_kick: bool = False
    bm_kong_gun_up: bool = False
    bm_kong_organ_low: bool = False
    bm_bounce_impact: bool = False
    bm_leo_bazooka: bool = False
    bm_air_punch: bool = False
    bm_air_kick: bool = False
    bm_kong_gun_down: bool = False
    bm_bounce_dive: bool = False
    bm_kong_organ_air: bool = False
    bm_culverin_down: bool = False
    bm_counter_haki: bool = False
    bm_kong_organ_supreme: bool = False
    bm_king_kong_ult_pose: bool = False
    bm_celestial_impact: bool = False
    sn_python_jab: bool = False
    sn_snake_kick: bool = False
    sn_jet_culverin: bool = False
    sn_black_mamba: bool = False
    sn_houndman: bool = False
    sn_king_cobra: bool = False
    sn_snake_step: bool = False
    sn_snake_evasion: bool = False
    sn_snake_counter: bool = False
    sn_venom_barrage: bool = False
    sn_aerial_barrage: bool = False
    sn_aerial_impact: bool = False
    wb_screen_crack: bool = False
    god_paralyze_ticks: int = 0
    sasuke_double_shuriken: bool = False
    sasuke_housenka: bool = False
    sasuke_meteor_dive: bool = False
    sasuke_air_fan_shuriken: bool = False
    sasuke_air_katon: bool = False
    sasuke_sharingan_counter: bool = False
    sasuke_giant_shuriken_cross: bool = False
    sasuke_chidori_dash: bool = False
    sasuke_lion_barrage: bool = False
    megumi_shadow_punch: bool = False
    megumi_dog_dash: bool = False
    megumi_shadow_slide: bool = False
    megumi_dog_claws: bool = False
    megumi_toad_capture: bool = False
    megumi_shikigami_combo: bool = False
    megumi_shadow_hands_atk: bool = False
    megumi_hidden_toad: bool = False
    megumi_subterranean_dogs: bool = False
    megumi_shadow_prison_atk: bool = False
    megumi_nue_claw_air: bool = False
    megumi_dark_dive: bool = False
    megumi_air_toad: bool = False
    megumi_air_nue_bolt: bool = False
    megumi_air_dogs_hunt: bool = False
    megumi_shadow_counter: bool = False
    megumi_twin_dogs_combo: bool = False
    megumi_nue_storm_atk: bool = False
    megumi_flood_atk: bool = False
    megumi_ten_shadows_hunt: bool = False
    luffy_kenbunshoku: bool = False
    luffy_buso_arm: bool = False
    luffy_buso_leg: bool = False
    luffy_haoshoku: bool = False
    luffy_fire_fist: bool = False
    g4_elastic_dodge: bool = False
    g4_conqueror_burst: bool = False
    god_paralyze_ticks: int = 0


    hit_tp_back: bool = False
    hit_ult_multi_tp: bool = False
    slot: str = ""                                    # preenchido pelo CharacterData

    @property
    def total(self):
        return self.startup + self.active + self.recovery

    @property
    def ground_only(self):
        return not self.slot.startswith("air_")


class Projectile:
    """Projétil em voo ou rajada contínua ancorada. Posição em coordenadas de mundo."""

    def __init__(self, owner, data, x, y, facing):
        self.owner = owner
        source = getattr(owner, "move", None)
        self.vfx_title = source.name if getattr(source, "projectile", None) is data else data.name
        self.data = data
        self.x, self.y = x, y
        self.facing = facing
        self.vx = data.speed * facing * 1.30
        self.vy = data.vy
        self.life = data.lifetime
        self.age = 0
        self.dead = False
        self.cur_len = 24.0 if data.extend_speed > 0 else data.size[0]
        self.last_hit_age = -999
        self.rock_formed = False
        self.start_x = float(x)
        self.start_y = float(y)

    @property
    def is_continuous_beam(self):
        return self.data.extend_speed > 0

    def update(self, target=None, time_stopped=False):
        if time_stopped and getattr(self.data, "freeze_in_time_stop", False):
            # Fica suspensa no ar durante o Time Stop sem gastar lifetime
            return
        if (self.data.name.startswith("duo:final:") or self.data.name.startswith(("obito:woodfire:","obito:airfire:","obito:statue:","obito:lightning:","tybw:","g5:"))) and self.last_hit_age >= 0 and target is not None:
            self.x = target.x
            self.y = settings.GROUND_Y - target.alt - 44
        if self.data.name.startswith(("kakashi:","hashirama:","gaara:","jiraiya:rasengan:","jiraiya:giant:","jiraiya:toad:","jiraiya:smalltoad:","jiraiya:stomach:","ninja_video:")) and self.data.rehit and self.last_hit_age >= 0 and target is not None:
            self.x=target.x; self.y=settings.GROUND_Y-target.alt-44
            self.vx=self.vy=0
        # Subaru's moving magic becomes a short-lived impact field on first contact.
        # Keep the original multi-hit budget; the extra lifetime is only for travel.
        if self.data.name.startswith(('subaru:ram:','subaru:echidna:')) and self.last_hit_age >= 0 and not getattr(self,'subaru_impact',False):
            self.subaru_impact=True
            self.life=min(self.life,max(2,self.data.lifetime-80-2))
            self.vx=self.vy=0
        if self.data.name.startswith("deidara:") and self.last_hit_age >= 0:
            if self.data.name == "deidara:bird" and self.vx != 0:
                self.life=min(self.life,self.data.rehit+2)
            self.vx=self.vy=0
            if target is not None:
                self.x=target.x;self.y=settings.GROUND_Y-target.alt-40
            self.age+=1;self.life-=1
            if self.life<=0:self.dead=True
            return
        if self.data.megumi_form == "mahoraga":
            self.age += 1
            self.life -= 1
            if self.life <= 0 or self.owner.health <= 0:
                self.dead = True
                return
            if target is not None and self.age > 30:
                dx = target.x - self.x
                self.facing = 1 if dx >= 0 else -1
                if abs(dx) > 47:
                    self.x += self.facing * min(abs(dx)-47, 5.8)
            self.y = settings.GROUND_Y - 49
            return
        if self.data.megumi_hold:
            self.age += 1
            self.life -= 1
            if self.life <= 0:
                self.dead = True
                return
            # A língua sai de um sapo fixo e mantém o alvo no ponto de captura.
            if self.last_hit_age >= 0:
                if target is not None:
                    self.x = target.x
                    self.y = settings.GROUND_Y - target.alt - 36
                return
            self.x += self.vx * settings.SIM_DT
            return
        if self.is_continuous_beam:
            # Ancorado nas mãos do dono e cresce continuamente (horizontal ou vertical para cima)
            fx, h = self.data.spawn
            self.facing = self.owner.facing
            self.x = self.owner.x + self.facing * fx
            self.y = settings.GROUND_Y - self.owner.alt - h
            if self.data.name.startswith("jiraiya:") and self.owner.move and self.owner.move.slot.startswith("air_"):
                self.y = settings.GROUND_Y - 54
            max_l = self.data.size[1] if getattr(self.data, "majin_up_kamehameha", False) else self.data.size[0]
            self.cur_len = min(max_l, self.cur_len + self.data.extend_speed * settings.SIM_DT)
            # Se o dono tomar dano (interrompido), o feixe encerra
            if self.owner.state in ("hit", "airhit", "thrown", "ko", "knockdown"):
                self.dead = True
        else:
            if getattr(self.data, "sn_stretching_arm", False) and self.owner is not None:
                import math
                fx_o, h_o = self.data.spawn
                dir_o = 1 if self.owner.facing >= 0 else -1
                self.start_x = self.owner.x + dir_o * fx_o
                self.start_y = settings.GROUND_Y - self.owner.alt - h_o
                if self.age == 0:
                    self.x = self.start_x
                    self.y = self.start_y
            if self.data.homing > 0 and target is not None and target.state != "ko":
                import math
                tx = target.x
                ty = settings.GROUND_Y - target.alt - target.data.stand_h * 0.45
                dx, dy = tx - self.x, ty - self.y
                dist = math.hypot(dx, dy)
                if dist > 1.0:
                    is_snake_curve = bool(getattr(self.data, "sn_snake_strike", False) or getattr(self.data, "sn_king_cobra", False) or getattr(self.data, "sn_stretching_arm", False))
                    accel_mult = (1.0 + min(0.75, self.age * 0.03)) if getattr(self.data, "sn_king_cobra", False) else (1.0 + min(0.45, self.age * 0.02) if is_snake_curve else 1.0)
                    spd = max(80.0, math.hypot(self.vx, self.vy)) * accel_mult
                    base_ang = math.atan2(dy, dx)
                    if is_snake_curve:
                        turn_freq = 0.46 if getattr(self.data, "sn_king_cobra", False) else 0.36
                        amp_ang = (0.85 if getattr(self.data, "sn_king_cobra", False) else 0.68) * min(1.0, dist / 60.0)
                        ang_now = base_ang + math.sin(self.age * turn_freq) * amp_ang
                    else:
                        ang_now = base_ang
                    desired_vx = math.cos(ang_now) * spd
                    desired_vy = math.sin(ang_now) * spd
                    k = min(1.0, self.data.homing * settings.SIM_DT * (1.40 if is_snake_curve else 1.0))
                    self.vx += (desired_vx - self.vx) * k
                    self.vy += (desired_vy - self.vy) * k
                    self.facing = 1 if self.vx >= 0 else -1
            if getattr(self.data, "kageyoshi_blades", False) and target is not None and target.state != "ko":
                import math
                # Avança da posição atrás do Byakuya até alcançar o adversário e permanece até acertar
                tx = target.x
                ty = settings.GROUND_Y - target.alt - target.data.stand_h * 0.45
                dx = tx - self.x
                dy = ty - self.y
                dist = math.hypot(dx, dy)
                step_spd = max(240.0, abs(self.data.speed)) * settings.SIM_DT
                if dist > 6.0:
                    self.x += (dx / dist) * min(dist, step_spd)
                    self.y += (dy / dist) * min(dist * 0.35, step_spd * 0.35)
                else:
                    self.x = tx
                    self.y = ty
                self.facing = 1 if (target.x - self.owner.x) >= 0 else -1
            else:
                self.x += self.vx * settings.SIM_DT
                self.y += self.vy * settings.SIM_DT
        self.age += 1
        if not getattr(self.data, "kageyoshi_blades", False):
            self.life -= 1
            if self.life <= 0 or (not self.is_continuous_beam and self.y > settings.GROUND_Y + 4):
                self.dead = True

    def can_hit(self):
        if self.dead:
            return False
        if self.data.name.startswith("jiraiya:") and self.is_continuous_beam and self.age < 15:
            return False
        if self.data.name.startswith('jogo:meteor:') and self.age < self.data.lifetime*.46:
            return False
        if self.data.name.startswith("dio:roller:") and self.age <= 18:
            return False
        if self.data.name == "The World: Time Stop" and getattr(self.owner.data, "id", "") == "dio":
            return False
        if self.data.name.startswith("gaara:"):
            delay={"tsunami":12,"pyramid":12,"burial":14}.get(self.data.name.split(":",2)[1],8)
            if self.age < delay: return False
        if self.data.name.startswith("hashirama:"):
            delay = {"roots":10,"branch":10,"dome":10,"tree":10,"dragon":10,"forest":14,"gates":15,"golem":18 if self.data.rehit==5 else 16,"flowers":18,"buddha":24}.get(self.data.name.split(":",2)[1],10)
            if self.age < delay: return False
        if self.data.megumi_hold and self.last_hit_age >= 0:
            return False
        if self.data.megumi_form == "mahoraga" and (self.age < 30 or self.life < 20 or (self.age-30) % 35 > 7):
            return False
        if getattr(self.data, "gojo_domain", False) or getattr(self.data, "tsukuyomi_domain", False):
            return False
        if self.data.name.startswith('banlight:light_yagami:'):
            from kira_assist_timing import active_window
            kind=self.data.name.split(':')[2]
            if kind in ('misa','rem','police'):
                window=active_window(kind,self.age)
                return window>=0 and (self.age-self.last_hit_age)>=self.data.rehit
        if self.data.rehit > 0:
            return (self.age - self.last_hit_age) >= self.data.rehit
        return self.last_hit_age < 0

    def box(self):
        w, h = self.data.size
        if self.is_continuous_beam:
            ln = self.cur_len
            if getattr(self.data, "majin_up_kamehameha", False):
                bw = self.data.size[0]
                return Box(self.x - bw / 2, self.y - ln, bw, ln)
            # Estende-se da origem (mãos do lutador) até cur_len na direção facing
            x0 = self.x if self.facing > 0 else self.x - ln
            return Box(x0, self.y - h / 2, ln, h)
        if getattr(self.data, "kageyoshi_blades", False):
            # Cobre desde trás do Byakuya até a frente das lâminas avançando no adversário
            start_x = self.owner.x - self.facing * 24.0
            left_x = min(start_x, self.x) - 24.0
            right_x = max(start_x, self.x) + 48.0
            return Box(left_x, self.y - h * 0.65, max(w, right_x - left_x), h * 1.3)
        if getattr(self.data, "megumi_trunk_water_jet", False) and self.owner is not None:
            import math as _m_jb
            dir_b = 1 if self.facing >= 0 else -1
            r_el = 84.0
            leg_h = 52.0
            ground_wy = float(settings.GROUND_Y)
            ey_w = ground_wy - leg_h - r_el * 0.14
            hx_w = float(self.owner.x) - dir_b * 62.0 + dir_b * int(r_el * 0.44)
            hy_w = ey_w - int(r_el * 0.22)
            jx0 = float(hx_w + dir_b * int(r_el * 0.76) + dir_b * 6)
            jy0 = float(hy_w + 6)
            tgt_wx = getattr(self, "jet_target_x", jx0 + dir_b * 260.0)
            tgt_wy = getattr(self, "jet_target_y", jy0)
            dx_j = float(tgt_wx) - jx0
            dy_j = float(tgt_wy) - jy0
            full_d = max(40.0, _m_jb.hypot(dx_j, dy_j))
            reach_d = min(540.0, full_d + 28.0)
            tip_x = jx0 + (dx_j / full_d) * reach_d
            tip_y = jy0 + (dy_j / full_d) * reach_d
            self.last_tip_x = tip_x
            self.last_tip_y = tip_y
            hb_w = 24.0
            hb_h = 24.0
            return Box(tip_x - hb_w * 0.5, tip_y - hb_h * 0.5, hb_w, hb_h)
        return Box(self.x - w / 2, self.y - h / 2, w, h)

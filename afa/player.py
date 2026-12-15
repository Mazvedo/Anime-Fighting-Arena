from normal_combos import parse as normal_chain, slot_for as normal_slot, install as install_normal_combos
"""Lutador: máquina de estados, física, buffer de input e execução de golpes.
Este módulo não depende de pygame, então toda a lógica é testável sem janela."""
import math
import random

import settings
from settings import (GROUND_Y, SIM_DT, INPUT_BUFFER, DOUBLE_TAP, PUSH_FRICTION,
                      KNOCKDOWN_FRAMES, GETUP_FRAMES, GETUP_INVULN, TECH_WINDOW,
                      JUGGLE_LIMIT, MAX_ENERGY, START_ENERGY, WALL_MARGIN)
from geometry import Box, clamp, approach
from ki import TAIJUTSU_ONLY

S_INTRO, S_GROUND, S_JUMP, S_ATTACK = "intro", "ground", "jump", "attack"
S_DASH, S_BACKDASH, S_HIT, S_BLOCK = "dash", "backdash", "hit", "block"
S_AIRHIT, S_KNOCKDOWN, S_GETUP = "airhit", "knockdown", "getup"
S_THROWN, S_KO, S_WIN = "thrown", "ko", "win"

PRIORITY = {"lp": 1, "lk": 2, "hv": 3, "sp": 4, "sk": 5, "ult": 6}
FACE_STATES = (S_GROUND, S_INTRO, S_WIN)
def ultimate_active(fighter):
    """L and every directional/aerial/combined L slot share super armor."""
    return (fighter.health > 0 and fighter.state == S_ATTACK
            and 'ult' in getattr(getattr(fighter, 'move', None), 'slot', '').split('_'))


STRIDE = 58.0   # px percorridos por ciclo de caminhada (evita "deslizar")



def snakeman_l_arm_state(attacker, opp=None):
    r"""Golpe L ('ult' / 'air_ult') espelhado com duas mãos ricocheteando uma na outra:
    - Mão 1 segue padrão de vale/descida-subida (\/\/\/...)
    - Mão 2 segue padrão espelhado de pico/subida-descida (/\/\/\/...)
    - Ambas permanecem conectadas ao corpo durante toda a animação."""
    dir_sn = 1 if getattr(attacker, "facing", 1) >= 0 else -1
    stand_h = float(getattr(getattr(attacker, "data", None), "stand_h", 86.0))
    sx = float(attacker.x) + dir_sn * 16.0
    sy = float(GROUND_Y) - float(getattr(attacker, "alt", 0.0)) - stand_h * 0.64

    if opp is not None and getattr(opp, "state", "") != "ko":
        tx = float(opp.x) - dir_sn * 12.0
        ty = float(GROUND_Y) - float(getattr(opp, "alt", 0.0)) - float(getattr(getattr(opp, "data", None), "stand_h", 86.0)) * 0.48
    else:
        tx = sx + dir_sn * 1220.0
        ty = sy

    dx_total = tx - sx
    if abs(dx_total) < 200.0:
        dx_total = dir_sn * 200.0
        tx = sx + dx_total

    m = attacker.move
    total_f = max(1, int(getattr(m, "total", 56)))
    f = max(0, int(getattr(attacker, "move_f", 0)))
    go_frames = max(6, int(round(total_f * 0.56)))
    back_frames = max(6, total_f - go_frames)

    if f <= go_frames:
        going_out = True
        prog = min(1.0, f / float(go_frames))
    else:
        going_out = False
        prog = max(0.0, 1.0 - ((f - go_frames) / float(back_frames)))

    # 6 dentes espelhados de ricochete entre as duas mãos ao longo da distância até o alvo
    teeth = 6
    amp_y = 54.0

    # Mão A: desce primeiro (\/)
    wps_a = [(sx, sy)]
    for k in range(teeth):
        frac_mid = (k + 0.5) / float(teeth)
        frac_end = (k + 1.0) / float(teeth)
        mx = sx + dx_total * frac_mid
        ex = sx + dx_total * frac_end
        y_valley = min(float(GROUND_Y) - 10.0, max(sy, ty) + amp_y)
        y_crest = max(24.0, min(sy, ty) - amp_y)
        wps_a.append((mx, y_valley))
        wps_a.append((ex, y_crest if k < teeth - 1 else ty))

    # Mão B: sobe primeiro (/\) — espelhada em relação à Mão A
    wps_b = [(sx, sy)]
    for k in range(teeth):
        frac_mid = (k + 0.5) / float(teeth)
        frac_end = (k + 1.0) / float(teeth)
        mx = sx + dx_total * frac_mid
        ex = sx + dx_total * frac_end
        y_crest = max(24.0, min(sy, ty) - amp_y)
        y_valley = min(float(GROUND_Y) - 10.0, max(sy, ty) + amp_y)
        wps_b.append((mx, y_crest))
        wps_b.append((ex, y_valley if k < teeth - 1 else ty))

    def _trace(wps):
        n_s = len(wps) - 1
        sc = prog * n_s
        s_i = min(n_s - 1, max(0, int(sc)))
        s_t = sc - s_i
        p0 = wps[s_i]
        p1 = wps[s_i + 1]
        fx = p0[0] + (p1[0] - p0[0]) * s_t
        fy = p0[1] + (p1[1] - p0[1]) * s_t
        pts_out = [(sx, sy)] + [wps[j] for j in range(1, s_i + 1)] + [(fx, fy)]
        return pts_out, (fx, fy)

    pts_a, fist_a = _trace(wps_a)
    pts_b, fist_b = _trace(wps_b)
    return pts_a, fist_a, going_out, prog, pts_b, fist_b



def snakeman_ld_zigzag_arm_state(attacker, opp=None):
    """Golpe L + D ('f_ult') do Snakeman seguindo o trajeto das setas:
    1) Vai reto para frente até além do inimigo (passa pelo inimigo antes de subir)
    2) Sobe reto até o topo da tela
    3) Vai reto para trás até o lado esquerdo
    4) Desce reto até perto do chão
    5) Avança reto por baixo até acertar o inimigo pela segunda vez."""
    dir_sn = 1 if getattr(attacker, "facing", 1) >= 0 else -1
    stand_h = float(getattr(getattr(attacker, "data", None), "stand_h", 86.0))
    ax = float(attacker.x)
    sx = ax + dir_sn * 16.0
    sy = float(GROUND_Y) - float(getattr(attacker, "alt", 0.0)) - stand_h * 0.62

    if opp is not None and getattr(opp, "state", "") != "ko":
        tx = float(opp.x) - dir_sn * 12.0
        ty = float(GROUND_Y) - float(getattr(opp, "alt", 0.0)) - float(getattr(getattr(opp, "data", None), "stand_h", 86.0)) * 0.44
    else:
        tx = sx + dir_sn * 520.0
        ty = float(GROUND_Y) - 36.0

    x_front = tx + dir_sn * 48.0
    x_back = ax - dir_sn * 56.0
    y_top = 24.0
    y_low = float(GROUND_Y) - 24.0

    waypoints = [
        (sx, sy),          # 0: Ombro do Luffy
        (x_front, sy),     # 1: Seta 1 -> vai reto para frente (passa pelo inimigo antes de subir)
        (x_front, y_top),  # 2: Seta 2 -> sobe reto até o topo
        (x_back, y_top),   # 3: Seta 3 -> vai reto para trás
        (x_back, y_low),   # 4: Seta 4 -> desce reto até a altura baixa
        (tx, y_low),       # 5a: Seta 5 -> avança reto por baixo até o X do inimigo
        (tx, ty),          # 5b: Acerta o inimigo pela segunda vez
    ]

    m = attacker.move
    total_f = max(1, int(getattr(m, "total", 46)))
    f = max(0, int(getattr(attacker, "move_f", 0)))
    go_f = max(6, int(round(total_f * 0.50)))
    back_f = max(8, total_f - go_f)

    if f <= go_f:
        going_out = True
        prog = min(1.0, max(0.0, f / float(go_f)))
    else:
        going_out = False
        prog = max(0.0, 1.0 - ((f - go_f) / float(back_f)))

    seg_lens = [
        math.hypot(waypoints[i + 1][0] - waypoints[i][0], waypoints[i + 1][1] - waypoints[i][1])
        for i in range(len(waypoints) - 1)
    ]
    tot_len = sum(seg_lens) or 1.0
    dist_goal = tot_len * prog

    # Progresso exato em que o punho passa pela coordenada X do adversário na primeira ida (segmento 0)
    dist_to_opp_seg0 = min(seg_lens[0], abs(tx - sx))
    pass_opp_prog = dist_to_opp_seg0 / tot_len

    acc = 0.0
    fist_x, fist_y = waypoints[-1]
    pts = [(sx, sy)]
    for idx_s, slen in enumerate(seg_lens):
        if acc + slen >= dist_goal - 1e-6 or idx_s == len(seg_lens) - 1:
            frac = 0.0 if slen <= 1e-6 else max(0.0, min(1.0, (dist_goal - acc) / slen))
            p0 = waypoints[idx_s]
            p1_pt = waypoints[idx_s + 1]
            fist_x = p0[0] + (p1_pt[0] - p0[0]) * frac
            fist_y = p0[1] + (p1_pt[1] - p0[1]) * frac
            pts.append((fist_x, fist_y))
            break
        acc += slen
        pts.append(waypoints[idx_s + 1])

    final_dash = going_out and (prog >= 0.85)
    passed_enemy_before_up = going_out and (prog >= pass_opp_prog)
    return pts, (fist_x, fist_y), going_out, prog, final_dash, passed_enemy_before_up


def snakeman_li_arm_state(attacker, opp=None):
    """Golpe L + I (sp_ult / air_sp_ult) com ALCANCE INFINITO:
    0: Ombro -> 1: Cima -> 2: Direita (frente) -> 3: Baixo -> 4: Direita (acerta inimigo em qualquer distância)
    e depois volta pelo MESMO trajeto (4 -> 3 -> 2 -> 1 -> 0) puxando o inimigo até ele."""
    dir_sn = 1 if attacker.facing >= 0 else -1
    sx = attacker.x + dir_sn * 16.0
    sy = GROUND_Y - attacker.alt - attacker.data.stand_h * 0.64

    if opp is not None and getattr(opp, "state", "") != "ko":
        tx = opp.x - dir_sn * 16.0
        ty = GROUND_Y - opp.alt - opp.data.stand_h * 0.48
    else:
        tx = sx + dir_sn * 950.0
        ty = sy

    dx_total = tx - sx
    if abs(dx_total) < 80.0:
        dx_total = dir_sn * 80.0

    mid_x = sx + dx_total * 0.52
    top_y = min(sy, ty) - 78.0
    bot_y = max(sy, ty) + 28.0
    end_x = sx + dx_total
    end_y = ty

    waypoints = [
        (sx, sy),          # 0: Ombro
        (sx, top_y),       # 1: Pra cima
        (mid_x, top_y),    # 2: Pra direita (frente)
        (mid_x, bot_y),    # 3: Pra baixo
        (end_x, end_y),    # 4: Pra direita até o inimigo (alcance infinito)
    ]

    m = attacker.move
    total_f = max(1, int(getattr(m, "total", 32)))
    f = max(0, int(getattr(attacker, "move_f", 0)))
    go_frames = max(4, int(round(total_f * 0.44)))
    back_frames = max(4, total_f - go_frames)

    if f <= go_frames:
        going_out = True
        prog = min(1.0, f / float(go_frames))
    else:
        going_out = False
        prog = max(0.0, 1.0 - ((f - go_frames) / float(back_frames)))

    n_segs = len(waypoints) - 1
    scaled = prog * n_segs
    seg_idx = min(n_segs - 1, max(0, int(scaled)))
    seg_t = scaled - seg_idx

    p0 = waypoints[seg_idx]
    p1 = waypoints[seg_idx + 1]
    fist_x = p0[0] + (p1[0] - p0[0]) * seg_t
    fist_y = p0[1] + (p1[1] - p0[1]) * seg_t

    pts = [waypoints[i] for i in range(seg_idx + 1)]
    pts.append((fist_x, fist_y))
    return pts, (fist_x, fist_y), going_out, prog


def snakeman_lo_arm_state(attacker, opp=None):
    """Golpe L + O (sk_ult / air_sk_ult) em degraus com ALCANCE INFINITO:
    Trajetória definida: direita -> cima -> direita -> cima -> esquerda -> cima -> direita -> baixo
    até o alvo e retorna pelo mesmo trajeto."""
    dir_sn = 1 if attacker.facing >= 0 else -1
    sx = attacker.x + dir_sn * 16.0
    sy = GROUND_Y - attacker.alt - attacker.data.stand_h * 0.64

    if opp is not None and getattr(opp, "state", "") != "ko":
        tx = opp.x - dir_sn * 14.0
        ty = GROUND_Y - opp.alt - opp.data.stand_h * 0.48
    else:
        tx = sx + dir_sn * 1100.0
        ty = sy

    dx_total = tx - sx
    if abs(dx_total) < 120.0:
        dx_total = dir_sn * 120.0

    y_hi = min(sy, ty) - 72.0
    y_lo = max(sy, ty) + 32.0

    waypoints = [
        (sx, sy),
        (sx + dx_total * 0.25, sy),
        (sx + dx_total * 0.25, y_hi),
        (sx + dx_total * 0.50, y_hi),
        (sx + dx_total * 0.50, y_hi - 28.0),
        (sx + dx_total * 0.35, y_hi - 28.0),
        (sx + dx_total * 0.35, y_hi - 52.0),
        (sx + dx_total * 0.75, y_hi - 52.0),
        (sx + dx_total * 0.75, y_lo),
        (sx + dx_total, y_lo),
        (sx + dx_total, ty),
    ]

    m = attacker.move
    total_f = max(1, int(getattr(m, "total", 56)))
    f = max(0, int(getattr(attacker, "move_f", 0)))
    go_frames = max(6, int(round(total_f * 0.50)))
    back_frames = max(6, total_f - go_frames)

    if f <= go_frames:
        going_out = True
        prog = min(1.0, f / float(go_frames))
    else:
        going_out = False
        prog = max(0.0, 1.0 - ((f - go_frames) / float(back_frames)))

    n_segs = len(waypoints) - 1
    scaled = prog * n_segs
    seg_idx = min(n_segs - 1, max(0, int(scaled)))
    seg_t = scaled - seg_idx

    p0 = waypoints[seg_idx]
    p1 = waypoints[seg_idx + 1]
    fist_x = p0[0] + (p1[0] - p0[0]) * seg_t
    fist_y = p0[1] + (p1[1] - p0[1]) * seg_t

    pts = [waypoints[i] for i in range(seg_idx + 1)]
    pts.append((fist_x, fist_y))
    return pts, (fist_x, fist_y), going_out, prog



SNAKEMAN_I_RAIN_SPECS = [
    ("C", "B", "D", "B"),
    ("C", "E", "B", "D", "B"),
    ("C", "D", "B", "B"),
    ("C", "E", "B", "E", "B"),
    ("C", "B", "E", "B"),
    ("C", "D", "B", "D", "B"),
    ("C", "E", "B", "B"),
    ("C", "D", "B", "E", "B"),
    ("C", "B", "D", "B"),
    ("C", "E", "B", "D", "B"),
    ("C", "D", "B", "B"),
    ("C", "E", "B", "B"),
]


# Offset angular/direcional de aproximação de cada uma das 12 bolinhas ao redor do inimigo
SNAKEMAN_12_APPROACH_OFFSETS = [
    (-72.0, -56.0),
    (74.0, -52.0),
    (-84.0, -10.0),
    (82.0, -14.0),
    (-64.0, 34.0),
    (66.0, 32.0),
    (-48.0, -76.0),
    (52.0, -72.0),
    (-92.0, 14.0),
    (90.0, 10.0),
    (-34.0, -42.0),
    (36.0, -38.0),
]


def snakeman_i_rain_12_arms(attacker, opp=None):
    """Retorna o estado do comando I (slot 'sp') com 12 bolinhas independentes:
    - Luffy desfere vários socos para cima em sequência durante o ataque.
    - Os socos para cima param quando todas as 12 bolinhas atingem.
    - Os 12 braços seguem trajetórias de 90° e convergem para o inimigo por várias direções."""
    dir_sn = 1 if getattr(attacker, "facing", 1) >= 0 else -1
    ax = float(getattr(attacker, "x", 400.0))
    ay = float(GROUND_Y - getattr(attacker, "alt", 0.0) - getattr(getattr(attacker, "data", None), "stand_h", 86.0) * 0.64)

    f = max(0, int(getattr(attacker, "move_f", 0)))
    m = getattr(attacker, "move", None)
    startup_f = max(0, int(getattr(m, "startup", 4)))
    top_y = max(22.0, float(GROUND_Y) - 315.0)
    floor_y = float(GROUND_Y) - 6.0

    opp_x = float(getattr(opp, "x", ax + dir_sn * 220.0)) if opp is not None else (ax + dir_sn * 220.0)
    opp_y = float(GROUND_Y - getattr(opp, "alt", 0.0) - getattr(getattr(opp, "data", None), "stand_h", 86.0) * 0.48) if opp is not None else float(GROUND_Y - 42.0)

    raw_t = max(0.0, (f - startup_f) / 60.0)
    center_x = (ax + opp_x) * 0.5
    span_w = max(560.0, abs(opp_x - ax) + 480.0)
    left_x = max(WALL_MARGIN + 40.0, center_x - span_w * 0.5)
    right_x = left_x + span_w

    arms_out = []
    all_balls_hit = True
    all_done = True

    for idx in range(12):
        frac_x = idx / 11.0
        base_x = left_x + (right_x - left_x) * frac_x
        delay_t = idx * 0.052
        fall_dur = 0.44
        fade_dur = 0.20
        local_t = raw_t - delay_t
        if local_t <= 0.0:
            all_balls_hit = False
            all_done = False
            continue

        if local_t < fall_dur:
            all_balls_hit = False
        if local_t < (fall_dur + fade_dur):
            all_done = False

        steps_spec = SNAKEMAN_I_RAIN_SPECS[idx]
        cur_x = base_x
        cur_y = top_y
        wps = [(cur_x, cur_y)]

        step_h_x = 46.0
        step_v_y = 44.0
        ox_d, oy_d = SNAKEMAN_12_APPROACH_OFFSETS[idx]
        pre_x = clamp(opp_x + ox_d, WALL_MARGIN + 24.0, 2000.0)
        pre_y = clamp(opp_y + oy_d, 26.0, floor_y - 10.0)

        for st_dir in steps_spec:
            if st_dir == "C":
                cur_y = max(20.0, cur_y - step_v_y * 0.5)
            elif st_dir == "B":
                cur_y = min(pre_y, cur_y + step_v_y)
            elif st_dir == "D":
                cur_x = min(right_x + 40.0, cur_x + step_h_x)
            elif st_dir == "E":
                cur_x = max(WALL_MARGIN + 20.0, cur_x - step_h_x)
            if wps[-1] != (cur_x, cur_y):
                wps.append((cur_x, cur_y))

        for cand in ((pre_x, wps[-1][1]), (pre_x, pre_y), (opp_x, pre_y), (opp_x, opp_y)):
            if wps[-1] != cand:
                wps.append(cand)

        seg_lens = [math.hypot(wps[k + 1][0] - wps[k][0], wps[k + 1][1] - wps[k][1]) for k in range(len(wps) - 1)]
        tot_len = sum(seg_lens) or 1.0

        impacted = local_t >= fall_dur
        if not impacted:
            prog_arm = max(0.0, min(1.0, local_t / fall_dur))
            alpha_k = 1.0
        else:
            prog_arm = 1.0
            post_t = local_t - fall_dur
            alpha_k = max(0.0, 1.0 - (post_t / fade_dur))
            if alpha_k <= 0.0:
                continue

        dist_goal = tot_len * prog_arm
        acc = 0.0
        fist_pt = wps[-1]
        draw_pts = [wps[0]]
        for s_i, slen in enumerate(seg_lens):
            if acc + slen >= dist_goal - 1e-6 or s_i == len(seg_lens) - 1:
                ratio_s = 0.0 if slen <= 1e-6 else max(0.0, min(1.0, (dist_goal - acc) / slen))
                p0x, p0y = wps[s_i]
                p1x, p1y = wps[s_i + 1]
                fist_pt = (p0x + (p1x - p0x) * ratio_s, p0y + (p1y - p0y) * ratio_s)
                draw_pts.append(fist_pt)
                break
            acc += slen
            draw_pts.append(wps[s_i + 1])

        arms_out.append({
            "index": idx + 1,
            "pts": draw_pts,
            "fist": fist_pt,
            "prog": prog_arm,
            "impacted": impacted,
            "alpha": alpha_k,
            "just_impacted": impacted and ((local_t - fall_dur) <= 0.04),
        })

    # Vários socos de Luffy até o topo da tela durante o ataque, parando quando todas as 12 bolinhas acertarem
    up_punches = []
    if not all_balls_hit and raw_t > 0.0:
        punch_cycle = 0.14
        reach_up_dist = max(120.0, ay - top_y)
        for p_idx in range(6):
            p_local = raw_t - p_idx * punch_cycle
            if 0.0 <= p_local <= 0.22:
                u_prog = p_local / 0.22
                u_ext = math.sin(u_prog * math.pi)
                sh_ux = ax + dir_sn * (10.0 + (p_idx % 2) * 10.0)
                sh_uy = ay
                tip_ux = sh_ux + dir_sn * ((1 if p_idx % 2 == 0 else -1) * 14.0)
                tip_uy = max(top_y, ay - reach_up_dist * u_ext)
                up_pts = [(sh_ux, sh_uy), (sh_ux, tip_uy), (tip_ux, tip_uy)]
                up_punches.append({"pts": up_pts, "fist": (tip_ux, tip_uy)})

    return {
        "reached_top": True,
        "top_prog": 1.0,
        "top_pts": [],
        "top_fist": (ax, ay),
        "up_punches": up_punches,
        "arms": arms_out,
        "all_balls_hit": all_balls_hit,
        "all_done": all_done and (raw_t > (11 * 0.052 + fall_dur + fade_dur)),
    }

    f = max(0, int(getattr(attacker, "move_f", 0)))
    m = getattr(attacker, "move", None)
    startup_f = max(0, int(getattr(m, "startup", 4)))
    top_y = max(22.0, float(GROUND_Y) - 315.0)
    floor_y = float(GROUND_Y) - 6.0

    opp_x = float(getattr(opp, "x", ax + dir_sn * 220.0)) if opp is not None else (ax + dir_sn * 220.0)
    opp_y = float(GROUND_Y - getattr(opp, "alt", 0.0) - getattr(getattr(opp, "data", None), "stand_h", 86.0) * 0.48) if opp is not None else float(GROUND_Y - 42.0)

    reach_top_duration = 0.22
    raw_t = max(0.0, (f - startup_f) / 60.0)
    top_prog = max(0.0, min(1.0, raw_t / reach_top_duration))

    sh_pt = (ax + dir_sn * 14.0, ay)
    top_reach_x = ax + dir_sn * 28.0
    cur_top_y = ay + (top_y - ay) * top_prog
    top_arm_pts = [sh_pt, (top_reach_x, sh_pt[1]), (top_reach_x, cur_top_y)]
    top_fist_pt = (top_reach_x, cur_top_y)
    reached_top = top_prog >= 1.0

    arms_out = []
    if not reached_top:
        return {
            "reached_top": False,
            "top_prog": top_prog,
            "top_pts": top_arm_pts,
            "top_fist": top_fist_pt,
            "arms": arms_out,
            "all_done": False,
        }

    rain_t = max(0.0, raw_t - reach_top_duration)
    center_x = (ax + opp_x) * 0.5
    span_w = max(560.0, abs(opp_x - ax) + 480.0)
    left_x = max(WALL_MARGIN + 40.0, center_x - span_w * 0.5)
    right_x = left_x + span_w

    all_done = True
    for idx in range(12):
        frac_x = idx / 11.0
        base_x = left_x + (right_x - left_x) * frac_x
        delay_t = idx * 0.055
        fall_dur = 0.46
        fade_dur = 0.22
        local_t = rain_t - delay_t
        if local_t <= 0.0:
            all_done = False
            continue

        total_arm_life = fall_dur + fade_dur
        if local_t < total_arm_life:
            all_done = False

        steps_spec = SNAKEMAN_I_RAIN_SPECS[idx]
        cur_x = base_x
        cur_y = top_y
        wps = [(cur_x, cur_y)]

        step_h_x = 46.0
        step_v_y = 44.0
        ox_d, oy_d = SNAKEMAN_12_APPROACH_OFFSETS[idx]
        # Direções variadas ao redor do inimigo antes da curva final até o centro do alvo
        pre_x = clamp(opp_x + ox_d, WALL_MARGIN + 24.0, 2000.0)
        pre_y = clamp(opp_y + oy_d, 26.0, floor_y - 10.0)

        for st_dir in steps_spec:
            if st_dir == "C":
                cur_y = max(20.0, cur_y - step_v_y * 0.5)
            elif st_dir == "B":
                cur_y = min(pre_y, cur_y + step_v_y)
            elif st_dir == "D":
                cur_x = min(right_x + 40.0, cur_x + step_h_x)
            elif st_dir == "E":
                cur_x = max(WALL_MARGIN + 20.0, cur_x - step_h_x)
            if wps[-1] != (cur_x, cur_y):
                wps.append((cur_x, cur_y))

        # Aproximação em 90° por direção distinta (pre_x, pre_y) -> (opp_x, pre_y) -> (opp_x, opp_y)
        for cand in ((pre_x, wps[-1][1]), (pre_x, pre_y), (opp_x, pre_y), (opp_x, opp_y)):
            if wps[-1] != cand:
                wps.append(cand)

        seg_lens = [math.hypot(wps[k + 1][0] - wps[k][0], wps[k + 1][1] - wps[k][1]) for k in range(len(wps) - 1)]
        tot_len = sum(seg_lens) or 1.0

        impacted = local_t >= fall_dur
        if not impacted:
            prog_arm = max(0.0, min(1.0, local_t / fall_dur))
            alpha_k = 1.0
        else:
            prog_arm = 1.0
            post_t = local_t - fall_dur
            alpha_k = max(0.0, 1.0 - (post_t / fade_dur))
            if alpha_k <= 0.0:
                continue

        dist_goal = tot_len * prog_arm
        acc = 0.0
        fist_pt = wps[-1]
        draw_pts = [wps[0]]
        for s_i, slen in enumerate(seg_lens):
            if acc + slen >= dist_goal - 1e-6 or s_i == len(seg_lens) - 1:
                ratio_s = 0.0 if slen <= 1e-6 else max(0.0, min(1.0, (dist_goal - acc) / slen))
                p0x, p0y = wps[s_i]
                p1x, p1y = wps[s_i + 1]
                fist_pt = (p0x + (p1x - p0x) * ratio_s, p0y + (p1y - p0y) * ratio_s)
                draw_pts.append(fist_pt)
                break
            acc += slen
            draw_pts.append(wps[s_i + 1])

        arms_out.append({
            "index": idx + 1,
            "pts": draw_pts,
            "fist": fist_pt,
            "prog": prog_arm,
            "impacted": impacted,
            "alpha": alpha_k,
            "just_impacted": impacted and ((local_t - fall_dur) <= 0.04),
        })

    return {
        "reached_top": True,
        "top_prog": 1.0,
        "top_pts": top_arm_pts,
        "top_fist": top_fist_pt,
        "arms": arms_out,
        "all_done": all_done and (rain_t > (11 * 0.055 + fall_dur + fade_dur)),
    }

    f = max(0, int(getattr(attacker, "move_f", 0)))
    m = getattr(attacker, "move", None)
    startup_f = max(0, int(getattr(m, "startup", 4)))
    top_y = max(22.0, float(GROUND_Y) - 315.0)
    floor_y = float(GROUND_Y) - 6.0

    opp_x = float(getattr(opp, "x", ax + dir_sn * 220.0)) if opp is not None else (ax + dir_sn * 220.0)
    opp_y = float(GROUND_Y - getattr(opp, "alt", 0.0) - getattr(getattr(opp, "data", None), "stand_h", 86.0) * 0.48) if opp is not None else float(GROUND_Y - 42.0)

    # Fase 1: esticar o braço de Luffy até o topo da tela antes de iniciar a chuva
    reach_top_duration = 0.24
    raw_t = max(0.0, (f - startup_f) / 60.0)
    top_prog = max(0.0, min(1.0, raw_t / reach_top_duration))

    sh_pt = (ax + dir_sn * 14.0, ay)
    top_reach_x = ax + dir_sn * 28.0
    cur_top_y = ay + (top_y - ay) * top_prog
    # Braço inicial até o topo em segmentos ortogonais de 90°
    top_arm_pts = [sh_pt, (top_reach_x, sh_pt[1]), (top_reach_x, cur_top_y)]
    top_fist_pt = (top_reach_x, cur_top_y)
    reached_top = top_prog >= 1.0

    arms_out = []
    if not reached_top:
        return {
            "reached_top": False,
            "top_prog": top_prog,
            "top_pts": top_arm_pts,
            "top_fist": top_fist_pt,
            "arms": arms_out,
        }

    # Fase 2: chuva dos 12 braços independentes a partir do topo da tela,
    # cada um fazendo sua trajetória em 90° e uma curva final em direção ao inimigo
    rain_t = max(0.0, raw_t - reach_top_duration)
    center_x = (ax + opp_x) * 0.5
    span_w = max(540.0, abs(opp_x - ax) + 460.0)
    left_x = max(WALL_MARGIN + 40.0, center_x - span_w * 0.5)
    right_x = left_x + span_w

    for idx in range(12):
        frac_x = idx / 11.0
        base_x = left_x + (right_x - left_x) * frac_x
        delay_t = idx * 0.048
        fall_dur = 0.44
        fade_dur = 0.20
        local_t = rain_t - delay_t
        if local_t <= 0.0:
            continue

        steps_spec = SNAKEMAN_I_RAIN_SPECS[idx]
        cur_x = base_x
        cur_y = top_y
        wps = [(cur_x, cur_y)]

        step_h_x = 44.0
        step_v_y = 48.0
        # Desce parando um pouco acima do alvo para executar a curva final até o inimigo
        pre_target_y = min(floor_y - 44.0, opp_y - 34.0)

        for st_dir in steps_spec:
            if st_dir == "C":
                cur_y = max(20.0, cur_y - step_v_y * 0.55)
            elif st_dir == "B":
                cur_y = min(pre_target_y, cur_y + step_v_y)
            elif st_dir == "D":
                cur_x = min(right_x + 40.0, cur_x + step_h_x)
            elif st_dir == "E":
                cur_x = max(WALL_MARGIN + 20.0, cur_x - step_h_x)
            if wps[-1] != (cur_x, cur_y):
                wps.append((cur_x, cur_y))

        # Curva final em 90° diretamente em direção ao inimigo (opp_x, opp_y)
        elbow_x = opp_x
        elbow_y = wps[-1][1]
        final_pt = (opp_x, opp_y)
        for cand in ((elbow_x, elbow_y), final_pt):
            if wps[-1] != cand:
                wps.append(cand)

        seg_lens = [math.hypot(wps[k + 1][0] - wps[k][0], wps[k + 1][1] - wps[k][1]) for k in range(len(wps) - 1)]
        tot_len = sum(seg_lens) or 1.0

        impacted = local_t >= fall_dur
        if not impacted:
            prog_arm = max(0.0, min(1.0, local_t / fall_dur))
            alpha_k = 1.0
        else:
            prog_arm = 1.0
            post_t = local_t - fall_dur
            alpha_k = max(0.0, 1.0 - (post_t / fade_dur))
            if alpha_k <= 0.0:
                continue

        dist_goal = tot_len * prog_arm
        acc = 0.0
        fist_pt = wps[-1]
        draw_pts = [wps[0]]
        for s_i, slen in enumerate(seg_lens):
            if acc + slen >= dist_goal - 1e-6 or s_i == len(seg_lens) - 1:
                ratio_s = 0.0 if slen <= 1e-6 else max(0.0, min(1.0, (dist_goal - acc) / slen))
                p0x, p0y = wps[s_i]
                p1x, p1y = wps[s_i + 1]
                fist_pt = (p0x + (p1x - p0x) * ratio_s, p0y + (p1y - p0y) * ratio_s)
                draw_pts.append(fist_pt)
                break
            acc += slen
            draw_pts.append(wps[s_i + 1])

        arms_out.append({
            "index": idx + 1,
            "pts": draw_pts,
            "fist": fist_pt,
            "prog": prog_arm,
            "impacted": impacted,
            "alpha": alpha_k,
            "just_impacted": impacted and ((local_t - fall_dur) <= 0.035),
        })

    return {
        "reached_top": True,
        "top_prog": 1.0,
        "top_pts": top_arm_pts,
        "top_fist": top_fist_pt,
        "arms": arms_out,
    }

    opp_x = float(getattr(opp, "x", getattr(attacker, "x", 400.0) + dir_sn * 220.0)) if opp is not None else (float(getattr(attacker, "x", 400.0)) + dir_sn * 220.0)
    opp_y = float(GROUND_Y - getattr(opp, "alt", 0.0) - getattr(getattr(opp, "data", None), "stand_h", 86.0) * 0.48) if opp is not None else float(GROUND_Y - 42.0)

    center_x = (float(getattr(attacker, "x", 400.0)) + opp_x) * 0.5
    span_w = max(520.0, abs(opp_x - float(getattr(attacker, "x", 400.0))) + 460.0)
    left_x = max(WALL_MARGIN + 40.0, center_x - span_w * 0.5)
    right_x = left_x + span_w

    top_y = max(24.0, float(GROUND_Y) - 310.0)
    floor_y = float(GROUND_Y) - 6.0

    arms_out = []
    for idx in range(12):
        frac_x = idx / 11.0
        base_x = left_x + (right_x - left_x) * frac_x
        # Pequenos intervalos escalonados entre os 12 braços para não caírem todos juntos
        delay_t = idx * 0.052
        fall_dur = 0.44
        fade_dur = 0.20
        local_t = elapsed - delay_t
        if local_t <= 0.0:
            continue

        steps_spec = SNAKEMAN_I_RAIN_SPECS[idx]
        cur_x = base_x
        cur_y = top_y
        wps = [(cur_x, cur_y)]

        step_h_x = 46.0
        step_v_y = 54.0
        target_floor_y = min(floor_y, opp_y + 28.0) if abs(base_x - opp_x) < 70.0 and (idx % 2 == 0) else floor_y

        for st_dir in steps_spec:
            if st_dir == "C":
                cur_y = max(20.0, cur_y - step_v_y * 0.65)
            elif st_dir == "B":
                cur_y = min(target_floor_y, cur_y + step_v_y)
            elif st_dir == "D":
                cur_x = min(right_x + 40.0, cur_x + step_h_x)
            elif st_dir == "E":
                cur_x = max(WALL_MARGIN + 20.0, cur_x - step_h_x)
            if wps[-1] != (cur_x, cur_y):
                wps.append((cur_x, cur_y))

        # Garante descida até o chão ou posição do adversário
        if abs(base_x - opp_x) <= 68.0 and idx in (1, 3, 5, 7, 9, 11):
            final_pt = (opp_x, opp_y)
        else:
            final_pt = (wps[-1][0], floor_y)
        if wps[-1] != final_pt:
            if abs(final_pt[0] - wps[-1][0]) > 0.5 and abs(final_pt[1] - wps[-1][1]) > 0.5:
                wps.append((final_pt[0], wps[-1][1]))
            wps.append(final_pt)

        # Calcula comprimento total e posição do punho ao longo dos segmentos de 90°
        seg_lens = [math.hypot(wps[k + 1][0] - wps[k][0], wps[k + 1][1] - wps[k][1]) for k in range(len(wps) - 1)]
        tot_len = sum(seg_lens) or 1.0

        impacted = local_t >= fall_dur
        if not impacted:
            prog_arm = max(0.0, min(1.0, local_t / fall_dur))
            alpha_k = 1.0
        else:
            prog_arm = 1.0
            post_t = local_t - fall_dur
            alpha_k = max(0.0, 1.0 - (post_t / fade_dur))
            if alpha_k <= 0.0:
                continue

        dist_goal = tot_len * prog_arm
        acc = 0.0
        fist_pt = wps[-1]
        draw_pts = [wps[0]]
        for s_i, slen in enumerate(seg_lens):
            if acc + slen >= dist_goal - 1e-6 or s_i == len(seg_lens) - 1:
                ratio_s = 0.0 if slen <= 1e-6 else max(0.0, min(1.0, (dist_goal - acc) / slen))
                ax, ay = wps[s_i]
                bx, by = wps[s_i + 1]
                fist_pt = (ax + (bx - ax) * ratio_s, ay + (by - ay) * ratio_s)
                draw_pts.append(fist_pt)
                break
            acc += slen
            draw_pts.append(wps[s_i + 1])

        arms_out.append({
            "index": idx + 1,
            "pts": draw_pts,
            "fist": fist_pt,
            "prog": prog_arm,
            "impacted": impacted,
            "alpha": alpha_k,
            "just_impacted": impacted and ((local_t - fall_dur) <= 0.035),
        })

    return arms_out



def snakeman_o_barrage_arms(attacker, opp=None):
    """Barragem intensa de alcance infinito estilo Star Platinum / The World para O ('sk') e D + O ('f_sk').
    Aumenta a quantidade e a cadência de socos disparados na frente do Luffy."""
    dir_sn = 1 if getattr(attacker, "facing", 1) >= 0 else -1
    ax = float(getattr(attacker, "x", 400.0))
    ay = float(GROUND_Y - getattr(attacker, "alt", 0.0) - getattr(getattr(attacker, "data", None), "stand_h", 86.0) * 0.56)
    f = max(0, int(getattr(attacker, "move_f", 0)))
    m = getattr(attacker, "move", None)
    startup_f = max(0, int(getattr(m, "startup", 5)))
    active_f = max(1, int(getattr(m, "active", 32)))
    if f < startup_f or f >= startup_f + active_f:
        return []

    target_ref = opp if opp is not None else getattr(attacker, "opp", None)
    if target_ref is not None and getattr(target_ref, "state", "") != "ko":
        max_reach = max(140.0, abs(float(target_ref.x) - ax) + 28.0)
    else:
        max_reach = 1200.0

    punches = []
    offsets_y = (
        -32.0, -26.0, -20.0, -14.0, -8.0, -2.0, 4.0,
        10.0, 16.0, 22.0, 28.0, -23.0, 7.0, 19.0,
    )
    for idx in range(14):
        phase = ((f - startup_f) * 0.68 + idx * 0.29) % 1.0
        pulse = math.sin(phase * math.pi)
        reach = min(max_reach, 32.0 + max_reach * 0.90 * pulse)
        oy = offsets_y[idx] + math.sin((f + idx * 4) * 1.1) * 4.0
        sx = ax + dir_sn * 16.0
        sy = ay + oy
        ex = ax + dir_sn * (16.0 + reach)
        ey = sy
        punches.append({
            "start": (sx, sy),
            "fist": (ex, ey),
            "alpha": 1.0,
            "pulse": pulse,
        })
    return punches

    target_ref = opp if opp is not None else getattr(attacker, "opp", None)
    if target_ref is not None and getattr(target_ref, "state", "") != "ko":
        max_reach = max(120.0, abs(float(target_ref.x) - ax) + 24.0)
    else:
        max_reach = 1150.0

    punches = []
    offsets_y = (-24.0, -14.0, -4.0, 6.0, 16.0, -19.0, 11.0)
    for idx in range(7):
        phase = ((f - startup_f) * 0.45 + idx * 0.37) % 1.0
        pulse = math.sin(phase * math.pi)
        reach = min(max_reach, 36.0 + max_reach * 0.85 * pulse)
        oy = offsets_y[idx] + math.sin((f + idx * 3) * 0.8) * 3.0
        sx = ax + dir_sn * 16.0
        sy = ay + oy
        ex = ax + dir_sn * (16.0 + reach)
        ey = sy
        punches.append({
            "start": (sx, sy),
            "fist": (ex, ey),
            "alpha": 1.0,
            "pulse": pulse,
        })
    return punches

    punches = []
    # 7 linhas de soco simultâneas/alternadas em alta cadência na zona frontal
    offsets_y = (-24.0, -14.0, -4.0, 6.0, 16.0, -19.0, 11.0)
    for idx in range(7):
        phase = ((f - startup_f) * 0.42 + idx * 0.37) % 1.0
        reach = 26.0 + 68.0 * math.sin(phase * math.pi)
        oy = offsets_y[idx] + math.sin((f + idx * 3) * 0.8) * 3.0
        sx = ax + dir_sn * 16.0
        sy = ay + oy
        ex = ax + dir_sn * (16.0 + reach)
        ey = sy
        punches.append({
            "start": (sx, sy),
            "fist": (ex, ey),
            "alpha": 0.45 + 0.55 * math.sin(phase * math.pi),
        })
    return punches



def snakeman_air_il_web_arms(attacker, opp=None):
    """Golpe I + L no ar ('air_sp_ult'): múltiplos braços simultâneos de diferentes alturas e ângulos
    (por cima, altura do peito, por baixo e cruzando trajetórias em 90°), formando uma rede
    vermelha e preta que converge no adversário e acerta quase junto."""
    dir_sn = 1 if getattr(attacker, "facing", 1) >= 0 else -1
    ax = float(getattr(attacker, "x", 400.0))
    ay = float(GROUND_Y - getattr(attacker, "alt", 0.0) - getattr(getattr(attacker, "data", None), "stand_h", 86.0) * 0.56)

    target_ref = opp if opp is not None else getattr(attacker, "opp", None)
    if target_ref is not None and getattr(target_ref, "state", "") != "ko":
        tx = float(target_ref.x)
        ty = float(GROUND_Y - getattr(target_ref, "alt", 0.0) - getattr(getattr(target_ref, "data", None), "stand_h", 86.0) * 0.48)
    else:
        tx = ax + dir_sn * 260.0
        ty = ay

    f = max(0, int(getattr(attacker, "move_f", 0)))
    m = getattr(attacker, "move", None)
    startup_f = max(0, int(getattr(m, "startup", 6)))
    active_f = max(1, int(getattr(m, "active", 24)))
    raw_prog = max(0.0, min(1.0, (f - startup_f) / float(active_f)))

    arm_specs = [
        (-86.0, 0.25, 0.00),
        (0.0, 0.45, 0.02),
        (78.0, 0.30, 0.04),
        (-68.0, 0.65, 0.05),
        (64.0, 0.55, 0.06),
        (-16.0, 0.78, 0.07),
        (-98.0, 0.48, 0.08),
        (88.0, 0.72, 0.09),
    ]

    sh_pt = (ax + dir_sn * 14.0, ay)
    arms_out = []
    any_converged = False
    for idx, (dy_off, cross_frac, lag_p) in enumerate(arm_specs):
        p_i = max(0.0, min(1.0, (raw_prog - lag_p) / max(0.25, 1.0 - lag_p)))
        if p_i >= 0.85:
            any_converged = True
        mid_x = ax + (tx - ax) * cross_frac
        lane_y = clamp(ty + dy_off, 24.0, float(GROUND_Y) - 12.0)
        wps = [
            sh_pt,
            (mid_x, sh_pt[1]),
            (mid_x, lane_y),
            (tx, lane_y),
            (tx, ty),
        ]
        dedup = [wps[0]]
        for cand in wps[1:]:
            if math.hypot(cand[0] - dedup[-1][0], cand[1] - dedup[-1][1]) > 0.5:
                dedup.append(cand)

        seg_lens = [math.hypot(dedup[k + 1][0] - dedup[k][0], dedup[k + 1][1] - dedup[k][1]) for k in range(len(dedup) - 1)]
        tot_len = sum(seg_lens) or 1.0
        dist_goal = tot_len * p_i

        acc = 0.0
        fist_pt = dedup[-1]
        draw_pts = [dedup[0]]
        for s_i, slen in enumerate(seg_lens):
            if acc + slen >= dist_goal - 1e-6 or s_i == len(seg_lens) - 1:
                ratio_s = 0.0 if slen <= 1e-6 else max(0.0, min(1.0, (dist_goal - acc) / slen))
                p0x, p0y = dedup[s_i]
                p1x, p1y = dedup[s_i + 1]
                fist_pt = (p0x + (p1x - p0x) * ratio_s, p0y + (p1y - p0y) * ratio_s)
                draw_pts.append(fist_pt)
                break
            acc += slen
            draw_pts.append(dedup[s_i + 1])

        arms_out.append({
            "index": idx + 1,
            "pts": draw_pts,
            "fist": fist_pt,
            "prog": p_i,
            "converged": p_i >= 0.90,
        })

    return {
        "target": (tx, ty),
        "arms": arms_out,
        "any_converged": any_converged,
        "all_converged": raw_prog >= 0.90,
    }



def snakeman_air_ol_barrage_arms(attacker, opp=None):
    """Chuva map-wide de socos pretos descendo muito rápido do alto da tela para O + L no ar ('air_sk_ult').
    Cobre todo o mapa em direção ao chão e ao adversário enquanto Luffy permanece no ar sem os braços."""
    dir_sn = 1 if getattr(attacker, "facing", 1) >= 0 else -1
    ax = float(getattr(attacker, "x", 400.0))
    f = max(0, int(getattr(attacker, "move_f", 0)))
    m = getattr(attacker, "move", None)
    startup_f = max(0, int(getattr(m, "startup", 4)))
    active_f = max(1, int(getattr(m, "active", 390)))
    if f < startup_f or f >= startup_f + active_f:
        return []

    target_ref = opp if opp is not None else getattr(attacker, "opp", None)
    opp_x = float(getattr(target_ref, "x", ax + dir_sn * 200.0)) if (target_ref is not None and getattr(target_ref, "state", "") != "ko") else (ax + dir_sn * 200.0)
    opp_y = float(GROUND_Y - getattr(target_ref, "alt", 0.0) - getattr(getattr(target_ref, "data", None), "stand_h", 86.0) * 0.45) if (target_ref is not None and getattr(target_ref, "state", "") != "ko") else float(GROUND_Y - 38.0)

    # Cobre todo o mapa horizontalmente (de ponta a ponta da arena + foco extra no inimigo)
    center_x = (ax + opp_x) * 0.5
    map_left = max(WALL_MARGIN + 8.0, center_x - 660.0)
    map_right = center_x + 660.0
    span_w = max(900.0, map_right - map_left)

    top_y = -18.0
    floor_y = float(GROUND_Y) - 4.0
    rel_f = f - startup_f

    punches = []
    # 38 colunas de socos pretos descendo em altíssima velocidade por todo o mapa
    total_streams = 38
    for idx in range(total_streams):
        if idx < 28:
            # Distribuídos por todo o mapa
            base_x = map_left + (span_w * (idx / 27.0))
            target_y = floor_y
        else:
            # Feixes extras convergindo na região do adversário
            spread_opp = ((idx - 28) - 4.5) * 26.0
            base_x = opp_x + spread_opp
            target_y = opp_y + 18.0

        # Descida muito rápida em ciclo contínuo
        speed_mult = 1.45 + (idx % 5) * 0.16
        phase = (rel_f * 0.115 * speed_mult + idx * 0.31) % 1.0
        cur_y = top_y + (target_y - top_y) * phase
        streak_len = 86.0 + (idx % 4) * 28.0
        tail_y = max(top_y, cur_y - streak_len)
        tilt_x = ((idx % 3) - 1) * 5.0

        punches.append({
            "start": (base_x - tilt_x, tail_y),
            "fist": (base_x + tilt_x, cur_y),
            "impact": phase >= 0.90,
            "width": 5 + (idx % 3) * 2,
        })
    return punches

    target_ref = opp if opp is not None else getattr(attacker, "opp", None)
    if target_ref is not None and getattr(target_ref, "state", "") != "ko":
        max_reach = max(160.0, abs(float(target_ref.x) - ax) + 45.0)
    else:
        max_reach = 1250.0

    offsets_y = (
        -48.0, -42.0, -36.0, -30.0, -24.0, -18.0, -12.0, -6.0,
        0.0, 6.0, 12.0, 18.0, 24.0, 30.0, 36.0, 42.0,
        -39.0, -27.0, -15.0, -3.0, 9.0, 21.0, 33.0, 45.0,
    )
    punches = []
    rel_f = f - startup_f
    for idx in range(24):
        phase = (rel_f * 0.85 + idx * 0.23) % 1.0
        pulse = math.sin(phase * math.pi)
        reach = min(max_reach, 34.0 + max_reach * 0.92 * pulse)
        oy = offsets_y[idx] + math.sin((rel_f + idx * 5) * 1.25) * 5.0
        sx = ax + dir_sn * 14.0
        sy = clamp(ay + oy, 20.0, float(GROUND_Y) - 10.0)
        ex = ax + dir_sn * (14.0 + reach)
        ey = sy
        punches.append({
            "start": (sx, sy),
            "fist": (ex, ey),
            "alpha": 1.0,
            "pulse": pulse,
        })
    return punches



def snakeman_j_punch_arm_state(attacker, opp=None):
    """Braço esticado frontal para o soco J ('lp', 'f_lp', 'cr_lp', 'air_lp') do Snakeman,
    saindo da altura do ombro e parando na posição do inimigo (sistema igual ao Boundman)."""
    dir_sn = 1 if getattr(attacker, "facing", 1) >= 0 else -1
    m = getattr(attacker, "move", None)
    slot = getattr(m, "slot", "lp")
    ax = float(getattr(attacker, "x", 400.0))
    stand_h = float(getattr(getattr(attacker, "data", None), "stand_h", 86.0))
    y_ratio = 0.44 if slot == "cr_lp" else 0.72
    sy = float(GROUND_Y - getattr(attacker, "alt", 0.0) - stand_h * y_ratio)
    sx = ax + dir_sn * 16.0

    f = max(0, int(getattr(attacker, "move_f", 0)))
    st = max(1, int(getattr(m, "startup", 1)))
    ac = max(1, int(getattr(m, "active", 10)))
    rc = max(1, int(getattr(m, "recovery", 8)))
    if f < st:
        prog = (f + 1) / float(st) * 0.45
    elif f < st + ac:
        u_ac = (f - st) / float(ac)
        prog = 0.45 + 0.55 * math.sin(min(1.0, u_ac * 1.35) * (math.pi * 0.5))
    else:
        u_rc = min(1.0, (f - (st + ac)) / float(rc))
        prog = max(0.0, 1.0 - u_rc)

    target_ref = opp if opp is not None else getattr(attacker, "opp", None)
    if target_ref is not None and getattr(target_ref, "state", "") != "ko":
        tdx = max(56.0, min(1280.0, abs(float(target_ref.x) - ax) + 12.0))
    else:
        tdx = float(getattr(attacker, "sn_target_dx", 220.0))
    max_len = max(56.0, tdx - 16.0)
    reach = 22.0 + max(0.0, max_len - 22.0) * prog
    ex = sx + dir_sn * reach
    ey = sy
    return [(sx, sy), (ex, ey)], (ex, ey), prog


def snakeman_defined_path_arm_state(attacker, opp=None):
    """Trajetórias com desvios em 90 graus para os golpes do Snakeman
    (preservando o L + I / snakeman_li_arm_state intacto), com ida e volta um pouco mais lentas
    e acerto apenas ao chegar ao adversário."""
    dir_sn = 1 if attacker.facing >= 0 else -1
    sx = attacker.x + dir_sn * 16.0
    sy = GROUND_Y - attacker.alt - attacker.data.stand_h * 0.64

    if opp is not None and getattr(opp, "state", "") != "ko":
        tx = opp.x - dir_sn * 14.0
        ty = GROUND_Y - opp.alt - opp.data.stand_h * 0.48
    else:
        tx = sx + dir_sn * 780.0
        ty = sy

    dx_total = tx - sx
    if abs(dx_total) < 120.0:
        dx_total = dir_sn * 120.0

    slot = getattr(getattr(attacker, "move", None), "slot", "")
    y_up = min(sy, ty) - 96.0
    y_dn = max(sy, ty) + 78.0

    if slot in ("lp", "f_lp", "air_lp", "throw"):
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.34, sy),
            (sx + dx_total * 0.34, min(sy, ty) - 68.0),
            (sx + dx_total * 0.72, min(sy, ty) - 68.0),
            (sx + dx_total * 0.72, ty),
            (tx, ty),
        ]
    elif slot in ("hv", "f_hv", "f_ult", "air_hv", "air_d_hv"):
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.22, sy),
            (sx + dx_total * 0.22, y_dn),
            (sx + dx_total * 0.56, y_dn),
            (sx + dx_total * 0.56, y_up),
            (sx + dx_total * 0.84, y_up),
            (sx + dx_total * 0.84, ty),
            (tx, ty),
        ]
    elif slot == "cr_hv":
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.28, sy),
            (sx + dx_total * 0.28, y_dn),
            (sx + dx_total * 0.66, y_dn),
            (sx + dx_total * 0.66, y_up),
            (sx + dx_total * 0.86, y_up),
            (sx + dx_total * 0.86, ty),
            (tx, ty),
        ]
    elif slot in ("cr_lp", "cr_ult"):
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.30, sy),
            (sx + dx_total * 0.30, max(sy, ty) + 72.0),
            (sx + dx_total * 0.72, max(sy, ty) + 72.0),
            (sx + dx_total * 0.72, ty),
            (tx, ty),
        ]
    elif slot in ("sk", "f_sk", "air_sk"):
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.28, sy),
            (sx + dx_total * 0.28, y_up),
            (sx + dx_total * 0.66, y_up),
            (sx + dx_total * 0.66, ty),
            (tx, ty),
        ]
    else:
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.26, sy),
            (sx + dx_total * 0.26, y_dn),
            (sx + dx_total * 0.60, y_dn),
            (sx + dx_total * 0.60, y_up),
            (sx + dx_total * 0.84, y_up),
            (sx + dx_total * 0.84, ty),
            (tx, ty),
        ]

    waypoints = [raw_wps[0]]
    for q_pt in raw_wps[1:]:
        p_pt = waypoints[-1]
        if abs(q_pt[0] - p_pt[0]) > 0.5 and abs(q_pt[1] - p_pt[1]) > 0.5:
            waypoints.append((q_pt[0], p_pt[1]))
        waypoints.append(q_pt)

    dedup_wps = [waypoints[0]]
    for q_pt in waypoints[1:]:
        if math.hypot(q_pt[0] - dedup_wps[-1][0], q_pt[1] - dedup_wps[-1][1]) > 0.4:
            dedup_wps.append(q_pt)

    m = attacker.move
    total_f = max(1, int(getattr(m, "total", 34)))
    f = max(0, int(getattr(attacker, "move_f", 0)))
    # Ida e volta um pouco mais lentas
    go_f = max(5, int(round(total_f * 0.52)))
    back_f = max(5, total_f - go_f)

    if f <= go_f:
        going_out = True
        prog = min(1.0, max(0.0, f / float(go_f)))
    else:
        going_out = False
        prog = min(1.0, max(0.0, (f - go_f) / float(back_f)))

    if len(dedup_wps) < 2:
        return dedup_wps, (tx, ty), going_out, prog

    seg_lens = [math.hypot(dedup_wps[i + 1][0] - dedup_wps[i][0], dedup_wps[i + 1][1] - dedup_wps[i][1]) for i in range(len(dedup_wps) - 1)]
    tot_len = sum(seg_lens) or 1.0
    dist_target = tot_len * (prog if going_out else (1.0 - prog))

    acc = 0.0
    cur_pos = dedup_wps[-1]
    pts_visible = [dedup_wps[0]]
    for idx_s, slen in enumerate(seg_lens):
        if acc + slen >= dist_target - 1e-6 or idx_s == len(seg_lens) - 1:
            frac = 0.0 if slen <= 1e-6 else max(0.0, min(1.0, (dist_target - acc) / slen))
            a_p = dedup_wps[idx_s]
            b_p = dedup_wps[idx_s + 1]
            cur_pos = (a_p[0] + (b_p[0] - a_p[0]) * frac, a_p[1] + (b_p[1] - a_p[1]) * frac)
            pts_visible.append(cur_pos)
            break
        acc += slen
        pts_visible.append(dedup_wps[idx_s + 1])

    return pts_visible, cur_pos, going_out, prog

    if opp is not None and getattr(opp, "state", "") != "ko":
        tx = opp.x - dir_sn * 14.0
        ty = GROUND_Y - opp.alt - opp.data.stand_h * 0.48
    else:
        tx = sx + dir_sn * 780.0
        ty = sy

    dx_total = tx - sx
    if abs(dx_total) < 120.0:
        dx_total = dir_sn * 120.0

    slot = getattr(getattr(attacker, "move", None), "slot", "")
    y_up = min(sy, ty) - 96.0
    y_dn = max(sy, ty) + 78.0

    if slot in ("lp", "f_lp", "air_lp", "throw"):
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.34, sy),
            (sx + dx_total * 0.34, min(sy, ty) - 68.0),
            (sx + dx_total * 0.72, min(sy, ty) - 68.0),
            (sx + dx_total * 0.72, ty),
            (tx, ty),
        ]
    elif slot in ("hv", "f_hv", "f_ult", "air_hv", "air_d_hv"):
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.22, sy),
            (sx + dx_total * 0.22, y_dn),
            (sx + dx_total * 0.56, y_dn),
            (sx + dx_total * 0.56, y_up),
            (sx + dx_total * 0.84, y_up),
            (sx + dx_total * 0.84, ty),
            (tx, ty),
        ]
    elif slot == "cr_hv":
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.28, sy),
            (sx + dx_total * 0.28, y_dn),
            (sx + dx_total * 0.66, y_dn),
            (sx + dx_total * 0.66, y_up),
            (sx + dx_total * 0.86, y_up),
            (sx + dx_total * 0.86, ty),
            (tx, ty),
        ]
    elif slot in ("cr_lp", "cr_ult"):
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.30, sy),
            (sx + dx_total * 0.30, max(sy, ty) + 72.0),
            (sx + dx_total * 0.72, max(sy, ty) + 72.0),
            (sx + dx_total * 0.72, ty),
            (tx, ty),
        ]
    elif slot in ("sk", "f_sk", "air_sk"):
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.28, sy),
            (sx + dx_total * 0.28, y_up),
            (sx + dx_total * 0.66, y_up),
            (sx + dx_total * 0.66, ty),
            (tx, ty),
        ]
    else:
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.26, sy),
            (sx + dx_total * 0.26, y_dn),
            (sx + dx_total * 0.60, y_dn),
            (sx + dx_total * 0.60, y_up),
            (sx + dx_total * 0.84, y_up),
            (sx + dx_total * 0.84, ty),
            (tx, ty),
        ]

    waypoints = [raw_wps[0]]
    for q_pt in raw_wps[1:]:
        p_pt = waypoints[-1]
        if abs(q_pt[0] - p_pt[0]) > 0.5 and abs(q_pt[1] - p_pt[1]) > 0.5:
            waypoints.append((q_pt[0], p_pt[1]))
        waypoints.append(q_pt)

    dedup_wps = [waypoints[0]]
    for q_pt in waypoints[1:]:
        if math.hypot(q_pt[0] - dedup_wps[-1][0], q_pt[1] - dedup_wps[-1][1]) > 0.4:
            dedup_wps.append(q_pt)

    m = attacker.move
    total_f = max(1, int(getattr(m, "total", 26)))
    f = max(0, int(getattr(attacker, "move_f", 0)))
    go_f = max(3, int(round(total_f * 0.48)))
    back_f = max(3, total_f - go_f)

    if f <= go_f:
        going_out = True
        prog = min(1.0, max(0.0, f / float(go_f)))
    else:
        going_out = False
        prog = min(1.0, max(0.0, (f - go_f) / float(back_f)))

    if len(dedup_wps) < 2:
        return dedup_wps, (tx, ty), going_out, prog

    seg_lens = [math.hypot(dedup_wps[i + 1][0] - dedup_wps[i][0], dedup_wps[i + 1][1] - dedup_wps[i][1]) for i in range(len(dedup_wps) - 1)]
    tot_len = sum(seg_lens) or 1.0
    dist_target = tot_len * (prog if going_out else (1.0 - prog))

    acc = 0.0
    cur_pos = dedup_wps[-1]
    pts_visible = [dedup_wps[0]]
    for idx_s, slen in enumerate(seg_lens):
        if acc + slen >= dist_target - 1e-6 or idx_s == len(seg_lens) - 1:
            frac = 0.0 if slen <= 1e-6 else max(0.0, min(1.0, (dist_target - acc) / slen))
            a_p = dedup_wps[idx_s]
            b_p = dedup_wps[idx_s + 1]
            cur_pos = (a_p[0] + (b_p[0] - a_p[0]) * frac, a_p[1] + (b_p[1] - a_p[1]) * frac)
            pts_visible.append(cur_pos)
            break
        acc += slen
        pts_visible.append(dedup_wps[idx_s + 1])

    return pts_visible, cur_pos, going_out, prog

    if opp is not None and getattr(opp, "state", "") != "ko":
        tx = opp.x - dir_sn * 14.0
        ty = GROUND_Y - opp.alt - opp.data.stand_h * 0.48
    else:
        tx = sx + dir_sn * 780.0
        ty = sy

    dx_total = tx - sx
    if abs(dx_total) < 120.0:
        dx_total = dir_sn * 120.0

    slot = getattr(getattr(attacker, "move", None), "slot", "")
    y_up = min(sy, ty) - 82.0
    y_dn = max(sy, ty) + 64.0

    if slot in ("lp", "f_lp", "air_lp", "throw"):
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.34, sy),
            (sx + dx_total * 0.34, min(sy, ty) - 54.0),
            (sx + dx_total * 0.72, min(sy, ty) - 54.0),
            (sx + dx_total * 0.72, ty),
            (tx, ty),
        ]
    elif slot in ("hv", "f_hv", "f_ult", "air_hv", "air_d_hv"):
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.22, sy),
            (sx + dx_total * 0.22, y_dn),
            (sx + dx_total * 0.56, y_dn),
            (sx + dx_total * 0.56, y_up),
            (sx + dx_total * 0.84, y_up),
            (sx + dx_total * 0.84, ty),
            (tx, ty),
        ]
    elif slot == "cr_hv":
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.28, sy),
            (sx + dx_total * 0.28, y_dn),
            (sx + dx_total * 0.66, y_dn),
            (sx + dx_total * 0.66, y_up),
            (sx + dx_total * 0.86, y_up),
            (sx + dx_total * 0.86, ty),
            (tx, ty),
        ]
    elif slot in ("cr_lp", "cr_ult"):
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.30, sy),
            (sx + dx_total * 0.30, max(sy, ty) + 56.0),
            (sx + dx_total * 0.72, max(sy, ty) + 56.0),
            (sx + dx_total * 0.72, ty),
            (tx, ty),
        ]
    elif slot in ("sk", "f_sk", "air_sk"):
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.28, sy),
            (sx + dx_total * 0.28, y_up),
            (sx + dx_total * 0.66, y_up),
            (sx + dx_total * 0.66, ty),
            (tx, ty),
        ]
    else:
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.26, sy),
            (sx + dx_total * 0.26, y_dn),
            (sx + dx_total * 0.60, y_dn),
            (sx + dx_total * 0.60, y_up),
            (sx + dx_total * 0.84, y_up),
            (sx + dx_total * 0.84, ty),
            (tx, ty),
        ]

    waypoints = [raw_wps[0]]
    for q_pt in raw_wps[1:]:
        p_pt = waypoints[-1]
        if abs(q_pt[0] - p_pt[0]) > 0.5 and abs(q_pt[1] - p_pt[1]) > 0.5:
            waypoints.append((q_pt[0], p_pt[1]))
        waypoints.append(q_pt)

    dedup_wps = [waypoints[0]]
    for q_pt in waypoints[1:]:
        if math.hypot(q_pt[0] - dedup_wps[-1][0], q_pt[1] - dedup_wps[-1][1]) > 0.4:
            dedup_wps.append(q_pt)

    m = attacker.move
    total_f = max(1, int(getattr(m, "total", 26)))
    f = max(0, int(getattr(attacker, "move_f", 0)))
    go_f = max(3, int(round(total_f * 0.48)))
    back_f = max(3, total_f - go_f)

    if f <= go_f:
        going_out = True
        prog = min(1.0, max(0.0, f / float(go_f)))
    else:
        going_out = False
        prog = min(1.0, max(0.0, (f - go_f) / float(back_f)))

    if len(dedup_wps) < 2:
        return dedup_wps, (tx, ty), going_out, prog

    seg_lens = [math.hypot(dedup_wps[i + 1][0] - dedup_wps[i][0], dedup_wps[i + 1][1] - dedup_wps[i][1]) for i in range(len(dedup_wps) - 1)]
    tot_len = sum(seg_lens) or 1.0
    dist_target = tot_len * (prog if going_out else (1.0 - prog))

    acc = 0.0
    cur_pos = dedup_wps[-1]
    pts_visible = [dedup_wps[0]]
    for idx_s, slen in enumerate(seg_lens):
        if acc + slen >= dist_target - 1e-6 or idx_s == len(seg_lens) - 1:
            frac = 0.0 if slen <= 1e-6 else max(0.0, min(1.0, (dist_target - acc) / slen))
            a_p = dedup_wps[idx_s]
            b_p = dedup_wps[idx_s + 1]
            cur_pos = (a_p[0] + (b_p[0] - a_p[0]) * frac, a_p[1] + (b_p[1] - a_p[1]) * frac)
            pts_visible.append(cur_pos)
            break
        acc += slen
        pts_visible.append(dedup_wps[idx_s + 1])

    return pts_visible, cur_pos, going_out, prog

    if opp is not None and getattr(opp, "state", "") != "ko":
        tx = opp.x - dir_sn * 14.0
        ty = GROUND_Y - opp.alt - opp.data.stand_h * 0.48
    else:
        tx = sx + dir_sn * 760.0
        ty = sy

    dx_total = tx - sx
    if abs(dx_total) < 110.0:
        dx_total = dir_sn * 110.0

    slot = getattr(getattr(attacker, "move", None), "slot", "")
    y_up = min(sy, ty) - 46.0
    y_dn = max(sy, ty) + 34.0

    if slot in ("lp", "f_lp", "air_lp", "throw"):
        # Direita -> Cima (90°) -> Direita (90°) -> Alvo
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.35, sy),
            (sx + dx_total * 0.35, min(sy, ty) - 18.0),
            (sx + dx_total * 0.72, min(sy, ty) - 18.0),
            (sx + dx_total * 0.72, ty),
            (tx, ty),
        ]
    elif slot in ("hv", "f_hv", "f_ult", "air_hv", "air_d_hv"):
        # Direita -> Baixo (90°) -> Direita (90°) -> Cima (90°) -> Direita (90°) -> Alvo
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.24, sy),
            (sx + dx_total * 0.24, y_dn),
            (sx + dx_total * 0.56, y_dn),
            (sx + dx_total * 0.56, y_up),
            (sx + dx_total * 0.82, y_up),
            (sx + dx_total * 0.82, ty),
            (tx, ty),
        ]
    elif slot == "cr_hv":
        # Direita -> Baixo (90°) -> Cima (90°) -> Direita (90°) -> Alvo
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.30, sy),
            (sx + dx_total * 0.30, y_dn),
            (sx + dx_total * 0.65, y_dn),
            (sx + dx_total * 0.65, y_up),
            (sx + dx_total * 0.85, y_up),
            (sx + dx_total * 0.85, ty),
            (tx, ty),
        ]
    elif slot in ("cr_lp", "cr_ult"):
        # Rasteiro / curva para baixo em 90° -> avança -> sobe em 90° -> Alvo
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.30, sy),
            (sx + dx_total * 0.30, max(sy, ty) + 22.0),
            (sx + dx_total * 0.72, max(sy, ty) + 22.0),
            (sx + dx_total * 0.72, ty),
            (tx, ty),
        ]
    elif slot in ("sk", "f_sk", "air_sk"):
        # Perseguição em desvios de 90° corrigindo direção para o alvo
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.30, sy),
            (sx + dx_total * 0.30, y_up),
            (sx + dx_total * 0.66, y_up),
            (sx + dx_total * 0.66, ty),
            (tx, ty),
        ]
    else:
        # Rajadas, barragens e golpes aéreos em desvios de 90°
        raw_wps = [
            (sx, sy),
            (sx + dx_total * 0.28, sy),
            (sx + dx_total * 0.28, y_dn),
            (sx + dx_total * 0.62, y_dn),
            (sx + dx_total * 0.62, y_up),
            (sx + dx_total * 0.84, y_up),
            (sx + dx_total * 0.84, ty),
            (tx, ty),
        ]

    # Garante segmentos estritamente ortogonais (90 graus) sem diagonais nem teleporte
    waypoints = [raw_wps[0]]
    for q_pt in raw_wps[1:]:
        p_pt = waypoints[-1]
        if abs(q_pt[0] - p_pt[0]) > 0.5 and abs(q_pt[1] - p_pt[1]) > 0.5:
            waypoints.append((q_pt[0], p_pt[1]))
        waypoints.append(q_pt)

    dedup_wps = [waypoints[0]]
    for q_pt in waypoints[1:]:
        if math.hypot(q_pt[0] - dedup_wps[-1][0], q_pt[1] - dedup_wps[-1][1]) > 0.4:
            dedup_wps.append(q_pt)

    m = attacker.move
    total_f = max(1, int(getattr(m, "total", 26)))
    f = max(0, int(getattr(attacker, "move_f", 0)))
    go_f = max(3, int(round(total_f * 0.45)))
    back_f = max(3, total_f - go_f)

    if f <= go_f:
        going_out = True
        prog = min(1.0, max(0.0, f / float(go_f)))
    else:
        going_out = False
        prog = min(1.0, max(0.0, (f - go_f) / float(back_f)))

    if len(dedup_wps) < 2:
        return dedup_wps, (tx, ty), going_out, prog

    seg_lens = [math.hypot(dedup_wps[i + 1][0] - dedup_wps[i][0], dedup_wps[i + 1][1] - dedup_wps[i][1]) for i in range(len(dedup_wps) - 1)]
    tot_len = sum(seg_lens) or 1.0
    dist_target = tot_len * (prog if going_out else (1.0 - prog))

    acc = 0.0
    cur_pos = dedup_wps[-1]
    pts_visible = [dedup_wps[0]]
    for idx_s, slen in enumerate(seg_lens):
        if acc + slen >= dist_target - 1e-6 or idx_s == len(seg_lens) - 1:
            frac = 0.0 if slen <= 1e-6 else max(0.0, min(1.0, (dist_target - acc) / slen))
            a_p = dedup_wps[idx_s]
            b_p = dedup_wps[idx_s + 1]
            cur_pos = (a_p[0] + (b_p[0] - a_p[0]) * frac, a_p[1] + (b_p[1] - a_p[1]) * frac)
            pts_visible.append(cur_pos)
            break
        acc += slen
        pts_visible.append(dedup_wps[idx_s + 1])

    return pts_visible, cur_pos, going_out, prog

    if opp is not None and getattr(opp, "state", "") != "ko":
        tx = opp.x - dir_sn * 14.0
        ty = GROUND_Y - opp.alt - opp.data.stand_h * 0.48
    else:
        tx = sx + dir_sn * 720.0
        ty = sy

    dx_total = tx - sx
    if abs(dx_total) < 100.0:
        dx_total = dir_sn * 100.0

    slot = getattr(getattr(attacker, "move", None), "slot", "")
    y_hi = min(sy, ty) - 62.0
    y_lo = max(sy, ty) + 28.0

    if slot in ("hv", "f_hv", "air_hv", "air_d_hv"):
        waypoints = [
            (sx, sy),
            (sx + dx_total * 0.45, sy),
            (sx + dx_total * 0.45, y_hi),
            (sx + dx_total * 0.80, y_hi),
            (sx + dx_total, ty),
        ]
    elif slot in ("sp", "f_sp", "cr_sp", "air_sp"):
        waypoints = [
            (sx, sy),
            (sx, y_lo),
            (sx + dx_total * 0.55, y_lo),
            (sx + dx_total * 0.55, y_hi),
            (sx + dx_total, ty),
        ]
    else:
        waypoints = [
            (sx, sy),
            (sx, y_hi),
            (sx + dx_total * 0.45, y_hi),
            (sx + dx_total * 0.45, y_lo),
            (sx + dx_total * 0.80, y_lo),
            (sx + dx_total, ty),
        ]

    m = attacker.move
    total_f = max(1, int(getattr(m, "total", 26)))
    f = max(0, int(getattr(attacker, "move_f", 0)))
    go_f = max(3, int(round(total_f * 0.45)))
    back_f = max(3, total_f - go_f)

    if f <= go_f:
        going_out = True
        prog = min(1.0, f / float(go_f))
    else:
        going_out = False
        prog = max(0.0, 1.0 - ((f - go_f) / float(back_f)))

    n_segs = len(waypoints) - 1
    scaled = prog * n_segs
    seg_idx = min(n_segs - 1, max(0, int(scaled)))
    seg_t = scaled - seg_idx

    p0 = waypoints[seg_idx]
    p1 = waypoints[seg_idx + 1]
    fx = p0[0] + (p1[0] - p0[0]) * seg_t
    fy = p0[1] + (p1[1] - p0[1]) * seg_t

    pts = [waypoints[i] for i in range(seg_idx + 1)]
    pts.append((fx, fy))
    return pts, (fx, fy), going_out, prog


def phase_u(move, f):
    """Progresso da animação em 'espaço de fases': 0-1/3 startup, 1/3-2/3 ativo, 2/3-1 recovery."""
    if f < move.startup:
        return (f / max(1, move.startup)) / 3.0
    if f < move.startup + move.active:
        return 1 / 3.0 + ((f - move.startup) / max(1, move.active)) / 3.0
    return 2 / 3.0 + min(1.0, (f - move.startup - move.active) / max(1, move.recovery)) / 3.0


class Fighter:
    def __init__(self, data, side):
        self.data = data
        self.side = side
        self.energy = MAX_ENERGY if data.id in TAIJUTSU_ONLY else START_ENERGY
        self.stats = {"hits": 0, "blocked": 0, "damage": 0, "max_combo": 0, "throws": 0}
        self.reset_round(0, 1 if side == 0 else -1)

    # ------------------------------------------------------------------ setup
    def activate_vasto_lorde(self, match):
        from characters.ichigo import build_vasto_lorde_moveset
        if self._base_ichigo_moves is None:
            self._base_ichigo_moves = dict(self.data.moves)
            self._base_ichigo_poses = dict(self.data.poses)
            self._base_ichigo_rig = dict(self.data.rig)
        vl_moves, vl_poses, vl_rig = build_vasto_lorde_moveset()
        self.vl_active = True
        self.data.moves = vl_moves
        self.data.poses = vl_poses
        self.data.rig.pop("ichigo_rework", None)
        self.data.rig.update(vl_rig)
        install_normal_combos(self.data)
        from combo_flow import finish as finish_combo_flow
        finish_combo_flow(self.data)
        self.data.walk_speed = 192
        self.data.back_speed = 158
        self.data.dash_speed = 520
        self.data.jump_velocity = 530
        self.health = self.data.max_health
        self.stun = 0
        self.hitstop = 0
        self.vx = 0.0
        self.vy = 0.0
        self.push = 0.0
        self.move = None
        self.move_t = 0
        self.buffer.clear()
        self.state = S_GROUND
        self.invuln = 42
        self.trail = max(self.trail, 36)
        match.events.append({
            "type": "vl_revive_burst",
            "x": self.x,
            "y": GROUND_Y - self.alt - 48.0,
            "dir": self.facing,
        })

    def deactivate_vasto_lorde(self):
        if getattr(self, "vl_active", False):
            self.vl_active = False
            if self._base_ichigo_moves is not None:
                self.data.moves = dict(self._base_ichigo_moves)
            if self._base_ichigo_poses is not None:
                self.data.poses = dict(self._base_ichigo_poses)
            if getattr(self, "_base_ichigo_rig", None) is not None:
                self.data.rig = dict(self._base_ichigo_rig)
            self.data.walk_speed = 170
            self.data.back_speed = 140
            self.data.dash_speed = 480
            self.data.jump_velocity = 490

    def reset_round(self, x, facing):
        if self.data.id == "zeus" and self.data.rig.get("zeus_form"):
            from characters import load_character
            self.data=load_character("zeus")
        self.zeus_transform_t=0
        if self.data.rig.get("luffy_pts") and self.data.rig.get("pts_form"):
            from characters import load_character
            self.data=load_character(self.data.id)
        self.pts_transform_t=0
        if self.data.id == "deku" and self.data.rig.get("deku_form"):
            from characters import load_character
            self.data=load_character("deku")
        self.deku_transform_t=0
        if self.data.id == "kaneki" and self.data.rig.get("kaneki_form",0):
            from characters import load_character
            self.data=load_character("kaneki")
        self.kaneki_transform_t=0
        if self.data.id == "naruto_six_paths" and self.data.rig.get("six_form"):
            from characters import load_character
            self.data=load_character("naruto_six_paths")
        self.six_transform_t=0
        self.kira_ticks=0;self.kira_source=None;self.kira_started=-1;self.ban_heal_ticks=0
        if self.data.id == "escanor" and self.data.rig.get("escanor_form",0):
            from characters import load_character
            self.data = load_character("escanor")
        self.escanor_transform_t=0
        self.escanor_one_ticks=0
        if self.data.id == "meliodas" and self.data.rig.get("meliodas_form",0):
            from characters import load_character
            self.data = load_character("meliodas")
        self.meliodas_transform_t=0
        if self.data.id == "eren" and self.data.rig.get("eren_form",0):
            from characters import load_character
            self.data = load_character("eren")
        self.eren_transform_t = 0
        self.eren_target = 0
        self.eren_source = 0
        from eren_rumbling import reset as reset_rumbling
        reset_rumbling(self)
        if self.data.id == "hitsugaya" and self.data.rig.get("hitsugaya_stage",0):
            from characters import load_character
            self.data = load_character("hitsugaya")
        self.hakai_erased = False
        self.hitsugaya_transform_t = 0
        self.hitsugaya_transform_to = 0
        if self.data.id in ("muzan","giorno") and self.data.rig.get(self.data.id+"_form",0):
            from characters import load_character
            self.data = load_character(self.data.id)
        self.x, self.alt, self.vx, self.vy, self.push = float(x), 0.0, 0.0, 0.0, 0.0
        self.facing = facing
        self.hakai_erased = False
        self.health = self.data.max_health
        self.hidan_heal_fraction = 0.0
        self.state, self.state_t = S_INTRO, 0
        self.crouching = False
        self.ki_charging = False
        self.ki_next_gain_tick = 0
        self.guard_lock = 0
        self.hitstop = 0
        self.lag = 0
        self.move, self.move_t, self.move_f = None, 0, -1
        self.contact = self.hit_done = False
        if self.data.id in ("zenitsu", "kaigaku"):
            self.zen_sweep = None
            self.zen_pulse = None
        self.crit_hit_active = False
        self.polnareff_counter_ready = False
        self.pucci_counter_ready = False
        self.pucci_counter_ready = False
        self.pucci_disc_cd = 0
        self.pucci_weaken_timer = 0
        self.pucci_disc_landed_type = ""
        self.mih_evolved = False
        self.sage_petrified_timer = 0
        self.vl_active = False
        self.vl_revive_checked = False
        self.subaru_revive_checked = False
        self.subaru_revive_flash = 0
        self._base_ichigo_moves = None
        self._base_ichigo_poses = None
        self.vl_instinct_timer = 0
        self.uryu_blut_timer = 0
        self.uryu_vollstandig_timer = 0
        self.bm_target_dx = 95.0
        self.bm_target_dy = 0.0
        self.bm_limb_stopped = False
        self.sn_target_dx = 120.0
        self.lf_target_dx = 220.0
        self.sn_target_dy = 0.0
        self.sn_limb_stopped = False
        self.mih_ascend_ticks = 0
        self.mih_accel_timer = 0
        self.mih_slow_opp_timer = 0
        self._mih_moves = None
        self._mih_poses = None
        if getattr(getattr(self, 'data', None), 'id', '') == 'polnareff' and self.alt > 0 and self.state != S_KO:
            self.vy = min(self.vy, -40.0)
        self.unlimited_void_timer = 0
        self.tsukuyomi_timer = 0
        self.tsukuyomi_crucified = False
        self.time_stop_timer = 0
        self.god_paralyze_timer = 0
        self.last_hit_f = -999
        self.chain_used = {}
        self.air_actions = 1
        self.stun = 0
        self.block_crouch = False
        self.dead = False
        self.combo_hits = self.combo_damage = 0
        self.combo_by = None
        self.juggle = 0
        self.buffer = []
        self.t = 0
        self.last_tap = {"fwd": -99, "back": -99}
        self.dash_req = None
        self.fwd = self.back = self.down = self.up = False
        self.holding_back = False
        self.grabbed_by = self.grabbing = None
        self.uraraka_gravity = None
        self.uraraka_fall = self.uraraka_landing = 0
        self.throw_pending = False
        self.sasuke_counter_triggered = False
        self.megumi_counter_triggered = False
        self.walk_phase = 0.0
        self.trail = 0
        self.chibaku_trapped = False
        self.crit_hit_active = False
        self.deku_style = "ofa"
        self.deku_hold_ticks = {b: 0 for b in ("lp", "lk", "hv", "sp", "sk", "ult")}
        self.deku_charge_pct = 0.0
        self.deku_holding_btn = None
        self.deku_release_btn = None
        self.deku_hitkill_ready = False
        self.deku_charging_punch = False
        self.deku_100_afterglow_ticks = 0
        self.active_smash_was_100 = False
        self.mui_dodge_ready = True
        self.mui_counter_ready = False
        self.mui_counter_timer = 0
        self.mui_perfect_timer = 0
        self.mui_dodge_invuln = 0
        self.mui_dodge_mode = "pendulum"
        self.mui_blue_trail_timer = 0
        self.aizen_illusion_pos = None
        self.aizen_hypnosis_active = 0
        self.aizen_decoy_ready = False

        self.sukuna_domain_gauge = 0.0
        self.broly_fury_gauge = 0.0
        self.broly_fury_active = False
        self.sukuna_dominant_timer = 0
        self.sukuna_domain_bg_timer = 0
        self.kaioken_blue_active = False
        self.luffy_kenbunshoku_timer = 0
        self.luffy_kenbunshoku_dodged = False
        self.sn_grapple_target = None
        self.sn_path_seed = (getattr(self, 'sn_path_seed', 1) * 1103515245 + 12345 + self.t) & 0x7FFFFFFF
        self.ulquiorra_segunda_etapa = False
        self.polnareff_armor_off_timer = 0
        self.polnareff_counter_ready = False
        self.kyoka_revive_charges = 1 if getattr(getattr(self, 'data', None), 'id', '') == 'aizen' else 0
        self.deku_100_afterglow_ticks = 0
        self.active_smash_was_100 = False

    # ------------------------------------------------------------ geometry
    def local_box(self, fx, top, w, h):
        x0 = self.x + fx if self.facing > 0 else self.x - fx - w
        return Box(x0, GROUND_Y - self.alt - top, w, h)

    def pushbox(self):
        d = self.data
        if d.id=="eren" and d.rig.get("eren_form")==2:
            return self.hurtboxes()[0]
        h = d.air_h if self.alt > 0 else (d.crouch_h if self.crouching else d.stand_h)
        return Box(self.x - d.pushbox_w / 2, GROUND_Y - self.alt - h, d.pushbox_w, h)

    def hurtboxes(self):
        d, w = self.data, self.data.pushbox_w
        feet = GROUND_Y - self.alt
        if d.id=="eren" and d.rig.get("eren_form")==2:
            # Only the frontal head receives damage; hair and frame are scenery.
            return [Box(self.x-23, feet-207, 46, 52)]
        if self.state in (S_KNOCKDOWN, S_KO):
            boxes = [Box(self.x - 38, feet - 22, 76, 22)]
        elif self.alt > 0 or self.state == S_AIRHIT:
            boxes = [Box(self.x - w / 2, feet - d.air_h, w, d.air_h)]
        elif self.crouching:
            boxes = [Box(self.x - w / 2, feet - d.crouch_h, w, d.crouch_h)]
        else:
            h = d.stand_h
            boxes = [Box(self.x - w / 2, feet - h, w, h * 0.55),
                     Box(self.x - w / 2, feet - h * 0.45, w, h * 0.45)]
        if self.state == S_ATTACK and self.move:
            for hb in self.move.hurt:
                boxes.append(self.local_box(*hb))
        return boxes


    @staticmethod
    def _luffy_air_sk_ult_barrage_fists(attacker, opp=None):
        m = getattr(attacker, "move", None)
        st = max(1.0, float(getattr(m, "startup", 6)))
        ac = max(1.0, float(getattr(m, "active", 36)))
        rc = max(1.0, float(getattr(m, "recovery", 16)))
        mf = float(getattr(attacker, "move_f", 0))
        if mf < st:
            ext_lf = mf / st
        elif mf <= st + ac:
            ext_lf = 1.0
        else:
            ext_lf = max(0.0, 1.0 - ((mf - (st + ac)) / rc))
        sh_wx = float(attacker.x) + float(attacker.facing or 1) * 4.0
        sh_wy = float(GROUND_Y) - float(attacker.alt) - 45.0
        if opp is not None:
            dx_span = (float(opp.x) - sh_wx) * max(0.38, ext_lf)
            dy_span = ((float(GROUND_Y) - float(opp.alt) - float(getattr(opp.data, "stand_h", 72)) * 0.48) - sh_wy) * max(0.38, ext_lf)
        else:
            dx_span = float(getattr(attacker, "lf_target_dx", 240.0)) * float(attacker.facing or 1) * max(0.38, ext_lf)
            dy_span = float(getattr(attacker, "lf_target_dy", 90.0)) * max(0.38, ext_lf)
        phase_b = mf * 0.85
        fists = []
        for idx_bar in range(7):
            t_bar = (phase_b + idx_bar * 0.43) % 1.0
            ext_frac = 0.38 + 0.62 * math.sin(t_bar * math.pi)
            y_jitter = (-16.0 + idx_bar * 5.2) + math.sin(phase_b * 3.1 + idx_bar * 1.7) * 5.5
            ex_bar = sh_wx + dx_span * ext_frac
            ey_bar = sh_wy + dy_span * ext_frac + y_jitter
            ball_rad = 34.0 + (idx_bar % 3) * 4.0
            fists.append((ex_bar, ey_bar, ext_frac, ball_rad))
        return fists

    @staticmethod
    def _luffy_air_sk_barrage_fists(attacker, opp=None):
        m = getattr(attacker, "move", None)
        st = max(1.0, float(getattr(m, "startup", 5)))
        ac = max(1.0, float(getattr(m, "active", 28)))
        rc = max(1.0, float(getattr(m, "recovery", 13)))
        mf = float(getattr(attacker, "move_f", 0))
        if mf < st:
            ext_lf = mf / st
        elif mf <= st + ac:
            ext_lf = 1.0
        else:
            ext_lf = max(0.0, 1.0 - ((mf - (st + ac)) / rc))
        sh_wx = float(attacker.x) + float(attacker.facing or 1) * 4.0
        sh_wy = float(GROUND_Y) - float(attacker.alt) - 45.0
        if opp is not None:
            dx_span = (float(opp.x) - sh_wx) * max(0.35, ext_lf)
            dy_span = ((float(GROUND_Y) - float(opp.alt) - float(getattr(opp.data, "stand_h", 72)) * 0.48) - sh_wy) * max(0.35, ext_lf)
        else:
            tdx = float(getattr(attacker, "lf_target_dx", 240.0)) * float(attacker.facing or 1) * max(0.35, ext_lf)
            tdy = float(getattr(attacker, "lf_target_dy", 90.0)) * max(0.35, ext_lf)
            dx_span = tdx
            dy_span = tdy
        phase_b = mf * 0.85
        fists = []
        for idx_bar in range(7):
            t_bar = (phase_b + idx_bar * 0.43) % 1.0
            ext_frac = 0.38 + 0.62 * math.sin(t_bar * math.pi)
            y_jitter = (-13.0 + idx_bar * 4.3) + math.sin(phase_b * 3.1 + idx_bar * 1.7) * 4.5
            ex_bar = sh_wx + dx_span * ext_frac
            ey_bar = sh_wy + dy_span * ext_frac + y_jitter
            fists.append((ex_bar, ey_bar, ext_frac))
        return fists

    @staticmethod
    def _luffy_air_ult_fist_world_pos(attacker, opp=None):
        m = getattr(attacker, "move", None)
        st = max(1.0, float(getattr(m, "startup", 10)))
        ac = max(1.0, float(getattr(m, "active", 60)))
        sh_wx = float(attacker.x)
        sh_wy = float(GROUND_Y) - float(attacker.alt) - 45.0
        if opp is not None:
            tg_wx = float(opp.x)
            tg_wy = float(GROUND_Y) - float(opp.alt) - float(getattr(opp.data, "stand_h", 72)) * 0.48
        else:
            dy_au = float(getattr(attacker, "lf_target_dy", 90.0))
            dx_au = float(getattr(attacker, "lf_target_dx", 240.0)) * float(attacker.facing or 1)
            tg_wx = sh_wx + dx_au
            tg_wy = sh_wy + dy_au
        if float(getattr(attacker, "move_f", 0)) < st:
            prog = 0.0
        else:
            prog = min(1.0, max(0.0, (float(getattr(attacker, "move_f", 0)) - st) / ac))
        fist_wx = sh_wx + (tg_wx - sh_wx) * prog
        fist_wy = sh_wy + (tg_wy - sh_wy) * prog
        return fist_wx, fist_wy, prog

    def active_hitbox(self):
        m = self.move
        if self.state != S_ATTACK or m is None or m.hitbox is None:
            return None
        f = self.move_f
        if not (m.startup <= f < m.startup + m.active):
            return None
        if self.data.id == 'jonathan':
            from characters.jonathan import barrage_pause
            if barrage_pause(m.slot, f - m.startup):
                return None
        if self.hit_done and (m.rehit <= 0 or f - self.last_hit_f < m.rehit):
            return None
        if self.data.id in ("zenitsu", "kaigaku"):
            from characters.zenitsu import dash_spec
            if dash_spec(m.slot):
                sweep=getattr(self,'zen_sweep',None)
                if not sweep or sweep[0]!=f: return None
                _,left,right=sweep
                return Box(left,GROUND_Y-self.alt-96,right-left,95)
        if self.data.id=='inosuke':
            from characters.inosuke import dash_spec
            if dash_spec(m.slot):
                sweep=getattr(self,'ino_sweep',None)
                if not sweep or sweep[0]!=f: return None
                _,left,right=sweep
                return Box(left,GROUND_Y-self.alt-94,right-left,92)
        if self.data.rig.get("luffy_base_rework"):
            return self.local_box(*m.hitbox)
        if normal_chain(m.slot):
            return self.local_box(*m.hitbox)
        if getattr(self.data, "id", "") == "luffy_gear4" and getattr(m, "slot", "") != "cr_sk":
            hx, hy, hw, hh = m.hitbox
            tdx = max(float(hw), float(getattr(self, "bm_target_dx", hw)))
            tdy = float(getattr(self, "bm_target_dy", 0.0))
            return self.local_box(hx, hy + tdy * 0.5, tdx, max(float(hh), abs(tdy) + float(hh)))
        if getattr(self.data, "id", "") == "luffy_snakeman" and getattr(m, "slot", "") == "air_sk_ult":
            return Box(float(self.x) - 1200.0, float(GROUND_Y) - 360.0, 2400.0, 420.0)
        if getattr(self.data, "id", "") == "luffy" and getattr(m, "slot", "") in ("air_ult", "air_sp_ult"):
            fwx, fwy, _ = self._luffy_air_ult_fist_world_pos(self, None)
            rad_hb = 108.0
            return Box(fwx - rad_hb, fwy - rad_hb, rad_hb * 2.0, rad_hb * 2.0)
        if getattr(self.data, "id", "") == "luffy" and getattr(m, "slot", "") == "air_sk":
            fists = self._luffy_air_sk_barrage_fists(self, None)
            furthest = max(fists, key=lambda item: item[2])
            return Box(furthest[0] - 26.0, furthest[1] - 26.0, 52.0, 52.0)
        if getattr(self.data, "id", "") == "luffy" and getattr(m, "slot", "") == "air_sk_ult":
            fists = self._luffy_air_sk_ult_barrage_fists(self, None)
            furthest = max(fists, key=lambda item: item[2])
            r_b = furthest[3]
            return Box(furthest[0] - r_b, furthest[1] - r_b, r_b * 2.0, r_b * 2.0)
        if getattr(self.data, "id", "") == "luffy_snakeman" and getattr(m, "slot", "") not in ("cr_sk", "sp_ult", "air_sp_ult", "air_sk_ult"):
            if getattr(m, "slot", "") in ("lp", "f_lp", "cr_lp", "air_lp", "lk", "f_lk", "cr_lk", "air_lk"):
                hx, hy, hw, hh = m.hitbox
                opp_ref = getattr(self, "opp", None)
                if opp_ref is not None and getattr(opp_ref, "state", "") != "ko":
                    tdx_jk = max(float(hw), min(1280.0, abs(float(opp_ref.x) - float(self.x)) + 28.0))
                else:
                    tdx_jk = max(float(hw), float(getattr(self, "sn_target_dx", 220.0)))
                return self.local_box(hx, hy, tdx_jk, hh)
            if getattr(m, "slot", "") in ("sk", "f_sk"):
                opp_ref = getattr(self, "opp", None)
                if opp_ref is not None and getattr(opp_ref, "state", "") != "ko":
                    dist_inf = max(140.0, abs(float(opp_ref.x) - float(self.x)) + 90.0)
                else:
                    dist_inf = 1400.0
                hx, hy, _, hh = m.hitbox
                return self.local_box(hx, hy, dist_inf, hh)
            _, (fwx_h, fwy_h), going_out_h, prog_h = snakeman_defined_path_arm_state(self, None)
            if going_out_h and prog_h >= 0.85:
                return Box(fwx_h - 18.0, fwy_h - 18.0, 36.0, 36.0)
            return None
        return self.local_box(*m.hitbox)

    @property
    def invulnerable(self):
        s = self.state
        if s in (S_KNOCKDOWN, S_KO, S_THROWN, S_WIN, S_INTRO, "hitsugaya_transform", "eren_transform", "meliodas_transform", "escanor_transform", "six_transform", "kaneki_transform", "deku_transform", "zeus_transform", "pts_transform"):
            return True
        if s == S_GETUP and self.state_t <= GETUP_INVULN:
            return True
        if s == S_BACKDASH and self.state_t <= self.data.backdash_invuln:
            return True
        if s == S_AIRHIT and self.juggle >= JUGGLE_LIMIT:
            return True
        if s == S_ATTACK and self.move and getattr(self.move, "ippo_pendulum", False):
            return True
        from characters.god_duo import DODGE
        if self.data.id in DODGE and getattr(self, "mui_dodge_invuln", 0) > 0:
            return True
        if s == S_ATTACK and self.move and self.move.invuln:
            a, b = self.move.invuln
            return a <= self.move_f <= b
        return False

    # --------------------------------------------------------------- input
    def _read_input(self, ctrl):
        if ctrl.charge:
            from inputs import Controls
            ctrl = Controls(left=ctrl.left, right=ctrl.right, up=ctrl.up, down=ctrl.down, guard=ctrl.guard, dash=ctrl.dash, charge=True)
            self.buffer.clear()
            if (self.data.id == 'deku' and not self.data.rig.get('deku_new_sprite')):
                self.deku_hold_ticks = {b:0 for b in PRIORITY}
                self.deku_holding_btn = None
                self.deku_release_btn = None
        self.ctrl = ctrl
        for b in ctrl.pressed:
            self.buffer.append((self.t, b))
        # A tap during a long authored J/K stage waits for its cancel window.
        # Only one queued input is consumed per stage; holding does not auto-repeat.
        combo_window = max(22, self.move.startup + self.move.active + self.move.hitstop + 4) if self.move and normal_chain(self.move.slot) else INPUT_BUFFER
        self.buffer = [e for e in self.buffer if self.t - e[0] <= (combo_window if e[1] in ("lp", "lk") else INPUT_BUFFER)]
        right, left = ctrl.right, ctrl.left
        self.fwd = right if self.facing > 0 else left
        self.back = left if self.facing > 0 else right
        self.down, self.up = ctrl.down, ctrl.up
        self.holding_back = (self.back and not self.fwd) or (getattr(ctrl, "guard", False) and not self.fwd)
        if getattr(ctrl, "dash", False):
            self.dash_req = ("back" if self.back and not self.fwd else "fwd", self.t)
        for d in ctrl.taps:
            if d in ("left", "right"):
                key = "fwd" if (d == "right") == (self.facing > 0) else "back"
                if self.t - self.last_tap[key] <= DOUBLE_TAP:
                    self.dash_req = (key, self.t)
                    self.last_tap[key] = -99
                else:
                    self.last_tap[key] = self.t
                    self.last_tap["back" if key == "fwd" else "fwd"] = -99
        self.deku_release_btn = None
        if (getattr(self.data, "id", "") == "deku" and not self.data.rig.get("deku_new_sprite")):
            held_set = set(getattr(ctrl, "held", ()))
            # Considera também botões recém-apertados neste tick como segurados
            for b_p in getattr(ctrl, "pressed", ()):
                held_set.add(b_p)
            active_held = None
            for b in ("ult", "sk", "sp", "hv", "lk", "lp"):
                if b in held_set:
                    active_held = b
                    break
            for b in ("lp", "lk", "hv", "sp", "sk", "ult"):
                cap_ticks = 220 if b != "lk" else 160
                if b in held_set:
                    self.deku_hold_ticks[b] = min(cap_ticks, self.deku_hold_ticks.get(b, 0) + 1)
                else:
                    prev_ticks = self.deku_hold_ticks.get(b, 0)
                    min_rel = 20 if b == "lk" else 60
                    if prev_ticks >= min_rel:
                        self.deku_release_btn = b
                    self.deku_hold_ticks[b] = 0
            if active_held is not None:
                self.deku_holding_btn = active_held
                ht = self.deku_hold_ticks.get(active_held, 0)
                if active_held == "lk":
                    if ht >= 20:
                        self.deku_charging_punch = True
                        if ht < 60:
                            self.deku_charge_pct = ((ht - 20) / 40.0) * 100.0
                        else:
                            prog = min(1.0, (ht - 60) / 45.0)
                            self.deku_charge_pct = 100.0 + prog * 999900.0
                        self.deku_hitkill_ready = (ht >= 100)
                    else:
                        self.deku_charging_punch = False
                        self.deku_charge_pct = 0.0
                        self.deku_hitkill_ready = False
                elif ht >= 60:
                    self.deku_charging_punch = True
                    self.deku_charge_pct = min(100.0, ((ht - 60) / 90.0) * 100.0)
                    self.deku_hitkill_ready = (ht >= 195)
                else:
                    self.deku_charging_punch = False
                    self.deku_charge_pct = 0.0
                    self.deku_hitkill_ready = False
            else:
                self.deku_charging_punch = False
                if self.deku_release_btn is None:
                    self.deku_holding_btn = None
                    self.deku_charge_pct = 0.0
                    self.deku_hitkill_ready = False

    def _buffered(self):
        return {b for _, b in self.buffer}

    def _consume(self, *btns):
        self.buffer = [e for e in self.buffer if e[1] not in btns]

    def _pick_button(self, allowed=None):
        btns = self._buffered()
        if allowed is None:
            ts = {}
            for t, b in self.buffer:
                ts[b] = t
            # O + L juntos: Supremo Combinado (ex: Teleporte + Super Kamehameha / Domain Expansion: Unlimited Void)
            if "sk" in btns and "ult" in btns and abs(ts["sk"] - ts["ult"]) <= 12:
                return "sk_ult"
            # I + L juntos: Supremo Especial Combinado (ex: Hollow Purple 200%)
            if "sp" in btns and "ult" in btns and abs(ts["sp"] - ts["ult"]) <= 12:
                return "sp_ult"
            # L + U juntos: Supremo Forte Combinado (ex: Hadō #99 do Aizen (TYBW))
            if "hv" in btns and "ult" in btns and abs(ts["hv"] - ts["ult"]) <= 12:
                if (self.alt > 0 or self.state == S_JUMP) and "air_hv_ult" in self.data.moves:
                    return "air_hv_ult"
                if "hv_ult" in self.data.moves:
                    return "hv_ult"
            # J + K juntos: Arremesso
            if "lp" in btns and "lk" in btns and abs(ts["lp"] - ts["lk"]) <= 3:
                return "throw"
        if allowed is not None:
            btns = {b for b in btns if b in allowed}
        if not btns:
            return None
        return max(btns, key=lambda b: PRIORITY[b])

    def _resolve_move(self, btn):
        moves = self.data.moves
        if btn == "throw":
            if self.alt != 0:
                return None
            if (getattr(self.data, "id", "") == "deku" and not self.data.rig.get("deku_new_sprite")) and getattr(self, "deku_style", "ofa") == "shoot":
                return moves.get("throw_shoot") or moves.get("throw")
            return moves.get("throw")
        if btn in ("lp", "lk") and self.alt == 0 and self.state != S_JUMP and not (self.down or self.fwd or self.up or getattr(self, "_normal_charge_release", False)):
            current = normal_chain(self.move.slot) if self.state == S_ATTACK and self.move else None
            slot = normal_slot(btn, current)
            if current and slot is None:
                return None
            if slot in moves:
                return moves[slot]
        is_deku = (getattr(self.data, "id", "") == "deku" and not self.data.rig.get("deku_new_sprite"))
        style = getattr(self, "deku_style", "ofa") if is_deku else None
        eff_btn = btn
        if is_deku:
            if style == "shoot" and btn == "lp":
                eff_btn = "lk"
        if self.alt > 0 or self.state == S_JUMP:
            if eff_btn == "hv_ult":
                slot = "air_hv_ult" if "air_hv_ult" in moves else "hv_ult"
            elif eff_btn in ("sk_ult", "sp_ult"):
                slot = "air_" + eff_btn
            elif self.down:
                slot = "air_d_" + eff_btn if ("air_d_" + eff_btn) in moves else "air_" + eff_btn
            else:
                slot = "air_" + eff_btn
        elif eff_btn in ("sk_ult", "sp_ult", "hv_ult"):
            slot = eff_btn if eff_btn in moves else "ult"
        elif self.down:
            if eff_btn == "hv" and "cr_hv" in moves:
                slot = "cr_hv"
            else:
                slot = "cr_" + eff_btn if ("cr_" + eff_btn) in moves else eff_btn
        elif self.fwd:
            slot = "f_" + eff_btn if ("f_" + eff_btn) in moves else eff_btn
        else:
            slot = eff_btn
        if is_deku:
            if style == "ofa":
                ofa_map = {
                    "lp": "lp",
                    "f_lp": "f_lp",
                    "cr_lp": "cr_lp",
                    "air_lp": "air_lp",
                    "air_d_hv": "air_d_ofa_punch",
                    "air_sk": "air_sk_ofa",
                    "air_ult": "air_ult_ofa",
                    "air_sp_ult": "air_sp_ult_ofa",
                }
                if slot in ofa_map and ofa_map[slot] in moves:
                    slot = ofa_map[slot]
            elif style == "shoot":
                shoot_map = {
                    "lk": "lk",
                    "f_lk": "f_lk",
                    "cr_lk": "cr_lk",
                    "air_lk": "air_lk",
                    "hv": "hv_shoot",
                    "f_hv": "f_hv_shoot",
                    "cr_hv": "cr_hv_shoot",
                    "air_hv": "air_hv_shoot",
                    "sp": "sp_shoot",
                    "f_sp": "f_sp_shoot",
                    "cr_sp": "cr_sp_shoot",
                    "air_sp": "air_sp_shoot",
                    "ult": "ult_shoot",
                    "f_ult": "f_ult_shoot",
                    "cr_ult": "cr_ult_shoot",
                    "sk_ult": "sk_ult_shoot",
                    "sp_ult": "sp_ult_shoot",
                    "air_sk_ult": "air_sk_ult_shoot",
                    "throw": "throw_shoot",
                }
                if btn == "lp":
                    if self.alt > 0 or self.state == S_JUMP:
                        slot = "air_lk_alt"
                    elif self.down:
                        slot = "cr_lk_alt"
                    elif self.fwd:
                        slot = "f_lk_alt"
                    else:
                        slot = "lk_alt"
                elif slot in shoot_map and shoot_map[slot] in moves:
                    slot = shoot_map[slot]
        return moves.get(slot) or moves.get(btn)

    # ----------------------------------------------------------- main tick
    def update(self, ctrl, opp, match):
        if self.state == "pts_transform":
            from luffy_pts_evolution import advance
            advance(self)
            return
        if self.state == "zeus_transform":
            from zeus_evolution import advance
            advance(self)
            return
        if self.state == "six_transform":
            from six_paths_evolution import advance
            advance(self)
            return
        if self.data.id == "eren" and self.data.rig.get("eren_form",0)==2 and self.health>0 and match is not None and match.phase=="fight":
            from eren_rumbling import locked_update
            locked_update(self,ctrl,match)
            return
        if self.state == "escanor_transform":
            from escanor_evolution import advance
            advance(self)
            return
        if self.data.id == "escanor" and match is not None and match.phase=="fight":
            from escanor_evolution import tick
            tick(self)
        if self.state == "deku_transform":
            from deku_evolution import advance
            advance(self)
            return
        if self.state == "kaneki_transform":
            from kaneki_evolution import advance
            advance(self)
            return
        if self.state == "meliodas_transform":
            from meliodas_evolution import advance
            advance(self)
            return
        if self.state == "eren_transform":
            from eren_evolution import advance
            advance(self)
            return
        if self.state == "hitsugaya_transform":
            from hitsugaya_evolution import advance
            advance(self)
            return
        if getattr(getattr(self, 'data', None), 'id', '') == 'ulquiorra' and getattr(self, 'attack_id', None) in ('sp_ult', 'air_sp_ult', 'sk_ult', 'air_sk_ult'):
            self.ulquiorra_segunda_etapa = True
        self.t += 1
        if self.state == S_GROUND and self.hitstop <= 0 and self.guard_lock > 0:
            self.guard_lock -= 1
        self.ki_charging = False
        if self.data.id in ("mui_goku", "bills", 'iwan', 'helles', 'mosco', 'quitela', 'arak', 'champa', 'liquiir', 'sidra', 'rumoosh', 'belmod', 'giin', "whis", "vados", "awamo", "sour", "camparri", "cognac", "cukatail", "korn", "mojito", "kusu", "marcarita", "martinu", "obito", "tobi", "tobi_guerra"):
            if getattr(self, "mui_dodge_invuln", 0) > 0:
                self.mui_dodge_invuln -= 1
            if getattr(self, "mui_blue_trail_timer", 0) > 0:
                self.mui_blue_trail_timer -= 1
            if self.state == S_ATTACK or abs(self.vx) >= 180.0:
                self.trail = max(self.trail, 8)
                self.mui_blue_trail_timer = max(getattr(self, "mui_blue_trail_timer", 0), 8)
                if match is not None and hasattr(match, "events") and (self.t % 2 == 0):
                    match.events.append({"type": "mui_blue_trail", "x0": self.x - self.facing * 14.0,
                                         "x1": self.x, "y": GROUND_Y - self.alt - 40, "dir": self.facing})
        if getattr(self.data, "id", "") in ("luffy", "luffy_onigashima", "luffy_dressrosa", "luffy_wano", "luffy_gear4", "luffy_snakeman"):
            if getattr(self, "luffy_kenbunshoku_timer", 0) > 0:
                self.luffy_kenbunshoku_timer -= 1
        if getattr(self.data, "id", "") == "goku_blue":
            if getattr(self, "kaioken_blue_active", False):
                self.energy = max(0.0, self.energy - 0.36)
                if self.energy <= 0.5:
                    self.kaioken_blue_active = False
        if getattr(self, "deku_100_afterglow_ticks", 0) > 0:
            self.deku_100_afterglow_ticks -= 1
        if getattr(self, "time_stop_timer", 0) > 0:
            self.time_stop_timer -= 1
            if getattr(self, "time_stop_frozen_opp", False):
                self.vx = 0.0
                self.vy = 0.0
                self.push = 0.0
                if not ultimate_active(self):
                    self.move = None
                self.buffer.clear()
                return
        if getattr(self.data, "id", "") == "jotaro" and (self.move is None or getattr(self.move, "slot", "") != "hv_ult"):
            self.jotaro_155_started = False
        if self.state in FACE_STATES and abs(opp.x - self.x) > 2:
            self.facing = 1 if opp.x > self.x else -1
        self._read_input(ctrl)
        if self.hitstop > 0:
            self.hitstop = max(0, self.hitstop - 2)
            return
        self.state_t += 1
        getattr(self, "_st_" + self.state, self._st_noop)(ctrl, opp, match)
        if getattr(self.data, "id", "") == "sasuke_kid" and self.state == S_ATTACK and self.move and getattr(self.move, "sasuke_lion_barrage", False):
            f_lb = self.move_t
            if f_lb < 6:
                self.vx = float(self.facing) * 340.0
                self.vy = 0.0
            elif f_lb < 13:
                self.vx = 0.0
                self.vy = 0.0
                self.alt = max(float(self.alt) + 11.0, (float(opp.alt) if opp else 0.0) + 52.0)
                if opp is not None:
                    behind_d = -1 if getattr(opp, "facing", 1) >= 0 else 1
                    self.x = clamp(float(opp.x) + behind_d * 34.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                    self.facing = 1 if float(opp.x) >= float(self.x) else -1
                    if float(opp.alt) < 38.0:
                        opp.alt = max(float(opp.alt), 44.0)
                        opp.vy = max(float(opp.vy), 120.0)
            elif f_lb < 25:
                self.vx = 0.0
                self.vy = 0.0
                if opp is not None:
                    self.facing = 1 if float(opp.x) >= float(self.x) else -1
                    self.x = clamp(float(opp.x) - float(self.facing) * 28.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                    self.alt = max(float(opp.alt) + 12.0, 56.0)
                    opp.alt = max(float(opp.alt), 48.0)
                    opp.vy = 25.0
                    opp.vx = 0.0
            elif f_lb < 34:
                if opp is not None:
                    self.facing = 1 if float(opp.x) >= float(self.x) else -1
                    self.x = clamp(float(opp.x) - float(self.facing) * 18.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                self.alt = max(0.0, float(self.alt) - 9.0)
                self.vx = float(self.facing) * 80.0
                self.vy = -260.0 if self.alt > 0 else 0.0
            else:
                self.alt = 0.0
                self.vx = 0.0
                self.vy = 0.0
        if getattr(self.data, "id", "") == "sasuke_kid" and self.state == S_ATTACK and self.move and getattr(self.move, "sasuke_chidori_dash", False):
            if 1 <= self.move_t <= 24:
                self.vx = float(self.facing) * 860.0
                self.trail = max(self.trail, 10)
                if match is not None and hasattr(match, "events") and (self.move_t % 2 == 0):
                    match.events.append({
                        "type": "sasuke_sharingan_afterimage",
                        "x0": self.x - self.facing * 24.0,
                        "x1": self.x,
                        "y": GROUND_Y - self.alt - 38.0,
                        "dir": self.facing,
                    })
        if getattr(self.data, "id", "") == "megumi" and self.state == S_ATTACK and self.move and getattr(self.move, "megumi_dark_dive", False):
            if self.alt > 0:
                self.vy = min(self.vy, -490.0)
                self.vx = float(self.facing) * 140.0
                self.trail = max(self.trail, 8)
        if getattr(self.data, "id", "") == "sasuke_kid" and self.state == S_ATTACK and self.move and getattr(self.move, "sasuke_meteor_dive", False):
            if self.alt > 0:
                self.vy = min(self.vy, -510.0)
                self.vx = float(self.facing) * 145.0
        self._physics(match)

    def _st_noop(self, ctrl, opp, match):
        pass

    # ------------------------------------------------------------ attacks
    def _try_attack(self, match):
        btn = self._pick_button()
        if btn is None:
            return False
        move = self._resolve_move(btn)
        to_consume = (("lp", "lk") if btn == "throw"
                      else ("sk", "ult") if btn == "sk_ult"
                      else ("sp", "ult") if btn == "sp_ult"
                      else ("hv", "ult") if btn == "hv_ult"
                      else (btn,))
        if move is None:
            self._consume(*to_consume)
            return False
        if move.cost > self.energy:
            self._consume(*to_consume)
            match.events.append({"type": "nometer", "side": self.side})
            return False
        if self.alt > 0 or self.state == S_JUMP:
            if self.air_actions <= 0:
                return False
            self.air_actions -= 1
        self._consume(*to_consume)
        self._start_move(move, match, chain=False, opp=match.opponent(self) if hasattr(match, 'opponent') else None)
        return True

    def _try_cancel(self, match):
        m = self.move
        if ultimate_active(self):
            return False
        # Normal chains wait until their active frames have completed; a tap
        # can be buffered even on whiff. Specials still require contact.
        allowed = m.cancels
        if normal_chain(m.slot):
            if self.move_f < m.startup + m.active:
                return False
            if not self.contact:
                allowed = tuple(b for b in allowed if b in ("lp", "lk"))
        btn = self._pick_button(allowed=allowed)
        if btn is None:
            return False
        nm = self._resolve_move(btn)
        if nm is None or nm.cost > self.energy:
            return False
        if self.chain_used.get(nm.slot, 0) >= nm.max_repeat:
            return False
        self._consume(btn)
        self._start_move(nm, match, chain=True, opp=match.opponent(self) if hasattr(match, 'opponent') else None)
        return True

    def _start_move(self, move, match, chain, opp=None):
        self.ki_charging = False
        self.energy = max(0.0, self.energy - move.cost)
        if not chain:
            self.chain_used = {}
        self.chain_used[move.slot] = self.chain_used.get(move.slot, 0) + 1
        # Save the preceding stage's current pose for continuous J/K animation.
        previous_entry = getattr(self, '_combo_entry_pose', None)
        self._combo_entry_pose = None
        if chain and normal_chain(move.slot) and self.move and normal_chain(self.move.slot):
            from combo_flow import pose_at
            self._combo_entry_pose = pose_at(self.data, self.move, self.move_f, previous_entry)
        self.move, self.move_t, self.move_f = move, 0, -1
        if self.data.rig.get('luffy_base_rework'):
            self.lf_target = opp
        if self.data.rig.get('luffy_pts'):
            self.pts_target = opp
            self._frenzy_atk_acc = 0.0
        if self.data.id in ("jiraiya", "neji", "hinata", "deidara", "gojo", "tanjiro", "zenitsu", "kaigaku", "nezuko", "tomioka", "shinobu", "rengoku", "uzui", "tokito", "mitsuri", "gyomei", "sanemi", "obanai", "yoriichi", "kokushibo", "douma", "akaza", "hantengu", "gyokko", "gyutaro", "muzan", "giorno", "jolyne", "johnny", "gappy"):
            self._frenzy_atk_acc = 0.0
        if self.data.id in ("rock_lee", "might_guy"):
            self.lee_start_alt = self.alt
            self._frenzy_atk_acc = 0.0
        if self.data.id == "adam":
            self._frenzy_atk_acc = 0.0
        self.contact = self.hit_done = False
        self.crit_hit_active = False
        self.last_hit_f = -999
        self.throw_pending = False
        self.state, self.state_t = S_ATTACK, 0
        if getattr(self.data, "id", "") == "hit":
            self.trail = max(self.trail, 28)
            if opp is not None and hasattr(opp, "x"):
                old_hx = self.x
                back_d = -1 if getattr(opp, "facing", 1) >= 0 else 1
                nx_h = clamp(opp.x + back_d * 38.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                if abs(nx_h - opp.x) < 24.0:
                    nx_h = clamp(opp.x - back_d * 38.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                self.x = nx_h
                self.facing = 1 if opp.x >= self.x else -1
                match.events.append({"type": "hit_purple_trail", "x0": old_hx, "x1": self.x, "y": GROUND_Y - self.alt - 42, "dir": self.facing})
        if getattr(self.data, "id", "") == "megumi":
            sl_mg = getattr(move, "slot", "")
            tx_m = opp.x if opp is not None else (self.x + self.facing * 90.0)
            ty_m = GROUND_Y - (getattr(opp, "alt", 0.0) if opp else 0.0)
            if match is not None and hasattr(match, "events") and sl_mg in ("f_lk", "cr_lk", "air_lp"):
                match.events.append({
                    "type": "megumi_shikigami_vfx",
                    "slot": sl_mg,
                    "x": self.x,
                    "y": GROUND_Y - self.alt,
                    "tx": tx_m,
                    "ty": ty_m,
                    "dir": self.facing,
                })
        if getattr(move, "spawn_clone", False):
            cnt = max(1, int(getattr(move, "clone_count", 1)))
            for c_idx in range(1, cnt + 1):
                cx = self.x + self.facing * (28 * c_idx)
                cy = GROUND_Y - self.alt - 34
                match.events.append({"type": "clone_smoke", "x": cx, "y": cy})
                if not hasattr(match, "_active_clone_boxes"):
                    match._active_clone_boxes = []
                match._active_clone_boxes.append([16, self, move, cx, float(self.alt), self.facing, False])
        self.crouching = move.slot.startswith("cr_")
        self.sn_grapple_target = None
        if self.alt == 0 or getattr(self.data, "id", "") == "luffy_snakeman":
            self.vx = 0.0
        if getattr(self.data, "id", "") in ("luffy", "luffy_onigashima", "luffy_dressrosa", "luffy_wano", "luffy_gear4", "luffy_snakeman"):
            if getattr(move, "luffy_kenbunshoku", False):
                self.luffy_kenbunshoku_timer = 48
                self.luffy_kenbunshoku_dodged = False
                match.events.append({
                    "type": "luffy_kenbunshoku",
                    "x": self.x,
                    "y": GROUND_Y - self.alt - 48,
                    "dir": self.facing,
                })
            if getattr(move, "luffy_haoshoku", False):
                match.events.append({
                    "type": "luffy_haoshoku",
                    "x": self.x + self.facing * 26,
                    "y": GROUND_Y - self.alt - 42,
                    "dir": self.facing,
                })
        if getattr(move, "legacy_cost", move.cost) >= MAX_ENERGY:
            if self.alt > 0:
                self.vy = min(self.vy, 30.0)
            match.superfreeze(self)
        if (getattr(self.data, "id", "") == "deku" and not self.data.rig.get("deku_new_sprite")) and getattr(move, "deku_switch_style", None):
            self.deku_style = move.deku_switch_style
            match.events.append({"type": "teleport", "side": self.side, "x0": self.x, "x1": self.x,
                                 "y": GROUND_Y - self.alt})
        if (getattr(self.data, "id", "") == "deku" and not self.data.rig.get("deku_new_sprite")):
            if not hasattr(self, "active_smash_mult"):
                self.active_smash_mult = 1.0
            if not hasattr(self, "active_smash_hitkill"):
                self.active_smash_hitkill = False
            if getattr(self, "deku_hitkill_ready", False) or float(getattr(self, "deku_charge_pct", 0.0)) >= 99.9:
                self.active_smash_mult = max(float(getattr(self, "active_smash_mult", 1.0)), 2.6)
                if getattr(self, "deku_hitkill_ready", False):
                    self.active_smash_hitkill = True
        else:
            self.active_smash_mult = 1.0
            self.active_smash_hitkill = False
        if move.projectile and (getattr(move.projectile, "gojo_domain", False) and self.data.id != "gojo" or getattr(move.projectile, "tsukuyomi_domain", False)):
            match.spawn_projectile(self, move.projectile)
        if move.projectile and getattr(move.projectile, "sukuna_domain", False):
            match.spawn_projectile(self, move.projectile)
        if getattr(self.data, "id", "") == "whitebeard":
            slot_n = getattr(move, "slot", "")
            is_uio_move = slot_n.endswith(("hv", "sp", "sk")) or ("_hv_" in slot_n) or ("_sp_" in slot_n) or ("_sk_" in slot_n)
            if is_uio_move:
                tx_wb = opp.x if (opp is not None and hasattr(opp, "x")) else (self.x + self.facing * 64.0)
                ty_wb = (GROUND_Y - getattr(opp, "alt", 0.0) - 44.0) if (opp is not None and hasattr(opp, "alt")) else (GROUND_Y - self.alt - 46.0)
                match.events.append({"type": "aizen_glass_shatter", "x": tx_wb, "y": ty_wb})
                match.events.append({"type": "whitebeard_quake", "x": tx_wb, "y": ty_wb, "dir": self.facing, "heavy": bool(getattr(move, "legacy_cost", move.cost) >= 100 or getattr(move, "wb_screen_crack", False))})
        if getattr(self.data, "id", "") == "pucci_lua_nova":
            if getattr(move, "cmoon_evolve_mih", False) and not getattr(self, "mih_evolved", False):
                from characters.pucci_lua_nova import build_mih_moveset
                self.mih_evolved = True
                self.mih_ascend_ticks = 22
                self.alt = max(getattr(self, "alt", 0.0), 75.0)
                self.vy = 260.0
                m_moves, m_poses = build_mih_moveset()
                self._mih_moves = m_moves
                self._mih_poses = m_poses
                self.data.moves = m_moves
                self.data.poses = m_poses
                install_normal_combos(self.data)
                from combo_flow import finish as finish_combo_flow
                finish_combo_flow(self.data)
                self.data.walk_speed = 390
                self.data.back_speed = 320
                self.data.dash_speed = 940
                self.data.jump_velocity = 640
                self.trail = max(self.trail, 48)
                match.events.append({"type": "mih_evolution_flash", "x": self.x, "y": GROUND_Y - self.alt - 54, "dir": self.facing})
                match.events.append({"type": "super", "side": self.side, "x": self.x, "y": GROUND_Y - self.alt - 48})
            if getattr(move, "mih_time_accel", False):
                self.mih_accel_timer = 420
                self.trail = max(self.trail, 36)
                match.events.append({"type": "mih_time_accel_fx", "x": self.x, "y": GROUND_Y - self.alt - 46, "dir": self.facing})
            if getattr(move, "cmoon_invert_gravity", False):
                if opp is not None and hasattr(opp, "vy") and not ultimate_active(opp):
                    opp.alt = max(getattr(opp, "alt", 0.0), 18.0)
                    opp.vy = 290.0
                    opp.state = S_AIRHIT
                    opp.state_t = 0
                match.events.append({"type": "cmoon_gravity_wave", "x": opp.x if opp else self.x + self.facing * 50, "y": GROUND_Y - 36, "dir": self.facing})
            if getattr(move, "pucci_counter_stance", False):
                self.pucci_counter_ready = True
                match.events.append({"type": "pucci_illusion_clone", "x": self.x, "y": GROUND_Y - self.alt, "dir": self.facing})
                match.events.append({"type": "super", "side": self.side, "x": self.x, "y": GROUND_Y - self.alt - 46})
        if getattr(self.data, "id", "") == "naruto_sage":
            sl_sg = getattr(move, "slot", "")
            if getattr(move, "sage_frog_kumite", False):
                match.events.append({
                    "type": "sage_frog_wave",
                    "x": self.x + self.facing * 42.0,
                    "y": GROUND_Y - self.alt - 42.0,
                    "dir": self.facing,
                    "vertical": sl_sg == "cr_hv",
                })
            if getattr(move, "sage_kawazu_triple", False):
                for k_kw in range(3):
                    match.events.append({
                        "type": "sage_frog_wave",
                        "x": self.x + self.facing * (34.0 + k_kw * 18.0),
                        "y": GROUND_Y - self.alt - (36.0 + k_kw * 6.0),
                        "dir": self.facing,
                        "vertical": False,
                    })
            if getattr(move, "sage_gamakichi_summon", False):
                gx_s = clamp(self.x + self.facing * 52.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                match.events.append({
                    "type": "sage_gamakichi",
                    "x": gx_s,
                    "y": GROUND_Y,
                    "dir": self.facing,
                })
            if getattr(move, "sage_double_odama", False):
                match.events.append({
                    "type": "sage_double_odama",
                    "x": self.x,
                    "y": GROUND_Y - self.alt - 42.0,
                    "dir": self.facing,
                })
            if sl_sg in ("lp", "lk", "f_lp", "f_lk", "cr_lp", "cr_lk", "air_lp", "air_lk", "f_sp", "cr_sp", "air_sk"):
                match.events.append({
                    "type": "sage_clone_burst",
                    "x": self.x,
                    "y": GROUND_Y - self.alt - 38.0,
                    "dir": self.facing,
                    "count": 2 if sl_sg in ("air_sk", "f_lp", "f_lk") else 1,
                })
        if getattr(self.data, "id", "") == "naruto_mk2":
            sl_m2 = getattr(move, "slot", "")
            self.trail = max(self.trail, 20)
            if getattr(move, "mk2_flash_punch", False) and opp is not None:
                old_fx = self.x
                front_d = 1 if getattr(opp, "facing", 1) >= 0 else -1
                self.x = clamp(opp.x + front_d * 34.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                self.facing = 1 if opp.x >= self.x else -1
                self.trail = max(self.trail, 32)
                match.events.append({
                    "type": "mk2_golden_line",
                    "x0": old_fx,
                    "x1": self.x,
                    "y": GROUND_Y - self.alt - 42.0,
                    "dir": self.facing,
                })
            if getattr(move, "mk2_chakra_sub", False) and opp is not None:
                old_sx = self.x
                back_d = -1 if getattr(opp, "facing", 1) >= 0 else 1
                self.x = clamp(opp.x + back_d * 38.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                self.facing = 1 if opp.x >= self.x else -1
                self.trail = max(self.trail, 32)
                match.events.append({
                    "type": "mk2_chakra_sub_fx",
                    "x0": old_sx,
                    "y0": GROUND_Y - self.alt - 40.0,
                    "x1": self.x,
                    "y1": GROUND_Y - self.alt - 40.0,
                    "dir": self.facing,
                })
            if getattr(move, "mk2_chakra_arm", False):
                cnt_a = max(1, int(getattr(move, "mk2_chakra_arm_count", 1)))
                match.events.append({
                    "type": "mk2_chakra_arms",
                    "x": self.x,
                    "y": GROUND_Y - self.alt - 42.0,
                    "dir": self.facing,
                    "count": cnt_a,
                    "vertical": sl_m2 == "cr_hv",
                    "dive": sl_m2 == "air_d_hv",
                    "storm": sl_m2 == "air_sk",
                    "long": sl_m2 == "f_hv",
                })
            if getattr(move, "mk2_chakra_trap", False):
                tx_tr = opp.x if opp is not None else (self.x + self.facing * 56.0)
                match.events.append({
                    "type": "mk2_chakra_trap_fx",
                    "x": tx_tr,
                    "y": GROUND_Y,
                    "dir": self.facing,
                })
            if getattr(move, "mk2_kurama_rush", False):
                match.events.append({
                    "type": "mk2_kurama_head_fx",
                    "x": self.x + self.facing * 44.0,
                    "y": GROUND_Y - self.alt - 44.0,
                    "dir": self.facing,
                })
            if getattr(move, "mk2_kurama_barrage", False):
                tx_kb = opp.x if opp is not None else (self.x + self.facing * 54.0)
                match.events.append({
                    "type": "mk2_kurama_barrage_fx",
                    "x": tx_kb,
                    "y": GROUND_Y - (getattr(opp, "alt", 0.0) if opp else self.alt) - 40.0,
                    "dir": self.facing,
                    "final": False,
                })
            if sl_m2 in ("lp", "lk", "f_lk", "cr_lp", "cr_lk", "air_lp", "air_lk"):
                match.events.append({
                    "type": "mk2_gold_spark",
                    "x": self.x + self.facing * 32.0,
                    "y": GROUND_Y - self.alt - (22.0 if sl_m2.startswith("cr_") else 44.0),
                    "dir": self.facing,
                })
        if getattr(self.data, "id", "") == "ichigo" and getattr(self, "vl_active", False):
            sl_vl = getattr(move, "slot", "")
            self.trail = max(self.trail, 22)
            if getattr(move, "vl_sonido_front", False) and opp is not None:
                old_vx = self.x
                front_v = 1 if getattr(opp, "facing", 1) >= 0 else -1
                self.x = clamp(opp.x + front_v * 34.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                self.facing = 1 if opp.x >= self.x else -1
                self.trail = max(self.trail, 34)
                match.events.append({
                    "type": "vl_sonido_fx",
                    "x0": old_vx,
                    "y0": GROUND_Y - self.alt - 42.0,
                    "x1": self.x,
                    "y1": GROUND_Y - self.alt - 42.0,
                    "dir": self.facing,
                    "behind": False,
                })
            if getattr(move, "vl_sonido_behind", False) and opp is not None:
                old_bx = self.x
                back_v = -1 if getattr(opp, "facing", 1) >= 0 else 1
                self.x = clamp(opp.x + back_v * 38.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                self.facing = 1 if opp.x >= self.x else -1
                self.trail = max(self.trail, 36)
                match.events.append({
                    "type": "vl_sonido_fx",
                    "x0": old_bx,
                    "y0": GROUND_Y - self.alt - 42.0,
                    "x1": self.x,
                    "y1": GROUND_Y - self.alt - 42.0,
                    "dir": self.facing,
                    "behind": True,
                })
            if getattr(move, "vl_roar_wave", False):
                match.events.append({
                    "type": "vl_roar_fx",
                    "x": self.x,
                    "y": GROUND_Y - self.alt - 42.0,
                    "dir": self.facing,
                })
            if getattr(move, "vl_tail_strike", False):
                match.events.append({
                    "type": "vl_tail_fx",
                    "x": self.x,
                    "y": GROUND_Y - self.alt - 34.0,
                    "dir": self.facing,
                    "slam": sl_vl == "cr_sk",
                    "grab_dive": sl_vl == "air_sk",
                })
            if getattr(move, "vl_instinct_counter", False):
                self.vl_instinct_timer = 32
                match.events.append({
                    "type": "vl_instinct_fx",
                    "x": self.x,
                    "y": GROUND_Y - self.alt - 42.0,
                    "dir": self.facing,
                })
            if getattr(move, "vl_cero_barrage", False):
                tx_cb = opp.x if opp is not None else (self.x + self.facing * 80.0)
                match.events.append({
                    "type": "vl_cero_barrage_fx",
                    "x": self.x,
                    "y": GROUND_Y - self.alt - 58.0,
                    "tx": tx_cb,
                    "dir": self.facing,
                })
            if sl_vl in ("lp", "lk", "hv", "f_lk", "f_hv", "cr_lp", "cr_hv", "cr_ult", "air_lp", "air_lk", "air_hv", "air_d_hv", "ult"):
                match.events.append({
                    "type": "vl_claw_slash",
                    "x": self.x + self.facing * 36.0,
                    "y": GROUND_Y - self.alt - (24.0 if sl_vl.startswith("cr_") else 44.0),
                    "dir": self.facing,
                    "heavy": sl_vl in ("hv", "f_hv", "cr_hv", "cr_ult", "air_hv", "air_d_hv", "ult"),
                })
        if getattr(self.data, "id", "") == "uryu":
            sl_ur = getattr(move, "slot", "")
            if getattr(move, "uryu_blut_vene", False):
                self.uryu_blut_timer = max(getattr(self, "uryu_blut_timer", 0), 80)
                match.events.append({"type": "uryu_blut_fx", "x": self.x, "y": GROUND_Y - self.alt - 42.0})
            if getattr(move, "uryu_vollstandig_form", False):
                self.uryu_vollstandig_timer = 260
                match.events.append({"type": "uryu_vollstandig_fx", "x": self.x, "y": GROUND_Y - self.alt - 48.0})
            if sl_ur in ("sk", "f_sk", "air_sk") and opp is not None:
                old_ux = self.x
                if sl_ur == "sk":
                    self.x = clamp(opp.x - self.facing * 42.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                elif sl_ur == "f_sk":
                    back_u = -1 if getattr(opp, "facing", 1) >= 0 else 1
                    self.x = clamp(opp.x + back_u * 40.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                elif sl_ur == "air_sk":
                    self.x = clamp(opp.x - self.facing * 52.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                self.facing = 1 if opp.x >= self.x else -1
                self.trail = max(self.trail, 28)
                match.events.append({
                    "type": "uryu_hirenkyaku_fx",
                    "x0": old_ux,
                    "y0": GROUND_Y - self.alt - 40.0,
                    "x1": self.x,
                    "y1": GROUND_Y - self.alt - 40.0,
                    "dir": self.facing,
                })
            if getattr(move, "uryu_antithesis", False) and opp is not None:
                ux_old, ualt_old, uhp_old = self.x, self.alt, self.health
                ox_old, oalt_old, ohp_old = opp.x, opp.alt, opp.health
                self.x, self.alt = ox_old, oalt_old
                opp.x, opp.alt = ux_old, ualt_old
                self.health = max(1, min(self.data.max_health, int(ohp_old)))
                opp.health = max(1, min(opp.data.max_health, int(uhp_old)))
                self.facing = 1 if opp.x >= self.x else -1
                opp.facing = 1 if self.x >= opp.x else -1
                match.events.append({
                    "type": "uryu_antithesis_fx",
                    "x0": ux_old,
                    "y0": GROUND_Y - ualt_old - 42.0,
                    "x1": self.x,
                    "y1": GROUND_Y - self.alt - 42.0,
                })
        if getattr(self.data, "id", "") == "luffy" and self.state == S_ATTACK and not self.data.rig.get("luffy_base_rework"):
            if getattr(move, "slot", "") == "f_sk":
                self.vx = 0.0
                st_fsk = max(1, int(getattr(move, "startup", 30)))
                ac_fsk = max(1, int(getattr(move, "active", 16)))
                if self.move_f < st_fsk:
                    prog_up = min(1.0, float(self.move_f + 1) / float(st_fsk))
                    self.alt = 48.0 * prog_up
                    self.vy = 0.0
                elif self.move_f <= st_fsk + max(3, ac_fsk // 2):
                    prog_dn = min(1.0, float(self.move_f - st_fsk + 1) / float(max(3, ac_fsk // 2)))
                    self.alt = max(0.0, 48.0 * (1.0 - prog_dn))
                    self.vy = 0.0
                else:
                    self.alt = 0.0
                    self.vy = 0.0
            elif getattr(move, "slot", "") in ("air_ult", "air_sp_ult"):
                self.vx = 0.0
                self.vy = 0.0
                self.alt = max(48.0, float(self.alt))
                if opp is not None:
                    dx_opp = float(opp.x) - float(self.x)
                    if abs(dx_opp) > 12.0:
                        self.facing = 1 if dx_opp > 0 else -1
                    self.lf_target_dy = (float(self.alt) + 45.0) - (float(opp.alt) + 34.0)
            elif getattr(move, "slot", "") in ("air_sk", "air_sk_ult"):
                self.vx = 0.0
                self.vy = 0.0
                if getattr(move, "slot", "") == "air_sk_ult":
                    self.alt = max(44.0, float(self.alt))
                if opp is not None:
                    dx_opp = float(opp.x) - float(self.x)
                    if abs(dx_opp) > 12.0:
                        self.facing = 1 if dx_opp > 0 else -1
                    self.lf_target_dy = (float(self.alt) + 45.0) - (float(opp.alt) + 34.0)
            if opp is not None:
                self.lf_target_dx = max(72.0, min(1320.0, abs(float(opp.x) - float(self.x)) + 24.0))
        if getattr(self.data, "id", "") == "luffy_snakeman":
            sl_sn = getattr(move, "slot", "")
            self.trail = max(self.trail, 20)
            self.sn_limb_stopped = False
            if opp is not None:
                self.sn_target_dx = max(56.0, min(1280.0, abs(opp.x - self.x) + 28.0))
                self.sn_target_dy = max(-220.0, min(220.0, (getattr(opp, "alt", 0.0) - self.alt)))
            else:
                self.sn_target_dx = 220.0
                self.sn_target_dy = 0.0
            if sl_sn == "f_lk":
                # Snake Step (D + K): impulso rápido e elástico para frente + leve quicada
                self.vx = self.facing * 290.0
                self.vy = -175.0
                self.alt = max(self.alt, 4.0)
            elif sl_sn == "cr_sk":
                # Snake Evasion (S + O): abaixa e desloca rapidamente para trás
                self.vx = -self.facing * 310.0
            elif sl_sn == "throw":
                # Snake Counter (J + K): inclina para trás e avança em contra-ataque
                self.vx = -self.facing * 120.0
            match.events.append({
                "type": "sn_vfx",
                "slot": sl_sn,
                "x": self.x,
                "y": GROUND_Y - self.alt - 42.0,
                "ground_y": GROUND_Y,
                "tx": opp.x if opp is not None else (self.x + self.facing * 95.0),
                "ty": GROUND_Y - (getattr(opp, "alt", 0.0) if opp else 0.0) - 42.0,
                "dir": self.facing,
                "final": False,
            })
        if getattr(self.data, "id", "") == "luffy_gear4":
            sl_bm = getattr(move, "slot", "")
            self.trail = max(self.trail, 20)
            self.bm_limb_stopped = False
            if opp is not None:
                self.bm_target_dx = max(56.0, min(960.0, abs(opp.x - self.x) + 28.0))
                self.bm_target_dy = max(-220.0, min(220.0, (getattr(opp, "alt", 0.0) - self.alt)))
            else:
                self.bm_target_dx = 220.0
                self.bm_target_dy = 0.0
            if sl_bm == "cr_sk":
                # Bounce Impact (S + O): comprime como mola e quica para trás
                self.vx = -self.facing * 240.0
                self.vy = -190.0
                self.alt = max(self.alt, 4.0)
            elif sl_bm == "f_lk":
                # Chute de Ricochete (D + K): salto baixo e leve quique
                self.vx = self.facing * 270.0
                self.vy = -170.0
                self.alt = max(self.alt, 4.0)
            elif sl_bm == "f_ult":
                # Culverin: Ricochete (D + L): pequenos impulsos no ar
                self.vy = -140.0
                self.alt = max(self.alt, 8.0)
            elif sl_bm == "air_d_hv":
                # Bounce Man Dive (Ar + ↓ + U): despenca como bola comprimida
                self.vy = 460.0
                self.vx = self.facing * 120.0
            match.events.append({
                "type": "bm_vfx",
                "slot": sl_bm,
                "x": self.x,
                "y": GROUND_Y - self.alt - 42.0,
                "ground_y": GROUND_Y,
                "tx": opp.x if opp is not None else (self.x + self.facing * 95.0),
                "ty": GROUND_Y - (getattr(opp, "alt", 0.0) if opp else 0.0) - 42.0,
                "dir": self.facing,
                "final": False,
            })
        if getattr(self.data, "id", "") == "naruto":
            sl_nr = getattr(move, "slot", "")
            if sl_nr in ("lp", "lk", "sk", "f_sk", "cr_sk", "f_sp", "f_ult", "air_sp"):
                match.events.append({
                    "type": "naruto_clone_burst",
                    "x": self.x,
                    "y": GROUND_Y - self.alt - 38,
                    "dir": self.facing,
                    "count": 1 if sl_nr in ("lp", "lk") else 3,
                })
            if getattr(move, "naruto_taju_barrage", False):
                self.trail = max(self.trail, 34)
                match.events.append({
                    "type": "naruto_taju_swarm",
                    "x": opp.x if opp else self.x + self.facing * 50.0,
                    "y": GROUND_Y - (getattr(opp, "alt", 0.0) if opp else self.alt) - 38,
                    "dir": self.facing,
                    "final": False,
                })
        if getattr(self.data, "id", "") == "pucci":
            self.pucci_disc_landed_type = ""
            if getattr(move, "pucci_counter_stance", False):
                self.pucci_counter_ready = True
                match.events.append({"type": "pucci_illusion_clone", "x": self.x, "y": GROUND_Y - self.alt, "dir": self.facing})
                match.events.append({"type": "super", "side": self.side, "x": self.x, "y": GROUND_Y - self.alt - 46})
            if getattr(move, "slot", "") in ("sk", "f_sk", "cr_sk", "air_sk"):
                clone_x = clamp(self.x + self.facing * 42.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                match.events.append({"type": "pucci_illusion_clone", "x": clone_x, "y": GROUND_Y - self.alt, "dir": self.facing})
        if getattr(self.data, "id", "") == "polnareff":
            if getattr(move, "polnareff_counter_stance", False):
                self.polnareff_counter_ready = True
                match.events.append({"type": "super", "side": self.side, "x": self.x, "y": GROUND_Y - self.alt - 46})
            if getattr(move, "polnareff_armor_off_trigger", False):
                self.polnareff_armor_off_timer = 480
                self.trail = max(self.trail, 36)
                match.events.append({"type": "super", "side": self.side, "x": self.x, "y": GROUND_Y - self.alt - 48})
        if getattr(self.data, "id", "") == "aizen":
            if getattr(move, "aizen_illusion_clone", False):
                self.aizen_illusion_pos = (self.x, self.alt, self.facing)
                self.aizen_decoy_ready = True
                match.events.append({"type": "aizen_illusion", "x": self.x, "y": GROUND_Y - self.alt, "dir": self.facing})
            if getattr(move, "aizen_swap_illusion", False) and getattr(self, "aizen_illusion_pos", None):
                ix, ialt, ifac = self.aizen_illusion_pos
                old_ax = self.x
                self.x = clamp(ix, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                self.alt = ialt
                if opp is not None and hasattr(opp, "x"):
                    self.facing = 1 if opp.x >= self.x else -1
                self.aizen_illusion_pos = (old_ax, self.alt, ifac)
                match.events.append({"type": "teleport", "side": self.side, "x0": old_ax, "x1": self.x, "y": GROUND_Y - self.alt})
                match.events.append({"type": "aizen_illusion", "x": old_ax, "y": GROUND_Y - self.alt, "dir": -self.facing})
            if move.projectile and getattr(move.projectile, "aizen_kyoka_domain", False):
                self.aizen_hypnosis_active = 390
                self.aizen_decoy_ready = True
                old_kx = self.x
                if opp is not None and hasattr(opp, "x"):
                    back_s = 1 if getattr(opp, "facing", 1) > 0 else -1
                    nx_k = clamp(opp.x + back_s * 46.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                    if abs(nx_k - opp.x) < 28.0:
                        nx_k = clamp(opp.x - back_s * 46.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                    self.x = nx_k
                    self.facing = 1 if opp.x >= self.x else -1
                match.events.append({"type": "teleport", "side": self.side, "x0": old_kx, "x1": self.x, "y": GROUND_Y - self.alt})
                match.events.append({"type": "aizen_glass_shatter", "x": self.x, "y": GROUND_Y - self.alt - 42})
                match.events.append({"type": "aizen_hypnosis", "x": self.x, "y": GROUND_Y - self.alt})


    def _end_move(self):
        if self.data.id in ("muzan","giorno") and not self.data.rig.get(self.data.id+"_form",0) and self.move and self.move.slot == "hv_ult" and self.move_t >= self.move.total:
            from characters import load_character
            self.data = load_character(self.data.id, form=1)
        if getattr(self, "sn_grapple_target", None) is not None:
            grp = self.sn_grapple_target
            self.sn_grapple_target = None
            if getattr(grp, "state", "") != S_KO:
                grp.alt = 0.0
                grp.vy = 0.0
                grp.vx = 0.0
                grp.push = 0.0
                grp.enter_hit(18, False)
        self.move = None
        self.crit_hit_active = False
        self.active_smash_mult = 1.0
        self.active_smash_hitkill = False
        self.active_smash_was_100 = False
        self.state, self.state_t = (S_JUMP if self.alt > 0 else S_GROUND), 0
        self.crouching = False

    def _st_attack(self, ctrl, opp, match):
        m = self.move
        shadow_timing = False
        if self.data.id == "sukuna_shinjuku":
            from characters.sukuna_shinjuku import is_shadow_slot
            shadow_timing = is_shadow_slot(m.slot)
        _atk_acc = getattr(self, "_frenzy_atk_acc", 0.0) + (1.0 if shadow_timing or self.data.rig.get("luffy_base_rework") or self.data.rig.get("luffy_pts") or self.data.id in ("luffy_pts","sukuna","deku","kaneki","naruto_baryon","naruto_six_paths","escanor","meliodas","meliodas_assault","eren","adam", "megumi", "mui_goku", "baki", "bills", 'iwan', 'helles', 'mosco', 'quitela', 'arak', 'champa', 'liquiir', 'sidra', 'rumoosh', 'belmod', 'giin', "whis", "vados", "awamo", "sour", "camparri", "cognac", "cukatail", "korn", "mojito", "kusu", "marcarita", "martinu", "obito", "tobi", "tobi_guerra", "aizen", "aizen_tybw", "luffy_gear5", "minato", "jotaro", "josuke", "giorno", "jolyne", "johnny", "gappy", "jonathan", "kira", "diavolo", "dio", "naruto_kid", "naruto_one_tail", "sasuke_kid", "sasuke_cs2", "sakura", "hiruzen", "tsunade", "shikamaru", "itachi", "hidan", "kakuzu", "kisame","sasori","konan","orochimaru","shisui","sasuke","ichigo","ichigo_tybw","byakuya","grimmjow","yoruichi","urahara","orihime","yhwach","renji","zaraki","yamamoto","hitsugaya","hitsugaya_bankai","hitsugaya_adulto") or (self.data.id in ("rock_lee", "jiraiya", "neji", "hinata", "might_guy", "deidara", "gojo", "tanjiro", "zenitsu", "kaigaku", "nezuko", "tomioka", "shinobu", "rengoku", "uzui", "tokito", "mitsuri", "gyomei", "sanemi", "obanai", "yoriichi", "kokushibo", "douma", "akaza", "hantengu", "gyokko", "gyutaro", "muzan")) or (self.data.id == "rukia" and (getattr(m.projectile,"rukia_bankai_togame",False) or getattr(m.projectile,"rukia_absolute_zero",False))) or normal_chain(m.slot) or getattr(m.projectile, "chibaku_tensei", False) else 1.35)
        _atk_step = int(_atk_acc)
        self._frenzy_atk_acc = _atk_acc - _atk_step
        if _atk_step > 1:
            self.move_t += (_atk_step - 1)
        f = self.move_t
        old_audio_frame = self.move_f
        self.move_f = f
        if old_audio_frame < m.startup <= f and m.projectile is None:
            match.events.append(dict(type='sfx_attack', name=m.name, cid=self.data.id, x=self.x, cost=m.cost))
        if self.data.id == 'deku':
            from characters.deku import is_giant_barrage, barrage_height
            if is_giant_barrage(m):
                self.alt = barrage_height(m,f)
                self.vx = self.vy = self.push = 0.0
        # Uzui's descending aerial ultimate moves the sprite and its attack together.
        if self.data.id in ("uzui", "tokito", "mitsuri", "gyomei", "sanemi", "obanai", "yoriichi", "kokushibo", "douma", "akaza", "hantengu", "gyokko", "gyutaro", "muzan") and m.slot == "air_d_ult" and self.alt > 1:
            self.alt = max(1.0, self.alt - 5.5)
            self.vy = 0.0
        if self.data.id == "dio" and m.slot == "hv_ult":
            # Stop time before takeoff. Separate visual descent from impact.
            if f == 4:
                from dataclasses import replace
                stop = self.data.moves['sp_ult'].projectile
                match.spawn_projectile(self, replace(stop, lifetime=2, time_stop_ticks=325))
            self.vx = self.vy = self.push = 0.0
            if 8 <= f < 46:
                u = min(1.0, (f-8)/22.0)
                self.alt = 430.0 * (1-(1-u)**2)
            elif f >= 46:
                self.alt = 0.0
                if f == 328 and opp is not None:
                    self.x = clamp(opp.x-self.facing*116, *match.limits())
        if self.data.id == "dio" and m.slot == "sk_ult" and opp is not None:
            # Barragem de 129 golpes: avança devagar enquanto pressiona o alvo para trás.
            rush_lo = max(0, m.startup)
            rush_hi = m.startup + m.active
            if rush_lo <= f < rush_hi:
                dx = opp.x - self.x
                self.facing = 1 if dx >= 0 else -1
                gap = 44.0
                # Passos lentos e constantes; acelera um pouco ao encostar demais.
                step = min(max(0.0, abs(dx) - gap), 2.6 if f < m.startup + 8 else 1.8)
                self.x = clamp(self.x + self.facing * step, *match.limits())
                self.vx = 68.0 * self.facing
                self.push = 0.0
        if getattr(self.data, "id", "") == "sasuke_kid":
            spawned_set = getattr(self, "_sasuke_spawned_frames", None)
            if not isinstance(spawned_set, set) or getattr(self, "_sasuke_spawn_move_id", None) != id(m):
                spawned_set = set()
                self._sasuke_spawned_frames = spawned_set
                self._sasuke_spawn_move_id = id(m)
            if getattr(m, "sasuke_double_shuriken", False) and f in (m.projectile_frame, m.projectile_frame + 4) and f not in spawned_set:
                spawned_set.add(f)
                from attacks import Projectile, ProjectileData
                is_second = (f == m.projectile_frame + 4)
                p_dat = ProjectileData(
                    name="Shuriken Dupla",
                    damage=36,
                    speed=485,
                    vy=28.0 if is_second else 8.0,
                    size=(26, 20),
                    spawn=(36, 28 if is_second else 54),
                    lifetime=95,
                    power=2,
                    kind="ball",
                    colors=((240, 246, 255), (145, 165, 195)),
                    level="low" if is_second else "mid",
                    hitstun=14,
                    blockstun=10,
                    knockback=105,
                    hitstop=5,
                    spark="light",
                    shuriken=True,
                )
                match.projectiles.append(Projectile(self, p_dat, self.x + self.facing * 36.0, GROUND_Y - self.alt - (28.0 if is_second else 54.0), self.facing))
            elif getattr(m, "sasuke_housenka", False) and f in (7, 11, 15, 19) and f not in spawned_set:
                spawned_set.add(f)
                from attacks import Projectile, ProjectileData
                idx_h = (f - 7) // 4
                vy_h = (-32.0, 12.0, 48.0, -10.0)[idx_h % 4]
                p_dat = ProjectileData(
                    name="Katon: Hōsenka",
                    damage=32,
                    speed=435,
                    vy=vy_h,
                    size=(34, 32),
                    spawn=(38, 50),
                    lifetime=90,
                    power=3,
                    kind="ball",
                    colors=((255, 240, 175), (255, 95, 30)),
                    hitstun=16,
                    blockstun=11,
                    knockback=115,
                    hitstop=5,
                    spark="medium",
                    shake=0.22,
                    fire_blast=True,
                )
                match.projectiles.append(Projectile(self, p_dat, self.x + self.facing * 38.0, GROUND_Y - self.alt - 50.0, self.facing))
            elif getattr(m, "sasuke_air_fan_shuriken", False) and f == m.projectile_frame and f not in spawned_set:
                spawned_set.add(f)
                from attacks import Projectile, ProjectileData
                for vy_fan in (80.0, 145.0, 210.0):
                    p_dat = ProjectileData(
                        name="Shuriken Aérea",
                        damage=34,
                        speed=455,
                        vy=vy_fan,
                        size=(26, 20),
                        spawn=(36, 42),
                        lifetime=95,
                        power=2,
                        kind="ball",
                        colors=((240, 246, 255), (145, 165, 195)),
                        hitstun=14,
                        blockstun=10,
                        knockback=105,
                        hitstop=5,
                        spark="light",
                        shuriken=True,
                    )
                    match.projectiles.append(Projectile(self, p_dat, self.x + self.facing * 36.0, GROUND_Y - self.alt - 42.0, self.facing))
            elif getattr(m, "sasuke_air_katon", False) and f in (7, 12, 17) and f not in spawned_set:
                spawned_set.add(f)
                from attacks import Projectile, ProjectileData
                idx_ak = (f - 7) // 5
                spd_ak = (310.0, 355.0, 400.0)[idx_ak % 3]
                p_dat = ProjectileData(
                    name="Katon Aéreo",
                    damage=36,
                    speed=spd_ak,
                    vy=245.0,
                    size=(38, 36),
                    spawn=(34, 36),
                    lifetime=85,
                    power=3,
                    kind="ball",
                    colors=((255, 240, 175), (255, 95, 30)),
                    hitstun=16,
                    blockstun=11,
                    knockback=120,
                    hitstop=5,
                    spark="medium",
                    shake=0.24,
                    fire_blast=True,
                )
                match.projectiles.append(Projectile(self, p_dat, self.x + self.facing * 34.0, GROUND_Y - self.alt - 36.0, self.facing))
            elif getattr(m, "sasuke_giant_shuriken_cross", False) and f == m.projectile_frame and f not in spawned_set:
                spawned_set.add(f)
                from attacks import Projectile, ProjectileData
                for idx_gs, (sp_x, sp_h, vy_gs) in enumerate(((42.0, 62.0, 165.0), (24.0, 30.0, 75.0))):
                    p_dat = ProjectileData(
                        name="Técnica dos Shurikens Gigantes",
                        damage=185,
                        speed=460,
                        vy=vy_gs,
                        size=(76, 76),
                        spawn=(sp_x, sp_h),
                        lifetime=125,
                        power=9,
                        kind="ball",
                        colors=((240, 255, 255), (90, 225, 245)),
                        hitstun=38,
                        blockstun=24,
                        knockback=330,
                        block_knockback=290,
                        hitstop=18,
                        knockdown=True,
                        launch=(360, 280),
                        spark="ultimate",
                        shake=1.10,
                        flash=True,
                        scaling_floor=0.58,
                        chip=0.16,
                        giant_shuriken=True,
                    )
                    match.projectiles.append(Projectile(self, p_dat, self.x + self.facing * sp_x, GROUND_Y - self.alt - sp_h, self.facing))
        if m.projectile and ((old_audio_frame < m.projectile_frame <= f) if self.data.id in ("zeus", "qin_shi_huang", "power", "matsumoto", "shanks", "gol_d_roger", "nikola_tesla", "kizaru", "jogo", "hinata_shoyo", "subaru", "david_martinez", "kaneki", "deku", "todoroki", "bakugo", "all_might", "dabi", "kirishima", "mirio", "endeavor") else (f == m.projectile_frame or (self.data.id == "rukia" and old_audio_frame < m.projectile_frame <= f))) and (not getattr(m.projectile, "gojo_domain", False) or self.data.id == "gojo") and not getattr(m.projectile, "sukuna_domain", False) and not getattr(m.projectile, "tsukuyomi_domain", False):
            match.spawn_projectile(self, m.projectile)
            if getattr(m.projectile, "majin_rain_blasts", False):
                from attacks import Projectile, ProjectileData
                from settings import INTERNAL_W
                rain_ctrl_data = ProjectileData(
                    name="Chuva de Ki Blast Rosa (3s)",
                    damage=max(34, int(round(m.projectile.damage * 0.88))),
                    speed=0.0,
                    size=(12, 12),
                    spawn=(0, 0),
                    lifetime=180,
                    power=6,
                    kind="ball",
                    colors=((255, 232, 244), (242, 108, 178)),
                    majin_rain_blasts=True,
                    majin_rain_spawner=True,
                )
                ctrl_obj = Projectile(self, rain_ctrl_data, self.x, 8.0, self.facing)
                ctrl_obj.rain_wave_idx = 0
                match.projectiles.append(ctrl_obj)
                for r_idx in range(6):
                    rx_p = (match.camera_x if hasattr(match, "camera_x") else 0.0) + 45.0 + ((r_idx * 112) % max(120, INTERNAL_W - 75))
                    ry_p = 8.0
                    drop_data = ProjectileData(
                        name="Ki Blast da Chuva",
                        damage=max(34, int(round(m.projectile.damage * 0.88))),
                        speed=self.facing * 75.0,
                        vy=560.0,
                        size=(48, 48),
                        spawn=(0, 0),
                        lifetime=120,
                        power=6,
                        kind="ball",
                        colors=((255, 232, 244), (242, 108, 178)),
                        hitstun=24,
                        blockstun=16,
                        knockback=245,
                        hitstop=7,
                        knockdown=True,
                        launch=(260, 240),
                        spark="heavy",
                        shake=0.55,
                    )
                    match.projectiles.append(Projectile(self, drop_data, rx_p, ry_p, self.facing))
        if self.data.id == "minato" and m.slot in ("f_ult", "sk_ult", "air_sk_ult") and f in (m.startup + 6, m.startup + 12, m.startup + 18):
            self._teleport(opp, 36.0, match)
        if m.teleport and f == m.teleport[0]:
            self._teleport(opp, m.teleport[1], match)
        if getattr(m, "is_kawarimi", False) and f == max(2, m.startup // 2):
            old_kx = self.x
            old_ky = GROUND_Y - self.alt
            self._teleport(opp, 42.0, match)
            match.events.append({
                "type": "naruto_kawarimi_log",
                "x0": old_kx,
                "y0": old_ky,
                "x1": self.x,
                "y1": GROUND_Y - self.alt,
                "dir": self.facing,
                "sage": getattr(self.data, "id", "") == "naruto_sage",
            })
        if m.is_throw:
            if f == m.startup:
                self.throw_pending = True
            if self.grabbing and f == m.startup + m.throw_release:
                match.release_throw(self)
        if getattr(self.data, "id", "") == "luffy_snakeman":
            self.vx = 0.0
            if m.slot in ("sp_ult", "air_sp_ult", "f_ult") and getattr(self, "sn_grapple_target", None) is not None:
                grp = self.sn_grapple_target
                if getattr(grp, "state", "") == S_KO:
                    self.sn_grapple_target = None
                else:
                    if m.slot == "f_ult":
                        _, (fx_w, fy_w), going_out, prog, _, _ = snakeman_ld_zigzag_arm_state(self, grp)
                    elif m.slot in ("sk_ult", "air_sk_ult"):
                        _, (fx_w, fy_w), going_out, prog = snakeman_lo_arm_state(self, grp)
                    else:
                        _, (fx_w, fy_w), going_out, prog = snakeman_li_arm_state(self, grp)
                    should_pull = going_out if m.slot == "f_ult" else (not going_out)
                    if should_pull:
                        dir_sn = 1 if self.facing >= 0 else -1
                        stop_x = self.x + dir_sn * 34.0
                        pull_x = fx_w
                        if dir_sn > 0:
                            pull_x = max(stop_x, pull_x)
                        else:
                            pull_x = min(stop_x, pull_x)
                        grp.x = clamp(pull_x, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                        grp.alt = max(0.0, GROUND_Y - fy_w - grp.data.stand_h * 0.48)
                        grp.vx = 0.0
                        grp.vy = 0.0
                        grp.push = 0.0
                        grp.stun = max(grp.stun, 10)
                        if (m.slot == "f_ult" and prog >= 0.96) or (m.slot != "f_ult" and prog <= 0.08):
                            self.sn_grapple_target = None
                            grp.alt = 0.0
                            grp.vy = 0.0
                            grp.enter_hit(20, False)
                    elif m.slot == "f_ult":
                        self.sn_grapple_target = None
                        grp.alt = 0.0
                        grp.vy = 0.0
                        grp.enter_hit(20, False)
        if getattr(self, "mih_ascend_ticks", 0) > 0:
            self.mih_ascend_ticks -= 1
            self.alt = min(162.0, getattr(self, "alt", 0.0) + 5.5)
            self.vy = 0.0
        if getattr(self, "mih_evolved", False) and opp is not None and hasattr(opp, "x") and m is not None and f == m.startup:
            if m.slot not in ("sp", "cr_sk", "air_sp"):
                old_mx = self.x
                old_my = GROUND_Y - self.alt - 42
                back_d = -1 if getattr(opp, "facing", 1) > 0 else 1
                nx_m = clamp(opp.x + back_d * 38.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                if abs(nx_m - opp.x) < 22.0:
                    nx_m = clamp(opp.x - back_d * 38.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                self.x = nx_m
                self.facing = 1 if opp.x >= self.x else -1
                self.trail = max(self.trail, 28)
                match.events.append({
                    "type": "mih_blue_trail",
                    "x0": old_mx,
                    "y0": old_my,
                    "x1": self.x,
                    "y1": GROUND_Y - self.alt - 42,
                    "dir": self.facing,
                })
        elif getattr(self, "mih_evolved", False) or getattr(self, "mih_accel_timer", 0) > 0:
            lo, hi = m.move_window or (0, m.startup + m.active)
            spd_boost = 1.65 if getattr(self, "mih_accel_timer", 0) > 0 else 1.35
            base_mv = m.move_vx * spd_boost if m.move_vx != 0 else 360.0
            self.vx = base_mv * self.facing if lo <= f < hi else 0.0
            if getattr(m, "mih_new_universe", False) and opp is not None and f == m.startup:
                old_mx = self.x
                nx_m = clamp(opp.x - self.facing * 42.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                self.x = nx_m
                self.facing = 1 if opp.x >= self.x else -1
                match.events.append({"type": "mih_evolution_flash", "x": opp.x, "y": GROUND_Y - getattr(opp, "alt", 0.0) - 48, "dir": self.facing})
                match.events.append({"type": "teleport", "side": self.side, "x0": old_mx, "x1": self.x, "y": GROUND_Y - self.alt})
        elif self.alt == 0:
            lo, hi = m.move_window or (0, m.startup + m.active)
            self.vx = m.move_vx * self.facing if lo <= f < hi else 0.0
        elif getattr(m, "frieza_purple_flight", False):
            lo, hi = m.move_window or (0, m.startup + m.active)
            if lo <= f < hi:
                spd_f = m.move_vx if m.move_vx > 0 else 780.0
                self.vx = spd_f * self.facing
                self.vy = 0.0
            else:
                self.vx = 0.0
                self.vy = 0.0
        # Red Riot advances into contact before the impact effect. Keep other fighters unchanged.
        if self.data.id in ('kirishima','mirio','endeavor') and m.projectile and m.move_window and m.move_vx:
            lo, hi = m.move_window
            self.vx = self.push = 0.0
            if opp is not None and lo <= f < hi:
                dx = opp.x - self.x
                self.facing = 1 if dx >= 0 else -1
                self.vx = self.facing * min(m.move_vx, max(0.0, abs(dx)-46.0)/SIM_DT)
        # One-tail charge and sprint. Stop short of the target, never run through it.
        if self.data.id=='naruto_one_tail' and m.slot in ('sp_ult','il_ult'):
            self.vx=self.push=0.0
            lo,hi=m.move_window or (m.startup-22,m.startup)
            if opp is not None and lo<=f<hi:
                dx=opp.x-self.x
                if abs(dx)>2:self.facing=1 if dx>0 else -1
                self.vx=self.facing*min(m.move_vx,max(0.,abs(dx)-56.)/SIM_DT)
            if opp is not None and m.startup<=f<m.startup+m.active:
                dx=(opp.x-self.x)*self.facing
                self.n1_orb_offset=max(32.,min(115.,dx))
        if self.data.id=='itachi' and m.slot=='air_hv' and opp is not None and f<m.startup:
            self.alt=max(0.,self.alt+max(-8.,min(8.,opp.alt-self.alt)))
            self.vy=0.
        if self.data.id in ('sakura','tsunade','shikamaru','itachi','hidan','kakuzu','kisame','sasori','konan','orochimaru','shisui','ichigo','ichigo_tybw','byakuya','grimmjow','yoruichi','urahara') and m.move_window and m.move_vx >= 1000:
            lo,hi=m.move_window; self.vx=self.push=0.0
            if opp is not None and lo<=f<hi:
                dx=opp.x-self.x;self.facing=1 if dx>=0 else -1
                self.vx=self.facing*min(m.move_vx,max(0.,abs(dx)-40)/SIM_DT)
        # Chidori: charge, sprint toward the target, then plant the feet for all 55 pulses.
        if (self.data.id == "sasuke_kid" and m.slot == "sk_ult") or (self.data.id == "sasuke_cs2" and m.slot in ("sk", "f_hv", "f_ult", "sk_ult")):
            lo, hi = m.move_window or (12, m.startup)
            self.vx = self.push = 0.0
            if lo <= f < hi and opp is not None:
                dx = opp.x - self.x
                self.facing = 1 if dx >= 0 else -1
                self.vx = self.facing * min(m.move_vx, max(0.0, abs(dx)-40.0)/SIM_DT)
                if abs(self.vx) > 1.0:
                    self.trail = max(self.trail, 8)
        # CS2: voo curto de aproximação e mergulho antes dos pulsos negros.
        if self.data.id == "sasuke_cs2" and m.slot == "sk_ult":
            if 12 <= f < m.startup:
                self.alt = 88.0 * math.sin(math.pi * (f-12) / max(1,m.startup-12))
                self.vy = 0.0
            elif f == m.startup:
                self.alt = self.vy = 0.0
        if self.data.id in ("zenitsu", "kaigaku") and opp is not None:
            from characters.zenitsu import dash_spec
            cfg = dash_spec(m.slot)
            if cfg:
                if cfg[1]=='dragon' and f==0:
                    match.events.append({'type':'zen_cinema','life':m.total/60.0,'dark':self.data.id=='kaigaku'})
                self.vx = self.push = 0.0
                if m.hover_air: self.vy = 0.0
                self.zen_sweep = None
                gap = max(4, m.rehit or cfg[3]); n = max(1,cfg[2]); first=m.startup
                # A separate three-tick traversal per pulse. Only the actual swept
                # rectangle can hit, rather than a remote hitbox on the target.
                idx=max(0,(f-first+2)//gap); impact=first+idx*gap
                if idx<n and impact-2 <= f <= impact:
                    if f == impact-2 or getattr(self,'zen_pulse',None) is None:
                        dx=opp.x-self.x
                        if idx>0: self.facing=1 if dx>=0 else -1
                        direction=self.facing
                        limit=255 if cfg[1]=='dragon' else 225 if getattr(m,"legacy_cost",m.cost) else 110
                        lo,hi=match.limits()
                        end=self.x+direction*limit
                        # A near opponent can be passed; distant targets are not teleported to.
                        if 0<=direction*dx<=limit-36:
                            end=opp.x+direction*(54 if cfg[1]!='zigzag' else 47)
                        end=clamp(end,lo,hi)
                        self.zen_pulse=(self.x,end,direction,idx)
                    start,end,direction,_=self.zen_pulse
                    old=self.x
                    progress=(f-(impact-2)+1)/3
                    self.x=start+(end-start)*max(0.,min(1.,progress))
                    self.facing=direction
                    if abs(self.x-old)>0.5:
                        match.events.append({'type':'zen_dash','x0':old,'x1':self.x,'y':GROUND_Y-self.alt-39,'dir':direction,'style':('kai_'+cfg[1] if self.data.id=='kaigaku' else cfg[1]),'seed':f})
                    if f==impact:
                        self.zen_sweep=(f,min(start,self.x)-12,max(start,self.x)+12)
                elif f>=first+m.active:
                    self.facing=1 if opp.x>=self.x else -1
        if self.data.id == 'nezuko' and opp is not None:
            from characters.nezuko import spec as nez_spec
            cfg=nez_spec(m.slot)
            if cfg and cfg[1]=='cinema':
                if f==0:match.events.append({'type':'nez_cinema','life':m.total/60.0})
                self.vx=0.0
                if f<m.startup or (self.contact and f<m.startup+m.active):
                    dx=opp.x-self.x; self.facing=1 if dx>=0 else -1
                    self.x=clamp(self.x+self.facing*min(11.0,max(0.,abs(dx)-42)),*match.limits())
                    if m.hover_air: self.alt=max(1.,self.alt+clamp(opp.alt-self.alt,-10.,10.))
        if self.data.id == 'inosuke' and opp is not None:
            from characters.inosuke import dash_spec
            cfg = dash_spec(m.slot)
            if cfg:
                self.vx = self.push = 0.0
                if m.hover_air: self.vy = 0.0
                self.ino_sweep = None
                gap = max(4, m.rehit or cfg[3]); n = max(1,cfg[2]); first=m.startup
                idx=max(0,(f-first+2)//gap); impact=first+idx*gap
                if idx<n and impact-2 <= f <= impact:
                    if f == impact-2 or getattr(self,'ino_pulse',None) is None:
                        dx=opp.x-self.x
                        if idx>0: self.facing=1 if dx>=0 else -1
                        direction=self.facing
                        limit=235 if cfg[1]=='drill' else 205 if getattr(m,"legacy_cost",m.cost) else 105
                        lo,hi=match.limits()
                        end=self.x+direction*limit
                        if 0<=direction*dx<=limit-30:
                            end=opp.x+direction*(48 if cfg[1]!='beast' else 42)
                        end=clamp(end,lo,hi)
                        self.ino_pulse=(self.x,end,direction,idx)
                    start,end,direction,_=self.ino_pulse
                    old=self.x
                    progress=(f-(impact-2)+1)/3
                    self.x=start+(end-start)*max(0.,min(1.,progress))
                    self.facing=direction
                    if abs(self.x-old)>0.5:
                        match.events.append({'type':'zen_dash','x0':old,'x1':self.x,'y':GROUND_Y-self.alt-39,'dir':direction,'style':'ino_'+('beast' if cfg[1]=='beast' else 'drill' if cfg[1]=='drill' else 'dash'),'seed':f})
                    if f==impact:
                        self.ino_sweep=(f,min(start,self.x)-12,max(start,self.x)+12)
                elif f>=first+m.active:
                    self.facing=1 if opp.x>=self.x else -1
        if self.data.id in ('rock_lee','might_guy') and opp is not None:
            if self.data.id == 'might_guy':
                from characters.might_guy import spec
            else:
                from lee_supers import spec
            cfg=spec(m.slot) if not m.projectile else None
            if cfg and f < m.startup+m.active:
                style=cfg[7] if self.data.id=='might_guy' else cfg[-1]; dx=opp.x-self.x; self.facing=1 if dx>=0 else -1
                self.vx=self.vy=0.0
                # A short, bounded game dash during startup; no tracking after a miss.
                if f<m.startup and style in ('dash','cross','meteor','aircross','airmeteor'):
                    self.x += self.facing*min(9.0,max(0,abs(dx)-40))
                elif self.contact:
                    self.x += self.facing*min(4.0,max(0,abs(dx)-40))
                    if opp.alt>0 and self.alt>0:self.alt=opp.alt
            elif cfg and self.contact and not m.slot.startswith('air_'):
                self.alt=max(0.0,self.alt-9.0)
        if self.data.id == "mui_goku" and opp is not None:
            from characters.mui_video import RUSHES, BEAM_PHASE, ORB_PHASE
            if m.slot in RUSHES and f < m.startup + m.active:
                idx = max(0, (f-m.startup)//max(1,m.rehit))
                dx = opp.x-self.x
                self.facing = 1 if dx >= 0 else -1
                self.vx = 0
                # Arrancada e perseguição apenas dentro do alcance do golpe.
                if f < m.startup or self.contact:
                    target_gap = 38 if idx < BEAM_PHASE.get(m.slot,999) and idx < ORB_PHASE.get(m.slot,999) else 66
                    self.x += self.facing * min(max(0,abs(dx)-target_gap), 34 if f<m.startup else 15)
                if m.slot.startswith("air_") and self.contact:
                    self.vy=0
                if f < m.startup and f % 2 == 0:
                    match.events.append({"type":"mui_blue_trail","x0":self.x-self.facing*66,"x1":self.x,"y":GROUND_Y-self.alt-42,"dir":self.facing})
        if self.data.id == "kakashi" and opp is not None and m.slot in ("sk","f_sk","air_sk") and f < m.startup+m.active:
            dx=opp.x-self.x
            self.facing=1 if dx>=0 else -1
            self.vx=0
            if f>=4 and (f<m.startup or self.contact):
                self.x+=self.facing*min(max(0,abs(dx)-35),34 if f<m.startup else 12)
            if f>=4 and f%3==0:
                match.events.append({"type":"mui_blue_trail","x0":self.x-self.facing*54,"x1":self.x,"y":GROUND_Y-self.alt-42,"dir":self.facing})
        # Preserve the existing character-specific concentration techniques (S+O).
        if self.data.id in ("baki", "bills", 'iwan', 'helles', 'mosco', 'quitela', 'arak', 'champa', 'liquiir', 'sidra', 'rumoosh', 'belmod', 'giin', "whis", "vados", "awamo", "sour", "camparri", "cognac", "cukatail", "korn", "mojito", "kusu", "marcarita", "martinu", "obito", "tobi", "tobi_guerra", "aizen", "aizen_tybw", "luffy_gear5", "kakashi", "hashirama", "tobirama", "hiruzen", "gaara", "jiraiya", "neji", "hinata", "might_guy", "deidara", "gojo", "tanjiro", "zenitsu", "kaigaku", "inosuke", "nezuko", "tomioka", "shinobu", "rengoku") and m.slot == "cr_sk" and m.startup <= f < m.startup+m.active:
            self.energy = min(MAX_ENERGY, self.energy + settings.KI_CHARGE_RATE * SIM_DT)
        if self.data.id in ("megumi", "sukuna_shinjuku") and m.slot == "f_sp" and opp is not None:
            if 3 <= f < m.startup:
                dx = opp.x - self.x
                self.facing = 1 if dx >= 0 else -1
                self.vx = 0
                self.x += self.facing * min(max(0, abs(dx)-24), 34)
                self.alt = 0
            elif f == m.startup:
                self.vx = 0
        if self.data.id in ("megumi", "sukuna_shinjuku") and m.slot == "f_ult" and opp is not None and f < m.startup+5:
            dx = opp.x-self.x
            self.facing = 1 if dx>=0 else -1
            self.x += self.facing*min(max(0,abs(dx)-35),18)
        if (self.contact or m.slot == "sk" or normal_chain(m.slot)) and f >= max(4, m.startup // 2) and self._try_cancel(match):
            return
        self.move_t += 1
        if self.move_t >= m.total:
            if getattr(m, "spawn_clone", False):
                cnt = max(1, int(getattr(m, "clone_count", 1)))
                for c_idx in range(1, cnt + 1):
                    cx = self.x + self.facing * (28 * c_idx)
                    cy = GROUND_Y - self.alt - 34
                    match.events.append({"type": "clone_smoke", "x": cx, "y": cy})
                if not hasattr(match, "_active_clone_boxes"):
                    match._active_clone_boxes = []
                match._active_clone_boxes.append([16, self, m, cx, float(self.alt), self.facing, False])
            if self.grabbing:
                match.release_throw(self)
            self._end_move()

        if getattr(self.data, "id", "") == "naruto_mk2" and getattr(m, "mk2_kurama_barrage", False) and opp is not None:
            if f >= m.startup and (f - m.startup) % 4 == 0 and f < m.startup + m.active:
                match.events.append({
                    "type": "mk2_kurama_barrage_fx",
                    "x": opp.x,
                    "y": GROUND_Y - getattr(opp, "alt", 0.0) - 40.0,
                    "dir": self.facing,
                    "final": (f + 4 >= m.startup + m.active),
                })
        if getattr(self.data, "id", "") == "uryu" and m is not None:
            if getattr(m, "uryu_triple_seq", False) and m.projectile is not None:
                if f in (m.startup + 3, m.startup + 6):
                    match.spawn_projectile(self, m.projectile)
            if getattr(m, "uryu_triple_heights", False) and m.projectile is not None:
                if f in (m.startup + 2, m.startup + 4):
                    from copy import copy as _cp_p
                    p_hi = _cp_p(m.projectile)
                    p_hi.vy = -140.0 if f == m.startup + 2 else 140.0
                    match.spawn_projectile(self, p_hi)
            if getattr(m, "uryu_flurry_barrage", False) and m.projectile is not None:
                if f > m.startup and f <= m.startup + 12 and (f - m.startup) % 3 == 0:
                    match.spawn_projectile(self, m.projectile)
            if getattr(m.projectile or object(), "uryu_licht_rain", False) and f >= m.startup and f <= m.startup + 14 and f % 3 == 0:
                from copy import copy as _cp_lr
                import random as _rng_lr
                p_lr = _cp_lr(m.projectile)
                p_lr.spawn = (_rng_lr.uniform(-35.0, 95.0), -18.0)
                p_lr.vy = 390.0
                p_lr.speed = _rng_lr.uniform(-45.0, 45.0)
                match.spawn_projectile(self, p_lr)
        if getattr(self.data, "id", "") == "luffy_snakeman" and m is not None and opp is not None:
            sl_snt = getattr(m, "slot", "")
            if self.hit_done or self.contact:
                self.sn_limb_stopped = True
            if not getattr(self, "sn_limb_stopped", False):
                self.sn_target_dx = max(56.0, min(1280.0, abs(opp.x - self.x) + 26.0))
                self.sn_target_dy = max(-220.0, min(220.0, (getattr(opp, "alt", 0.0) - self.alt)))
            if sl_snt in ("sp", "sk", "ult", "f_sp", "f_sk", "f_ult", "cr_sp", "cr_ult", "air_sp", "air_sk", "air_ult", "throw", "sk_ult", "air_sk_ult", "air_sp_ult") and f >= m.startup and (f - m.startup) % 4 == 0 and f < m.startup + m.active:
                is_last_s = (f + 4 >= m.startup + m.active)
                match.events.append({
                    "type": "sn_vfx",
                    "slot": sl_snt,
                    "x": self.x,
                    "y": GROUND_Y - self.alt - 42.0,
                    "ground_y": GROUND_Y,
                    "tx": opp.x,
                    "ty": GROUND_Y - getattr(opp, "alt", 0.0) - 42.0,
                    "dir": self.facing,
                    "final": is_last_s,
                })
        if getattr(self.data, "id", "") == "luffy_gear4" and m is not None and opp is not None:
            sl_bmt = getattr(m, "slot", "")
            if self.hit_done or self.contact:
                self.bm_limb_stopped = True
            if not getattr(self, "bm_limb_stopped", False):
                self.bm_target_dx = max(56.0, min(960.0, abs(opp.x - self.x) + 26.0))
                self.bm_target_dy = max(-220.0, min(220.0, (getattr(opp, "alt", 0.0) - self.alt)))
            if sl_bmt in ("sp", "f_sp", "cr_sp", "air_sp", "sk_ult", "f_ult", "f_sk", "air_sk", "air_sk_ult") and f >= m.startup and (f - m.startup) % 4 == 0 and f < m.startup + m.active:
                is_last_t = (f + 4 >= m.startup + m.active)
                if sl_bmt == "f_ult":
                    self.vy = -120.0 if not is_last_t else 150.0
                match.events.append({
                    "type": "bm_vfx",
                    "slot": sl_bmt,
                    "x": self.x,
                    "y": GROUND_Y - self.alt - 42.0,
                    "ground_y": GROUND_Y,
                    "tx": opp.x,
                    "ty": GROUND_Y - getattr(opp, "alt", 0.0) - 42.0,
                    "dir": self.facing,
                    "final": is_last_t,
                })
        if getattr(self.data, "id", "") in ("naruto", "naruto_adulto") and getattr(m, "naruto_taju_barrage", False) and opp is not None:
            if f >= m.startup and (f - m.startup) % 4 == 0 and f < m.startup + m.active:
                step_t = (f - m.startup) // 4
                side_t = 1 if (step_t % 2 == 0) else -1
                old_tx = self.x
                nx_t = clamp(opp.x + side_t * 36.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                if abs(nx_t - opp.x) < 20.0:
                    nx_t = clamp(opp.x - side_t * 36.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                self.x = nx_t
                self.facing = 1 if opp.x >= self.x else -1
                match.events.append({
                    "type": "naruto_taju_swarm",
                    "adult": self.data.id == "naruto_adulto",
                    "x": opp.x,
                    "y": GROUND_Y - getattr(opp, "alt", 0.0) - 38,
                    "x0": old_tx,
                    "x1": self.x,
                    "dir": self.facing,
                    "final": (f + 4 >= m.startup + m.active),
                })
        if getattr(self.data, "id", "") == "pucci" and getattr(m, "slot", "") == "sp" and m.projectile is not None:
            if f in (m.startup + 4, m.startup + 8):
                match.spawn_projectile(self, m.projectile)
        if getattr(self.data, "id", "") == "polnareff" and getattr(m, "polnareff_armor_off_multi_tp", False) and opp is not None and hasattr(opp, "x"):
            self.trail = max(self.trail, 28)
            self.polnareff_armor_off_timer = max(getattr(self, "polnareff_armor_off_timer", 0), 600)
            if f == m.startup:
                match.events.append({
                    "type": "polnareff_armor_shed",
                    "x": self.x,
                    "y": GROUND_Y - self.alt - 46,
                    "dir": self.facing,
                })
            if f >= m.startup and (f - m.startup) % 4 == 0 and f < m.startup + m.active:
                step_idx = (f - m.startup) // 4
                old_px = self.x
                old_palt = self.alt
                # Alterna ângulos: frente, costas, flanco alto diagonal, costas opostas, frente próxima
                angles_cfg = [
                    (1, 36.0, 0.0),
                    (-1, 38.0, 0.0),
                    (1, 34.0, 44.0),
                    (-1, 36.0, 38.0),
                    (1, 32.0, 0.0),
                    (-1, 34.0, 0.0),
                ]
                side_mul, dist_x, air_h = angles_cfg[step_idx % len(angles_cfg)]
                opp_dir = 1 if getattr(opp, "facing", 1) > 0 else -1
                nx_p = clamp(opp.x + side_mul * opp_dir * dist_x, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                if abs(nx_p - opp.x) < 22.0:
                    nx_p = clamp(opp.x - side_mul * opp_dir * dist_x, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                self.x = nx_p
                self.alt = getattr(opp, "alt", 0.0) + air_h
                self.vy = 0.0
                self.vx = 0.0
                self.facing = 1 if opp.x >= self.x else -1
                match.events.append({
                    "type": "polnareff_speed_slash",
                    "x0": old_px,
                    "y0": GROUND_Y - old_palt - 44,
                    "x1": self.x,
                    "y1": GROUND_Y - self.alt - 44,
                    "tx": opp.x,
                    "ty": GROUND_Y - getattr(opp, "alt", 0.0) - 44,
                    "dir": self.facing,
                    "step": step_idx,
                })
        if getattr(self.data, "id", "") == "hit" and getattr(m, "hit_ult_multi_tp", False) and opp is not None and hasattr(opp, "x"):
            self.trail = max(self.trail, 20)
            if f > 0 and f % 5 == 0 and f < m.startup + m.active:
                old_hx = self.x
                side_alt = 1 if ((f // 5) % 2 == 0) else -1
                back_d = side_alt * (1 if getattr(opp, "facing", 1) > 0 else -1)
                nx_h = clamp(opp.x + back_d * 34.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                if abs(nx_h - opp.x) < 22.0:
                    nx_h = clamp(opp.x - back_d * 34.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                self.x = nx_h
                self.facing = 1 if opp.x >= self.x else -1
                match.events.append({"type": "hit_purple_trail", "x0": old_hx, "x1": self.x, "y": GROUND_Y - self.alt - 42, "dir": self.facing})
    def whiff_throw(self):
        m = self.move
        self.move_t = max(self.move_t, m.total - 22)

    def _teleport(self, opp, offset, match):
        side = 1 if opp.x >= self.x else -1
        old = self.x
        nx = clamp(opp.x + side * offset, WALL_MARGIN, match.stage.width - WALL_MARGIN)
        if abs(nx - opp.x) < 28:
            nx = opp.x - side * offset
        self.x = nx
        self.facing = 1 if opp.x > self.x else -1
        match.events.append({"type": "teleport", "side": self.side, "x0": old, "x1": nx,
                             "y": GROUND_Y - self.alt, "minato": self.data.id == "minato"})

    # ------------------------------------------------------- ground states
    def _st_ground(self, ctrl, opp, match):
        if self.data.rig.get('luffy_pts') and not self.data.rig.get('pts_form') and self.lag<=0 and self.alt<=0 and self._pick_button()=='hv_ult':
            from luffy_pts_evolution import begin,COST
            self._consume('hv','ult')
            if self.energy>=COST:begin(self)
            else:match.events.append({'type':'nometer','side':self.side})
            return
        if self.data.id == "zeus" and not self.data.rig.get("zeus_form") and self.lag <= 0 and self.alt <= 0 and self._pick_button() == "hv_ult":
            from zeus_evolution import begin, COST
            self._consume("hv", "ult")
            if self.energy >= COST: begin(self)
            else: match.events.append({"type":"nometer","side":self.side})
            return
        if self.data.id == "naruto_six_paths" and not self.data.rig.get("six_form") and self.lag<=0 and self.alt<=0 and self._pick_button()=="hv_ult":
            from six_paths_evolution import begin, COST
            self._consume("hv","ult")
            if self.energy>=COST:begin(self)
            else:match.events.append({"type":"nometer","side":self.side})
            return
        if self.data.id == "escanor" and not self.data.rig.get("escanor_form") and self.lag <= 0 and self.alt <= 0 and self._pick_button() == "hv_ult":
            from escanor_evolution import begin, COST
            self._consume("hv", "ult")
            if self.energy >= COST:
                begin(self)
            else:
                match.events.append({"type":"nometer","side":self.side})
            return
        if self.data.id == "deku" and not self.data.rig.get("deku_form") and self.lag <= 0 and self.alt <= 0 and self._pick_button() == "hv_ult":
            from deku_evolution import begin, COST
            self._consume("hv", "ult")
            if self.energy >= COST: begin(self)
            else: match.events.append({"type":"nometer","side":self.side})
            return
        if self.data.id == "kaneki" and self.data.rig.get("kaneki_form",0)<2 and self.lag <= 0 and self.alt <= 0 and self._pick_button() == "hv_ult":
            from kaneki_evolution import begin, COST
            self._consume("hv", "ult")
            if self.energy >= COST: begin(self)
            else: match.events.append({"type":"nometer","side":self.side})
            return
        if self.data.id == "meliodas" and not self.data.rig.get("meliodas_form") and self.lag <= 0 and self.alt <= 0 and self._pick_button() == "hv_ult":
            from meliodas_evolution import begin, COST
            self._consume("hv", "ult")
            if self.energy >= COST:
                begin(self)
            else:
                match.events.append({"type":"nometer","side":self.side})
            return
        if self.data.id == "eren" and self.lag <= 0 and self.alt <= 0 and self._pick_button() == "hv_ult":
            from eren_evolution import begin, COST
            self._consume("hv", "ult")
            if self.data.rig.get("eren_form",0)<2 and self.energy >= COST:
                begin(self)
            else:
                match.events.append({"type":"nometer","side":self.side})
            return
        if self.data.id == "hitsugaya" and self.data.rig.get("hitsugaya_stage",0) < 3 and self.lag <= 0 and self.alt <= 0 and self._pick_button() == "hv_ult":
            from hitsugaya_evolution import begin, COST
            self._consume("hv", "ult")
            if self.energy >= COST:
                begin(self)
            else:
                match.events.append({"type":"nometer","side":self.side})
            return
        self.crouching = self.down
        if self.lag > 0:
            self.lag -= 1
            self.vx = 0.0
            return
        if ctrl.charge and not (ctrl.guard or ctrl.dash or ctrl.up or self.back):
            self.buffer.clear()
            self.dash_req = None
            self.crouching = False
            self.holding_back = False
            self.vx = 0.0
            self.ki_charging = self.energy < MAX_ENERGY
            self.energy = min(MAX_ENERGY, self.energy + settings.KI_CHARGE_RATE * SIM_DT)
            nearest_bar = round(self.energy / settings.KI_PER_BAR) * settings.KI_PER_BAR
            if abs(self.energy-nearest_bar) < 1e-7:
                self.energy = nearest_bar
            return
        if (getattr(self.data, "id", "") == "deku" and not self.data.rig.get("deku_new_sprite")) and self.deku_release_btn is not None:
            rel_b = self.deku_release_btn
            self.deku_release_btn = None
            pct_now = float(getattr(self, "deku_charge_pct", 0.0))
            hk_now = bool(getattr(self, "deku_hitkill_ready", False))
            self.deku_holding_btn = None
            self.deku_charge_pct = 0.0
            self.deku_hitkill_ready = False
            self._normal_charge_release = True
            mv_rel = self._resolve_move(rel_b)
            self._normal_charge_release = False
            if mv_rel is not None and mv_rel.cost <= self.energy:
                if not self._buffered():
                    self.buffer.append((self.t, rel_b))
                self._normal_charge_release = True
                started = self._try_attack(match)
                self._normal_charge_release = False
                if started:
                    was_100 = (pct_now >= 99.9 or hk_now)
                    self.active_smash_mult = 1.0 + (pct_now / 100.0) * (12.0 if rel_b == "lk" else 1.6)
                    self.active_smash_hitkill = hk_now
                    self.active_smash_was_100 = was_100
                    if was_100:
                        self.deku_100_afterglow_ticks = 36
                    return
        if (getattr(self.data, "id", "") == "deku" and not self.data.rig.get("deku_new_sprite")) and self.deku_holding_btn is not None:
            min_h = 20 if self.deku_holding_btn == "lk" else 60
            if self.deku_hold_ticks.get(self.deku_holding_btn, 0) >= min_h:
                self.vx = 0.0
                return
        if self._try_attack(match):
            return
        if self.up:
            self._start_jump()
            return
        if self.dash_req and self.t - self.dash_req[1] <= 4 and not self.down:
            key = self.dash_req[0]
            self.dash_req = None
            self.state, self.state_t = (S_DASH if key == "fwd" else S_BACKDASH), 0
            if self.data.id == "kizaru":
                self.kizaru_dash_origin = self.x
                self.kizaru_dash_direction = self.facing if key == "fwd" else -self.facing
                self.trail = 0  # light replaces ordinary sprite afterimages
                self.vx = 0.0
            else:
                self.trail = 12
            return
        if self.down:
            self.vx = 0.0
        elif self.fwd and not self.back:
            self.vx = self.data.walk_speed * 1.35 * self.facing
        elif self.back and not self.fwd:
            self.vx = -self.data.back_speed * 1.35 * self.facing
        else:
            self.vx = 0.0
        self.walk_phase = (self.walk_phase + abs(self.vx) * SIM_DT / STRIDE) % 1.0

    def _start_jump(self):
        d = self.data
        self.state, self.state_t = S_JUMP, 0
        self.vy = d.jump_velocity * 1.35
        self.alt = 0.01
        self.air_actions = 1
        self.crouching = False
        if self.fwd and not self.back:
            self.vx = d.jump_forward * 1.30 * self.facing
        elif self.back and not self.fwd:
            self.vx = -d.jump_back * 1.30 * self.facing
        else:
            self.vx = 0.0

    def _st_jump(self, ctrl, opp, match):
        if (getattr(self.data, "id", "") == "deku" and not self.data.rig.get("deku_new_sprite")) and self.deku_release_btn is not None:
            rel_b = self.deku_release_btn
            self.deku_release_btn = None
            pct_now = float(getattr(self, "deku_charge_pct", 0.0))
            hk_now = bool(getattr(self, "deku_hitkill_ready", False))
            self.deku_holding_btn = None
            self.deku_charge_pct = 0.0
            self.deku_hitkill_ready = False
            if not self._buffered():
                self.buffer.append((self.t, rel_b))
            if self._try_attack(match):
                was_100 = (pct_now >= 99.9 or hk_now)
                self.active_smash_mult = 1.0 + (pct_now / 100.0) * 1.6
                self.active_smash_hitkill = hk_now
                self.active_smash_was_100 = was_100
                if was_100:
                    self.deku_100_afterglow_ticks = 36
                return
        if (getattr(self.data, "id", "") == "deku" and not self.data.rig.get("deku_new_sprite")) and self.deku_holding_btn is not None:
            min_j = 20 if self.deku_holding_btn == "lk" else 60
            if self.deku_hold_ticks.get(self.deku_holding_btn, 0) >= min_j:
                return
        self._try_attack(match)

    def _st_dash(self, ctrl, opp, match):
        d = self.data
        self.vx = d.dash_speed * 1.35 * self.facing
        if self.state_t >= 8 and self._try_attack(match):
            return
        if self.state_t >= d.dash_frames:
            self.vx = 0.0
            self.state, self.state_t = S_GROUND, 0

    def _st_backdash(self, ctrl, opp, match):
        d = self.data
        k = 1.0 - 0.6 * self.state_t / d.backdash_frames
        self.vx = -d.backdash_speed * 1.35 * k * self.facing
        if self.state_t >= d.backdash_frames:
            self.vx = 0.0
            self.state, self.state_t = S_GROUND, 0

    # ------------------------------------------------------ reaction states
    def _st_hit(self, ctrl, opp, match):
        if getattr(self, "chibaku_trapped", False):
            self.stun = max(self.stun, 10)
            self.vx = 0.0
            self.vy = 0.0
            return
        self.stun -= 1
        if self.stun <= 0:
            self._recover()

    _st_block = _st_hit

    def _recover(self):
        self.state, self.state_t = S_GROUND, 0
        self.crouching = False
        self.vx = 0.0

    def _st_knockdown(self, ctrl, opp, match):
        if self.state_t >= KNOCKDOWN_FRAMES:
            self.state, self.state_t = S_GETUP, 0

    def _st_getup(self, ctrl, opp, match):
        if self.state_t >= GETUP_FRAMES:
            self._recover()

    def _st_thrown(self, ctrl, opp, match):
        a = self.grabbed_by
        if a is None:
            self._recover()
            return
        self.x = a.x + a.facing * 30
        self.facing = -a.facing
        if self.state_t <= TECH_WINDOW and self._pick_button() == "throw":
            self._consume("lp", "lk")
            match.tech_throw(a, self)

    # ---------------------------------------------------- reaction entries
    def _drop_grab(self):
        if self.grabbing is not None:
            self.grabbing.grabbed_by = None
            if self.grabbing.state == S_THROWN:
                self.grabbing._recover()
            self.grabbing = None

    def enter_hit(self, stun, crouch):
        self.guard_lock = settings.GUARD_RECOVERY_TICKS + 1
        if ultimate_active(self):
            return
        self._drop_grab()
        self.ki_charging = False
        self.state, self.state_t = S_HIT, 0
        self.stun, self.crouching, self.move = stun, crouch, None
        self.vx = 0.0

    def enter_block(self, stun, crouch):
        self.ki_charging = False
        self.state, self.state_t = S_BLOCK, 0
        self.stun, self.block_crouch, self.crouching, self.move = stun, crouch, crouch, None
        self.vx = 0.0

    def launch(self, vx, vy, dead=False):
        self.guard_lock = settings.GUARD_RECOVERY_TICKS + 1
        if not dead and ultimate_active(self):
            return
        self._drop_grab()
        self.ki_charging = False
        self.state, self.state_t = S_AIRHIT, 0
        self.vx, self.vy = vx, vy
        self.alt = max(self.alt, 0.01)
        self.crouching, self.move, self.dead = False, None, dead

    def take_throw(self, attacker):
        self.state, self.state_t = S_THROWN, 0
        self.grabbed_by = attacker
        self.crouching, self.move = False, None
        self.vx = self.push = 0.0

    # ------------------------------------------------------------- physics
    def _physics(self, match):
        d = self.data
        if getattr(self, "chibaku_trapped", False):
            self.vx = 0.0
            self.vy = 0.0
            self.alt = max(12.0, self.alt)
        elif self.alt > 0 or self.vy > 0:
            purple_fly = self.state == S_ATTACK and self.move and getattr(self.move, "frieza_purple_flight", False)
            hovering = self.state == S_ATTACK and self.move and (self.move.hover_air or getattr(self.move, "slot", "") == "air_sk_ult")
            if purple_fly:
                self.vy = 0.0
            elif hovering:
                self.vx = 0.0
                self.vy = 0.0
            else:
                grav = d.gravity
                if self.state == S_ATTACK and self.move and self.move_t < self.move.startup:
                    grav *= 0.15 if getattr(self.move, "legacy_cost", self.move.cost) >= MAX_ENERGY else 0.45
                self.vy -= grav * SIM_DT
                self.alt += self.vy * SIM_DT
                if self.alt <= 0:
                    self.alt, self.vy = 0.0, 0.0
                    self._on_land(match)
        self.x += (self.vx + self.push) * SIM_DT
        self.push = approach(self.push, 0.0, PUSH_FRICTION * SIM_DT)
        self.x = clamp(self.x, *getattr(match.stage, "fighter_bounds", (WALL_MARGIN, match.stage.width - WALL_MARGIN)))
        if self.trail > 0:
            self.trail -= 1
        if getattr(self, "time_stop_timer", 0) > 0 and getattr(self, "time_stop_frozen_opp", False):
            self.vx = 0.0
            self.vy = 0.0
            self.push = 0.0
            if not ultimate_active(self):
                self.move = None
            self.buffer.clear()
        if self.tsukuyomi_timer > 0:
            self.tsukuyomi_timer -= 1
            if not ultimate_active(self):
                self.tsukuyomi_crucified = True
                self.vx = 0.0
                self.vy = 0.0
                self.push = 0.0
                self.move = None
                self.buffer.clear()
                if self.state not in (S_KO,):
                    self.state = S_HIT
                    self.stun = max(self.stun, 4)
        else:
            self.tsukuyomi_crucified = False
        if getattr(self, "god_paralyze_timer", 0) > 0:
            self.god_paralyze_timer -= 1
            if not ultimate_active(self):
                self.vx = 0.0
                self.vy = 0.0
                self.push = 0.0
                self.move = None
                self.buffer.clear()
                if self.state not in (S_KO,):
                    self.state = S_HIT
                    self.stun = max(self.stun, 4)
        if self.unlimited_void_timer > 0:
            self.unlimited_void_timer -= 1
            if not ultimate_active(self):
                self.vx = 0.0
                self.vy = 0.0
                self.push = 0.0
                self.move = None
                self.buffer.clear()
                if self.state not in (S_KO,):
                    self.state = S_HIT
                    self.stun = max(self.stun, 4)

    def _on_land(self, match):
        s = self.state
        match.events.append({"type": "land", "x": self.x, "heavy": s == S_AIRHIT})
        if s == S_JUMP:
            self.state, self.state_t, self.lag, self.vx = S_GROUND, 0, 2, 0.0
        elif s == S_ATTACK:
            if getattr(self.data, "id", "") in ("luffy_gear4", "luffy_snakeman") and self.move and self.move.slot == "air_sk_ult":
                from attacks import Projectile, ProjectileData
                kkg_boom = ProjectileData(
                    name="Explosão King Kong Gun Aéreo",
                    damage=165,
                    speed=0.0,
                    size=(210, 128),
                    spawn=(0, 0),
                    lifetime=42,
                    power=10,
                    kind="ball",
                    colors=((255, 225, 240), (225, 28, 56)),
                    g4_king_kong_boom=True,
                    hitstun=42,
                    blockstun=28,
                    knockback=400,
                    hitstop=18,
                    knockdown=True,
                    launch=(390, 340),
                    spark="ultimate",
                    shake=1.35,
                    flash=True,
                )
                match.projectiles.append(Projectile(self, kkg_boom, self.x + self.facing * 26.0, GROUND_Y - 40.0, self.facing))
                match.events.append({"type": "luffy_haoshoku", "x": self.x + self.facing * 26.0, "y": GROUND_Y - 40.0, "dir": self.facing})
            if getattr(self.data, "id", "") == "luffy" and not self.data.rig.get("luffy_base_rework") and self.move and self.move.slot == "air_sp_ult":
                from attacks import Projectile, ProjectileData
                blast_d = ProjectileData(
                    name="Explosão Red Roc Aéreo",
                    damage=145,
                    speed=0.0,
                    size=(180, 110),
                    spawn=(0, 0),
                    lifetime=38,
                    power=10,
                    kind="ball",
                    colors=((255, 245, 200), (255, 70, 25)),
                    luffy_red_roc_explosion=True,
                    hitstun=38,
                    blockstun=26,
                    knockback=360,
                    hitstop=16,
                    knockdown=True,
                    launch=(350, 320),
                    spark="ultimate",
                    shake=1.25,
                    flash=True,
                )
                match.projectiles.append(Projectile(self, blast_d, self.x + self.facing * 22.0, GROUND_Y - 36.0, self.facing))
                match.events.append({"type": "luffy_haoshoku", "x": self.x + self.facing * 22.0, "y": GROUND_Y - 36.0, "dir": self.facing})
            if ultimate_active(self):
                self.vx = 0.0
                return
            self.lag = self.move.land_lag if self.move else 4
            self.move = None
            self.state, self.state_t, self.vx = S_GROUND, 0, 0.0
        elif s == S_AIRHIT:
            self.vx = 0.0
            self.state, self.state_t = (S_KO if self.dead else S_KNOCKDOWN), 0
            self.push = 0.0

    # --------------------------------------------------------------- misc
    def set_win(self):
        if self.state not in (S_KO,):
            self.state, self.state_t, self.vx, self.push = S_WIN, 0, 0.0, 0.0
            self.crouching, self.move = False, None

    def anim_info(self):
        """Retorna (nome, frames_no_estado, u) para o animador."""
        s, t = self.state, self.state_t
        if s == S_ATTACK and self.move:
            if getattr(self.data, "id", "") in ("vegetto_base", "vegetto_ssj", "vegetto_blue") and self.move.slot == "sk":
                return "vegetto_crossed_kicks", t, phase_u(self.move, max(0, self.move_f))
            return self.move.slot, t, phase_u(self.move, max(0, self.move_f))
        if (getattr(self.data, "id", "") == "deku" and not self.data.rig.get("deku_new_sprite")) and getattr(self, "deku_charging_punch", False) and s in (S_GROUND, S_JUMP):
            u_ch = min(1.0, float(getattr(self, "deku_charge_pct", 0.0)) / 100.0)
            return "punch_charge", t, u_ch
        if s == S_GROUND:
            if self.lag > 0 or self.crouching:
                return "crouch", t, 0.0
            if self.vx * self.facing > 1:
                return "walk_f", t, self.walk_phase
            if self.vx * self.facing < -1:
                return "walk_b", t, 1.0 - self.walk_phase
            return "idle", self.t, 0.0
        if s == S_JUMP:
            return ("jump_up" if self.vy > 0 else "jump_down"), t, 0.0
        if s == S_BLOCK:
            return ("block_crouch" if self.block_crouch else "block_stand"), t, 0.0
        if s == S_HIT:
            return ("hit_crouch" if self.crouching else "hit_stand"), t, 0.0
        if s in (S_AIRHIT, S_THROWN):
            return "airhit", t, 0.0
        if s == S_KNOCKDOWN:
            return "knockdown", t, 0.0
        if s == S_GETUP:
            return "getup", t, min(1.0, t / float(GETUP_FRAMES))
        if s == S_INTRO:
            intro_total = max(1, int(getattr(settings, "INTRO_FRAMES", 95)) - 1)
            return "intro", t, min(1.0, t / float(intro_total))
        if s == S_KO:
            return "knockdown", t, 0.0
        if s == S_WIN:
            return "win", t, 0.0
        if s == S_DASH:
            return "dash", t, 0.0
        if s == S_BACKDASH:
            return "backdash", t, 0.0
        return "idle", self.t, 0.0

def luffy_air_ult_fist_world_pos(attacker, opp=None):
    return Fighter._luffy_air_ult_fist_world_pos(attacker, opp)


def luffy_air_sk_barrage_fists(attacker, opp=None):
    return Fighter._luffy_air_sk_barrage_fists(attacker, opp)


def luffy_air_sk_ult_barrage_fists(attacker, opp=None):
    return Fighter._luffy_air_sk_ult_barrage_fists(attacker, opp)

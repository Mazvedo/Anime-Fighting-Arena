import random
import math
"""Resolução de golpes: colisão hitbox x hurtbox, bloqueio, dano, combos,
arremessos e projéteis. Puro (sem pygame)."""
import settings
from ki import combat_gain, drain_on_hit
from settings import COMBO_SCALE, JUGGLE_LIMIT, GROUND_Y, WALL_MARGIN
from geometry import Box, clamp
from player import (S_GROUND, S_BLOCK, S_HIT, S_AIRHIT, S_ATTACK, S_THROWN,
                    S_DASH, S_BACKDASH, ultimate_active)

THROWABLE = (S_GROUND, S_DASH, S_BACKDASH, S_ATTACK)


def can_block(d, info):
    if getattr(d, "guard_lock", 0) > 0:
        return False, False
    if d.state == S_BLOCK:
        crouch = d.block_crouch
    elif d.state == S_GROUND and d.holding_back and d.lag == 0:
        crouch = d.down
    else:
        return False, False
    if info.level == "low" and not crouch:
        return False, crouch
    if info.level == "overhead" and crouch:
        return False, crouch
    return True, crouch


def at_wall(match, f, direction):
    lo, hi = match.limits()
    return f.x <= lo + 1 if direction < 0 else f.x >= hi - 1


def _sasuke_apply_lion_barrage_hit(match, a, d, m, pt, direction):
    if getattr(getattr(a, "data", None), "id", "") != "sasuke_kid" or not getattr(m, "sasuke_lion_barrage", False):
        return False
    f_now = getattr(a, "move_f", getattr(a, "move_t", 0))
    is_final_slam = (f_now >= 25) or (f_now + getattr(m, "rehit", 6) >= getattr(m, "startup", 4) + getattr(m, "active", 34))
    if not is_final_slam:
        _apply(match, a, d, m, pt, direction, launch=None, knockdown=False, melee=True)
        d.push = 0.0
        d.vx = 0.0
        if f_now < 8:
            d.alt = max(float(d.alt), 36.0)
            d.vy = max(float(d.vy), 140.0)
        else:
            d.alt = max(float(d.alt), 48.0)
            d.vy = 20.0
    else:
        _apply(match, a, d, m, pt, direction, launch=(190.0, -520.0), knockdown=True, melee=True)
        d.vy = -520.0
        match.events.append({
            "type": "sasuke_lion_slam_ground",
            "x": d.x,
            "y": GROUND_Y,
            "dir": direction,
        })
    return True


def _megumi_try_shadow_counter(match, d, a, pt, direction):
    if getattr(getattr(d, "data", None), "id", "") != "megumi":
        return False
    if d.state != S_ATTACK or d.move is None or not getattr(d.move, "megumi_shadow_counter", False):
        return False
    if getattr(d, "megumi_counter_triggered", False):
        return True
    d.megumi_counter_triggered = True
    d.invuln = max(getattr(d, "invuln", 0), 18)
    old_x = d.x
    back_d = 1 if getattr(a, "facing", 1) > 0 else -1
    d.x = clamp(a.x + back_d * 42.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
    d.facing = 1 if a.x >= d.x else -1
    match.events.append({
        "type": "megumi_shikigami_vfx",
        "slot": "throw_counter",
        "x": d.x,
        "y": GROUND_Y - d.alt,
        "tx": a.x,
        "ty": GROUND_Y - a.alt,
        "x0": old_x,
        "dir": d.facing,
    })
    _apply(match, d, a, d.move, (a.x, GROUND_Y - a.alt - 34.0), d.facing,
           launch=d.move.launch, knockdown=d.move.knockdown, melee=True)
    return True


def _sasuke_try_sharingan_counter(match, d, a, pt, direction):
    if getattr(getattr(d, "data", None), "id", "") != "sasuke_kid":
        return False
    if d.state != S_ATTACK or d.move is None or not getattr(d.move, "sasuke_sharingan_counter", False):
        return False
    if getattr(d, "sasuke_counter_triggered", False):
        return True
    d.sasuke_counter_triggered = True
    d.invuln = max(getattr(d, "invuln", 0), 18)
    old_x = d.x
    step_dir = 1 if a.x >= d.x else -1
    d.x = max(28.0, min(match.stage.width - 28.0, a.x - step_dir * 38.0))
    d.facing = 1 if a.x >= d.x else -1
    match.events.append({
        "type": "sasuke_sharingan_afterimage",
        "x0": old_x,
        "x1": d.x,
        "y": GROUND_Y - d.alt - 34.0,
        "dir": d.facing,
    })
    _apply(match, d, a, d.move, (a.x, GROUND_Y - a.alt - 34.0), d.facing,
           launch=d.move.launch, knockdown=d.move.knockdown, melee=True)
    return True


def _luffy_try_kenbunshoku_dodge(match, d, a, pt, direction):
    if getattr(getattr(d, "data", None), "id", "") not in ("luffy", "luffy_onigashima", "luffy_dressrosa", "luffy_wano", "luffy_gear4", "luffy_snakeman"):
        return False
    if getattr(d, "luffy_kenbunshoku_timer", 0) <= 0:
        return False
    d.luffy_kenbunshoku_timer = 0
    d.luffy_kenbunshoku_dodged = True
    old_x = d.x
    step_dir = -1 if (a.x >= d.x) else 1
    d.x = max(28.0, min(match.stage.width - 28.0, d.x + step_dir * 34.0))
    d.facing = 1 if a.x >= d.x else -1
    match.events.append({
        "type": "luffy_kenbunshoku",
        "x": d.x,
        "y": GROUND_Y - d.alt - 48,
        "dir": d.facing,
        "dodge": True,
        "x0": old_x,
    })
    return True


def _mui_try_auto_dodge(match, d, a, pt, direction):
    from characters.god_duo import DODGE
    chance = DODGE.get(getattr(getattr(d, "data", None), "id", ""))
    if chance is None:
        return False
    if d.state not in (S_GROUND, S_DASH, S_BACKDASH, S_ATTACK):
        return False
    if getattr(d, "mui_dodge_invuln", 0) > 0:
        return True
    # Passiva disponível continuamente; a invulnerabilidade de 16 ticks
    # é a duração da esquiva atual, não um intervalo de recarga.
    if random.random() < chance:
        d.mui_dodge_invuln = 16
        if d.data.id in ("obito", "tobi", "tobi_guerra"):
            # Kamui: phase in place, no automatic teleport or counter.
            d.mui_counter_ready = False
            match.events.append({"type":"obito_phase", "x":d.x,"y":GROUND_Y-d.alt-40})
            return True
        d.mui_counter_ready = True
        d.mui_counter_timer = 40
        d.trail = max(d.trail, 24)
        d.mui_blue_trail_timer = max(getattr(d, "mui_blue_trail_timer", 0), 26)
        old_x = d.x
        stage_w = getattr(getattr(match, "stage", None), "width", 1280)
        use_back_tp = (a is not None and hasattr(a, "x")) and (random.random() < 0.52)
        if use_back_tp:
            d.mui_dodge_mode = "back_tp"
            back_dir = 1 if getattr(a, "facing", 1) > 0 else -1
            nx = clamp(a.x + back_dir * 46.0, WALL_MARGIN, stage_w - WALL_MARGIN)
            if abs(nx - a.x) < 28.0:
                nx = clamp(a.x - back_dir * 46.0, WALL_MARGIN, stage_w - WALL_MARGIN)
            d.x = nx
            d.facing = 1 if a.x >= d.x else -1
        else:
            d.mui_dodge_mode = "pendulum"
            shift_dir = -direction if direction != 0 else (-1 if d.facing > 0 else 1)
            d.x = clamp(d.x + shift_dir * 38.0, WALL_MARGIN, stage_w - WALL_MARGIN)
            if a is not None and hasattr(a, "x"):
                d.facing = 1 if a.x >= d.x else -1
        match.events.append({"type": "teleport", "side": d.side, "x0": old_x, "x1": d.x,
                             "y": GROUND_Y - d.alt})
        match.events.append({"type": "mui_blue_trail", "x0": old_x, "x1": d.x,
                             "y": GROUND_Y - d.alt - 38, "dir": d.facing})
        return True
    return False


def resolve(match):
    pairs = [(a, match.opponent(a, a.active_hitbox())) for a in match.fighters if a.health > 0]
    for a, d in pairs:
        if a.throw_pending:
            a.throw_pending = False
            _try_throw(match, a, d)
    _projectile_clashes(match)
    hits = []
    for a, d in pairs:
        if a.state == S_ATTACK and getattr(getattr(a, "data", None), "id", "") == "luffy_snakeman" and a.move and getattr(a.move, "slot", "") == "air_sk_ult":
            _rh_ol = max(2, int(getattr(a.move, "rehit", 2) or 2))
            if a.hit_done and (a.move_f - getattr(a, "last_hit_f", -999)) >= _rh_ol:
                a.hit_done = False
        if a.state != S_ATTACK or a.hitstop > 0 or d.invulnerable:
            continue
        box = a.active_hitbox()
        if box is None:
            continue
        for hb in d.hurtboxes():
            if box.overlaps(hb):
                hits.append((a, d, box.overlap_center(hb)))
                break

    for a, d in pairs:
        if getattr(getattr(a, "data", None), "id", "") == "luffy_snakeman" and a.state == S_ATTACK and a.hitstop <= 0 and not d.invulnerable and a.move is not None:
            m_sn = a.move
            slot_sn = getattr(m_sn, "slot", "")
            # J e K (e variações) não esticam o braço: usam apenas a hitbox curta padrão
            if slot_sn.startswith("combo_") or slot_sn in ("lp", "lk", "sk", "f_sk", "air_sk_ult", "f_lp", "f_lk", "cr_lp", "cr_lk", "air_lp", "air_lk"):
                continue
            dir_sn = 1 if a.facing >= 0 else -1
            from player import snakeman_li_arm_state, snakeman_lo_arm_state, snakeman_defined_path_arm_state

            if slot_sn == "f_ult":
                from player import snakeman_ld_zigzag_arm_state
                _, (fist_wx, fist_wy), going_out_ld, prog_ld, _, passed_enemy = snakeman_ld_zigzag_arm_state(a, d)
                ld_hits = int(getattr(a, "sn_ld_hits_done", 0) or 0)
                if a.move_f <= m_sn.startup + 1:
                    ld_hits = 0
                    a.sn_ld_hits_done = 0
                arm_hb = Box(fist_wx - 92.0, fist_wy - 92.0, 184.0, 184.0)
                if going_out_ld and ld_hits == 0 and passed_enemy:
                    pt_hit1 = (d.x, GROUND_Y - d.alt - d.data.stand_h * 0.48)
                    if not _luffy_try_kenbunshoku_dodge(match, d, a, pt_hit1, dir_sn) and not _mui_try_auto_dodge(match, d, a, pt_hit1, dir_sn):
                        _apply(match, a, d, m_sn, pt_hit1, dir_sn,
                               launch=None, knockdown=False, melee=True)
                        match.events.append({"type": "snakeman_ld_huge_white_explosion", "x": pt_hit1[0], "y": pt_hit1[1], "dir": dir_sn})
                        a.sn_ld_hits_done = 1
                        a.hit_done = True
                        a.last_hit_f = a.move_f
                        a.contact = True
                        if d.health > 0 and d.state != "ko":
                            a.sn_grapple_target = d
                            d.push = 0.0
                            d.vx = 0.0
                            d.vy = 0.0
                elif going_out_ld and ld_hits == 1 and prog_ld >= 0.90:
                    pt_hit2 = (d.x, GROUND_Y - d.alt - d.data.stand_h * 0.48)
                    if not _luffy_try_kenbunshoku_dodge(match, d, a, pt_hit2, dir_sn) and not _mui_try_auto_dodge(match, d, a, pt_hit2, dir_sn):
                        _apply(match, a, d, m_sn, pt_hit2, dir_sn,
                               launch=m_sn.launch, knockdown=m_sn.knockdown, melee=True)
                        match.events.append({"type": "snakeman_ld_huge_white_explosion", "x": pt_hit2[0], "y": pt_hit2[1], "dir": dir_sn})
                        a.sn_ld_hits_done = 2
                        a.hit_done = True
                        a.last_hit_f = a.move_f
                        a.contact = True
                continue

            if slot_sn in ("ult", "air_ult"):
                from player import snakeman_l_arm_state
                _, (fist_wx, fist_wy), going_out, prog, _, _ = snakeman_l_arm_state(a, d)
                arm_hb = Box(fist_wx - 64.0, fist_wy - 64.0, 128.0, 128.0)
                if not a.hit_done and ((going_out and prog >= 0.55) or not going_out):
                    for hb in d.hurtboxes():
                        if arm_hb.overlaps(hb) or (going_out and prog >= 0.90):
                            pt_hit = arm_hb.overlap_center(hb) if arm_hb.overlaps(hb) else (d.x, GROUND_Y - d.alt - d.data.stand_h * 0.48)
                            if not _luffy_try_kenbunshoku_dodge(match, d, a, pt_hit, dir_sn) and not _mui_try_auto_dodge(match, d, a, pt_hit, dir_sn):
                                _apply(match, a, d, m_sn, pt_hit, dir_sn,
                                       launch=m_sn.launch, knockdown=m_sn.knockdown, melee=True)
                                match.events.append({"type": "snakeman_l_white_explosion", "x": pt_hit[0], "y": pt_hit[1], "dir": dir_sn})
                                a.hit_done = True
                                a.last_hit_f = a.move_f
                                a.contact = True
                            break
                continue

            if slot_sn == "sk_ult":
                from player import snakeman_lo_arm_state
                _, (fist_wx, fist_wy), going_out, prog = snakeman_lo_arm_state(a, d)
                arm_hb = Box(fist_wx - 72.0, fist_wy - 72.0, 144.0, 144.0)
                if not a.hit_done and ((going_out and prog >= 0.55) or not going_out):
                    for hb in d.hurtboxes():
                        if arm_hb.overlaps(hb) or (going_out and prog >= 0.88):
                            pt_hit = arm_hb.overlap_center(hb) if arm_hb.overlaps(hb) else (d.x, GROUND_Y - d.alt - d.data.stand_h * 0.48)
                            if not _luffy_try_kenbunshoku_dodge(match, d, a, pt_hit, dir_sn) and not _mui_try_auto_dodge(match, d, a, pt_hit, dir_sn):
                                _apply(match, a, d, m_sn, pt_hit, dir_sn,
                                       launch=m_sn.launch, knockdown=m_sn.knockdown, melee=True)
                                a.hit_done = True
                                a.last_hit_f = a.move_f
                                a.contact = True
                            break
                continue

            if slot_sn == "air_sp_ult":
                from player import snakeman_air_il_web_arms
                web_state = snakeman_air_il_web_arms(a, d)
                if not a.hit_done and web_state.get("all_converged", False):
                    pt_w_hit = web_state.get("target", (d.x, GROUND_Y - d.alt - d.data.stand_h * 0.48))
                    if not _luffy_try_kenbunshoku_dodge(match, d, a, pt_w_hit, dir_sn) and not _mui_try_auto_dodge(match, d, a, pt_w_hit, dir_sn):
                        _apply(match, a, d, m_sn, pt_w_hit, dir_sn,
                               launch=m_sn.launch, knockdown=m_sn.knockdown, melee=True)
                        match.events.append({"type": "snakeman_air_wind_blast", "x": pt_w_hit[0], "y": pt_w_hit[1], "dir": dir_sn})
                        a.hit_done = True
                        a.last_hit_f = a.move_f
                        a.contact = True
                continue

            if slot_sn in ("sp_ult", "air_sp_ult"):
                _, (fist_wx, fist_wy), going_out, prog = snakeman_li_arm_state(a, d)
                arm_hb = Box(fist_wx - 64.0, fist_wy - 64.0, 128.0, 128.0)
                if not a.hit_done and ((going_out and prog >= 0.55) or not going_out):
                    for hb in d.hurtboxes():
                        if arm_hb.overlaps(hb) or (going_out and prog >= 0.88):
                            pt_hit = arm_hb.overlap_center(hb) if arm_hb.overlaps(hb) else (d.x, GROUND_Y - d.alt - d.data.stand_h * 0.48)
                            if not _luffy_try_kenbunshoku_dodge(match, d, a, pt_hit, dir_sn) and not _mui_try_auto_dodge(match, d, a, pt_hit, dir_sn):
                                _apply(match, a, d, m_sn, pt_hit, dir_sn,
                                       launch=None, knockdown=False, melee=True)
                                a.hit_done = True
                                a.last_hit_f = a.move_f
                                a.contact = True
                                if d.health > 0 and d.state != "ko":
                                    a.sn_grapple_target = d
                                    d.push = 0.0
                                    d.vx = 0.0
                                    d.vy = 0.0
                            break
                continue

            if a.move_f < m_sn.startup:
                continue
            if getattr(getattr(a, "data", None), "id", "") == "luffy" and getattr(m_sn, "slot", "") == "air_sk":
                if a.move_f >= m_sn.startup:
                    from player import luffy_air_sk_barrage_fists
                    rehit_gap = m_sn.rehit if getattr(m_sn, "rehit", 0) > 0 else 3
                    can_strike_now = (getattr(a, "last_hit_f", -999) < 0) or ((a.move_f - getattr(a, "last_hit_f", -999)) >= rehit_gap)
                    if can_strike_now:
                        fists_b = luffy_air_sk_barrage_fists(a, d)
                        hit_b = False
                        for fwx_b, fwy_b, _ in fists_b:
                            hb_fist = Box(fwx_b - 22.0, fwy_b - 22.0, 44.0, 44.0)
                            for hb_d in d.hurtboxes():
                                if hb_fist.overlaps(hb_d):
                                    pt_b = hb_fist.overlap_center(hb_d)
                                    if not _luffy_try_kenbunshoku_dodge(match, d, a, pt_b, dir_sn) and not _mui_try_auto_dodge(match, d, a, pt_b, dir_sn):
                                        last_h = (a.move_f + rehit_gap >= m_sn.startup + m_sn.active)
                                        _apply(match, a, d, m_sn, pt_b, dir_sn,
                                               launch=m_sn.launch if last_h else None,
                                               knockdown=m_sn.knockdown and last_h, melee=True)
                                        if not last_h:
                                            d.push = 0.0
                                            d.vx = 0.0
                                            d.vy = 0.0
                                        a.hit_done = True
                                        a.last_hit_f = a.move_f
                                        a.contact = True
                                    hit_b = True
                                    break
                            if hit_b:
                                break
                continue

            if getattr(getattr(a, "data", None), "id", "") == "luffy" and getattr(m_sn, "slot", "") == "air_sk_ult":
                if a.move_f >= m_sn.startup:
                    from player import luffy_air_sk_ult_barrage_fists
                    rehit_gap = m_sn.rehit if getattr(m_sn, "rehit", 0) > 0 else 3
                    can_strike_now = (getattr(a, "last_hit_f", -999) < 0) or ((a.move_f - getattr(a, "last_hit_f", -999)) >= rehit_gap)
                    if can_strike_now:
                        fists_gb = luffy_air_sk_ult_barrage_fists(a, d)
                        hit_gb = False
                        for fwx_g, fwy_g, _, rad_g in fists_gb:
                            hb_gb = Box(fwx_g - rad_g, fwy_g - rad_g, rad_g * 2.0, rad_g * 2.0)
                            for hb_d in d.hurtboxes():
                                if hb_gb.overlaps(hb_d):
                                    pt_g = hb_gb.overlap_center(hb_d)
                                    if not _luffy_try_kenbunshoku_dodge(match, d, a, pt_g, dir_sn) and not _mui_try_auto_dodge(match, d, a, pt_g, dir_sn):
                                        last_h = (a.move_f + rehit_gap >= m_sn.startup + m_sn.active)
                                        _apply(match, a, d, m_sn, pt_g, dir_sn,
                                               launch=m_sn.launch if last_h else None,
                                               knockdown=m_sn.knockdown and last_h, melee=True)
                                        match.events.append({"type": "luffy_do_white_ring_blast", "x": pt_g[0], "y": pt_g[1], "dir": dir_sn})
                                        if not last_h:
                                            d.push = 0.0
                                            d.vx = 0.0
                                            d.vy = 0.0
                                        a.hit_done = True
                                        a.last_hit_f = a.move_f
                                        a.contact = True
                                    hit_gb = True
                                    break
                            if hit_gb:
                                break
                continue

            if getattr(getattr(a, "data", None), "id", "") == "luffy" and getattr(m_sn, "slot", "") in ("air_ult", "air_sp_ult"):
                if not a.hit_done and a.move_f >= m_sn.startup:
                    from player import luffy_air_ult_fist_world_pos
                    fist_wx, fist_wy, _ = luffy_air_ult_fist_world_pos(a, d)
                    fist_box = Box(fist_wx - 108.0, fist_wy - 108.0, 216.0, 216.0)
                    for hb_d in d.hurtboxes():
                        if fist_box.overlaps(hb_d):
                            pt_au = fist_box.overlap_center(hb_d)
                            if not _luffy_try_kenbunshoku_dodge(match, d, a, pt_au, dir_sn) and not _mui_try_auto_dodge(match, d, a, pt_au, dir_sn):
                                _apply(match, a, d, m_sn, pt_au, dir_sn,
                                       launch=m_sn.launch, knockdown=m_sn.knockdown, melee=True)
                                match.events.append({"type": "luffy_L_colossal_blast", "x": pt_au[0], "y": pt_au[1], "dir": dir_sn})
                                a.hit_done = True
                                a.last_hit_f = a.move_f
                                a.contact = True
                            break
                continue
            if slot_sn == "sp":
                if a.move_f < m_sn.startup:
                    continue
                from player import snakeman_i_rain_12_arms
                rain_arms_c = snakeman_i_rain_12_arms(a, d).get("arms", [])
                rehit_gap = m_sn.rehit if getattr(m_sn, "rehit", 0) > 0 else 4
                can_strike_now = (getattr(a, "last_hit_f", -999) < 0) or ((a.move_f - getattr(a, "last_hit_f", -999)) >= rehit_gap)
                if can_strike_now:
                    for arm_c in rain_arms_c:
                        if arm_c.get("alpha", 0.0) <= 0.15:
                            continue
                        fwx_c, fwy_c = arm_c["fist"]
                        hb_c = Box(fwx_c - 18.0, fwy_c - 18.0, 36.0, 36.0)
                        hit_this = False
                        for hb_d in d.hurtboxes():
                            if hb_c.overlaps(hb_d):
                                pt_c = hb_c.overlap_center(hb_d)
                                if not _luffy_try_kenbunshoku_dodge(match, d, a, pt_c, dir_sn) and not _mui_try_auto_dodge(match, d, a, pt_c, dir_sn):
                                    _apply(match, a, d, m_sn, pt_c, dir_sn, launch=None, knockdown=False, melee=True)
                                    d.push = 0.0
                                    d.vx = 0.0
                                    d.vy = 0.0
                                    a.hit_done = True
                                    a.last_hit_f = a.move_f
                                    a.contact = True
                                hit_this = True
                                break
                        if hit_this:
                            break
                continue
            _, (fist_wx, fist_wy), going_out, prog = snakeman_defined_path_arm_state(a, d)
            # Hitbox pequena centrada exatamente na bolinha da mão (fist_wx, fist_wy)
            arm_hb = Box(fist_wx - 18.0, fist_wy - 18.0, 36.0, 36.0)
            rehit_gap = m_sn.rehit if getattr(m_sn, "rehit", 0) > 0 else 10
            can_strike_now = (getattr(a, "last_hit_f", -999) < 0) or ((a.move_f - getattr(a, "last_hit_f", -999)) >= rehit_gap)
            opp_cx = d.x
            opp_cy = GROUND_Y - d.alt - d.data.stand_h * 0.48
            dist_to_opp = math.hypot(fist_wx - opp_cx, fist_wy - opp_cy)
            # Só acerta quando a bolinha da mão chega mesmo no adversário (nunca antes de chegar)
            fist_reached = (going_out and prog >= 0.94) or (dist_to_opp <= 32.0)
            if can_strike_now and fist_reached:
                for hb in d.hurtboxes():
                    if arm_hb.overlaps(hb) or dist_to_opp <= 24.0:
                        pt_hit = arm_hb.overlap_center(hb)
                        if not _luffy_try_kenbunshoku_dodge(match, d, a, pt_hit, dir_sn) and not _mui_try_auto_dodge(match, d, a, pt_hit, dir_sn):
                            last_h = (getattr(m_sn, "rehit", 0) <= 0) or (a.move_f + m_sn.rehit >= m_sn.startup + m_sn.active)
                            _apply(match, a, d, m_sn, pt_hit, dir_sn,
                                   launch=m_sn.launch if last_h else None,
                                   knockdown=m_sn.knockdown and last_h, melee=True)
                            a.hit_done = True
                            a.last_hit_f = a.move_f
                            a.contact = True
                        break

    for a, d, pt in hits:
        if any(getattr(f,"edo_owner",None) is not None and f.health<=0 for f in (a,d)): continue
        if getattr(getattr(a, "data", None), "id", "") == "luffy_snakeman" and a.move and getattr(a.move, "slot", "") in ("sp_ult", "air_sp_ult", "sk_ult"):
            continue
        if _luffy_try_kenbunshoku_dodge(match, d, a, pt, a.facing):
            continue
        if _mui_try_auto_dodge(match, d, a, pt, a.facing):
            continue
        if getattr(getattr(d, "data", None), "id", "") == "pucci_lua_nova":
            if getattr(d, "pucci_counter_ready", False):
                d.pucci_counter_ready = False
                old_px = d.x
                back_s = 1 if getattr(a, "facing", 1) > 0 else -1
                nx_p = clamp(a.x + back_s * 42.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                if abs(nx_p - a.x) < 24.0:
                    nx_p = clamp(a.x - back_s * 42.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                d.x = nx_p
                d.facing = 1 if a.x >= d.x else -1
                match.events.append({"type": "pucci_illusion_clone", "x": old_px, "y": GROUND_Y - d.alt, "dir": -d.facing})
                match.events.append({"type": "teleport", "side": d.side, "x0": old_px, "x1": d.x, "y": GROUND_Y - d.alt})
                from attacks import AttackData
                riposte_cn = AttackData(
                    name="Counter Speed / Contra-ataque Gravitacional",
                    startup=1, active=6, recovery=10,
                    damage=148, hitbox=(14, 68, 94, 28), level="mid",
                    hitstun=26, blockstun=16, knockback=270, hitstop=12,
                    knockdown=True, launch=(290, 250), spark="heavy", shake=0.65,
                )
                _apply(match, d, a, riposte_cn, (a.x, GROUND_Y - a.alt - 46), d.facing,
                       launch=(290, 250), knockdown=True, melee=True)
                continue
            if getattr(d, "mih_evolved", False) and random.random() < 0.60:
                old_mx = d.x
                shift_m = -1 if (a.x >= d.x) else 1
                d.x = clamp(d.x + shift_m * 38.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                d.facing = 1 if a.x >= d.x else -1
                d.trail = max(d.trail, 24)
                match.events.append({"type": "teleport", "side": d.side, "x0": old_mx, "x1": d.x, "y": GROUND_Y - d.alt})
                continue

        if getattr(getattr(d, "data", None), "id", "") == "pucci" and getattr(d, "pucci_counter_ready", False):
            d.pucci_counter_ready = False
            old_px = d.x
            back_s = 1 if getattr(a, "facing", 1) > 0 else -1
            nx_p = clamp(a.x + back_s * 42.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
            if abs(nx_p - a.x) < 24.0:
                nx_p = clamp(a.x - back_s * 42.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
            d.x = nx_p
            d.facing = 1 if a.x >= d.x else -1
            a.pucci_disc_landed_type = disc_type
            match.events.append({"type": "pucci_illusion_clone", "x": old_px, "y": GROUND_Y - d.alt, "dir": -d.facing})
            match.events.append({"type": "teleport", "side": d.side, "x0": old_px, "x1": d.x, "y": GROUND_Y - d.alt})
            from attacks import AttackData
            riposte_p = AttackData(
                name="Contra-ataque Ilusório",
                startup=1, active=6, recovery=10,
                damage=146, hitbox=(14, 68, 92, 28), level="mid",
                hitstun=26, blockstun=16, knockback=265, hitstop=12,
                knockdown=True, launch=(285, 225), spark="heavy", shake=0.65,
            )
            _apply(match, d, a, riposte_p, (a.x, GROUND_Y - a.alt - 46), d.facing,
                   launch=(285, 225), knockdown=True, melee=True)
            continue

        if getattr(getattr(d, "data", None), "id", "") == "polnareff" and getattr(d, "polnareff_counter_ready", False):
            d.polnareff_counter_ready = False
            d.facing = 1 if a.x >= d.x else -1
            match.events.append({"type": "block", "x": pt[0], "y": pt[1], "dir": -d.facing, "heavy": True})
            match.events.append({"type": "super", "side": d.side, "x": d.x, "y": GROUND_Y - d.alt - 46})
            from attacks import AttackData
            riposte_info = AttackData(
                name="Contra-ataque do Espadachim",
                startup=1, active=6, recovery=10,
                damage=148, hitbox=(14, 68, 96, 28), level="mid",
                hitstun=26, blockstun=16, knockback=270, hitstop=12,
                knockdown=True, launch=(290, 230), spark="heavy", shake=0.65,
            )
            _apply(match, d, a, riposte_info, (a.x, GROUND_Y - a.alt - 46), d.facing,
                   launch=(290, 230), knockdown=True, melee=True)
            continue

        m = a.move
        if m is None or a.state != S_ATTACK:
            continue
        move_f = a.move_f
        last = m.rehit <= 0 or move_f + m.rehit >= m.startup + m.active
        if not _sasuke_apply_lion_barrage_hit(match, a, d, m, pt, a.facing):
            info = m
            if (a.data.rig.get('luffy_base_rework') or a.data.rig.get('luffy_pts')) and m.rehit>0:
                from dataclasses import replace
                info=replace(m,knockback=m.knockback if last else 0,block_knockback=m.block_knockback if last else 0,hitstop=8 if last else 0,shake=.8 if last else .1,flash=last and m.cost>=50,spark='ultimate' if last and m.cost>=50 else 'medium',luffy_haoshoku=last and m.luffy_haoshoku)
            if a.data.id == 'jonathan' and m.rehit > 0:
                from dataclasses import replace
                info = replace(m, knockback=m.knockback if last else 0,
                               block_knockback=m.block_knockback if last else 0,
                               hitstop=8 if last else 0,
                               spark='heavy' if last else 'light',
                               shake=.5 if last else .04)
            if a.data.id == "mui_goku" and m.rehit > 0:
                from dataclasses import replace
                info = replace(m, knockback=m.knockback if last else 8,
                               hitstop=9 if last else 1, shake=.85 if last else .13,
                               spark="heavy" if last else "medium")
            if a.data.id in ("baki", "bills", 'iwan', 'helles', 'mosco', 'quitela', 'arak', 'champa', 'liquiir', 'sidra', 'rumoosh', 'belmod', 'giin', "whis", "vados", "awamo", "sour", "camparri", "cognac", "cukatail", "korn", "mojito", "kusu", "marcarita", "martinu", "obito", "tobi", "tobi_guerra", "aizen", "aizen_tybw", "luffy_gear5", "kakashi", "jotaro", "josuke", "dio") and m.rehit > 0:
                from dataclasses import replace
                info = replace(m, knockback=m.knockback if last else 5, hitstop=7 if last else 1, shake=.75 if last else .12, spark="heavy" if last else "light")
            if a.data.id in ('josuke','giorno','jolyne','johnny','gappy','kira','diavolo','naruto_kid','sasuke_kid','sasuke_cs2','naruto_one_tail','sakura','tsunade','shikamaru','itachi','hidan','kakuzu','kisame','sasori','konan','orochimaru','shisui','sasuke','ichigo','ichigo_tybw','byakuya','grimmjow','yoruichi','urahara','orihime','yhwach','renji','zaraki') and m.rehit>0:
                from dataclasses import replace
                info=replace(info,knockback=m.knockback if last else 0,hitstop=8 if last else 0,spark='ultimate' if last and m.cost>=75 else 'light',flash=last and m.cost>=75)
            if a.data.id == "jotaro" and m.slot == "hv_ult":
                from dataclasses import replace
                if not getattr(a, "jotaro_155_started", False):
                    a.jotaro_155_started = True
                    ts_ticks = 320
                    a.time_stop_max_sec = max(getattr(a, "time_stop_max_sec", 0.0), ts_ticks / 60.0)
                    d.time_stop_max_sec = max(getattr(d, "time_stop_max_sec", 0.0), ts_ticks / 60.0)
                    a.time_stop_timer = max(getattr(a, "time_stop_timer", 0), ts_ticks)
                    d.time_stop_timer = max(getattr(d, "time_stop_timer", 0), ts_ticks)
                    a.time_stop_frozen_opp = False
                    d.time_stop_frozen_opp = True
                    d.vx = d.vy = d.push = 0.0
                    if not ultimate_active(d):
                        d.move = None
                    d.buffer.clear()
                    match.events.append({
                        "type": "projectile",
                        "x": a.x + a.facing * 18,
                        "y": pt[1] - 6,
                        "dir": a.facing,
                        "kind": "ball",
                        "colors": ((255,255,255),(220,220,220)),
                        "time_stop": True,
                        "time_stop_jotaro": True,
                        "time_stop_ticks": ts_ticks,
                    })
                info = replace(info, hitstop=7 if last else 0, knockback=m.knockback if last else 0,
                               damage=m.damage*4 if last else m.damage, flash=last,
                               spark="ultimate" if last else "light", shake=.85 if last else .08)
                if last:
                    a.time_stop_timer = d.time_stop_timer = 0
                    d.time_stop_frozen_opp = False
                    a.jotaro_155_started = False
                    match.events.append({"type":"jotaro_time_resume"})
            if a.data.id == "adam" and m.rehit > 0:
                from dataclasses import replace
                # Barragem segura o adversário perto até o golpe final.
                info = replace(m, knockback=m.knockback if last else 18,
                               hitstop=8 if last else 1, shake=0.85 if last else 0.12,
                               spark="heavy" if last else "light", flash=False)
            if a.data.id in ("megumi", "sukuna_shinjuku") and m.slot == "f_ult" and not last:
                from dataclasses import replace
                info = replace(m, knockback=12, hitstop=3, spark="medium", shake=.25)
            if a.data.id in ('neji','hinata','gojo','tanjiro','zenitsu','kaigaku','nezuko','tomioka','shinobu','rengoku','uzui','tokito','mitsuri','gyomei','sanemi','obanai','yoriichi','kokushibo','douma','akaza','hantengu','gyokko','gyutaro','muzan') and m.rehit > 0:
                from dataclasses import replace
                info = replace(m, knockback=m.knockback if last else 0, hitstop=8 if last else 0, spark='heavy' if last else 'light', shake=.6 if last else .08)
            if a.data.id in ('rock_lee','might_guy'):
                if a.data.id=='might_guy':
                    from characters.might_guy import spec
                else:
                    from lee_supers import spec
                if spec(m.slot):
                    from dataclasses import replace
                    info = replace(m, knockback=m.knockback if last else 0, hitstop=8 if last else 1, spark='heavy' if last else 'light', shake=.85 if last else .12)
                    if not can_block(d,info)[0]:
                        match.events.append({'type':'lee_super_hit','x':pt[0],'y':pt[1],'dir':a.facing,'final':last})
            _apply(match, a, d, info, pt, a.facing, launch=m.launch if last else None,
                   knockdown=m.knockdown and last, melee=True)
            if a.data.id == 'jonathan' and m.rehit > 0 and not last and d.health > 0 and not ultimate_active(d):
                d.vx = d.vy = d.push = 0.0
                if m.slot in ('sp_ult','il_ult') and move_f-m.startup == 60:
                    d.stun = max(d.stun, 23)
                if d.alt > 0 or a.alt > 0:
                    d.alt = max(1., a.alt)
                    d.state = S_AIRHIT
                    d.juggle = 0
            if a.data.id in ("mui_goku", "baki", "bills", 'iwan', 'helles', 'mosco', 'quitela', 'arak', 'champa', 'liquiir', 'sidra', 'rumoosh', 'belmod', 'giin', "whis", "vados", "awamo", "sour", "camparri", "cognac", "cukatail", "korn", "mojito", "kusu", "marcarita", "martinu", "obito", "tobi", "tobi_guerra", "aizen", "aizen_tybw", "luffy_gear5", "kakashi", "jotaro", "dio") and m.rehit > 0 and not last and d.state == S_AIRHIT and d.health > 0:
                d.alt = max(1.0, a.alt)
                d.vx, d.vy, d.push, d.juggle = 0.0, 0.0, 0.0, 0
            if a.data.id in ('neji','hinata','gojo','tanjiro','zenitsu','kaigaku','nezuko','tomioka','shinobu','rengoku','uzui','tokito','mitsuri','gyomei','sanemi','obanai','yoriichi','kokushibo','douma','akaza','hantengu','gyokko','gyutaro','muzan','josuke','giorno','jolyne','johnny','gappy','kira','diavolo','naruto_kid','sasuke_kid','sasuke_cs2','naruto_one_tail','sakura','tsunade','shikamaru','itachi','hidan','kakuzu','kisame','sasori','konan','orochimaru','shisui','sasuke','ichigo','ichigo_tybw','byakuya','grimmjow','yoruichi','urahara','orihime','yhwach','renji','zaraki') and m.rehit > 0 and not last and d.health>0 and not ultimate_active(d) and not can_block(d,info)[0]:
                d.vx=d.vy=d.push=0.0
                if a.alt>0 or d.alt>0:
                    d.alt=max(1.,a.alt);d.state=S_AIRHIT;d.juggle=0
                    if a.data.id=='nezuko' and m.hover_air:
                        a.alt=d.alt=max(24.,a.alt)
            if a.data.id in ('rock_lee','might_guy') and not last and d.health>0 and not ultimate_active(d):
                if a.data.id=='might_guy':
                    from characters.might_guy import spec
                else:
                    from lee_supers import spec
                cfg=spec(m.slot)
                if cfg and not can_block(d,info)[0]:
                    d.push=d.vx=d.vy=0.0
                    q=max(0.,min(1.,(move_f-m.startup)/max(1,m.active-1)))
                    style=cfg[7] if a.data.id=='might_guy' else cfg[-1]
                    if style in ('cross','rise','meteor','whirl'):
                        height=(105 if style in ('cross','meteor') else 76)*math.sin(math.pi*q*.94)
                        a.alt=max(0.,height)
                    elif style in ('fall','aircross','airmeteor','airwheel'):
                        origin=getattr(a,'lee_start_alt',a.alt)
                        a.alt=max(1.,origin*(1-q*.86)+(25*math.sin(math.pi*q) if style=='aircross' else 0))
                    if a.alt>0 or d.alt>0:
                        d.alt=max(1.0,a.alt);d.state=S_AIRHIT;d.juggle=0
            if a.data.id == "jotaro" and m.slot == "hv_ult" and not last and d.health > 0 and not ultimate_active(d) and not can_block(d, info)[0]:
                # The second half of the sequence raises the opponent faster and higher.
                rise = max(0.0, min(1.0, (move_f - m.startup - 132) / 96.0))
                d.alt = max(0.0, rise * 38.0)
                if rise > 0:
                    d.state = S_AIRHIT
                d.vx = d.vy = d.push = 0.0
            if (a.data.id == "adam" and m.slot in ("air_hv", "air_sk_ult") and not last
                    and d.state == S_AIRHIT and d.health > 0):
                # Mantém o alvo na altura da barragem até a finalização.
                d.alt = max(1.0, a.alt)
                d.vx, d.vy, d.push = 0.0, 15.0, 0.0
                d.juggle = 0
        a.hit_done = True
        a.last_hit_f = move_f
        a.contact = True

    for p in match.projectiles:
        if p.dead or (getattr(p.owner,"edo_owner",None) is not None and p.owner.health<=0):
            p.dead=True
            continue
        d = match.projectile_target(p)
        if getattr(p.data, "megumi_trunk_water_jet", False):
            p.jet_target_x = float(d.x)
            p.jet_target_y = float(GROUND_Y - d.alt - (getattr(d.data, "stand_h", 64) * 0.45))
        if getattr(p.data, "gojo_domain", False):
            d.unlimited_void_timer = max(d.unlimited_void_timer, 360)
        if getattr(p.data, "chibaku_tensei", False):
            target_alt = max(20.0, GROUND_Y - p.y)
            if p.life > 1 and not d.invulnerable and not ultimate_active(d):
                d.chibaku_trapped = True
                if not p.rock_formed:
                    d.x += (p.x - d.x) * 0.14
                    d.alt += (target_alt - d.alt) * 0.09
                    d.vx = 0.0
                    d.vy = 0.0
                    if d.state not in (S_HIT, S_AIRHIT):
                        d.enter_hit(16, False)
                    # Forma a esfera mais cedo para ficar visível e fiel ao golpe.
                    if (abs(d.x - p.x) <= 28.0 and abs(d.alt - target_alt) <= 28.0) or p.age >= 10:
                        p.rock_formed = True
                else:
                    d.x = p.x
                    d.alt = target_alt
                    d.vx = 0.0
                    d.vy = 0.0
                    if d.state not in (S_HIT, S_AIRHIT):
                        d.enter_hit(16, False)
            elif p.life <= 2:
                d.chibaku_trapped = False
                if not d.invulnerable:
                    ex_dmg = int(getattr(p.data, "chibaku_explode_damage", 120))
                    dealt = min(d.health, ex_dmg)
                    d.health = max(0, d.health - ex_dmg)
                    combat_gain(p.owner, match.tick, dealt)
                    combat_gain(d, match.tick, dealt, receiving=True)
                    d.guard_lock = settings.GUARD_RECOVERY_TICKS + 1
                    p.owner.stats["hits"] += 1
                    p.owner.stats["damage"] += ex_dmg
                    d.launch(p.facing * 360.0, 290.0, dead=(d.health <= 0))
                    match.events.append({"type": "hit", "x": p.x, "y": p.y, "dir": p.facing,
                                         "strength": "ultimate", "shake": 1.2, "flash": True, "dead": (d.health <= 0), "chibaku_stone": True, "chibaku_final": True})
        if getattr(p.data, "chibaku_tensei", False) and getattr(p, "rock_formed", False) and p.life > 2 and not d.invulnerable:
            if p.can_hit():
                pulse_dmg = max(1, int(p.data.damage))
                dealt = min(d.health, pulse_dmg)
                d.health = max(0, d.health - pulse_dmg)
                combat_gain(p.owner, match.tick, dealt)
                combat_gain(d, match.tick, dealt, receiving=True)
                d.guard_lock = settings.GUARD_RECOVERY_TICKS + 1
                d.combo_hits += 1
                d.combo_damage += pulse_dmg
                d.combo_by = p.owner
                p.owner.stats["hits"] += 1
                p.owner.stats["damage"] += pulse_dmg
                p.owner.stats["max_combo"] = max(p.owner.stats["max_combo"], d.combo_hits)
                d.enter_hit(16, False)
                d.hitstop = 4
                match.events.append({"type": "hit", "x": p.x, "y": p.y, "dir": p.facing,
                                     "strength": "heavy", "shake": 0.45, "flash": False, "dead": (d.health <= 0), "chibaku_stone": True})
                if getattr(p.data, "sukuna_fuga", False) and not getattr(p, "fuga_pillar_spawned", False):
                    p.fuga_pillar_spawned = True
                    from attacks import ProjectileData, Projectile
                    v_pillar_data = ProjectileData(
                        name="Fuga Vertical Pillar",
                        damage=95,
                        speed=0.0,
                        size=(110, 420),
                        spawn=(0, 0),
                        lifetime=42,
                        power=10,
                        kind="beam",
                        colors=((255, 250, 200), (255, 85, 20)),
                        fire_blast=True,
                        sukuna_fuga_vertical_pillar=True,
                        rehit=7,
                        hitstun=26,
                        blockstun=18,
                        knockback=240,
                        block_knockback=210,
                        hitstop=5,
                        knockdown=True,
                        launch=(260, 420),
                        spark="ultimate",
                        shake=1.35,
                        flash=True,
                        scaling_floor=0.65,
                        chip=0.20,
                    )
                    vp_x = d.x
                    vp_y = GROUND_Y - 190
                    vp_proj = Projectile(p.owner, v_pillar_data, vp_x, vp_y, p.facing)
                    vp_proj.is_continuous_beam = True
                    vp_proj.cur_len = 360.0
                    match.projectiles.append(vp_proj)
                p.last_hit_age = p.age
            continue
        if p.data.name in ('gojo:blue_pull','gojo:blue_max') and not d.invulnerable:
            dx_p=p.x-d.x
            if abs(dx_p)<p.data.size[0]*.9 and abs(dx_p)>5:
                d.x += max(-5.,min(5.,dx_p*.13))
        if getattr(p.data, "pull_strength", 0.0) > 0 and not d.invulnerable:
            dx_p = p.x - d.x
            if abs(dx_p) > 8.0:
                d.x += (1.0 if dx_p > 0 else -1.0) * min(abs(dx_p), p.data.pull_strength * settings.SIM_DT)
            if p.y < GROUND_Y - 18 and d.alt < (GROUND_Y - p.y) - 10:
                d.alt += min(24.0, (GROUND_Y - p.y - d.alt) * 0.12)
        if getattr(p.data, "gojo_domain", False):
            d.unlimited_void_timer = max(d.unlimited_void_timer, 360)
            if not ultimate_active(d):
                d.vx = 0.0
                d.vy = 0.0
                d.push = 0.0
                d.move = None
                d.buffer.clear()
                if d.state not in ("ko",):
                    d.state = S_HIT
                    d.stun = max(d.stun, 8)
            if p.age > 0 and p.age % 24 == 0 and d.health > 0:
                tick_dmg = max(1, int(p.data.damage))
                dealt = min(d.health, tick_dmg)
                d.health = max(0, d.health - tick_dmg)
                combat_gain(p.owner, match.tick, dealt)
                combat_gain(d, match.tick, dealt, receiving=True)
                d.guard_lock = settings.GUARD_RECOVERY_TICKS + 1
                d.combo_hits = max(1, d.combo_hits + 1)
                d.combo_damage += tick_dmg
                d.combo_by = p.owner
                p.owner.stats["hits"] += 1
                p.owner.stats["damage"] += tick_dmg
                p.owner.stats["max_combo"] = max(p.owner.stats["max_combo"], d.combo_hits)
                match.events.append({"type": "hit", "x": d.x, "y": GROUND_Y - d.alt - 42, "dir": p.facing,
                                     "strength": "light", "shake": 0.12, "flash": False, "dead": (d.health <= 0)})
        if getattr(p.data, "tsukuyomi_domain", False):
            d.tsukuyomi_timer = max(getattr(d, "tsukuyomi_timer", 0), 480)
            d.tsukuyomi_crucified = True
            if not ultimate_active(d):
                d.vx = 0.0
                d.vy = 0.0
                d.push = 0.0
                d.move = None
                d.buffer.clear()
                if d.state not in ("ko",):
                    d.state = S_HIT
                    d.stun = max(d.stun, 8)
            if p.age > 0 and p.age % 24 == 0 and d.health > 0:
                tick_dmg = max(1, int(p.data.damage))
                dealt = min(d.health, tick_dmg)
                d.health = max(0, d.health - tick_dmg)
                combat_gain(p.owner, match.tick, dealt)
                combat_gain(d, match.tick, dealt, receiving=True)
                d.guard_lock = settings.GUARD_RECOVERY_TICKS + 1
                d.combo_hits = max(1, d.combo_hits + 1)
                d.combo_damage += tick_dmg
                d.combo_by = p.owner
                p.owner.stats["hits"] += 1
                p.owner.stats["damage"] += tick_dmg
                p.owner.stats["max_combo"] = max(p.owner.stats["max_combo"], d.combo_hits)
                match.events.append({"type": "hit", "x": d.x, "y": GROUND_Y - d.alt - 42, "dir": p.facing,
                                     "strength": "heavy", "shake": 0.25, "flash": False, "dead": (d.health <= 0)})
        if not p.can_hit() or d.invulnerable:
            continue
        pb = p.box()
        dodged_proj = False
        for hb in d.hurtboxes():
            if pb.overlaps(hb):
                if _megumi_try_shadow_counter(match, d, p.owner, pb.overlap_center(hb), p.facing) or _sasuke_try_sharingan_counter(match, d, p.owner, pb.overlap_center(hb), p.facing) or _luffy_try_kenbunshoku_dodge(match, d, p.owner, pb.overlap_center(hb), p.facing) or _mui_try_auto_dodge(match, d, p.owner, pb.overlap_center(hb), p.facing):
                    dodged_proj = True
                break
        if dodged_proj:
            continue
        for hb in d.hurtboxes():
            if pb.overlaps(hb):
                is_cont = p.data.rehit > 0
                last = (not is_cont) or (p.life <= p.data.rehit + (0 if p.data.name.startswith(("g5:","dio:roller:")) else 2))
                prev_mult = getattr(p.owner, "active_smash_mult", 1.0)
                prev_hk = getattr(p.owner, "active_smash_hitkill", False)
                if getattr(p, "deku_smash_mult", 1.0) > 1.0:
                    p.owner.active_smash_mult = p.deku_smash_mult
                if getattr(p, "deku_smash_hitkill", False):
                    p.owner.active_smash_hitkill = True
                if getattr(p.data, "megumi_hold", False):
                    p.megumi_captured = not can_block(d, p.data)[0]
                info = p.data
                gojo_field = p.data.name in ('gojo:blue_pull','gojo:blue_max','gojo:fusion')
                if gojo_field:
                    from dataclasses import replace
                    from characters.gojo import spec
                    cfg=spec(getattr(p,'gojo_slot',''))
                    limit=cfg[2] if cfg else (9 if p.data.name.endswith('max') else 4)
                    p.gojo_hits=getattr(p,'gojo_hits',0)+1
                    last=p.gojo_hits>=limit
                    info=replace(p.data,knockback=260 if last else 0,hitstop=6 if last else 0,shake=.5 if last else .06)
                    if not last:
                        p.vx=p.vy=0
                        p.life=max(p.life,(limit-p.gojo_hits)*p.data.rehit+3)
                    else:p.dead=True
                if p.data.name.startswith('kisame:'):
                    from dataclasses import replace
                    from characters.kisame import TECH
                    limit=TECH[p.data.name.split(':',2)[2]][1]
                    p.kisame_hits=getattr(p,'kisame_hits',0)+1
                    last=p.kisame_hits>=limit
                    info=replace(p.data,knockback=250 if last else 0,hitstop=5 if last else 0)
                    if not last:
                        p.vx=p.vy=0
                        p.life=max(p.life,(limit-p.kisame_hits)*p.data.rehit+3)
                    else:p.dead=True
                if p.data.name.startswith('sasori:'):
                    from dataclasses import replace
                    from characters.sasori import TECH
                    limit=TECH[p.data.name.split(':',2)[2]][1]
                    p.sasori_hits=getattr(p,'sasori_hits',0)+1
                    last=p.sasori_hits>=limit
                    info=replace(p.data,knockback=250 if last else 0,hitstop=5 if last else 0)
                    if not last:
                        p.vx=p.vy=0
                        p.life=max(p.life,(limit-p.sasori_hits)*p.data.rehit+3)
                    else:p.dead=True
                if p.data.name.startswith('konan:'):
                    from dataclasses import replace
                    from characters.konan import TECH
                    limit=TECH[p.data.name.split(':',2)[2]][1]
                    p.konan_hits=getattr(p,'konan_hits',0)+1
                    last=p.konan_hits>=limit
                    info=replace(p.data,knockback=250 if last else 0,hitstop=5 if last else 0)
                    if not last:
                        p.vx=p.vy=0
                        p.life=max(p.life,(limit-p.konan_hits)*p.data.rehit+3)
                    else:p.dead=True
                if p.data.name.startswith(('ichigo_video:','ichigo_tybw_video:','byakuya_video:','grimmjow_video:','yoruichi_video:','urahara_video:','orihime_video:','yhwach_video:','renji_video:','zaraki_video:')):
                    from dataclasses import replace
                    from characters.ichigo_tybw import count as tybw_count
                    from characters.ichigo_rework import count
                    from characters.byakuya import count as byakuya_count
                    from characters.grimmjow import count as grimm_count
                    from characters.yoruichi import count as yoruichi_count
                    from characters.urahara import count as ura_count
                    from characters.orihime import count as ori_count
                    from characters.yhwach import count as yhw_count
                    from characters.renji import count as renji_count
                    from characters.zaraki import count as zaraki_count
                    limit=(zaraki_count if p.data.name.startswith('zaraki_video:') else renji_count if p.data.name.startswith('renji_video:') else yhw_count if p.data.name.startswith('yhwach_video:') else ori_count if p.data.name.startswith('orihime_video:') else ura_count if p.data.name.startswith('urahara_video:') else yoruichi_count if p.data.name.startswith('yoruichi_video:') else grimm_count if p.data.name.startswith('grimmjow_video:') else byakuya_count if p.data.name.startswith('byakuya_video:') else tybw_count if p.data.name.startswith('ichigo_tybw_video:') else count)(p.data.name)
                    p.ichigo_hits=getattr(p,'ichigo_hits',0)+1
                    last=p.ichigo_hits>=limit
                    info=replace(p.data,knockback=250 if last else 0,hitstop=6 if last else 0)
                    if not last:
                        p.vx=p.vy=0
                        p.life=max(p.life,(limit-p.ichigo_hits)*p.data.rehit+4)
                    else:p.dead=True
                if p.data.name.startswith('ninja_video:'):
                    from dataclasses import replace
                    from characters.ninja_rework import count
                    limit=count(p.data.name)
                    p.ninja_hits=getattr(p,'ninja_hits',0)+1
                    last=p.ninja_hits>=limit
                    info=replace(p.data,knockback=250 if last else 0,hitstop=6 if last else 0)
                    if not last:
                        p.vx=p.vy=0
                        p.life=max(p.life,(limit-p.ninja_hits)*p.data.rehit+4)
                    else:p.dead=True
                if p.data.name.startswith('shisui:'):
                    from dataclasses import replace
                    from characters.shisui import TECH
                    limit=TECH[p.data.name.split(':',2)[2]][1]
                    p.shisui_hits=getattr(p,'shisui_hits',0)+1
                    last=p.shisui_hits>=limit
                    info=replace(p.data,knockback=250 if last else 0,hitstop=5 if last else 0)
                    if not last:
                        p.vx=p.vy=0
                        p.life=max(p.life,(limit-p.shisui_hits)*p.data.rehit+3)
                    else:p.dead=True
                if p.data.name.startswith('orochimaru:'):
                    from dataclasses import replace
                    from characters.orochimaru import TECH
                    limit=TECH[p.data.name.split(':',2)[2]][1]
                    p.orochimaru_hits=getattr(p,'orochimaru_hits',0)+1
                    last=p.orochimaru_hits>=limit
                    info=replace(p.data,knockback=250 if last else 0,hitstop=5 if last else 0)
                    if not last:
                        p.vx=p.vy=0
                        p.life=max(p.life,(limit-p.orochimaru_hits)*p.data.rehit+3)
                    else:p.dead=True
                if p.data.name.startswith('kakuzu:'):
                    from dataclasses import replace
                    from characters.kakuzu import TECH
                    limit=TECH[p.data.name.split(':',2)[2]][1]
                    p.kakuzu_hits=getattr(p,'kakuzu_hits',0)+1
                    last=p.kakuzu_hits>=limit
                    info=replace(p.data,knockback=250 if last else 0,hitstop=5 if last else 0)
                    if not last:
                        p.vx=p.vy=0
                        p.life=max(p.life,(limit-p.kakuzu_hits)*p.data.rehit+3)
                    else:p.dead=True
                if p.data.name.startswith('hidan:'):
                    from dataclasses import replace
                    from characters.hidan import TECH
                    limit=TECH[p.data.name.split(':',2)[2]][1]
                    p.hidan_hits=getattr(p,'hidan_hits',0)+1
                    last=p.hidan_hits>=limit
                    info=replace(p.data,knockback=260 if last else 0,hitstop=6 if last else 0,shake=.55 if last else .08)
                    info.hidan_final=last
                    if not last:
                        p.vx=p.vy=0
                        p.life=max(p.life,(limit-p.hidan_hits)*p.data.rehit+3)
                    else:p.dead=True
                if p.data.name.startswith('itachi_video:'):
                    from dataclasses import replace
                    from characters.itachi import TECH
                    limit=TECH[p.data.name.split(':',2)[2]][1]
                    p.itachi_video_hits=getattr(p,'itachi_video_hits',0)+1
                    last=p.itachi_video_hits>=limit
                    info=replace(p.data,knockback=(0 if p.data.name.split(':')[1]=='moon' else 260) if last else 0,hitstop=6 if last else 0,shake=.55 if last else .08)
                    info.itachi_final=last
                    if not last:
                        p.vx=p.vy=0
                        p.life=max(p.life,(limit-p.itachi_video_hits)*p.data.rehit+3)
                    else:p.dead=True
                if p.data.name.startswith('shikamaru:'):
                    from dataclasses import replace
                    from characters.shikamaru import TECH
                    limit=TECH[p.data.name.split(':',2)[2]][1]
                    p.shikamaru_hits=getattr(p,'shikamaru_hits',0)+1
                    last=p.shikamaru_hits>=limit
                    info=replace(p.data,knockback=260 if last else 0,hitstop=6 if last else 0,shake=.55 if last else .08)
                    if not last:
                        p.vx=p.vy=0
                        p.life=max(p.life,(limit-p.shikamaru_hits)*p.data.rehit+3)
                    else:p.dead=True
                if p.data.name.startswith('tsunade:'):
                    from dataclasses import replace
                    from characters.tsunade import TECH
                    limit=TECH[p.data.name.split(':',2)[2]][1]
                    p.tsunade_hits=getattr(p,'tsunade_hits',0)+1
                    last=p.tsunade_hits>=limit
                    info=replace(p.data,knockback=260 if last else 0,hitstop=6 if last else 0,shake=.55 if last else .08)
                    if not last:
                        p.vx=p.vy=0
                        p.life=max(p.life,(limit-p.tsunade_hits)*p.data.rehit+3)
                    else:p.dead=True
                if p.data.name.startswith('hiruzen:'):
                    from dataclasses import replace
                    from characters.hiruzen import TECH
                    limit=TECH[p.data.name.split(':',2)[2]][2]
                    p.hiruzen_hits=getattr(p,'hiruzen_hits',0)+1
                    last=p.hiruzen_hits>=limit
                    info=replace(p.data,knockback=260 if last else 0,hitstop=6 if last else 0,shake=.55 if last else .08)
                    if not last:
                        p.vx=p.vy=0
                        p.life=max(p.life,(limit-p.hiruzen_hits)*p.data.rehit+3)
                    else:p.dead=True
                if p.data.name.startswith('tobirama:'):
                    from dataclasses import replace
                    from characters.tobirama import WATER
                    limit=WATER[p.data.name.split(':',2)[2]][2]
                    p.tobirama_hits=getattr(p,'tobirama_hits',0)+1
                    last=p.tobirama_hits>=limit
                    info=replace(p.data,knockback=260 if last else 0,hitstop=6 if last else 0,shake=.55 if last else .08)
                    if not last:
                        p.vx=p.vy=0
                        p.life=max(p.life,(limit-p.tobirama_hits)*p.data.rehit+3)
                    else:p.dead=True
                if p.data.name.startswith("dio:roller:"):
                    from dataclasses import replace
                    info = replace(p.data, damage=p.data.damage*4 if last else p.data.damage, spark="ultimate" if last else "light", shake=.9 if last else .10, flash=last, knockback=190 if last else 0)
                if p.data.name.startswith('guy:'):
                    from dataclasses import replace
                    info=replace(p.data,knockback=340 if last else 0,shake=.85 if last else .10,hitstop=8 if last else 0)
                    if not can_block(d,info)[0]:
                        pt=pb.overlap_center(hb)
                        match.events.append({'type':'lee_super_hit','x':pt[0],'y':pt[1],'dir':p.facing,'final':last})
                if p.data.name.startswith('gojo:') and not p.data.gojo_domain:
                    px,py=pb.overlap_center(hb)
                    match.events.append({'type':'gojo_energy_impact','x':px,'y':py,'style':p.data.name.split(':',1)[1],'final':last})
                _apply(match, p.owner, d, info, pb.overlap_center(hb), p.facing,
                       launch=None if (getattr(p.data, "chibaku_tensei", False) and not last) else (p.data.launch if last else None),
                       knockdown=p.data.knockdown and last, melee=False)
                if p.data.name.startswith(("obito:","tybw:","g5:","kakashi:","hashirama:","gaara:","jiraiya:","tobirama:","hiruzen:","tsunade:","shikamaru:","itachi_video:","hidan:","kakuzu:","kisame:","sasori:","konan:","orochimaru:","shisui:","ninja_video:","ichigo_video:","ichigo_tybw_video:","byakuya_video:","grimmjow_video:","yoruichi_video:","urahara_video:","orihime_video:","yhwach_video:","renji_video:","zaraki_video:")) and is_cont and not last and d.state == S_AIRHIT and d.health > 0:
                    d.alt = max(40.0 if p.data.name.startswith("g5:") else 20.0 if p.data.name.startswith(("tybw:","gaara:","jiraiya:")) else 1.0, d.alt)
                    d.vx, d.vy, d.push, d.juggle = 0.0, 0.0, 0.0, 0
                if p.data.name.startswith(('itachi_video:','kakuzu:','kisame:','sasori:','konan:','orochimaru:','shisui:','ninja_video:','ichigo_video:','ichigo_tybw_video:','byakuya_video:','grimmjow_video:','yoruichi_video:','urahara_video:','orihime_video:','yhwach_video:','renji_video:','zaraki_video:')) and is_cont and not last and d.health>0 and not ultimate_active(d) and not can_block(d,info)[0]:
                    d.vx=d.vy=d.push=0.0
                    if d.alt>0:
                        d.alt=max(1.,GROUND_Y-p.y-44);d.state=S_AIRHIT;d.juggle=0
                if p.data.name.startswith('deidara:') and is_cont and not last and d.health>0 and not ultimate_active(d) and not can_block(d,info)[0]:
                    d.vx=d.vy=d.push=0.0
                    d.juggle=0
                    if d.alt>0 or p.owner.alt>0:
                        d.alt=max(18.0, GROUND_Y-p.y-40);d.state=S_AIRHIT
                if p.data.name.startswith('guy:') and is_cont and not last and d.health>0 and not ultimate_active(d) and not can_block(d,info)[0]:
                    d.vx=d.vy=d.push=0.0
                    if p.owner.alt>0 or d.alt>0:
                        d.alt=max(1.0,GROUND_Y-p.y-58);d.state=S_AIRHIT;d.juggle=0
                if gojo_field and not last and not can_block(d,info)[0]:
                    d.vx=d.vy=d.push=0.0
                    if d.alt>0:
                        d.alt=max(1.,GROUND_Y-p.y-40);d.state=S_AIRHIT;d.juggle=0
                p.owner.active_smash_mult = prev_mult
                p.owner.active_smash_hitkill = prev_hk
                if getattr(p.data, "chibaku_tensei", False) and d.health > 0:
                    d.x = p.x
                    d.alt = max(24.0, GROUND_Y - p.y)
                    d.vx = 0.0
                    d.vy = 0.0
                if p.data.name.startswith("kakashi:fire:") and p.last_hit_age < 0:
                    p.life=15*p.data.rehit+2
                p.last_hit_age = p.age
                if getattr(p.data, "giant_shuriken", False):
                    p.dead = True
                    match.events.append({
                        "type": "naruto_shuriken_clone_combo",
                        "x": d.x,
                        "y": GROUND_Y - d.alt,
                        "dir": p.facing,
                    })
                    from attacks import AttackData
                    for idx_sc in range(1, 5):
                        delay_f = idx_sc * 5
                        is_fin_sc = (idx_sc == 4)
                        clone_hit = AttackData(
                            name="Combo do Clone (Shuriken)",
                            startup=delay_f,
                            active=4,
                            recovery=6,
                            damage=24 if not is_fin_sc else 42,
                            hitbox=(-24, 72, 96, 48),
                            level="mid",
                            hitstun=22,
                            blockstun=14,
                            knockback=75 if not is_fin_sc else 260,
                            hitstop=6 if not is_fin_sc else 12,
                            knockdown=is_fin_sc,
                            launch=(250, 230) if is_fin_sc else None,
                            spark="heavy" if is_fin_sc else "medium",
                            shake=0.65 if is_fin_sc else 0.25,
                        )
                        if not hasattr(match, "_pending_clone_hits"):
                            match._pending_clone_hits = []
                        match._pending_clone_hits.append([delay_f, p.owner, d, clone_hit, p.facing])
                elif getattr(p.data, "megumi_hold", False):
                    p.life = min(p.life, 43 if getattr(p,"megumi_captured",False) else 10)
                elif p.data.name.startswith('banlight:light_yagami:car:'):
                    pass  # finishes the drive across the arena after its single contact
                elif not is_cont or getattr(p.data, "kageyoshi_blades", False):
                    p.dead = True
                break
    for p in match.projectiles:
        if getattr(p.data, "chibaku_tensei", False) and (p.dead or p.life <= 2):
            match.projectile_target(p).chibaku_trapped = False
    match.projectiles = [p for p in match.projectiles if not p.dead]
    if getattr(match, "_megumi_toads", None):
        kept_mt = []
        for td_st in match._megumi_toads:
            td_st["life"] -= 1
            if td_st["life"] <= 0:
                continue
            ow_td = td_st["owner"]
            tg_td = match.opponent(ow_td)
            dx_m = ow_td.x - td_st["x"]
            dy_m = (GROUND_Y - ow_td.alt - 20.0) - td_st["y"]
            dist_m = max(1.0, (dx_m * dx_m + dy_m * dy_m) ** 0.5)
            spd_m = 260.0 / 60.0
            td_st["x"] += (dx_m / dist_m) * spd_m
            td_st["y"] += (dy_m / dist_m) * spd_m
            dx_e = tg_td.x - td_st["x"]
            dy_e = (GROUND_Y - tg_td.alt - 28.0) - td_st["y"]
            dist_e = max(1.0, (dx_e * dx_e + dy_e * dy_e) ** 0.5)
            max_r = min(240.0, dist_e + 12.0)
            if not td_st.get("retracting", False):
                td_st["tongue_len"] = min(max_r, td_st.get("tongue_len", 0.0) + 22.0)
                if td_st["tongue_len"] >= max_r - 2.0 or dist_e < 48.0:
                    td_st["retracting"] = True
            else:
                td_st["tongue_len"] = max(0.0, td_st.get("tongue_len", 0.0) - 20.0)
            ux_e, uy_e = dx_e / dist_e, dy_e / dist_e
            td_st["tongue_x"] = td_st["x"] + ux_e * td_st["tongue_len"]
            td_st["tongue_y"] = td_st["y"] + uy_e * td_st["tongue_len"]
            if dist_e < 46.0 and tg_td.health > 0 and getattr(tg_td, "state", "") != "ko":
                pull_dx = ow_td.x - tg_td.x
                pull_dy = (GROUND_Y - ow_td.alt) - (GROUND_Y - tg_td.alt)
                p_dist = max(1.0, (pull_dx * pull_dx + pull_dy * pull_dy) ** 0.5)
                if p_dist > 36.0:
                    tg_td.x = clamp(tg_td.x + (pull_dx / p_dist) * 26.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
                    tg_td.alt = max(0.0, tg_td.alt + (pull_dy / p_dist) * 10.0)
                    tg_td.vx = 0.0
                    tg_td.vy = 0.0
            kept_mt.append(td_st)
        match._megumi_toads = kept_mt
        match.events.append({
            "type": "megumi_toad_frame",
            "toads": [
                {
                    "x": t_d["x"],
                    "y": t_d["y"],
                    "tongue_x": t_d.get("tongue_x", t_d["x"]),
                    "tongue_y": t_d.get("tongue_y", t_d["y"]),
                }
                for t_d in kept_mt
            ],
        })
    for _f_st in getattr(match, "fighters", ()):
        if getattr(_f_st, "nue_purple_stun_timer", 0) > 0 and getattr(_f_st, "stun", 0) > 0:
            _f_st.nue_purple_stun_timer = max(0, _f_st.nue_purple_stun_timer - 1)
            match.events.append({
                "type": "nue_stun_purple_bolt",
                "x": _f_st.x,
                "y": GROUND_Y - _f_st.alt - 34.0,
            })
        elif getattr(_f_st, "stun", 0) <= 0:
            _f_st.nue_purple_stun_timer = 0
    if getattr(match, "_active_clone_boxes", None):
        kept_cl_hb = []
        for entry_cl in match._active_clone_boxes:
            ttl_cl, ow_cl, mv_cl, cx_cl, calt_cl, dir_cl, hit_used_cl = entry_cl
            ttl_cl -= 1
            if ttl_cl <= 0:
                continue
            tg_cl = match.opponent(ow_cl)
            if not hit_used_cl and tg_cl.health > 0 and getattr(tg_cl, "state", "") != "ko":
                cl_box = Box(cx_cl - 24.0, float(GROUND_Y) - float(calt_cl) - 58.0, 48.0, 46.0)
                for hb_d in tg_cl.hurtboxes():
                    if cl_box.overlaps(hb_d):
                        pt_cl = cl_box.overlap_center(hb_d)
                        from attacks import AttackData
                        c_hit = AttackData(
                            name="Golpe do Clone",
                            startup=0,
                            active=4,
                            recovery=6,
                            damage=max(18, int(getattr(mv_cl, "damage", 26) * 0.75)),
                            hitbox=(-24, 58, 48, 46),
                            level=getattr(mv_cl, "level", "mid"),
                            hitstun=16,
                            blockstun=11,
                            knockback=110.0,
                            hitstop=5,
                            knockdown=False,
                            spark="light",
                            shake=0.20,
                        )
                        _apply(match, ow_cl, tg_cl, c_hit, pt_cl, dir_cl, launch=None, knockdown=False, melee=True)
                        entry_cl[6] = True
                        break
            entry_cl[0] = ttl_cl
            kept_cl_hb.append(entry_cl)
        match._active_clone_boxes = kept_cl_hb
    if getattr(match, "_pending_clone_hits", None):
        rem_ch = []
        for item_ch in match._pending_clone_hits:
            item_ch[0] -= 1
            if item_ch[0] <= 0:
                _, ow_c, tg_c, atk_c, dir_c = item_ch
                if tg_c.health > 0 and getattr(tg_c, "state", "") != "ko":
                    _apply(match, ow_c, tg_c, atk_c, (tg_c.x, GROUND_Y - tg_c.alt - 34), dir_c,
                           launch=atk_c.launch, knockdown=atk_c.knockdown, melee=True)
            else:
                rem_ch.append(item_ch)
        match._pending_clone_hits = rem_ch


def _hidan_heal(a, damage):
    if a.data.id != 'hidan' or damage <= 0 or a.health <= 0:return
    value=damage*.75+getattr(a,'hidan_heal_fraction',0.)
    whole=int(value); a.hidan_heal_fraction=value-whole
    a.health=min(a.data.max_health,a.health+whole)
    if a.health>=a.data.max_health:a.hidan_heal_fraction=0.

def _apply(match, a, d, info, pt, direction, launch, knockdown, melee):
    if d.data.id == "eren" and d.data.rig.get("eren_form") == 2:
        head = d.hurtboxes()[0]
        if not (head.left <= pt[0] <= head.right and head.top <= pt[1] <= head.bottom):
            return
    if (getattr(d,"edo_owner",None) is not None and d.health<=0) or (getattr(a,"edo_owner",None) is not None and a.health<=0): return
    armored = ultimate_active(d)
    blocked, crouch = can_block(d, info)
    if info.name.startswith('banlight:light_yagami:notebook:') and not blocked:
        from kira_regen import mark
        if mark(match,a,d):a.stats['hits']+=1
        return
    if info.name.startswith('duo:hakai:') and not blocked:
        dmg=max(0,d.health)
        d.health=0;d.hakai_erased=True;d.dead=True
        d.hakai_erased_tick=match.tick;d.hakai_erased_pos=(d.x,GROUND_Y-d.alt-44)
        d.kyoka_revive_charges=0;d.vl_revive_checked=True
        d.launch(0,0,dead=True)
        a.stats['hits']+=1;a.stats['damage']+=dmg
        combat_gain(a, match.tick, dmg)
        d.combo_hits=1;d.combo_damage=dmg;d.combo_by=a
        match.events.append(dict(type='hit',x=pt[0],y=pt[1],dir=direction,strength='ultimate',shake=1.2,flash=True,dead=True))
        a.hitstop=d.hitstop=8
        return
    if a.data.rig.get('luffy_base_rework') and a.move and not blocked:
        lm=a.move; final=lm.rehit<=0 or a.move_f+lm.rehit>=lm.startup+lm.active
        match.events.append(dict(type='luffy_stardust_hit',x=pt[0],y=pt[1],dir=direction,slot=lm.slot,final=final,seed=int(match.tick)))
    # VFX próprios do Adão: os rastros e imagens residuais são disparados
    # quando o golpe realmente conecta (inclusive contra a defesa).
    if getattr(getattr(a, "data", None), "id", None) == "adam":
        _trigger_adam_vfx(a, d, info, match, is_hit=not blocked, pt=pt, direction=direction)
    if getattr(a.data, "id", "") == "mui_goku" and not blocked:
        match.events.append({"type":"mui_video_hit", "x":pt[0], "y":pt[1], "dir":direction,
                             "heavy":info.spark in ("heavy","ultimate")})
    if a.data.id in ("jotaro", "dio", "josuke", "johnny") and not blocked:
        match.events.append({"type":"josuke_hit" if a.data.id in ("josuke","johnny") else "jotaro_hit","x":pt[0],"y":pt[1],"dir":direction,"heavy":info.spark in ("heavy","ultimate")})
    if a.data.id in ("sasuke_kid", "sasuke_cs2") and not blocked:
        slot=getattr(a.move,"slot",""); kind="fire" if getattr(info,"fire_blast",False) else "star" if getattr(info,"shuriken",False) or getattr(info,"giant_shuriken",False) else "electric" if slot in ("sk_ult","f_ult","air_sk_ult") else "impact"
        if a.data.id == "sasuke_cs2":
            from renders.sasuke_cs2_render import style
            kind = style(slot)
        final=not a.move or a.move.rehit<=0 or a.move_f+a.move.rehit>=a.move.startup+a.move.active
        match.events.append(dict(type="sasuke_cs2_hit" if a.data.id=="sasuke_cs2" else "sasuke_video_hit",x=pt[0],y=pt[1],dir=direction,style=kind,final=final,heavy=info.spark in ("heavy","ultimate")))
    if a.data.id=='urahara' and not blocked and info.damage>0:
        match.events.append(dict(type='ninja_video_hit',x=pt[0],y=pt[1],dir=direction,style='ichigo_crimson',heavy=info.spark in ('heavy','ultimate')))
    if a.data.id=='yoruichi' and not blocked and info.damage>0:
        match.events.append(dict(type='ninja_video_hit',x=pt[0],y=pt[1],dir=direction,style='ichigo_gold',heavy=info.spark in ('heavy','ultimate')))
    if a.data.id=='grimmjow' and not blocked and info.damage>0:
        match.events.append(dict(type='ninja_video_hit',x=pt[0],y=pt[1],dir=direction,style='grimmjow_blue',heavy=info.spark in ('heavy','ultimate')))
    if a.data.id=='byakuya' and not blocked and info.damage>0:
        match.events.append(dict(type='ninja_video_hit',x=pt[0],y=pt[1],dir=direction,style='byakuya_petal',heavy=info.spark in ('heavy','ultimate')))
    if a.data.id=='rukia' and not blocked and info.damage>0:
        match.events.append(dict(type='rukia_ice_hit',x=pt[0],y=pt[1],dir=direction,heavy=info.spark in ('heavy','ultimate')))
    if a.data.rig.get('ichigo_rework') and not blocked and info.damage>0:
        match.events.append(dict(type='ninja_video_hit',x=pt[0],y=pt[1],dir=direction,style=('ichigo_gold' if a.data.id=='ichigo_tybw' else 'ichigo_crimson'),heavy=info.spark in ('heavy','ultimate')))
    if a.data.id == "sasuke" and not blocked and info.damage>0:
        from characters.ninja_rework import spec
        k=info.name.split(':',3)[2] if info.name.startswith('ninja_video:') else spec(a.data.id,getattr(a.move,'slot','lp'))[1]
        match.events.append(dict(type='ninja_video_hit',x=pt[0],y=pt[1],dir=direction,style=k,heavy=info.spark in ('heavy','ultimate')))
    if a.data.id in ("orochimaru","shisui") and not blocked and info.damage>0:
        if a.data.id=="shisui":from characters.shisui import style as own_style
        else:from characters.orochimaru import style as own_style
        prefix=a.data.id+":"
        kind=info.name.split(":",2)[1] if info.name.startswith(prefix) else own_style(getattr(a.move,"slot",""))
        final=not a.move or a.move.rehit<=0 or a.move_f+a.move.rehit>=a.move.startup+a.move.active
        match.events.append(dict(type=a.data.id+"_hit",x=pt[0],y=pt[1],dir=direction,style=kind,final=final,heavy=info.spark in ("heavy","ultimate")))
    if a.data.id == "itachi" and not blocked:
        from characters.itachi import style
        if info.name.startswith('itachi_video:'):
            kind=info.name.split(':')[1];final=getattr(info,'itachi_final',True)
        elif a.move is not None:
            kind=style(a.move.slot);final=a.move.rehit<=0 or a.move_f+a.move.rehit>=a.move.startup+a.move.active
        else:kind='palm';final=True
        match.events.append(dict(type='itachi_hit',x=pt[0],y=pt[1],dir=direction,style=kind,final=final,heavy=info.spark in ('heavy','ultimate')))
    if a.data.id == "shikamaru" and not blocked and a.move is not None:
        from characters.shikamaru import style
        final=a.move.rehit<=0 or a.move_f+a.move.rehit>=a.move.startup+a.move.active
        match.events.append(dict(type="shikamaru_hit",x=pt[0],y=pt[1],dir=direction,style=style(a.move.slot),final=final,heavy=info.spark in ("heavy","ultimate")))
    if a.data.id == "tsunade" and not blocked and a.move is not None:
        from characters.tsunade import style
        final=a.move.rehit<=0 or a.move_f+a.move.rehit>=a.move.startup+a.move.active
        match.events.append(dict(type="tsunade_hit",x=pt[0],y=pt[1],dir=direction,style=style(a.move.slot),final=final,heavy=info.spark in ("heavy","ultimate")))
    if a.data.id == "sakura" and not blocked and a.move is not None:
        from characters.sakura import style
        final=a.move.rehit<=0 or a.move_f+a.move.rehit>=a.move.startup+a.move.active
        match.events.append(dict(type="sakura_hit",x=pt[0],y=pt[1],dir=direction,style=style(a.move.slot),final=final,heavy=info.spark in ("heavy","ultimate")))
    if a.data.id == "naruto_kid" and not blocked and a.move is not None:
        from characters.naruto_kid import spec
        style=spec(a.move.slot)[1]
        final=a.move.rehit<=0 or a.move_f+a.move.rehit>=a.move.startup+a.move.active
        match.events.append({"type":"nk_video_hit","x":pt[0],"y":pt[1],"dir":direction,"style":style,"final":final,"heavy":info.spark in ("heavy","ultimate")})
    if a.data.id == "naruto_one_tail" and not blocked and a.move is not None:
        from characters.naruto_one_tail import spec as n1_spec
        style=n1_spec(a.move.slot)[1]
        if style in ('frenzy','pillar'):
            a.n1_orb_offset=max(24.,min(115.,(d.x-a.x)*direction))
        final=a.move.rehit<=0 or a.move_f+a.move.rehit>=a.move.startup+a.move.active
        match.events.append({"type":"nk1_video_hit","x":pt[0],"y":pt[1],"dir":direction,"style":style,"final":final,"heavy":info.spark in ("heavy","ultimate")})
    if a.data.id == "diavolo" and not blocked:
        match.events.append({"type":"diavolo_hit","x":pt[0],"y":pt[1],"dir":direction,"heavy":info.spark in ("heavy","ultimate")})
    if a.data.id == "kira" and not blocked:
        match.events.append({"type":"kira_hit","x":pt[0],"y":pt[1],"dir":direction,"heavy":info.spark in ("heavy","ultimate")})
    if a.data.id == "valentine" and not blocked:
        match.events.append({"type":"valentine_hit","x":pt[0],"y":pt[1],"dir":direction,"heavy":info.spark in ("heavy","ultimate")})
    if a.data.id == "jonathan" and not blocked:
        from characters.jonathan import spec as jon_spec
        slot = getattr(info, 'slot', '') or getattr(getattr(a, 'move', None), 'slot', '')
        cfg = jon_spec(slot) if slot else None
        style = cfg[1] if cfg else 'hamon'
        match.events.append({"type":"jonathan_hit","x":pt[0],"y":pt[1],"dir":direction,"heavy":info.spark in ("heavy","ultimate"),"style":style})
    if a.data.id == 'nezuko' and not blocked:
        from characters.nezuko import spec as nez_spec
        cfg=nez_spec(getattr(info,'slot','') or getattr(getattr(a,'move',None),'slot',''))
        style='nez_'+(cfg[1] if cfg else 'burst')
        match.events.append({'type':'tanjiro_hit','x':pt[0],'y':pt[1],'dir':direction,'style':style,'heavy':info.spark in ('heavy','ultimate'),'seed':getattr(a,'move_f',0)})
    if a.data.id in ("tanjiro", "zenitsu", "kaigaku", "inosuke", "tomioka", "shinobu", "rengoku", "uzui", "tokito", "mitsuri", "gyomei", "sanemi", "obanai", "yoriichi", "kokushibo", "douma", "akaza", "hantengu", "gyokko", "gyutaro", "muzan") and not blocked:
        slot = getattr(info, 'slot', '') or getattr(getattr(a, 'move', None), 'slot', '')
        if a.data.id in ("zenitsu", "kaigaku"):
            from characters.zenitsu import spec as char_spec
            cfg = char_spec(slot)
            style = ('kai_' if a.data.id=='kaigaku' else 'zen_') + (cfg[1] if cfg else 'cut')
        elif a.data.id == 'inosuke':
            from characters.inosuke import spec as char_spec
            cfg = char_spec(slot)
            style = 'ino_' + (cfg[1] if cfg else 'cut')
        elif a.data.id == 'tomioka':
            from characters.tomioka import spec as char_spec
            cfg = char_spec(slot)
            style = 'tomi_' + (cfg[1] if cfg else 'cut')
        elif a.data.id == 'muzan':
            style='gyutaro_cut'
        elif a.data.id == 'gyutaro':
            from characters.gyutaro import spec as char_spec
            cfg=char_spec(slot)
            style='gyutaro_'+(cfg[1] if cfg else 'cut')
        elif a.data.id == 'gyokko':
            from characters.gyokko import spec as char_spec
            cfg=char_spec(slot)
            style='gyokko_'+(cfg[1] if cfg else 'splash')
        elif a.data.id == 'hantengu':
            from characters.hantengu import animation as ht_animation
            from player import phase_u
            m = a.move
            style='hantengu_'+(ht_animation(slot,phase_u(m,max(0,a.move_f)),m)['ht_form'] if m else 'sekido')
        elif a.data.id == 'akaza':
            from characters.akaza import spec as char_spec
            cfg=char_spec(slot)
            style='akaza_'+(cfg[1] if cfg else 'hit')
        elif a.data.id == 'douma':
            from characters.douma import spec as char_spec
            cfg=char_spec(slot)
            style='douma_'+(cfg[1] if cfg else 'cut')
        elif a.data.id == 'kokushibo':
            from characters.kokushibo import spec as char_spec
            cfg=char_spec(slot)
            style='moon_'+(cfg[1] if cfg else 'cut')
        elif a.data.id == 'yoriichi':
            from characters.yoriichi import spec as char_spec
            cfg=char_spec(slot)
            style='sun_'+(cfg[1] if cfg else 'cut')
        elif a.data.id == 'obanai':
            from characters.obanai import spec as char_spec
            cfg=char_spec(slot)
            style='snake_'+(cfg[1] if cfg else 'cut')
        elif a.data.id == 'sanemi':
            from characters.sanemi import spec as char_spec
            cfg=char_spec(slot)
            style='wind_'+(cfg[1] if cfg else 'cut')
        elif a.data.id == 'gyomei':
            from characters.gyomei import spec as char_spec
            cfg=char_spec(slot)
            style='stone_'+(cfg[1] if cfg else 'cut')
        elif a.data.id == 'mitsuri':
            from characters.mitsuri import spec as char_spec
            cfg=char_spec(slot)
            style='love_'+(cfg[1] if cfg else 'cut')
        elif a.data.id == 'tokito':
            from characters.tokito import spec as char_spec
            cfg=char_spec(slot)
            style='mist_'+(cfg[1] if cfg else 'flash')
        elif a.data.id == 'uzui':
            from characters.uzui import spec as char_spec
            cfg=char_spec(slot)
            style='uz_'+(cfg[1] if cfg else 'flash')
        elif a.data.id == 'rengoku':
            style = 'ren_fire'
        elif a.data.id == 'shinobu':
            from characters.shinobu import spec as char_spec
            cfg = char_spec(slot)
            style = 'shin_' + (cfg[1] if cfg else 'sting')
        else:
            from characters.tanjiro import spec as char_spec
            cfg = char_spec(slot)
            style = cfg[1] if cfg else 'cut'
        match.events.append({'type':'tanjiro_hit','x':pt[0],'y':pt[1],'dir':direction,
                             'style':style,'heavy':info.spark in ('heavy','ultimate'),
                             'seed':getattr(a,'move_f',0)})
    if a.data.id in ("neji", "hinata") and not blocked:
        match.events.append({"type":"neji_hit","x":pt[0],"y":pt[1],"heavy":info.spark in ("heavy","ultimate")})
    if a.data.id == "kakashi" and not blocked:
        match.events.append({"type":"mui_video_hit","x":pt[0],"y":pt[1],"dir":direction,"heavy":info.spark in ("heavy","ultimate")})
    if a.data.id == "pain" and not blocked and not getattr(info,"chibaku_tensei",False):
        match.events.append({"type":"pain_hit","x":pt[0],"y":pt[1],"heavy":info.spark in ("heavy","ultimate"),"gravity":not melee})
    if a.data.id in ("baki", "bills", 'iwan', 'helles', 'mosco', 'quitela', 'arak', 'champa', 'liquiir', 'sidra', 'rumoosh', 'belmod', 'giin', "whis", "vados", "awamo", "sour", "camparri", "cognac", "cukatail", "korn", "mojito", "kusu", "marcarita", "martinu", "obito", "tobi", "tobi_guerra", "aizen", "aizen_tybw", "luffy_gear5") and not blocked:
        match.events.append({"type":"baki_hit", "x":pt[0], "y":pt[1], "dir":direction, "heavy":info.spark in ("heavy","ultimate"), "gear5":a.data.id=="luffy_gear5", "tybw_style":info.name.split(":",2)[1] if a.data.id in ("aizen", "aizen_tybw") and info.name.startswith("tybw:") else ""})
    cornered = at_wall(match, d, direction)
    kb_def = info.block_knockback if blocked else info.knockback
    jon_barrage = False
    jon_barrage_hold = False
    jon_barrage_final = False
    if getattr(getattr(a, 'data', None), 'id', '') == 'jonathan':
        from characters.jonathan import BARRAGE_SLOTS, BARRAGE_PAUSE_START, BARRAGE_PAUSE_FRAMES
        slot_j = getattr(info, 'slot', '') or getattr(getattr(a, 'move', None), 'slot', '')
        if slot_j in BARRAGE_SLOTS and getattr(a, 'move', None) is not None:
            frame_j = int(getattr(a, 'move_f', 0) - getattr(a.move, 'startup', 0))
            jon_barrage = True
            jon_barrage_hold = frame_j == BARRAGE_PAUSE_START - max(1, int(getattr(info, 'rehit', 2) or 2))
            jon_barrage_final = frame_j >= getattr(a.move, 'active', 1) - 1
            if blocked:
                kb_def = 12.0 if jon_barrage_final else 1.5
            else:
                kb_def = 240.0 if jon_barrage_final else 2.0
                if not jon_barrage_final:
                    launch = None
                    knockdown = False
    from characters.kakuzu import damage_multiplier
    kakuzu_mult=damage_multiplier(a,d)
    if blocked:
        chip = int(info.damage * info.chip * kakuzu_mult)
        before=d.health
        d.health = max(1, d.health - chip)
        _hidan_heal(a,max(0,before-d.health))
        combat_gain(a, match.tick, chip, blocked=True)
        combat_gain(d, match.tick, chip, receiving=True, blocked=True)
        d.enter_block(info.blockstun, crouch)
        stop = max(4, info.hitstop - 2)
        a.stats["blocked"] += 0
        d.stats["blocked"] += 1
        match.events.append({"type": "block", "x": pt[0], "y": pt[1], "dir": direction,
                             "strength": info.spark})
    else:
        if d.state in (S_HIT, S_AIRHIT):
            hits = d.combo_hits + 1
        else:
            hits = 1
            d.combo_damage = 0
        d.combo_hits, d.combo_by = hits, a
        scale = max(COMBO_SCALE[min(hits - 1, len(COMBO_SCALE) - 1)], info.scaling_floor)
        is_deku_atk = getattr(getattr(a, "data", None), "id", "") == "deku"
        charge_mult = float(getattr(a, "active_smash_mult", 1.0)) if is_deku_atk else 1.0
        hitkill_atk = bool(getattr(a, "active_smash_hitkill", False)) if is_deku_atk else False
        broly_mult = 1.0
        if getattr(getattr(a, "data", None), "id", "") == "broly":
            fg_a = float(getattr(a, "broly_fury_gauge", 0.0))
            broly_mult = 1.0 + (fg_a / 100.0) * 0.35
        kk_mult = 1.32 if (getattr(getattr(a, "data", None), "id", "") == "goku_blue" and getattr(a, "kaioken_blue_active", False)) else 1.0
        if kk_mult > 1.0 and not melee:
            kk_mult = 1.42
        is_any_hitkill = hitkill_atk or bool(getattr(info, "hitkill_unblocked", False))
        saitama_def_mult = 0.92 if getattr(getattr(d, "data", None), "id", "") == "saitama" else 1.0
        pucci_atk_mult = 0.75 if getattr(a, "pucci_weaken_timer", 0) > 0 else 1.0
        pucci_def_mult = 1.25 if getattr(d, "pucci_weaken_timer", 0) > 0 else 1.0
        disc_type = str(getattr(info, "pucci_disc_extract_type", "") or "")
        disc_ready = (getattr(a, "pucci_disc_cd", 0) <= 0)
        if disc_type == "stand":
            is_any_hitkill = True
        base_dmg = max(1, int(info.damage * scale * charge_mult * broly_mult * kk_mult * saitama_def_mult * pucci_atk_mult * pucci_def_mult))
        # Técnicas de finalização preservam o impacto, sem vitória instantânea.
        dmg = base_dmg
        if is_any_hitkill:
            # O bônus de finalização não se multiplica por todos os hits de uma barragem.
            if getattr(info, "rehit", 0) > 0:
                dmg = min(int(d.data.max_health * .22), base_dmg)
            else:
                dmg = min(int(d.data.max_health * .22), max(base_dmg, int(d.data.max_health * .16)))
        elif getattr(info, "ulquiorra_lanza", False):
            dmg = min(int(d.data.max_health * .20), max(base_dmg, int(d.data.max_health * .15)))
        if getattr(d, 'uryu_blut_timer', 0) > 0:
            dmg = max(1, int(round(dmg * .75)))
        is_crit = False
        if getattr(a, "data", None) and a.data.id == "aizen":
            if getattr(a, "aizen_decoy_ready", False) and getattr(info, "aizen_counter_stance", False):
                dmg = max(1, int(dmg * 1.65))
                a.aizen_decoy_ready = False
                match.events.append({"type": "super", "side": a.side, "x": a.x, "y": GROUND_Y - a.alt - 42})
            elif getattr(a, "aizen_hypnosis_active", 0) > 0:
                dmg = max(1, int(dmg * 1.25))
        if getattr(a, "data", None) and (a.data.id == "megumi" or (a.data.id == "sukuna_shinjuku" and (getattr(info,"slot","") in ("f_sp","f_ult") or any(getattr(info,flag,False) for flag in ("megumi_divine_dog","megumi_toad","megumi_nue","megumi_nue_storm","megumi_nue_purple_lightning"))))):
            sl_m = getattr(info, "slot", "")
            if sl_m.startswith("combo_") or sl_m in ("lp", "f_sp", "f_ult") or getattr(info, "megumi_taijutsu_combo", False):
                is_fin_tj = bool(getattr(info, "knockdown", False) or (launch is not None))
                match.events.append({
                    "type": "megumi_taijutsu_hit",
                    "x": pt[0],
                    "y": pt[1],
                    "dir": direction,
                    "finisher": is_fin_tj,
                })
            elif sl_m == "lk" or getattr(info, "megumi_front_kick", False):
                match.events.append({
                    "type": "megumi_kick_flash",
                    "x": pt[0],
                    "y": pt[1],
                    "dir": direction,
                })
            elif sl_m == "hv" or getattr(info, "megumi_dark_slash", False):
                match.events.append({
                    "type": "megumi_dark_slash_fx",
                    "x": a.x + direction * 28.0,
                    "y": GROUND_Y - a.alt - 42.0,
                    "hx": pt[0],
                    "hy": pt[1],
                    "dir": direction,
                })
            if getattr(info, "megumi_divine_dog", False):
                match.events.append({
                    "type": "megumi_dog_bite_flash",
                    "x": pt[0],
                    "y": pt[1],
                    "dir": direction,
                })
            if getattr(info, "megumi_toad", False):
                match.events.append({"type":"megumi_tongue_hit_flash", "x":pt[0], "y":pt[1], "dir":direction})
            if getattr(info, "megumi_nue_purple_lightning", False) or getattr(info, "megumi_nue", False) or getattr(info, "megumi_nue_storm", False):
                match.events.append({
                    "type": "megumi_nue_strike_fx",
                    "x": pt[0],
                    "y": pt[1],
                    "dir": direction,
                })

        if getattr(a, "data", None) and a.data.id == "yuji":
            if getattr(info, "always_crit", False) or (getattr(info, "crit_chance", 0.0) > 0 and random.random() < info.crit_chance):
                is_crit = True
                dmg = max(1, int(dmg * 1.45))
                a.crit_hit_active = True
                match.events.append({"type": "black_flash_crit", "x": pt[0], "y": pt[1], "dir": direction})
        if getattr(a, "data", None) and a.data.id == "luffy_snakeman":
            match.events.append({
                "type": "snakeman_strike_fx",
                "x": pt[0],
                "y": pt[1],
                "dir": direction,
                "heavy": bool(getattr(info, "cost", 0) >= 25 or (launch is not None)),
            })
        if getattr(a, "data", None) and a.data.id in ("luffy", "luffy_onigashima", "luffy_dressrosa", "luffy_wano", "luffy_gear4", "luffy_snakeman"):
            if getattr(a, "luffy_kenbunshoku_dodged", False):
                dmg = max(1, int(dmg * 1.35))
                a.luffy_kenbunshoku_dodged = False
            if not a.data.rig.get("luffy_base_rework") and (getattr(info, "luffy_buso_arm", False) or getattr(info, "luffy_buso_leg", False)):
                match.events.append({
                    "type": "luffy_buso",
                    "x": pt[0],
                    "y": pt[1],
                    "dir": direction,
                })
                if getattr(info, "name", "") in ("Gomu Gomu no Bazooka", "Gomu Gomu no Twin Bazooka (U+D)"):
                    match.events.append({
                        "type": "luffy_bazooka_circle_blast",
                        "x": pt[0],
                        "y": pt[1],
                        "dir": direction,
                    })
                elif getattr(info, "name", "") == "Gomu Gomu no Roc Gun":
                    match.events.append({
                        "type": "luffy_L_colossal_blast",
                        "x": pt[0],
                        "y": pt[1],
                        "dir": direction,
                    })
                elif getattr(info, "name", "") == "Gomu Gomu no Gigant Axe (D+O)":
                    match.events.append({
                        "type": "luffy_do_white_ring_blast",
                        "x": pt[0],
                        "y": pt[1],
                        "dir": direction,
                    })
            if getattr(info, "luffy_haoshoku", False):
                match.events.append({
                    "type": "luffy_haoshoku",
                    "x": pt[0],
                    "y": pt[1],
                    "dir": direction,
                })
        dmg=max(1,round(dmg*kakuzu_mult))
        if getattr(d,"edo_owner",None) is not None: dmg=1
        _hidan_heal(a,min(dmg,max(0,d.health)))
        d.health -= dmg
        d.combo_damage += dmg
        if getattr(info, "mk2_chakra_trap", False) and d.health > 0:
            d.stun = max(getattr(d, "stun", 0), 95)
            d.god_paralyze_timer = max(getattr(d, "god_paralyze_timer", 0), 95)
            d.vx = 0.0
            d.push = 0.0
            launch = None
            knockdown = False
            match.events.append({"type": "mk2_chakra_trap_fx", "x": d.x, "y": GROUND_Y, "dir": direction})
        if getattr(info, "sage_toad_petrify", False) and d.health > 0 and not armored:
            d.sage_petrified_timer = max(getattr(d, "sage_petrified_timer", 0), 150)
            d.stun = max(getattr(d, "stun", 0), 150)
            d.god_paralyze_timer = max(getattr(d, "god_paralyze_timer", 0), 150)
            d.vx = 0.0
            d.vy = 0.0
            d.push = 0.0
            d.move = None
            d.buffer.clear()
            d.enter_hit(150, d.crouching or d.down)
            launch = None
            knockdown = False
            match.events.append({"type": "sage_petrify_fx", "x": d.x, "y": GROUND_Y - d.alt - 40})
        if getattr(info, "cmoon_gravity_crush", False) and d.health > 0:
            pull_x = clamp(a.x + a.facing * 36.0, WALL_MARGIN, match.stage.width - WALL_MARGIN)
            d.x = pull_x
            d.push = 0.0
            match.events.append({"type": "cmoon_gravity_wave", "x": d.x, "y": GROUND_Y - d.alt - 42, "dir": a.facing})
        if getattr(info, "mih_time_accel", False) and d.health > 0:
            d.mih_slow_opp_timer = max(getattr(d, "mih_slow_opp_timer", 0), 240)
            match.events.append({"type": "mih_time_accel_fx", "x": d.x, "y": GROUND_Y - d.alt - 44, "dir": a.facing})
        if disc_type and (disc_ready or disc_type in ("stand", "memory")):
            a.pucci_disc_cd = 150
            d.pucci_weaken_timer = max(getattr(d, "pucci_weaken_timer", 0), 360)
            match.events.append({
                "type": "pucci_disc_extract",
                "x": d.x,
                "y": GROUND_Y - d.alt - 52,
                "ax": a.x,
                "ay": GROUND_Y - a.alt - 48,
                "dir": direction,
                "disc_kind": disc_type,
            })
            if disc_type == "memory" and d.health > 0 and not armored:
                d.stun = max(getattr(d, "stun", 0), 180)
                d.god_paralyze_timer = max(getattr(d, "god_paralyze_timer", 0), 180)
                d.vx = 0.0
                d.vy = 0.0
                d.push = 0.0
                d.move = None
                d.buffer.clear()
                d.enter_hit(180, d.crouching or d.down)
                launch = None
                knockdown = False
        if getattr(info, "life_drain", 0.0) > 0:
            drain_amt = int(dmg * float(info.life_drain))
            if drain_amt > 0:
                a.health = min(a.data.max_health, a.health + drain_amt)
        if getattr(getattr(a, "data", None), "id", "") == "broly":
            fg_now = min(100.0, float(getattr(a, "broly_fury_gauge", 0.0)) + max(6.0, dmg * 0.16))
            a.broly_fury_gauge = fg_now
            if fg_now >= 100.0 and not getattr(a, "broly_fury_active", False):
                a.broly_fury_active = True
                match.events.append({"type": "super", "side": a.side, "x": a.x, "y": GROUND_Y - a.alt - 48})
        if getattr(getattr(d, "data", None), "id", "") == "broly":
            fg_def = min(100.0, float(getattr(d, "broly_fury_gauge", 0.0)) + max(5.0, dmg * 0.14))
            d.broly_fury_gauge = fg_def
            if fg_def >= 100.0 and not getattr(d, "broly_fury_active", False):
                d.broly_fury_active = True
                match.events.append({"type": "super", "side": d.side, "x": d.x, "y": GROUND_Y - d.alt - 48})
        if getattr(getattr(a, "data", None), "id", "") == "sukuna":
            cur_g = float(getattr(a, "sukuna_domain_gauge", 0.0))
            if getattr(a, "sukuna_dominant_timer", 0) <= 0:
                cur_g = min(100.0, cur_g + max(8.0, dmg * 0.22))
                a.sukuna_domain_gauge = cur_g
                if cur_g >= 100.0:
                    a.sukuna_dominant_timer = 480
                    match.events.append({"type": "super", "side": a.side, "x": a.x, "y": GROUND_Y - a.alt - 42})
        a.stats["hits"] += 1
        a.stats["damage"] += dmg
        match.events.append(dict(type='sfx_hit', strength=info.spark, x=pt[0], name=info.name, cid=a.data.id, melee=melee))
        a.stats["max_combo"] = max(a.stats["max_combo"], hits)
        combat_gain(a, match.tick, dmg)
        if not drain_on_hit(a, d, info, dmg):
            combat_gain(d, match.tick, dmg, receiving=True)
        was_air = d.alt > 0
        dead = d.health <= 0
        stop = info.hitstop + (10 if dead else 0)
        d.guard_lock = settings.GUARD_RECOVERY_TICKS + 1
        if armored and not dead:
            # Damage and meter still apply, but no hitstun, launch or push.
            pass
        elif dead or launch or knockdown or was_air:
            if launch is None:
                launch = (230.0, 230.0) if dead else (200.0, 210.0) if knockdown else (90.0, 190.0)
            vx, vy = launch
            if d.state == S_AIRHIT:
                d.juggle += 1
                vy *= max(0.55, 1.0 - 0.15 * d.juggle)
            else:
                d.juggle = 0
            d.launch(vx * direction, vy, dead=dead)
        else:
            stun = max(10, info.hitstun - max(0, hits - 3))
            p_ticks = int(getattr(info, "god_paralyze_ticks", 0) or 0)
            if jon_barrage_hold and d.health > 0:
                from characters.jonathan import BARRAGE_HOLD_STUN
                p_ticks = max(p_ticks, BARRAGE_HOLD_STUN)
                stun = max(stun, BARRAGE_HOLD_STUN)
            elif jon_barrage_final:
                stun = max(stun, 28)
                launch = launch or (260.0, 180.0)
                knockdown = True
            if p_ticks > 0:
                d.god_paralyze_timer = max(getattr(d, "god_paralyze_timer", 0), p_ticks)
                d.vx = 0.0
                d.vy = 0.0
                d.push = 0.0
                d.move = None
                d.buffer.clear()
                d.enter_hit(max(stun, p_ticks), d.crouching or d.down)
            else:
                d.enter_hit(stun, d.crouching or d.down)
            if cornered:
                a.push = -direction * kb_def * 0.8
            else:
                d.push = direction * kb_def
        charged_hit = charge_mult > 1.05
        shake_val = max(info.shake * (1.45 if charged_hit else 1.0), 2.4 if hitkill_atk else 0.0)
    if getattr(info, "megumi_hold", False) and not blocked and not armored:
        d.vx = d.vy = d.push = 0.0
        d.stun = max(d.stun, 43)
    if getattr(info, "megumi_nue_purple_lightning", False) and not getattr(d, "invulnerable", False) and not armored:
        d.stun = max(getattr(d, "stun", 0), 30)
        d.nue_purple_stun_timer = max(getattr(d, "nue_purple_stun_timer", 0), 30)
        if getattr(d, "state", "") not in ("ko",):
            d.state = S_AIRHIT if getattr(d, "alt", 0.0) > 0 else S_HIT
    if blocked:
        if cornered:
            a.push = -direction * kb_def * 0.9
        else:
            d.push = direction * kb_def
    if d.health <= 0 and getattr(getattr(d, "data", None), "id", "") == "aizen" and getattr(d, "kyoka_revive_charges", 0) > 0:
        import random as _rnd_ks
        d.kyoka_revive_charges = 0
        if _rnd_ks.random() < 0.50:
            d.health = max(1, int(round(d.data.max_health * 0.20)))
            d.dead = False
            d.state = S_GROUND
            d.state_t = 0
            d.vx = 0.0
            d.vy = 0.0
            d.push = 0.0
            d.alt = 0.0
            a.combo_hits = 0
            a.combo_damage = 0
            match.events.append({"type": "aizen_glass_shatter", "x": d.x, "y": GROUND_Y - 48})
            if getattr(info, "megumi_trunk_water_jet", False):
                match.events.append({
                    "type": "megumi_water_jet_hit",
                    "x": pt[0],
                    "y": pt[1],
                    "dir": direction,
                })
            match.events.append({"type": "hit", "x": a.x, "y": GROUND_Y - a.alt - 42, "dir": d.facing,
                                 "strength": "ultimate", "shake": 1.65, "flash": True, "dead": False})
            dead = False
    if d.health <= 0 and getattr(getattr(d, "data", None), "id", "") == "subaru" and not getattr(d, "subaru_revive_checked", False):
        import random as _rnd_sb
        d.subaru_revive_checked = True
        if _rnd_sb.random() < 0.10:
            d.health = d.data.max_health
            d.dead = False
            d.state = S_GROUND
            d.state_t = 0
            d.vx = 0.0
            d.vy = 0.0
            d.push = 0.0
            d.alt = 0.0
            d.subaru_revive_flash = 45
            a.combo_hits = 0
            a.combo_damage = 0
            match.events.append({"type": "hit", "x": d.x, "y": GROUND_Y - 64, "dir": d.facing,
                                 "strength": "ultimate", "shake": 1.9, "flash": True, "dead": False})
            dead = False
    if a.data.id == "uraraka" and melee and not blocked and not armored:
        from uraraka_gravity import mark
        mark(a,d,info)
    d.hitstop = stop
    if melee:
        a.hitstop = stop


def _try_throw(match, a, d):
    m = a.move
    if d.data.id == "eren" and d.data.rig.get("eren_form") == 2:
        a.whiff_throw()
        return
    ok = (not ultimate_active(d) and d.state in THROWABLE and d.alt == 0 and a.alt == 0 and not d.invulnerable
          and abs(d.x - a.x) <= m.throw_range and d.grabbed_by is None
          and not _mui_try_auto_dodge(match, d, a, (d.x, GROUND_Y - 40), a.facing))
    if not ok:
        a.whiff_throw()
        return
    d.take_throw(a)
    a.grabbing = d
    a.contact = True
    a.stats["throws"] += 1
    match.events.append({"type": "throw", "x": (a.x + d.x) / 2, "y": GROUND_Y - 40})


def release_throw(match, a):
    d = a.grabbing
    a.grabbing = None
    if d is None or d.state != S_THROWN:
        return
    m = a.move
    d.grabbed_by = None
    d.combo_hits, d.combo_damage, d.combo_by = 1, 0, a
    from characters.kakuzu import damage_multiplier
    dmg = max(1,round(m.damage*damage_multiplier(a,d)))
    if getattr(d,"edo_owner",None) is not None: dmg=1
    _hidan_heal(a,min(dmg,max(0,d.health)))
    d.health -= dmg
    d.combo_damage += dmg
    a.stats["damage"] += dmg
    a.stats["hits"] += 1
    a.stats["max_combo"] = max(a.stats["max_combo"], 1)
    combat_gain(a, match.tick, dmg)
    if not drain_on_hit(a, d, m, dmg):
        combat_gain(d, match.tick, dmg, receiving=True)
    dead = d.health <= 0
    vx, vy = m.launch or (200.0, 240.0)
    d.juggle = 0
    d.launch(vx * a.facing, vy, dead=dead)
    d.hitstop = a.hitstop = 10 + (10 if dead else 0)
    _trigger_adam_vfx(a, d, m, match)
    if a.data.id in ('tanjiro','zenitsu','kaigaku','inosuke','tomioka','shinobu','rengoku','uzui','tokito','mitsuri','gyomei','sanemi','obanai','yoriichi','kokushibo','douma','akaza','hantengu','gyokko','gyutaro','muzan'):
        _sty = 'gyutaro_cut' if a.data.id in ('gyutaro','muzan') else 'gyokko_splash' if a.data.id=='gyokko' else 'hantengu_aizetsu' if a.data.id=='hantengu' else 'akaza_hit' if a.data.id=='akaza' else 'kai_cut' if a.data.id=='kaigaku' else 'zen_cut' if a.data.id=='zenitsu' else 'ino_beast' if a.data.id=='inosuke' else 'tomi_cut' if a.data.id=='tomioka' else 'shin_sting' if a.data.id=='shinobu' else 'ren_fire' if a.data.id=='rengoku' else 'douma_cut' if a.data.id=='douma' else 'moon_cut' if a.data.id=='kokushibo' else 'sun_cut' if a.data.id=='yoriichi' else 'snake_cut' if a.data.id=='obanai' else 'wind_cut' if a.data.id=='sanemi' else 'stone_cut' if a.data.id=='gyomei' else 'love_cut' if a.data.id=='mitsuri' else 'mist_cut' if a.data.id=='tokito' else 'uz_cross' if a.data.id=='uzui' else 'cut'
        match.events.append({'type':'tanjiro_hit','x':d.x,'y':GROUND_Y-40,'dir':a.facing,'style':_sty,'heavy':True,'seed':0})
    match.events.append({"type": "hit", "x": d.x, "y": GROUND_Y - 40, "dir": a.facing,
                         "strength": "heavy", "shake": 0.7, "flash": False, "dead": dead})


def tech_throw(match, a, d):
    """Defensor escapou do arremesso: ambos são afastados."""
    a.grabbing = None
    d.grabbed_by = None
    for f, sign in ((a, -1), (d, 1)):
        f.move = None
        f.state, f.state_t = S_GROUND, 0
        f.lag = 6
        f.push = sign * a.facing * 260
        f.hitstop = 6
    d.facing = -a.facing
    match.events.append({"type": "tech", "x": (a.x + d.x) / 2, "y": GROUND_Y - 40})


def _projectile_clashes(match):
    ps = [p for p in match.projectiles if not p.dead]
    for i, p in enumerate(ps):
        for q in ps[i + 1:]:
            if p.dead or q.dead or match.allied(p.owner, q.owner):
                continue
            if p.data.name.startswith("eren_video:colossal:") or q.data.name.startswith("eren_video:colossal:"):
                continue
            if p.box().overlaps(q.box()):
                pp, qp = p.data.power, q.data.power
                if pp < qp or (pp == qp and not p.is_continuous_beam):
                    p.dead = True
                if qp < pp or (qp == pp and not q.is_continuous_beam):
                    q.dead = True
                match.events.append({"type": "clash", "x": (p.x + q.x) / 2, "y": (p.y + q.y) / 2})


def _trigger_adam_vfx(attacker, defender, mv, match, is_hit=True, pt=None, direction=None):
    if getattr(attacker.data, "id", None) != "adam" or not is_hit:
        return
    x, y = pt if pt is not None else (defender.x, GROUND_Y - defender.alt - 42)
    slot = getattr(getattr(attacker, "move", None), "slot", "")
    heavy = getattr(mv, "spark", "") in ("heavy", "ultimate") or slot.endswith("ult")
    match.events.append({"type": "adam_hit_impact", "x": x, "y": y,
                         "dir": direction if direction is not None else attacker.facing,
                         "heavy": heavy, "slot": slot,
                         "final": getattr(mv, "rehit", 0) <= 0 or attacker.move_f + mv.rehit >= mv.startup + mv.active})

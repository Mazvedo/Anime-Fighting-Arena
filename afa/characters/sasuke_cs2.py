"""Sasuke (CS2): reutiliza a base do Sasuke criança,
com pele acinzentada, cabelo mais claro e asas do Selo Amaldiçoado nível 2."""
from __future__ import annotations

import copy
import math
from dataclasses import replace

from characters.sasuke_kid import build as build_classic


ULTS = {"sp_ult", "sk_ult", "hv_ult", "air_sp_ult", "air_sk_ult", "air_hv_ult"}
ELECTRIC = {"sk", "f_ult", "sk_ult", "air_sk", "air_sk_ult"}
AIRY = {"air_lp", "air_lk", "air_hv", "air_d_hv", "air_sp", "air_sk", "air_ult",
        "air_d_lp", "air_d_lk", "air_d_sp", "air_d_sk", "air_d_ult",
        "air_sp_ult", "air_sk_ult", "air_hv_ult"}


def _spread(slot: str, i: int, n: int) -> float:
    q = 0.0 if n <= 1 else i / (n - 1)
    wav = math.sin(q * math.tau)
    if slot == 'idle':
        return 0.52 + 0.05 * wav
    if slot in ('walk', 'back'):
        return 0.58 + 0.10 * wav
    if slot in ('dash', 'backdash'):
        return 0.72 + 0.04 * wav
    if slot in AIRY:
        return 0.86 + 0.05 * wav
    if 'ult' in slot:
        return 0.96 + 0.03 * wav
    if slot.startswith('f_'):
        return 0.74 + 0.04 * wav
    if slot.startswith('cr_'):
        return 0.66 + 0.04 * wav
    if slot == 'throw':
        return 0.78 + 0.04 * wav
    if slot in ('intro', 'win'):
        return 0.62 + 0.04 * wav
    return 0.68 + 0.04 * wav


def _aura(slot: str) -> float:
    if slot in ULTS:
        return 0.82
    if slot in ELECTRIC:
        return 0.62
    if slot in AIRY:
        return 0.54
    if slot in ('idle', 'walk', 'back', 'dash', 'backdash', 'intro', 'win'):
        return 0.30
    return 0.44


def build():
    base = copy.deepcopy(build_classic())
    base.id = 'sasuke_cs2'
    base.name = 'Sasuke (CS2)'
    base.anime = 'Naruto'
    base.title = 'Prodígio Uchiha · Selo Amaldiçoado Nível 2'
    base.accent = (146, 118, 214)
    base.max_health = 1360
    base.walk_speed = 156
    base.back_speed = 128
    base.dash_speed = 430
    base.jump_velocity = 495

    wing_fill = (161, 148, 133)
    wing_shade = (127, 115, 103)
    wing_line = (100, 88, 79)
    base.rig = dict(base.rig,
        sasuke_cs2_attire=True,
        skin=(161, 148, 133),
        arm_lo=(161, 148, 133),
        hair=(111, 109, 121),
        hair_dark=(62, 60, 72),
        hair_hi=(138, 136, 148),
        eye=(255, 34, 52),
        aura=(146, 118, 214),
        cs2_mark=(66, 66, 82),
        cs2_wing_fill=wing_fill,
        cs2_wing_shade=wing_shade,
        cs2_wing_line=wing_line,
        canvas_w=880,
    )

    tuned_moves = {}
    for slot, mv in base.moves.items():
        m = copy.copy(mv)
        if getattr(m, 'projectile', None) is not None:
            p = copy.copy(m.projectile)
            if slot in ELECTRIC or getattr(p, 'electric_web', False):
                p.colors = ((246, 251, 255), (122, 170, 255))
            elif getattr(p, 'fire_blast', False):
                p.colors = ((255, 244, 208), (255, 112, 38))
            if slot in ULTS:
                p.speed *= 1.05
                p.hitstun += 2
                p.shake = max(getattr(p, 'shake', 0.0), 0.34) + 0.10
            m.projectile = p
        if slot in ULTS:
            m.damage = int(round(m.damage * 1.12))
            m.shake = getattr(m, 'shake', 0.0) + 0.12
            m.hitstun += 2
            if slot == 'sk_ult':
                m.move_vx = max(m.move_vx, 980)
        elif slot in ELECTRIC:
            m.damage = int(round(m.damage * 1.08))
            m.shake = getattr(m, 'shake', 0.0) + 0.06
        tuned_moves[slot] = m
    # Sequências recriadas a partir da demonstração (contagem observada).
    from attacks import AttackData
    def mult(slot, name, hits, gap, startup, reach, damage, **kw):
        tuned_moves[slot] = AttackData(name, startup, (hits-1)*gap+1, 22,
            slot=slot, damage=damage, hitbox=(-8, 100, reach, 100),
            rehit=gap, hitstun=25, blockstun=13, hitstop=0,
            knockback=300, block_knockback=12, launch=(280,290),
            knockdown=True, spark='ultimate' if 'ult' in slot else 'heavy',
            scaling_floor=.52, shake=.12, **kw)
    mult('sk','Investida das asas',7,7,18,90,22,move_vx=780,move_window=(4,18))
    mult('f_hv','Combo das asas',3,7,12,85,34,move_vx=500,move_window=(0,12))
    mult('f_ult','Impacto do selo',7,7,20,100,28,move_vx=900,move_window=(6,20))
    mult('sp_ult','Katon: rajada de 37 hits',37,4,30,365,7,invuln=(0,30))
    mult('sk_ult','Chidori negro: 14 hits',14,5,36,120,19,move_vx=1500,move_window=(12,36),invuln=(0,36))
    mult('air_sk_ult','Chidori negro aéreo',14,5,22,120,19,hover_air=True)
    base.moves = tuned_moves

    tuned_poses = {}
    for slot, frames in base.poses.items():
        out = []
        for i, pose in enumerate(frames):
            p = dict(pose)
            p['sharingan_active'] = True
            p['cs2_wing_spread'] = _spread(slot, i, len(frames))
            p['cs2_aura'] = _aura(slot)
            if slot in AIRY:
                p['cs2_flight'] = 1.0
            if slot == 'idle':
                p['lean'] = p.get('lean', 0) - 1
            out.append(p)
        tuned_poses[slot] = out
    base.poses = tuned_poses
    return base

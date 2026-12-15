"""Camadas procedurais do Adão: poses, barragens e VFX verdes inspirados no vídeo."""
import math
import pygame
import sprites

BARRAGES = {"hv", "f_hv", "f_sp", "ult", "sk_ult", "air_hv", "air_sk_ult"}
DASHERS = {"sp", "f_lp", "f_sk", "air_sp", "air_sk", "sp_ult", "il_ult", "air_sp_ult", "air_il_ult"}

GREEN = (110, 245, 142)
GREEN_HI = (218, 255, 226)
GREEN_DEEP = (52, 146, 82)
GOLD = (255, 214, 96)


def _additive_circle(surf, color, center, radius, alpha):
    if radius <= 0 or alpha <= 0:
        return
    tmp = pygame.Surface((radius * 2 + 8, radius * 2 + 8), pygame.SRCALPHA)
    pygame.draw.circle(tmp, (*color, max(0, min(255, int(alpha)))), (radius + 4, radius + 4), radius)
    surf.blit(tmp, (int(center[0] - radius - 4), int(center[1] - radius - 4)), special_flags=pygame.BLEND_RGBA_ADD)


def _afterimage_layer(base, dx, dy, tint=(80, 225, 120), alpha=80):
    ghost = base.copy()
    try:
        ghost.fill((*tint, 0), special_flags=pygame.BLEND_RGBA_MULT)
    except Exception:
        pass
    ghost.set_alpha(alpha)
    return ghost, (dx, dy)


def _draw_speed_lines(layer, x0, y0, x1, y1, color, count=3, spread=10, width=2):
    for i in range(count):
        off = (i - (count - 1) / 2.0) * spread
        pygame.draw.line(layer, color, (x0, y0 + off), (x1, y1 + off), width)


def _draw_green_arc(layer, center, radius_x, radius_y, start_deg, end_deg, width=4, color=GREEN):
    rect = pygame.Rect(int(center[0] - radius_x), int(center[1] - radius_y), int(radius_x * 2), int(radius_y * 2))
    pygame.draw.arc(layer, color, rect, math.radians(start_deg), math.radians(end_deg), width)


def _draw_barrage_vfx(fr, fighter, active_t, alternating=False, kick=False, fin=False):
    cw = fr.get_width()
    layer = pygame.Surface(fr.get_size(), pygame.SRCALPHA)
    cx, cy = cw // 2 + 8, sprites.GY - 57

    # Aura principal durante barragens.
    _additive_circle(layer, GREEN, (cx - 8, cy + 8), 24 + int(4 * math.sin(active_t * 0.75)), 55)
    _additive_circle(layer, GREEN_HI, (cx - 2, cy + 6), 12, 60)

    count = 5 if fighter.move.slot == "hv" else 8 if fighter.move.slot in ("sk_ult", "air_sk_ult") else 4
    if not kick and not fin:
        for n in range(count):
            wave = math.sin(active_t * 2.1 + n * 1.9)
            y = cy - 20 + n * 40 / max(1, count - 1)
            x = cx + 26 + int(13 * (1 + wave))
            start = (cx - 4, cy + (0 if not alternating else (n % 2) * 5))
            elbow = (int(cx + 13 + (n % 3) * 3), int((cy + y) / 2 + 3))
            end = (int(x), int(y))

            # Trilhas verdes e linhas de impacto por trás do punho.
            _draw_speed_lines(layer, end[0] - 36, end[1] + 4, end[0] - 10, end[1] + 4, (70, 255, 130, 90), count=2, spread=4, width=2)
            pygame.draw.lines(layer, (26, 88, 42, 120), False, [start, elbow, end], 10)
            pygame.draw.lines(layer, (90, 240, 140, 110), False, [start, elbow, end], 7)
            pygame.draw.lines(layer, (43, 30, 27, 255), False, [start, elbow, end], 8)
            pygame.draw.lines(layer, (244, 224, 212, 255), False, [start, elbow, end], 5)
            pygame.draw.circle(layer, (43, 30, 27, 255), end, 6)
            pygame.draw.circle(layer, (244, 224, 212, 255), end, 4)
            pygame.draw.circle(layer, (155, 255, 190, 110), (end[0] + 5, end[1]), 4)
            pygame.draw.line(layer, (255, 244, 234, 255), (end[0] - 1, end[1] - 2), (end[0] + 2, end[1] - 2), 1)
            if n % 2 == 0:
                _draw_green_arc(layer, (end[0] - 3, end[1]), 18, 10, -35, 55, width=2, color=(120, 255, 160, 120))

    if kick or fin:
        # Faixa de energia mais grossa no golpe final.
        _draw_green_arc(layer, (cx + 18, cy + 12), 44, 30, -30, 105, width=5, color=(112, 255, 154, 140))
        _draw_green_arc(layer, (cx + 18, cy + 12), 28, 18, -18, 98, width=3, color=(230, 255, 238, 165))

    fr.blit(layer, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
    return fr


def _dash_fx(old, fighter, progress):
    cw = max(280, old.get_width() + 140)
    fr = pygame.Surface((cw, old.get_height()), pygame.SRCALPHA)
    center_x = (cw - old.get_width()) // 2
    center_y = 0
    layer = pygame.Surface(fr.get_size(), pygame.SRCALPHA)
    d = 1 if fighter.facing >= 0 else -1
    base_x = cw // 2 - d * 8
    base_y = sprites.GY - 70

    # Fantasmas / afterimages do corpo para corrida supersônica.
    ghosts = [
        _afterimage_layer(old, center_x - d * 20, center_y, tint=(74, 180, 98), alpha=52),
        _afterimage_layer(old, center_x - d * 38, center_y + 1, tint=(92, 220, 126), alpha=34),
        _afterimage_layer(old, center_x - d * 56, center_y + 2, tint=(190, 255, 206), alpha=20),
    ]
    if d < 0:
        ghosts = [(_afterimage_layer(old, center_x + 20, center_y, tint=(74, 180, 98), alpha=52))[0:2],
                  (_afterimage_layer(old, center_x + 38, center_y + 1, tint=(92, 220, 126), alpha=34))[0:2],
                  (_afterimage_layer(old, center_x + 56, center_y + 2, tint=(190, 255, 206), alpha=20))[0:2]]
    for ghost, pos in ghosts:
        fr.blit(ghost, pos)

    # Raias verdes na trajetória.
    for i in range(6):
        py = base_y - 18 + i * 12
        length = 50 + i * 9
        alpha = 40 + i * 10
        col = (90, 255, 146, alpha)
        pygame.draw.line(layer, col, (base_x - d * length, py), (base_x - d * 8, py), 3 if i % 2 == 0 else 2)
    _additive_circle(layer, GREEN, (base_x, base_y), 18 + int(progress * 10), 75)
    _additive_circle(layer, GREEN_HI, (base_x, base_y), 9 + int(progress * 4), 95)

    # Arco frontal nos avanços especiais.
    if fighter.move and fighter.move.slot in {"f_sk", "sp_ult", "il_ult", "air_sp_ult", "air_il_ult"}:
        arc_center = (base_x + d * 34, base_y + 2)
        if d > 0:
            _draw_green_arc(layer, arc_center, 44, 28, -60, 52, width=5, color=(116, 255, 160, 135))
            _draw_green_arc(layer, arc_center, 28, 16, -52, 42, width=3, color=(230, 255, 236, 165))
        else:
            _draw_green_arc(layer, arc_center, 44, 28, 128, 240, width=5, color=(116, 255, 160, 135))
            _draw_green_arc(layer, arc_center, 28, 16, 138, 232, width=3, color=(230, 255, 236, 165))

    fr.blit(layer, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
    fr.blit(old, (center_x, center_y))
    return fr


def _axe_fx(fr, fighter, progress):
    old = fr
    cw = 440
    fr = pygame.Surface((cw, old.get_height()), pygame.SRCALPHA)
    a = pygame.Surface(fr.get_size(), pygame.SRCALPHA)
    d = 1 if fighter.facing >= 0 else -1
    theta = math.radians(15 + 32 * progress)
    pivot = (cw // 2 - 174 + 42, sprites.GY - 15)

    def pt(x, y):
        return (
            int(pivot[0] + x * math.cos(theta) - y * math.sin(theta)),
            int(pivot[1] + x * math.sin(theta) + y * math.cos(theta)),
        )

    # Machado atrás do sprite.
    pygame.draw.line(a, (54, 28, 24), pt(0, 0), pt(0, -181), 12)
    pygame.draw.line(a, (119, 49, 35), pt(0, 0), pt(0, -181), 8)
    pygame.draw.line(a, (176, 82, 49), pt(-2, -4), pt(-2, -177), 2)
    points = [(-9, -170), (8, -221), (45, -214), (83, -204), (84, -180), (75, -153), (57, -135), (24, -149)]
    pygame.draw.polygon(a, (38, 37, 42), [pt(x, y) for x, y in points])
    pygame.draw.polygon(a, (214, 216, 220), [pt(x, y) for x, y in [(-4, -171), (11, -215), (45, -208), (78, -199), (78, -181), (70, -155), (56, -141), (27, -154)]])
    pygame.draw.polygon(a, (132, 139, 149), [pt(x, y) for x, y in [(70, -202), (78, -199), (78, -181), (70, -155), (56, -141), (52, -148), (64, -160), (71, -183)]])
    pygame.draw.line(a, (250, 250, 250), pt(12, -211), pt(60, -201), 2)

    # Arco verde do chute machado.
    trail = pygame.Surface(fr.get_size(), pygame.SRCALPHA)
    arc_center = (cw // 2 + d * 14, sprites.GY - 70)
    if d > 0:
        _draw_green_arc(trail, arc_center, 76, 62, -102, 26, width=6, color=(92, 255, 144, 110))
        _draw_green_arc(trail, arc_center, 56, 42, -98, 18, width=3, color=(225, 255, 232, 150))
    else:
        _draw_green_arc(trail, arc_center, 76, 62, 154, 282, width=6, color=(92, 255, 144, 110))
        _draw_green_arc(trail, arc_center, 56, 42, 162, 278, width=3, color=(225, 255, 232, 150))
    _additive_circle(trail, GREEN, (arc_center[0] + d * 10, arc_center[1] - 8), 16, 60)

    if d < 0:
        a = pygame.transform.flip(a, True, False)
    fr.blit(trail, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
    fr.blit(a, (0, 0))
    fr.blit(old, ((cw - old.get_width()) // 2, 0))
    return fr


def attack_frame(fr, fighter):
    m = fighter.move
    slot = m.slot
    f = max(0, fighter.move_f)
    t = f - m.startup
    active = 0 <= t < m.active
    d = 1 if fighter.facing >= 0 else -1

    if slot in BARRAGES and active:
        phase = int(t // max(1, m.rehit or 1))
        alternating = slot != "hv"
        kick = slot in ("f_hv", "f_sp", "ult") and phase % 5 == 4
        fin = t + (m.rehit or 1) >= m.active
        pose = dict(
            ground=not slot.startswith("air_"),
            lean=16 if not fin else 23,
            leg_f=(26, 2),
            leg_b=(-40, -12),
            arm_f=(92, 87),
            arm_b=(-28, 110),
            adam_gold_eyes=slot in ("sk_ult", "air_sk_ult"),
        )
        if alternating and phase % 2:
            pose.update(arm_b=(92, 87), arm_f=(12, 122))
        if kick or (slot == "sk_ult" and fin):
            pose.update(leg_f=(94, 89), arm_f=(15, 116), arm_b=(-22, 105), lean=-8)
        cw = 260
        fr = sprites.render_pose(fighter.data.rig, sprites.full(pose), canvas=(cw, sprites.CH), anchor=(cw // 2, sprites.GY))
        fr = _draw_barrage_vfx(fr, fighter, t, alternating=alternating, kick=kick, fin=fin)
        if d < 0:
            fr = pygame.transform.flip(fr, True, False)

    elif slot == "sk" and f < m.startup + m.active + 3:
        progress = max(0, min(1, (f - m.startup + 4) / 8))
        fr = _axe_fx(fr, fighter, progress)

    elif slot in DASHERS and f < m.startup + m.active + 5:
        span = max(1, m.startup + max(1, m.active))
        progress = max(0.0, min(1.0, f / span))
        fr = _dash_fx(fr, fighter, progress)

    return fr


def backdrop(surf, fighters):
    for fighter in fighters:
        if fighter.data.id != "adam" or fighter.state != "attack" or not fighter.move:
            continue
        m = fighter.move
        f = fighter.move_f
        if m.slot not in ("sk", "sp_ult", "il_ult", "air_sp_ult", "air_il_ult") or not 0 <= f < m.startup + m.active + 4:
            continue
        layer = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
        alpha = min(225, max(0, int(225 * (f + 1) / 4)))
        layer.fill((0, 0, 0, alpha))
        w, h = surf.get_size()
        # Linhas cinemáticas + clarão verde, como no vídeo.
        for n in range(9):
            y = (n * 39 + int(f * 2)) % h
            pygame.draw.line(layer, (130, 130, 140, 85), (0, y), (w, y), 1 + (n % 3 == 0))
        pulse_y = h // 2 + int(math.sin(f * 0.7) * 10)
        pygame.draw.rect(layer, (48, 118, 66, 95), (0, pulse_y - 42, w, 84))
        pygame.draw.rect(layer, (112, 255, 160, 52), (0, pulse_y - 12, w, 24))
        # Clarão central suave.
        glow = pygame.Surface((w, h), pygame.SRCALPHA)
        _additive_circle(glow, GREEN, (w // 2, h // 2), min(w, h) // 4, 34)
        _additive_circle(glow, GREEN_HI, (w // 2, h // 2), min(w, h) // 8, 26)
        surf.blit(layer, (0, 0))
        surf.blit(glow, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)

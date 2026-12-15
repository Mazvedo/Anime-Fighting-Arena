"""Gerador de sprites de pixel art por código (rig 2D com poses).

Cada personagem é descrito por um dicionário `rig` (cores, cabelo, armadura...)
e por poses. As poses são interpoladas em frames pré-renderizados (cache).
Para trocar por sprites desenhados à mão, veja assets/README.md: um
spritesheet + animations.json substitui qualquer animação pelo nome."""
import stand_motion
import math

import pygame
from renders import sprite_detail
from renders import style_finish

CW, CH = 112, 420          # tamanho do quadro (ampla folga vertical para golpes aéreos e punhos colossais)
CX, GY = 56, 290           # âncora: centro dos pés
OUT = (24, 16, 30)

TORSO, UARM, FARM, THIGH, SHIN, HEADR = 24.0, 13.0, 12.0, 18.0, 18.0, 9.0

BASE = dict(lean=6.0, hip=(0.0, 0.0), head=(1.0, 0.0), arm_f=(35.0, 120.0),
            arm_b=(-5.0, 85.0), leg_f=(22.0, 3.0), leg_b=(-24.0, -10.0), ground=True,
            stretch_f=1.0, stretch_b=1.0, stretch_lf=1.0, stretch_lb=1.0,
            fist_f=3.8, fist_b=3.8)

HAIR = {
    "mystic_gohan": [(-9, 3), (-16, -3), (-12, -9), (-18, -17), (-9, -16), (-13, -27),
                     (-4, -19), (0, -31), (5, -21), (11, -28), (9, -16), (17, -18),
                     (12, -9), (11, -2), (6, -4), (1, -2), (-3, -5), (-7, -1)],
    "gohan_beast": [(-9, 3), (-16, -4), (-12, -10), (-18, -19), (-9, -18), (-14, -29),
             (-4, -21), (0, -33), (5, -22), (12, -30), (9, -17), (18, -20), (12, -10),
             (11, -2), (6, -4), (1, -2), (-3, -5), (-7, -1)],
    "aizen": [(-9, 4), (-15, 0), (-13, -5), (-17, -11), (-11, -13), (-8, -18),
              (-3, -16), (1, -21), (6, -17), (11, -19), (13, -12), (15, -5), (14, 2),
              (10, 5), (8, 1), (4, -2), (1, -1), (-2, 2), (-6, 6), (-10, 9)],
    "whitebeard": [(-9, 2), (-12, -3), (-9, -8), (-4, -10), (2, -10), (7, -7), (9, -2), (6, 2), (-5, 2)],
    "saitama": [(-8, 1), (-8, -5), (-5, -9), (1, -10), (6, -7), (8, -2), (5, 2), (-2, 2)],
    "golden_frieza": [(-9, 2), (-10, -4), (-7, -9), (-2, -11), (4, -10), (9, -6), (10, 1), (4, 2), (-3, 2)],
    "sanji": [(-9, 3), (-12, -2), (-10, -8), (-4, -12), (3, -12), (9, -8), (11, -2), (10, 6), (7, 4), (5, -2), (1, -3), (-4, -1), (-7, 2)],
    "vegetto": [(-9, 3), (-16, -2), (-12, -8), (-19, -15), (-10, -14), (-14, -25), (-5, -18),
                (-1, -30), (4, -20), (11, -28), (9, -16), (17, -17), (12, -9), (14, -3),
                (9, -4), (6, 2), (4, -4), (2, 3), (0, -4), (-3, -2), (-6, 1)],
    "base_goku": [(-9, 3), (-18, -1), (-13, -6), (-20, -13), (-11, -12), (-16, -23),
                  (-5, -15), (-2, -28), (3, -17), (10, -26), (9, -14), (18, -16),
                  (12, -8), (15, -2), (9, -3), (5, 0), (2, -4), (-1, 0), (-4, -4), (-7, 0)],
    "ssj3": [(-9, 2), (-18, -2), (-13, -8), (-20, -16), (-10, -15), (-14, -26), (-5, -18), (-1, -30), (4, -20), (10, -27), (9, -16), (17, -17), (11, -8),
             (-16, 2), (-25, 10), (-19, 14), (-29, 22), (-22, 27), (-31, 35), (-24, 40), (-28, 50), (-20, 47), (-22, 56), (-15, 48),
             (-13, 35), (-16, 23), (-11, 12), (-9, 2)],
    "goku": [(-9, 3), (-16, -2), (-12, -6), (-18, -13), (-10, -12), (-14, -22), (-5, -15),
             (-2, -26), (3, -16), (9, -25), (8, -14), (16, -16), (11, -8), (13, -3),
             (8, -4), (5, -1), (2, -5), (-1, -1), (-4, -5), (-7, -1)],
    "vegeta": [(-9, 3), (-15, -3), (-11, -8), (-16, -15), (-8, -15), (-11, -25), (-3, -18),
               (0, -31), (4, -19), (10, -27), (9, -15), (16, -16), (11, -8), (10, -2),
               (6, -4), (2, -2), (-2, -4), (-6, -1)],
    "broly": [(-10, 3), (-15, -1), (-12, -6), (-18, -11), (-11, -13), (-15, -21), (-7, -18),
              (-8, -28), (-2, -21), (0, -31), (4, -22), (9, -28), (7, -19), (15, -21),
              (10, -12), (18, -10), (12, -5), (14, 1), (9, 2), (6, -3), (2, -5),
              (-1, -3), (-5, -5), (-8, -2)],
    "luffy": [(-9, 3), (-12, 1), (-11, -3), (-13, -7), (-8, -9), (-4, -12), (0, -10),
              (5, -12), (9, -8), (12, -5), (10, -2), (11, 1), (8, 2), (5, -2), (1, -1),
              (-3, -3), (-7, -1)],
    "naruto": [(-9, 3), (-14, -1), (-11, -5), (-16, -12), (-9, -11), (-12, -20), (-4, -14),
               (-1, -23), (3, -15), (9, -21), (8, -11), (15, -13), (11, -6), (10, -1),
               (6, -4), (1, -2), (-3, -5), (-7, -1)],
    "zoro": [(-9, 2), (-11, -3), (-10,-8), (-8,-8), (-7,-12), (-4,-11), (-2,-13), (0,-11), (3,-13), (5,-10), (7,-11), (9,-7), (10,-4), (7,-3), (3,-4), (-2,-3), (-6,0)],
    "itachi": [(-10, 4), (-11, -3), (-9, -9), (-5, -13), (2, -13), (8, -9), (10, -2),
               (11, 12), (8, 17), (7, 4), (6, -3), (-5, -3), (-6, 5), (-7, 16), (-10, 11)],
    "sasuke": [(-9, 3), (-14, -2), (-10, -7), (-15, -13), (-7, -12), (-9, -20), (-2, -14),
               (3, -21), (6, -13), (13, -15), (9, -8), (12, -3), (8, 1), (4, -2),
               (0, -3), (-4, -1), (-7, 1)],
    "obito": [(-9, 3), (-17, -2), (-12, -8), (-19, -15), (-11, -13), (-14, -24), (-5, -18),
               (0, -28), (5, -18), (12, -23), (10, -14), (18, -15), (13, -7), (14, -1),
               (9, -3), (5, -1), (1, -4), (-3, -1), (-7, 1)],
    "ichigo": [(-9, 3), (-15, -1), (-11, -6), (-16, -12), (-9, -11), (-12, -21), (-4, -14),
               (-1, -24), (4, -16), (10, -21), (9, -11), (16, -13), (11, -6), (10, -1),
               (6, -4), (1, -2), (-3, -5), (-7, -1)],
    "byakuya": [(-9, 3), (-14, 10), (-12, 18), (-8, 12), (-6, -8), (-2, -13), (3, -13),
                (8, -9), (10, -3), (7, 0), (3, -2), (-1, -2), (-5, 0)],
    "yuji": [(-9, 3), (-15, -2), (-11, -6), (-16, -13), (-9, -12), (-12, -21), (-4, -15),
             (-1, -24), (4, -16), (10, -21), (9, -11), (16, -13), (11, -6), (10, -1),
             (6, -4), (1, -2), (-3, -5), (-7, -1)],
    "gojo": [(-9, 3), (-16, -3), (-12, -8), (-17, -15), (-9, -14), (-13, -23), (-4, -16),
             (0, -26), (5, -17), (11, -23), (9, -12), (17, -15), (12, -7), (11, -1),
             (6, -4), (1, -2), (-3, -5), (-7, -1)],
    "gon": [(-9, 3), (-16, -3), (-11, -8), (-17, -16), (-8, -15), (-12, -25), (-4, -17),
            (0, -29), (4, -18), (11, -26), (9, -14), (17, -16), (12, -7), (11, -1),
            (6, -4), (1, -2), (-3, -5), (-7, -1)],
    "adult_gon": [(-9, 3), (-15, -6), (-18, -22), (-16, -44), (-10, -64), (-2, -74),
                 (6, -66), (12, -46), (14, -24), (11, -6), (7, -3), (2, -1), (-3, -3), (-7, -1)],
    "killua": [(-9, 3), (-16, -2), (-12, -7), (-18, -14), (-9, -13), (-14, -22), (-4, -15),
               (0, -25), (5, -16), (12, -22), (10, -12), (18, -14), (13, -6), (11, -1),
               (6, -4), (1, -2), (-3, -5), (-7, -1)],
    "jotaro": [(-9, 3), (-15, -2), (-11, -7), (-16, -14), (-8, -13), (-12, -23), (-4, -16),
               (0, -28), (4, -17), (11, -24), (9, -13), (17, -15), (12, -7), (11, -1),
               (6, -4), (1, -2), (-3, -5), (-7, -1)],
    "jotaro_cap": [(-9, -2), (-12, 3), (-9, 6), (-5, 4), (-6, -3)],
    "dio": [(-9, 6), (-12, 1), (-10, -4), (-14, -10), (-8, -11), (-11, -18), (-4, -14),
            (0, -20), (3, -14), (8, -18), (7, -11), (12, -11), (9, -6), (10, -3),
            (6, -5), (3, -4), (0, -5), (-3, -4), (-6, -2)],
    "deku": [(-9, 3), (-16, -2), (-12, -6), (-18, -13), (-10, -12), (-15, -22), (-5, -15),
             (-1, -27), (4, -17), (10, -25), (9, -14), (17, -16), (12, -8), (14, -3),
             (8, -4), (4, -1), (1, -5), (-2, -1), (-5, -5), (-7, -1)],
    "ippo": [(-9, 3), (-15, -2), (-11, -7), (-16, -13), (-8, -13), (-12, -21), (-4, -15),
              (0, -23), (4, -15), (10, -21), (8, -12), (16, -14), (11, -7), (12, -1),
              (7, -3), (3, -1), (-1, -4), (-5, -1), (-8, -2)],
    "mui": [(-10, 4), (-18, -3), (-13, -8), (-20, -16), (-10, -15), (-15, -27),
            (-5, -18), (-1, -33), (4, -20), (11, -30), (9, -16), (19, -19),
            (13, -9), (15, -3), (9, -5), (5, -1), (2, -6), (-1, -1), (-4, -6), (-8, -1)],
    "todoroki": [(-9, 3), (-15, -3), (-11, -8), (-16, -15), (-8, -14), (-11, -23), (-3, -16),
                 (1, -25), (5, -16), (11, -22), (9, -12), (16, -14), (11, -7), (12, -2),
                 (8, -3), (4, -1), (0, -4), (-4, -1), (-7, -3)],
    "gogeta": [(-9, 3), (-17, -2), (-12, -8), (-20, -15), (-10, -14), (-15, -25), (-5, -18),
               (-1, -31), (4, -20), (11, -28), (9, -16), (18, -17), (12, -9), (14, -3),
               (9, -4), (6, 2), (4, -4), (2, 3), (0, -4), (-3, -2), (-6, 1)],
    "gogeta_ssj4": [(-10, 3), (-18, -3), (-14, -10), (-21, -18), (-11, -17), (-16, -29),
                    (-5, -21), (-1, -35), (5, -23), (12, -32), (10, -18), (19, -21),
                    (13, -11), (15, -4), (9, -5), (6, 2), (3, -4), (1, 2), (-2, -4), (-5, -1), (-8, 2)],
    "super_buu": [(-8, 2), (-10, -5), (-7, -10), (0, -11), (6, -9), (9, -3), (4, 2), (-4, 2)],
    "kid_buu": [(-8, 2), (-10, -5), (-6, -10), (0, -11), (5, -9), (8, -2), (4, 2), (-4, 2)],
    "aizen_tybw": [(-9, 4), (-14, -1), (-12, -7), (-9, -12), (-4, -16), (1, -18), (6, -16), (10, -12),
                    (13, -6), (13, 0), (10, 4), (7, 1), (4, -3), (1, -2), (-2, 0), (-6, 3)],
    "rukia": [(-12, 5), (-11, -3), (-8, -10), (-2, -13), (4, -13), (9, -8), (10, -1), (13, 4), (8, 5), (5, 0.5), (2, -2), (-2, -2), (-6, 3)],
    "ulquiorra": [(-9, 4), (-11, -3), (-8, -10), (-2, -12), (4, -12), (9, -7), (10, 0), (8, 5), (5, 2), (2, -2), (-2, -2), (-6, 3)],
    "pain": [(-9,4),(-14,2),(-16,-4),(-11,-4),(-15,-11),(-8,-9),(-10,-17),(-3,-13),(0,-20),(4,-14),(8,-18),(9,-12),(15,-12),(12,-7),(16,-3),(10,-2),(10,3),(6,1),(3,-2),(1,2),(-2,-3),(-5,1)],
    "rocklee": [(-9,4),(-11,2),(-12,-2),(-12,-7),(-10,-12),(-7,-15),(-2,-17),(3,-17),(8,-15),(10,-12),(12,-7),(12,-2),(11,2),(8,4),(4,3),(0,2),(-4,3),(-7,4)],
    # David Martinez: topete alto com laterais raspadas.
    "david": [(-8,4),(-13,1),(-14,-6),(-12,-13),(-8,-18),(-4,-24),(1,-30),(6,-28),(9,-21),(12,-12),(12,-4),(10,1),(7,4),(4,2),(2,-2),(0,2),(-3,1),(-6,3)]
}


# Silhuetas específicas: o cabelo não deve parecer a mesma coroa pontuda
# com outra cor. O desenho segue a cabeça do rig em todos os movimentos.
HAIR.update({
    # Gon: laterais mais estreitas e topo muito alto, quase vertical.
    "gon": [(-9,3),(-11,-2),(-12,-11),(-13,-20),(-10,-28),(-7,-23),(-6,-34),(-2,-28),(0,-35),(4,-28),(7,-32),(9,-22),(12,-25),(12,-12),(10,-3),(7,0),(5,-4),(2,-1),(-2,-4),(-5,1)],
    # Killua: mechas soltas, mais baixas e arredondadas, franja irregular.
    "killua": [(-9,4),(-14,1),(-12,-4),(-17,-7),(-11,-9),(-15,-16),(-8,-14),(-7,-20),(-2,-17),(1,-23),(5,-17),(10,-19),(10,-13),(16,-13),(13,-8),(17,-5),(10,-3),(9,3),(5,-2),(3,2),(0,-5),(-4,0),(-6,-3)],
    # Yuji/Sukuna: laterais curtas e topo compacto, não cabelo Saiyajin.
    "yuji": [(-9,3),(-11,-2),(-10,-7),(-12,-11),(-7,-12),(-8,-16),(-3,-14),(0,-19),(4,-15),(8,-17),(9,-12),(13,-12),(11,-7),(10,-3),(7,0),(5,-3),(2,-1),(-1,-4),(-5,-1)],
    # Deku: cachos volumosos em grupos irregulares.
    "deku": [(-9,4),(-13,2),(-15,-2),(-11,-5),(-17,-8),(-13,-12),(-8,-13),(-10,-18),(-6,-21),(-2,-18),(1,-24),(5,-22),(7,-17),(11,-20),(15,-16),(12,-12),(17,-11),(17,-6),(12,-3),(10,2),(6,-2),(4,2),(0,-4),(-3,1),(-5,-3)],
    # Ippo: cabelo preto curto, espetado e compacto.
    "ippo": [(-9,3),(-12,-2),(-10,-6),(-12,-10),(-8,-11),(-9,-15),(-4,-13),(-2,-17),(1,-13),(5,-16),(7,-11),(12,-12),(10,-6),(11,-2),(7,0),(3,-3),(0,-1),(-4,-4),(-7,0)],
    # Todoroki: franja dividida; formato mais curto que os penteados Saiyajin.
    "todoroki": [(-9,4),(-12,1),(-12,-5),(-10,-11),(-6,-15),(-2,-16),(3,-16),(8,-14),(12,-10),(13,-5),(11,2),(8,3),(6,-2),(3,1),(1,-4),(-1,2),(-4,-3),(-6,2)],
    # Gojo: mechas superiores irregulares e mais longas de um lado.
    "gojo": [(-9,3),(-15,-2),(-11,-6),(-16,-11),(-10,-12),(-13,-20),(-6,-17),(-3,-26),(1,-21),(6,-28),(8,-20),(14,-23),(11,-15),(17,-16),(13,-9),(16,-4),(10,-1),(7,3),(5,-4),(1,-1),(-2,-5),(-5,-1)],
    # Uryu: cabelo liso escuro, com mecha de lado em vez de coroa espinhosa.
    "uryu": [(-9,4),(-11,0),(-11,-6),(-8,-12),(-3,-14),(4,-14),(9,-11),(12,-6),(11,-1),(7,5),(6,-1),(3,-5),(-1,-2),(-4,1),(-7,3)],
    # Madara: cabelo longo e volumoso, com mechas laterais e comprimento atrás da cabeça.
    "madara": [(-10,4),(-15,0),(-17,-5),(-13,-12),(-9,-18),(-6,-25),(-1,-21),(3,-28),(8,-23),(12,-16),(14,-8),(13,-2),(16,6),(15,18),(11,33),(7,45),(3,58),(-1,66),(-4,54),(-7,38),(-9,22),(-10,8),(-6,3),(-1,-4),(4,-2),(6,4)],
})


def P(**kw):
    return kw


def full(p):
    q = dict(BASE)
    q.update(p)
    return q


def lerp_pose(a, b, t):
    out = {}
    for k, va in a.items():
        vb = b.get(k, va)
        if k == "ground":
            out[k] = vb if t >= 0.5 else va
        elif isinstance(va, str) or isinstance(vb, str) or isinstance(va, bool) or isinstance(vb, bool):
            out[k] = vb if t >= 0.5 else va
        elif isinstance(va, tuple) and isinstance(vb, tuple):
            out[k] = tuple(x + (y - x) * t for x, y in zip(va, vb))
        elif isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            out[k] = va + (vb - va) * t
        else:
            out[k] = vb if t >= 0.5 else va
    return out


def sample(keys, u):
    """Amostra uma lista de keyframes (parciais) em u em [0, 1]."""
    keys = [full(k) for k in keys]
    if len(keys) == 1:
        return keys[0]
    pos = u * (len(keys) - 1)
    i = min(int(pos), len(keys) - 2)
    return lerp_pose(keys[i], keys[i + 1], pos - i)


# ------------------------------------------------------------------ poses
CROUCH = P(lean=18, hip=(1, 0), leg_f=(85, -40), leg_b=(55, -70), arm_f=(48, 118),
           arm_b=(10, 95), head=(2, 1))
GUARD = P(lean=10, arm_f=(50, 165), arm_b=(40, 150), leg_f=(28, 5), leg_b=(-26, -8))
LYING = P(lean=-86, head=(-2, 3), arm_f=(95, 95), arm_b=(-95, -95), leg_f=(82, 86),
          leg_b=(76, 84), hip=(0, 0))

STATIC = {
    "crouch": CROUCH,
    "jump_up": P(ground=False, lean=4, arm_f=(60, 140), arm_b=(10, 120),
                 leg_f=(50, -40), leg_b=(-10, -60)),
    "jump_down": P(ground=False, lean=2, arm_f=(55, 125), arm_b=(0, 100),
                   leg_f=(25, 10), leg_b=(-15, 0)),
    "block_stand": GUARD,
    "block_crouch": dict(CROUCH, arm_f=(50, 165), arm_b=(40, 150)),
    "hit_stand": P(lean=-14, head=(-3, 1), arm_f=(-20, 40), arm_b=(-35, 20),
                   leg_f=(10, 0), leg_b=(-18, -8)),
    "hit_crouch": dict(CROUCH, lean=6, head=(-3, 1), arm_f=(-10, 40), arm_b=(-25, 20)),
    "airhit": P(ground=False, lean=-50, hip=(0, -4), head=(-4, -1), arm_f=(-70, -40),
                arm_b=(-90, -60), leg_f=(50, 20), leg_b=(35, 10)),
    "knockdown": LYING,
    "dash": P(lean=22, arm_f=(-30, 60), arm_b=(-50, 40), leg_f=(55, 10), leg_b=(-45, -40)),
    "backdash": P(ground=False, lean=-12, arm_f=(50, 150), arm_b=(40, 140),
                  leg_f=(20, -5), leg_b=(-35, -45)),
}

GETUP = [LYING, dict(CROUCH, lean=30), CROUCH, BASE]

ATTACKS = {
    "punch_light": [P(lean=3, arm_f=(30, 160), arm_b=(20, 150)),
                    P(lean=14, hip=(2, 0), arm_f=(86, 92), arm_b=(20, 150),
                      leg_f=(30, 5), leg_b=(-30, -12)),
                    P(lean=14, hip=(2, 0), arm_f=(86, 92), arm_b=(20, 150),
                      leg_f=(30, 5), leg_b=(-30, -12)),
                    P()],
    "punch_heavy": [P(lean=-6, arm_f=(-60, -20), arm_b=(30, 140), leg_f=(30, 10), leg_b=(-30, -14)),
                    P(lean=22, hip=(4, 0), arm_f=(88, 90), arm_b=(-30, 20),
                      leg_f=(40, 20), leg_b=(-35, -20)),
                    P(lean=22, hip=(4, 0), arm_f=(88, 90), arm_b=(-30, 20),
                      leg_f=(40, 20), leg_b=(-35, -20)),
                    P(lean=8)],
    "kick_light": [P(lean=0, leg_f=(60, -30), arm_f=(40, 140), arm_b=(20, 130)),
                   P(lean=-8, leg_f=(82, 88), leg_b=(-8, -2), arm_f=(50, 120), arm_b=(-20, 60)),
                   P(lean=-8, leg_f=(82, 88), leg_b=(-8, -2), arm_f=(50, 120), arm_b=(-20, 60)),
                   P()],
    "kick_heavy": [P(lean=-4, leg_f=(70, -50), arm_f=(40, 140), arm_b=(20, 130)),
                   P(lean=-18, leg_f=(100, 82), leg_b=(-6, -2), arm_f=(60, 110), arm_b=(-40, 40)),
                   P(lean=-18, leg_f=(100, 82), leg_b=(-6, -2), arm_f=(60, 110), arm_b=(-40, 40)),
                   P()],
    "cr_punch": [dict(CROUCH, arm_f=(30, 160)),
                 dict(CROUCH, lean=24, arm_f=(86, 92)),
                 dict(CROUCH, lean=24, arm_f=(86, 92)), CROUCH],
    "cr_kick": [CROUCH,
                dict(CROUCH, lean=-20, leg_f=(86, 88), leg_b=(50, -60), arm_f=(20, 100)),
                dict(CROUCH, lean=-20, leg_f=(86, 88), leg_b=(50, -60), arm_f=(20, 100)),
                CROUCH],
    "uppercut": [dict(CROUCH, arm_f=(-30, -20)),
                 P(lean=8, arm_f=(170, 175), arm_b=(20, 150), leg_f=(30, 5), leg_b=(-20, -5)),
                 P(lean=8, arm_f=(170, 175), arm_b=(20, 150), leg_f=(30, 5), leg_b=(-20, -5)),
                 P()],
    "overhead": [P(lean=-4, arm_f=(175, 175), arm_b=(170, 170)),
                 P(lean=24, hip=(3, 0), arm_f=(70, 30), arm_b=(65, 25), leg_f=(35, 10)),
                 P(lean=24, hip=(3, 0), arm_f=(70, 30), arm_b=(65, 25), leg_f=(35, 10)),
                 P(lean=8)],
    "air_punch": [P(ground=False, lean=4, arm_f=(30, 160), leg_f=(40, -40), leg_b=(-5, -50)),
                  P(ground=False, lean=15, arm_f=(88, 90), leg_f=(40, -40), leg_b=(-5, -50)),
                  P(ground=False, lean=15, arm_f=(88, 90), leg_f=(40, -40), leg_b=(-5, -50)),
                  P(ground=False, leg_f=(25, 10), leg_b=(-15, 0))],
    "air_kick": [P(ground=False, lean=0, leg_f=(50, -40), leg_b=(-5, -50)),
                 P(ground=False, lean=-10, leg_f=(65, 72), leg_b=(-5, -50), arm_f=(60, 20), arm_b=(-60, -20)),
                 P(ground=False, lean=-10, leg_f=(65, 72), leg_b=(-5, -50), arm_f=(60, 20), arm_b=(-60, -20)),
                 P(ground=False, leg_f=(25, 10), leg_b=(-15, 0))],
    "air_slam": [P(ground=False, lean=-6, arm_f=(170, 175), arm_b=(160, 170), leg_f=(40, -40), leg_b=(-5, -50)),
                 P(ground=False, lean=22, arm_f=(60, 40), arm_b=(55, 35), leg_f=(40, -40), leg_b=(-5, -50)),
                 P(ground=False, lean=22, arm_f=(60, 40), arm_b=(55, 35), leg_f=(40, -40), leg_b=(-5, -50)),
                 P(ground=False, leg_f=(25, 10), leg_b=(-15, 0))],
    "kamehameha": [
        # Frame 0: junta os dois braços/mãos na cintura ao lado do corpo
        P(lean=-6, hip=(0, 1), arm_f=(55, 145), arm_b=(45, 135), leg_f=(34, 8), leg_b=(-32, -12)),
        # Frame 1: concentra energia com as mãos juntas na cintura/quadril
        P(lean=-4, hip=(0, 2), arm_f=(52, 150), arm_b=(48, 142), leg_f=(36, 10), leg_b=(-34, -14)),
        # Frame 2: dispara as duas mãos para frente soltando o Kamehameha!
        P(lean=18, hip=(3, 0), arm_f=(89, 90), arm_b=(84, 89), leg_f=(40, 14), leg_b=(-36, -16)),
        # Frame 3: pós-disparo sustentando a postura
        P(lean=14, hip=(2, 0), arm_f=(86, 92), arm_b=(80, 90), leg_f=(34, 8), leg_b=(-30, -10)),
    ],
    "cast": [P(lean=-5, arm_f=(-30, 20), arm_b=(-45, 10), leg_f=(35, 10), leg_b=(-32, -12)),
             P(lean=16, arm_f=(88, 90), arm_b=(80, 88), leg_f=(35, 10), leg_b=(-32, -12)),
             P(lean=16, arm_f=(88, 90), arm_b=(80, 88), leg_f=(35, 10), leg_b=(-32, -12)),
             P(lean=10, arm_f=(60, 100), arm_b=(50, 90))],
    "cast_big": [P(lean=-8, arm_f=(170, 175), arm_b=(165, 170), leg_f=(38, 10), leg_b=(-34, -14)),
                 P(lean=20, arm_f=(88, 90), arm_b=(82, 88), leg_f=(40, 10), leg_b=(-38, -14)),
                 P(lean=20, arm_f=(88, 90), arm_b=(82, 88), leg_f=(40, 10), leg_b=(-38, -14)),
                 P(lean=10, arm_f=(60, 100), arm_b=(50, 90))],
    "air_cast": [P(ground=False, lean=-4, arm_f=(-30, 20), arm_b=(-45, 10), leg_f=(40, -40), leg_b=(-5, -50)),
                 P(ground=False, lean=16, arm_f=(88, 90), arm_b=(80, 88), leg_f=(40, -40), leg_b=(-5, -50)),
                 P(ground=False, lean=16, arm_f=(88, 90), arm_b=(80, 88), leg_f=(40, -40), leg_b=(-5, -50)),
                 P(ground=False, leg_f=(25, 10), leg_b=(-15, 0))],
    "rush": [P(lean=18, arm_f=(10, 60), arm_b=(-40, 40), leg_f=(40, 10), leg_b=(-38, -14)),
             P(lean=22, arm_f=(88, 92), arm_b=(-50, 40), leg_f=(40, 10), leg_b=(-38, -14)),
             P(lean=22, arm_f=(-50, 40), arm_b=(86, 92), leg_f=(45, 20), leg_b=(-30, -10)),
             P(lean=10)],
    "teleport": [P(lean=0, arm_f=(60, 170), arm_b=(20, 120)),
                 P(lean=-10, leg_f=(82, 86), leg_b=(-8, -2), arm_f=(50, 120), arm_b=(-20, 60)),
                 P(lean=-10, leg_f=(82, 86), leg_b=(-8, -2), arm_f=(50, 120), arm_b=(-20, 60)),
                 P()],
        "shoot_snap_kick": [
        P(lean=-4, leg_f=(55, -25), arm_f=(50, 120), arm_b=(-30, 55), deku_cowling=True, deku_fajin=True),
        P(lean=-16, hip=(3, 0), leg_f=(92, 90), stretch_lf=1.22, leg_b=(-12, -4), arm_f=(70, 110), deku_cowling=True, deku_fajin=True),
        P(lean=-16, hip=(3, 0), leg_f=(92, 90), stretch_lf=1.22, leg_b=(-12, -4), arm_f=(70, 110), deku_cowling=True, deku_fajin=True),
        P(deku_cowling=True),
    ],
    "shoot_axe_kick": [
        P(lean=-18, leg_f=(165, 168), stretch_lf=1.15, arm_f=(-45, 30), arm_b=(50, 130), deku_cowling=True, deku_fajin=True),
        P(lean=26, hip=(4, 0), leg_f=(74, 68), stretch_lf=1.25, leg_b=(-28, -12), arm_f=(-35, 35), deku_cowling=True, deku_fajin=True),
        P(lean=26, hip=(4, 0), leg_f=(74, 68), stretch_lf=1.25, leg_b=(-28, -12), arm_f=(-35, 35), deku_cowling=True, deku_fajin=True),
        P(lean=8, deku_cowling=True),
    ],
    "shoot_crescent_kick": [
        P(lean=-8, leg_f=(68, -42), arm_f=(60, 115), arm_b=(-40, 40), deku_cowling=True, deku_fajin=True),
        P(lean=-22, hip=(4, 0), leg_f=(112, 108), stretch_lf=1.28, leg_b=(-8, 0), arm_f=(85, 95), deku_cowling=True, deku_fajin=True),
        P(lean=-22, hip=(4, 0), leg_f=(112, 108), stretch_lf=1.28, leg_b=(-8, 0), arm_f=(85, 95), deku_cowling=True, deku_fajin=True),
        P(deku_cowling=True),
    ],
    "shoot_high_kick": [
        P(lean=-10, leg_f=(78, -48), arm_f=(45, 125), arm_b=(-35, 45), deku_cowling=True, deku_fajin=True),
        P(lean=-26, hip=(3, 0), leg_f=(132, 128), stretch_lf=1.26, leg_b=(-10, -2), arm_f=(75, 105), deku_cowling=True, deku_fajin=True),
        P(lean=-26, hip=(3, 0), leg_f=(132, 128), stretch_lf=1.26, leg_b=(-10, -2), arm_f=(75, 105), deku_cowling=True, deku_fajin=True),
        P(deku_cowling=True),
    ],
    "shoot_low_sweep": [
        dict(CROUCH, leg_f=(75, -35), deku_cowling=True, deku_fajin=True),
        dict(CROUCH, lean=-24, leg_f=(92, 92), stretch_lf=1.25, leg_b=(58, -68), deku_cowling=True, deku_fajin=True),
        dict(CROUCH, lean=-24, leg_f=(92, 92), stretch_lf=1.25, leg_b=(58, -68), deku_cowling=True, deku_fajin=True),
        dict(CROUCH, deku_cowling=True),
    ],
    "shoot_rising_kick": [
        dict(CROUCH, leg_f=(40, -55), arm_f=(65, 120), deku_cowling=True, deku_fajin=True),
        P(lean=-16, hip=(2, 0), leg_f=(158, 164), stretch_lf=1.28, leg_b=(-16, -6), arm_f=(60, 110), deku_cowling=True, deku_fajin=True),
        P(lean=-16, hip=(2, 0), leg_f=(158, 164), stretch_lf=1.28, leg_b=(-16, -6), arm_f=(60, 110), deku_cowling=True, deku_fajin=True),
        P(deku_cowling=True),
    ],
    "shoot_air_dive_kick": [
        P(ground=False, lean=-10, leg_f=(55, -45), leg_b=(-15, -55), deku_cowling=True, deku_fajin=True),
        P(ground=False, lean=20, leg_f=(62, 58), stretch_lf=1.26, leg_b=(-25, -45), arm_f=(-35, 45), deku_cowling=True, deku_fajin=True),
        P(ground=False, lean=20, leg_f=(62, 58), stretch_lf=1.26, leg_b=(-25, -45), arm_f=(-35, 45), deku_cowling=True, deku_fajin=True),
        P(ground=False, leg_f=(25, 10), leg_b=(-15, 0), deku_cowling=True),
    ],
        "ofa_texas_smash": [
        P(lean=-4, arm_f=(35, 150), arm_b=(15, 130), deku_cowling=True),
        P(lean=18, hip=(3, 0), arm_f=(88, 90), stretch_f=1.22, fist_f=4.8, arm_b=(-25, 45), deku_cowling=True),
        P(lean=18, hip=(3, 0), arm_f=(88, 90), stretch_f=1.22, fist_f=4.8, arm_b=(-25, 45), deku_cowling=True),
        P(deku_cowling=True),
    ],
    "ofa_wyoming_smash": [
        P(lean=-10, arm_f=(168, 174), arm_b=(-20, 75), deku_cowling=True),
        P(lean=24, hip=(4, 0), arm_f=(76, 62), stretch_f=1.25, fist_f=5.4, arm_b=(-35, 30), deku_cowling=True),
        P(lean=24, hip=(4, 0), arm_f=(76, 62), stretch_f=1.25, fist_f=5.4, arm_b=(-35, 30), deku_cowling=True),
        P(lean=8, deku_cowling=True),
    ],
    "ofa_detroit_smash": [
        P(lean=-12, arm_f=(-68, -32), arm_b=(45, 135), deku_cowling=True, deku_fajin=True),
        P(lean=28, hip=(5, 0), arm_f=(92, 90), stretch_f=1.34, fist_f=6.4, arm_b=(-45, 20), deku_cowling=True, deku_fajin=True),
        P(lean=28, hip=(5, 0), arm_f=(92, 90), stretch_f=1.34, fist_f=6.4, arm_b=(-45, 20), deku_cowling=True, deku_fajin=True),
        P(lean=10, deku_cowling=True),
    ],
    "ofa_carolina_smash": [
        P(lean=-14, arm_f=(-55, -20), arm_b=(-30, 50), deku_cowling=True),
        P(lean=26, hip=(4, 0), arm_f=(82, 86), stretch_f=1.28, fist_f=5.6, arm_b=(-40, 25), deku_cowling=True),
        P(lean=26, hip=(4, 0), arm_f=(82, 86), stretch_f=1.28, fist_f=5.6, arm_b=(-40, 25), deku_cowling=True),
        P(lean=10, deku_cowling=True),
    ],
    "ofa_low_punch": [
        dict(CROUCH, arm_f=(35, 155), deku_cowling=True),
        dict(CROUCH, lean=26, arm_f=(92, 92), stretch_f=1.24, fist_f=5.0, deku_cowling=True),
        dict(CROUCH, lean=26, arm_f=(92, 92), stretch_f=1.24, fist_f=5.0, deku_cowling=True),
        dict(CROUCH, deku_cowling=True),
    ],
    "ofa_air_straight": [
        P(ground=False, lean=-4, arm_f=(35, 155), leg_f=(40, -40), leg_b=(-5, -50), deku_cowling=True),
        P(ground=False, lean=18, arm_f=(90, 90), stretch_f=1.28, fist_f=5.4, leg_f=(35, -35), leg_b=(-15, -45), deku_cowling=True),
        P(ground=False, lean=18, arm_f=(90, 90), stretch_f=1.28, fist_f=5.4, leg_f=(35, -35), leg_b=(-15, -45), deku_cowling=True),
        P(ground=False, leg_f=(25, 10), leg_b=(-15, 0), deku_cowling=True),
    ],
    "ofa_air_slam": [
        P(ground=False, lean=-8, arm_f=(172, 176), arm_b=(162, 172), leg_f=(40, -40), leg_b=(-5, -50), deku_cowling=True, deku_fajin=True),
        P(ground=False, lean=24, arm_f=(62, 46), stretch_f=1.32, fist_f=6.2, leg_f=(35, -35), leg_b=(-15, -45), deku_cowling=True, deku_fajin=True),
        P(ground=False, lean=24, arm_f=(62, 46), stretch_f=1.32, fist_f=6.2, leg_f=(35, -35), leg_b=(-15, -45), deku_cowling=True, deku_fajin=True),
        P(ground=False, leg_f=(25, 10), leg_b=(-15, 0), deku_cowling=True),
    ],
    "shoot_air_wheel_kick": [
        P(ground=False, lean=-6, leg_f=(72, -35), leg_b=(25, -65), deku_cowling=True, deku_fajin=True),
        P(ground=False, lean=-20, leg_f=(96, 92), stretch_lf=1.28, leg_b=(-20, -50), arm_f=(70, 30), deku_cowling=True, deku_fajin=True),
        P(ground=False, lean=-20, leg_f=(96, 92), stretch_lf=1.28, leg_b=(-20, -50), arm_f=(70, 30), deku_cowling=True, deku_fajin=True),
        P(ground=False, leg_f=(25, 10), leg_b=(-15, 0), deku_cowling=True),
    ],
    "ofa_delaware_flick": [
        P(lean=-6, arm_f=(45, 145), arm_b=(-25, 65), deku_cowling=True, deku_flick_prep=True),
        P(lean=20, hip=(3, 0), arm_f=(88, 90), stretch_f=1.24, fist_f=4.2, arm_b=(-35, 35),
          leg_f=(34, 8), leg_b=(-32, -12), deku_cowling=True, deku_flick_snap=True),
        P(lean=20, hip=(3, 0), arm_f=(88, 90), stretch_f=1.24, fist_f=4.2, arm_b=(-35, 35),
          leg_f=(34, 8), leg_b=(-32, -12), deku_cowling=True, deku_flick_snap=True),
        P(lean=8, deku_cowling=True),
    ],
    "ofa_delaware_flick_cr": [
        dict(CROUCH, arm_f=(45, 145), deku_cowling=True, deku_flick_prep=True),
        dict(CROUCH, lean=24, arm_f=(90, 90), stretch_f=1.24, fist_f=4.2, deku_cowling=True, deku_flick_snap=True),
        dict(CROUCH, lean=24, arm_f=(90, 90), stretch_f=1.24, fist_f=4.2, deku_cowling=True, deku_flick_snap=True),
        dict(CROUCH, deku_cowling=True),
    ],
    "ofa_delaware_flick_air": [
        P(ground=False, lean=-4, arm_f=(45, 145), leg_f=(40, -40), leg_b=(-5, -50), deku_cowling=True, deku_flick_prep=True),
        P(ground=False, lean=20, arm_f=(86, 88), stretch_f=1.24, fist_f=4.2, leg_f=(35, -35), leg_b=(-15, -45),
          deku_cowling=True, deku_flick_snap=True),
        P(ground=False, lean=20, arm_f=(86, 88), stretch_f=1.24, fist_f=4.2, leg_f=(35, -35), leg_b=(-15, -45),
          deku_cowling=True, deku_flick_snap=True),
        P(ground=False, leg_f=(25, 10), leg_b=(-15, 0), deku_cowling=True),
    ],
    "throw": [P(lean=14, arm_f=(80, 85), arm_b=(75, 80), leg_f=(30, 5)),
              P(lean=14, arm_f=(80, 85), arm_b=(75, 80), leg_f=(30, 5)),
              P(lean=10, arm_f=(80, 85), arm_b=(75, 80), leg_f=(30, 5)),
              P(lean=-10, arm_f=(-40, 30), arm_b=(-45, 25))],
}

SLOT_POSE = {
    "lp": "kick_light", "lk": "kick_light", "hv": "kick_heavy",
    "cr_lp": "cr_kick", "cr_lk": "cr_kick", "cr_hv": "kick_heavy",
    "air_lp": "air_kick", "air_lk": "air_kick", "air_hv": "air_slam",
    "f_lp": "kick_light", "f_lk": "cr_kick", "f_hv": "kick_heavy",
    "sp": "cast", "cr_sp": "cast", "air_sp": "air_cast", "f_sp": "cast",
    "sk": "rush", "cr_sk": "rush", "air_sk": "air_cast", "f_sk": "rush",
    "ult": "cast_big", "cr_ult": "cast_big", "air_ult": "air_cast", "f_ult": "cast_big",
    "sk_ult": "cast_big", "sp_ult": "cast_big", "air_sk_ult": "air_cast", "air_sp_ult": "air_cast",
    "air_d_hv": "air_slam", "air_d_sp": "air_cast", "air_d_sk": "air_cast", "air_d_ult": "air_cast",
    "throw": "throw",
}


# ------------------------------------------------------------- rendering
def _vec(angle, length):
    r = math.radians(angle)
    return math.sin(r) * length, math.cos(r) * length


def _add(a, b):
    return a[0] + b[0], a[1] + b[1]


def _mix(a, b, t):
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t


def _shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def skeleton(pose):
    hx, hy = pose["hip"]
    hip = (hx, hy)
    lr = math.radians(pose["lean"])
    tdir = (math.sin(lr), -math.cos(lr))
    chest = (hip[0] + tdir[0] * TORSO, hip[1] + tdir[1] * TORSO)
    sh = (hip[0] + tdir[0] * 21, hip[1] + tdir[1] * 21)
    head = (chest[0] + tdir[0] * 10 + pose["head"][0], chest[1] + tdir[1] * 10 + pose["head"][1])
    J = dict(hip=hip, chest=chest, sh=sh, head=head, tdir=tdir)
    for key in ("f", "b"):
        a1, a2 = pose["arm_" + key]
        sa = pose.get("stretch_" + key, 1.0)
        e = _add(sh, _vec(a1, UARM * sa))
        J["e" + key], J["h" + key] = e, _add(e, _vec(a2, FARM * sa))
        t, s = pose["leg_" + key]
        sl = pose.get("stretch_l" + key, 1.0)
        hj = (hip[0] + (2 if key == "f" else -2), hip[1])
        k = _add(hj, _vec(t, THIGH * sl))
        a = _add(k, _vec(s, SHIN * sl))
        sr = math.radians(s)
        J["hj" + key], J["k" + key], J["a" + key] = hj, k, a
        J["toe" + key] = (a[0] + math.cos(sr) * 6, a[1] - math.sin(sr) * 6 + 0.5)
    return J


def _extent(J):
    ys = [J["toef"][1] + 2, J["toeb"][1] + 2, J["af"][1] + 3, J["ab"][1] + 3,
          J["hip"][1] + 5, J["kf"][1] + 3, J["kb"][1] + 3, J["head"][1] + 8,
          J["chest"][1] + 5]
    return max(ys)


def render_pose(rig, pose, scale=1, canvas=(CW, CH), anchor=(CX, GY)):
    S = scale
    B = float(pose.get("body_scale", rig.get("scale", 1.0)))
    surf = pygame.Surface((int(round(canvas[0] * S)), int(round(canvas[1] * S))), pygame.SRCALPHA)
    J = skeleton(pose)
    char_id = rig.get("char_id", "")
    enhanced = bool(rig.get("enhanced_sprite_pack")) and not rig.get("luffy_classic_sprite")
    if rig.get("luffy_gear4_attire"):
        from renders.boundman_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("luffy_snakeman_attire"):
        from renders.snakeman_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("shoto_new_sprite"):
        from renders.shoto_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("deku_new_sprite"):
        from renders.deku_new_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("kaneki_sprite"):
        from renders.kaneki_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("david_sprite"):
        from renders.david_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("mirio_sprite"):
        from renders.mirio_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("kirishima_sprite"):
        from renders.kirishima_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("sukuna_itadori_sprite"):
        from renders.sukuna_itadori_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("sukuna_shinjuku_sprite"):
        from renders.sukuna_shinjuku_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("chad_sprite"):
        from renders.chad_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("tokoyami_sprite"):
        from renders.tokoyami_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("shigaraki_sprite"):
        from renders.shigaraki_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("uraraka_sprite"):
        from renders.uraraka_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("power_sprite"):
        from renders.power_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("matsumoto_sprite"):
        from renders.matsumoto_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("shanks_sprite"):
        from renders.shanks_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("saber_sprite"):
        from renders.saber_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("gilgamesh_sprite"):
        from renders.gilgamesh_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("roger_sprite"):
        from renders.roger_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("zeus_sprite"):
        from renders.zeus_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("qin_sprite"):
        from renders.qin_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("tesla_sprite"):
        from renders.tesla_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("kizaru_sprite"):
        from renders.kizaru_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("jogo_sprite"):
        from renders.jogo_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("endeavor_sprite"):
        from renders.endeavor_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("dabi_sprite"):
        from renders.dabi_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("all_might_sprite"):
        from renders.all_might_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("bakugo_sprite"):
        from renders.bakugo_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("zenitsu_sprite"):
        if rig.get("kaigaku_sprite"):
            from renders.kaigaku_sprite import sprite
        else:
            from renders.zenitsu_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    if rig.get("nezuko_sprite"):
        from renders.nezuko_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("inosuke_sprite"):
        from renders.inosuke_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    if rig.get("tanjiro_sprite"):
        from renders.tanjiro_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    if rig.get("tomioka_sprite"):
        from renders.tomioka_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    if rig.get("muzan_sprite"):
        from renders.muzan_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("gyutaro_sprite"):
        from renders.gyutaro_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("gyokko_sprite"):
        from renders.gyokko_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("hantengu_sprite"):
        from renders.hantengu_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("akaza_sprite"):
        from renders.akaza_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("douma_sprite"):
        from renders.douma_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("kokushibo_sprite"):
        from renders.kokushibo_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("yoriichi_sprite"):
        from renders.yoriichi_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("obanai_sprite"):
        from renders.obanai_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("sanemi_sprite"):
        from renders.sanemi_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("gyomei_sprite"):
        from renders.gyomei_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("mitsuri_sprite"):
        from renders.mitsuri_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("tokito_sprite"):
        from renders.tokito_render import sprite
        return style_finish.apply_finish(sprite(rig,pose,scale,canvas,anchor,J,_extent),rig)
    if rig.get("uzui_sprite"):
        from renders.uzui_render import sprite
        return style_finish.apply_finish(sprite(rig,pose,scale,canvas,anchor,J,_extent),rig)
    if rig.get("rengoku_sprite"):
        from renders.rengoku_render import sprite
        return style_finish.apply_finish(sprite(rig,pose,scale,canvas,anchor,J,_extent),rig)
    if rig.get("shinobu_sprite"):
        from renders.shinobu_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    if rig.get("guy_sprite"):
        from renders.guy_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    if rig.get("neji_sprite"):
        from renders.neji_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    if rig.get("jiraiya_sprite"):
        from renders.jiraiya_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    if rig.get("gear5_sprite"):
        from renders.gear5_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    if rig.get("aizen_final_sprite"):
        from renders.aizen_tybw_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    if rig.get("dio_stand"):
        from renders.dio_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    if rig.get("gappy_stand"):
        from renders.gappy_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("jolyne_stand"):
        from renders.jolyne_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("johnny_stand"):
        from renders.johnny_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("jonathan_sprite"):
        from renders.jonathan_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("diavolo_stand"):
        from renders.diavolo_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("kira_stand"):
        from renders.kira_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("joseph_sprite"):
        from renders.joseph_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    if rig.get("valentine_stand"):
        from renders.valentine_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("giorno_stand"):
        from renders.giorno_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("josuke_stand"):
        from renders.josuke_render import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("jotaro_stand"):
        from renders.jotaro_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    if rig.get("minato_sprite"):
        from renders.minato_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    if rig.get("gaara_sprite"):
        from renders.gaara_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    if rig.get("banlight_sprite"):
        from renders.banlight_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("naruto_adult_sprite"):
        from renders.naruto_adult_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("baryon_sprite"):
        from renders.baryon_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("six_paths"):
        from renders.six_paths_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("subaru_sprite"):
        from renders.subaru_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("hinata_shoyo_sprite"):
        from renders.hinata_shoyo_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("escanor_sprite"):
        from renders.escanor_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("meliodas_sprite"):
        from renders.meliodas_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("eren_sprite"):
        from renders.eren_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("hitsugaya_sprite"):
        from renders.hitsugaya_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("yamamoto_sprite"):
        from renders.yamamoto_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("zaraki_sprite"):
        from renders.zaraki_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("renji_sprite"):
        from renders.renji_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("yhwach_sprite"):
        from renders.yhwach_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("orihime_sprite"):
        from renders.orihime_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("mayuri_sprite"):
        from renders.mayuri_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("urahara_sprite"):
        from renders.urahara_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("yoruichi_sprite"):
        from renders.yoruichi_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("grimmjow_sprite"):
        from renders.grimmjow_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("byakuya_sprite"):
        from renders.byakuya_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("rukia_attire") and pose.get("sword_slash_arc"):
        pose = dict(pose, sword_slash_arc=tuple(round(v) for v in pose["sword_slash_arc"]))
    if rig.get("rukia_attire"):
        from renders.rukia_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("ichigo_rework"):
        from renders.ichigo_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("shisui_sprite"):
        from renders.shisui_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("orochimaru_sprite"):
        from renders.orochimaru_sprite import sprite
        return sprite(rig,pose,scale,canvas,anchor,J,_extent)
    if rig.get("hiruzen_sprite"):
        from renders.hiruzen_sprite import sprite
        return style_finish.apply_finish(sprite(rig,pose,scale,canvas,anchor,J,_extent),rig)
    if rig.get("shikamaru_sprite"):
        from renders.shikamaru_sprite import sprite
        return style_finish.apply_finish(sprite(rig,pose,scale,canvas,anchor,J,_extent),rig)
    if rig.get("tsunade_sprite"):
        from renders.tsunade_sprite import sprite
        return style_finish.apply_finish(sprite(rig,pose,scale,canvas,anchor,J,_extent),rig)
    if rig.get("sakura_sprite"):
        from renders.sakura_sprite import sprite
        return style_finish.apply_finish(sprite(rig,pose,scale,canvas,anchor,J,_extent),rig)
    if rig.get("kakashi_sprite"):
        from renders.kakashi_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    if rig.get("obito_attire"):
        from renders.obito_render import sprite
        _res = sprite(rig,pose,scale,canvas,anchor,J,_extent)
        return style_finish.apply_finish(_res, rig)
    detail_colors = sprite_detail.palette(rig)
    jojo_gojo = any(rig.get(k) for k in ("polnareff_attire", "pucci_attire", "pucci_lua_attire"))
    def material(col):
        return (jojo_gojo and len(col) == 3) or sprite_detail.is_material(tuple(col), detail_colors)
    dy = anchor[1] - _extent(J) * B if pose["ground"] else anchor[1] - 36
    dx = anchor[0]

    def T(p):
        return ((p[0] * B * rig.get("angel_width",1.0) + dx) * S, (p[1] * B + dy) * S)

    def w_(w, extra=0):
        val = (float(w) + float(extra)) * float(S)
        if not math.isfinite(val) or val < 1.0:
            return 1
        return int(round(val))

    def line(a, b, w, col, outline):
        pa, pb = T(a), T(b)
        ww = w_(w, 2 if outline else 0)
        c = OUT if outline else col
        pygame.draw.line(surf, c, pa, pb, ww)
        r = max(1, ww // 2)
        pygame.draw.circle(surf, c, pa, r)
        pygame.draw.circle(surf, c, pb, r)
        if not outline and ww >= 5 and material(col):
            sprite_detail.capsule(surf, pa, pb, ww, tuple(col))

    def circle(p, r, col, outline):
        radius = w_(r, 1 if outline else 0)
        pygame.draw.circle(surf, OUT if outline else col, T(p), radius)
        if not outline and radius >= 3 and material(col):
            sprite_detail.round_volume(surf, T(p), radius, tuple(col))

    def poly(pts, col, outline):
        tp = [T(p) for p in pts]
        if outline:
            pygame.draw.polygon(surf, OUT, tp)
            for i in range(len(tp)):
                pygame.draw.line(surf, OUT, tp[i], tp[(i + 1) % len(tp)], w_(2))
        else:
            pygame.draw.polygon(surf, col, tp)
            if material(col):
                sprite_detail.polygon_volume(surf, tp, tuple(col))

    def cloak_poly(pts, col, outline):
        # Bespoke fabric already has painted facets; don't shade the insignia again.
        if outline:
            poly(pts, col, True)
        else:
            pygame.draw.polygon(surf, col, [T(p) for p in pts])

    skin = rig["skin"]
    if rig.get("rocklee_attire") and pose.get("lee_gate_mode") == "eight":
        # Nos golpes L o corpo entra no visual dos Oito Portões: pele mais avermelhada.
        skin = (208, 122, 116)

    if rig.get('sasuke_cs2_attire'):
        # Asas em forma de mãos abertas: cinco dedos, membranas, unhas,
        # articulações e linhas da palma. Desenhadas atrás do corpo.
        chest_sk = J['chest']
        spread = max(.25, min(1.2, float(pose.get('cs2_wing_spread', .72))))
        fill = rig['cs2_wing_fill']; shade = rig['cs2_wing_shade']; crease = rig['cs2_wing_line']
        light = tuple(round(c + (255-c)*.16) for c in fill)
        nail = tuple(round(c + (255-c)*.24) for c in fill)
        for sign in (-1, 1):
            # Espalhamento acompanha as poses existentes sem mexer nas hitboxes.
            sx = (.36 + .70*spread) if "cs2_wing_sweep" in pose else (.82 + .30*spread)
            sy = (.78 + .30*spread) if "cs2_wing_sweep" in pose else (.90 + .15*spread)
            def wp(x,y):
                return (chest_sk[0]+sign*(3+x*sx), chest_sk[1]+y*sy + x*float(pose.get("cs2_wing_sweep",0.0)) )
            def patch(points,color,edge=False):
                pts=[wp(x,y) for x,y in points]
                if edge: poly(pts,color,True)
                pygame.draw.polygon(surf,color,[T(v) for v in pts])
            def detail(points,color=crease,width=.70):
                pygame.draw.lines(surf,color,False,[T(wp(x,y)) for x,y in points],w_(width))
            # Cada ponta é parte da silhueta, com membranas entre os dedos.
            outline=[(0,2),(9,-3),(12,-15),(13,-22),(12,-31),
                (18,-24),(21,-16),(23,-13),
                (25,-24),(25,-39),(28,-48),(31,-37),(32,-24),(33,-17),
                (37,-29),(40,-46),(43,-52),(44,-40),(42,-24),(42,-15),
                (48,-24),(55,-38),(57,-42),(56,-30),(51,-15),(48,-8),
                (51,-4),(57,-6),(67,-12),(63,-3),(55,4),(48,12),
                (38,22),(29,25),(18,21),(8,12),(0,10)]
            patch(outline,fill,True)
            # Sombra do pulso, monte do polegar e base dos dedos.
            patch([(0,2),(9,-3),(13,5),(22,14),(30,18),(38,15),(48,9),(55,4),(48,12),(38,22),(29,25),(18,21),(8,12),(0,10)],shade)
            patch([(12,-15),(13,-22),(12,-31),(18,-24),(21,-16),(18,-10),(14,-4)],shade)
            patch([(25,-24),(25,-39),(28,-48),(29,-34),(28,-22),(26,-14),(23,-13)],shade)
            patch([(37,-29),(40,-46),(43,-52),(41,-37),(39,-23),(35,-14),(33,-17)],shade)
            patch([(48,-24),(55,-38),(57,-42),(52,-25),(48,-13),(45,-7),(42,-15)],shade)
            patch([(19,0),(23,-7),(32,-9),(39,-4),(42,3),(37,8),(28,9),(22,6)],light)
            patch([(42,4),(48,-1),(57,-6),(67,-12),(61,-4),(52,4),(46,8)],light)
            # Pregas de membrana e juntas de cada dedo.
            for pts in ([(18,-10),(20,-13),(23,-13)],[(25,-25),(28,-24),(32,-24)],
                        [(26,-36),(29,-35),(31,-36)],[(37,-29),(40,-28),(43,-29)],
                        [(39,-39),(42,-38),(44,-40)],[(48,-24),(51,-22),(54,-24)],
                        [(46,-14),(49,-12),(51,-15)],[(55,-4),(57,-1),(60,-1)],
                        [(14,-19),(17,-18),(20,-18)]): detail(pts)
            # Linhas curvas da palma, em segmentos suaves.
            detail([(14,-5),(19,-1),(24,1),(30,0),(36,-3),(41,-7)],crease,1.0)
            detail([(42,-1),(37,3),(33,8),(31,14),(32,20)],crease,1.0)
            detail([(16,3),(20,8),(25,11),(31,12)],crease,.85)
            detail([(9,7),(15,11),(18,15)],crease,.75)
            detail([(34,11),(40,9),(46,5)],crease,.75)
            # Unhas claras, pontudas e integradas nas extremidades.
            for pts in ([(12,-31),(16,-25),(15,-23)],[(28,-48),(30,-39),(27,-38)],
                        [(43,-52),(44,-42),(41,-42)],[(57,-42),(56,-32),(53,-34)],
                        [(67,-12),(61,-4),(59,-6)]): patch(pts,nail)

    def arm(key, dark):
        if rig.get("zoro_new_sprite"):
            from renders.zoro_sprite import draw_part
            draw_part(surf,T,S,J,pose,'arm',key,dark,rig.get('zoro_costume'))
            return
        if rig.get("luffy_classic_sprite"):
            from renders.luffy_classic_sprite import draw_part
            draw_part(surf,T,S,J,pose,'arm',key,dark,rig.get('luffy_costume','base'))
            return
        if pose.get("hide_arms"):
            return
        if rig.get('god_variant')=='mosco':
            k=.78 if dark else 1.;sh,e,h=J['sh'],J['e'+key],J['h'+key];col=_shade(skin,k)
            for outline in (True,False):
                line(sh,e,11,col,outline);line(e,h,13,col,outline);circle(sh,6,(126,139,132),outline);circle(h,5,(109,113,117),outline)
            for t in (.18,.38,.58,.78):
                q=_mix(sh,e,t);line((q[0]-3,q[1]),(q[0]+3,q[1]),1.3,(73,107,43),False)
            return
        if rig.get("itachi_attire"):
            from renders.akatsuki_cloak import sleeve
            sleeve(J,key,dark,pose,skin,cloak_poly,line,circle)
            return
        if (rig.get("pucci_attire") or rig.get("pucci_lua_attire")):
            k = 0.78 if dark else 1.0
            sl_p = _shade((28, 30, 38), k)
            sk_p = _shade(skin, k)
            gd_p = _shade((224, 178, 86), k)
            sh_p = J["sh"]
            if key == "f":
                el_p = (sh_p[0] + 6.5, sh_p[1] + 6.0)
                hd_p = (sh_p[0] + 10.5, sh_p[1] + 0.5)
            else:
                el_p = (sh_p[0] - 5.5, sh_p[1] + 6.5)
                hd_p = (sh_p[0] - 2.0, sh_p[1] + 10.0)
            for outline in (True, False):
                line(sh_p, el_p, 6.8, sl_p, outline)
                line(el_p, hd_p, 5.8, sl_p, outline)
            line(_mix(el_p, hd_p, 0.72), _mix(el_p, hd_p, 0.90), 5.8, _shade((168, 128, 48), k), True)
            line(_mix(el_p, hd_p, 0.72), _mix(el_p, hd_p, 0.90), 4.8, gd_p, False)
            circle(hd_p, 3.3, sk_p, True)
            circle(hd_p, 3.3, sk_p, False)
            return
        if rig.get("polnareff_attire"):
            k = 0.78 if dark else 1.0
            sk_p = _shade(skin, k)
            br_p = _shade((32, 34, 44), k)
            sh_p = J["sh"]
            if key == "f":
                el_p = (sh_p[0] + 6.5, sh_p[1] + 5.5)
                hd_p = (sh_p[0] + 10.5, sh_p[1] - 0.5)
            else:
                el_p = (sh_p[0] - 5.5, sh_p[1] + 6.0)
                hd_p = (sh_p[0] - 1.5, sh_p[1] + 1.5)
            for outline in (True, False):
                line(sh_p, el_p, 7.2, sk_p, outline)
                line(el_p, hd_p, 6.2, sk_p, outline)
            line(_mix(el_p, hd_p, 0.35), _mix(el_p, hd_p, 0.85), 6.4, br_p, True)
            line(_mix(el_p, hd_p, 0.35), _mix(el_p, hd_p, 0.85), 5.4, _shade((46, 50, 64), k), False)
            circle(hd_p, 3.5, sk_p, True)
            circle(hd_p, 3.5, sk_p, False)
            return
        if rig.get("polnareff_attire"):
            hair_p = (212, 222, 234)
            hair_p_hi = (238, 244, 252)
            hair_p_sh = (156, 170, 188)
            cyl_hair = [
                (c[0] - 8.5, c[1] - 1.5),
                (c[0] - 10.5, c[1] - 27.5),
                (c[0] + 9.2, c[1] - 27.5),
                (c[0] + 7.8, c[1] - 1.8),
            ]
            poly(cyl_hair, hair_p, True)
            poly(cyl_hair, hair_p_hi, False)
            line((c[0] - 8.6, c[1] - 24.0), (c[0] + 7.8, c[1] - 24.0), 1.6, hair_p_hi, False)
            for hx_off in (-4.8, -1.6, 1.8, 4.8):
                line((c[0] + hx_off * 1.1, c[1] - 23.0), (c[0] + hx_off * 0.92, c[1] - 3.5), 1.2, hair_p_sh, False)
            back_tuft = [
                (c[0] - 7.2, c[1] - 1.5),
                (c[0] - 11.5, c[1] + 3.5),
                (c[0] - 6.5, c[1] + 4.5),
            ]
            poly(back_tuft, hair_p_sh, True)
            poly(back_tuft, hair_p, False)
            pygame.draw.line(surf, (132, 146, 166), T((c[0] + 1.8, c[1] - 1.5)), T((c[0] + 7.4, c[1] - 0.7)), w_(1.7))
            pygame.draw.line(surf, rig["eye"], T((c[0] + 2.8, c[1] + 0.4)), T((c[0] + 6.6, c[1] + 0.4)), w_(1.7))
            pygame.draw.line(surf, (192, 140, 114), T((c[0] + 6.2, c[1] + 1.0)), T((c[0] + 7.3, c[1] + 3.2)), w_(1.2))
            pygame.draw.line(surf, (156, 98, 86), T((c[0] + 3.0, c[1] + 5.0)), T((c[0] + 6.2, c[1] + 4.8)), w_(1.3))
            circle((c[0] - 3.2, c[1] + 4.8), 1.6, (216, 42, 62), True)
            circle((c[0] - 3.2, c[1] + 4.8), 1.1, (248, 84, 102), False)
        if rig.get("jotaro_attire"):
            # Jotaro mantém SEMPRE ambas as mãos nos bolsos do sobretudo; quem faz tudo (socos, chutes, avanços, etc.) é o Star Platinum
            k = 0.78 if dark else 1.0
            up, lo = _shade(rig["arm_up"], k), _shade(rig["arm_lo"], k)
            hip_p, sh_p = J["hip"], J["sh"]
            pocket_x = hip_p[0] + (3.2 if key == "f" else -1.5)
            pocket_y = hip_p[1] + 2.5
            elbow_p = (sh_p[0] + (1.5 if key == "f" else -3.5), sh_p[1] + 10.5)
            for outline in (True, False):
                line(sh_p, elbow_p, 6.8, up, outline)
                line(elbow_p, (pocket_x, pocket_y), 5.8, lo, outline)
            return
        k = 0.78 if dark else 1.0
        up, lo = _shade(rig["arm_up"], k), _shade(rig["arm_lo"], k)
        hand_c = _shade(rig["glove"] or skin, k)
        e, h = J["e" + key], J["h" + key]
        u_w = 11.2 if (rig.get("whitebeard_attire") or rig.get("orange_piccolo_attire")) else (9.4 if rig.get("broly_attire") else 7.0)
        f_w = 9.6 if (rig.get("whitebeard_attire") or rig.get("orange_piccolo_attire")) else (8.2 if rig.get("broly_attire") else 6.0)
        if rig.get("gojo_shinjuku"):
            shoulder=J["sh"]; cuff=_mix(shoulder,e,.48)
            bare=_shade(skin,k)
            for outline in (True,False):
                line(shoulder,e,8.1,bare,outline)
                line(e,h,6.4,bare,outline)
                line(shoulder,cuff,10.0,up,outline)
            line(_mix(shoulder,cuff,.85),cuff,8.2,_shade(up,.72),False)
            r=pose.get("fist_"+key,3.8)
            circle(h,r,hand_c,True);circle(h,r,hand_c,False)
            return
        if rig.get("baki_attire"):
            shoulder=J["sh"]; wrap=_mix(e,h,.80)
            for outline in (True,False):
                line(shoulder,_mix(shoulder,e,.55),12.0,up,outline)
                line(_mix(shoulder,e,.48),e,9.0,up,outline)
                line(e,_mix(e,h,.60),9.0,lo,outline)
                line(_mix(e,h,.5),h,6.8,lo,outline)
                line(wrap,h,7.3,_shade((209,210,194),k),outline)
            line(_mix(shoulder,e,.22),_mix(shoulder,e,.72),2.1,_shade((248,189,142),k),False)
            line(_mix(e,h,.12),_mix(e,h,.66),1.6,_shade((155,91,66),k),False)
            circle(h,pose.get("fist_"+key,4.1),hand_c,True)
            circle(h,pose.get("fist_"+key,4.1),hand_c,False)
            return
        if rig.get("rocklee_attire"):
            shoulder=J["sh"]; wrap=_mix(e,h,.70)
            up_c=_shade(rig['torso'], k)
            wrap_c=_shade((226,228,218), k)
            for outline in (True,False):
                line(shoulder,e,7.8,up_c,outline)
                line(e,wrap,6.2,wrap_c,outline)
                line(wrap,h,6.0,wrap_c,outline)
            # bandage stripes on forearm
            vx,vy=h[0]-e[0],h[1]-e[1]; L=max(.1, math.hypot(vx,vy)); nx,ny=-vy/L,vx/L
            for t in (.22,.38,.54,.70,.86):
                q=_mix(e,h,t)
                line((q[0]-nx*2.4,q[1]-ny*2.4),(q[0]+nx*2.4,q[1]+ny*2.4),1.0,_shade((178,180,170),k),False)
            circle(h,pose.get("fist_"+key,3.9),hand_c,True)
            circle(h,pose.get("fist_"+key,3.9),hand_c,False)
            return
        if rig.get("ssj1_classic_gi"):
            sh_p = J["sh"]
            mid_u = _mix(sh_p, e, 0.42)
            wrist_p = _mix(e, h, 0.72)
            sl_col = _shade(rig.get("blue_tone", (28, 66, 174)), k)
            sk_col = _shade(skin, k)
            for outline in (True, False):
                if rig.get("teen_gohan_attire"):
                    line(sh_p, mid_u, 6.8, sk_col, outline)
                else:
                    line(sh_p, mid_u, 7.6, sl_col, outline)
                line(mid_u, e, 6.6, sk_col, outline)
                line(e, wrist_p, 5.8, sk_col, outline)
                line(wrist_p, h, 6.2, sl_col, outline)
        else:
            for outline in (True, False):
                if rig.get("teen_gohan_attire") or rig.get("orange_piccolo_attire"):
                    line(J["sh"], e, u_w, _shade(skin, k), outline)
                    line(e, h, f_w, _shade(skin, k), outline)
                else:
                    line(J["sh"], e, u_w, up, outline)
                    line(e, h, f_w, lo, outline)
        if rig["glove"]:
            line(_mix(e, h, 0.55), h, 6.2, hand_c, False)
        if rig.get("piccolo_attire"):
            cap_p = _mix(J["sh"], e, 0.22)
            sleeve_c = _shade((42, 34, 88), k)
            for out_s in (True, False):
                line(J["sh"], cap_p, u_w + 1.4, sleeve_c, out_s)
            pink_c = _shade((242, 182, 194), k)
            red_trim = _shade((198, 48, 64), k)
            bicep_a = _mix(J["sh"], e, 0.30)
            bicep_b = _mix(J["sh"], e, 0.85)
            line(bicep_a, bicep_b, 4.8, red_trim, False)
            line(bicep_a, bicep_b, 3.4, pink_c, False)
            for seg_t in (0.45, 0.60, 0.75):
                sp_seg = _mix(J["sh"], e, seg_t)
                circle(sp_seg, 1.5, red_trim, False)
            fore_a = _mix(e, h, 0.14)
            fore_b = _mix(e, h, 0.76)
            line(fore_a, fore_b, 4.0, red_trim, False)
            line(fore_a, fore_b, 2.6, pink_c, False)
            wrist_p = _mix(e, h, 0.80)
            line(wrist_p, _mix(e, h, 0.90), f_w + 0.6, red_trim, False)
        elif rig.get("orange_piccolo_attire"):
            sk_op = _shade(skin, k)
            for out_op in (True, False):
                line(J["sh"], e, u_w, sk_op, out_op)
                line(e, h, f_w, sk_op, out_op)
        if rig.get("long_sleeve_black"):
            blk_sl = _shade((22, 22, 28), k)
            wrist_sl = _mix(e, h, 0.84)
            for out_ls in (True, False):
                line(J["sh"], e, u_w + 0.6, blk_sl, out_ls)
                line(e, wrist_sl, f_w + 0.4, blk_sl, out_ls)
        fist_r = pose.get("fist_" + key, 3.8)
        circle(h, fist_r, hand_c, True)
        circle(h, fist_r, hand_c, False)

    def leg(key, dark):
        if rig.get("zoro_new_sprite"):
            from renders.zoro_sprite import draw_part
            draw_part(surf,T,S,J,pose,'leg',key,dark,rig.get('zoro_costume'))
            return
        if rig.get("luffy_classic_sprite"):
            from renders.luffy_classic_sprite import draw_part
            draw_part(surf,T,S,J,pose,'leg',key,dark,rig.get('luffy_costume','base'))
            return
        k = 0.78 if dark else 1.0
        up, lo, boot = _shade(rig["leg_up"], k), _shade(rig["leg_lo"], k), _shade(rig["boot"], k)
        hj, kn, an, toe = J["hj" + key], J["k" + key], J["a" + key], J["toe" + key]
        if rig.get("gojo_shinjuku"):
            # Wide white trousers, tapered cuffs and low black slip-ons.
            cuff=_mix(kn,an,.82); bare=_shade(skin,k)
            for outline in (True,False):
                line(hj,kn,12.8,up,outline)
                line(kn,_mix(kn,cuff,.55),11.9,lo,outline)
                line(_mix(kn,cuff,.45),cuff,9.7,lo,outline)
                line(cuff,an,5.1,bare,outline)
                line(an,toe,6.8,boot,outline)
            nx,ny=an[0]-kn[0],an[1]-kn[1];length=max(.1,math.hypot(nx,ny));nx,ny=-ny/length,nx/length
            for t,r in ((.22,3.8),(.71,3.1)):
                q=_mix(kn,an,t)
                line((q[0]-nx*r,q[1]-ny*r),(q[0]+nx*r*.55,q[1]+ny*r*.55),1.1,_shade(lo,.68),False)
            return
        if rig.get('god_duo') == 'bills':
            variant=rig.get('god_variant','bills')
            if variant=='helles':
                for outline in (True,False):
                    line(hj,kn,13,up,outline);line(kn,_mix(kn,an,.72),11,lo,outline);line(_mix(kn,an,.73),an,5.5,_shade(skin,k),outline);line(an,toe,7,boot,outline)
                return
            if variant=='mosco':
                for outline in (True,False):
                    line(hj,kn,19,up,outline);line(kn,an,10,_shade(skin,k*.75),outline);line(an,toe,12,boot,outline)
                for t in (.2,.4,.6,.8):
                    q=_mix(kn,an,t);line((q[0]-3,q[1]),(q[0]+3,q[1]),1.2,(71,112,42),False)
                return
            if variant=='belmod' and not dark:up=lo=(210,65,108)
            for outline in (True,False):
                line(hj,kn,17,up,outline);line(kn,_mix(kn,an,.48),14,lo,outline)
                line(_mix(kn,an,.50),an,6.5,_shade(skin,k),outline)
                line(an,toe,8,boot,outline)
            line(_mix(kn,an,.78),_mix(kn,an,.87),8,(218,185,68),False)
            line(_mix(hj,kn,.26),_mix(kn,an,.36),2,_shade(rig["leg_up"],.65*k),False)
            return
        if rig.get('god_duo') == 'whis':
            for outline in (True,False):
                line(hj,kn,8,up,outline);line(kn,an,6,lo,outline);line(an,toe,7,boot,outline)
            line(_mix(an,toe,.57),toe,6,(43,43,54),False)
            return
        if rig.get("baki_attire"):
            hem=_mix(hj,kn,.46); ankle=_mix(kn,an,.80)
            for outline in (True,False):
                line(hj,kn,12.0,up,outline)
                line(kn,_mix(kn,an,.65),9.4,lo,outline)
                line(_mix(kn,an,.5),an,7.0,lo,outline)
                line(hj,hem,13.2,_shade((159,35,51),k),outline)
                line(ankle,an,8.0,_shade((207,211,197),k),outline)
                line(an,toe,6.4,lo,outline)
            line(_mix(hem,kn,.24),_mix(hem,kn,.84),2.1,_shade((247,191,143),k),False)
            line(_mix(kn,an,.12),_mix(kn,an,.65),1.7,_shade((161,97,72),k),False)
            return
        if rig.get("rocklee_attire"):
            wrap_c=_shade((226,228,218), k)
            warmer=_shade((218,166,84), k)
            sandal=_shade((38,42,52), k)
            shin_mid=_mix(kn, an, 0.48)
            for outline in (True, False):
                line(hj, kn, 9.6, up, outline)
                line(kn, _mix(kn, an, 0.28), 8.8, lo, outline)
                line(_mix(kn, an, 0.26), shin_mid, 8.3, warmer, outline)
                line(shin_mid, an, 8.0, warmer, outline)
                line(an, toe, 5.8, _shade(rig['leg_lo'], k), outline)
            line((an[0]-2.4, an[1]+1.8), (toe[0]+1.0, toe[1]+1.8), 2.2, sandal, True)
            line((an[0]-2.4, an[1]+1.8), (toe[0]+1.0, toe[1]+1.8), 1.8, sandal, False)
            strap_p=_mix(an,toe,.44)
            line((strap_p[0], strap_p[1]-2.2), (strap_p[0], strap_p[1]+1.8), 2.6, sandal, True)
            line((strap_p[0], strap_p[1]-2.2), (strap_p[0], strap_p[1]+1.8), 2.2, sandal, False)
            return
        if rig.get("madara_attire"):
            cuff=_mix(kn,an,.64); end=_mix(kn,an,.88)
            band=_shade((218,215,199),k); boot_c=_shade((33,35,34),k)
            for outline in (True,False):
                line(hj,kn,9.5,up,outline)
                line(kn,cuff,8.0,lo,outline)
                line(cuff,end,7.8,band,outline)
                line(end,an,8.0,boot_c,outline)
                line(an,toe,6.0,_shade(skin,k),outline)
            # Wrapping follows the shin rather than sitting horizontally in space.
            vx,vy=an[0]-kn[0],an[1]-kn[1]; L=max(.1,math.hypot(vx,vy)); nx,ny=-vy/L,vx/L
            for f in (.69,.76,.83):
                q=_mix(kn,an,f)
                line((q[0]-nx*3,q[1]-ny*3),(q[0]+nx*3,q[1]+ny*3),.8,_shade((153,153,145),k),False)
            line(_mix(an,toe,.12),_mix(an,toe,.66),5.6,boot_c,False)
            line((an[0],an[1]+2),(toe[0]+1,toe[1]+2),1.6,boot_c,False)
            return
        if rig.get("itachi_attire"):
            wrap_c = _shade((76,81,108) if rig.get("konan_attire") else (238, 240, 246), k)
            sandal_c = _shade((49,55,77) if rig.get("konan_attire") else (42, 82, 168), k)
            foot_c = _shade(skin, k)
            shin_mid = _mix(kn, an, 0.36)
            for outline in (True, False):
                line(hj, kn, 9.5, up, outline)
                line(kn, shin_mid, 8.0, lo, outline)
                line(shin_mid, an, 8.2, wrap_c, outline)
                line(an, toe, 5.8, foot_c, outline)
            sole_a = (an[0] - 1.5, an[1] + 2.4)
            sole_b = (toe[0] + 1.0, toe[1] + 2.4)
            line(sole_a, sole_b, 2.4, sandal_c, True)
            line(sole_a, sole_b, 2.0, sandal_c, False)
            strap_p = _mix(an, toe, 0.44)
            line((strap_p[0], strap_p[1] - 2.3), (strap_p[0], strap_p[1] + 2.0), 3.0, sandal_c, True)
            line((strap_p[0], strap_p[1] - 2.3), (strap_p[0], strap_p[1] + 2.0), 2.6, sandal_c, False)
            return
        if rig.get("broly_attire"):
            cuff_b = _shade((165, 215, 248), k)
            toe_g = _shade((62, 168, 56), k)
            boot_blk = _shade((24, 26, 34), k)
            shin_mid = _mix(kn, an, 0.45)
            for outline in (True, False):
                line(hj, kn, 11.8, up, outline)
                line(kn, shin_mid, 10.0, lo, outline)
                line(shin_mid, an, 10.2, boot_blk, outline)
                line(an, _mix(an, toe, 0.55), 7.6, cuff_b, outline)
                line(_mix(an, toe, 0.45), toe, 7.2, toe_g, outline)
            line(_add(shin_mid, (-4.5, 0.0)), _add(shin_mid, (4.5, 0.0)), 2.6, cuff_b, True)
            line(_add(shin_mid, (-4.5, 0.0)), _add(shin_mid, (4.5, 0.0)), 2.2, cuff_b, False)
            return
        leg_up_w = 10.6 if rig.get("orange_piccolo_attire") else 9.5
        leg_lo_w = 9.0 if rig.get("orange_piccolo_attire") else 8.0
        boot_w = 9.4 if rig.get("orange_piccolo_attire") else 8.6
        for outline in (True, False):
            line(hj, kn, leg_up_w, up, outline)
            line(kn, an, leg_lo_w, lo, outline)
            line(_mix(kn, an, 0.5), an, boot_w, boot, outline)
            line(an, toe, 6.4 if rig.get("orange_piccolo_attire") else 6.0, boot, outline)

    def torso():
        if rig.get("zoro_new_sprite"):
            from renders.zoro_sprite import draw_part
            draw_part(surf,T,S,J,pose,'torso',costume=rig.get('zoro_costume'))
            return
        if rig.get("luffy_classic_sprite"):
            from renders.luffy_classic_sprite import draw_part
            draw_part(surf,T,S,J,pose,'torso',costume=rig.get('luffy_costume','base'))
            return
        hip, chest, sh, td = J["hip"], J["chest"], J["sh"], J["tdir"]
        if rig.get("gojo_shinjuku"):
            perp=(-td[1],td[0]); at=lambda t,w:(hip[0]+td[0]*t+perp[0]*w,hip[1]+td[1]*t+perp[1]*w)
            neck=at(29,0);line(at(22,0),neck,7.0,skin,True);line(at(22,0),neck,7.0,skin,False)
            body=[at(-1,-7),at(7,-7),at(18,-10),at(23,-10),at(26,-5),at(26,5),at(23,10),at(17,9),at(7,7),at(-1,7)]
            poly(body,rig['torso'],True);poly(body,rig['torso'],False)
            poly([at(21,-8),at(24,-4),at(20,3),at(16,5),at(17,-3)],(48,50,64),False)
            poly([at(16,-8),at(12,-6),at(4,-4),at(1,-6),at(9,-7)],(13,15,22),False)
            line(at(22,-4),at(22,5),1.4,(14,16,23),False)
            line(at(11,1),at(10,6),1.1,(51,54,69),False)
            line(at(4,0),at(3,5),1.0,(51,54,69),False)
            return
        if rig.get('god_duo'):
            whis=rig['god_duo']=='whis'; perp=(-td[1],td[0])
            at=lambda t,w:(hip[0]+td[0]*t+perp[0]*w,hip[1]+td[1]*t+perp[1]*w)
            gold=(221,186,69); black=(37,38,49); white=(236,240,246); cyan=rig.get("god_collar",(48,177,222))
            vados=rig.get('vados_attire',False)
            variant=rig.get('god_variant','bills')
            body=[at(-4,-7),at(10,-8),at(24,-10),at(25,10),at(10,8),at(-4,7)]
            if variant in ('champa','sidra','iwan'):
                body=[at(-4,-10),at(3,-13),at(15,-12),at(24,-10),at(25,10),at(15,13),at(3,15),at(-4,10)]
            elif variant=='mosco':
                body=[at(-4,-12),at(3,-15),at(20,-16),at(25,-11),at(25,11),at(20,16),at(3,15),at(-4,12)]
            poly(body,rig['torso'],True);poly(body,rig['torso'],False)
            if whis:
                robe=[at(0,-9),at(0,9),at(-26,14),at(-30,6),at(-29,-8),at(-25,-14)]
                robe_col=rig["torso"] if rig.get("angel_hair") else (114,145,63) if vados else (114,19,75)
                poly(robe,robe_col,True);poly(robe,robe_col,False)
                line(at(-4,-6),at(-25,-10),2,_shade(robe_col,.62) if rig.get("angel_hair") else (64,91,35) if vados else (69,13,52),False);line(at(-4,7),at(-26,11),2,_shade(robe_col,1.25) if rig.get("angel_hair") else (161,184,92) if vados else (159,31,100),False)
                for sign in (-1,1):
                    panel=[at(23,sign*7),at(19,sign*14),at(-8,sign*11),at(-14,sign*15),at(-6,sign*5)]
                    poly(panel,white,True);poly(panel,white,False);poly([at(22,sign*7),at(18,sign*12),at(-7,sign*9),at(-11,sign*12),at(-5,sign*5)],black,False)
            else:
                # Broad collar and uncovered purple torso.
                collar=[at(25,-10),at(27,-6),at(25,8),at(20,12),at(13,6),at(13,-6),at(20,-12)]
                poly(collar,white,True);poly(collar,white,False)
                poly([at(24,-8),at(25,7),at(20,10),at(15,5),at(15,-5),at(20,-10)],black,False)
                for sign in (-1,1):
                    line(at(24,sign*6),at(17,sign*8),2,cyan,False)
                    if variant != 'bills':
                        line(at(22,sign*4),at(16,sign*5),1.2,_shade(cyan,1.15),False)
                # Only retain refinements on actual clothing and armor.
                if variant in ('iwan','sidra'):
                    for offs in (-4,0,4):
                        line(at(3,offs-2),at(-2,offs),1.0,_shade(rig['torso'],.88),False)
                    for sign in (-1,1):
                        line(at(13,sign*8),at(6,sign*2),1.0,_shade(rig['torso'],.78),False)
                line(at(8,-6),at(11,-1),1.3,_shade(rig['torso'],.7),False);line(at(8,5),at(11,1),1.3,_shade(rig['torso'],.7),False)
                if rig.get('god_variant')=='mosco':
                    circle(at(8,0),7,(105,113,116),True);circle(at(8,0),6,(145,154,154),False);line(at(10,-4),at(10,4),3,(63,115,187),False);circle(at(5,0),2,(224,68,55),False)
                    for dx,dy in ((3,-5),(3,5),(12,-5),(12,5)): circle(at(dx,dy),1.2,(210,219,219),False)
                    line(at(2,-8),at(14,-8),1.0,(88,98,101),False); line(at(2,8),at(14,8),1.0,(88,98,101),False)
                if rig.get('god_variant')=='liquiir':poly([at(13,-7),at(15,8),at(6,3),at(3,0),at(6,-3)],(242,236,214),False)
                if rig.get('god_variant')=='helles':
                    poly([at(14,-8),at(15,8),at(9,7),at(9,-7)],gold,False)
                    robe=[at(-2,-8),at(-2,8),at(-34,12),at(-35,4),at(-31,-12)]
                    poly(robe,(234,235,226),True);poly(robe,(234,235,226),False);line(at(-4,-5),at(-32,-8),1.5,(159,175,176),False);line(at(-4,5),at(-31,9),1.5,(190,200,200),False)
                    line(at(-16,-10),at(-18,11),1.0,(178,187,188),False)
            sash=rig["belt"] if rig.get("angel_hair") or rig.get("god_variant") else (156,28,49) if vados else (22,95,154)
            line(at(0,-8),at(0,8),5,sash,True);line(at(0,-8),at(0,8),4,sash,False)
            line(at(1,-7),at(1,7),1,_shade(sash,1.25) if rig.get("angel_hair") or rig.get("god_variant") else (204,61,77) if vados else (66,161,220),False)
            top=24 if whis else 2; bottom=-27 if whis else -21
            tab=[at(top,-5),at(top,5),at(bottom+5,5),at(bottom,0),at(bottom+5,-5)]
            poly(tab,gold,True);poly(tab,gold,False)
            poly([at(top-2,-3.6),at(top-2,3.6),at(bottom+6,3.6),at(bottom+2,0),at(bottom+6,-3.6)],black,False)
            for tt,cc in ([(7,white),(0,white),(-8,(248,139,35))] if whis else [(-4,white),(-11,white),(-17,(248,139,35))]):
                if rig.get("angel_symbols"):
                    continue
                if vados:circle(at(tt,0),2.5,cc,False)
                else:poly([at(tt+3,0),at(tt,2.5),at(tt-3,0),at(tt,-2.5)],cc,False)
            if rig.get('angel_symbols'):
                for j,shape in enumerate(rig['angel_symbols']):
                    tt=3-j*8; cc=(248,139,35) if shape in 'odt' else white
                    if shape in 'oc':circle(at(tt,0),2.5,cc,False)
                    elif shape in 'tw':poly([at(tt+2,-2.7),at(tt+2,2.7),at(tt-3,0)],cc,False)
                    else:poly([at(tt+3,0),at(tt,2.5),at(tt-3,0),at(tt,-2.5)],cc,False)
            if whis:line(at(20,0),at(13,0),1.8,(246,149,32),False)
            else:poly([at(22,0),at(19,2.7),at(16,0),at(19,-2.7)],(247,141,32),False)
            return
        if rig.get("baki_attire"):
            perp=(-td[1],td[0]); at=lambda t,w:(hip[0]+td[0]*t+perp[0]*w,hip[1]+td[1]*t+perp[1]*w)
            body=[at(-2,-7),at(8,-8),at(20,-12),at(27,-9),at(28,7),at(20,12),at(8,7),at(-2,7)]
            poly(body,skin,True);poly(body,skin,False)
            poly([at(1,-6),at(10,-6),at(21,-10),at(25,-5),at(17,-2),at(7,-2)],(177,106,75),False)
            poly([at(18,0),at(24,2),at(21,9),at(16,7)],(249,190,139),False)
            line(at(17,-7),at(16,7),1.1,(126,77,58),False)
            line(at(5,0),at(16,0),1.2,(155,91,64),False)
            for t in (6,10,14):
                line(at(t,-4),at(t-1,-1),1.1,(160,96,68),False);line(at(t,2),at(t-1,5),1.1,(160,96,68),False)
            shorts=[at(1,-8),at(1,8),at(-8,9),at(-8,-9)]
            poly(shorts,(164,34,48),True);poly(shorts,(164,34,48),False)
            poly([at(-1,1),at(-2,7),at(-6,8),at(-6,3)],(212,55,68),False)
            line(at(0,-8),at(0,8),3.0,(225,224,211),True);line(at(0,-8),at(0,8),2.6,(225,224,211),False)
            for j in range(-6,7,3):line(at(-1,j),at(1,j),.8,(121,119,115),False)
            return
        if rig.get("rocklee_attire"):
            perp=(-td[1],td[0]); at=lambda t,w:(hip[0]+td[0]*t+perp[0]*w,hip[1]+td[1]*t+perp[1]*w)
            suit=[at(0,-8),at(12,-8),at(24,-10),at(28,-8),at(28,8),at(20,10),at(8,8),at(0,8)]
            poly(suit, rig['under'], True); poly(suit, rig['under'], False)
            vest=[at(2,-10),at(10,-11),at(22,-13),at(28,-10),at(30,-4),at(30,5),at(24,10),at(14,11),at(5,9),at(1,5)]
            poly(vest, rig['torso'], True); poly(vest, _shade(rig['torso'],1.08), False)
            collar=[at(23,-10),at(29,-7),at(28,-2),at(21,0),at(18,-4),at(18,-8)]
            poly(collar, _shade(rig['torso'],0.88), False)
            belt=[at(0,-8),at(0,8),at(-5,9),at(-5,-9)]
            poly(belt, (136,146,92), True); poly(belt, (158,168,104), False)
            # chest pouches
            for tt in (12,16,20,24):
                pouch=[at(tt,-4.8),at(tt,-1.4),at(5.5, -1.5),at(5.5,-4.9)]
            pouches = [
                [at(10,-4.8),at(10,-0.8),at(4,-0.8),at(4,-4.8)],
                [at(16,-4.8),at(16,-0.8),at(10,-0.8),at(10,-4.8)],
                [at(22,-4.8),at(22,-0.8),at(16,-0.8),at(16,-4.8)],
                [at(28,-4.8),at(28,-0.8),at(22,-0.8),at(22,-4.8)],
            ]
            for pp in pouches:
                poly(pp, _shade(rig['torso'],0.95), True); poly(pp, _shade(rig['torso'],1.10), False)
                topa, topb = pp[0], pp[3]
                line(topa, topb, 1.0, _shade(rig['torso'],0.75), False)
            return
        t_w = 26.5 if rig.get("luffy_gear4_attire") else (22.8 if rig.get("orange_piccolo_attire") else (22.5 if rig.get("whitebeard_attire") else (18.8 if rig.get("broly_attire") else (11.2 if rig.get("hit_attire") else (10.6 if rig.get("dio_attire") else 14.0)))))
        for outline in (True, False):
            line(hip, chest, t_w, rig["torso"], outline)
        under = rig["under"]
        if rig.get("piccolo_attire") or rig.get("orange_piccolo_attire"):
            # Túnica roxa fechada nas laterais/sovaco sem vazar pele no sovaco
            for out_t in (True, False):
                line(_add(hip, (td[0] * 2.0, td[1] * 2.0)), _add(chest, (td[0] * 1.5, td[1] * 1.5)), t_w + 1.0, rig["torso"], out_t)
        elif not rig.get("ichigo_attire") and not rig.get("yuji_attire"):
            line(_add(chest, (-td[0] * 7, -td[1] * 7)), chest, 10.0, under, False)
        if rig.get("open_vest"):
            # Apenas a abertura frontal estreita do colete (sem vazar nas costas)
            perp = (-td[1], td[0])
            front_lo = _add(_add(hip, (td[0] * 5, td[1] * 5)), (perp[0] * 4.5, perp[1] * 4.5))
            front_hi = _add(_add(chest, (-td[0] * 1, -td[1] * 1)), (perp[0] * 4.5, perp[1] * 4.5))
            line(front_lo, front_hi, 4.5, skin, False)
        if rig.get("scar"):
                sc = rig["scar"]
                mid_c = _mix(front_lo, front_hi, 0.55)
                pygame.draw.line(surf, sc, T((mid_c[0] - 2, mid_c[1] - 2)), T((mid_c[0] + 2, mid_c[1] + 2)), w_(1))
                pygame.draw.line(surf, sc, T((mid_c[0] - 2, mid_c[1] + 2)), T((mid_c[0] + 2, mid_c[1] - 2)), w_(1))
        if rig.get("armor"):
            line(_add(hip, (td[0] * 6, td[1] * 6)), sh, 13.0, rig["armor"]["color"], False)
            circle(_add(sh, (1, 1)), 5.4, rig["armor"]["shoulder"], True)
            circle(_add(sh, (1, 1)), 5.4, rig["armor"]["shoulder"], False)
        if rig.get("whitebeard_attire"):
            # Faixa/cinto roxo e base da calça desenhados na estrutura do tronco para nunca vazar na cintura
            pants_base = [
                (hip[0] - 8.5, hip[1] + 1.5),
                (hip[0] + 8.5, hip[1] + 1.5),
                (hip[0] + 9.5, hip[1] + 8.5),
                (hip[0] - 9.5, hip[1] + 8.5),
            ]
            poly(pants_base, rig["leg_up"], True)
            poly(pants_base, rig["leg_up"], False)
            belt_core = [
                (hip[0] - 9.0, hip[1] - 2.0),
                (hip[0] + 9.0, hip[1] - 2.0),
                (hip[0] + 8.5, hip[1] + 2.2),
                (hip[0] - 8.5, hip[1] + 2.2),
            ]
            poly(belt_core, (98, 48, 134), True)
            poly(belt_core, (112, 56, 152), False)
        else:
            line(hip, _add(hip, (td[0] * 3.5, td[1] * 3.5)), 14.0, rig["belt"], False)
        if rig.get("sash_tail"):
            st = _add(hip, (-5, 1))
            line(st, _add(st, (-4, 9)), 4.0, rig["belt"], True)
            line(st, _add(st, (-4, 9)), 4.0, rig["belt"], False)
        if rig.get("ssj1_classic_gi"):
            v_col = _shade(rig.get("blue_tone", (28, 66, 174)), 0.80)
            v_poly = [
                (chest[0] - 2.0, chest[1] - 1.5),
                (chest[0] + 6.5, chest[1] - 1.5),
                (chest[0] + 3.0, chest[1] + 5.8),
            ]
            poly(v_poly, v_col, True)
            poly(v_poly, v_col, False)

    def head():
        if rig.get("zoro_new_sprite"):
            from renders.zoro_sprite import draw_part
            draw_part(surf,T,S,J,pose,'head',costume=rig.get('zoro_costume'))
            return
        if rig.get("luffy_classic_sprite"):
            from renders.luffy_classic_sprite import draw_part
            draw_part(surf,T,S,J,pose,'head',costume=rig.get('luffy_costume','base'))
            return
        c = J["head"]
        if rig.get("tobirama_attire"):
            from renders.tobirama_render import draw_head
            draw_head(surf,c,T,S,rig)
            return
        if rig.get("konan_attire"):
            from renders.konan_render import head as konan_head
            konan_head(surf,c,T,S,rig,pose)
            return
        if rig.get("sasori_attire"):
            from renders.sasori_render import head as sasori_head
            sasori_head(surf,c,T,S,rig,pose)
            return
        if rig.get("kisame_attire"):
            from renders.kisame_render import head as kisame_head
            kisame_head(surf,c,T,S,rig,pose)
            return
        if rig.get("kakuzu_attire"):
            from renders.kakuzu_render import head as kakuzu_head
            kakuzu_head(surf,c,T,S,rig,pose)
            return
        if rig.get("hidan_attire"):
            from renders.hidan_render import head as hidan_head
            hidan_head(surf,c,T,S,rig,pose)
            return
        if rig.get("tobi_mask"):
            from renders.tobi_head import draw_head
            draw_head(surf, c, T, S, rig, pose)
            return
        if rig.get("hair_style") == "itachi" and rig.get("itachi_attire") and not rig.get("deidara_attire"):
            from renders.itachi_head import draw_head
            draw_head(surf, c, T, S, rig, pose)
            return
        if rig.get("gojo_shinjuku"):
            pt=lambda x,y:(c[0]+x,c[1]+y)
            face=[pt(-7,-7),pt(3,-8),pt(8,-4),pt(8,1),pt(9,3),pt(7,4),pt(5,7),pt(1,9),pt(-5,6),pt(-8,1)]
            poly(face,skin,True);poly(face,skin,False)
            # Hair silhouette fits the same head scale as the rest of the roster.
            hp=[(-9,3),(-11,-3),(-10,-7),(-14,-12),(-8,-11),(-10,-17),(-4,-14),(-3,-20),(1,-16),(5,-21),(7,-15),(12,-18),(10,-12),(14,-13),(11,-7),(12,-4),(7,-4),(4,-6),(1,-3),(-2,-6),(-5,-2),(-6,3)]
            hair=[pt(x,y) for x,y in hp];poly(hair,rig['hair'],True);poly(hair,rig['hair'],False)
            poly([pt(-10,-5),pt(-6,-10),pt(-9,-15),pt(-3,-12),pt(-3,-17),pt(1,-13),pt(5,-18),pt(4,-10),pt(10,-14),pt(8,-8),pt(3,-6),pt(-2,-7),pt(-6,-4)],(251,252,255),False)
            for a,b in (((-8,-4),(-5,-11)),((0,-7),(2,-14)),((6,-7),(10,-11))):
                pygame.draw.line(surf,(158,172,195),T(pt(*a)),T(pt(*b)),w_(1))
            # One eye at normal roster scale, bright blue iris, no blindfold.
            pygame.draw.polygon(surf,OUT,[T(pt(1,-1)),T(pt(7,-2)),T(pt(7,1)),T(pt(3,2))])
            pygame.draw.line(surf,(248,248,245),T(pt(3,0)),T(pt(6,0)),w_(1))
            pygame.draw.line(surf,rig['eye'],T(pt(5,0)),T(pt(5,1.4)),w_(1.4))
            pygame.draw.line(surf,(132,143,164),T(pt(1,-3)),T(pt(7,-3.4)),w_(1))
            pygame.draw.line(surf,(172,118,96),T(pt(6,2.3)),T(pt(7.5,3.6)),w_(1))
            pygame.draw.line(surf,(118,78,69),T(pt(2.8,5.6)),T(pt(6,4.8)),w_(1))
            return
        if rig.get('god_duo'):
            whis=rig['god_duo']=='whis'; pt=lambda a,b:(c[0]+a,c[1]+b)
            if not whis:
                if rig.get('god_variant'):
                    from renders.destruction_head import draw
                    draw(pt,poly,line,circle,skin,rig['god_variant']);return
                for sign in (-1,1):
                    ear=[pt(sign*3,-5),pt(sign*5,-17),pt(sign*9,-30),pt(sign*13,-24),pt(sign*11,-12),pt(sign*8,-5)]
                    poly(ear,skin,True);poly(ear,skin,False)
                    poly([pt(sign*6,-9),pt(sign*8,-24),pt(sign*10,-19),pt(sign*9,-11)],(97,62,123),False)
                line(pt(9,-18),pt(12,-19),3,(224,191,79),False)
                face=[pt(-8,-7),pt(4,-8),pt(9,-3),pt(10,2),pt(6,7),pt(0,9),pt(-6,5)]
                poly(face,skin,True);poly(face,skin,False)
                poly([pt(0,-3),pt(8,-4),pt(6,0),pt(1,0)],(250,208,66),False)
                line(pt(3,-3),pt(4,0),1.3,(43,28,53),False);line(pt(0,-4),pt(8,-5),1.2,(62,37,79),False)
                poly([pt(8,1),pt(10,2),pt(7,3)],(61,37,75),False);line(pt(4,5),pt(8,4),.9,(78,45,95),False)
            else:
                if rig.get('angel_hair'):
                    from renders.angel_head import draw
                    draw(pt,poly,line,circle,skin,rig['angel_hair']);return
                if rig.get('vados_attire'):
                    from renders.vados_head import ponytail
                    ponytail(pt,poly,line)
                face=[pt(-8,-6),pt(5,-7),pt(9,-1),pt(8,5),pt(3,9),pt(-4,7),pt(-8,1)]
                poly(face,skin,True);poly(face,skin,False)
                if rig.get('vados_attire'):
                    from renders.vados_head import crown
                    crown(pt,poly,line)
                else:
                    hair=[pt(-9,-3),pt(-11,-10),pt(-9,-18),pt(-5,-25),pt(3,-31),pt(12,-33),pt(16,-30),pt(10,-28),pt(6,-22),pt(6,-14),pt(5,-8),pt(1,-5),pt(-3,-9)]
                    poly(hair,(231,238,247),True);poly(hair,(231,238,247),False)
                    for j in range(4):line(pt(-8+j*3,-9-j),pt(-5+j*4,-24-j),1,(151,167,184),False)
                line(pt(0,-2),pt(6,-3),1,(59,75,105),False);line(pt(1,0),pt(6,0),1,(36,51,77),False)
                line(pt(4,5),pt(7,4),.8,(73,111,145),False)
            return
        if rig.get("deidara_attire"):
            from renders.deidara_render import head as draw_deidara_head
            draw_deidara_head(c,pose,poly,line,circle,skin)
            return
        circle(c, HEADR, skin, True)
        if rig.get("baki_attire"):
            # Paint an opaque face before the layered hair, not just its outline.
            pt=lambda x,y:(c[0]+x,c[1]+y)
            def face_poly(coords,col):
                pygame.draw.polygon(surf,col,[T(pt(x,y)) for x,y in coords])
            def face_line(a,b,col,w=1):
                pygame.draw.line(surf,col,T(pt(*a)),T(pt(*b)),w_(w))
            # Jaw and ear silhouette, with a clear skin-colored interior.
            face=[(-7,-7),(2,-10),(8,-6),(9,-1),(8,2),(9,3),(7,5),(5,8),(1,10),(-5,7),(-8,3),(-9,-2)]
            face_poly(face,OUT)
            face_poly([(-6,-6),(2,-8),(7,-5),(8,-1),(7,2),(8,3),(6,5),(4,7),(1,9),(-4,6),(-7,2),(-8,-2)],skin)
            face_poly([(-7,-2),(-4,0),(-3,5),(1,8),(-4,6),(-7,3)],(178,115,83))
            face_poly([(0,-5),(5,-5),(7,-2),(6,2),(4,4),(0,3)],(245,192,147))
            # Tousled brown hair, tapered strands and a visible brow/cheek.
            hp=[(-9,4),(-12,0),(-11,-4),(-14,-7),(-9,-8),(-11,-12),(-5,-11),(-6,-15),(-1,-13),(2,-16),(5,-13),(9,-15),(9,-11),(13,-10),(11,-7),(13,-4),(8,-5),(5,-3),(3,-6),(0,-2),(-1,-6),(-5,-1),(-6,3)]
            poly([pt(x,y) for x,y in hp],(48,31,29),True)
            face_poly(hp,(48,31,29))
            face_poly([(-11,-7),(-6,-11),(-5,-8),(-2,-13),(1,-11),(-3,-5),(-6,-4)],(89,49,37))
            face_poly([(0,-12),(3,-14),(5,-10),(9,-12),(9,-8),(5,-7),(3,-9)],(105,57,42))
            face_line((-8,-7),(-4,-10),(142,78,52));face_line((4,-12),(7,-10),(142,78,52))
            # Eye with a small white sclera and dark pupil; mouth is subtle.
            face_line((2,-1),(7,-2),(58,34,29),1)
            face_poly([(2,0),(7,-1),(6,2),(3,2)],(249,229,207))
            face_line((5,0),(5,1),(47,34,29),1)
            face_line((4,5),(6,5),(119,69,53),1)
            return
        if rig.get("vasto_lorde_attire"):
            head_vl = (c[0] + 1.0, c[1] - 1.2)
            # Cabelo longo natural em camadas onduladas atrás da cabeça
            strands_l = [
                [(head_vl[0] - 3.0, head_vl[1] - 6.5), (head_vl[0] - 15.0, head_vl[1] - 6.0), (head_vl[0] - 25.0, head_vl[1] + 4.0), (head_vl[0] - 20.0, head_vl[1] + 11.0), (head_vl[0] - 9.0, head_vl[1] + 5.0)],
                [(head_vl[0] - 4.0, head_vl[1] - 2.0), (head_vl[0] - 17.0, head_vl[1] + 1.0), (head_vl[0] - 23.0, head_vl[1] + 13.0), (head_vl[0] - 15.0, head_vl[1] + 18.0), (head_vl[0] - 7.0, head_vl[1] + 9.0)],
            ]
            strands_r = [
                [(head_vl[0] + 3.0, head_vl[1] - 6.0), (head_vl[0] + 14.0, head_vl[1] - 4.5), (head_vl[0] + 22.0, head_vl[1] + 5.0), (head_vl[0] + 16.0, head_vl[1] + 12.0), (head_vl[0] + 6.0, head_vl[1] + 5.0)],
                [(head_vl[0] + 3.5, head_vl[1] - 1.5), (head_vl[0] + 15.0, head_vl[1] + 2.5), (head_vl[0] + 19.0, head_vl[1] + 14.0), (head_vl[0] + 11.0, head_vl[1] + 17.0), (head_vl[0] + 5.0, head_vl[1] + 8.0)],
            ]
            for st_pts in strands_l + strands_r:
                poly(st_pts, (224, 118, 24), True)
                poly(st_pts, (255, 186, 62), False)
            # Máscara branca bem visível com chifres e detalhes pretos
            pygame.draw.circle(surf, (24, 20, 30), T(head_vl), max(2, int(round((HEADR + 1.4) * S))))
            pygame.draw.circle(surf, (252, 254, 255), T(head_vl), max(2, int(round((HEADR + 0.3) * S))))
            for h_sign in (-1.0, 1.0):
                horn_poly = [
                    (head_vl[0] + h_sign * 4.5, head_vl[1] - 6.5),
                    (head_vl[0] + h_sign * 13.5, head_vl[1] - 18.5),
                    (head_vl[0] + h_sign * 18.5, head_vl[1] - 14.0),
                    (head_vl[0] + h_sign * 11.0, head_vl[1] - 5.0),
                ]
                poly(horn_poly, (252, 254, 255), True)
                poly(horn_poly, (24, 20, 30), False)
            pygame.draw.line(surf, (22, 18, 28), T((head_vl[0] + 1.5, head_vl[1] + 0.5)), T((head_vl[0] + 7.2, head_vl[1] + 0.5)), w_(3.4))
            pygame.draw.line(surf, (238, 42, 48), T((head_vl[0] + 3.0, head_vl[1] + 0.5)), T((head_vl[0] + 6.4, head_vl[1] + 0.5)), w_(1.4))
            for sk_x in (2.5, 4.5, 6.5):
                pygame.draw.line(surf, (24, 20, 30), T((head_vl[0] + sk_x, head_vl[1] + 3.2)), T((head_vl[0] + sk_x, head_vl[1] + 7.2)), w_(1.4))
            return
        if rig.get("pain_attire"):
            circle(c, HEADR, skin, True)
            hair = HAIR.get("pain")
            hp = [(c[0] + px, c[1] + py) for px, py in hair]
            poly(hp, rig["hair"], True)
            circle(c, HEADR, skin, False)
            poly(hp, rig["hair"], False)
            for ax, ay, bx, by in ((-9,-4,-11,-10),(-4,-5,-7,-13),(0,-6,0,-16),(5,-5,8,-13)):
                line((c[0]+ax,c[1]+ay),(c[0]+bx,c[1]+by),1.0,(210,78,18),False)
                line((c[0]+ax+1,c[1]+ay),(c[0]+bx+1,c[1]+by),0.8,(255,178,73),False)
            # bandana metálica e faixa preta
            band_y = c[1] - 3.0
            line((c[0] - 8.8, band_y), (c[0] + 8.2, band_y), 3.8, (18, 20, 28), True)
            line((c[0] - 8.8, band_y), (c[0] + 8.2, band_y), 2.8, (34, 36, 50), False)
            plate = [(c[0] - 0.8, band_y - 2.3), (c[0] + 7.6, band_y - 2.0), (c[0] + 7.4, band_y + 2.2), (c[0] - 1.0, band_y + 2.0)]
            poly(plate, (170, 178, 194), True)
            poly(plate, (228, 236, 248), False)
            # riscos do símbolo riscado
            line((c[0] + 0.8, band_y + 0.3), (c[0] + 6.2, band_y + 0.3), 1.2, (32, 36, 48), False)
            for sx in (1.5, 4.0, 6.5):
                line((c[0] + sx, band_y - 1.0), (c[0] + sx, band_y + 1.4), 0.9, (38, 40, 52), False)
            line((c[0] + 0.8, band_y - 1.7), (c[0] + 6.8, band_y + 1.8), 1.1, (96, 24, 24), False)
            # olhos rinnegan
            eye_base = (224, 214, 250)
            eye_ring = (152, 112, 224)
            for ex in (3.4, 6.2):
                pygame.draw.circle(surf, eye_base, T((c[0] + ex, c[1] + 0.2)), max(1, int(round(1.7 * S))))
                for rr in (1.5, 1.1, 0.7):
                    pygame.draw.circle(surf, eye_ring, T((c[0] + ex, c[1] + 0.2)), max(1, int(round(rr * S))), max(1, int(round(0.35 * S))))
                pygame.draw.circle(surf, (64, 34, 88), T((c[0] + ex, c[1] + 0.2)), max(1, int(round(0.45 * S))))
            line((c[0] + 1.8, c[1] - 1.1), (c[0] + 4.8, c[1] - 1.7), 1.2, (92, 54, 38), False)
            line((c[0] + 5.2, c[1] - 1.4), (c[0] + 7.8, c[1] - 1.7), 1.2, (92, 54, 38), False)
            # nariz e piercings
            line((c[0] + 5.6, c[1] + 1.1), (c[0] + 6.6, c[1] + 3.6), 1.1, (150, 104, 90), False)
            for px, py in ((4.6, 2.6), (5.6, 2.3), (6.6, 2.6), (4.8, 4.4), (6.4, 4.4), (5.6, 5.7)):
                pygame.draw.circle(surf, (28, 28, 36), T((c[0] + px, c[1] + py)), max(1, int(round(0.55 * S))))
            line((c[0] + 3.9, c[1] + 6.1), (c[0] + 6.8, c[1] + 6.0), 1.0, (150, 104, 90), False)
            return
        if rig.get("red_strap"):
            circle(c, HEADR, skin, True)
            hair = HAIR.get("ichigo")
            if hair:
                hp = [(c[0] + px, c[1] + py) for px, py in hair]
                poly(hp, rig["hair"], True)
                circle(c, HEADR, skin, False)
                poly(hp, rig["hair"], False)
                for sx_h, sy_h, ex_h, ey_h in ((-5.0, -5.0, -9.5, -14.0), (0.0, -6.5, -1.0, -18.5), (4.5, -5.0, 8.5, -14.0)):
                    pygame.draw.line(surf, (255, 198, 72), T((c[0] + sx_h, c[1] + sy_h)), T((c[0] + ex_h, c[1] + ey_h)), w_(1.2))
            pygame.draw.line(surf, (28, 24, 30), T((c[0] + 2.2, c[1] - 1.2)), T((c[0] + 6.8, c[1] - 0.8)), w_(1.4))
            pygame.draw.line(surf, rig["eye"], T((c[0] + 3.2, c[1] + 0.4)), T((c[0] + 6.4, c[1] + 0.4)), w_(1.6))
            pygame.draw.line(surf, (168, 96, 82), T((c[0] + 3.6, c[1] + 5.2)), T((c[0] + 6.0, c[1] + 5.0)), w_(1.2))
            return
        if rig.get("naruto_sage_attire"):
            circle(c, HEADR, skin, True)
            hair = HAIR.get("naruto")
            hp = [(c[0] + px, c[1] + py) for px, py in hair]
            poly(hp, rig["hair"], True)
            circle(c, HEADR, skin, False)
            poly(hp, rig["hair"], False)
            for dx_m, dy_m, ex_m, ey_m in (
                (-5.5, -5.0, -9.5, -14.5),
                (-0.5, -6.5, -1.0, -19.5),
                (4.0, -5.5, 7.5, -15.5),
            ):
                pygame.draw.line(surf, (212, 162, 24), T((c[0] + dx_m, c[1] + dy_m)), T((c[0] + ex_m, c[1] + ey_m)), w_(1.4))
                pygame.draw.line(surf, (255, 244, 138), T((c[0] + dx_m + 0.9, c[1] + dy_m)), T((c[0] + ex_m + 0.9, c[1] + ey_m)), w_(0.9))
            band_y = c[1] - 3.2
            line((c[0] - 8.4, band_y), (c[0] + 8.0, band_y), 3.6, (24, 26, 36), True)
            line((c[0] - 8.4, band_y), (c[0] + 8.0, band_y), 2.5, (42, 46, 62), False)
            for rib_y, rib_dx, rib_dy in ((-1.0, -15.0, 2.2), (1.2, -14.0, 5.2)):
                line((c[0] - 7.8, band_y + rib_y), (c[0] + rib_dx, band_y + rib_dy), 2.0, (24, 26, 36), True)
                line((c[0] - 7.8, band_y + rib_y), (c[0] + rib_dx, band_y + rib_dy), 1.3, (46, 50, 68), False)
            plate_nr = [
                (c[0] + 1.4, band_y - 2.2),
                (c[0] + 7.5, band_y - 2.0),
                (c[0] + 7.3, band_y + 2.2),
                (c[0] + 1.3, band_y + 2.0),
            ]
            poly(plate_nr, (186, 198, 214), True)
            poly(plate_nr, (240, 246, 255), False)
            circle((c[0] + 4.4, band_y), 1.2, (28, 32, 46), False)
            pygame.draw.line(surf, (218, 76, 34), T((c[0] + 1.8, c[1] + 0.3)), T((c[0] + 7.2, c[1] + 0.3)), w_(2.6))
            pygame.draw.line(surf, (248, 198, 42), T((c[0] + 3.0, c[1] + 0.3)), T((c[0] + 6.4, c[1] + 0.3)), w_(1.4))
            for wy_nr in (1.7, 3.0, 4.3):
                pygame.draw.line(surf, (176, 72, 36), T((c[0] + 2.2, c[1] + wy_nr)), T((c[0] + 4.6, c[1] + wy_nr)), w_(1.0))
            pygame.draw.line(surf, (156, 86, 68), T((c[0] + 3.4, c[1] + 5.3)), T((c[0] + 6.2, c[1] + 5.1)), w_(1.2))
            return
        if rig.get("sasuke_kid_attire") or rig.get("sasuke_kid_head"):
            # Silhueta lateral inspirada no sprite de referencia: bandana entre as mechas.
            def at(x,y): return (c[0]+x,c[1]+y)
            def shape(points,col,outline=False):
                pts=[at(x,y) for x,y in points]
                if outline: poly(pts,col,True)
                pygame.draw.polygon(surf,col,[T(q) for q in pts])
            def stroke(points,col,width=1):
                pygame.draw.lines(surf,col,False,[T(at(x,y)) for x,y in points],w_(width))
            dark=rig.get('hair_dark',(15,18,28)); hair=rig.get('hair',(25,30,42)); hi=rig.get('hair_hi',(43,50,63))
            # Pontas traseiras e nuca, atras da face.
            if rig.get('sasuke_cs2_attire'):
                # Uma massa unica, com pontas compridas voltadas para a nuca.
                shape([(-5,-11),(-13,-19),(-15,-13),(-24,-19),(-22,-12),(-34,-15),(-29,-7),(-42,-9),(-34,-1),(-43,4),(-32,6),(-37,12),(-25,10),(-29,16),(-16,12),(-18,18),(-8,12),(-3,10),(2,-8)],hair,True)
                shape([(-6,-9),(-15,-13),(-12,-7),(-29,-12),(-24,-5),(-36,-6),(-28,1),(-39,4),(-28,5),(-34,10),(-22,8),(-26,14),(-13,10),(-16,16),(-7,10),(-3,3)],dark)
                shape([(-9,-12),(-14,-15),(-13,-10),(-23,-15),(-18,-9),(-29,-11),(-20,-5),(-11,-3),(-4,-7)],hi)
                stroke([(-25,-8),(-17,-5),(-10,1)],hair,.8)
                stroke([(-28,5),(-18,4),(-10,6)],hair,.8)
            else:
                shape([(-7,-8),(-13,-11),(-11,-6),(-18,-6),(-12,-1),(-17,2),(-10,3),(-13,7),(-6,5),(-3,8),(-1,0),(2,-8)],dark,True)
                shape([(-13,-6),(-7,-8),(-4,-5),(-10,-2),(-15,-5)],hair)
            # Perfil com a pele livre abaixo da franja.
            shape([(-7,-6),(-2,-9),(5,-8),(8,-4),(8.4,.8),(9.2,2),(7.5,3.5),(6.5,6),(3.2,8.5),(-2,8),(-6,5),(-7,1)],skin,True)
            shape([(-6,-3),(-3,-2),(-2,4),(3,8),(-2,8),(-6,5)],((127,115,103) if rig.get("sasuke_cs2_attire") else (206,155,126)))
            shape([(-8,-.1),(-6,-1),(-4,1),(-4,4),(-6,5),(-8,2)],skin,True)
            stroke([(-7,1),(-6,2),(-6,3)],((100,88,79) if rig.get("sasuke_cs2_attire") else (160,107,89)),.8)
            if not rig.get("sasuke_kid_head"):
                # Tecido amarrado, visivel na lateral traseira, sob o cabelo.
                shape([(-8,-4),(-12,-3),(-16,0),(-13,1),(-10,0),(-14,5),(-9,3),(-6,-1)],(24,53,107),True)
                shape([(-12,-2),(-8,-4),(-9,-1),(-14,0)],(44,79,139))
                # Bandana acompanha a testa; placa curta, no lado frontal.
                shape([(-6,-5),(6,-6),(8,-4),(8,-1.6),(-6,-1.6)],(22,43,90),True)
                shape([(2.4,-5.5),(6.9,-5.7),(7.5,-4.6),(7.5,-1.8),(2.5,-1.8)],(191,201,214),True)
                shape([(3,-5.1),(6.6,-5.2),(7,-4.6),(6.9,-2.3),(3,-2.3)],(231,237,246))
                stroke([(5.7,-4.5),(4.5,-4.4),(4.3,-3.4),(5.2,-3.0),(5.8,-3.7)],(95,107,125),.65)
            # Topo arredondado, pontas para tras e franja recortada ao redor da placa.
            shape([(-12,-5),(-16,-8),(-10,-8),(-12,-12),(-6,-10),(-3,-13),(2,-13),(6,-11),(9,-7),(9,-4),(8,-1),(7.5,-6),(3.6,-6.5),(1.8,-4.2),(0.8,-1.3),(-1.4,1.8),(-2.4,-1.7),(-4.1,1.3),(-5,5),(-7,2),(-8,-2)],hair,True)
            shape([(-10,-8),(-5,-10),(-1,-12),(3,-11),(6,-9),(1,-9),(-3,-7),(-6,-3),(-7,-5)],hi)
            shape([(-3,-8),(0,-10),(3,-9),(1,-5),(-1,-1),(-1.8,-4)],dark)
            # Mecha lateral mais longa, cai sobre a gola sem tapar o olho.
            shape([(-7,-5),(-3.7,-5),(-3.6,-.5),(-4.6,5.2),(-3.5,10.2),(-6.2,8.2),(-7.8,4.2),(-8.5,-.5)],dark,True)
            shape([(-7,-4),(-5.3,-3.8),(-5.6,4.8),(-5.1,7.5),(-6.8,4.1)],hi)
            # Olho vermelho, sem branco, logo abaixo da placa.
            stroke([(3.1,-.9),(6.8,-.7)],(18,20,30),1.1)
            eye_col = rig.get('eye',(255,38,49)) if pose.get("sharingan_active") or rig.get('sasuke_cs2_attire') else (218,27,42)
            if rig.get('sasuke_cs2_attire'):
                shape([(1.6,-1.4),(6.9,-1.5),(7.1,2.2),(2.2,2.0)], rig.get('cs2_mark',(60,60,78)))
                shape([(2.8,.0),(6.9,.0),(6.4,1.8),(3.0,1.7)], eye_col)
                stroke([(1.8,2.6),(3.6,3.0),(5.0,3.8)], rig.get('cs2_mark',(60,60,78)), .9)
            else:
                shape([(2.8,.0),(6.9,.0),(6.4,1.7),(3.1,1.6)],eye_col)
            stroke([(3.8,5.2),(6.4,5)],((100,88,79) if rig.get("sasuke_cs2_attire") else (156,86,68)),.9)
            return
        if rig.get("adam_attire"):
            # Hair layers leave a clear window for the eye in every pose.
            def at(x,y): return (c[0]+x,c[1]+y)
            def shape(points,col,outline=False):
                pts=[at(x,y) for x,y in points]
                if outline: poly(pts,col,True)
                pygame.draw.polygon(surf,col,[T(q) for q in pts])
            def stroke(points,col,width=1):
                pygame.draw.lines(surf,col,False,[T(at(x,y)) for x,y in points],w_(width))
            hair=rig.get("hair",(192,184,146))
            hi=rig.get("hair_hi",(231,222,180))
            shade=(139,132,103)
            # Nape and back locks, behind the face.
            shape([(-9,5),(-13,1),(-11,-4),(-14,-8),(-9,-12),(-5,-15),(2,-15),(9,-11),(12,-5),(10,2),(7,6),(5,5),(2,9),(-2,6),(-5,8),(-6,5)],shade,True)
            # Face with a modest jaw and a clearly visible forward-facing eye.
            shape([(-7,-5),(-2,-9),(5,-8),(8,-4),(9,1),(8,4),(5,8),(1,9),(-4,6),(-7,2)],skin,True)
            shape([(-7,-3),(-4,-2),(-3,4),(1,8),(-4,6),(-7,2)],(201,173,164))
            eye_active=bool(pose.get("adam_gold_eyes"))
            eye_col=(188,255,135) if eye_active else rig.get("eye",(92,188,208))
            # Eye and eyebrow are below the fringe, rather than painted over it.
            shape([(2,-.1),(6,-.4),(8,1),(6,3),(3,2.7)],(49,43,47))
            shape([(3,.8),(7,.6),(6,2),(3.5,2)],(239,238,224))
            shape([(4,.7),(6,.7),(6,2.2),(4.4,2.2)],eye_col)
            stroke([(5,.9),(5,1.6)],(43,64,69))
            stroke([(4.4,.7),(5,.7)],(255,255,246))
            stroke([(2,-2),(5,-2.4),(7,-1.7)],shade)
            stroke([(7,4),(8,4.5)],(177,131,124))
            stroke([(3,6),(5,5.8)],(153,104,100))
            # Blond fringe: swept back on the left, raised above the eye on the right.
            shape([(-12,0),(-10,-4),(-14,-4),(-10,-8),(-14,-9),(-8,-10),(-7,-14),(-3,-12),(0,-15),(5,-14),(9,-11),(11,-7),(12,-4),(8,-5),(7,-3.8),(5,-5.2),(3,-7),(1,-4),(-1,-.5),(-3,1),(-3,-4),(-7,0),(-6,-4),(-10,1)],hair,True)
            shape([(-10,-8),(-4,-12),(0,-12),(-3,-8),(-9,-5)],hi)
            shape([(-2,-12),(2,-13),(3,-10),(0,-5),(-2,-2),(-1,-7)],hi)
            shape([(4,-13),(8,-10),(10,-6),(6,-8),(4,-9)],hi)
            stroke([(-10,-4),(-6,-6),(-4,-9)],shade)
            stroke([(2,-12),(4,-9),(2,-5)],shade)
            # Small curved ahoge, rather than a large pointed spike.
            stroke([(0,-13),(-2,-17),(-1,-19),(2,-20),(5,-19)],OUT,2.8)
            stroke([(0,-13),(-2,-17),(-1,-19),(2,-20),(5,-19)],hi,1.2)
            return
        if rig.get("megumi_attire"):
            circle(c, HEADR, skin, True)
            m_hair = [
                (c[0] - 9.0, c[1] + 2.0),
                (c[0] - 15.0, c[1] - 1.5),
                (c[0] - 10.5, c[1] - 5.5),
                (c[0] - 14.5, c[1] - 10.5),
                (c[0] - 8.2, c[1] - 9.5),
                (c[0] - 6.5, c[1] - 15.0),
                (c[0] - 2.0, c[1] - 10.5),
                (c[0] + 1.5, c[1] - 15.5),
                (c[0] + 4.2, c[1] - 9.5),
                (c[0] + 8.5, c[1] - 11.5),
                (c[0] + 7.2, c[1] - 5.0),
                (c[0] + 9.2, c[1] - 1.0),
                (c[0] + 6.4, c[1] - 2.2),
                (c[0] + 4.5, c[1] + 2.2),
                (c[0] + 2.5, c[1] - 2.0),
                (c[0] + 0.2, c[1] + 2.5),
                (c[0] - 2.2, c[1] - 2.0),
                (c[0] - 5.2, c[1] + 1.8),
            ]
            poly(m_hair, rig["hair"], True)
            circle(c, HEADR, skin, False)
            poly(m_hair, (14, 16, 26), False)
            pygame.draw.line(surf, (22, 24, 34), T((c[0] + 2.2, c[1] - 1.0)), T((c[0] + 6.8, c[1] - 0.5)), w_(1.4))
            pygame.draw.line(surf, rig["eye"], T((c[0] + 3.0, c[1] + 0.6)), T((c[0] + 6.4, c[1] + 0.6)), w_(1.6))
            pygame.draw.line(surf, (156, 86, 68), T((c[0] + 3.5, c[1] + 5.2)), T((c[0] + 6.0, c[1] + 5.1)), w_(1.2))
            return
        if rig.get("naruto_kid_attire"):
            circle(c, HEADR, skin, True)
            hair = HAIR.get("naruto")
            hp = [(c[0] + px, c[1] + py) for px, py in hair]
            poly(hp, rig["hair"], True)
            circle(c, HEADR, skin, False)
            poly(hp, rig["hair"], False)
            band_y = c[1] - 3.0
            line((c[0] - 8.4, band_y), (c[0] + 8.0, band_y), 3.8, (22, 62, 148), True)
            line((c[0] - 8.4, band_y), (c[0] + 8.0, band_y), 2.7, (42, 108, 224), False)
            line((c[0] - 7.8, band_y + 1.0), (c[0] - 13.5, band_y + 3.2), 2.2, (22, 62, 148), True)
            line((c[0] - 7.8, band_y + 1.0), (c[0] - 13.5, band_y + 3.2), 1.4, (42, 108, 224), False)
            plate_nk = [
                (c[0] + 1.4, band_y - 2.2),
                (c[0] + 7.5, band_y - 2.0),
                (c[0] + 7.3, band_y + 2.2),
                (c[0] + 1.3, band_y + 2.0),
            ]
            poly(plate_nk, (192, 202, 218), True)
            poly(plate_nk, (242, 248, 255), False)
            circle((c[0] + 4.4, band_y), 1.2, (28, 32, 46), False)
            pygame.draw.line(surf, (206, 152, 26), T((c[0] + 2.2, c[1] - 1.2)), T((c[0] + 7.2, c[1] - 0.6)), w_(1.4))
            pygame.draw.line(surf, rig["eye"], T((c[0] + 3.0, c[1] + 0.4)), T((c[0] + 6.5, c[1] + 0.4)), w_(1.6))
            for wy_nk in (1.7, 3.0, 4.3):
                pygame.draw.line(surf, (176, 72, 36), T((c[0] + 2.2, c[1] + wy_nk)), T((c[0] + 4.6, c[1] + wy_nk)), w_(1.0))
            pygame.draw.line(surf, (156, 86, 68), T((c[0] + 3.4, c[1] + 5.3)), T((c[0] + 6.2, c[1] + 5.1)), w_(1.2))
            return
        if rig.get("naruto_mk2_attire"):
            circle(c, HEADR, (255, 214, 92), True)
            hair = HAIR.get("naruto")
            hp = [(c[0] + px, c[1] + py) for px, py in hair]
            poly(hp, (255, 232, 122), True)
            circle(c, HEADR, (255, 214, 92), False)
            poly(hp, (255, 168, 36), False)
            for fl_side, fl_y in ((-1.0, -2.5), (1.0, -1.5)):
                fl_poly = [
                    (c[0] + fl_side * 6.5, c[1] + fl_y - 2.2),
                    (c[0] + fl_side * 16.5, c[1] + fl_y - 5.2),
                    (c[0] + fl_side * 13.0, c[1] + fl_y + 0.5),
                    (c[0] + fl_side * 15.0, c[1] + fl_y + 2.8),
                    (c[0] + fl_side * 6.5, c[1] + fl_y + 2.0),
                ]
                poly(fl_poly, (255, 152, 28), True)
                poly(fl_poly, (255, 242, 145), False)
            band_y = c[1] - 3.2
            line((c[0] - 8.4, band_y), (c[0] + 8.0, band_y), 3.4, (255, 218, 96), True)
            line((c[0] - 8.4, band_y), (c[0] + 8.0, band_y), 2.2, (255, 244, 168), False)
            plate_mk2 = [
                (c[0] + 1.4, band_y - 2.1),
                (c[0] + 7.4, band_y - 1.9),
                (c[0] + 7.2, band_y + 2.1),
                (c[0] + 1.3, band_y + 1.9),
            ]
            poly(plate_mk2, (255, 238, 142), True)
            poly(plate_mk2, (255, 252, 210), False)
            circle((c[0] + 4.4, band_y), 1.1, (196, 78, 22), False)
            pygame.draw.line(surf, (238, 86, 24), T((c[0] + 2.6, c[1] + 0.3)), T((c[0] + 6.8, c[1] + 0.3)), w_(2.2))
            pygame.draw.line(surf, (255, 226, 92), T((c[0] + 3.4, c[1] + 0.3)), T((c[0] + 6.2, c[1] + 0.3)), w_(1.1))
            for wy_mk2 in (1.7, 3.0, 4.3):
                pygame.draw.line(surf, (42, 24, 38), T((c[0] + 2.2, c[1] + wy_mk2)), T((c[0] + 4.8, c[1] + wy_mk2)), w_(1.2))
            pygame.draw.line(surf, (176, 68, 32), T((c[0] + 3.4, c[1] + 5.2)), T((c[0] + 6.0, c[1] + 5.0)), w_(1.2))
            return
        if rig.get("uryu_attire"):
            circle(c, HEADR, skin, True)
            # Cabelo escuro azul-marinho/preto com mechas e franja do Uryū (image_6e8bc3.png)
            u_hair = [
                (c[0] - 9.4, c[1] + 2.5),
                (c[0] - 10.8, c[1] - 5.8),
                (c[0] - 6.8, c[1] - 11.8),
                (c[0] + 2.2, c[1] - 12.4),
                (c[0] + 8.8, c[1] - 8.6),
                (c[0] + 9.4, c[1] - 1.5),
                (c[0] + 6.8, c[1] + 5.0),
                (c[0] + 3.8, c[1] - 2.2),
                (c[0] - 2.4, c[1] - 2.2),
                (c[0] - 12.2, c[1] + 6.2),
                (c[0] - 7.8, c[1] + 6.8),
            ]
            poly(u_hair, (24, 28, 48), True)
            poly(u_hair, (64, 82, 128), False)
            circle(c, HEADR, skin, False)
            poly(u_hair, (24, 28, 48), False)
            # Detalhes de mechas no cabelo
            pygame.draw.line(surf, (68, 88, 136), T((c[0] - 4.5, c[1] - 9.5)), T((c[0] - 7.5, c[1] - 2.0)), w_(1.1))
            pygame.draw.line(surf, (68, 88, 136), T((c[0] + 4.5, c[1] - 8.5)), T((c[0] + 6.2, c[1] + 2.5)), w_(1.1))
            # Óculos retangulares nítidos com armação, brilho e olhar atento do Uryū
            pygame.draw.line(surf, (38, 46, 68), T((c[0] + 2.0, c[1] - 0.6)), T((c[0] + 7.6, c[1] - 0.4)), w_(1.4))
            pygame.draw.line(surf, (78, 152, 236), T((c[0] + 3.2, c[1] + 0.5)), T((c[0] + 6.4, c[1] + 0.5)), w_(1.6))
            gx0 = int(round((c[0] + 2.0 - CX) * S + anchor[0]))
            gy0 = int(round((c[1] - 1.5 - GY) * S + anchor[1]))
            gw = max(4, int(round(5.6 * S)))
            gh = max(3, int(round(3.6 * S)))
            pygame.draw.rect(surf, (195, 224, 252, 110), (gx0, gy0, gw, gh))
            pygame.draw.rect(surf, (226, 240, 255), (gx0, gy0, gw, gh), max(1, int(round(1.2 * S))))
            pygame.draw.line(surf, (245, 252, 255), (gx0 + 1, gy0 + 1), (gx0 + max(2, gw - 2), gy0 + max(1, gh - 2)), max(1, int(round(1.0 * S))))
            pygame.draw.line(surf, (158, 96, 82), T((c[0] + 3.6, c[1] + 5.2)), T((c[0] + 6.0, c[1] + 5.0)), w_(1.2))
            return
        if rig.get("naruto_attire"):
            circle(c, HEADR, skin, True)
            hair = HAIR.get("naruto")
            hp = [(c[0] + px, c[1] + py) for px, py in hair]
            poly(hp, rig["hair"], True)
            circle(c, HEADR, skin, False)
            poly(hp, rig["hair"], False)
            for dx_m, dy_m, ex_m, ey_m in (
                (-5.5, -5.0, -9.5, -14.5),
                (-0.5, -6.5, -1.0, -19.5),
                (4.0, -5.5, 7.5, -15.5),
            ):
                pygame.draw.line(surf, (212, 162, 24), T((c[0] + dx_m, c[1] + dy_m)), T((c[0] + ex_m, c[1] + ey_m)), w_(1.4))
                pygame.draw.line(surf, (255, 244, 138), T((c[0] + dx_m + 0.9, c[1] + dy_m)), T((c[0] + ex_m + 0.9, c[1] + ey_m)), w_(0.9))
            band_y = c[1] - 3.2
            line((c[0] - 8.4, band_y), (c[0] + 8.0, band_y), 3.6, (24, 26, 36), True)
            line((c[0] - 8.4, band_y), (c[0] + 8.0, band_y), 2.5, (42, 46, 62), False)
            for rib_y, rib_dx, rib_dy in ((-1.0, -14.5, 2.5), (1.2, -13.5, 5.5)):
                line((c[0] - 7.8, band_y + rib_y), (c[0] + rib_dx, band_y + rib_dy), 2.0, (24, 26, 36), True)
                line((c[0] - 7.8, band_y + rib_y), (c[0] + rib_dx, band_y + rib_dy), 1.3, (46, 50, 68), False)
            plate_nr = [
                (c[0] + 1.4, band_y - 2.2),
                (c[0] + 7.5, band_y - 2.0),
                (c[0] + 7.3, band_y + 2.2),
                (c[0] + 1.3, band_y + 2.0),
            ]
            poly(plate_nr, (186, 198, 214), True)
            poly(plate_nr, (240, 246, 255), False)
            circle((c[0] + 4.4, band_y), 1.2, (28, 32, 46), False)
            pygame.draw.line(surf, (196, 146, 22), T((c[0] + 2.2, c[1] - 1.2)), T((c[0] + 7.2, c[1] - 0.6)), w_(1.4))
            pygame.draw.line(surf, rig["eye"], T((c[0] + 3.0, c[1] + 0.4)), T((c[0] + 6.5, c[1] + 0.4)), w_(1.6))
            for wy_nr in (1.7, 3.0, 4.3):
                pygame.draw.line(surf, (176, 72, 36), T((c[0] + 2.2, c[1] + wy_nr)), T((c[0] + 4.6, c[1] + wy_nr)), w_(1.0))
            pygame.draw.line(surf, (156, 86, 68), T((c[0] + 3.4, c[1] + 5.3)), T((c[0] + 6.2, c[1] + 5.1)), w_(1.2))
            return
        if (rig.get("pucci_attire") or rig.get("pucci_lua_attire")):
            circle(c, HEADR, skin, True)
            circle(c, HEADR, skin, False)
            hair_w = (234, 238, 246)
            hair_w_hi = (250, 252, 255)
            hair_w_sh = (164, 174, 190)
            crown_hair = [
                (c[0] - 8.6, c[1] + 1.5),
                (c[0] - 8.8, c[1] - 4.5),
                (c[0] - 6.5, c[1] - 8.6),
                (c[0] + 0.5, c[1] - 9.2),
                (c[0] + 6.5, c[1] - 8.2),
                (c[0] + 8.4, c[1] - 3.2),
                (c[0] + 5.2, c[1] - 3.6),
                (c[0] + 2.2, c[1] - 2.6),
                (c[0] - 1.5, c[1] - 3.4),
                (c[0] - 3.2, c[1] + 1.8),
            ]
            poly(crown_hair, hair_w, True)
            poly(crown_hair, hair_w_hi, False)
            line((c[0] - 3.5, c[1] - 8.8), (c[0] - 2.0, c[1] - 3.5), 1.2, hair_w_sh, False)
            line((c[0] + 2.5, c[1] - 8.6), (c[0] + 3.2, c[1] - 3.5), 1.2, hair_w_sh, False)
            line((c[0] + 0.8, c[1] - 2.8), (c[0] + 1.2, c[1] + 4.8), 1.4, hair_w_hi, False)
            line((c[0] + 1.2, c[1] + 4.8), (c[0] + 5.6, c[1] + 5.8), 1.4, hair_w_hi, False)
            line((c[0] - 2.2, c[1] - 2.5), (c[0] - 1.8, c[1] + 3.6), 1.3, hair_w_hi, False)
            pygame.draw.line(surf, hair_w_hi, T((c[0] + 2.4, c[1] - 1.7)), T((c[0] + 7.4, c[1] - 0.8)), w_(1.6))
            pygame.draw.line(surf, (24, 24, 34), T((c[0] + 3.0, c[1] + 0.2)), T((c[0] + 6.8, c[1] + 0.2)), w_(1.7))
            pygame.draw.line(surf, rig["eye"], T((c[0] + 3.6, c[1] + 0.2)), T((c[0] + 6.0, c[1] + 0.2)), w_(1.4))
            pygame.draw.line(surf, _shade(skin, 0.72), T((c[0] + 6.4, c[1] + 0.8)), T((c[0] + 7.4, c[1] + 3.1)), w_(1.2))
            pygame.draw.line(surf, _shade(skin, 0.66), T((c[0] + 3.5, c[1] + 4.2)), T((c[0] + 6.3, c[1] + 4.1)), w_(1.3))
            return
        if rig.get("polnareff_attire"):
            circle(c, HEADR, skin, True)
            circle(c, HEADR, skin, False)
            # Cabelo prateado vertical característico do Polnareff subindo do topo/nuca (imagem 5f264b.jpg)
            hair_p = (206, 218, 232)
            hair_p_hi = (238, 245, 252)
            hair_p_sh = (148, 162, 182)
            cyl_hair = [
                (c[0] - 7.5, c[1] - 2.0),
                (c[0] - 8.5, c[1] - 24.5),
                (c[0] + 5.5, c[1] - 24.5),
                (c[0] + 4.5, c[1] - 4.5),
            ]
            poly(cyl_hair, hair_p, True)
            poly(cyl_hair, hair_p_hi, False)
            line((c[0] - 8.0, c[1] - 23.8), (c[0] + 5.0, c[1] - 23.8), 1.6, hair_p_hi, False)
            for hx_off in (-4.8, -1.8, 1.2):
                line((c[0] + hx_off, c[1] - 23.0), (c[0] + hx_off * 0.9, c[1] - 4.5), 1.2, hair_p_sh, False)
            # Mecha traseira na nuca
            back_tuft = [
                (c[0] - 6.8, c[1] - 1.0),
                (c[0] - 11.2, c[1] + 3.8),
                (c[0] - 6.2, c[1] + 4.5),
            ]
            poly(back_tuft, hair_p_sh, True)
            poly(back_tuft, hair_p, False)
            # Rosto do Polnareff: sobrancelhas prateadas marcadas, olho azul, nariz e queixo
            pygame.draw.line(surf, (132, 146, 166), T((c[0] + 1.8, c[1] - 1.5)), T((c[0] + 7.4, c[1] - 0.7)), w_(1.7))
            pygame.draw.line(surf, rig["eye"], T((c[0] + 2.8, c[1] + 0.4)), T((c[0] + 6.6, c[1] + 0.4)), w_(1.7))
            pygame.draw.line(surf, (192, 140, 114), T((c[0] + 6.2, c[1] + 1.0)), T((c[0] + 7.3, c[1] + 3.2)), w_(1.2))
            pygame.draw.line(surf, (156, 98, 86), T((c[0] + 3.0, c[1] + 5.0)), T((c[0] + 6.2, c[1] + 4.8)), w_(1.3))
            # Brincos vermelhos de coração partido
            circle((c[0] - 3.2, c[1] + 4.8), 1.6, (216, 42, 62), True)
            circle((c[0] - 3.2, c[1] + 4.8), 1.1, (248, 84, 102), False)
            return
        if rig.get("whitebeard_attire"):
            circle(c, HEADR, skin, True)
            circle(c, HEADR, skin, False)
            hat_top = [
                (c[0] - 8.4, c[1] - 2.6),
                (c[0] - 7.6, c[1] - 8.4),
                (c[0] + 7.6, c[1] - 8.4),
                (c[0] + 8.4, c[1] - 2.6),
            ]
            poly(hat_top, (14, 14, 18), True)
            poly(hat_top, (14, 14, 18), False)
            pygame.draw.line(surf, (24, 18, 26), T((c[0] + 2.2, c[1] - 0.5)), T((c[0] + 6.8, c[1] - 0.1)), max(1, int(round(1.6 * S))))
            mus_clean = [
                (c[0] - 3.0, c[1] + 2.6),
                (c[0] + 1.7, c[1] + 3.0),
                (c[0] + 6.7, c[1] + 4.4),
                (c[0] + 9.3, c[1] + 6.8),
                (c[0] + 5.0, c[1] + 5.6),
                (c[0] + 0.3, c[1] + 4.4),
            ]
            poly(mus_clean, (244, 246, 252), True)
            poly(mus_clean, (250, 252, 255), False)
            return
        if rig.get("piccolo_attire") or rig.get("orange_piccolo_attire"):
            if rig.get("orange_piccolo_attire"):
                c = (c[0], c[1] - 1.8)
            hr_op = HEADR * 1.24 if rig.get("orange_piccolo_attire") else HEADR
            circle(c, hr_op, skin, True)
            circle(c, hr_op, skin, False)
            ear_f = [(c[0] + 6.5, c[1] - 1.0), (c[0] + 13.5, c[1] - 4.5), (c[0] + 7.5, c[1] + 2.5)]
            ear_b = [(c[0] - 6.5, c[1] - 1.0), (c[0] - 13.0, c[1] - 4.0), (c[0] - 7.5, c[1] + 2.5)]
            poly(ear_f, skin, True)
            poly(ear_f, skin, False)
            poly(ear_b, _shade(skin, 0.85), True)
            poly(ear_b, _shade(skin, 0.85), False)
            line((c[0] - 1.5, c[1] - 8.2), (c[0] - 5.5, c[1] - 14.5), 1.6, skin, True)
            line((c[0] - 1.5, c[1] - 8.2), (c[0] - 5.5, c[1] - 14.5), 1.4, skin, False)
            line((c[0] + 2.5, c[1] - 8.2), (c[0] + 7.5, c[1] - 13.5), 1.6, skin, True)
            line((c[0] + 2.5, c[1] - 8.2), (c[0] + 7.5, c[1] - 13.5), 1.4, skin, False)
            pygame.draw.line(surf, (24, 18, 26), T((c[0] + 1.8, c[1] - 1.6)), T((c[0] + 7.4, c[1] - 0.8)), max(1, int(round(1.7 * S))))
            pygame.draw.line(surf, rig["eye"], T((c[0] + 2.8, c[1] + 0.4)), T((c[0] + 6.8, c[1] + 0.4)), max(1, int(round(1.9 * S))))
            pygame.draw.line(surf, (46, 110, 28), T((c[0] + 3.2, c[1] + 5.2)), T((c[0] + 6.6, c[1] + 5.0)), max(1, int(round(1.3 * S))))
            return
        if rig.get("madara_attire"):
            circle(c, HEADR, skin, False)
        else:
            gate_mode = rig.get("rocklee_attire") and pose.get("lee_gate_mode") == "eight"
            if gate_mode:
                hair = [(-10,4),(-13,1),(-15,-5),(-13,-10),(-10,-16),(-7,-23),(-3,-27),(0,-25),(3,-30),(7,-24),(11,-28),(12,-21),(15,-17),(14,-10),(12,-3),(11,2),(8,4),(4,2),(1,-1),(-2,2),(-6,3)]
                hair_col = (28, 28, 34)
            elif rig.get("rocklee_attire"):
                # Mesmo contorno do corte do Guy; rosto e forma dos portões preservados.
                hair = [(-9,4),(-12,-3),(-11,-10),(-7,-14),(-1,-16),(5,-14),(9,-10),(10,-5),(7,-3),(4,-5),(1,-4),(-2,-6),(-5,-4),(-6,3)]
                hair_col = rig["hair"]
            else:
                hair = HAIR.get(rig["hair_style"]) or HAIR["aizen"]
                hair_col = rig["hair"]
            hp = [(c[0] + px, c[1] + py) for px, py in hair]
            poly(hp, hair_col, True)
            circle(c, HEADR, skin, False)
            poly(hp, hair_col, False)
        if rig.get("headband"):
            hb = rig["headband"]
            line((c[0] - 8, c[1] - 3), (c[0] + 8, c[1] - 3), 3.0, hb, True)
            line((c[0] - 8, c[1] - 3), (c[0] + 8, c[1] - 3), 3.0, hb, False)
        if rig.get("whiskers"):
            wc = rig["whiskers"]
            pygame.draw.line(surf, wc, T((c[0] + 2, c[1] + 2.5)), T((c[0] + 4, c[1] + 2.5)), w_(1))
            pygame.draw.line(surf, wc, T((c[0] + 2, c[1] + 4.5)), T((c[0] + 4, c[1] + 4.5)), w_(1))
        is_black_hair = (tuple(rig["hair"]) == (24, 24, 34))
        shade = (14, 14, 20) if is_black_hair else _shade(rig["hair"], 0.76)
        hi_hair = (48, 50, 66) if is_black_hair else sprite_detail.tones(tuple(rig["hair"]))[1]
        if rig["hair_style"] == "base_goku":
            bg_hi = (68, 72, 92)
            bg_sh = (12, 12, 18)
            for dx_m, dy_m, ex_m, ey_m in (
                (-6.5, -4.5, -13.0, -12.0),
                (-1.0, -6.0, -1.5, -22.5),
                (4.5, -5.0, 8.5, -18.5),
                (8.5, -3.5, 14.5, -9.5),
            ):
                pygame.draw.line(surf, bg_sh, T((c[0] + dx_m, c[1] + dy_m)), T((c[0] + ex_m, c[1] + ey_m)), w_(1.7))
                pygame.draw.line(surf, bg_hi, T((c[0] + dx_m + 1.0, c[1] + dy_m)), T((c[0] + ex_m + 1.0, c[1] + ey_m)), w_(1.1))
            # Mechas frontais pretas caindo sobre a testa do Goku Base
            for f_x0, f_y0, f_x1, f_y1 in ((2.0, -6.5, 3.4, -1.8), (5.2, -6.2, 6.2, -2.0)):
                line((c[0] + f_x0, c[1] + f_y0), (c[0] + f_x1, c[1] + f_y1), 2.1, (24, 24, 34), True)
                line((c[0] + f_x0, c[1] + f_y0), (c[0] + f_x1, c[1] + f_y1), 1.8, (28, 28, 40), False)
        elif rig["hair_style"] in ("goku", "vegeta", "broly", "vegetto", "gogeta", "gogeta_ssj4"):
            for dx_m, dy_m, ex_m, ey_m in (
                (-5.0, -5.0, -8.5, -15.5),
                (-0.5, -6.0, -1.0, -21.0),
                (4.0, -5.5, 6.5, -17.5),
            ):
                pygame.draw.line(surf, shade, T((c[0] + dx_m, c[1] + dy_m)), T((c[0] + ex_m, c[1] + ey_m)), w_(1.6))
                pygame.draw.line(surf, hi_hair, T((c[0] + dx_m + 1.0, c[1] + dy_m)), T((c[0] + ex_m + 1.0, c[1] + ey_m)), w_(1.0))
        elif rig.get("rocklee_attire") and pose.get("lee_gate_mode") == "eight":
            for dx_m, dy_m, ex_m, ey_m in ((-6.0,-4.0,-9.5,-16.5),(-1.5,-6.2,-1.5,-23.5),(3.2,-6.0,5.0,-19.0),(7.2,-4.8,10.6,-14.8)):
                pygame.draw.line(surf, (12,12,18), T((c[0] + dx_m, c[1] + dy_m)), T((c[0] + ex_m, c[1] + ey_m)), w_(1.5))
                pygame.draw.line(surf, (56,56,64), T((c[0] + dx_m + 0.8, c[1] + dy_m)), T((c[0] + ex_m + 0.8, c[1] + ey_m)), w_(0.9))
        elif rig.get("rocklee_attire"):
            poly([(c[0]+x,c[1]+y) for x,y in [(-10,-7),(-7,-12),(-2,-14),(4,-12),(7,-10),(3,-11),(-2,-11),(-7,-9)]],(66,65,70),False)
            for lee_i in range(4):
                line((c[0]-7+lee_i*3,c[1]-10),(c[0]-6+lee_i*3,c[1]-8),1,(171,169,160),False)
        elif not rig.get("madara_attire"):
            pygame.draw.line(surf, shade, T((c[0] - 6, c[1] - 6)), T((c[0] - 2, c[1] - 12)), w_(1))
        if rig.get("jotaro_attire"):
            # Rosto detalhado do Jotaro (sombra da aba sobre os olhos, sobrancelha marcada, olho esmeralda, nariz, boca firme e costeletas)
            brow_shadow = [
                (c[0] + 1.0, c[1] - 2.5),
                (c[0] + 8.2, c[1] - 1.6),
                (c[0] + 7.5, c[1] + 0.6),
                (c[0] + 1.5, c[1] + 0.2),
            ]
            poly(brow_shadow, _shade(skin, 0.78), False)
            pygame.draw.line(surf, (22, 22, 30), T((c[0] + 2.0, c[1] - 1.1)), T((c[0] + 7.6, c[1] - 0.5)), w_(1.7))
            pygame.draw.line(surf, rig["eye"], T((c[0] + 3.2, c[1] + 0.5)), T((c[0] + 6.8, c[1] + 0.5)), w_(1.7))
            pygame.draw.line(surf, (192, 138, 104), T((c[0] + 6.4, c[1] + 1.0)), T((c[0] + 7.4, c[1] + 3.3)), w_(1.2))
            pygame.draw.line(surf, (148, 92, 78), T((c[0] + 3.2, c[1] + 5.1)), T((c[0] + 6.5, c[1] + 4.9)), w_(1.3))
            # Costeleta escura e cabelo repicado fundindo-se atrás do boné (conforme imagem 5e9b9d.jpg)
            sideburn_j = [
                (c[0] - 2.5, c[1] - 3.5),
                (c[0] + 0.5, c[1] - 3.5),
                (c[0] + 0.2, c[1] + 3.8),
                (c[0] - 2.2, c[1] + 3.2),
            ]
            poly(sideburn_j, (24, 24, 34), False)
            hair_back_spikes = [
                (c[0] - 7.5, c[1] - 8.5),
                (c[0] - 13.5, c[1] - 7.0),
                (c[0] - 10.5, c[1] - 4.0),
                (c[0] - 14.2, c[1] - 1.5),
                (c[0] - 10.2, c[1] + 1.2),
                (c[0] - 12.5, c[1] + 4.5),
                (c[0] - 7.0, c[1] + 3.5),
            ]
            poly(hair_back_spikes, (24, 24, 34), True)
            poly(hair_back_spikes, (36, 38, 52), False)
            # Boné escolar icônico do Jotaro com copa angular, aba inclinada e dois emblemas dourados (botão + placa)
            cap_body = [
                (c[0] - 9.2, c[1] - 2.6),
                (c[0] - 8.2, c[1] - 10.2),
                (c[0] + 8.0, c[1] - 10.0),
                (c[0] + 9.2, c[1] - 2.8),
            ]
            poly(cap_body, (24, 26, 36), True)
            poly(cap_body, (38, 40, 54), False)
            line((c[0] - 7.5, c[1] - 9.4), (c[0] + 7.2, c[1] - 9.2), 1.3, (56, 60, 78), False)
            # Aba inclinada do boné
            visor_j = [
                (c[0] + 1.5, c[1] - 3.6),
                (c[0] + 13.5, c[1] - 1.2),
                (c[0] + 12.2, c[1] - 0.1),
                (c[0] + 1.2, c[1] - 2.2),
            ]
            poly(visor_j, (18, 20, 28), True)
            poly(visor_j, (32, 34, 46), False)
            # Emblema dourado retangular + botão redondo dourado no boné (imagem 5e9b9d.jpg)
            badge_rect_j = [
                (c[0] + 5.6, c[1] - 7.6),
                (c[0] + 8.2, c[1] - 7.5),
                (c[0] + 8.2, c[1] - 4.4),
                (c[0] + 5.6, c[1] - 4.5),
            ]
            poly(badge_rect_j, (238, 192, 48), True)
            poly(badge_rect_j, (255, 224, 92), False)
            circle((c[0] + 3.2, c[1] - 5.8), 1.7, (242, 198, 56), True)
            circle((c[0] + 3.2, c[1] - 5.8), 1.2, (255, 228, 102), False)
        else:
            # Rosto base mais próximo do anime. Personagens do pacote global
            # recebem sobrancelha, pálpebra inferior, brilho no olho e nariz/boca
            # mais definidos, sem alterar os personagens preservados.
            eye_pts = [(c[0]+2.1,c[1]-.8),(c[0]+7.3,c[1]-.4),(c[0]+6.7,c[1]+1.8),(c[0]+3.3,c[1]+1.8)]
            pygame.draw.polygon(surf, OUT, [T(p) for p in eye_pts])
            pygame.draw.line(surf, (238,236,228), T((c[0]+3.5,c[1]+.4)), T((c[0]+6.6,c[1]+.4)), w_(1))
            pygame.draw.line(surf, rig["eye"], T((c[0]+5.8,c[1]+.3)), T((c[0]+5.8,c[1]+1.4)), w_(1.4))
            pygame.draw.line(surf, _shade(rig["hair"],.60), T((c[0]+2.1,c[1]-2.2)), T((c[0]+7.2,c[1]-1.7)), w_(1))
            pygame.draw.line(surf, _shade(skin,.68), T((c[0]+6.4,c[1]+2.1)), T((c[0]+7.2,c[1]+3.5)), w_(1))
            pygame.draw.line(surf, _shade(skin,.60), T((c[0]+3.5,c[1]+5.0)), T((c[0]+6.2,c[1]+4.8)), w_(1))
            if enhanced:
                brow_c = _shade(rig["hair"], 0.52 if max(rig["hair"]) < 96 else 0.66)
                lower_c = _shade(skin, 0.58)
                nose_c = _shade(skin, 0.54)
                mouth_c = _shade(skin, 0.46)
                blush_c = _shade(skin, 0.82)
                # sobrancelha e contorno superior do olho
                pygame.draw.line(surf, brow_c, T((c[0]+2.5,c[1]-1.7)), T((c[0]+7.0,c[1]-1.3)), w_(1.4))
                pygame.draw.line(surf, OUT, T((c[0]+2.8,c[1]+1.9)), T((c[0]+6.5,c[1]+1.7)), w_(1.0))
                # brilho/pupila
                pygame.draw.line(surf, (252,248,236), T((c[0]+4.1,c[1]+.2)), T((c[0]+5.0,c[1]+.2)), w_(1.0))
                pygame.draw.line(surf, rig["eye"], T((c[0]+5.9,c[1]+.2)), T((c[0]+5.9,c[1]+1.5)), w_(1.6))
                # nariz angulado estilo anime
                pygame.draw.line(surf, nose_c, T((c[0]+6.5,c[1]+1.4)), T((c[0]+7.4,c[1]+3.6)), w_(1.2))
                pygame.draw.line(surf, nose_c, T((c[0]+7.4,c[1]+3.6)), T((c[0]+6.5,c[1]+4.1)), w_(1.0))
                # boca/jawline
                pygame.draw.line(surf, mouth_c, T((c[0]+3.6,c[1]+5.2)), T((c[0]+6.3,c[1]+5.0)), w_(1.2))
                pygame.draw.line(surf, lower_c, T((c[0]+2.4,c[1]+4.9)), T((c[0]+3.4,c[1]+5.5)), w_(0.9))
                # leve sombra na bochecha para tirar o aspecto chapado
                pygame.draw.line(surf, blush_c, T((c[0]+2.9,c[1]+2.8)), T((c[0]+4.2,c[1]+4.1)), w_(0.9))
                # mecha frontal extra para aproximar dos animes
                pygame.draw.line(surf, _shade(rig["hair"], .70), T((c[0]+1.7,c[1]-5.4)), T((c[0]+3.2,c[1]-0.6)), w_(1.3))
        if rig.get("rocklee_attire"):
            brow_c = (12, 12, 16)
            # Sobrancelhas grossas características do Lee.
            pygame.draw.line(surf, brow_c, T((c[0]+1.4,c[1]-2.8)), T((c[0]+7.9,c[1]-2.0)), w_(2.2))
            pygame.draw.line(surf, brow_c, T((c[0]+1.8,c[1]-1.2)), T((c[0]+7.0,c[1]-0.7)), w_(1.2))
            gate_mode = pose.get('lee_gate_mode') == 'eight'
            # Olho em estilo mais normal, próximo aos outros personagens do elenco.
            eye_rect = pygame.Rect(0,0,max(2,w_(4.1 if not gate_mode else 4.5)),max(2,w_(3.15 if not gate_mode else 3.7)))
            eye_rect.center = T((c[0]+4.95,c[1]+0.95))
            pygame.draw.ellipse(surf, OUT, eye_rect)
            inner = eye_rect.inflate(max(-1,-w_(1.2)), max(-1,-w_(1.0)))
            pygame.draw.ellipse(surf, (248, 246, 236) if not gate_mode else (252,252,252), inner)
            if gate_mode:
                glow = max(1, w_(0.9))
                pygame.draw.ellipse(surf, (252, 252, 252), inner.inflate(glow*2, glow*2), max(1, glow))
                pygame.draw.line(surf, (30, 30, 34), T((c[0]+2.95,c[1]-0.15)), T((c[0]+7.0,c[1]-0.15)), w_(0.9))
                pygame.draw.line(surf, (114, 54, 54), T((c[0]+2.9,c[1]+2.1)), T((c[0]+1.8,c[1]+3.5)), w_(0.8))
                pygame.draw.line(surf, (114, 54, 54), T((c[0]+6.6,c[1]+2.1)), T((c[0]+7.7,c[1]+3.5)), w_(0.8))
            else:
                pupil = pygame.Rect(0,0,max(1,w_(1.1)),max(1,w_(1.35)))
                pupil.center = T((c[0]+5.25,c[1]+1.0))
                pygame.draw.ellipse(surf, rig["eye"], pupil)
                hi = pygame.Rect(0,0,max(1,w_(0.55)),max(1,w_(0.55)))
                hi.center = T((c[0]+4.55,c[1]+0.45))
                pygame.draw.ellipse(surf, (255,250,240), hi)
            pygame.draw.line(surf, _shade(skin,.62), T((c[0]+6.3,c[1]+1.8)), T((c[0]+6.8,c[1]+3.0)), w_(1.0))
            pygame.draw.line(surf, _shade(skin,.52), T((c[0]+3.5,c[1]+5.0)), T((c[0]+5.9,c[1]+4.7)), w_(1.1))
        if rig.get("scar"):
            # Cicatriz abaixo do olho
            pygame.draw.line(surf, rig["scar"], T((c[0] + 3, c[1] + 3.5)), T((c[0] + 6, c[1] + 4.0)), w_(1))
        if rig.get("sukuna_attire"):
            dom_f = bool(pose.get("sukuna_dominant") or rig.get("sukuna_dominant"))
            mk_f = (14, 10, 18) if not dom_f else (8, 4, 12)
            # Marcas na testa (ponto central + arcos/linhas laterais)
            pygame.draw.circle(surf, mk_f, T((c[0] + 3.8, c[1] - 5.2)), max(1, int(round(1.0 * S))))
            pygame.draw.line(surf, mk_f, T((c[0] + 1.4, c[1] - 6.6)), T((c[0] + 1.2, c[1] - 3.6)), 1)
            pygame.draw.line(surf, mk_f, T((c[0] + 2.5, c[1] - 6.8)), T((c[0] + 2.5, c[1] - 4.0)), 1)
            pygame.draw.line(surf, mk_f, T((c[0] + 5.2, c[1] - 6.8)), T((c[0] + 5.2, c[1] - 4.0)), 1)
            pygame.draw.line(surf, mk_f, T((c[0] + 6.2, c[1] - 6.6)), T((c[0] + 6.4, c[1] - 3.6)), 1)
            # Marca na ponte do nariz
            pygame.draw.line(surf, mk_f, T((c[0] + 2.8, c[1] + 2.2)), T((c[0] + 6.4, c[1] + 2.4)), 1)
            # Marcas na bochecha e linha da mandibula/queixo
            pygame.draw.line(surf, mk_f, T((c[0] + 7.8, c[1] + 1.8)), T((c[0] + 9.6, c[1] + 4.0)), 1)
            pygame.draw.line(surf, mk_f, T((c[0] + 9.6, c[1] + 4.0)), T((c[0] + 7.2, c[1] + 7.6)), 1)
            pygame.draw.line(surf, mk_f, T((c[0] + 8.4, c[1] + 4.6)), T((c[0] + 8.4, c[1] + 7.4)), 1)
            # Marca vertical na regiao da orelha
            pygame.draw.line(surf, mk_f, T((c[0] - 0.3, c[1] - 1.4)), T((c[0] - 1.5, c[1] + 3.4)), 1)
            pygame.draw.line(surf, mk_f, T((c[0] + 0.9, c[1] - 1.0)), T((c[0] + 0.1, c[1] + 3.0)), 1)
            if dom_f:
                pygame.draw.line(surf, (235, 32, 58), T((c[0] + 3.2, c[1] + 0.5)), T((c[0] + 7.0, c[1] + 0.5)), 1)
        if rig.get("ippo_attire"):
            hip_ip, chest_ip, head_ip = J["hip"], J["chest"], J["head"]
            # Shorts branco largo de boxeador com cintura azul-clara (conforme imagem)
            shorts_poly = [
                (hip_ip[0] - 10.0, hip_ip[1] + 10.5),
                (hip_ip[0] - 8.5, hip_ip[1] - 2.0),
                (hip_ip[0] + 8.5, hip_ip[1] - 2.0),
                (hip_ip[0] + 10.5, hip_ip[1] + 10.5),
            ]
            poly(shorts_poly, (242, 244, 248), True)
            poly(shorts_poly, (242, 244, 248), False)
            pygame.draw.rect(surf, (118, 178, 242), (
                round(T((hip_ip[0] + 3.5, hip_ip[1] + 2.5))[0]),
                round(T((hip_ip[0] + 3.5, hip_ip[1] + 2.5))[1]),
                max(2, int(round(5.0 * S))),
                max(2, int(round(6.5 * S))),
            ))
            # Cintura/faixa azul clara do calcao
            line(_add(hip_ip, (-8.0, -0.5)), _add(hip_ip, (8.0, -0.5)), 4.6, (118, 178, 242), True)
            line(_add(hip_ip, (-8.0, -0.5)), _add(hip_ip, (8.0, -0.5)), 4.6, (118, 178, 242), False)
            # Botas brancas de boxe com detalhes azul-claro e cadarcos
            for leg_key in ("kf", "kb"):
                kp_i = J[leg_key]
                ap_i = J["a" + leg_key[1]]
                tp_i = J["toe" + leg_key[1]]
                cuff_i = (kp_i[0] + (ap_i[0] - kp_i[0]) * 0.58, kp_i[1] + (ap_i[1] - kp_i[1]) * 0.58)
                line(cuff_i, ap_i, 9.0, (244, 246, 250), True)
                line(cuff_i, ap_i, 9.0, (244, 246, 250), False)
                line(ap_i, tp_i, 6.4, (118, 178, 242), True)
                line(ap_i, tp_i, 6.4, (118, 178, 242), False)
                pygame.draw.line(surf, (118, 178, 242), T((cuff_i[0], cuff_i[1] - 1.5)), T((cuff_i[0] + 4.5, cuff_i[1] - 1.5)), max(1, int(round(1.6 * S))))
                pygame.draw.line(surf, (32, 34, 48), T((cuff_i[0] + 2.0, cuff_i[1] + 1.0)), T((ap_i[0] + 2.0, ap_i[1] - 1.0)), max(1, int(round(1.2 * S))))
            # Luvas vermelhas de boxe com brilho branco na ponta (conforme imagem)
            for h_key, r_gl in (("hf", 5.6), ("hb", 4.8)):
                hp_i = J[h_key]
                tp_g = T(hp_i)
                pygame.draw.circle(surf, OUT, tp_g, max(2, int(round((r_gl + 1.8) * S))))
                pygame.draw.circle(surf, (218, 36, 36), tp_g, max(2, int(round((r_gl + 0.4) * S))))
                pygame.draw.circle(surf, (242, 68, 62), (int(tp_g[0] - 1.0 * S), int(tp_g[1] - 1.0 * S)), max(1, int(round(r_gl * 0.65 * S))))
                pygame.draw.circle(surf, (255, 245, 245), (int(tp_g[0] + 1.4 * S), int(tp_g[1] - 1.4 * S)), max(1, int(round(1.7 * S))))
            # Arco de esquiva / pendulo baixo (desviando para tras / baixo / lado)
            if pose.get("ippo_pendulum_arc"):
                head_p = J["head"]
                hip_p = J["hip"]
                arc_p = []
                for k_p in range(-5, 6):
                    ang_p = math.radians(-165 + k_p * 16)
                    px_p = hip_p[0] - 6.0 + math.cos(ang_p) * 20.0
                    py_p = head_p[1] - 4.0 + math.sin(ang_p) * 14.0
                    arc_p.append(T((px_p, py_p)))
                if len(arc_p) >= 2:
                    pygame.draw.lines(surf, (115, 205, 255), False, arc_p, max(2, int(round(2.6 * S))))
                    pygame.draw.lines(surf, (235, 252, 255), False, arc_p, max(1, int(round(1.2 * S))))
            # Trajeto em infinito / zig-zag baixo de pendulos + cruzados do Dempsey Roll
            if pose.get("ippo_punch_trail"):
                hf_t = J["hf"]
                hb_t = J["hb"]
                mode_t = pose["ippo_punch_trail"]
                if mode_t in ("jab", "straight", "cross", "hook"):
                    p_act = hf_t if mode_t in ("jab", "hook") else hb_t
                    pygame.draw.line(surf, (255, 110, 95), T((p_act[0] - 18.0, p_act[1])), T((p_act[0] + 4.0, p_act[1])), max(2, int(round(3.2 * S))))
                    pygame.draw.line(surf, (255, 240, 200), T((p_act[0] - 14.0, p_act[1])), T((p_act[0] + 4.0, p_act[1])), max(1, int(round(1.4 * S))))
                elif mode_t in ("uppercut", "gazelle", "smash"):
                    p_act = hb_t if mode_t in ("uppercut", "gazelle") else hf_t
                    arc_u = []
                    for ku in range(-3, 4):
                        au = math.radians(-20 + ku * 18) if mode_t != "smash" else math.radians(20 + ku * 18)
                        arc_u.append(T((p_act[0] - 6.0 + math.cos(au) * 16.0, p_act[1] + math.sin(au) * 16.0)))
                    if len(arc_u) >= 2:
                        pygame.draw.lines(surf, (255, 125, 80), False, arc_u, max(2, int(round(3.0 * S))))
                        pygame.draw.lines(surf, (255, 245, 210), False, arc_u, max(1, int(round(1.3 * S))))

        if rig.get("itachi_attire"):
            # Rabo de cavalo atrás da nuca
            pony_pts = [
                (c[0] - 8.5, c[1] + 2.0),
                (c[0] - 15.5, c[1] + 6.5),
                (c[0] - 19.0, c[1] + 12.5),
                (c[0] - 13.0, c[1] + 9.5),
                (c[0] - 7.5, c[1] + 5.0),
            ]
            poly(pony_pts, (22, 22, 30), True)
            poly(pony_pts, (22, 22, 30), False)
            # Bandana azul-escura de Konoha + placa metálica riscada na testa
            line((c[0] - 8.2, c[1] - 4.0), (c[0] + 8.2, c[1] - 4.0), 3.2, (34, 42, 68), True)
            line((c[0] - 8.2, c[1] - 4.0), (c[0] + 8.2, c[1] - 4.0), 3.2, (34, 42, 68), False)
            plate_pts = [
                (c[0] - 0.5, c[1] - 5.6),
                (c[0] + 5.8, c[1] - 5.6),
                (c[0] + 5.8, c[1] - 2.4),
                (c[0] - 0.5, c[1] - 2.4),
            ]
            poly(plate_pts, (186, 194, 208), True)
            poly(plate_pts, (186, 194, 208), False)
            pygame.draw.line(surf, (24, 24, 34), T((c[0] + 0.2, c[1] - 4.0)), T((c[0] + 5.2, c[1] - 4.0)), max(1, int(round(1.2 * S))))
            # Mechas da franja emoldurando as laterais do rosto
            line((c[0] - 4.5, c[1] - 6.5), (c[0] - 5.5, c[1] + 12.5), 2.2, (22, 22, 30), True)
            line((c[0] - 4.5, c[1] - 6.5), (c[0] - 5.5, c[1] + 12.5), 1.8, (26, 26, 36), False)
            line((c[0] + 7.2, c[1] - 5.5), (c[0] + 8.2, c[1] + 11.5), 2.0, (22, 22, 30), True)
            line((c[0] + 7.2, c[1] - 5.5), (c[0] + 8.2, c[1] + 11.5), 1.6, (26, 26, 36), False)
            # Linhas de expressão facial abaixo dos olhos
            pygame.draw.line(surf, (158, 110, 86), T((c[0] + 2.5, c[1] + 2.2)), T((c[0] + 1.8, c[1] + 6.2)), max(1, int(round(1.0 * S))))
            pygame.draw.line(surf, (158, 110, 86), T((c[0] + 6.4, c[1] + 2.2)), T((c[0] + 7.0, c[1] + 6.2)), max(1, int(round(1.0 * S))))
            # Olho no padrão dos outros personagens
            pygame.draw.line(surf, rig["eye"], T((c[0] + 3, c[1] + 0.5)), T((c[0] + 7, c[1] + 0.5)), w_(2))

        if rig.get("obito_attire"):
            # cicatrizes no lado visível do rosto e olho de Rinnegan/Sharingan sugerido
            pygame.draw.line(surf, (110, 78, 70), T((c[0] + 1.8, c[1] - 0.4)), T((c[0] + 5.8, c[1] + 2.1)), w_(1.0))
            pygame.draw.line(surf, (110, 78, 70), T((c[0] + 2.0, c[1] + 2.4)), T((c[0] + 5.8, c[1] + 4.6)), w_(1.0))
            pygame.draw.line(surf, (110, 78, 70), T((c[0] + 3.6, c[1] + 5.0)), T((c[0] + 6.2, c[1] + 6.7)), w_(1.0))
            pygame.draw.line(surf, (152, 42, 42), T((c[0] + 3.0, c[1] + 0.4)), T((c[0] + 5.0, c[1] + 0.5)), w_(1.8))
            pygame.draw.line(surf, (110, 102, 172), T((c[0] + 5.1, c[1] + 0.8)), T((c[0] + 7.1, c[1] + 0.9)), w_(1.3))

        if rig.get("final_form_frieza_attire"):
            crest_ff = [(c[0] - 8.5, c[1] - 3.5), (c[0] - 6.5, c[1] - 9.5), (c[0] + 1.5, c[1] - 10.2), (c[0] + 3.5, c[1] - 5.5), (c[0] - 2.5, c[1] - 3.5)]
            poly(crest_ff, (124, 58, 176), True)
            poly(crest_ff, (148, 72, 206), False)
            pygame.draw.line(surf, (235, 38, 52), T((c[0] + 2.6, c[1] + 0.4)), T((c[0] + 6.8, c[1] + 0.6)), w_(2.0))
            pygame.draw.line(surf, (132, 42, 138), T((c[0] + 3.5, c[1] + 6.0)), T((c[0] + 7.2, c[1] + 5.4)), w_(1.4))
        if rig.get("golden_frieza_attire"):
            # Crista roxa no topo/traseira da cabeça + parte dourada até o olho + roxo apenas do nariz pra baixo
            crest_pts = [(c[0] - 8.5, c[1] - 3.5), (c[0] - 6.5, c[1] - 9.5), (c[0] + 1.5, c[1] - 10.2), (c[0] + 3.5, c[1] - 5.5), (c[0] - 2.5, c[1] - 3.5)]
            poly(crest_pts, (124, 58, 176), True)
            poly(crest_pts, (138, 68, 192), False)
            gold_brow_pts = [(c[0] - 8.5, c[1] - 3.5), (c[0] + 2.0, c[1] - 5.5), (c[0] + 8.8, c[1] - 1.5), (c[0] + 8.8, c[1] + 2.2), (c[0] - 8.5, c[1] + 2.2)]
            poly(gold_brow_pts, rig["skin"], True)
            poly(gold_brow_pts, rig["skin"], False)
            jaw_pts = [(c[0] + 1.2, c[1] + 2.2), (c[0] + 8.8, c[1] + 2.2), (c[0] + 8.6, c[1] + 6.8), (c[0] + 4.2, c[1] + 9.2), (c[0] + 0.8, c[1] + 6.8)]
            poly(jaw_pts, (138, 68, 192), True)
            poly(jaw_pts, (148, 76, 204), False)
            circle((c[0] - 7.5, c[1] + 2.2), 2.5, (218, 172, 48), True)
            circle((c[0] - 7.5, c[1] + 2.2), 2.2, (165, 118, 28), False)
            pygame.draw.line(surf, (235, 38, 52), T((c[0] + 2.6, c[1] + 0.4)), T((c[0] + 6.8, c[1] + 0.6)), w_(2.0))
            pygame.draw.line(surf, (78, 24, 54), T((c[0] + 3.5, c[1] + 6.0)), T((c[0] + 7.4, c[1] + 5.4)), w_(1.3))
        if rig.get("vegeta_blue_attire"):
            hip_vb, chest_vb, sh_vb = J["hip"], J["chest"], J["sh"]
            pygame.draw.circle(surf, (24, 26, 36), T((chest_vb[0] + 4.2, chest_vb[1] + 5.8)), max(1, int(round(1.6 * S))))
            pygame.draw.lines(surf, (24, 26, 36), False, [
                T((chest_vb[0] + 1.2, chest_vb[1] + 8.5)),
                T((chest_vb[0] + 3.2, chest_vb[1] + 7.2)),
                T((chest_vb[0] + 5.4, chest_vb[1] + 8.8)),
            ], max(1, int(round(1.8 * S))))
            for leg_k in ("kf", "kb"):
                ap_vb = J["a" + leg_k[1]]
                tp_vb = J["toe" + leg_k[1]]
                toe_tip = _mix(ap_vb, tp_vb, 0.55)
                line(toe_tip, tp_vb, 5.4, (226, 178, 44), True)
                line(toe_tip, tp_vb, 5.4, (226, 178, 44), False)
        if rig.get("ssj1_classic_gi"):
            hip_s1, chest_s1 = J["hip"], J["chest"]
            b_s1 = rig.get("blue_tone", (28, 66, 174))
            b_s1_dk = _shade(b_s1, 0.78)
            o_s1 = rig.get("orange_tone", (242, 114, 24))
            # Faixa azul na cintura (sem pontas penduradas no Gohan Místico)
            line(_add(hip_s1, (-7.8, -0.5)), _add(hip_s1, (7.8, -0.5)), 5.0, b_s1, True)
            line(_add(hip_s1, (-7.8, -0.5)), _add(hip_s1, (7.8, -0.5)), 5.0, b_s1, False)
            if not rig.get("mystic_gohan_attire"):
                line(_add(hip_s1, (-3.2, 0.5)), _add(hip_s1, (-9.2, 11.5)), 3.0, b_s1, True)
                line(_add(hip_s1, (-3.2, 0.5)), _add(hip_s1, (-9.2, 11.5)), 3.0, b_s1, False)
                line(_add(hip_s1, (-1.0, 0.5)), _add(hip_s1, (-4.2, 12.2)), 2.6, b_s1_dk, True)
                line(_add(hip_s1, (-1.0, 0.5)), _add(hip_s1, (-4.2, 12.2)), 2.6, b_s1_dk, False)
            # Dobras/sombras do gi laranja nas pernas + botas azuis com faixa vermelha e amarração no tornozelo
            for lk_s1 in ("kf", "kb"):
                kp_1 = J[lk_s1]
                ap_1 = J["a" + lk_s1[1]]
                tp_1 = J["toe" + lk_s1[1]]
                fold_p = _mix(hip_s1, kp_1, 0.55)
                line(_add(fold_p, (-2.5, -2.0)), _add(fold_p, (2.0, 3.0)), 1.8, _shade(o_s1, 0.76), False)
                line(_mix(kp_1, ap_1, 0.35), tp_1, 2.2, (218, 34, 42), False)
                line((ap_1[0] - 3.2, ap_1[1] - 3.8), (ap_1[0] + 3.2, ap_1[1] - 3.8), 2.4, (238, 224, 152), True)
                line((ap_1[0] - 3.2, ap_1[1] - 3.8), (ap_1[0] + 3.2, ap_1[1] - 3.8), 2.0, (238, 224, 152), False)
        if rig.get("goku_blue_attire"):
            hip_gb, chest_gb, sh_gb = J["hip"], J["chest"], J["sh"]
            # Faixa escura na cintura com pontas caídas
            line(_add(hip_gb, (-7.5, -0.5)), _add(hip_gb, (7.5, -0.5)), 4.6, (22, 30, 52), True)
            line(_add(hip_gb, (-7.5, -0.5)), _add(hip_gb, (7.5, -0.5)), 4.6, (22, 30, 52), False)
            line(_add(hip_gb, (-5.5, 1.5)), _add(hip_gb, (-11.0, 12.0)), 3.0, (22, 30, 52), True)
            line(_add(hip_gb, (-5.5, 1.5)), _add(hip_gb, (-11.0, 12.0)), 3.0, (22, 30, 52), False)
            # Emblema/círculo escuro no peito esquerdo do gi laranja
            circle((chest_gb[0] + 3.6, chest_gb[1] + 6.2), 3.4, (24, 24, 32), True)
            circle((chest_gb[0] + 3.6, chest_gb[1] + 2.8), 1.6, (242, 244, 248), False)
            # Botas azul-escuras com listras vermelhas e amarras douradas
            for leg_k in ("kf", "kb"):
                ap_gb = J["a" + leg_k[1]]
                tp_gb = J["toe" + leg_k[1]]
                line((ap_gb[0] - 2.0, ap_gb[1] - 4.0), (ap_gb[0] + 2.5, ap_gb[1] - 4.0), 2.2, (226, 174, 42), True)
                line(ap_gb, tp_gb, 2.2, (218, 36, 44), False)
        if rig.get("piccolo_attire") or rig.get("orange_piccolo_attire"):
            hip_pc, chest_pc, sh_pc = J["hip"], J["chest"], J["sh"]
            # Faixa azul na cintura bem ajustada sem sobrar para trás
            line(_add(hip_pc, (-7.2, -0.5)), _add(hip_pc, (7.2, -0.5)), 4.6, (48, 165, 225), True)
            line(_add(hip_pc, (-7.2, -0.5)), _add(hip_pc, (7.2, -0.5)), 4.2, (58, 180, 240), False)
            if pose.get("piccolo_stretch_glow"):
                hf_p = J["hf"]
                pygame.draw.circle(surf, (110, 235, 95), T(hf_p), max(2, int(round(6.5 * S))))
                pygame.draw.circle(surf, (235, 255, 225), T(hf_p), max(1, int(round(3.5 * S))))
            if pose.get("piccolo_makankosappo_charge"):
                hf_p = J["hf"]
                tp_mc = T(hf_p)
                pygame.draw.circle(surf, (168, 82, 245), tp_mc, max(2, int(round(8.5 * S))))
                pygame.draw.circle(surf, (248, 220, 80), tp_mc, max(2, int(round(5.5 * S))))
                pygame.draw.circle(surf, (255, 255, 255), tp_mc, max(1, int(round(2.8 * S))))
        if rig.get("aizen_attire"):
            hip_az, chest_az, sh_az = J["hip"], J["chest"], J["sh"]
            # Faixa/eyepatch escuro cobrindo o olho esquerdo, como na referência TYBW.
            band_pts = [
                (c[0] - 7.8, c[1] - 1.8),
                (c[0] + 6.4, c[1] - 2.4),
                (c[0] + 7.0, c[1] + 0.9),
                (c[0] - 7.2, c[1] + 1.2),
            ]
            poly(band_pts, (18, 20, 28), True)
            poly(band_pts, (30, 34, 46), False)
            patch_pts = [
                (c[0] - 5.4, c[1] - 2.0),
                (c[0] + 0.4, c[1] - 2.2),
                (c[0] + 0.2, c[1] + 2.0),
                (c[0] - 5.0, c[1] + 1.9),
            ]
            poly(patch_pts, (12, 14, 20), True)
            poly(patch_pts, (28, 32, 44), False)
            line((c[0] + 1.4, c[1] - 1.2), (c[0] + 6.6, c[1] - 0.8), 1.4, (54, 58, 76), False)
            # Corpo preto justo com linha central branca.
            line((chest_az[0] + 1.8, chest_az[1] - 1.0), (hip_az[0] + 1.8, hip_az[1] + 17.5), 2.2, (224, 232, 244), False)
            line((chest_az[0] + 3.9, chest_az[1] + 0.8), (hip_az[0] + 3.9, hip_az[1] + 15.0), 1.2, (72, 78, 96), False)
            # Ombreira/manto branco ondulado ao redor dos ombros.
            mantle = [
                (chest_az[0] - 11.5, chest_az[1] - 3.2),
                (chest_az[0] - 7.0, chest_az[1] - 8.4),
                (chest_az[0] - 2.0, chest_az[1] - 6.8),
                (chest_az[0] + 3.4, chest_az[1] - 8.2),
                (chest_az[0] + 8.8, chest_az[1] - 4.8),
                (chest_az[0] + 13.0, chest_az[1] - 1.0),
                (chest_az[0] + 10.2, chest_az[1] + 3.8),
                (chest_az[0] + 3.5, chest_az[1] + 2.5),
                (chest_az[0] - 2.5, chest_az[1] + 3.4),
                (chest_az[0] - 10.0, chest_az[1] + 2.0),
            ]
            poly(mantle, (232, 238, 244), True)
            poly(mantle, (248, 250, 252), False)
            for off in (-5.5, -1.0, 3.5, 7.0):
                line((chest_az[0] + off, chest_az[1] - 3.2), (chest_az[0] + off + 1.6, chest_az[1] + 2.2), 1.2, (188, 196, 208), False)
            hf_az = J["hf"]
            sw_a = math.radians(pose.get("sword_angle", -46.0))
            sw_l = float(pose.get("sword_len", 44.0))
            sw_t = (hf_az[0] + math.cos(sw_a) * sw_l, hf_az[1] + math.sin(sw_a) * sw_l)
            line(hf_az, sw_t, 2.4, (224, 234, 248), True)
            line(hf_az, sw_t, 2.0, (236, 244, 255), False)
            line((hf_az[0] - 2.0, hf_az[1]), (hf_az[0] + 2.6, hf_az[1]), 2.0, (214, 190, 86), False)
        if rig.get("whitebeard_attire"):
            hip_wb, chest_wb, sh_wb = J["hip"], J["chest"], J["sh"]
            # Peitoral largo, ombros musculosos e definição abdominal do Barba Branca
            chest_mus = [
                (chest_wb[0] - 10.5, chest_wb[1] + 0.5),
                (chest_wb[0] + 10.5, chest_wb[1] + 0.5),
                (chest_wb[0] + 8.5, chest_wb[1] + 8.0),
                (chest_wb[0] - 8.5, chest_wb[1] + 8.0),
            ]
            poly(chest_mus, rig["torso"], True)
            poly(chest_mus, rig["torso"], False)
            # Músculos bem desenhados no peitoral, abdômen e laterais do tronco
            mus_shade = (142, 92, 64)
            mus_hi = (252, 206, 170)
            # Linha central e arco inferior dos peitorais
            pygame.draw.line(surf, mus_shade, T((chest_wb[0] + 1.5, chest_wb[1] + 1.0)), T((chest_wb[0] + 1.5, chest_wb[1] + 18.0)), max(1, int(round(1.7 * S))))
            pygame.draw.line(surf, mus_shade, T((chest_wb[0] - 8.5, chest_wb[1] + 7.2)), T((chest_wb[0] + 8.5, chest_wb[1] + 7.2)), max(1, int(round(1.6 * S))))
            pygame.draw.line(surf, mus_hi, T((chest_wb[0] - 7.5, chest_wb[1] + 5.8)), T((chest_wb[0] + 7.5, chest_wb[1] + 5.8)), max(1, int(round(1.1 * S))))
            # Gomos abdominais e oblíquos definidos
            for ay_off in (10.2, 13.4, 16.6):
                pygame.draw.line(surf, mus_shade, T((chest_wb[0] - 4.8, chest_wb[1] + ay_off)), T((chest_wb[0] + 6.8, chest_wb[1] + ay_off)), max(1, int(round(1.4 * S))))
                pygame.draw.line(surf, mus_shade, T((chest_wb[0] - 1.6, chest_wb[1] + ay_off - 1.2)), T((chest_wb[0] - 1.6, chest_wb[1] + ay_off + 1.4)), max(1, int(round(1.2 * S))))
                pygame.draw.line(surf, mus_shade, T((chest_wb[0] + 4.4, chest_wb[1] + ay_off - 1.2)), T((chest_wb[0] + 4.4, chest_wb[1] + ay_off + 1.4)), max(1, int(round(1.2 * S))))
            # Definição muscular nos braços (bíceps/antebraço) e pernas
            for arm_k in ("f", "b"):
                ep_m = J["e" + arm_k]
                hp_m = J["h" + arm_k]
                pygame.draw.line(surf, mus_shade, T((ep_m[0] - 2.2, ep_m[1] - 2.0)), T((hp_m[0] - 1.5, hp_m[1] + 1.5)), max(1, int(round(1.4 * S))))
            for leg_k in ("kf", "kb"):
                kp_m = J[leg_k]
                ap_m = J["a" + leg_k[1]]
                pygame.draw.line(surf, mus_shade, T((kp_m[0] + 1.5, kp_m[1] + 2.0)), T((ap_m[0] + 1.5, ap_m[1] - 2.0)), max(1, int(round(1.4 * S))))
            # Cicatrizes no peito do Barba Branca
            pygame.draw.line(surf, (132, 58, 52), T((chest_wb[0] - 2.0, chest_wb[1] + 2.0)), T((chest_wb[0] + 4.5, chest_wb[1] + 5.5)), max(1, int(round(1.5 * S))))
            pygame.draw.line(surf, (132, 58, 52), T((chest_wb[0] + 4.5, chest_wb[1] + 2.0)), T((chest_wb[0] - 1.0, chest_wb[1] + 6.5)), max(1, int(round(1.4 * S))))
            # Fivela do cinto alinhada na cintura sem vazamento
            buckle_wb = [
                (hip_wb[0] + 2.0, hip_wb[1] - 1.6),
                (hip_wb[0] + 6.2, hip_wb[1] - 1.6),
                (hip_wb[0] + 6.0, hip_wb[1] + 1.8),
                (hip_wb[0] + 1.8, hip_wb[1] + 1.8),
            ]
            poly(buckle_wb, (226, 182, 54), True)
            poly(buckle_wb, (246, 206, 72), False)
            # Chapéu/bandana preto ajustado ao topo da cabeça (sem cobrir os olhos ou rosto)
            hat_wb = [
                (c[0] - 8.2, c[1] - 3.0),
                (c[0] - 7.4, c[1] - 8.2),
                (c[0] + 7.4, c[1] - 8.2),
                (c[0] + 8.2, c[1] - 3.0),
            ]
            poly(hat_wb, (14, 14, 18), True)
            poly(hat_wb, (14, 14, 18), False)
            # Olho sério do Barba Branca visível abaixo do chapéu
            pygame.draw.line(surf, (24, 18, 26), T((c[0] + 2.2, c[1] - 0.6)), T((c[0] + 6.8, c[1] - 0.2)), max(1, int(round(1.6 * S))))
            # Bigode branco em arco elegante saindo abaixo do nariz
            mus_pts = [
                (c[0] - 3.0, c[1] + 2.6),
                (c[0] + 1.7, c[1] + 3.0),
                (c[0] + 6.7, c[1] + 4.4),
                (c[0] + 9.3, c[1] + 6.8),
                (c[0] + 5.0, c[1] + 5.6),
                (c[0] + 0.3, c[1] + 4.4),
            ]
            poly(mus_pts, (244, 246, 252), True)
            poly(mus_pts, (250, 252, 255), False)
        if rig.get("saitama_attire"):
            hip_st, chest_st, sh_st, c_st = J["hip"], J["chest"], J["sh"], J["head"]
            # Brilho da careca e olhos inexpressivos / sérios do Saitama
            circle((c_st[0] - 2.5, c_st[1] - 5.2), 2.1, (255, 232, 214), False)
            if pose.get("saitama_serious"):
                pygame.draw.line(surf, (24, 18, 26), T((c_st[0] + 2.4, c_st[1] - 1.4)), T((c_st[0] + 7.4, c_st[1] - 0.6)), w_(1.7))
                pygame.draw.line(surf, (24, 18, 26), T((c_st[0] + 3.2, c_st[1] + 0.6)), T((c_st[0] + 7.0, c_st[1] + 0.6)), w_(1.6))
                pygame.draw.line(surf, (165, 112, 92), T((c_st[0] + 3.4, c_st[1] + 4.8)), T((c_st[0] + 6.6, c_st[1] + 4.8)), w_(1.2))
            else:
                circle((c_st[0] + 4.8, c_st[1] + 0.4), 1.9, (255, 255, 255), True)
                circle((c_st[0] + 4.8, c_st[1] + 0.4), 1.5, (255, 255, 255), False)
                circle((c_st[0] + 5.1, c_st[1] + 0.4), 0.7, (24, 20, 28), False)
                pygame.draw.line(surf, (158, 102, 84), T((c_st[0] + 3.6, c_st[1] + 4.5)), T((c_st[0] + 6.4, c_st[1] + 4.6)), w_(1.1))
            # Zíper branco vertical no peito do traje amarelo
            line((chest_st[0] + 2.2, chest_st[1] - 1.5), (chest_st[0] + 2.2, chest_st[1] + 7.5), 2.4, (242, 244, 248), True)
            line((chest_st[0] + 2.2, chest_st[1] - 1.5), (chest_st[0] + 2.2, chest_st[1] + 7.5), 1.8, (246, 248, 252), False)
            # Cinto preto com fivela redonda dourada
            line(_add(hip_st, (-7.5, -0.5)), _add(hip_st, (7.5, -0.5)), 4.6, (28, 30, 38), True)
            line(_add(hip_st, (-7.5, -0.5)), _add(hip_st, (7.5, -0.5)), 4.6, (28, 30, 38), False)
            circle((hip_st[0] + 2.8, hip_st[1] - 0.5), 3.1, (226, 178, 48), True)
            circle((hip_st[0] + 2.8, hip_st[1] - 0.5), 2.3, (244, 204, 76), False)
        if rig.get("todoroki_attire"):
            red_half_poly = [
                (c[0] - 9.5, c[1] + 2.5),
                (c[0] - 15.0, c[1] - 4.0),
                (c[0] - 11.0, c[1] - 14.0),
                (c[0] - 2.0, c[1] - 17.0),
                (c[0] - 1.5, c[1] + 1.0),
            ]
            poly(red_half_poly, (158, 42, 48), True)
            poly(red_half_poly, (158, 42, 48), False)
            burn_poly = [
                (c[0] + 1.2, c[1] - 2.8),
                (c[0] + 7.6, c[1] - 2.4),
                (c[0] + 7.2, c[1] + 3.6),
                (c[0] + 1.8, c[1] + 3.4),
            ]
            pygame.draw.polygon(surf, (186, 86, 78), [T(p_b) for p_b in burn_poly])
            pygame.draw.line(surf, rig["eye"], T((c[0] + 3.0, c[1] + 0.5)), T((c[0] + 7.0, c[1] + 0.5)), w_(2))

    if rig.get("aizen_attire"):
        hip_ac, chest_ac = J["hip"], J["chest"]
        back_robe = [
            (chest_ac[0] - 6.8, chest_ac[1] - 1.8),
            (chest_ac[0] + 5.8, chest_ac[1] - 1.8),
            (hip_ac[0] + 7.8, hip_ac[1] + 18.5),
            (hip_ac[0] - 10.5, hip_ac[1] + 18.5),
        ]
        poly(back_robe, (18, 22, 34), True)
        poly(back_robe, (32, 38, 54), False)
        line((chest_ac[0] + 1.2, chest_ac[1] - 1.0), (hip_ac[0] + 1.2, hip_ac[1] + 18.0), 1.6, (232, 238, 246), False)
        shawl_pts = [
            (chest_ac[0] - 12.0, chest_ac[1] - 3.0),
            (chest_ac[0] - 8.5, chest_ac[1] - 7.2),
            (chest_ac[0] - 2.0, chest_ac[1] - 6.6),
            (chest_ac[0] + 4.6, chest_ac[1] - 7.8),
            (chest_ac[0] + 11.5, chest_ac[1] - 2.8),
            (chest_ac[0] + 9.6, chest_ac[1] + 3.8),
            (chest_ac[0] + 2.2, chest_ac[1] + 1.8),
            (chest_ac[0] - 3.6, chest_ac[1] + 3.2),
            (chest_ac[0] - 10.2, chest_ac[1] + 1.8),
        ]
        poly(shawl_pts, (226, 232, 240), True)
        poly(shawl_pts, (246, 248, 252), False)
        for sx_f in (-6.0, -2.0, 2.0, 6.0):
            line((chest_ac[0] + sx_f, chest_ac[1] - 2.6), (chest_ac[0] + sx_f + 1.3, chest_ac[1] + 2.8), 1.2, (188, 196, 208), False)
    if rig.get("whitebeard_attire"):
        hip_wc, chest_wc, sh_wc = J["hip"], J["chest"], J["sh"]
        # Capa de almirante/capitão branca com interior vermelho e dragonetes dourados nas costas
        cape_wb = [
            (chest_wc[0] - 7.0, chest_wc[1] - 3.0),
            (chest_wc[0] + 5.0, chest_wc[1] - 3.0),
            (hip_wc[0] - 12.0, hip_wc[1] + 24.0),
            (hip_wc[0] - 32.0, hip_wc[1] + 22.0),
        ]
        poly(cape_wb, (238, 242, 248), True)
        poly(cape_wb, (242, 246, 252), False)
        cape_lin = [
            (chest_wc[0] - 4.0, chest_wc[1] - 1.5),
            (chest_wc[0] + 4.0, chest_wc[1] - 1.5),
            (hip_wc[0] - 10.5, hip_wc[1] + 22.5),
            (hip_wc[0] - 21.0, hip_wc[1] + 21.5),
        ]
        poly(cape_lin, (186, 38, 44), False)
        # Ombreiras brancas e douradas descidas um pouco mais para encaixar nos ombros
        for sh_side in (-1.0, 1.0):
            sh_p = (chest_wc[0] + sh_side * 8.5, chest_wc[1] - 0.5)
            pauldron_pts = [
                (sh_p[0] - 6.2, sh_p[1] - 2.5),
                (sh_p[0] + 6.2, sh_p[1] - 2.5),
                (sh_p[0] + 7.2, sh_p[1] + 3.2),
                (sh_p[0] - 7.2, sh_p[1] + 3.2),
            ]
            poly(pauldron_pts, (242, 246, 252), True)
            poly(pauldron_pts, (246, 250, 255), False)
            line((sh_p[0] - 6.8, sh_p[1] + 2.6), (sh_p[0] + 6.8, sh_p[1] + 2.6), 2.0, (238, 192, 56), False)
        # Dragonetes dourados nos ombros
        for ep_x in (-5.5, 4.5):
            circle((chest_wc[0] + ep_x, chest_wc[1] - 2.0), 4.0, (232, 184, 48), True)
            circle((chest_wc[0] + ep_x, chest_wc[1] - 2.0), 3.2, (246, 206, 68), False)
            for fr_i in range(-2, 3):
                line((chest_wc[0] + ep_x + fr_i * 1.4, chest_wc[1] + 1.0), (chest_wc[0] + ep_x + fr_i * 2.1, chest_wc[1] + 7.5), 1.4, (242, 196, 54), False)
    if rig.get("saitama_attire"):
        hip_cp, chest_cp = J["hip"], J["chest"]
        cape_pts = [
            (chest_cp[0] - 4.0, chest_cp[1] - 3.5),
            (chest_cp[0] + 3.0, chest_cp[1] - 3.5),
            (hip_cp[0] - 6.0, hip_cp[1] + 24.0),
            (hip_cp[0] - 24.0, hip_cp[1] + 22.0),
        ]
        poly(cape_pts, (238, 242, 248), True)
        poly(cape_pts, (238, 242, 248), False)
        # Gola branca e botões escuros nos ombros
        line((chest_cp[0] - 6.5, chest_cp[1] - 3.5), (chest_cp[0] + 6.5, chest_cp[1] - 3.5), 4.0, (244, 246, 250), True)
        line((chest_cp[0] - 6.5, chest_cp[1] - 3.5), (chest_cp[0] + 6.5, chest_cp[1] - 3.5), 3.4, (244, 246, 250), False)
        circle((chest_cp[0] - 3.8, chest_cp[1] - 2.2), 2.1, (36, 40, 52), True)
        circle((chest_cp[0] + 4.4, chest_cp[1] - 2.2), 2.1, (36, 40, 52), True)
    if rig.get("rukia_attire") and pose.get("rukia_bankai_form"):
        # Sprite próprio e completo da Bankai (Hakka no Togame - conforme imagem 338250.jpg)
        hip_bk, chest_bk, head_bk, sh_bk = J["hip"], J["chest"], J["head"], J["sh"]
        # Fitas/laços brancos esvoaçantes grandes atrás
        ribbons_bk = [
            [(chest_bk[0] - 4.0, chest_bk[1] - 2.0), (chest_bk[0] - 22.0, chest_bk[1] - 24.0), (chest_bk[0] - 6.0, chest_bk[1] - 32.0), (chest_bk[0] + 4.0, chest_bk[1] - 6.0)],
            [(chest_bk[0] - 5.0, chest_bk[1] + 2.0), (chest_bk[0] - 26.0, chest_bk[1] - 6.0), (chest_bk[0] - 12.0, chest_bk[1] + 12.0), (chest_bk[0] - 2.0, chest_bk[1] + 6.0)],
            [(hip_bk[0] - 5.0, hip_bk[1] + 4.0), (hip_bk[0] - 18.0, hip_bk[1] + 22.0), (hip_bk[0] - 6.0, hip_bk[1] + 34.0)],
        ]
        for rb in ribbons_bk:
            t_rb = [T(pt) for pt in rb]
            pygame.draw.lines(surf, (158, 206, 242), False, t_rb, max(2, int(round(3.6 * S))))
            pygame.draw.lines(surf, (250, 253, 255), False, t_rb, max(1, int(round(1.8 * S))))

        # Vestido/túnica longa branca de Bankai cobrindo corpo e pernas com cauda suave e detalhes azul-claros
        gown_pts = [
            (chest_bk[0] - 8.5, chest_bk[1] - 3.0),
            (chest_bk[0] + 8.0, chest_bk[1] - 3.0),
            (hip_bk[0] + 11.5, hip_bk[1] + 14.0),
            (hip_bk[0] + 18.0, hip_bk[1] + 34.0),
            (hip_bk[0] - 16.0, hip_bk[1] + 34.0),
            (hip_bk[0] - 11.0, hip_bk[1] + 14.0),
        ]
        poly(gown_pts, (238, 246, 255), True)
        poly(gown_pts, (250, 253, 255), False)
        line((chest_bk[0] + 1.0, chest_bk[1] + 2.0), (hip_bk[0] + 6.0, hip_bk[1] + 32.0), 1.6, (162, 210, 244), False)
        line((chest_bk[0] - 1.5, chest_bk[1] + 3.0), (hip_bk[0] - 4.0, hip_bk[1] + 32.0), 1.4, (162, 210, 244), False)

        # Mangas largas brancas da Bankai nos braços
        for arm_h, sl_dir in ((J["hf"], 1.0), (J["hb"], -1.0)):
            sl_poly = [
                (sh_bk[0] - 3.0, sh_bk[1] - 1.0),
                (sh_bk[0] + 5.0, sh_bk[1] - 1.0),
                (arm_h[0] + sl_dir * 6.5, arm_h[1] + 7.5),
                (arm_h[0] - sl_dir * 5.5, arm_h[1] + 7.5),
            ]
            poly(sl_poly, (240, 248, 255), True)
            poly(sl_poly, (252, 254, 255), False)
            line((arm_h[0] - sl_dir * 5.0, arm_h[1] + 7.0), (arm_h[0] + sl_dir * 6.0, arm_h[1] + 7.0), 1.6, (162, 210, 244), False)

        # Gola alta e ombreiras em camadas brancas com detalhes azul-claros
        for tier_i in range(3):
            y_off = -6.5 + tier_i * 2.6
            wing_l = [(chest_bk[0] - 4.0, chest_bk[1] + y_off), (chest_bk[0] - 14.5, chest_bk[1] + y_off - 3.5), (chest_bk[0] - 11.0, chest_bk[1] + y_off + 1.5)]
            wing_r = [(chest_bk[0] + 4.0, chest_bk[1] + y_off), (chest_bk[0] + 13.5, chest_bk[1] + y_off - 3.2), (chest_bk[0] + 10.5, chest_bk[1] + y_off + 1.5)]
            poly(wing_l, (244, 250, 255), True)
            poly(wing_l, (252, 254, 255), False)
            poly(wing_r, (244, 250, 255), True)
            poly(wing_r, (252, 254, 255), False)

        # Ornamento de gelo no peito
        for ang_st in range(0, 360, 60):
            rad_st = math.radians(ang_st)
            st_pt = (chest_bk[0] + 1.5 + math.cos(rad_st) * 5.2, chest_bk[1] + 4.5 + math.sin(rad_st) * 5.2)
            line((chest_bk[0] + 1.5, chest_bk[1] + 4.5), st_pt, 1.8, (165, 214, 246), True)
            line((chest_bk[0] + 1.5, chest_bk[1] + 4.5), st_pt, 1.2, (252, 254, 255), False)

        # Cabeça + cabelo branco/prateado da Bankai + ornamento lateral de gelo
        circle(head_bk, HEADR, (245, 224, 206), True)
        circle(head_bk, HEADR, (245, 224, 206), False)
        bk_hair_poly = [
            (head_bk[0] - 11.0, head_bk[1] + 4.5),
            (head_bk[0] - 10.5, head_bk[1] - 4.0),
            (head_bk[0] - 7.0, head_bk[1] - 11.0),
            (head_bk[0] + 1.5, head_bk[1] - 12.0),
            (head_bk[0] + 8.0, head_bk[1] - 8.5),
            (head_bk[0] + 9.0, head_bk[1] - 1.0),
            (head_bk[0] + 5.2, head_bk[1] + 2.8),
            (head_bk[0] + 2.0, head_bk[1] - 1.5),
            (head_bk[0] - 3.5, head_bk[1] - 1.5),
        ]
        poly(bk_hair_poly, (238, 246, 255), True)
        poly(bk_hair_poly, (168, 214, 246), False)
        line((head_bk[0] + 3.2, head_bk[1] - 5.5), (head_bk[0] + 4.8, head_bk[1] + 2.8), 1.6, (165, 212, 245), False)
        for ang_hd in range(0, 360, 60):
            rad_hd = math.radians(ang_hd)
            hd_pt = (head_bk[0] - 6.8 + math.cos(rad_hd) * 5.5, head_bk[1] - 4.5 + math.sin(rad_hd) * 5.5)
            line((head_bk[0] - 6.8, head_bk[1] - 4.5), hd_pt, 1.8, (165, 214, 246), True)
            line((head_bk[0] - 6.8, head_bk[1] - 4.5), hd_pt, 1.2, (252, 254, 255), False)
        pygame.draw.line(surf, (136, 98, 214), T((head_bk[0] + 3.2, head_bk[1] + 0.5)), T((head_bk[0] + 6.2, head_bk[1] + 0.5)), max(1, int(round(1.8 * S))))
    else:
        if rig.get('god_duo')=='bills' and rig.get('god_variant','bills') in ('bills','champa','quitela','rumoosh','liquiir'):
            h=J['hip']; tail=[(h[0]-3,h[1]+1),(h[0]-17,h[1]+10),(h[0]-27,h[1]+22),(h[0]-32,h[1]+30),(h[0]-39,h[1]+31),(h[0]-42,h[1]+25),(h[0]-39,h[1]+20)]
            if rig.get('god_variant')!='liquiir':
                for a,b in zip(tail,tail[1:]):line(a,b,3.6,skin,True)
                for a,b in zip(tail,tail[1:]):line(a,b,2.8,skin,False)
            if rig.get('god_variant')=='liquiir':
                for j in (-1,0,1):
                    q=[(h[0]-3,h[1]+1),(h[0]-16,h[1]+5+j*9),(h[0]-30,h[1]+4+j*17),(h[0]-43,h[1]-4+j*22),(h[0]-54,h[1]-9+j*23)]
                    for a,b in zip(q,q[1:]):line(a,b,12,skin,True);line(a,b,10,skin,False)
                    line(q[-2],q[-1],9,(245,240,219),False)
        if rig.get("madara_attire"):
            if rig.get("tobirama_attire"):
                from renders.tobirama_render import draw_hair
            elif rig.get("hashirama_hair"):
                from renders.hashirama_render import draw_hair
            else:
                from renders.madara_render import draw_hair
            draw_hair(surf,pose,S,T,J["head"],False)
        if rig.get("luffy_costume") in ("onigashima", "wano", "pts_sabaody", "pts_sabaody_gear2", "pts_marineford", "pts_marineford_gear2"):
            from renders.luffy_classic_sprite import draw_part
            draw_part(surf,T,S,J,pose,"backdrop",costume=rig["luffy_costume"])
        if not rig.get("luffy_gear4_attire"):
            arm("b", True)
        leg("b", True)
        torso()
        leg("f", False)
        if rig.get("madara_attire"):
            hip,ch,td=J["hip"],J["chest"],J["tdir"]
            nx,ny=-td[1],td[0]
            def at(t,w): return (hip[0]+td[0]*t+nx*w,hip[1]+td[1]*t+ny*w)
            def plate(points,col):
                poly(points,col,True);poly(points,col,False)
            red=(142,55,48); hi=(180,79,66); dark=(99,34,34); edge=(73,31,32)
            tobi=rig.get("tobirama_attire")
            if tobi: red,hi,dark,edge=(38,78,111),(77,132,171),(25,48,73),(19,34,52)
            # The coat tails follow the hips and thighs during kicks and crouches.
            for key,sign in (("b",-1),("f",1)):
                knee=J["k"+key]; hj=J["hj"+key]
                end=_mix(hj,knee,.94)
                tip=(end[0]+sign*6-2,end[1]+3)
                tail=[at(1,sign*6.5),at(-2,sign*9),tip,(end[0]-sign*2,end[1]+2)]
                plate(tail,(44,46,49))
                line(at(-3,sign*7),tip,1.1,(75,74,73),False)
            # Tall collar and curved shoulder guards, then overlapping chest lamellae.
            plate([at(24,-7),at(33,-8),at(31,6),at(24,8)],dark)
            line(at(31,-7),at(30,5),1.5,hi,False)
            for sign in (-1,1):
                plate([at(25,sign*5),at(23,sign*13),at(15,sign*13),at(17,sign*7)],red)
                line(at(23,sign*7),at(21,sign*12),1.4,hi,False)
            plate([at(23,-7.6),at(24,7.5),at(17,9),at(11,7),at(11,-8)],red)
            line(at(22,-6),at(23,5.5),1.5,hi,False)
            for t in (13,8,3):
                plate([at(t+3,-8),at(t+3,8),at(t-2,8.8),at(t-2,-8.7)],red)
                line(at(t+2,-7),at(t+2,7),1.2,hi,False)
                line(at(t-1,-7),at(t-1,7),1.0,edge,False)
                for side in (-5,5):line(at(t+2,side),at(t-1,side),.9,(104,157,188) if tobi else (199,122,89),False)
            # Separate hanging hip plates: not a belt of bright horizontal bars.
            for sign,key in ((-1,"b"),(1,"f")):
                k=J["k"+key]; h=J["hj"+key]
                def skirt(t,w):
                    q=_mix(h,k,t);return (q[0]+nx*(sign*4+w),q[1]+ny*(sign*4+w))
                for f in (.06,.32,.58):
                    plate([skirt(f,-4.6),skirt(f,4.6),skirt(f+.32,4.9),skirt(f+.32,-4.9)],red if sign==1 else dark)
                    line(skirt(f+.07,-3.8),skirt(f+.07,3.8),1.0,hi if sign==1 else red,False)
                    line(skirt(f+.12,0),skirt(f+.27,0),.8,(92,141,177) if tobi else (189,112,88),False)
            if tobi:
                from renders.tobirama_render import draw_collar
                draw_collar(surf,J,T,S)
        if rig.get("gojo_shinjuku"):
            hip=J['hip'];td=J['tdir'];perp=(-td[1],td[0])
            at=lambda t,w:(hip[0]+td[0]*t+perp[0]*w,hip[1]+td[1]*t+perp[1]*w)
            sash=[at(2,-8),at(2,8),at(-3,8),at(-3,-8)]
            poly(sash,(225,228,236),True);poly(sash,(225,228,236),False)
            line(at(0,-7),at(0,7),2.4,(27,28,38),False)
            tails=[at(0,-1),at(-2,-5),at(-9,-7),at(-7,-2),at(-2,1),at(-8,4),at(-9,1),at(-2,-1)]
            poly(tails,(23,24,33),True);poly(tails,(23,24,33),False)
        if rig.get("itachi_attire"):
            from renders.akatsuki_cloak import coat
            coat(J,pose,cloak_poly,line,open_chest=rig.get("hidan_attire",False),skin=skin)
        # Sasuke criança: a cabeça e as mechas são desenhadas após a gola.
        if not rig.get("sasuke_kid_attire"):
            head()
        if rig.get("adam_attire"):
            chest_a = J["chest"]
            hip_a = J["hip"]
            sh_a = J["sh"]
            sternum = _mix(chest_a, hip_a, 0.34)
            lower_abs = _mix(chest_a, hip_a, 0.68)
            tone_shadow = _shade(skin, 0.74)
            tone_mid = _shade(skin, 0.84)
            pec_l = (chest_a[0] - 7.0, chest_a[1] - 1.4)
            pec_c = (chest_a[0] - 0.6, chest_a[1] + 2.2)
            pec_r = (chest_a[0] + 6.4, chest_a[1] - 0.8)
            line(pec_l, pec_c, 1.2, tone_mid, False)
            line(pec_c, pec_r, 1.2, tone_mid, False)
            line((sternum[0], chest_a[1] + 0.8), (sternum[0], lower_abs[1] + 1.0), 1.2, tone_shadow, False)
            line((sternum[0] - 4.4, sternum[1] + 2.0), (sternum[0] - 0.8, sternum[1] + 1.0), 1.0, tone_mid, False)
            line((sternum[0] + 0.8, sternum[1] + 1.0), (sternum[0] + 4.1, sternum[1] + 1.9), 1.0, tone_mid, False)
            line((sternum[0] - 4.8, lower_abs[1] - 0.5), (sternum[0] - 0.8, lower_abs[1] - 1.1), 1.0, tone_mid, False)
            line((sternum[0] + 0.8, lower_abs[1] - 1.1), (sternum[0] + 4.5, lower_abs[1] - 0.2), 1.0, tone_mid, False)
            line((sh_a[0] - 8.8, sh_a[1] + 5.2), (sh_a[0] - 5.0, sh_a[1] + 7.4), 1.0, tone_mid, False)
            line((sh_a[0] + 6.2, sh_a[1] + 4.6), (sh_a[0] + 9.8, sh_a[1] + 6.6), 1.0, tone_mid, False)
            leaf_col = (88, 162, 84)
            leaf_hi = (126, 196, 104)
            leaf_sh = (54, 108, 56)
            # Sobe a folha para a cintura e encurta o comprimento para não cair na coxa/joelho.
            leaf_top = (hip_a[0] + 1.6, hip_a[1] - 7.8)
            leaf_left = (hip_a[0] - 8.4, hip_a[1] - 2.6)
            leaf_right = (hip_a[0] + 8.4, hip_a[1] - 2.8)
            leaf_tip = (hip_a[0] + 1.8, hip_a[1] + 9.8)
            leaf_mid_l = (hip_a[0] - 4.8, hip_a[1] + 2.8)
            leaf_mid_r = (hip_a[0] + 5.4, hip_a[1] + 2.4)
            poly([leaf_top, leaf_left, leaf_mid_l, leaf_tip, leaf_mid_r, leaf_right], leaf_col, True)
            poly([leaf_top, leaf_left, leaf_mid_l, leaf_tip, leaf_mid_r, leaf_right], leaf_sh, False)
            line((leaf_top[0], leaf_top[1] + 1.0), (leaf_tip[0], leaf_tip[1] - 1.2), 1.0, leaf_hi, False)
            line((leaf_top[0] - 1.0, leaf_top[1] + 4.0), (leaf_left[0] + 3.0, leaf_left[1] + 1.2), 1.0, leaf_hi, False)
            line((leaf_top[0] + 0.8, leaf_top[1] + 3.8), (leaf_right[0] - 2.6, leaf_right[1] + 1.0), 1.0, leaf_hi, False)
        if rig.get("madara_attire"):
            draw_hair(surf,pose,S,T,J["head"],True)
        if enhanced:
            chest_en, hip_en = J["chest"], J["hip"]
            # acabamento global: gola, dobras do tronco e detalhes de roupa
            # mais próximos do anime, sem mexer no Luffy Gear 5/Aizen/Bills/Whis.
            if not (rig.get("baki_attire") or rig.get("whitebeard_attire") or rig.get("adam_attire") or rig.get("god_duo") or rig.get("aizen_attire") or rig.get("aizen_final_sprite") or rig.get("gear5_sprite") or rig.get("madara_attire") or rig.get("gojo_shinjuku")):
                neck_shadow = _shade(rig.get("torso", rig.get("under", skin)), 0.70)
                fold_shadow = _shade(rig.get("torso", rig.get("under", skin)), 0.62)
                fold_light = sprite_detail.tones(tuple(rig.get("torso", rig.get("under", skin))))[1]
                line((chest_en[0]-4.8, chest_en[1]-2.2), (chest_en[0]+4.4, chest_en[1]-2.2), 1.6, neck_shadow, False)
                line((chest_en[0]-2.5, chest_en[1]+3.8), (hip_en[0]-1.0, hip_en[1]+4.0), 1.2, fold_shadow, False)
                line((chest_en[0]+4.0, chest_en[1]+3.0), (hip_en[0]+5.0, hip_en[1]+5.4), 1.1, fold_shadow, False)
                line((hip_en[0]-7.5, hip_en[1]-0.4), (hip_en[0]+7.2, hip_en[1]-0.4), 1.5, fold_light, False)
            # mãos e pés um pouco mais definidos em personagens sem renderizador especial
            for hk in ("hf", "hb"):
                hand_p = J[hk]
                circle(hand_p, pose.get("fist_" + hk[1], 1.15), _shade(rig.get("glove") or skin, 1.05), False)
            for tk in ("toef", "toeb"):
                toe_p = J[tk]
                line((toe_p[0]-1.4, toe_p[1]), (toe_p[0]+1.6, toe_p[1]), 1.0, _shade(rig.get("boot", rig.get("leg_lo", skin)), 0.56), False)
    if rig.get("bijuu_cloak"):
        # Detalhes escuros/sombreados característicos do manto de chakra da Kurama (segunda foto)
        torso_p = T(J["chest"])
        hip_p = T(J["hip"])
        pygame.draw.line(surf, (24, 18, 32), torso_p, hip_p, w_(4))
        pygame.draw.circle(surf, (24, 18, 32), (int(hip_p[0]), int(hip_p[1] - w_(4))), w_(4), w_(1.5))
        pygame.draw.circle(surf, (24, 18, 32), (int(hip_p[0]), int(hip_p[1] - w_(4))), max(1, w_(1.5)))

    def draw_sword(origin_pt, angle_deg, blade_len=45.0, blade_col=(228, 238, 252), guard_col=(224, 182, 58), glow_col=None):
        sc=float(pose.get("sword_scale",1.0)); r=math.radians(angle_deg); dx,dy=math.cos(r),math.sin(r)
        def pt(x,y):return (origin_pt[0]+dx*x-dy*y,origin_pt[1]+dy*x+dx*y)
        def patch(points,col,edge=True):
            q=[T(pt(x,y)) for x,y in points];pygame.draw.polygon(surf,col,q)
            if edge:pygame.draw.lines(surf,(32,22,29),True,q,max(1,round(S)))
        n=blade_len*sc
        if glow_col:pygame.draw.line(surf,glow_col,T(pt(5,0)),T(pt(n,-2)),max(1,round(5*S)))
        variant = 0 if blade_col[0]==236 else 1 if blade_col[0]==240 else 2
        grip,wrap,steel,edge = [((239,235,220),(50,48,54),(130,145,160),(242,247,250)),((36,30,43),(225,218,205),(45,46,56),(186,196,208)),((102,49,148),(174,123,208),(71,90,111),(130,224,235))][variant]
        patch([(-8,-1.7),(4,-1.7),(4,1.7),(-8,1.7)],grip)
        for x in (-5,-2,1):patch([(x,-1.4),(x+1.2,0),(x,1.4),(x-1.2,0)],wrap,False)
        patch([(-9,-1.8),(-7,-1.8),(-7,1.8),(-9,1.8)],(190,143,56))
        patch([(3,-3.4),(4.5,-3.8),(6,-2.6),(6,2.6),(4.5,3.8),(3,3.4)],(175,125,46))
        patch([(4,-2.7),(5,-2.4),(5,2.4),(4,2.7)],(244,205,109),False)
        patch([(6,-1.8),(n*.52,-2.0),(n*.82,-3.0),(n,-4.5),(n-2,-1.5),(n*.82,-.1),(n*.52,1.2),(6,1.6)],steel)
        patch([(6,.2),(n*.52,-.1),(n*.82,-1.3),(n,-4.5),(n-2,-1.5),(n*.82,-.1),(n*.52,1.2),(6,1.3)],edge,False)
        if variant==1:
            for i in range(7,int(n)-4,4):
                y=-.4-2*(i/n)**2
                pygame.draw.line(surf,(155,48,52),T(pt(i,y)),T(pt(i+2,y-.6)),max(1,round(S*.65)))

    if rig.get("zoro_coat") and not rig.get("zoro_new_sprite"):
        h, c = J['hip'], J['chest']
        def zp(pts,col):
            pygame.draw.polygon(surf,col,[T((h[0]+x,h[1]+y)) for x,y in pts])
        # Long green robe, open chest and layered red sash.
        zp([(-10,-17),(-12,4),(-18,25),(-8,28),(0,15),(8,27),(14,23),(10,2),(8,-17)],(25,62,44))
        zp([(-8,-13),(-9,5),(-14,23),(-8,25),(-3,10),(-3,-13)],(55,116,73))
        zp([(3,4),(7,7),(11,23),(7,20)],(77,139,83))
        cp=[(c[0]-4,c[1]-5),(c[0]+7,c[1]-3),(h[0]+4,h[1]-5),(h[0]-2,h[1]-5)]
        pygame.draw.polygon(surf,(230,177,132),[T(p) for p in cp])
        line((c[0]-3,c[1]-3),(h[0]-4,h[1]-5),2,(104,157,89),False)
        line((h[0]-10,h[1]-3),(h[0]+10,h[1]-3),7,(83,25,39),True)
        line((h[0]-10,h[1]-3),(h[0]+10,h[1]-3),6,(157,42,58),False)
        line((h[0]-9,h[1]-5),(h[0]+8,h[1]-4),1,(210,77,76),False)
        line((h[0]-8,h[1]-1),(h[0]+7,h[1]),1,(101,28,44),False)
        eb=J['eb'];line(_add(eb,(-3,-2)),_add(eb,(3,2)),3,(25,31,35),False)

    if rig.get("three_swords"):
        sg = pose.get("sword_glow")
        af_ang = pose.get("sword_angle_f", -36.0)
        ab_ang = pose.get("sword_angle_b", -48.0)
        am_ang = pose.get("sword_angle_m", -6.0)
        mouth_pt = (J["head"][0] + 5.0, J["head"][1] + 4.0)
        draw_sword(mouth_pt, am_ang, blade_len=36.0, blade_col=(236, 244, 255), glow_col=sg)
        draw_sword(J["hb"], ab_ang, blade_len=39.0, blade_col=(240, 246, 255), glow_col=sg)
        draw_sword(J["hf"], af_ang, blade_len=40.0, blade_col=(225, 218, 244), glow_col=sg)

    if pose.get("sword_slash_arc"):
        arc_col = pose["sword_slash_arc"]
        hc = J["hf"]
        r_arc = min(38.0, float(pose.get("slash_radius", 28.0)))
        slash_dir = float(pose.get("slash_dir_deg", -18.0))
        pts_arc = []
        for k_s in range(-3, 4):
            ang_s = math.radians(slash_dir + k_s * 14.0)
            px_s = hc[0] + 6.0 + math.cos(ang_s) * r_arc
            py_s = hc[1] - 2.0 + math.sin(ang_s) * r_arc
            pts_arc.append(T((px_s, py_s)))
        if len(pts_arc) >= 2:
            pygame.draw.lines(surf, arc_col, False, pts_arc, max(2, int(round(3.5 * S))))

    if rig.get("zoro_scar") and not rig.get("zoro_new_sprite"):
        c=J['chest']; h=J['head']
        line((c[0]-1,c[1]+1),(c[0]+4,c[1]+10),1,(157,86,65),False)
        # Short textured green hair and three gold earrings.
        for x,y in [(-7,-7),(-4,-10),(-1,-9),(2,-10),(5,-8),(7,-5)]:
            line((h[0]+x,h[1]+y),(h[0]+x-1,h[1]+y+3),1,(35,112,62),False)
        for i in range(3):
            line((h[0]-6+i*2,h[1]+4),(h[0]-6+i*2,h[1]+8),1,(230,185,65),False)
        line((h[0]+5,h[1]-3),(h[0]+6,h[1]+2),1,(145,76,60),False)

    if rig.get("sasuke_kid_attire"):
        hip_sk, chest_sk = J["hip"], J["chest"]
        # Gola alta azul-escura característica da camisa do Sasuke criança
        collar_sk = [
            (chest_sk[0] - 6.0, chest_sk[1] + 2.0),
            (chest_sk[0] - 7.5, chest_sk[1] - 6.5),
            (chest_sk[0] + 6.2, chest_sk[1] - 5.8),
            (chest_sk[0] + 7.2, chest_sk[1] + 2.0),
        ]
        poly(collar_sk, (24, 54, 118), True)
        poly(collar_sk, (16, 36, 84), False)
        # Borda cinza-clara interna da gola e mangas
        line((chest_sk[0] - 5.2, chest_sk[1] - 5.6), (chest_sk[0] + 5.4, chest_sk[1] - 5.0), 1.5, (222, 226, 236), False)
        # A franja e as mechas caem sobre a gola, sem serem encobertas.
        head()
        # Bermuda branca/cinza-clara com barra dobrada + porta-kunai preto na coxa
        shorts_sk = [
            (hip_sk[0] - 8.2, hip_sk[1] + 8.5),
            (hip_sk[0] - 6.8, hip_sk[1] - 1.5),
            (hip_sk[0] + 6.8, hip_sk[1] - 1.5),
            (hip_sk[0] + 8.2, hip_sk[1] + 8.5),
        ]
        poly(shorts_sk, (226, 230, 238), True)
        poly(shorts_sk, (165, 172, 186), False)
        # Cinto azul escuro da cintura
        line(_add(hip_sk, (-6.8, -0.5)), _add(hip_sk, (6.8, -0.5)), 2.8, (20, 44, 98), True)
        # Porta-kunai na coxa direita com duas faixas pretas
        kf_sk = J["kf"]
        holster_c = ((hip_sk[0] + kf_sk[0]) * 0.5 + 1.5, (hip_sk[1] + kf_sk[1]) * 0.5)
        line((holster_c[0] - 4.2, holster_c[1] - 1.2), (holster_c[0] + 3.2, holster_c[1] - 1.2), 1.5, (24, 26, 34), False)
        line((holster_c[0] - 4.2, holster_c[1] + 1.6), (holster_c[0] + 3.2, holster_c[1] + 1.6), 1.5, (24, 26, 34), False)
        poly([
            (holster_c[0] + 1.0, holster_c[1] - 3.6),
            (holster_c[0] + 4.4, holster_c[1] - 3.6),
            (holster_c[0] + 4.4, holster_c[1] + 4.4),
            (holster_c[0] + 1.0, holster_c[1] + 4.4),
        ], (26, 28, 36), True)
        # Faixas azuis no topo das ataduras das canelas
        for k_key, a_key in (("kf", "af"), ("kb", "ab")):
            kp_s, ap_s = J[k_key], J[a_key]
            top_wrap = (kp_s[0] + (ap_s[0] - kp_s[0]) * 0.22, kp_s[1] + (ap_s[1] - kp_s[1]) * 0.22)
            line((top_wrap[0] - 3.2, top_wrap[1]), (top_wrap[0] + 3.2, top_wrap[1]), 2.6, (24, 56, 122), False)
        # Kunai na mão durante os golpes com lâmina
        if "kunai_angle" in pose:
            hf_sk = J["hf"]
            ka_rad = math.radians(float(pose.get("kunai_angle", 15.0)))
            kl_val = float(pose.get("kunai_len", 24.0))
            k_handle = (hf_sk[0] - math.cos(ka_rad) * 5.0, hf_sk[1] - math.sin(ka_rad) * 5.0)
            k_tip = (hf_sk[0] + math.cos(ka_rad) * kl_val, hf_sk[1] + math.sin(ka_rad) * kl_val)
            k_mid = (hf_sk[0] + math.cos(ka_rad) * (kl_val * 0.42), hf_sk[1] + math.sin(ka_rad) * (kl_val * 0.42))
            perp_kx = -math.sin(ka_rad) * 3.0
            perp_ky = math.cos(ka_rad) * 3.0
            line(k_handle, hf_sk, 2.2, (36, 38, 46), True)
            circle(k_handle, 2.2, (165, 174, 190), False)
            blade_k = [
                hf_sk,
                (k_mid[0] + perp_kx, k_mid[1] + perp_ky),
                k_tip,
                (k_mid[0] - perp_kx, k_mid[1] - perp_ky),
            ]
            poly(blade_k, (236, 242, 252), True)
            poly(blade_k, (130, 144, 168), False)
        # Selos de mão no Katon
        if pose.get("hand_seals"):
            hf_sl = J["hf"]
            circle((hf_sl[0] + 2.0, hf_sl[1] - 1.0), 3.6, (255, 196, 86), False)

    if rig.get("megumi_attire"):
        hip_m, chest_m = J["hip"], J["chest"]
        collar_m = [
            (chest_m[0] - 6.2, chest_m[1] + 2.0),
            (chest_m[0] - 7.5, chest_m[1] - 6.5),
            (chest_m[0] + 6.2, chest_m[1] - 6.0),
            (chest_m[0] + 7.2, chest_m[1] + 2.0),
        ]
        poly(collar_m, (28, 32, 48), True)
        poly(collar_m, (14, 16, 26), False)
        circle((chest_m[0] + 4.5, chest_m[1] - 3.0), 1.5, (218, 178, 52), True)
        circle((chest_m[0] + 3.5, chest_m[1] + 3.5), 1.5, (218, 178, 52), True)
        if pose.get("megumi_shadow_hand"):
            hf_m = J["hf"]
            tp_m = T(hf_m)
            pygame.draw.circle(surf, (18, 20, 34), tp_m, max(4, int(round(9.5 * S))))
            pygame.draw.circle(surf, (58, 82, 158), tp_m, max(2, int(round(6.0 * S))), max(1, int(round(2.0 * S))))
    if rig.get("sasuke_attire"):
        hip_s, chest_s = J["hip"], J["chest"]
        # Gola alta cinza clara característica da camisa do Sasuke na imagem
        collar_pts = [
            (chest_s[0] - 6, chest_s[1] + 2),
            (chest_s[0] - 8, chest_s[1] - 7),
            (chest_s[0] + 6, chest_s[1] - 6),
            (chest_s[0] + 7, chest_s[1] + 2),
        ]
        poly(collar_pts, (176, 174, 192), True)
        poly(collar_pts, (176, 174, 192), False)
        # Saia/túnica curta roxo-azulada na cintura + faixa/corda lilás
        skirt_pts = [
            (hip_s[0] - 9, hip_s[1] + 8),
            (hip_s[0] - 7, hip_s[1] - 2),
            (hip_s[0] + 7, hip_s[1] - 2),
            (hip_s[0] + 9, hip_s[1] + 8),
        ]
        poly(skirt_pts, (86, 82, 134), True)
        poly(skirt_pts, (86, 82, 134), False)
        line(_add(hip_s, (-7, 0)), _add(hip_s, (7, 0)), 5.0, (132, 106, 168), True)
        line(_add(hip_s, (-7, 0)), _add(hip_s, (7, 0)), 5.0, (132, 106, 168), False)
        # Espada Kusanagi apontada para cima por padrão (e animada nos cortes)
        if not pose.get("ninja_sheathed"):
            hf_p = J["hf"]
            sw_ang = math.radians(pose.get("sword_angle", -78.0))
            sw_len = float(pose.get("sword_len", 42.0))
            sw_tip = (hf_p[0] + math.cos(sw_ang) * sw_len, hf_p[1] + math.sin(sw_ang) * sw_len)
            if pose.get("sword_glow"):
                pygame.draw.line(surf, pose["sword_glow"], T(hf_p), T(sw_tip), max(2, int(round(6.5 * S))))
            line(hf_p, sw_tip, 3.0, (232, 240, 252), True)
            line(hf_p, sw_tip, 3.0, (232, 240, 252), False)
            if pose.get("sword_slash_arc"):
                arc_c = pose["sword_slash_arc"]
                r_a = min(38.0, float(pose.get("slash_radius", 26.0)))
                s_dir = float(pose.get("slash_dir_deg", 10.0))
                pts_a = []
                for k_a in range(-3, 4):
                    ang_a = math.radians(s_dir + k_a * 14.0)
                    pts_a.append(T((hf_p[0] + 4.0 + math.cos(ang_a) * r_a, hf_p[1] - 2.0 + math.sin(ang_a) * r_a)))
                if len(pts_a) >= 2:
                    pygame.draw.lines(surf, arc_c, False, pts_a, max(2, int(round(3.5 * S))))
        # Bainha na cintura
        sc_p = _add(hip_s, (-3, 2))
        line(sc_p, _add(sc_p, (-16, 14)), 3.2, (34, 34, 46), True)
        line(sc_p, _add(sc_p, (-16, 14)), 3.2, (34, 34, 46), False)


    if pose.get("susanoo_aura"):
        hip_su, head_su = J["hip"], J["head"]
        # Susanoo apenas com as costelas em anéis/arcos roxo-lilás envolvendo o Sasuke (conforme imagem)
        rib_levels = [
            (head_su[1] - 16, 16.0, 22.0),
            (head_su[1] - 4, 21.0, 27.0),
            (hip_su[1] - 10, 24.0, 30.0),
            (hip_su[1] + 2, 22.0, 28.0),
        ]
        rib_w = max(3, int(round(4.5 * S)))
        for ry_pos, rx_a, rx_b in rib_levels:
            pts_left = []
            pts_right = []
            for k_r in range(-4, 5):
                ang_r = math.radians(k_r * 16.0)
                px_r = math.cos(ang_r) * rx_a
                py_r = ry_pos + math.sin(ang_r) * 5.0
                pts_left.append(T((-px_r, py_r)))
                pts_right.append(T((px_r, py_r)))
            if len(pts_left) >= 2:
                pygame.draw.lines(surf, (65, 24, 122), False, pts_left, rib_w + max(2, int(round(2.0 * S))))
                pygame.draw.lines(surf, (176, 118, 248), False, pts_left, rib_w)
            if len(pts_right) >= 2:
                pygame.draw.lines(surf, (65, 24, 122), False, pts_right, rib_w + max(2, int(round(2.0 * S))))
                pygame.draw.lines(surf, (176, 118, 248), False, pts_right, rib_w)

    if rig.get("ichigo_attire"):
        hip_i, chest_i, head_i = J["hip"], J["chest"], J["head"]
        t_col = rig.get("torso", (24, 24, 34))
        # Preenche o tronco e o hakama sem deixar buraco ou vazamento de pele
        body_poly = [
            (chest_i[0] - 8, chest_i[1] - 2),
            (chest_i[0] + 8, chest_i[1] - 2),
            (hip_i[0] + 10, hip_i[1] + 10),
            (hip_i[0] - 10, hip_i[1] + 10),
        ]
        poly(body_poly, t_col, True)
        poly(body_poly, t_col, False)
        # Faixa/cinto do shihakusho
        line(_add(hip_i, (-7, 0)), _add(hip_i, (7, 0)), 4.5, rig.get("sash_color", (238, 238, 244)), True)
        line(_add(hip_i, (-7, 0)), _add(hip_i, (7, 0)), 4.5, rig.get("sash_color", (238, 238, 244)), False)
        if rig.get("red_strap"):
            # Detalhe vermelho diagonal na roupa do Ichigo (do ombro/peito até a cintura)
            p_start = (chest_i[0] - 5, chest_i[1] - 4)
            p_end = (hip_i[0] + 5, hip_i[1] + 2)
            line(p_start, p_end, 3.4, (195, 28, 36), True)
            line(p_start, p_end, 3.4, (195, 28, 36), False)
            steps_r = 6
            for kr in range(steps_r + 1):
                u_r = kr / float(steps_r)
                bx = p_start[0] + (p_end[0] - p_start[0]) * u_r
                by = p_start[1] + (p_end[1] - p_start[1]) * u_r
                pygame.draw.circle(surf, (228, 42, 48), T((bx, by)), max(1, int(round(2.2 * S))))
        if rig.get("hollow_mask"):
            mask_pts = [
                (head_i[0] - 1, head_i[1] - 8),
                (head_i[0] + 9, head_i[1] - 6),
                (head_i[0] + 10, head_i[1] + 5),
                (head_i[0] + 2, head_i[1] + 8),
                (head_i[0] - 1, head_i[1] + 2),
            ]
            poly(mask_pts, (245, 245, 248), True)
            poly(mask_pts, (245, 245, 248), False)
            pygame.draw.line(surf, (195, 32, 38), T((head_i[0] + 2, head_i[1] - 5)), T((head_i[0] + 8, head_i[1] - 1)), w_(1.5))
            pygame.draw.line(surf, (195, 32, 38), T((head_i[0] + 2, head_i[1] + 2)), T((head_i[0] + 8, head_i[1] + 5)), w_(1.5))
        if rig.get("vasto_aura"):
            for k_v in range(7):
                ang_v = math.radians(-155 + k_v * 25)
                vx1 = hip_i[0] + math.cos(ang_v) * 18
                vy1 = hip_i[1] - 16 + math.sin(ang_v) * 24
                vx2 = vx1 + math.cos(ang_v - 0.25) * 16
                vy2 = vy1 + math.sin(ang_v - 0.25) * 18
                line((vx1, vy1), (vx2, vy2), 4.5, (24, 18, 30), True)
                line((vx1, vy1), (vx2, vy2), 4.5, (24, 18, 30), False)
        # Espada Zangetsu (forma normal) vs Tensa Zangetsu (Bankai / Hollow Mask)
        hf_i = J["hf"]
        ic_ang = math.radians(pose.get("sword_angle", -58.0))
        ic_len = float(pose.get("sword_len", 62.0))
        dx_ic, dy_ic = math.cos(ic_ang), math.sin(ic_ang)
        px_ic, py_ic = -dy_ic, dx_ic
        ic_tip = (hf_i[0] + dx_ic * ic_len, hf_i[1] + dy_ic * ic_len)
        if pose.get("sword_glow"):
            pygame.draw.line(surf, pose["sword_glow"], T(hf_i), T(ic_tip), max(2, int(round(8.0 * S))))
        if rig.get("bankai_sword"):
            # Lâmina fina e elegante com guarda e brilho metálico discreto
            guard_a = (hf_i[0] + dx_ic * 5.0 + px_ic * 6.0, hf_i[1] + dy_ic * 5.0 + py_ic * 6.0)
            guard_b = (hf_i[0] + dx_ic * 5.0 - px_ic * 6.0, hf_i[1] + dy_ic * 5.0 - py_ic * 6.0)
            line(guard_a, guard_b, 2.8, (22, 22, 30), True)
            line(guard_a, guard_b, 1.8, (54, 58, 74), False)
            blade_thin = [
                (hf_i[0] + dx_ic * 5.0 - px_ic * 1.2, hf_i[1] + dy_ic * 5.0 - py_ic * 1.2),
                (hf_i[0] + dx_ic * (ic_len * 0.88) - px_ic * 1.4, hf_i[1] + dy_ic * (ic_len * 0.88) - py_ic * 1.4),
                ic_tip,
                (hf_i[0] + dx_ic * (ic_len * 0.88) + px_ic * 1.3, hf_i[1] + dy_ic * (ic_len * 0.88) + py_ic * 1.3),
                (hf_i[0] + dx_ic * 5.0 + px_ic * 1.2, hf_i[1] + dy_ic * 5.0 + py_ic * 1.2),
            ]
            poly(blade_thin, (44, 48, 64), True)
            poly(blade_thin, (168, 180, 198), False)
        else:
            # Zangetsu normal: lâmina larga estilo cutelo com dorso escuro e gume prateado + cabo claro
            hilt_end = (hf_i[0] - dx_ic * 10.0, hf_i[1] - dy_ic * 10.0)
            line(hilt_end, hf_i, 3.0, (225, 225, 232), True)
            line(hilt_end, hf_i, 3.0, (225, 225, 232), False)
            blade_poly = [
                (hf_i[0] + dx_ic * 2.0, hf_i[1] + dy_ic * 2.0),
                (hf_i[0] + dx_ic * (ic_len * 0.75) + px_ic * 10.5, hf_i[1] + dy_ic * (ic_len * 0.75) + py_ic * 10.5),
                ic_tip,
                (hf_i[0] + dx_ic * (ic_len * 0.68) - px_ic * 2.5, hf_i[1] + dy_ic * (ic_len * 0.68) - py_ic * 2.5),
            ]
            poly(blade_poly, (168, 176, 188), True)
            poly(blade_poly, (168, 176, 188), False)
            spine_line_a = (hf_i[0] + dx_ic * 2.0 + px_ic * 1.5, hf_i[1] + dy_ic * 2.0 + py_ic * 1.5)
            spine_line_b = (hf_i[0] + dx_ic * (ic_len * 0.72) + px_ic * 6.5, hf_i[1] + dy_ic * (ic_len * 0.72) + py_ic * 6.5)
            line(spine_line_a, spine_line_b, 2.5, (28, 30, 38), False)
            if rig.get("has_chain"):
                ch_end = (hilt_end[0] - 7, hilt_end[1] + 9)
                line(hilt_end, ch_end, 1.8, (36, 38, 48), True)
        if pose.get("sword_slash_arc"):
            arc_c = pose["sword_slash_arc"]
            r_a = min(42.0, float(pose.get("slash_radius", 30.0)))
            s_dir = float(pose.get("slash_dir_deg", 8.0))
            pts_a = []
            for k_a in range(-3, 4):
                ang_a = math.radians(s_dir + k_a * 14.0)
                px_s = hf_i[0] + 4.0 + math.cos(ang_a) * r_a
                py_s = hf_i[1] - 2.0 + math.sin(ang_a) * r_a
                pts_a.append(T((px_s, py_s)))
            if len(pts_a) >= 2:
                pygame.draw.lines(surf, (35, 55, 95), False, pts_a, max(3, int(round(5.5 * S))))
                pygame.draw.lines(surf, arc_c, False, pts_a, max(2, int(round(3.0 * S))))
        # Aura de reiatsu azul/negra ao redor do Ichigo em ataques fortes/supremos
        if pose.get("reiatsu_surge") or rig.get("reiatsu_surge"):
            for k_rj in range(6):
                ang_rj = math.radians(-140 + k_rj * 52)
                rx1 = hip_i[0] + math.cos(ang_rj) * 14.0
                ry1 = hip_i[1] - 10.0 + math.sin(ang_rj) * 16.0
                rx2 = rx1 + math.cos(ang_rj - 0.3) * 11.0
                ry2 = ry1 - 9.0 + math.sin(ang_rj - 0.3) * 10.0
                line((rx1, ry1), (rx2, ry2), 2.4, (90, 195, 255), True)
                line((rx1, ry1), (rx2, ry2), 2.4, (215, 242, 255), False)

    if rig.get("gojo_attire") and not rig.get("gojo_shinjuku"):
        hip_g, chest_g = J["hip"], J["chest"]
        # Laço escuro na cintura da calça branca/cinza larga do Gojo
        sash_c = (28, 30, 42)
        line(_add(hip_g, (-7, 0)), _add(hip_g, (7, 0)), 4.5, sash_c, True)
        line(_add(hip_g, (-7, 0)), _add(hip_g, (7, 0)), 4.5, sash_c, False)
        pygame.draw.polygon(surf, sash_c, [
            T((hip_g[0] + 2, hip_g[1] + 1)),
            T((hip_g[0] - 4, hip_g[1] + 7)),
            T((hip_g[0] + 1, hip_g[1] + 8)),
        ])
        pygame.draw.polygon(surf, sash_c, [
            T((hip_g[0] + 3, hip_g[1] + 1)),
            T((hip_g[0] + 8, hip_g[1] + 7)),
            T((hip_g[0] + 4, hip_g[1] + 8)),
        ])
        if pose.get("infinity_barrier"):
            # Barreira espacial defensiva / Infinity ao redor do Gojo
            tp_b = T((hip_g[0], hip_g[1] - 28))
            pygame.draw.circle(surf, (110, 210, 255), tp_b, max(12, int(round(36 * S))), max(2, int(round(2.5 * S))))
            pygame.draw.circle(surf, (210, 245, 255), tp_b, max(10, int(round(32 * S))), max(1, int(round(1.5 * S))))
    if rig.get("yuji_attire"):
        hip_y, chest_y, head_y = J["hip"], J["chest"], J["head"]
        # Gola vermelha mais baixa e ajustada ao pescoço do Yuji + dois botões dourados
        collar_pts = [
            (chest_y[0] - 7, chest_y[1] + 1),
            (chest_y[0] - 7, chest_y[1] - 4),
            (chest_y[0] + 6, chest_y[1] - 4),
            (chest_y[0] + 6, chest_y[1] + 1),
        ]
        poly(collar_pts, (192, 42, 48), True)
        poly(collar_pts, (192, 42, 48), False)
        pygame.draw.circle(surf, (232, 184, 54), T((chest_y[0] + 2.8, chest_y[1] - 2.3)), max(1, int(round(1.4 * S))))
        pygame.draw.circle(surf, (232, 184, 54), T((chest_y[0] + 2.8, chest_y[1] - 0.1)), max(1, int(round(1.4 * S))))
    if rig.get("byakuya_attire"):
        hip_b, chest_b, head_b = J["hip"], J["chest"], J["head"]
        # Haori branco / manto de capitão + cachecol claro (conforme imagem enviada)
        scarf_pts = [
            (chest_b[0] - 11, chest_b[1] - 4),
            (chest_b[0] + 9, chest_b[1] - 5),
            (chest_b[0] + 12, chest_b[1] + 4),
            (chest_b[0] - 12, chest_b[1] + 5),
        ]
        poly(scarf_pts, (214, 232, 224), True)
        poly(scarf_pts, (214, 232, 224), False)
        haori_pts = [
            (chest_b[0] - 9, chest_b[1] + 2),
            (chest_b[0] + 9, chest_b[1] + 2),
            (hip_b[0] + 11, hip_b[1] + 9),
            (hip_b[0] - 11, hip_b[1] + 9),
        ]
        poly(haori_pts, (32, 32, 42), True)
        poly(haori_pts, (32, 32, 42), False)
        line((chest_b[0] - 8, chest_b[1] + 2), (hip_b[0] - 10, hip_b[1] + 9), 3.2, (242, 242, 246), False)
        line((chest_b[0] + 8, chest_b[1] + 2), (hip_b[0] + 10, hip_b[1] + 9), 3.2, (242, 242, 246), False)
        # Adornos de cabelo (kenseikan) do Byakuya
        for kx_o in (-3.0, 0.5, 4.0):
            line((head_b[0] + kx_o, head_b[1] - 6), (head_b[0] + kx_o, head_b[1] - 13), 2.0, (238, 244, 242), True)
            line((head_b[0] + kx_o, head_b[1] - 6), (head_b[0] + kx_o, head_b[1] - 13), 2.0, (238, 244, 242), False)
        # Asas brancas de pétalas (Shukei: Hakuteiken / Hakuteiken aéreo)
        if pose.get("hakuteiken_wings") or rig.get("hakuteiken_wings"):
            for s_w in (-1.0, 1.0):
                wing_pts = [
                    (chest_b[0], chest_b[1] + 2),
                    (chest_b[0] + s_w * 28, chest_b[1] - 24),
                    (chest_b[0] + s_w * 36, chest_b[1] - 6),
                    (chest_b[0] + s_w * 18, chest_b[1] + 10),
                ]
                poly(wing_pts, (248, 250, 255), True)
                poly(wing_pts, (248, 250, 255), False)
        # Zanpakutō Senbonzakura com guarda retangular dourada e cabo azul (segunda imagem)
        hf_b = J["hf"]
        bk_ang = math.radians(pose.get("sword_angle", -42.0))
        bk_len = float(pose.get("sword_len", 48.0))
        dx_bk, dy_bk = math.cos(bk_ang), math.sin(bk_ang)
        px_bk, py_bk = -dy_bk, dx_bk
        bk_tip = (hf_b[0] + dx_bk * bk_len, hf_b[1] + dy_bk * bk_len)
        hilt_b = (hf_b[0] - dx_bk * 9.0, hf_b[1] - dy_bk * 9.0)
        if pose.get("sword_glow"):
            pygame.draw.line(surf, pose["sword_glow"], T(hf_b), T(bk_tip), max(2, int(round(7.0 * S))))
        line(hilt_b, hf_b, 3.0, (36, 68, 138), True)
        line(hilt_b, hf_b, 3.0, (36, 68, 138), False)
        tsuba_a = (hf_b[0] + px_bk * 5.0, hf_b[1] + py_bk * 5.0)
        tsuba_b = (hf_b[0] - px_bk * 5.0, hf_b[1] - py_bk * 5.0)
        line(tsuba_a, tsuba_b, 2.4, (218, 182, 68), True)
        line(tsuba_a, tsuba_b, 2.4, (218, 182, 68), False)
        line(hf_b, bk_tip, 3.0, (226, 234, 246), True)
        line(hf_b, bk_tip, 3.0, (226, 234, 246), False)
        if pose.get("sword_slash_arc"):
            arc_c = pose["sword_slash_arc"]
            r_a = min(40.0, float(pose.get("slash_radius", 28.0)))
            s_dir = float(pose.get("slash_dir_deg", 8.0))
            pts_a = []
            for k_a in range(-3, 4):
                ang_a = math.radians(s_dir + k_a * 14.0)
                px_s = hf_b[0] + 4.0 + math.cos(ang_a) * r_a
                py_s = hf_b[1] - 2.0 + math.sin(ang_a) * r_a
                pts_a.append(T((px_s, py_s)))
            if len(pts_a) >= 2:
                pygame.draw.lines(surf, (245, 130, 180), False, pts_a, max(3, int(round(5.0 * S))))
                pygame.draw.lines(surf, arc_c, False, pts_a, max(2, int(round(2.6 * S))))
        # Pétalas flutuantes ao redor do Byakuya em ataques especiais/supremos
        if pose.get("petal_swarm") or rig.get("petal_swarm"):
            for k_sw in range(7):
                ang_sw = math.radians(k_sw * 51.0 + 18.0)
                ox_sw = chest_b[0] + math.cos(ang_sw) * 20.0
                oy_sw = chest_b[1] + math.sin(ang_sw) * 18.0
                p_tri = [
                    (ox_sw, oy_sw - 3.5),
                    (ox_sw + 4.0, oy_sw + 1.5),
                    (ox_sw - 3.5, oy_sw + 2.5),
                ]
                poly(p_tri, (248, 138, 184), True)
                poly(p_tri, (255, 224, 238), False)

    if rig.get("naruto_sage_attire"):
        try:
            hip_sg, chest_sg, sh_sg = J["hip"], J["chest"], J["sh"]
            kf_sg = J["kf"]
            sg_red = (158, 34, 48)
            sg_red_hi = (196, 52, 68)
            sg_dark = (26, 26, 34)
            sg_dark_hi = (52, 54, 68)
            sg_strap = (164, 134, 96)

            scr_x0 = hip_sg[0] - 15.5
            scr_x1 = hip_sg[0] + 10.5
            scr_y = hip_sg[1] - 4.0
            scroll_body = [
                (scr_x0, scr_y - 4.8),
                (scr_x1, scr_y - 4.8),
                (scr_x1, scr_y + 4.8),
                (scr_x0, scr_y + 4.8),
            ]
            poly(scroll_body, sg_red, True)
            poly(scroll_body, sg_red_hi, False)
            for band_x in (scr_x0 + 3.5, scr_x1 - 4.5):
                line((band_x, scr_y - 4.6), (band_x, scr_y + 4.6), 3.2, sg_dark, False)
            circle((scr_x0, scr_y), 4.8, (226, 214, 192), True)
            circle((scr_x0, scr_y), 2.2, sg_dark, False)

            coat_sg = [
                (chest_sg[0] - 7.8, chest_sg[1] - 3.4),
                (chest_sg[0] + 7.4, chest_sg[1] - 3.4),
                (hip_sg[0] + 10.2, hip_sg[1] + 16.5),
                (hip_sg[0] + 2.2, hip_sg[1] + 14.0),
                (hip_sg[0] - 3.0, hip_sg[1] + 16.5),
                (hip_sg[0] - 11.2, hip_sg[1] + 16.5),
            ]
            poly(coat_sg, sg_red, True)
            poly(coat_sg, sg_red_hi, False)

            for fl_x in (-9.5, -5.5, 4.5, 8.2):
                flame_hem = [
                    (hip_sg[0] + fl_x - 2.0, hip_sg[1] + 16.2),
                    (hip_sg[0] + fl_x, hip_sg[1] + 10.5),
                    (hip_sg[0] + fl_x + 2.0, hip_sg[1] + 16.2),
                ]
                poly(flame_hem, sg_dark, True)
                poly(flame_hem, sg_dark_hi, False)

            inner_sg = [
                (chest_sg[0] - 3.5, chest_sg[1] - 3.2),
                (chest_sg[0] + 4.2, chest_sg[1] - 3.2),
                (hip_sg[0] + 3.6, hip_sg[1] + 1.2),
                (hip_sg[0] - 3.2, hip_sg[1] + 1.2),
            ]
            poly(inner_sg, sg_dark, True)
            poly(inner_sg, sg_dark_hi, False)
            line((chest_sg[0] + 1.8, chest_sg[1] - 4.8), (hip_sg[0] + 2.0, hip_sg[1] + 1.0), 1.4, (224, 232, 246), False)
            line((chest_sg[0] - 5.2, chest_sg[1] - 2.8), (hip_sg[0] + 4.6, hip_sg[1] + 0.8), 2.6, sg_strap, True)
            line((chest_sg[0] - 5.2, chest_sg[1] - 2.8), (hip_sg[0] + 4.6, hip_sg[1] + 0.8), 1.8, (196, 166, 124), False)

            thigh_mid = _mix(hip_sg, kf_sg, 0.48)
            line((thigh_mid[0] - 3.4, thigh_mid[1]), (thigh_mid[0] + 3.4, thigh_mid[1]), 3.2, (234, 238, 246), True)
            line((thigh_mid[0] - 3.4, thigh_mid[1]), (thigh_mid[0] + 3.4, thigh_mid[1]), 2.2, sg_dark, False)
        except Exception:
            pass

    if rig.get("naruto_kid_attire"):
        try:
            hip_nk, chest_nk, sh_nk = J["hip"], J["chest"], J["sh"]
            kf_nk = J["kf"]
            nk_orange = (255, 136, 34)
            nk_orange_hi = (255, 168, 66)
            nk_navy = (24, 66, 156)
            nk_navy_hi = (48, 114, 228)
            nk_collar = (242, 245, 250)

            jacket_nk = [
                (chest_nk[0] - 7.0, chest_nk[1] - 3.0),
                (chest_nk[0] + 6.8, chest_nk[1] - 3.0),
                (hip_nk[0] + 5.8, hip_nk[1] + 1.2),
                (hip_nk[0] - 5.8, hip_nk[1] + 1.2),
            ]
            poly(jacket_nk, nk_orange, True)
            poly(jacket_nk, nk_orange_hi, False)
            flap_nk = [
                (chest_nk[0] - 7.4, chest_nk[1] - 3.2),
                (chest_nk[0] + 7.2, chest_nk[1] - 3.2),
                (chest_nk[0] + 5.6, chest_nk[1] + 2.8),
                (chest_nk[0] - 6.8, chest_nk[1] + 2.2),
            ]
            poly(flap_nk, nk_navy, True)
            poly(flap_nk, nk_navy_hi, False)
            # Detalhes azuis nos ombros e parte superior dos braços do Naruto (Criança)
            for sh_pt in (sh_nk, J.get("sb", sh_nk)):
                circle(sh_pt, 4.4, nk_navy, True)
                circle(sh_pt, 3.6, nk_navy_hi, False)
            collar_nk = [
                (chest_nk[0] - 4.8, chest_nk[1] - 2.6),
                (chest_nk[0] - 4.4, chest_nk[1] - 5.6),
                (chest_nk[0] + 4.6, chest_nk[1] - 5.6),
                (chest_nk[0] + 5.0, chest_nk[1] - 2.6),
            ]
            poly(collar_nk, nk_collar, True)
            poly(collar_nk, (206, 214, 226), False)
            for rib_c in (-4.8, -3.6):
                line((chest_nk[0] - 4.2, chest_nk[1] + rib_c), (chest_nk[0] + 4.4, chest_nk[1] + rib_c), 1.0, (176, 184, 198), False)
            circle((sh_nk[0] - 1.2, sh_nk[1] - 0.5), 2.2, (236, 240, 246), True)
            circle((sh_nk[0] - 1.2, sh_nk[1] - 0.5), 1.1, (212, 48, 48), False)
            line((sh_nk[0] - 1.2, sh_nk[1] - 1.2), (sh_nk[0] - 8.5, sh_nk[1] - 5.5), 1.2, (242, 218, 92), False)
            line(_add(hip_nk, (-6.0, 0.2)), _add(hip_nk, (6.0, 0.2)), 3.0, nk_navy, True)
            line(_add(hip_nk, (-6.0, 0.2)), _add(hip_nk, (6.0, 0.2)), 2.0, nk_navy_hi, False)
            circle((hip_nk[0] - 6.5, hip_nk[1] + 0.5), 3.0, (176, 158, 126), True)
            thigh_mid = _mix(hip_nk, kf_nk, 0.48)
            line((thigh_mid[0] - 3.4, thigh_mid[1]), (thigh_mid[0] + 3.4, thigh_mid[1]), 3.2, nk_collar, True)
            line((thigh_mid[0] - 3.4, thigh_mid[1]), (thigh_mid[0] + 3.4, thigh_mid[1]), 1.4, (24, 26, 36), False)
        except Exception:
            pass

    if rig.get("naruto_mk2_attire"):
        try:
            hip_m2, chest_m2, sh_m2 = J["hip"], J["chest"], J["sh"]
            kf_m2, af_m2 = J["kf"], J["af"]
            kb_m2, ab_m2 = J["kb"], J["ab"]
            m2_gold = (255, 216, 82)
            m2_gold_hi = (255, 242, 152)
            m2_dark = (32, 24, 46)

            cloak_m2 = [
                (chest_m2[0] - 8.2, chest_m2[1] - 3.6),
                (chest_m2[0] + 8.0, chest_m2[1] - 3.6),
                (hip_m2[0] + 12.5, hip_m2[1] + 15.5),
                (hip_m2[0] + 3.0, hip_m2[1] + 11.0),
                (hip_m2[0] - 2.0, hip_m2[1] + 15.0),
                (hip_m2[0] - 13.0, hip_m2[1] + 16.5),
            ]
            poly(cloak_m2, m2_gold, True)
            poly(cloak_m2, m2_gold_hi, False)
            line((chest_m2[0] + 1.6, chest_m2[1] - 3.5), (hip_m2[0] + 1.6, hip_m2[1] + 2.5), 4.6, m2_dark, False)
            line((chest_m2[0] + 1.6, chest_m2[1] - 3.5), (hip_m2[0] + 1.6, hip_m2[1] + 2.5), 1.4, m2_gold_hi, False)
            seal_c = (hip_m2[0] + 1.6, hip_m2[1] - 2.2)
            circle(seal_c, 4.2, m2_dark, True)
            circle(seal_c, 2.5, m2_gold, False)
            circle(seal_c, 1.2, m2_dark, False)
            for sm_ox in (-4.8, 5.2):
                circle((chest_m2[0] + sm_ox, chest_m2[1] - 1.5), 1.3, m2_dark, False)
                circle((chest_m2[0] + sm_ox + 1.6, chest_m2[1] - 1.2), 1.1, m2_dark, False)
            for leg_hip, leg_k, leg_a in ((hip_m2, kf_m2, af_m2), (hip_m2, kb_m2, ab_m2)):
                line((leg_hip[0] + 1.5, leg_hip[1] + 1.0), (leg_k[0] + 1.5, leg_k[1]), 1.8, m2_dark, False)
                line((leg_k[0] + 1.5, leg_k[1]), (leg_a[0] + 1.2, leg_a[1]), 1.6, m2_dark, False)
        except Exception:
            pass

    if rig.get("uryu_attire"):
        try:
            hip_ur, chest_ur = J["hip"], J["chest"]
            hf_ur, hb_ur = J["hf"], J["hb"]
            ur_white = (246, 248, 252)
            ur_shade = (188, 200, 220)
            ur_gold = (228, 184, 68)
            ur_cyan = (88, 214, 255)
            ur_cyan_hi = (224, 250, 255)

            if pose.get("uryu_vollstandig"):
                for w_sign in (-1.0, 1.0):
                    for tier_w in range(3):
                        oy_w = -4.0 + tier_w * 5.5
                        wing_p = [
                            (chest_ur[0] + w_sign * 4.0, chest_ur[1] + oy_w),
                            (chest_ur[0] + w_sign * 24.0, chest_ur[1] + oy_w - 10.0),
                            (chest_ur[0] + w_sign * 34.0, chest_ur[1] + oy_w - 4.0),
                            (chest_ur[0] + w_sign * 18.0, chest_ur[1] + oy_w + 4.5),
                        ]
                        poly(wing_p, ur_cyan, True)
                        poly(wing_p, ur_cyan_hi, False)

            # Capa branca Quincy sempre presente e mais esvoaçante em movimento/ataque (image_6e8bc3.png)
            cape_flare = 1.35 if pose.get("uryu_cape") else 1.0
            cape_ur = [
                (chest_ur[0] - 6.5, chest_ur[1] - 3.5),
                (chest_ur[0] + 6.5, chest_ur[1] - 3.5),
                (hip_ur[0] - 13.5 * cape_flare, hip_ur[1] + 7.5 * cape_flare),
                (hip_ur[0] - 4.0, hip_ur[1] + 10.5),
                (hip_ur[0] + 8.5 * cape_flare, hip_ur[1] + 5.0),
            ]
            poly(cape_ur, ur_white, True)
            poly(cape_ur, ur_shade, False)
            line((chest_ur[0] - 2.0, chest_ur[1] - 1.5), (hip_ur[0] - 8.5 * cape_flare, hip_ur[1] + 5.0), 1.4, ur_shade, False)

            # Túnica branca Sternritter com dobras, botões dourados e cinto (image_6e8bc3.png)
            tunic_ur = [
                (chest_ur[0] - 7.0, chest_ur[1] - 3.2),
                (chest_ur[0] + 6.8, chest_ur[1] - 3.2),
                (hip_ur[0] + 6.4, hip_ur[1] + 11.5),
                (hip_ur[0] - 6.4, hip_ur[1] + 11.5),
            ]
            poly(tunic_ur, ur_white, True)
            poly(tunic_ur, ur_shade, False)
            collar_ur = [
                (chest_ur[0] - 4.4, chest_ur[1] - 3.0),
                (chest_ur[0] - 4.0, chest_ur[1] - 5.8),
                (chest_ur[0] + 4.2, chest_ur[1] - 5.8),
                (chest_ur[0] + 4.6, chest_ur[1] - 3.0),
            ]
            poly(collar_ur, ur_white, True)
            poly(collar_ur, ur_shade, False)
            line((chest_ur[0] + 2.2, chest_ur[1] - 5.2), (hip_ur[0] + 2.2, hip_ur[1] + 10.5), 1.3, ur_shade, False)
            for by_off in (-1.0, 2.0, 5.0):
                circle((chest_ur[0] + 4.2, chest_ur[1] + by_off), 1.3, ur_gold, True)
            line(_add(hip_ur, (-6.4, 0.2)), _add(hip_ur, (6.4, 0.2)), 3.4, ur_white, True)
            line(_add(hip_ur, (-6.4, 0.2)), _add(hip_ur, (6.4, 0.2)), 1.8, ur_gold, False)

            # Arco de Reishi azul-celeste + flecha longa brilhante (image_6e8bc3.png)
            if pose.get("uryu_bow"):
                bow_cx = hf_ur[0] + 8.5
                bow_cy = hf_ur[1] - 2.0
                bow_pts = [
                    T((bow_cx - 2.0, bow_cy - 24.0)),
                    T((bow_cx + 7.5, bow_cy - 12.0)),
                    T((bow_cx + 9.0, bow_cy)),
                    T((bow_cx + 7.5, bow_cy + 12.0)),
                    T((bow_cx - 2.0, bow_cy + 24.0)),
                ]
                pygame.draw.lines(surf, (42, 148, 235), False, bow_pts, max(3, int(round(5.0 * S))))
                pygame.draw.lines(surf, ur_cyan_hi, False, bow_pts, max(2, int(round(2.4 * S))))
                pygame.draw.line(surf, ur_cyan_hi, T((bow_cx - 2.0, bow_cy - 24.0)), T((bow_cx - 2.0, bow_cy + 24.0)), max(1, int(round(1.3 * S))))
                pygame.draw.line(surf, (68, 206, 255), T((hb_ur[0] - 6.0, bow_cy + 4.0)), T((bow_cx + 22.0, bow_cy - 4.0)), max(3, int(round(3.8 * S))))
                pygame.draw.line(surf, ur_cyan_hi, T((hb_ur[0] - 6.0, bow_cy + 4.0)), T((bow_cx + 22.0, bow_cy - 4.0)), max(2, int(round(1.8 * S))))
        except Exception:
            pass


    if rig.get("naruto_attire"):
        try:
            hip_nr, chest_nr, sh_nr = J["hip"], J["chest"], J["sh"]
            kf_nr = J["kf"]
            nr_orange = (236, 114, 32)
            nr_orange_hi = (255, 152, 58)
            nr_dark = (26, 28, 38)
            nr_dark_hi = (52, 56, 76)

            jacket_nr = [
                (chest_nr[0] - 7.2, chest_nr[1] - 3.2),
                (chest_nr[0] + 7.0, chest_nr[1] - 3.2),
                (hip_nr[0] + 6.0, hip_nr[1] + 1.4),
                (hip_nr[0] - 6.0, hip_nr[1] + 1.4),
            ]
            poly(jacket_nr, nr_orange, True)
            poly(jacket_nr, nr_orange_hi, False)
            top_dark_nr = [
                (chest_nr[0] - 7.0, chest_nr[1] - 3.2),
                (chest_nr[0] + 6.8, chest_nr[1] - 3.2),
                (chest_nr[0] + 5.8, chest_nr[1] + 2.2),
                (chest_nr[0] - 6.6, chest_nr[1] + 2.2),
            ]
            poly(top_dark_nr, nr_dark, True)
            poly(top_dark_nr, nr_dark_hi, False)
            collar_nr = [
                (chest_nr[0] - 4.4, chest_nr[1] - 3.0),
                (chest_nr[0] - 4.0, chest_nr[1] - 5.6),
                (chest_nr[0] + 4.2, chest_nr[1] - 5.6),
                (chest_nr[0] + 4.6, chest_nr[1] - 3.0),
            ]
            poly(collar_nr, nr_dark, True)
            poly(collar_nr, nr_dark_hi, False)
            line((chest_nr[0] + 2.2, chest_nr[1] - 5.2), (hip_nr[0] + 2.4, hip_nr[1] + 1.2), 1.5, (224, 232, 246), False)
            line(_add(hip_nr, (-6.2, 0.2)), _add(hip_nr, (6.2, 0.2)), 3.2, nr_dark, True)
            line(_add(hip_nr, (-6.2, 0.2)), _add(hip_nr, (6.2, 0.2)), 2.2, nr_dark_hi, False)
            circle((sh_nr[0] - 1.5, sh_nr[1] + 1.0), 2.5, (218, 224, 234), True)
            circle((sh_nr[0] - 1.5, sh_nr[1] + 1.0), 1.3, (206, 46, 46), False)
            thigh_mid = _mix(hip_nr, kf_nr, 0.48)
            line((thigh_mid[0] - 3.4, thigh_mid[1]), (thigh_mid[0] + 3.4, thigh_mid[1]), 3.2, (234, 238, 246), True)
            line((thigh_mid[0] - 3.4, thigh_mid[1]), (thigh_mid[0] + 3.4, thigh_mid[1]), 2.2, nr_dark, False)
            pouch_nr = [
                (thigh_mid[0] - 4.6, thigh_mid[1] - 2.4),
                (thigh_mid[0] - 2.2, thigh_mid[1] - 2.4),
                (thigh_mid[0] - 2.2, thigh_mid[1] + 2.6),
                (thigh_mid[0] - 4.6, thigh_mid[1] + 2.6),
            ]
            poly(pouch_nr, nr_dark, True)
            poly(pouch_nr, nr_dark_hi, False)
        except Exception:
            pass

    if rig.get("vasto_lorde_attire"):
        try:
            hip_vl, chest_vl = J["hip"], J["chest"]
            hf_vl, hb_vl = J["hf"], J["hb"]
            af_vl, ab_vl = J["af"], J["ab"]
            vl_pale = (236, 240, 246)
            vl_dark = (22, 18, 30)
            vl_red = (204, 34, 42)
            vl_red_hi = (255, 88, 64)

            torso_vl = [
                (chest_vl[0] - 7.5, chest_vl[1] - 3.2),
                (chest_vl[0] + 7.2, chest_vl[1] - 3.2),
                (hip_vl[0] + 6.2, hip_vl[1] + 1.5),
                (hip_vl[0] - 6.2, hip_vl[1] + 1.5),
            ]
            poly(torso_vl, vl_pale, True)
            poly(torso_vl, (172, 180, 194), False)
            hole_c = (chest_vl[0] + 1.6, chest_vl[1] + 2.8)
            circle(hole_c, 3.6, vl_dark, True)
            circle(hole_c, 2.2, (10, 8, 14), True)
            line((chest_vl[0] - 6.8, chest_vl[1] - 1.5), hole_c, 2.2, vl_dark, False)
            line((chest_vl[0] + 6.6, chest_vl[1] - 1.5), hole_c, 2.2, vl_dark, False)
            for fur_ox in (-6.5, -2.5, 1.5, 5.5):
                fur_p = [
                    (chest_vl[0] + fur_ox - 2.0, chest_vl[1] - 2.2),
                    (chest_vl[0] + fur_ox, chest_vl[1] - 7.2),
                    (chest_vl[0] + fur_ox + 2.0, chest_vl[1] - 2.2),
                ]
                poly(fur_p, vl_red, True)
                poly(fur_p, vl_red_hi, False)
            line(_add(hip_vl, (-6.4, 0.0)), _add(hip_vl, (6.4, 0.0)), 3.2, (238, 242, 248), True)
            skirt_vl = [
                (hip_vl[0] - 6.6, hip_vl[1] + 1.5),
                (hip_vl[0] + 6.6, hip_vl[1] + 1.5),
                (hip_vl[0] + 9.5, hip_vl[1] + 18.0),
                (hip_vl[0] + 2.0, hip_vl[1] + 13.0),
                (hip_vl[0] - 3.5, hip_vl[1] + 17.5),
                (hip_vl[0] - 10.5, hip_vl[1] + 15.0),
            ]
            poly(skirt_vl, vl_dark, True)
            tail_pts = [
                (hip_vl[0] - 5.0, hip_vl[1] + 2.0),
                (hip_vl[0] - 18.0, hip_vl[1] + 8.0),
                (hip_vl[0] - 28.0, hip_vl[1] + 2.0),
                (hip_vl[0] - 36.0, hip_vl[1] + 11.0),
            ]
            for idx_t in range(len(tail_pts) - 1):
                line(tail_pts[idx_t], tail_pts[idx_t + 1], 4.2, vl_pale, True)
                line(tail_pts[idx_t], tail_pts[idx_t + 1], 2.0, vl_dark, False)
            for limb_pt in (hf_vl, hb_vl, af_vl, ab_vl):
                circle(limb_pt, 3.6, vl_red, True)
                circle(limb_pt, 2.2, vl_red_hi, False)
        except Exception:
            pass
    if not rig.get("luffy_gear4_attire"):
        arm("f", False)
    if rig.get("vasto_lorde_attire"):
        try:
            for h_pt in (J["hf"], J["hb"]):
                for cl_ang in (-0.35, 0.0, 0.35):
                    pygame.draw.line(surf, (238, 242, 248), T(h_pt),
                                     T((h_pt[0] + math.cos(cl_ang) * 5.2, h_pt[1] + math.sin(cl_ang) * 5.2)), w_(1.5))
        except Exception:
            pass
    if pose.get("hand_rasengan"):
        hf = J["hf"]
        hr = float(pose["hand_rasengan"]) * float(rig.get("scale", 1.0))
        # Rasengan gerado POR CIMA da mão (acima da palma com halo azul-claro, núcleo branco e anéis giratórios)
        rc = (hf[0] + 1.0, hf[1] - hr * 0.85)
        if pose.get("sage_rasengan_gold"):
            pygame.draw.circle(surf, (255, 206, 54), T(rc), w_(hr + 4.8))
        pygame.draw.circle(surf, (58, 178, 255), T(rc), w_(hr + 3.4))
        pygame.draw.circle(surf, (132, 224, 255), T(rc), w_(hr + 1.4))
        pygame.draw.circle(surf, (215, 248, 255), T(rc), max(2, w_(hr * 0.78)))
        pygame.draw.circle(surf, (255, 255, 255), T(rc), max(1, w_(hr * 0.48)))
        for ang_r in (0.0, math.pi * 0.35, -math.pi * 0.35):
            rx_a = math.cos(ang_r) * hr * 1.05
            ry_a = math.sin(ang_r) * hr * 0.52
            pygame.draw.line(surf, (245, 253, 255), T((rc[0] - rx_a, rc[1] - ry_a)), T((rc[0] + rx_a, rc[1] + ry_a)), max(1, w_(1.2)))
    if rig.get("whitebeard_attire"):
        hf_wb = J["hf"]
        hb_wb = J["hb"]
        bw_ang = math.radians(pose.get("bisento_angle", -38.0))
        bw_len = float(pose.get("bisento_len", 54.0))
        dx_bw, dy_bw = math.cos(bw_ang), math.sin(bw_ang)
        px_bw, py_bw = -dy_bw, dx_bw
        # Haste longa do Bisento passando pela mão e indo além
        shaft_a = (hf_wb[0] - dx_bw * (bw_len * 0.65), hf_wb[1] - dy_bw * (bw_len * 0.65))
        shaft_b = (hf_wb[0] + dx_bw * (bw_len * 0.85), hf_wb[1] + dy_bw * (bw_len * 0.85))
        line(shaft_a, shaft_b, 3.2, (124, 58, 36), True)
        line(shaft_a, shaft_b, 2.8, (148, 72, 44), False)
        # Lâmina curva gigante de alabarda (Bisento) na ponta
        blade_base = shaft_b
        blade_tip = (blade_base[0] + dx_bw * 22.0 + px_bw * 6.0, blade_base[1] + dy_bw * 22.0 + py_bw * 6.0)
        blade_wb = [
            blade_base,
            (blade_base[0] + dx_bw * 8.0 + px_bw * 9.5, blade_base[1] + dy_bw * 8.0 + py_bw * 9.5),
            blade_tip,
            (blade_base[0] + dx_bw * 12.0 + px_bw * 1.5, blade_base[1] + dy_bw * 12.0 + py_bw * 1.5),
        ]
        poly(blade_wb, (198, 208, 224), True)
        poly(blade_wb, (226, 236, 250), False)
        # Bolha/onda sísmica da Gura Gura no Mi quando ativa
        if pose.get("gura_bubble") or pose.get("wb_screen_crack"):
            gb_c = hf_wb if pose.get("gura_bubble") else hb_wb
            gb_r = float(pose.get("gura_bubble", 11.5))
            tp_gb = T(gb_c)
            pygame.draw.circle(surf, (135, 215, 255), tp_gb, max(3, int(round((gb_r + 2.8) * S))), max(2, int(round(2.4 * S))))
            pygame.draw.circle(surf, (235, 250, 255), tp_gb, max(2, int(round((gb_r + 0.8) * S))), max(1, int(round(1.5 * S))))
    if rig.get("aizen_attire"):
        hip_ac, chest_ac = J["hip"], J["chest"]
        # Cachecol branco esvoaçante envolvendo o pescoço e ombros do Aizen (conforme imagem enviada)
        scarf_az = [
            (chest_ac[0] - 12.0, chest_ac[1] + 1.5),
            (chest_ac[0] - 4.0, chest_ac[1] - 0.5),
            (chest_ac[0] + 7.5, chest_ac[1] + 0.2),
            (chest_ac[0] + 14.0, chest_ac[1] + 4.2),
            (chest_ac[0] + 16.5, chest_ac[1] + 8.5),
            (chest_ac[0] + 5.0, chest_ac[1] + 8.0),
            (chest_ac[0] - 10.5, chest_ac[1] + 7.2),
        ]
        poly(scarf_az, (242, 246, 252), True)
        poly(scarf_az, (246, 250, 255), False)
        line((chest_ac[0] - 9.0, chest_ac[1] + 4.4), (chest_ac[0] + 12.0, chest_ac[1] + 5.2), 1.8, (165, 180, 205), False)
    if rig.get("gojo_attire") and not rig.get("gojo_shinjuku"):
        hip_g, chest_g = J["hip"], J["chest"]
        # Laço escuro na cintura da calça branca/cinza larga do Gojo
        sash_c = (28, 30, 42)
        line(_add(hip_g, (-7, 0)), _add(hip_g, (7, 0)), 4.5, sash_c, True)
        line(_add(hip_g, (-7, 0)), _add(hip_g, (7, 0)), 4.5, sash_c, False)
        pygame.draw.polygon(surf, sash_c, [
            T((hip_g[0] + 2, hip_g[1] + 1)),
            T((hip_g[0] - 4, hip_g[1] + 7)),
            T((hip_g[0] + 1, hip_g[1] + 8)),
        ])
        pygame.draw.polygon(surf, sash_c, [
            T((hip_g[0] + 3, hip_g[1] + 1)),
            T((hip_g[0] + 8, hip_g[1] + 7)),
            T((hip_g[0] + 4, hip_g[1] + 8)),
        ])
        if pose.get("infinity_barrier"):
            # Barreira espacial defensiva / Infinity ao redor do Gojo
            tp_b = T((hip_g[0], hip_g[1] - 28))
            pygame.draw.circle(surf, (110, 210, 255), tp_b, max(12, int(round(36 * S))), max(2, int(round(2.5 * S))))
            pygame.draw.circle(surf, (210, 245, 255), tp_b, max(10, int(round(32 * S))), max(1, int(round(1.5 * S))))
    if rig.get("yuji_attire") and not rig.get("sukuna_attire"):
        ce_scale = float(pose.get("cursed_fist", 1.0))
        is_bf = bool(pose.get("black_flash_crit"))
        for hk_n, r_ce in (("hb", 4.5 * ce_scale), ("hf", 5.5 * ce_scale)):
            hp_pt = J[hk_n]
            tp_h = T(hp_pt)
            if is_bf:
                # Crítico / Black Flash: mão vermelha soltando raios pretos em zigue-zague
                for k_lt in range(6):
                    ang_lt = math.radians(k_lt * 60 + 18)
                    p1 = (hp_pt[0] + math.cos(ang_lt) * (r_ce * 0.7), hp_pt[1] + math.sin(ang_lt) * (r_ce * 0.7))
                    p2 = (hp_pt[0] + math.cos(ang_lt + 0.32) * (r_ce + 5.0), hp_pt[1] + math.sin(ang_lt + 0.32) * (r_ce + 5.0))
                    p3 = (hp_pt[0] + math.cos(ang_lt - 0.18) * (r_ce + 10.5), hp_pt[1] + math.sin(ang_lt - 0.18) * (r_ce + 10.5))
                    pygame.draw.lines(surf, (220, 24, 48), False, [T(p1), T(p2), T(p3)], max(2, int(round(3.0 * S))))
                    pygame.draw.lines(surf, (12, 10, 16), False, [T(p1), T(p2), T(p3)], max(1, int(round(1.6 * S))))
                pygame.draw.circle(surf, (14, 10, 18), tp_h, max(2, int(round((r_ce + 2.4) * S))))
                pygame.draw.circle(surf, (225, 28, 52), tp_h, max(2, int(round((r_ce + 1.0) * S))))
                pygame.draw.circle(surf, (255, 130, 145), tp_h, max(1, int(round((r_ce * 0.55) * S))))
            else:
                # Energia amaldiçoada azul-ciano padrão envolta por chamas negras nas mãos
                for k_fl in range(5):
                    ang_fl = math.radians(-150 + k_fl * 65)
                    fx1 = hp_pt[0] + math.cos(ang_fl) * (r_ce * 0.85)
                    fy1 = hp_pt[1] + math.sin(ang_fl) * (r_ce * 0.85)
                    fx2 = hp_pt[0] - 3.5 + math.cos(ang_fl - 0.35) * (r_ce + 4.8)
                    fy2 = hp_pt[1] - 2.5 + math.sin(ang_fl - 0.35) * (r_ce + 4.8)
                    line((fx1, fy1), (fx2, fy2), 2.8, (14, 14, 22), False)
                pygame.draw.circle(surf, (16, 18, 28), tp_h, max(2, int(round((r_ce + 2.2) * S))))
                pygame.draw.circle(surf, (45, 195, 255), tp_h, max(2, int(round((r_ce + 0.8) * S))))
                pygame.draw.circle(surf, (175, 245, 255), tp_h, max(1, int(round((r_ce * 0.65) * S))))
    if rig.get("goku_black_attire"):
        hip_bk, chest_bk, head_bk = J["hip"], J["chest"], J["head"]
        # Faixa vermelha na cintura com pontas caídas
        line(_add(hip_bk, (-7.5, -0.5)), _add(hip_bk, (7.5, -0.5)), 4.6, (198, 28, 38), True)
        line(_add(hip_bk, (-7.5, -0.5)), _add(hip_bk, (7.5, -0.5)), 4.6, (214, 34, 46), False)
        line(_add(hip_bk, (-5.5, 1.5)), _add(hip_bk, (-10.5, 11.5)), 3.0, (198, 28, 38), True)
        line(_add(hip_bk, (-5.5, 1.5)), _add(hip_bk, (-10.5, 11.5)), 3.0, (214, 34, 46), False)
        # Detalhe escuro na gola / peito do colete cinza-escuro e dobras nas calças
        line(_add(chest_bk, (-4.5, -3.5)), _add(chest_bk, (4.5, -3.5)), 3.6, (22, 22, 28), True)
        line(_add(chest_bk, (-4.0, -3.5)), _add(chest_bk, (4.0, -3.5)), 2.4, (36, 36, 44), False)
        for lk_bk in ("kf", "kb"):
            kp_b = J[lk_bk]
            ap_b = J["a" + lk_bk[1]]
            fold_b = _mix(hip_bk, kp_b, 0.52)
            line(_add(fold_b, (-2.5, -1.5)), _add(fold_b, (2.0, 2.5)), 1.6, (20, 20, 26), False)
            line(_mix(kp_b, ap_b, 0.35), _mix(kp_b, ap_b, 0.75), 1.8, (20, 20, 26), False)
        # Brinco Potara característico do Goku Black (esfera verde-jade com topo dourado na orelha)
        potara_top = (head_bk[0] - 2.2, head_bk[1] + 4.4)
        potara_orb = (head_bk[0] - 2.6, head_bk[1] + 6.8)
        circle(potara_top, 1.5, (232, 184, 48), True)
        circle(potara_top, 1.2, (248, 212, 72), False)
        circle(potara_orb, 2.7, (24, 92, 34), True)
        circle(potara_orb, 2.2, (56, 214, 72), False)
        circle((potara_orb[0] - 0.7, potara_orb[1] - 0.7), 0.9, (190, 255, 195), False)
    if rig.get("zamasu_attire"):
        hip_zm, chest_zm, head_zm = J["hip"], J["chest"], J["head"]
        # Orelhas pontudas de Kaioshin + brinco Potara em apenas um lado (orelha visível/frontal, igual ao Vegetto)
        ear_zf = [(head_zm[0] + 6.5, head_zm[1] - 0.5), (head_zm[0] + 13.5, head_zm[1] - 3.5), (head_zm[0] + 7.2, head_zm[1] + 2.5)]
        ear_zb = [(head_zm[0] - 6.5, head_zm[1] - 0.5), (head_zm[0] - 12.5, head_zm[1] - 3.0), (head_zm[0] - 7.0, head_zm[1] + 2.5)]
        poly(ear_zf, skin, True)
        poly(ear_zf, skin, False)
        poly(ear_zb, _shade(skin, 0.85), True)
        poly(ear_zb, _shade(skin, 0.85), False)
        # Brinco Potara apenas de um lado (na orelha frontal/direita, igual ao Vegetto)
        potara_x = head_zm[0] + 6.4
        potara_y = head_zm[1] + 4.4
        circle((potara_x, potara_y - 1.4), 1.4, (238, 192, 52), True)
        circle((potara_x, potara_y - 1.4), 1.1, (252, 218, 72), False)
        circle((potara_x, potara_y + 1.3), 2.7, (142, 56, 16), True)
        circle((potara_x, potara_y + 1.3), 2.2, (242, 118, 34), False)
        circle((potara_x - 0.6, potara_y + 0.6), 0.8, (255, 210, 140), False)

        # Crista/franja branca do Zamasu jogada para a frente/lado
        crest_zm = [
            (head_zm[0] - 5.0, head_zm[1] - 7.5),
            (head_zm[0] + 1.5, head_zm[1] - 14.5),
            (head_zm[0] + 7.5, head_zm[1] - 11.0),
            (head_zm[0] + 9.5, head_zm[1] - 2.5),
            (head_zm[0] + 5.2, head_zm[1] + 3.5),
            (head_zm[0] + 3.8, head_zm[1] - 4.5),
            (head_zm[0] - 2.5, head_zm[1] - 5.5),
        ]
        poly(crest_zm, (242, 244, 250), True)
        poly(crest_zm, (248, 250, 255), False)

        # Colete escuro com borda dourada/amarela, botão dourado e faixa azul-clara na cintura
        vest_zm = [
            (chest_zm[0] - 8.5, chest_zm[1] - 2.0),
            (chest_zm[0] + 8.5, chest_zm[1] - 2.0),
            (hip_zm[0] + 10.5, hip_zm[1] + 14.0),
            (hip_zm[0] - 10.5, hip_zm[1] + 14.0),
        ]
        poly(vest_zm, (36, 38, 46), True)
        poly(vest_zm, (44, 46, 56), False)
        line((chest_zm[0] - 7.5, chest_zm[1] - 1.5), (hip_zm[0] - 9.5, hip_zm[1] + 13.0), 2.0, (236, 186, 46), False)
        line((chest_zm[0] + 7.5, chest_zm[1] - 1.5), (hip_zm[0] + 9.5, hip_zm[1] + 13.0), 2.0, (236, 186, 46), False)

        # Ombreiras marcadas estilo Kaioshin (aba cinza/escura com borda dourada em ambos os ombros)
        for sh_side, sx_o in ((-1.0, -7.5), (1.0, 7.5)):
            pauldron_zm = [
                (chest_zm[0] + sx_o - 6.5, chest_zm[1] - 3.5),
                (chest_zm[0] + sx_o + 6.5, chest_zm[1] - 3.5),
                (chest_zm[0] + sx_o + sh_side * 9.5, chest_zm[1] + 3.8),
                (chest_zm[0] + sx_o - 5.0, chest_zm[1] + 3.2),
            ]
            poly(pauldron_zm, (38, 40, 48), True)
            poly(pauldron_zm, (48, 50, 60), False)
            line((chest_zm[0] + sx_o - 5.2, chest_zm[1] + 2.8), (chest_zm[0] + sx_o + sh_side * 9.0, chest_zm[1] + 3.4), 2.0, (242, 196, 54), False)

        circle((chest_zm[0] + 3.2, chest_zm[1] + 3.5), 2.4, (165, 125, 22), True)
        circle((chest_zm[0] + 3.2, chest_zm[1] + 3.5), 1.9, (248, 206, 58), False)

        # Faixa azul-clara (obi) na cintura + pontas caindo na frente
        line(_add(hip_zm, (-8.0, -0.5)), _add(hip_zm, (8.0, -0.5)), 5.0, (124, 198, 238), True)
        line(_add(hip_zm, (-8.0, -0.5)), _add(hip_zm, (8.0, -0.5)), 4.2, (146, 214, 248), False)
        tail_zm = [
            (hip_zm[0] - 1.0, hip_zm[1] + 1.5),
            (hip_zm[0] + 6.5, hip_zm[1] + 1.5),
            (hip_zm[0] + 8.5, hip_zm[1] + 14.5),
            (hip_zm[0] + 1.5, hip_zm[1] + 13.5),
        ]
        poly(tail_zm, (112, 184, 224), True)
        poly(tail_zm, (146, 214, 248), False)
    if rig.get("hit_attire"):
        hip_ht, chest_ht, head_ht, sh_ht = J["hip"], J["chest"], J["head"], J["sh"]
        pygame.draw.line(surf, (108, 66, 152), T((head_ht[0] + 0.8, head_ht[1] - 8.5)), T((head_ht[0] + 1.8, head_ht[1] - 2.2)), max(1, int(round(1.3 * S))))
        for ex_h, ey_h, rx_e, ry_e in ((head_ht[0] - 8.0, head_ht[1] + 0.8, 2.1, 3.0), (head_ht[0] + 7.0, head_ht[1] + 0.8, 1.9, 2.6)):
            erect = pygame.Rect(
                int((ex_h - rx_e) * B + dx) * S,
                int((ey_h - ry_e) * B + dy) * S,
                max(2, int(rx_e * 2 * B * S)),
                max(2, int(ry_e * 2 * B * S)),
            )
            pygame.draw.ellipse(surf, OUT, erect.inflate(max(2, int(2 * S)), max(2, int(2 * S))))
            pygame.draw.ellipse(surf, _shade(skin, 0.92), erect)
        pygame.draw.line(surf, (42, 22, 58), T((head_ht[0] + 2.2, head_ht[1] - 1.6)), T((head_ht[0] + 7.2, head_ht[1] - 0.6)), max(1, int(round(1.6 * S))))
        pygame.draw.line(surf, (208, 38, 62), T((head_ht[0] + 3.2, head_ht[1] + 0.4)), T((head_ht[0] + 6.8, head_ht[1] + 0.4)), max(1, int(round(1.8 * S))))

        # Peitoral e abdômen esculpidos (acinturados, sem bloco quadrado)
        chest_plate = [
            (chest_ht[0] - 7.4, chest_ht[1] - 2.2),
            (chest_ht[0] + 7.2, chest_ht[1] - 2.2),
            (chest_ht[0] + 6.0, chest_ht[1] + 3.8),
            (hip_ht[0] + 4.4, hip_ht[1] + 0.5),
            (hip_ht[0] - 4.4, hip_ht[1] + 0.5),
            (chest_ht[0] - 6.2, chest_ht[1] + 3.8),
        ]
        poly(chest_plate, (74, 52, 82), True)
        poly(chest_plate, (88, 62, 96), False)
        line((chest_ht[0] + 0.6, chest_ht[1] - 1.5), (chest_ht[0] + 0.6, hip_ht[1] - 0.5), 1.3, (44, 28, 52), False)
        for ab_y in (0.4, 2.8, 5.2):
            line((chest_ht[0] - 3.6, chest_ht[1] + ab_y), (chest_ht[0] + 4.2, chest_ht[1] + ab_y), 1.1, (44, 28, 52), False)

        # Gola alta e ombreiras anatômicas
        collar_ht = [
            (chest_ht[0] - 5.6, chest_ht[1] - 1.4),
            (chest_ht[0] - 5.0, chest_ht[1] - 4.2),
            (chest_ht[0] + 5.0, chest_ht[1] - 4.2),
            (chest_ht[0] + 5.6, chest_ht[1] - 1.4),
        ]
        poly(collar_ht, (74, 52, 82), True)
        poly(collar_ht, (92, 65, 100), False)
        for s_sh in (-1.0, 1.0):
            sp_poly = [
                (chest_ht[0] + s_sh * 4.2, chest_ht[1] - 2.4),
                (chest_ht[0] + s_sh * 8.8, chest_ht[1] - 1.2),
                (chest_ht[0] + s_sh * 7.6, chest_ht[1] + 2.8),
                (chest_ht[0] + s_sh * 3.8, chest_ht[1] + 1.8),
            ]
            poly(sp_poly, (74, 52, 82), True)
            poly(sp_poly, (92, 65, 100), False)

        # Abas divididas do casaco com abertura central mostrando as pernas cinza-ardósia
        flap_b = [
            (hip_ht[0] - 6.8, hip_ht[1] + 0.8),
            (hip_ht[0] - 1.5, hip_ht[1] + 0.8),
            (hip_ht[0] - 2.8, hip_ht[1] + 17.5),
            (hip_ht[0] - 9.2, hip_ht[1] + 17.5),
        ]
        flap_f = [
            (hip_ht[0] + 1.8, hip_ht[1] + 0.8),
            (hip_ht[0] + 7.2, hip_ht[1] + 0.8),
            (hip_ht[0] + 9.6, hip_ht[1] + 18.0),
            (hip_ht[0] + 3.4, hip_ht[1] + 18.0),
        ]
        poly(flap_b, (64, 44, 72), True)
        poly(flap_b, (78, 54, 86), False)
        poly(flap_f, (74, 52, 82), True)
        poly(flap_f, (88, 62, 96), False)
        for fy_seg in (5.5, 10.5, 14.8):
            line((hip_ht[0] + 2.4, hip_ht[1] + fy_seg), (hip_ht[0] + 8.4, hip_ht[1] + fy_seg + 1.0), 1.1, (44, 28, 52), False)
            line((hip_ht[0] - 7.8, hip_ht[1] + fy_seg + 0.8), (hip_ht[0] - 2.2, hip_ht[1] + fy_seg), 1.1, (44, 28, 52), False)

        # Cinto azul-ardósia e fivela hexagonal amarela
        line(_add(hip_ht, (-7.2, -0.5)), _add(hip_ht, (7.2, -0.5)), 4.0, (74, 86, 100), True)
        line(_add(hip_ht, (-7.2, -0.5)), _add(hip_ht, (7.2, -0.5)), 3.2, (92, 106, 124), False)
        hex_buckle = [
            (hip_ht[0] - 0.2, hip_ht[1] - 2.8),
            (hip_ht[0] + 3.0, hip_ht[1] - 3.8),
            (hip_ht[0] + 6.0, hip_ht[1] - 2.8),
            (hip_ht[0] + 6.8, hip_ht[1] - 0.5),
            (hip_ht[0] + 6.0, hip_ht[1] + 1.8),
            (hip_ht[0] + 3.0, hip_ht[1] + 2.8),
            (hip_ht[0] - 0.2, hip_ht[1] + 1.8),
            (hip_ht[0] - 1.0, hip_ht[1] - 0.5),
        ]
        poly(hex_buckle, (152, 136, 24), True)
        poly(hex_buckle, (242, 224, 52), False)

        # Cotoveleiras, punhos e mãos do Hit
        for ak_h in ("f", "b"):
            ek_h, hk_h = J["e" + ak_h], J["h" + ak_h]
            circle(ek_h, 3.0, (74, 52, 82), True)
            circle(ek_h, 2.4, (88, 62, 96), False)
            line(_mix(ek_h, hk_h, 0.72), _mix(ek_h, hk_h, 0.90), 5.4, (74, 52, 82), True)
            line(_mix(ek_h, hk_h, 0.72), _mix(ek_h, hk_h, 0.90), 4.6, (88, 62, 96), False)
            circle(hk_h, pose.get("fist_" + ak_h, 3.4), skin, True)
            circle(hk_h, pose.get("fist_" + ak_h, 3.4), skin, False)

    if rig.get("aizen_tybw_attire"):
        hip_at, chest_at, head_at = J["hip"], J["chest"], J["head"]
        # Franja frontal longa e cabelo penteado para trás, como o Aizen de robe branco.
        line((head_at[0] + 4.0, head_at[1] - 6.8), (head_at[0] + 5.8, head_at[1] + 6.0), 2.0, (24, 16, 30), True)
        line((head_at[0] + 4.0, head_at[1] - 6.8), (head_at[0] + 5.8, head_at[1] + 6.0), 1.4, rig["hair"], False)
        line((head_at[0] - 5.8, head_at[1] - 7.0), (head_at[0] - 10.2, head_at[1] - 2.2), 2.6, _shade(rig["hair"], 0.85), True)
        line((head_at[0] - 5.8, head_at[1] - 7.0), (head_at[0] - 10.2, head_at[1] - 2.2), 1.9, rig["hair"], False)

        # Gola alta branca, mais rígida e aberta na frente.
        collar_at = [
            (chest_at[0] - 7.8, chest_at[1] + 1.2),
            (chest_at[0] - 9.0, chest_at[1] - 8.4),
            (chest_at[0] + 7.8, chest_at[1] - 8.4),
            (chest_at[0] + 8.6, chest_at[1] + 1.2),
        ]
        poly(collar_at, (242, 245, 250), True)
        poly(collar_at, (248, 250, 252), False)
        line((chest_at[0] - 8.0, chest_at[1] - 7.6), (chest_at[0] + 7.2, chest_at[1] - 7.6), 1.4, (34, 36, 48), False)
        # Robe branco em camadas, com abertura central mostrando a roupa interna.
        robe_back = [
            (chest_at[0] - 10.0, chest_at[1] - 2.2),
            (chest_at[0] + 9.0, chest_at[1] - 2.2),
            (hip_at[0] + 13.8, hip_at[1] + 22.0),
            (hip_at[0] - 14.8, hip_at[1] + 22.0),
        ]
        poly(robe_back, (238, 242, 247), True)
        poly(robe_back, (246, 248, 252), False)
        left_flap = [
            (chest_at[0] - 8.5, chest_at[1] - 1.0),
            (chest_at[0] - 1.0, chest_at[1] - 1.0),
            (hip_at[0] - 0.8, hip_at[1] + 20.5),
            (hip_at[0] - 12.8, hip_at[1] + 20.5),
        ]
        right_flap = [
            (chest_at[0] + 1.2, chest_at[1] - 1.0),
            (chest_at[0] + 8.0, chest_at[1] - 1.0),
            (hip_at[0] + 12.0, hip_at[1] + 20.5),
            (hip_at[0] + 0.6, hip_at[1] + 20.5),
        ]
        poly(left_flap, (244, 246, 249), True)
        poly(left_flap, (248, 250, 252), False)
        poly(right_flap, (240, 243, 248), True)
        poly(right_flap, (246, 248, 252), False)
        line((chest_at[0] - 8.0, chest_at[1] - 1.0), (hip_at[0] - 12.0, hip_at[1] + 19.4), 1.8, (34, 36, 48), False)
        line((chest_at[0] + 7.2, chest_at[1] - 1.0), (hip_at[0] + 11.2, hip_at[1] + 19.4), 1.8, (34, 36, 48), False)
        for off in (-6.0, -2.8, 0.2, 3.0, 6.2):
            line((hip_at[0] + off, hip_at[1] + 2.0), (hip_at[0] + off * 1.05, hip_at[1] + 18.5), 1.0, (206, 210, 218), False)

        # Faixa magenta/vinho na cintura e detalhe da bainha.
        line(_add(hip_at, (-8.8, -0.5)), _add(hip_at, (8.8, -0.5)), 5.6, (150, 36, 102), True)
        line(_add(hip_at, (-8.8, -0.5)), _add(hip_at, (8.8, -0.5)), 4.6, (176, 52, 120), False)
        line(_add(hip_at, (3.6, -3.2)), _add(hip_at, (6.8, -6.0)), 3.0, (56, 96, 62), True)
        line(_add(hip_at, (3.6, -3.2)), _add(hip_at, (6.8, -6.0)), 2.0, (92, 146, 92), False)

        # Zanpakutō na mão do Aizen.
        hf_at = J["hf"]
        sw_a_t = math.radians(pose.get("sword_angle", -46.0))
        sw_l_t = float(pose.get("sword_len", 44.0))
        sw_t_pt = (hf_at[0] + math.cos(sw_a_t) * sw_l_t, hf_at[1] + math.sin(sw_a_t) * sw_l_t)
        line(hf_at, sw_t_pt, 2.4, (224, 234, 248), True)
        line(hf_at, sw_t_pt, 2.0, (236, 244, 255), False)
        line((hf_at[0] - 2.0, hf_at[1]), (hf_at[0] + 2.2, hf_at[1]), 2.0, (214, 190, 86), False)
        if pose.get("sword_slash_arc"):
            arc_at = pose["sword_slash_arc"]
            r_at = min(38.0, float(pose.get("slash_radius", 28.0)))
            s_dir_at = float(pose.get("slash_dir_deg", 6.0))
            pts_at = []
            for k_at in range(-3, 4):
                ang_at = math.radians(s_dir_at + k_at * 14.0)
                pts_at.append(T((hf_at[0] + 4.0 + math.cos(ang_at) * r_at, hf_at[1] - 2.0 + math.sin(ang_at) * r_at)))
            if len(pts_at) >= 2:
                pygame.draw.lines(surf, arc_at, False, pts_at, max(2, int(round(3.5 * S))))
    if rig.get("ichigo_tybw_attire"):
        hip_it, chest_it, head_it = J["hip"], J["chest"], J["head"]
        # "Saia" / abas brancas do traje TYBW caindo ao redor da cintura e quadril
        skirt_l = [
            (hip_it[0] - 7.5, hip_it[1] - 0.5),
            (hip_it[0] - 2.0, hip_it[1] - 0.5),
            (hip_it[0] - 11.5, hip_it[1] + 18.5),
            (hip_it[0] - 15.5, hip_it[1] + 15.0),
        ]
        skirt_r = [
            (hip_it[0] + 2.0, hip_it[1] - 0.5),
            (hip_it[0] + 8.5, hip_it[1] - 0.5),
            (hip_it[0] + 13.5, hip_it[1] + 17.5),
            (hip_it[0] + 7.0, hip_it[1] + 19.5),
        ]
        poly(skirt_l, (238, 242, 248), True)
        poly(skirt_l, (248, 250, 255), False)
        poly(skirt_r, (238, 242, 248), True)
        poly(skirt_r, (248, 250, 255), False)
        line((hip_it[0] - 4.0, hip_it[1] + 1.0), (hip_it[0] - 11.0, hip_it[1] + 16.5), 1.4, (158, 168, 186), False)
        line((hip_it[0] + 4.5, hip_it[1] + 1.0), (hip_it[0] + 9.5, hip_it[1] + 17.0), 1.4, (158, 168, 186), False)

        # Ombreiras detalhadas com escamas/linhas avermelhadas e bordas
        for sx_d in (-1.0, 1.0):
            pad_it = [
                (chest_it[0] + sx_d * 8.2 - 5.2, chest_it[1] - 5.2),
                (chest_it[0] + sx_d * 8.2 + 5.2, chest_it[1] - 5.2),
                (chest_it[0] + sx_d * 10.5 + 3.8, chest_it[1] + 3.2),
                (chest_it[0] + sx_d * 7.2 - 3.8, chest_it[1] + 3.2),
            ]
            poly(pad_it, (176, 52, 40), True)
            poly(pad_it, (224, 96, 76), False)
            for row_i in range(-1, 2):
                py_s = chest_it[1] - 1.5 + row_i * 2.2
                line((chest_it[0] + sx_d * 5.8, py_s), (chest_it[0] + sx_d * 10.4, py_s + 0.8), 1.3, (242, 192, 132), False)

        # "X" branco bem marcado no peito
        line((chest_it[0] - 8.2, chest_it[1] - 3.2), (hip_it[0] + 6.5, hip_it[1] + 2.5), 4.6, (24, 24, 32), True)
        line((chest_it[0] + 8.2, chest_it[1] - 3.2), (hip_it[0] - 6.5, hip_it[1] + 2.5), 4.6, (24, 24, 32), True)
        line((chest_it[0] - 8.2, chest_it[1] - 3.2), (hip_it[0] + 6.5, hip_it[1] + 2.5), 3.4, (246, 248, 252), False)
        line((chest_it[0] + 8.2, chest_it[1] - 3.2), (hip_it[0] - 6.5, hip_it[1] + 2.5), 3.4, (246, 248, 252), False)

        # Faixa branca na cintura
        line(_add(hip_it, (-8.5, -0.5)), _add(hip_it, (8.5, -0.5)), 4.6, (238, 242, 248), True)
        line(_add(hip_it, (-8.5, -0.5)), _add(hip_it, (8.5, -0.5)), 3.8, (248, 250, 255), False)

        # Zanpakutō dupla detalhada na mão: lâmina maior (Zangetsu principal escura com recorte e faixa clara) + lâmina menor
        hf_it = J["hf"]
        hb_it = J["hb"]
        sw_ang_i = math.radians(pose.get("sword_angle", -34.0))
        sw_len_i = float(pose.get("sword_len", 54.0))
        dx_i, dy_i = math.cos(sw_ang_i), math.sin(sw_ang_i)
        px_i, py_i = -dy_i, dx_i

        grip_a = (hf_it[0] - dx_i * 8.0, hf_it[1] - dy_i * 8.0)
        tip_i = (hf_it[0] + dx_i * sw_len_i, hf_it[1] + dy_i * sw_len_i)
        mid_i = (hf_it[0] + dx_i * (sw_len_i * 0.52), hf_it[1] + dy_i * (sw_len_i * 0.52))
        line(grip_a, hf_it, 3.2, (36, 40, 48), True)

        blade_big = [
            (hf_it[0] + px_i * 2.5, hf_it[1] + py_i * 2.5),
            (mid_i[0] + px_i * 6.5, mid_i[1] + py_i * 6.5),
            tip_i,
            (mid_i[0] - px_i * 3.5, mid_i[1] - py_i * 3.5),
            (hf_it[0] - px_i * 2.5, hf_it[1] - py_i * 2.5),
        ]
        poly(blade_big, (34, 36, 42), True)
        poly(blade_big, (48, 50, 58), False)
        stripe_a = (hf_it[0] + dx_i * (sw_len_i * 0.62) + px_i * 4.5, hf_it[1] + dy_i * (sw_len_i * 0.62) + py_i * 4.5)
        stripe_b = (hf_it[0] + dx_i * (sw_len_i * 0.62) - px_i * 3.0, hf_it[1] + dy_i * (sw_len_i * 0.62) - py_i * 3.0)
        line(stripe_a, stripe_b, 2.2, (236, 240, 246), False)

        sub_tip = (hb_it[0] + dx_i * 26.0, hb_it[1] + dy_i * 26.0 - 4.0)
        vx, vy = sub_tip[0]-hb_it[0], sub_tip[1]-hb_it[1]
        u = max(0., min(1., ((head_it[0]-hb_it[0])*vx+(head_it[1]-hb_it[1])*vy)/max(1.,vx*vx+vy*vy)))
        if math.hypot(hb_it[0]+u*vx-head_it[0], hb_it[1]+u*vy-head_it[1]) < 12.0:
            sub_tip = (hb_it[0]-20., hb_it[1]+15.)
        # Zangetsu menor: lâmina escura, sem a linha branca sobre o rosto.
        svx, svy = sub_tip[0]-hb_it[0], sub_tip[1]-hb_it[1]
        sl = max(1.,math.hypot(svx,svy)); nx,ny=-svy/sl,svx/sl
        small_blade=[(hb_it[0]+nx*2,hb_it[1]+ny*2), (hb_it[0]+svx*.65+nx*3,hb_it[1]+svy*.65+ny*3),sub_tip,(hb_it[0]-nx*2,hb_it[1]-ny*2)]
        poly(small_blade,(34,36,42),True);poly(small_blade,(52,54,63),False)

        # Rastros acoplados diretamente ao movimento real da lâmina/mão (sem flutuar longe do personagem)
        if pose.get("sword_slash_arc"):
            arc_at = pose["sword_slash_arc"]
            r_at = min(36.0, float(pose.get("slash_radius", 28.0)))
            s_dir_at = float(pose.get("slash_dir_deg", 6.0))
            pts_at = []
            for k_at in range(-3, 4):
                ang_at = math.radians(s_dir_at + k_at * 13.0)
                pts_at.append(T((hf_it[0] + math.cos(ang_at) * r_at, hf_it[1] + math.sin(ang_at) * r_at)))
            if len(pts_at) >= 2:
                pygame.draw.lines(surf, (245, 250, 255), False, pts_at, max(2, int(round(4.4 * S))))
                pygame.draw.lines(surf, arc_at, False, pts_at, max(2, int(round(3.0 * S))))
            if pose.get("cross_slash_x"):
                pts_x2 = []
                for k_at in range(-3, 4):
                    ang_x = math.radians(-s_dir_at + k_at * 13.0)
                    pts_x2.append(T((hb_it[0] + math.cos(ang_x) * r_at, hb_it[1] + math.sin(ang_x) * r_at)))
                if len(pts_x2) >= 2:
                    pygame.draw.lines(surf, (245, 250, 255), False, pts_x2, max(2, int(round(4.4 * S))))
                    pygame.draw.lines(surf, arc_at, False, pts_x2, max(2, int(round(3.0 * S))))

        # Horn of Salvation temporário durante o ataque I + L (volta ao normal quando o ataque termina)
        if pose.get("horn_of_salvation"):
            horn_pts = [
                (head_it[0] - 5.5, head_it[1] - 7.5),
                (head_it[0] - 13.5, head_it[1] - 14.5),
                (head_it[0] - 16.5, head_it[1] - 8.5),
                (head_it[0] - 11.5, head_it[1] - 3.5),
                (head_it[0] - 6.5, head_it[1] - 5.0),
            ]
            poly(horn_pts, (232, 238, 248), True)
            poly(horn_pts, (248, 252, 255), False)
            line((head_it[0] + 2.5, head_it[1] - 3.0), (head_it[0] + 4.8, head_it[1] + 5.5), 2.2, (16, 14, 22), True)
            line((head_it[0] + 5.2, head_it[1] - 2.0), (head_it[0] + 6.8, head_it[1] + 4.5), 1.8, (16, 14, 22), True)
            circle((head_it[0] + 4.8, head_it[1] + 0.5), 2.2, (255, 204, 48), True)
            circle((head_it[0] + 4.8, head_it[1] + 0.5), 1.5, (255, 238, 120), False)
            circle(tip_i, 12.0, (36, 178, 255), True)
            circle(tip_i, 7.5, (14, 14, 22), False)
    if rig.get("rukia_attire"):
        hip_rk, chest_rk, head_rk, sh_rk = J["hip"], J["chest"], J["head"], J["sh"]

        if not pose.get("rukia_bankai_form"):
            # Franja curta apenas até a altura dos olhos + mechas laterais e pontas atrás (conforme imagem 338950.jpg)
            bob_pts = [
                (head_rk[0] - 11.5, head_rk[1] + 4.5),
                (head_rk[0] - 10.5, head_rk[1] - 3.5),
                (head_rk[0] - 7.0, head_rk[1] - 10.5),
                (head_rk[0] + 1.0, head_rk[1] - 11.5),
                (head_rk[0] + 8.0, head_rk[1] - 8.0),
                (head_rk[0] + 9.2, head_rk[1] - 0.5),
                (head_rk[0] + 6.5, head_rk[1] + 0.5),
                (head_rk[0] + 2.5, head_rk[1] - 1.0),
                (head_rk[0] - 3.0, head_rk[1] - 1.0),
            ]
            poly(bob_pts, rig["hair"], True)
            poly(bob_pts, _shade(rig["hair"], 1.12), False)
            # Franja frontal parando exatamente na altura dos olhos (head_rk[1] + 0.5)
            line((head_rk[0] + 3.4, head_rk[1] - 5.5), (head_rk[0] + 5.2, head_rk[1] + 0.5), 1.7, (18, 20, 34), True)
            line((head_rk[0] + 3.4, head_rk[1] - 5.5), (head_rk[0] + 5.2, head_rk[1] + 0.5), 1.2, _shade(rig["hair"], 1.15), False)
            # Pontas discretas atrás do pescoço
            line((head_rk[0] - 6.5, head_rk[1] - 1.5), (head_rk[0] - 13.0, head_rk[1] + 6.5), 2.0, (18, 20, 34), True)
            line((head_rk[0] - 6.5, head_rk[1] - 1.5), (head_rk[0] - 13.0, head_rk[1] + 6.5), 1.4, rig["hair"], False)

            # Saia preta (Hakama) ampla com dobras verticais suaves
            skirt_full = [
                (hip_rk[0] - 9.0, hip_rk[1] + 0.5),
                (hip_rk[0] + 9.0, hip_rk[1] + 0.5),
                (hip_rk[0] + 15.0, hip_rk[1] + 28.0),
                (hip_rk[0] - 16.0, hip_rk[1] + 28.0),
            ]
            poly(skirt_full, (24, 26, 38), True)
            poly(skirt_full, (28, 30, 44), False)
            for fold_dx, fold_bot in ((-7.5, 25.0), (-1.5, 27.0), (5.0, 26.0), (10.5, 24.0)):
                line((hip_rk[0] + fold_dx * 0.5, hip_rk[1] + 2.0), (hip_rk[0] + fold_dx, hip_rk[1] + fold_bot), 1.4, (44, 48, 68), False)

            # Cachecol / faixa branca mais baixa ao redor do pescoço e ombros com dobras
            scarf_pts = [
                (chest_rk[0] - 10.5, chest_rk[1] + 1.5),
                (chest_rk[0] - 6.5, chest_rk[1] - 2.5),
                (chest_rk[0] + 6.5, chest_rk[1] - 2.5),
                (chest_rk[0] + 11.0, chest_rk[1] + 2.0),
                (chest_rk[0] + 9.5, chest_rk[1] + 8.2),
                (chest_rk[0] - 1.0, chest_rk[1] + 6.8),
                (chest_rk[0] - 10.5, chest_rk[1] + 8.0),
            ]
            poly(scarf_pts, (232, 240, 250), True)
            poly(scarf_pts, (246, 250, 255), False)
            line((chest_rk[0] - 8.5, chest_rk[1] + 4.2), (chest_rk[0] + 8.8, chest_rk[1] + 4.8), 1.8, (175, 198, 224), False)
            # Detalhe da gola interna branca no decote
            line((chest_rk[0] - 2.5, chest_rk[1] - 5.0), (chest_rk[0] + 0.5, chest_rk[1] + 2.5), 1.5, (245, 248, 252), False)
            line((chest_rk[0] + 3.5, chest_rk[1] - 5.0), (chest_rk[0] + 0.5, chest_rk[1] + 2.5), 1.5, (245, 248, 252), False)

            # Detalhes na manga / braço (insígnia da 13ª Divisão no ombro e manga branca interna)
            badge_pts = [
                (sh_rk[0] - 8.5, sh_rk[1] - 2.5),
                (sh_rk[0] - 3.5, sh_rk[1] - 2.5),
                (sh_rk[0] - 3.5, sh_rk[1] + 3.5),
                (sh_rk[0] - 8.5, sh_rk[1] + 3.5),
            ]
            poly(badge_pts, (72, 168, 178), True)
            poly(badge_pts, (120, 218, 224), False)
            line((J["ef"][0], J["ef"][1]), (J["hf"][0], J["hf"][1]), 4.2, (242, 246, 252), False)

            # Faixa branca na cintura com laço/nó frontal
            line(_add(hip_rk, (-8.5, 0.2)), _add(hip_rk, (8.5, 0.2)), 4.2, (236, 242, 250), True)
            line(_add(hip_rk, (-8.5, 0.2)), _add(hip_rk, (8.5, 0.2)), 3.2, (248, 251, 255), False)
            bow_l = [(hip_rk[0] + 1.5, hip_rk[1] + 0.5), (hip_rk[0] - 3.0, hip_rk[1] + 5.5), (hip_rk[0] + 1.0, hip_rk[1] + 6.5)]
            bow_r = [(hip_rk[0] + 2.5, hip_rk[1] + 0.5), (hip_rk[0] + 6.5, hip_rk[1] + 5.5), (hip_rk[0] + 2.5, hip_rk[1] + 6.5)]
            poly(bow_l, (246, 250, 255), True)
            poly(bow_r, (246, 250, 255), True)

        # Sode no Shirayuki (espada) SEMPRE na mão da Rukia (nunca na bainha)
        hf_rk = J["hf"]
        sw_ang_r = math.radians(pose.get("sword_angle", -38.0))
        sw_len_r = float(pose.get("sword_len", 46.0))
        sw_tip_r = (hf_rk[0] + math.cos(sw_ang_r) * sw_len_r, hf_rk[1] + math.sin(sw_ang_r) * sw_len_r)
        line((hf_rk[0] - math.cos(sw_ang_r) * 6.0, hf_rk[1] - math.sin(sw_ang_r) * 6.0), hf_rk, 2.8, (218, 194, 96), True)
        line(hf_rk, sw_tip_r, 2.6, (165, 220, 250), True)
        line(hf_rk, sw_tip_r, 1.8, (248, 252, 255), False)
        if pose.get("sword_slash_arc"):
            arc_rk = pose["sword_slash_arc"]
            r_rk = min(36.0, float(pose.get("slash_radius", 28.0)))
            s_dir_rk = float(pose.get("slash_dir_deg", 4.0))
            pts_rk = []
            for k_rk in range(-3, 4):
                ang_rk = math.radians(s_dir_rk + k_rk * 13.0)
                pts_rk.append(T((hf_rk[0] + math.cos(ang_rk) * r_rk, hf_rk[1] + math.sin(ang_rk) * r_rk)))
            if len(pts_rk) >= 2:
                pygame.draw.lines(surf, (248, 252, 255), False, pts_rk, max(2, int(round(4.0 * S))))
                pygame.draw.lines(surf, arc_rk, False, pts_rk, max(2, int(round(2.6 * S))))
    if rig.get("ulquiorra_attire"):
        hip_uq, chest_uq, head_uq, sh_uq = J["hip"], J["chest"], J["head"], J["sh"]
        se_active = bool(pose.get("ulquiorra_segunda_etapa") or pose.get("ulquiorra_se_permanent"))

        if not se_active:
            # Traje branco menos quadrado e mais contornado (casaco acinturado + abertura inferior + dobras naturais)
            coat_uq = [
                (chest_uq[0] - 8.2, chest_uq[1] - 5.5),
                (chest_uq[0] + 7.8, chest_uq[1] - 5.5),
                (hip_uq[0] + 7.2, hip_uq[1] + 1.0),
                (hip_uq[0] + 12.2, hip_uq[1] + 22.5),
                (hip_uq[0] + 2.5, hip_uq[1] + 16.0),
                (hip_uq[0] - 3.5, hip_uq[1] + 22.5),
                (hip_uq[0] - 13.0, hip_uq[1] + 22.0),
                (hip_uq[0] - 7.5, hip_uq[1] + 1.0),
            ]
            poly(coat_uq, (238, 242, 248), True)
            poly(coat_uq, (246, 249, 253), False)
            # Linha central e dobras suaves do traje
            line((chest_uq[0] + 1.2, chest_uq[1] - 4.8), (hip_uq[0] + 1.2, hip_uq[1] + 14.0), 1.3, (46, 50, 66), False)
            line((hip_uq[0] - 5.0, hip_uq[1] + 2.5), (hip_uq[0] - 8.0, hip_uq[1] + 19.5), 1.3, (162, 172, 190), False)
            line((hip_uq[0] + 6.0, hip_uq[1] + 2.5), (hip_uq[0] + 8.8, hip_uq[1] + 19.5), 1.3, (162, 172, 190), False)
            # Buraco negro na base do pescoço/peito
            circle((chest_uq[0] + 1.0, chest_uq[1] - 2.2), 2.4, (18, 18, 26), True)

            # Faixa negra na cintura + fita negra esvoaçante mais fina e elegante atrás
            line(_add(hip_uq, (-7.8, -0.5)), _add(hip_uq, (7.8, -0.5)), 4.0, (22, 24, 34), True)
            line(_add(hip_uq, (-7.8, -0.5)), _add(hip_uq, (7.8, -0.5)), 3.0, (30, 32, 46), False)
            tail_uq = [
                (hip_uq[0] - 4.5, hip_uq[1] + 0.5),
                (hip_uq[0] - 15.5, hip_uq[1] + 12.0),
                (hip_uq[0] - 11.0, hip_uq[1] + 22.0),
                (hip_uq[0] - 2.5, hip_uq[1] + 10.5),
            ]
            poly(tail_uq, (20, 22, 32), True)
            poly(tail_uq, (32, 34, 48), False)

            # Cabeça branca + cabelo escuro
            circle(head_uq, HEADR, (238, 242, 248), True)
            circle(head_uq, HEADR, (244, 248, 252), False)
            hair_uq = HAIR.get("ulquiorra") or HAIR["aizen"]
            poly([(head_uq[0] + px, head_uq[1] + py) for px, py in hair_uq], (22, 24, 34), True)
            poly([(head_uq[0] + px, head_uq[1] + py) for px, py in hair_uq], (32, 34, 48), False)

            # Meia-máscara Hollow branca com parte superior estendida um pouco para a direita e chifre
            mask_uq = [
                (head_uq[0] + 2.2, head_uq[1] - 9.2),
                (head_uq[0] - 8.8, head_uq[1] - 6.8),
                (head_uq[0] - 9.2, head_uq[1] + 2.0),
                (head_uq[0] - 3.2, head_uq[1] + 6.8),
                (head_uq[0] - 0.5, head_uq[1] + 0.5),
            ]
            poly(mask_uq, (234, 238, 244), True)
            poly(mask_uq, (248, 250, 254), False)
            for rib_y in (0.5, 2.8, 5.0):
                line((head_uq[0] - 8.4, head_uq[1] + rib_y), (head_uq[0] - 4.4, head_uq[1] + rib_y + 0.6), 1.2, (148, 156, 170), False)
            horn_uq = [
                (head_uq[0] - 5.5, head_uq[1] - 7.0),
                (head_uq[0] - 12.2, head_uq[1] - 16.5),
                (head_uq[0] - 8.0, head_uq[1] - 14.2),
                (head_uq[0] - 3.2, head_uq[1] - 7.5),
            ]
            poly(horn_uq, (238, 242, 248), True)
            poly(horn_uq, (250, 252, 255), False)

            # Olho verde e marcas verdes bem finas e curtas embaixo do olho
            pygame.draw.line(surf, (56, 224, 134), T((head_uq[0] + 3.4, head_uq[1] + 0.5)), T((head_uq[0] + 6.2, head_uq[1] + 0.5)), max(1, int(round(1.6 * S))))
            pygame.draw.line(surf, (56, 224, 134), T((head_uq[0] + 3.6, head_uq[1] + 1.4)), T((head_uq[0] + 3.4, head_uq[1] + 4.4)), max(1, int(round(1.1 * S))))
            pygame.draw.line(surf, (56, 224, 134), T((head_uq[0] + 5.8, head_uq[1] + 1.4)), T((head_uq[0] + 5.6, head_uq[1] + 4.2)), max(1, int(round(1.1 * S))))

            # Espada empunhada diretamente na mão do Ulquiorra (nunca na bainha)
            hf_uq = J["hf"]
            hb_uq = J["hb"]
            sw_ang_u = math.radians(pose.get("sword_angle", -34.0))
            sw_len_u = float(pose.get("sword_len", 48.0))
            sw_tip_u = (hf_uq[0] + math.cos(sw_ang_u) * sw_len_u, hf_uq[1] + math.sin(sw_ang_u) * sw_len_u)
            line((hf_uq[0] - math.cos(sw_ang_u) * 8.0, hf_uq[1] - math.sin(sw_ang_u) * 8.0), hf_uq, 3.0, (54, 168, 138), True)
            line((hf_uq[0] - math.cos(sw_ang_u) * 8.0, hf_uq[1] - math.sin(sw_ang_u) * 8.0), hf_uq, 2.0, (86, 214, 174), False)
            line(hf_uq, sw_tip_u, 2.6, (206, 228, 240), True)
            line(hf_uq, sw_tip_u, 1.8, (244, 252, 255), False)
            # Mãos bem visíveis em ambas as mãos
            circle(hf_uq, 3.0, (238, 242, 248), True)
            circle(hf_uq, 2.3, (246, 249, 253), False)
            circle(hb_uq, 2.8, (226, 232, 240), True)
            circle(hb_uq, 2.1, (238, 242, 248), False)

            if pose.get("sword_slash_arc"):
                arc_uq = pose["sword_slash_arc"]
                r_uq = min(36.0, float(pose.get("slash_radius", 28.0)))
                s_dir_uq = float(pose.get("slash_dir_deg", 6.0))
                pts_uq = []
                for k_uq in range(-3, 4):
                    ang_uq = math.radians(s_dir_uq + k_uq * 13.0)
                    pts_uq.append(T((hf_uq[0] + math.cos(ang_uq) * r_uq, hf_uq[1] + math.sin(ang_uq) * r_uq)))
                if len(pts_uq) >= 2:
                    pygame.draw.lines(surf, (238, 255, 246), False, pts_uq, max(2, int(round(4.0 * S))))
                    pygame.draw.lines(surf, arc_uq, False, pts_uq, max(2, int(round(2.8 * S))))
        else:
            # Segunda Etapa detalhada (conforme imagem 3467c9.jpg) - cabelo longo, asas superiores e inferiores, chifres longos e raios
            # 1) Asas inferiores / plumas escuras longas descendo ao redor das pernas
            for side_l, sign_l in (("left", -1.0), ("right", 1.0)):
                low_wing = [
                    (hip_uq[0] + sign_l * 4.5, hip_uq[1] + 2.0),
                    (hip_uq[0] + sign_l * 19.5, hip_uq[1] + 11.0),
                    (hip_uq[0] + sign_l * 23.0, hip_uq[1] + 25.0),
                    (hip_uq[0] + sign_l * 15.0, hip_uq[1] + 33.0),
                    (hip_uq[0] + sign_l * 7.0, hip_uq[1] + 18.0),
                ]
                poly(low_wing, (18, 20, 28), True)
                poly(low_wing, (32, 36, 48), False)
                line((hip_uq[0] + sign_l * 6.0, hip_uq[1] + 5.0), (hip_uq[0] + sign_l * 17.5, hip_uq[1] + 27.0), 1.4, (54, 60, 78), False)

            # 2) Asas superiores grandes com penas/pontas escuras nos ombros e bordas
            wing_l = [
                (chest_uq[0] - 4.0, chest_uq[1] - 3.0),
                (chest_uq[0] - 18.0, chest_uq[1] - 12.0),
                (chest_uq[0] - 31.0, chest_uq[1] - 28.0),
                (chest_uq[0] - 35.0, chest_uq[1] - 6.0),
                (hip_uq[0] - 25.0, hip_uq[1] + 18.0),
                (hip_uq[0] - 7.0, hip_uq[1] + 6.0),
            ]
            wing_r = [
                (chest_uq[0] + 4.0, chest_uq[1] - 3.0),
                (chest_uq[0] + 16.0, chest_uq[1] - 11.0),
                (chest_uq[0] + 26.0, chest_uq[1] - 26.0),
                (chest_uq[0] + 30.0, chest_uq[1] - 5.0),
                (hip_uq[0] + 20.0, hip_uq[1] + 17.0),
                (hip_uq[0] + 6.0, hip_uq[1] + 6.0),
            ]
            poly(wing_l, (16, 18, 26), True)
            poly(wing_l, (30, 34, 46), False)
            poly(wing_r, (16, 18, 26), True)
            poly(wing_r, (30, 34, 46), False)
            # Detalhes de penas/espinhos escuros nas asas superiores
            for sp_ang, sp_len in ((-145, 11.0), (-125, 13.0), (-165, 10.0), (-35, 11.0), (-55, 13.0)):
                rad_s = math.radians(sp_ang)
                p_base_s = (chest_uq[0] - 4.0 if sp_ang < -90 else chest_uq[0] + 4.0, chest_uq[1] - 2.0)
                p_tip_s = (p_base_s[0] + math.cos(rad_s) * sp_len, p_base_s[1] + math.sin(rad_s) * sp_len)
                line(p_base_s, p_tip_s, 1.8, (14, 16, 24), True)
                line(p_base_s, p_tip_s, 1.2, (48, 54, 72), False)

            # 3) Tronco branco com buraco no peito e faixa negra descendo até a parte inferior negra
            torso_se = [
                (chest_uq[0] - 8.5, chest_uq[1] - 4.0),
                (chest_uq[0] + 8.5, chest_uq[1] - 4.0),
                (hip_uq[0] + 7.5, hip_uq[1] + 6.0),
                (hip_uq[0] - 7.5, hip_uq[1] + 6.0),
            ]
            poly(torso_se, (238, 242, 248), True)
            poly(torso_se, (246, 249, 253), False)
            circle((chest_uq[0] + 1.0, chest_uq[1] + 2.5), 3.6, (14, 14, 20), True)
            line((chest_uq[0] + 1.0, chest_uq[1] + 5.5), (hip_uq[0] + 1.5, hip_uq[1] + 14.0), 3.2, (16, 16, 24), True)

            lower_se = [
                (hip_uq[0] - 8.0, hip_uq[1] + 3.0),
                (hip_uq[0] + 8.0, hip_uq[1] + 3.0),
                (J["kf"][0] + 4.5, J["kf"][1]),
                (J["af"][0] + 4.0, J["af"][1]),
                (J["ab"][0] - 4.0, J["ab"][1]),
                (J["kb"][0] - 4.5, J["kb"][1]),
            ]
            poly(lower_se, (18, 18, 26), True)
            poly(lower_se, (26, 26, 38), False)

            for arm_h, arm_e in ((J["hf"], J["ef"]), (J["hb"], J["eb"])):
                line(sh_uq, arm_e, 5.2, (24, 24, 34), True)
                line(arm_e, arm_h, 4.6, (24, 24, 34), True)
                circle(arm_h, 3.4, (28, 28, 40), True)
                circle(arm_h, 2.5, (62, 236, 142), False)

            # 4) Cabelo da Segunda Etapa ajustado (conforme imagem 34d423.jpg: mechas repicadas nos ombros e franja em V entre os olhos)
            long_hair_se = [
                (head_uq[0] - 12.5, head_uq[1] + 12.5),
                (head_uq[0] - 11.2, head_uq[1] - 3.5),
                (head_uq[0] - 7.5, head_uq[1] - 11.0),
                (head_uq[0] + 1.5, head_uq[1] - 11.5),
                (head_uq[0] + 8.5, head_uq[1] - 8.5),
                (head_uq[0] + 10.2, head_uq[1] + 9.5),
                (head_uq[0] + 7.2, head_uq[1] + 11.5),
                (head_uq[0] + 6.4, head_uq[1] - 0.5),
                (head_uq[0] + 4.8, head_uq[1] + 1.2),
                (head_uq[0] + 3.2, head_uq[1] - 1.2),
                (head_uq[0] + 1.5, head_uq[1] + 0.8),
                (head_uq[0] - 0.5, head_uq[1] - 1.5),
                (head_uq[0] - 4.2, head_uq[1] - 0.5),
                (head_uq[0] - 7.5, head_uq[1] + 11.5),
            ]
            poly(long_hair_se, (20, 22, 32), True)
            poly(long_hair_se, (38, 42, 58), False)
            # Pontas laterais repicadas do cabelo da Segunda Etapa
            for sp_poly in (
                [(head_uq[0] - 10.0, head_uq[1] + 3.0), (head_uq[0] - 15.0, head_uq[1] + 8.0), (head_uq[0] - 9.0, head_uq[1] + 9.0)],
                [(head_uq[0] + 8.5, head_uq[1] + 2.0), (head_uq[0] + 13.0, head_uq[1] + 6.5), (head_uq[0] + 7.5, head_uq[1] + 7.5)],
            ):
                poly(sp_poly, (20, 22, 32), True)
                poly(sp_poly, (38, 42, 58), False)

            # 5) Cabeça + dois chifres longos e curvos + franja repicada + marcas verdes sob os olhos
            circle(head_uq, HEADR, (238, 242, 248), True)
            circle(head_uq, HEADR, (244, 248, 252), False)
            # Franja repicada cobrindo a testa e base dos chifres até a linha dos olhos
            brow_fill = [
                (head_uq[0] - 7.5, head_uq[1] - 9.2),
                (head_uq[0] + 7.5, head_uq[1] - 9.2),
                (head_uq[0] + 8.0, head_uq[1] + 0.4),
                (head_uq[0] + 5.8, head_uq[1] - 1.0),
                (head_uq[0] + 4.4, head_uq[1] + 1.2),
                (head_uq[0] + 2.6, head_uq[1] - 1.0),
                (head_uq[0] + 0.8, head_uq[1] + 0.6),
                (head_uq[0] - 2.2, head_uq[1] - 1.2),
                (head_uq[0] - 6.8, head_uq[1] + 0.2),
            ]
            poly(brow_fill, (20, 22, 32), True)
            poly(brow_fill, (38, 42, 58), False)
            line((head_uq[0] - 2.0, head_uq[1] - 7.5), (head_uq[0] - 5.5, head_uq[1] - 2.5), 1.2, (56, 62, 82), False)
            line((head_uq[0] + 2.2, head_uq[1] - 7.5), (head_uq[0] + 5.2, head_uq[1] - 2.5), 1.2, (56, 62, 82), False)

            horn_l = [
                (head_uq[0] - 4.5, head_uq[1] - 7.5),
                (head_uq[0] - 11.5, head_uq[1] - 22.0),
                (head_uq[0] - 7.5, head_uq[1] - 23.5),
                (head_uq[0] - 2.0, head_uq[1] - 8.5),
            ]
            horn_r = [
                (head_uq[0] + 4.5, head_uq[1] - 7.5),
                (head_uq[0] + 12.5, head_uq[1] - 22.0),
                (head_uq[0] + 8.5, head_uq[1] - 23.5),
                (head_uq[0] + 2.0, head_uq[1] - 8.5),
            ]
            poly(horn_l, (238, 242, 248), True)
            poly(horn_l, (252, 254, 255), False)
            poly(horn_r, (238, 242, 248), True)
            poly(horn_r, (252, 254, 255), False)
            line((head_uq[0] - 4.5, head_uq[1] - 8.5), (head_uq[0] - 9.2, head_uq[1] - 21.0), 1.2, (165, 198, 224), False)
            line((head_uq[0] + 4.5, head_uq[1] - 8.5), (head_uq[0] + 10.2, head_uq[1] - 21.0), 1.2, (165, 198, 224), False)

            pygame.draw.line(surf, (56, 224, 134), T((head_uq[0] + 3.6, head_uq[1] + 1.4)), T((head_uq[0] + 3.4, head_uq[1] + 4.4)), max(1, int(round(1.1 * S))))
            pygame.draw.line(surf, (56, 224, 134), T((head_uq[0] + 5.8, head_uq[1] + 1.4)), T((head_uq[0] + 5.6, head_uq[1] + 4.2)), max(1, int(round(1.1 * S))))
            pygame.draw.line(surf, (64, 242, 142), T((head_uq[0] + 3.0, head_uq[1] + 0.5)), T((head_uq[0] + 6.6, head_uq[1] + 0.5)), max(1, int(round(1.9 * S))))

            # 6) Raios / faíscas elétricas verdes e brancas ao redor da Segunda Etapa
            bolt_chains = [
                [(head_uq[0] - 10.0, head_uq[1] - 18.0), (head_uq[0] - 16.0, head_uq[1] - 12.0), (head_uq[0] - 12.0, head_uq[1] - 6.0)],
                [(head_uq[0] + 11.0, head_uq[1] - 18.0), (head_uq[0] + 17.0, head_uq[1] - 11.0), (head_uq[0] + 13.0, head_uq[1] - 4.0)],
                [(J["hf"][0] + 2.0, J["hf"][1] - 4.0), (J["hf"][0] + 10.0, J["hf"][1] - 10.0), (J["hf"][0] + 14.0, J["hf"][1] - 2.0)],
            ]
            for b_pts in bolt_chains:
                pygame.draw.lines(surf, (68, 245, 148), False, [T(pt) for pt in b_pts], max(2, int(round(2.4 * S))))
                pygame.draw.lines(surf, (235, 255, 244), False, [T(pt) for pt in b_pts], max(1, int(round(1.2 * S))))
    if rig.get("gon_attire"):
        hip_gn, chest_gn = J["hip"], J["chest"]
        if rig.get("adult_gon"):
        # Cabelo negro gigante ondulado + aura sombria/vermelho-escura nas costas (conforme segunda imagem do Gon)
            head_gn = J["head"]
            hair_swirl = [
                (head_gn[0] - 4, head_gn[1] - 8),
                (-18, head_gn[1] - 32),
                (-28, head_gn[1] - 58),
                (-12, head_gn[1] - 78),
                (14, head_gn[1] - 74),
                (26, head_gn[1] - 48),
                (18, head_gn[1] - 20),
                (8, head_gn[1] - 6),
            ]
            poly(hair_swirl, (16, 14, 22), True)
            poly(hair_swirl, (16, 14, 22), False)
            # Faixas/raios de aura preta com borda avermelhada ao redor do corpo
            for k_rg in range(5):
                ang_rg = math.radians(-165 + k_rg * 62)
                r1_g = (hip_gn[0] + math.cos(ang_rg) * 18.0, hip_gn[1] - 18.0 + math.sin(ang_rg) * 24.0)
                r2_g = (r1_g[0] + math.cos(ang_rg - 0.35) * 18.0, r1_g[1] + math.sin(ang_rg - 0.35) * 16.0)
                line(r1_g, r2_g, 4.2, (165, 35, 55), True)
                line(r1_g, r2_g, 3.0, (14, 12, 20), False)
        else:
            # Detalhes da jaqueta verde com borda laranja do Gon (primeira imagem)
            line(_add(hip_gn, (-7, 0)), _add(hip_gn, (7, 0)), 4.5, (32, 34, 42), True)
            line(_add(hip_gn, (-7, 0)), _add(hip_gn, (7, 0)), 4.5, (32, 34, 42), False)
            line(_add(chest_gn, (-4, -3)), _add(hip_gn, (3, 1)), 2.2, (232, 108, 36), False)
    if pose.get("nen_fist") or pose.get("nen_charge"):
        hf_n = J["hf"]
        nr = float(pose.get("nen_fist", pose.get("nen_charge", 6.5)))
        nen_col = (245, 225, 70) if not rig.get("adult_gon") else (255, 110, 65)
        nen_core = (255, 255, 210)
        tp_n = T(hf_n)
        pygame.draw.circle(surf, nen_col, tp_n, max(2, int(round((nr + 2.5) * S))))
        pygame.draw.circle(surf, nen_core, tp_n, max(1, int(round(nr * S))))
        for k_sp in range(5):
            ang_s = math.radians(k_sp * 72 + 20)
            p_s1 = (hf_n[0] + math.cos(ang_s) * (nr + 1.5), hf_n[1] + math.sin(ang_s) * (nr + 1.5))
            p_s2 = (hf_n[0] + math.cos(ang_s) * (nr + 7.5), hf_n[1] + math.sin(ang_s) * (nr + 7.5))
            pygame.draw.line(surf, nen_col, T(p_s1), T(p_s2), max(1, int(round(1.6 * S))))
    if pose.get("nen_blade"):
        hf_b = J["hf"]
        ang_b = math.radians(pose.get("nen_blade_angle", -12.0))
        len_b = float(pose.get("nen_blade_len", 34.0))
        tip_b = (hf_b[0] + math.cos(ang_b) * len_b, hf_b[1] + math.sin(ang_b) * len_b)
        perp_b = (-math.sin(ang_b) * 5.5, math.cos(ang_b) * 5.5)
        b_poly = [
            (hf_b[0] + perp_b[0] * 0.4, hf_b[1] + perp_b[1] * 0.4),
            (tip_b[0] + perp_b[0], tip_b[1] + perp_b[1]),
            tip_b,
            (tip_b[0] - perp_b[0], tip_b[1] - perp_b[1]),
            (hf_b[0] - perp_b[0] * 0.4, hf_b[1] - perp_b[1] * 0.4),
        ]
        poly(b_poly, (245, 215, 55), True)
        poly(b_poly, (255, 252, 210), False)
    if pose.get("nen_orb"):
        hf_o = J["hf"]
        orad = float(pose.get("nen_orb", 7.5))
        tp_o = T(hf_o)
        pygame.draw.circle(surf, (245, 215, 55), tp_o, max(2, int(round((orad + 2.5) * S))))
        pygame.draw.circle(surf, (255, 252, 210), tp_o, max(1, int(round(orad * S))))
    if rig.get("killua_attire"):
        hip_kl, chest_kl = J["hip"], J["chest"]
        # Gola alta azul-escura da camisa do Killua (conforme imagem)
        line(_add(chest_kl, (-5, -5)), _add(chest_kl, (4, -4)), 4.2, (28, 42, 118), True)
        line(_add(chest_kl, (-5, -5)), _add(chest_kl, (4, -4)), 4.2, (28, 42, 118), False)
        # Borda inferior da camiseta cinza-lavanda sobre o short
        line(_add(hip_kl, (-7, -1)), _add(hip_kl, (7, -1)), 4.5, (186, 184, 206), True)
        line(_add(hip_kl, (-7, -1)), _add(hip_kl, (7, -1)), 4.5, (186, 184, 206), False)
    if pose.get("killua_lightning") or rig.get("godspeed_aura"):
        hip_k, chest_k = J["hip"], J["chest"]
        hf_k = J["hf"]
        r_kl = float(pose.get("killua_lightning", 6.5))
        tp_hk = T(hf_k)
        pygame.draw.circle(surf, (85, 195, 255), tp_hk, max(2, int(round((r_kl + 2.5) * S))))
        pygame.draw.circle(surf, (235, 252, 255), tp_hk, max(1, int(round(r_kl * S))))
        for k_el in range(6):
            ang_e = math.radians(-155 + k_el * 56)
            p1_e = (hip_k[0] + math.cos(ang_e) * 14.0, chest_k[1] + 6.0 + math.sin(ang_e) * 16.0)
            p2_e = (p1_e[0] + math.cos(ang_e + 0.35) * 8.0, p1_e[1] + math.sin(ang_e + 0.35) * 8.0)
            p3_e = (p2_e[0] + math.cos(ang_e - 0.30) * 8.0, p2_e[1] + math.sin(ang_e - 0.30) * 8.0)
            pygame.draw.lines(surf, (85, 195, 255), False, [T(p1_e), T(p2_e), T(p3_e)], max(2, int(round(2.4 * S))))
            pygame.draw.lines(surf, (235, 252, 255), False, [T(p1_e), T(p2_e), T(p3_e)], max(1, int(round(1.2 * S))))
    if rig.get("jotaro_attire"):
        # Traje detalhado do Jotaro Kujo (conforme imagem 5e9b9d.jpg):
        # - Sobretudo preto longo com forro interno bege/creme, botões dourados, gola alta e corrente dourada em elos
        # - Camiseta interna cinza-oliva escura e dois cintos coloridos cruzados com fivelas douradas
        hip_j, chest_j, sh_j, td_j = J["hip"], J["chest"], J["sh"], J["tdir"]
        jt_coat = (24, 24, 34)
        jt_coat_hi = (40, 42, 56)
        jt_lining = (208, 200, 170)
        jt_lining_sh = (176, 168, 140)
        jt_shirt = (78, 86, 76)
        jt_shirt_hi = (98, 106, 94)
        jt_gold = (242, 196, 54)
        jt_bright_gold = (255, 228, 104)

        # Camiseta interna cinza-oliva ajustada no tronco
        shirt_j = [
            (chest_j[0] - 5.5, chest_j[1] - 3.5),
            (chest_j[0] + 6.2, chest_j[1] - 3.5),
            (hip_j[0] + 5.2, hip_j[1] + 0.5),
            (hip_j[0] - 5.2, hip_j[1] + 0.5),
        ]
        poly(shirt_j, jt_shirt, True)
        poly(shirt_j, jt_shirt_hi, False)
        line((chest_j[0] - 1.5, chest_j[1] + 1.2), (chest_j[0] + 5.5, chest_j[1] + 1.5), 1.3, (56, 62, 54), False)
        line((chest_j[0] + 0.5, chest_j[1] + 4.5), (hip_j[0] + 3.5, hip_j[1] - 1.5), 1.1, (56, 62, 54), False)

        # Abas longas esvoaçantes do sobretudo preto com forro interno bege/creme visível
        coat_back_outer = [
            (chest_j[0] - 8.8, chest_j[1] - 2.5),
            (chest_j[0] - 1.5, chest_j[1] - 2.5),
            (hip_j[0] - 3.5, hip_j[1] + 19.5),
            (hip_j[0] - 16.5, hip_j[1] + 21.5),
        ]
        coat_back_lining = [
            (hip_j[0] - 4.2, hip_j[1] + 4.0),
            (hip_j[0] - 3.6, hip_j[1] + 18.8),
            (hip_j[0] - 13.5, hip_j[1] + 20.2),
        ]
        coat_front_outer = [
            (chest_j[0] + 2.2, chest_j[1] - 2.5),
            (chest_j[0] + 7.6, chest_j[1] - 2.5),
            (hip_j[0] + 9.2, hip_j[1] + 14.5),
            (hip_j[0] + 3.0, hip_j[1] + 14.5),
        ]
        coat_front_lining = [
            (chest_j[0] + 5.4, chest_j[1] + 2.0),
            (hip_j[0] + 8.6, hip_j[1] + 13.8),
            (hip_j[0] + 5.8, hip_j[1] + 13.8),
        ]
        poly(coat_back_outer, jt_coat, True)
        poly(coat_back_outer, jt_coat_hi, False)
        poly(coat_back_lining, jt_lining, False)
        line((hip_j[0] - 4.0, hip_j[1] + 18.8), (hip_j[0] - 14.0, hip_j[1] + 20.4), 1.2, jt_lining_sh, False)

        poly(coat_front_outer, jt_coat, True)
        poly(coat_front_outer, jt_coat_hi, False)
        poly(coat_front_lining, jt_lining, False)
        # Botões dourados na frente do sobretudo
        for by_j in (-0.5, 3.2, 6.8):
            circle((chest_j[0] + 3.6, chest_j[1] + by_j), 1.1, jt_bright_gold, False)

        # Dois cintos coloridos cruzados na cintura (turquesa/rosa/amarelo) + duas fivelas douradas retangulares (imagem 5e9b9d.jpg)
        belt1_a = (hip_j[0] - 6.8, hip_j[1] - 1.2)
        belt1_b = (hip_j[0] + 8.2, hip_j[1] + 0.8)
        belt2_a = (hip_j[0] - 6.5, hip_j[1] + 1.0)
        belt2_b = (hip_j[0] + 8.5, hip_j[1] + 2.6)
        line(belt1_a, belt1_b, 2.6, (48, 148, 134), True)
        line(belt1_a, belt1_b, 2.0, (64, 178, 162), False)
        line(belt2_a, belt2_b, 2.6, (186, 86, 98), True)
        line(belt2_a, belt2_b, 2.0, (226, 178, 72), False)
        for bk_i in range(1, 5):
            pt_b1 = _mix(belt1_a, belt1_b, bk_i / 5.0)
            pt_b2 = _mix(belt2_a, belt2_b, bk_i / 5.0)
            circle(pt_b1, 0.9, (218, 92, 108), False)
            circle(pt_b2, 0.9, (194, 72, 86), False)
        for bkl_y in (-0.2, 1.8):
            bkl_poly = [
                (hip_j[0] + 1.4, hip_j[1] + bkl_y - 1.0),
                (hip_j[0] + 4.4, hip_j[1] + bkl_y - 0.8),
                (hip_j[0] + 4.4, hip_j[1] + bkl_y + 1.0),
                (hip_j[0] + 1.4, hip_j[1] + bkl_y + 0.8),
            ]
            poly(bkl_poly, jt_gold, True)
            poly(bkl_poly, jt_bright_gold, False)

        # Gola alta estruturada do sobretudo + botões na gola + corrente dourada em elos sobre o ombro
        collar_j = [
            (chest_j[0] - 6.4, chest_j[1] - 2.2),
            (chest_j[0] - 5.6, chest_j[1] - 5.8),
            (chest_j[0] + 5.6, chest_j[1] - 5.8),
            (chest_j[0] + 6.4, chest_j[1] - 2.2),
        ]
        poly(collar_j, jt_coat, True)
        poly(collar_j, jt_coat_hi, False)
        circle((chest_j[0] - 2.6, chest_j[1] - 4.0), 1.1, jt_bright_gold, False)
        circle((chest_j[0] - 0.4, chest_j[1] - 4.0), 1.1, jt_bright_gold, False)

        # Corrente dourada pesada composta por elos visíveis caindo do colarinho sobre o peito/ombro (imagem 5e9b9d.jpg)
        chain_pts = [
            (chest_j[0] + 1.8, chest_j[1] - 4.2),
            (chest_j[0] + 4.2, chest_j[1] - 3.2),
            (chest_j[0] + 6.2, chest_j[1] - 1.2),
            (chest_j[0] + 7.4, chest_j[1] + 1.4),
            (chest_j[0] + 7.8, chest_j[1] + 4.2),
        ]
        for ci in range(len(chain_pts) - 1):
            p_c1, p_c2 = chain_pts[ci], chain_pts[ci + 1]
            line(p_c1, p_c2, 2.6, (168, 122, 20), True)
            line(p_c1, p_c2, 1.8, jt_bright_gold, False)
            mid_c = _mix(p_c1, p_c2, 0.5)
            circle(mid_c, 1.3, jt_gold, True)
            circle(mid_c, 0.8, (64, 52, 24), False)

        # Botões dourados no punho da manga do sobretudo
        ef_j = (sh_j[0] + 1.5, sh_j[1] + 10.5)
        pk_j = (hip_j[0] + 3.2, hip_j[1] + 2.5)
        cuff_j = _mix(ef_j, pk_j, 0.72)
        for cb_off in (-1.2, 0.0, 1.2):
            circle((cuff_j[0] + cb_off, cuff_j[1] + cb_off * 0.4), 0.9, jt_bright_gold, False)

    if rig.get("deku_attire"):
        hip_mk, chest_mk, head_mk, td_mk = J["hip"], J["chest"], J["head"], J["tdir"]
        # Detalhes âmbar/dourados nas laterais do tronco do traje do Deku
        line(_add(hip_mk, (-4.5, -2.0)), _add(chest_mk, (-4.5, 4.0)), 3.2, (206, 148, 28), False)
        line(_add(hip_mk, (4.5, -2.0)), _add(chest_mk, (4.5, 4.0)), 3.2, (206, 148, 28), False)
        # Cinto vermelho e bolsas laterais vermelhas
        line(_add(hip_mk, (-7.5, 0.0)), _add(hip_mk, (7.5, 0.0)), 4.6, (176, 42, 38), True)
        line(_add(hip_mk, (-7.5, 0.0)), _add(hip_mk, (7.5, 0.0)), 4.6, (176, 42, 38), False)
        for pouch_x in (-7.2, 6.2):
            pouch_rect = (pouch_x, hip_mk[1] + 0.5, 4.2, 5.8)
            poly([
                (pouch_rect[0], pouch_rect[1]),
                (pouch_rect[0] + pouch_rect[2], pouch_rect[1]),
                (pouch_rect[0] + pouch_rect[2], pouch_rect[1] + pouch_rect[3]),
                (pouch_rect[0], pouch_rect[1] + pouch_rect[3]),
            ], (176, 42, 38), True)
            poly([
                (pouch_rect[0], pouch_rect[1]),
                (pouch_rect[0] + pouch_rect[2], pouch_rect[1]),
                (pouch_rect[0] + pouch_rect[2], pouch_rect[1] + pouch_rect[3]),
                (pouch_rect[0], pouch_rect[1] + pouch_rect[3]),
            ], (192, 50, 44), False)
        # Cachecol amarelo-esverdeado esfarrapado (estilo Dark Deku / Vigilante da imagem)
        scarf_mk = [
            (chest_mk[0] - 11.5, chest_mk[1] - 4.0),
            (chest_mk[0] - 8.5, chest_mk[1] - 8.5),
            (chest_mk[0] + 9.5, chest_mk[1] - 8.5),
            (chest_mk[0] + 12.5, chest_mk[1] - 2.5),
            (chest_mk[0] + 14.0, chest_mk[1] + 5.5),
            (chest_mk[0] + 7.5, chest_mk[1] + 4.0),
            (chest_mk[0] + 3.0, chest_mk[1] + 7.5),
            (chest_mk[0] - 4.5, chest_mk[1] + 4.5),
            (chest_mk[0] - 12.5, chest_mk[1] + 7.0),
        ]
        poly(scarf_mk, (194, 168, 72), True)
        poly(scarf_mk, (194, 168, 72), False)
        # Joelheiras verde-escuras/cinza sobre as canelas escuras
        for kn_k in ("kf", "kb"):
            kp_m = J[kn_k]
            pygame.draw.circle(surf, (24, 16, 30), T(kp_m), max(1, int(round(3.6 * S))))
            pygame.draw.circle(surf, (44, 108, 98), T(kp_m), max(1, int(round(2.4 * S))))
        # Rastros sutis de vento nos membros em ataque (raios verdes aparecem apenas ao acertar o adversário)
        for limb_pt in (J["hf"], J["toef"]):
            if limb_pt[0] > hip_mk[0] + 12.0:
                for dy_w, ln_w in ((-4.0, 13.0), (0.0, 18.0), (4.0, 13.0)):
                    w_a = (limb_pt[0] - 1.0, limb_pt[1] + dy_w)
                    w_b = (limb_pt[0] + ln_w, limb_pt[1] + dy_w * 1.1)
                    pygame.draw.line(surf, (195, 252, 228), T(w_a), T(w_b), max(1, int(round(1.5 * S))))
        # Blackwhip: fios negros saindo do braço/mão
        if pose.get("deku_blackwhip_arm"):
            hf_mk = J["hf"]
            for k_bw in range(4):
                ang_bw = math.radians(-25 + k_bw * 18)
                bw1 = (hf_mk[0] + math.cos(ang_bw) * 6.0, hf_mk[1] + math.sin(ang_bw) * 5.0)
                bw2 = (bw1[0] + math.cos(ang_bw + 0.25) * 11.0, bw1[1] + math.sin(ang_bw + 0.25) * 9.0)
                bw3 = (bw2[0] + math.cos(ang_bw - 0.20) * 11.0, bw2[1] + math.sin(ang_bw - 0.20) * 9.0)
                pygame.draw.lines(surf, (18, 12, 26), False, [T(bw1), T(bw2), T(bw3)], max(2, int(round(2.6 * S))))
        # Fa Jin / Gearshift: brilho azulado e verde na mão/corpo
        if pose.get("deku_fajin") or pose.get("deku_gearshift"):
            hf_mk = J["hf"]
            tp_fj = T(hf_mk)
            pygame.draw.circle(surf, (58, 218, 178), tp_fj, max(2, int(round(8.5 * S))))
            pygame.draw.circle(surf, (215, 255, 248), tp_fj, max(1, int(round(5.0 * S))))
        if pose.get("deku_flick_prep"):
            hf_mk = J["hf"]
            line(hf_mk, (hf_mk[0] + 4.5, hf_mk[1] - 3.5), 2.2, (235, 255, 245), True)
            line(hf_mk, (hf_mk[0] + 4.5, hf_mk[1] - 3.5), 2.2, (235, 255, 245), False)
            pygame.draw.circle(surf, (95, 242, 165), T((hf_mk[0] + 5.0, hf_mk[1] - 3.5)), max(1, int(round(3.5 * S))))
        if pose.get("deku_flick_snap"):
            hf_mk = J["hf"]
            finger_tip = (hf_mk[0] + 10.5, hf_mk[1] - 1.0)
            line(hf_mk, finger_tip, 2.4, (245, 255, 248), True)
            line(hf_mk, finger_tip, 2.4, (245, 255, 248), False)
            pygame.draw.circle(surf, (120, 255, 180), T(finger_tip), max(2, int(round(5.5 * S))))
            pygame.draw.circle(surf, (255, 255, 255), T(finger_tip), max(1, int(round(2.5 * S))))
            arc_pts = []
            for k_f in range(-3, 4):
                ang_f = math.radians(k_f * 16.0)
                arc_pts.append(T((finger_tip[0] + 6.0 + math.cos(ang_f) * 12.0, finger_tip[1] + math.sin(ang_f) * 16.0)))
            if len(arc_pts) >= 2:
                pygame.draw.lines(surf, (95, 242, 165), False, arc_pts, max(2, int(round(2.8 * S))))
        if pose.get("deku_100_lightning"):
            import random as _rnd_mod
            rng_l = _rnd_mod.Random(int(pose.get("deku_lightning_seed", 0)))
            c_pt = J["chest"]
            h_pt = J["head"]
            hp_pt = J["hip"]
            # Apenas o cabelo fica azulado e brilhando (sem brilho azulado sobre o rosto)
            hair_glow_pts = [
                (h_pt[0] + px, h_pt[1] + py)
                for px, py in HAIR.get(rig.get("hair_style", "deku"), [])
                if py <= -4
            ]
            if len(hair_glow_pts) >= 3:
                poly(hair_glow_pts, (72, 224, 255), False)
            # Raios azul-ciano saindo do corpo (sem cobrir o rosto)
            origins_100 = [
                (h_pt[0] - 4.0, h_pt[1] - 10.0),
                (c_pt[0], c_pt[1] - 2.0),
                (hp_pt[0], hp_pt[1]),
                J["hf"],
                J["hb"],
            ]
            for ox_l, oy_l in origins_100:
                for _b_i in range(2):
                    ang_b = rng_l.uniform(0.0, math.tau)
                    cur_x, cur_y = ox_l, oy_l
                    segs_b = [T((cur_x, cur_y))]
                    for _s_i in range(3):
                        cur_x += math.cos(ang_b + rng_l.uniform(-0.6, 0.6)) * 7.5
                        cur_y += math.sin(ang_b + rng_l.uniform(-0.6, 0.6)) * 7.5
                        segs_b.append(T((cur_x, cur_y)))
                    if len(segs_b) >= 2:
                        pygame.draw.lines(surf, (55, 200, 255), False, segs_b, max(2, int(round(2.6 * S))))
                        pygame.draw.lines(surf, (225, 252, 255), False, segs_b, max(1, int(round(1.2 * S))))

    if rig.get("dio_attire"):
        hip_d, chest_d, head_d, sh_d, td_d = J["hip"], J["chest"], J["head"], J["sh"], J["tdir"]
        dio_gold = (242, 190, 46)
        dio_bright_gold = (255, 224, 96)
        dio_dark_gold = (182, 132, 22)
        dio_black = (26, 26, 34)
        dio_charcoal = (46, 46, 58)
        dio_green = (78, 172, 66)
        dio_bright_green = (112, 214, 92)

        def draw_dio_heart(hc, hr):
            hx_d, hy_d = hc
            pts_hd = [
                (hx_d, hy_d + hr * 1.15),
                (hx_d - hr * 1.15, hy_d - hr * 0.15),
                (hx_d - hr * 0.65, hy_d - hr * 0.95),
                (hx_d, hy_d - hr * 0.45),
                (hx_d + hr * 0.65, hy_d - hr * 0.95),
                (hx_d + hr * 1.15, hy_d - hr * 0.15),
            ]
            poly(pts_hd, dio_green, True)
            poly(pts_hd, dio_bright_green, False)

        # Braço traseiro do DIO
        eb_d, hb_d = J["eb"], J["hb"]
        sh_b_d = (sh_d[0] + 2.5, sh_d[1] - 0.5)
        for outl_bd in (True, False):
            line(sh_b_d, eb_d, 6.4, dio_dark_gold, outl_bd)
            line(eb_d, hb_d, 5.6, dio_dark_gold, outl_bd)
        line(_mix(eb_d, hb_d, 0.72), _mix(eb_d, hb_d, 0.90), 5.6, (148, 108, 18), True)
        line(_mix(eb_d, hb_d, 0.72), _mix(eb_d, hb_d, 0.90), 4.6, dio_gold, False)
        circle(hb_d, pose.get("fist_b", 3.4), _shade(skin, 0.92), True)
        circle(hb_d, pose.get("fist_b", 3.4), _shade(skin, 0.92), False)

        # Tronco justo preto com corte em V atlético (menos quadrado)
        bodysuit_d = [
            (chest_d[0] - 6.2, chest_d[1] - 3.2),
            (chest_d[0] + 6.2, chest_d[1] - 3.2),
            (hip_d[0] + 4.2, hip_d[1] + 1.5),
            (hip_d[0] - 4.2, hip_d[1] + 1.5),
        ]
        poly(bodysuit_d, dio_black, True)
        poly(bodysuit_d, dio_charcoal, False)
        line((chest_d[0] + 1.0, chest_d[1] - 2.0), (hip_d[0] + 1.0, hip_d[1] - 0.5), 1.2, (58, 58, 74), False)
        for ab_d in (0.4, 2.8, 5.2):
            line((chest_d[0] - 2.6, chest_d[1] + ab_d), (chest_d[0] + 3.8, chest_d[1] + ab_d), 1.0, (58, 58, 74), False)
        line((chest_d[0] - 3.6, chest_d[1] - 4.0), (chest_d[0] + 4.0, chest_d[1] - 4.0), 2.0, (20, 20, 26), True)
        circle((chest_d[0] + 2.4, chest_d[1] - 4.0), 1.2, (186, 194, 208), False)

        # Jaqueta cropped dourada aberta e acinturada
        jacket_back = [
            (chest_d[0] - 6.8, chest_d[1] - 3.6),
            (chest_d[0] - 1.2, chest_d[1] - 3.6),
            (chest_d[0] - 2.0, chest_d[1] + 4.2),
            (chest_d[0] - 6.2, chest_d[1] + 3.8),
        ]
        jacket_front = [
            (chest_d[0] + 2.4, chest_d[1] - 3.6),
            (chest_d[0] + 6.5, chest_d[1] - 3.2),
            (chest_d[0] + 5.6, chest_d[1] + 3.8),
            (chest_d[0] + 2.8, chest_d[1] + 3.6),
        ]
        poly(jacket_back, dio_gold, True)
        poly(jacket_back, dio_bright_gold, False)
        poly(jacket_front, dio_gold, True)
        poly(jacket_front, dio_bright_gold, False)
        line((chest_d[0] - 4.6, chest_d[1] - 3.6), (chest_d[0] - 3.0, chest_d[1] - 5.8), 2.5, dio_gold, True)
        line((chest_d[0] - 4.6, chest_d[1] - 3.6), (chest_d[0] - 3.0, chest_d[1] - 5.8), 1.8, dio_bright_gold, False)

        # Cinto verde com fivela de coração verde e alças verdes penduradas nos quadris
        line(_add(hip_d, (-6.2, -0.4)), _add(hip_d, (6.2, -0.4)), 3.6, dio_green, True)
        line(_add(hip_d, (-6.2, -0.4)), _add(hip_d, (6.2, -0.4)), 2.6, dio_bright_green, False)
        draw_dio_heart((hip_d[0] + 2.0, hip_d[1] + 0.2), 2.5)
        strap_b = [(hip_d[0] - 4.8, hip_d[1] + 0.5), (hip_d[0] - 10.2, hip_d[1] + 6.0), (hip_d[0] - 6.8, hip_d[1] + 9.8)]
        strap_f = [(hip_d[0] + 4.0, hip_d[1] + 0.5), (hip_d[0] + 9.5, hip_d[1] + 5.2), (hip_d[0] + 6.8, hip_d[1] + 8.5)]
        pygame.draw.lines(surf, dio_green, False, [T(pt) for pt in strap_b], max(2, int(round(2.2 * S))))
        pygame.draw.lines(surf, dio_bright_green, False, [T(pt) for pt in strap_b], max(1, int(round(1.2 * S))))
        pygame.draw.lines(surf, dio_green, False, [T(pt) for pt in strap_f], max(2, int(round(2.2 * S))))
        pygame.draw.lines(surf, dio_bright_green, False, [T(pt) for pt in strap_f], max(1, int(round(1.2 * S))))

        # Joelheiras de coração verde e detalhes das botas douradas
        for kn_key in ("kf", "kb"):
            kp_d = J[kn_key]
            draw_dio_heart((kp_d[0] + 1.4, kp_d[1]), 2.6)
        for an_key in ("af", "ab"):
            ap_d = J[an_key]
            line((ap_d[0], ap_d[1] - 7.5), (ap_d[0], ap_d[1] + 1.0), 6.0, (148, 122, 62), True)
            line((ap_d[0], ap_d[1] - 7.5), (ap_d[0], ap_d[1] + 1.0), 4.6, (176, 146, 76), False)
            line((ap_d[0] - 2.6, ap_d[1] - 7.5), (ap_d[0] + 2.6, ap_d[1] - 7.5), 1.6, dio_green, False)

        # Braço frontal do DIO desenhado por cima do tronco (manga dourada, ombreira, braceletes e mão bem visíveis)
        ef_d, hf_d = J["ef"], J["hf"]
        sh_f_d = (sh_d[0] - 1.5, sh_d[1])
        for outl_fd in (True, False):
            line(sh_f_d, ef_d, 6.8, dio_gold, outl_fd)
            line(ef_d, hf_d, 5.8, dio_bright_gold if not outl_fd else dio_gold, outl_fd)
        circle(sh_f_d, 4.2, dio_gold, True)
        circle(sh_f_d, 3.4, dio_bright_gold, False)
        line(_mix(ef_d, hf_d, 0.70), _mix(ef_d, hf_d, 0.90), 5.8, dio_dark_gold, True)
        line(_mix(ef_d, hf_d, 0.70), _mix(ef_d, hf_d, 0.90), 4.8, dio_bright_gold, False)
        circle(hf_d, pose.get("fist_f", 3.6), skin, True)
        circle(hf_d, pose.get("fist_f", 3.6), skin, False)

        # Tiara com coração verde na testa do DIO e olhos vermelhos nítidos
        draw_dio_heart((head_d[0] + 4.2, head_d[1] - 3.6), 1.7)
        pygame.draw.line(surf, (132, 92, 24), T((head_d[0] + 2.2, head_d[1] - 1.6)), T((head_d[0] + 6.8, head_d[1] - 0.8)), max(1, int(round(1.4 * S))))
        pygame.draw.line(surf, (224, 42, 42), T((head_d[0] + 3.0, head_d[1] + 0.3)), T((head_d[0] + 6.4, head_d[1] + 0.3)), max(1, int(round(1.6 * S))))

        if pose.get("dio_drain"):
            tp_dr = T(J["hf"])
            pygame.draw.circle(surf, (190, 45, 95), tp_dr, max(2, int(round(7.5 * S))))
            pygame.draw.circle(surf, (255, 115, 165), tp_dr, max(1, int(round(4.5 * S))))

    if rig.get("dio_stand"):
        try:
            hip_d = J.get("hip", (0.0, 0.0))
            tw_off_x = float(pose.get("sp_hover_x", 26.0))
            tw_off_y = float(pose.get("sp_hover_y", -18.0))
            tw_ext = float(pose.get("sp_ext", 0.0))
            tw_kick_ext = float(pose.get("sp_kick_ext", 0.0))
            is_tw_punch = bool(pose.get("sp_punch", False))
            is_tw_kick = bool(pose.get("sp_kick", False))

            TW_S = 1.24
            max_x_bound = (canvas[0] * 0.5) - 20.0
            reach_x = max(tw_ext if is_tw_punch else 0.0, tw_kick_ext if is_tw_kick else 0.0) * TW_S
            tw_off_x = max(-24.0, min(tw_off_x, max_x_bound - reach_x - 18.0))

            tw_hip = (hip_d[0] + tw_off_x, hip_d[1] + tw_off_y)
            tw_chest = (tw_hip[0] + (7.5 if (is_tw_punch or is_tw_kick) else 5.5) * TW_S, tw_hip[1] - 21.0 * TW_S)
            tw_sh = (tw_hip[0] + (6.0 if (is_tw_punch or is_tw_kick) else 4.0) * TW_S, tw_hip[1] - 18.5 * TW_S)
            tw_head = (tw_chest[0] + 2.5 * TW_S, tw_chest[1] - 9.5 * TW_S)

            tw_gold = (246, 194, 38)
            tw_bright_gold = (255, 224, 92)
            tw_dark_gold = (186, 128, 18)
            tw_silver = (182, 194, 210)
            tw_dark_silver = (132, 144, 162)
            tw_heart = (86, 198, 64)
            tw_bright_heart = (122, 232, 96)

            def draw_heart(hp_c, r_h):
                hx, hy = hp_c
                pts_hr = [
                    (hx, hy + r_h * 1.15),
                    (hx - r_h * 1.15, hy - r_h * 0.15),
                    (hx - r_h * 0.65, hy - r_h * 0.95),
                    (hx, hy - r_h * 0.45),
                    (hx + r_h * 0.65, hy - r_h * 0.95),
                    (hx + r_h * 1.15, hy - r_h * 0.15),
                ]
                poly(pts_hr, tw_heart, True)
                poly(pts_hr, tw_bright_heart, False)

            kb_tw = (tw_hip[0] - 9.5 * TW_S, tw_hip[1] + 6.5 * TW_S)
            ab_tw = (tw_hip[0] - 5.0 * TW_S, tw_hip[1] + 15.5 * TW_S)
            toeb_tw = (ab_tw[0] + 6.5 * TW_S, ab_tw[1] + 1.5 * TW_S)
            for outl in (True, False):
                line(tw_hip, kb_tw, 9.4 * TW_S, tw_dark_gold, outl)
                line(kb_tw, ab_tw, 7.6 * TW_S, tw_dark_gold, outl)
                line(_mix(kb_tw, ab_tw, 0.42), ab_tw, 8.2 * TW_S, _shade(tw_gold, 0.92), outl)
                line(ab_tw, toeb_tw, 6.0 * TW_S, _shade(tw_gold, 0.92), outl)
            draw_heart((kb_tw[0] + 1.0 * TW_S, kb_tw[1]), 2.6 * TW_S)

            if is_tw_kick:
                kf_tw = (tw_hip[0] + (10.5 + tw_kick_ext * 0.45) * TW_S, tw_hip[1] + 1.0 * TW_S)
                af_tw = (min(max_x_bound - 6.0, tw_hip[0] + (18.0 + tw_kick_ext) * TW_S), tw_hip[1] - 1.5 * TW_S)
                toef_tw = (min(max_x_bound - 2.0, af_tw[0] + 6.5 * TW_S), af_tw[1] - 1.5 * TW_S)
            else:
                kf_tw = (tw_hip[0] + 11.0 * TW_S, tw_hip[1] + 5.5 * TW_S)
                af_tw = (tw_hip[0] + 8.0 * TW_S, tw_hip[1] + 16.0 * TW_S)
                toef_tw = (af_tw[0] + 6.8 * TW_S, af_tw[1] + 1.5 * TW_S)
            for outl in (True, False):
                line(tw_hip, kf_tw, 9.6 * TW_S, tw_gold, outl)
                line(kf_tw, af_tw, 7.8 * TW_S, tw_gold, outl)
                line(_mix(kf_tw, af_tw, 0.42), af_tw, 8.4 * TW_S, tw_bright_gold, outl)
                line(af_tw, toef_tw, 6.2 * TW_S, tw_gold, outl)
            draw_heart((kf_tw[0] + 1.2 * TW_S, kf_tw[1] + 2.4 * TW_S), 2.8 * TW_S)

            eb_tw = (tw_sh[0] - 6.0 * TW_S, tw_sh[1] + 5.0 * TW_S)
            hb_tw = (tw_sh[0] + 2.5 * TW_S, tw_sh[1] + 2.0 * TW_S)
            for outl in (True, False):
                line(tw_sh, eb_tw, 7.2 * TW_S, tw_silver, outl)
                line(eb_tw, hb_tw, 6.4 * TW_S, tw_gold, outl)
            circle(hb_tw, 4.3 * TW_S, tw_silver, True)
            circle(hb_tw, 4.3 * TW_S, tw_silver, False)

            for outl in (True, False):
                line(tw_hip, tw_chest, 14.2 * TW_S, tw_gold, outl)
            line((tw_chest[0] + 2.2 * TW_S, tw_chest[1] - 2.0 * TW_S), (tw_hip[0] + 2.8 * TW_S, tw_hip[1] - 2.0 * TW_S), 1.5 * TW_S, tw_dark_gold, False)
            for abs_y in (-14.5, -10.5, -6.5, -2.5):
                line((tw_hip[0] - 1.5 * TW_S, tw_hip[1] + abs_y * TW_S), (tw_hip[0] + 6.2 * TW_S, tw_hip[1] + (abs_y - 0.8) * TW_S), 1.4 * TW_S, tw_dark_gold, False)

            for str_off in (-3.2, 4.2):
                p_top_s = (tw_chest[0] + str_off * TW_S, tw_chest[1] - 2.5 * TW_S)
                p_bot_s = (tw_hip[0] + (str_off - 0.5) * TW_S, tw_hip[1] - 1.0 * TW_S)
                line(p_top_s, p_bot_s, 3.4 * TW_S, tw_dark_gold, True)
                line(p_top_s, p_bot_s, 2.6 * TW_S, tw_bright_gold, False)
                for seg_k in range(1, 6):
                    sp_pt = _mix(p_top_s, p_bot_s, seg_k / 6.0)
                    line((sp_pt[0] - 1.6 * TW_S, sp_pt[1]), (sp_pt[0] + 1.6 * TW_S, sp_pt[1]), 1.1 * TW_S, tw_dark_gold, False)

            for tank_off in (-7.2, -5.0):
                t_top = (tw_chest[0] + tank_off * TW_S, tw_chest[1] - 3.5 * TW_S)
                t_bot = (tw_hip[0] + (tank_off - 0.5) * TW_S, tw_hip[1] - 2.5 * TW_S)
                line(t_top, t_bot, 3.6 * TW_S, tw_dark_silver, True)
                line(t_top, t_bot, 2.6 * TW_S, tw_silver, False)

            line(_add(tw_hip, (-7.0 * TW_S, 0.0)), _add(tw_hip, (7.0 * TW_S, 0.0)), 4.4 * TW_S, tw_dark_gold, True)
            line(_add(tw_hip, (-7.0 * TW_S, 0.0)), _add(tw_hip, (7.0 * TW_S, 0.0)), 3.6 * TW_S, tw_gold, False)
            disc_c = (tw_hip[0] - 4.2 * TW_S, tw_hip[1] + 0.5 * TW_S)
            circle(disc_c, 4.4 * TW_S, tw_dark_gold, True)
            circle(disc_c, 3.6 * TW_S, tw_bright_gold, False)
            circle(disc_c, 1.5 * TW_S, tw_dark_gold, False)
            draw_heart((tw_hip[0] + 2.5 * TW_S, tw_hip[1] - 1.5 * TW_S), 1.9 * TW_S)
            draw_heart((tw_hip[0] + 2.5 * TW_S, tw_hip[1] + 2.2 * TW_S), 2.8 * TW_S)

            for g_off in (-2.8, 0.8, 4.2):
                circle(_add(tw_sh, (g_off * TW_S, 0.4 * TW_S)), 5.0 * TW_S, tw_gold, True)
                circle(_add(tw_sh, (g_off * TW_S, 0.4 * TW_S)), 4.2 * TW_S, tw_bright_gold, False)

            face_c = (tw_head[0] + 2.0 * TW_S, tw_head[1] + 1.8 * TW_S)
            circle(face_c, 6.8 * TW_S, tw_silver, True)
            helm_pts = [
                (tw_head[0] - 8.2 * TW_S, tw_head[1] + 2.8 * TW_S),
                (tw_head[0] - 10.6 * TW_S, tw_head[1] - 13.0 * TW_S),
                (tw_head[0] + 6.2 * TW_S, tw_head[1] - 14.0 * TW_S),
                (tw_head[0] + 8.6 * TW_S, tw_head[1] - 1.2 * TW_S),
                (tw_head[0] + 4.4 * TW_S, tw_head[1] - 0.6 * TW_S),
                (tw_head[0] + 1.8 * TW_S, tw_head[1] + 1.6 * TW_S),
                (tw_head[0] - 1.6 * TW_S, tw_head[1] + 4.6 * TW_S),
            ]
            poly(helm_pts, tw_gold, True)
            circle(face_c, 6.8 * TW_S, tw_silver, False)
            poly(helm_pts, tw_bright_gold, False)
            line((tw_head[0] - 6.5 * TW_S, tw_head[1] - 1.5 * TW_S), (tw_head[0] - 1.5 * TW_S, tw_head[1] + 1.5 * TW_S), 2.4 * TW_S, tw_dark_gold, True)
            line((tw_head[0] - 6.5 * TW_S, tw_head[1] - 1.5 * TW_S), (tw_head[0] - 1.5 * TW_S, tw_head[1] + 1.5 * TW_S), 1.6 * TW_S, tw_bright_gold, False)
            line((tw_head[0] + 4.2 * TW_S, tw_head[1] - 13.5 * TW_S), (tw_head[0] + 4.4 * TW_S, tw_head[1] - 1.0 * TW_S), 1.2 * TW_S, tw_dark_gold, False)
            eye_p1 = (tw_head[0] + 2.8 * TW_S, tw_head[1] + 0.3 * TW_S)
            eye_p2 = (tw_head[0] + 7.4 * TW_S, tw_head[1] - 0.2 * TW_S)
            pygame.draw.line(surf, (24, 16, 30), T(eye_p1), T(eye_p2), w_(3.2 * TW_S))
            pygame.draw.line(surf, (255, 245, 165), T(eye_p1), T(eye_p2), w_(1.8 * TW_S))
            draw_heart((face_c[0] + 0.8 * TW_S, face_c[1] + 5.6 * TW_S), 1.9 * TW_S)

            if is_tw_punch:
                ef_tw = (tw_sh[0] + (8.0 + tw_ext * 0.45) * TW_S, tw_sh[1] + 1.0 * TW_S)
                hf_tw = (min(max_x_bound - 6.0, tw_sh[0] + (17.0 + tw_ext) * TW_S), tw_sh[1] + 0.5 * TW_S)
                for outl in (True, False):
                    line(tw_sh, ef_tw, 7.2 * TW_S, tw_silver, outl)
                    line(ef_tw, hf_tw, 6.6 * TW_S, tw_gold, outl)
                circle(hf_tw, 4.8 * TW_S, tw_silver, True)
                circle(hf_tw, 4.4 * TW_S, tw_gold, False)
            else:
                ef_tw = (tw_sh[0] + 6.5 * TW_S, tw_sh[1] + 6.5 * TW_S)
                hf_tw = (tw_sh[0] + 10.5 * TW_S, tw_sh[1] + 2.5 * TW_S)
                for outl in (True, False):
                    line(tw_sh, ef_tw, 7.0 * TW_S, tw_silver, outl)
                    line(ef_tw, hf_tw, 6.4 * TW_S, tw_gold, outl)
                circle(hf_tw, 4.2 * TW_S, tw_silver, True)
                circle(hf_tw, 3.8 * TW_S, tw_gold, False)

            if pose.get("ora_barrage"):
                phase_s = float(pose.get("ora_phase", 0.0))
                ext_f = (10.0 + 18.0 * abs(math.sin(phase_s * math.pi))) * TW_S
                ext_b = (10.0 + 18.0 * abs(math.cos(phase_s * math.pi))) * TW_S
                y_off_f = (-3.0 + 5.0 * math.sin(phase_s * math.pi * 2.0)) * TW_S
                y_off_b = (3.5 - 5.0 * math.sin(phase_s * math.pi * 2.0)) * TW_S

                sh_b_s = (tw_sh[0] - 3.0 * TW_S, tw_sh[1] - 2.0 * TW_S)
                el_b_s = (min(max_x_bound - 12.0, sh_b_s[0] + ext_b * 0.52), sh_b_s[1] + y_off_b * 0.5)
                fn_b_s = (min(max_x_bound - 5.0, sh_b_s[0] + ext_b), sh_b_s[1] + y_off_b)
                for outl_b in (True, False):
                    line(sh_b_s, el_b_s, 6.8 * TW_S, tw_dark_gold, outl_b)
                    line(el_b_s, fn_b_s, 6.0 * TW_S, tw_silver, outl_b)
                circle(fn_b_s, 4.5 * TW_S, tw_gold, True)
                circle(fn_b_s, 4.5 * TW_S, tw_gold, False)

                sh_f_s = (tw_sh[0] + 1.0 * TW_S, tw_sh[1] + 1.0 * TW_S)
                el_f_s = (min(max_x_bound - 11.0, sh_f_s[0] + ext_f * 0.54), sh_f_s[1] + y_off_f * 0.5)
                fn_f_s = (min(max_x_bound - 4.0, sh_f_s[0] + ext_f), sh_f_s[1] + y_off_f)
                for outl_f in (True, False):
                    line(sh_f_s, el_f_s, 7.2 * TW_S, tw_gold, outl_f)
                    line(el_f_s, fn_f_s, 6.4 * TW_S, tw_silver, outl_f)
                circle(fn_f_s, 4.8 * TW_S, tw_gold, True)
                circle(fn_f_s, 4.8 * TW_S, tw_gold, False)
        except Exception:
            pass

    if rig.get("jotaro_stand"):
        try:
            hip_j = J.get("hip", (0.0, 0.0))
            sp_off_x = float(pose.get("sp_hover_x", 30.0))
            sp_off_y = float(pose.get("sp_hover_y", -16.0))
            sp_ext = float(pose.get("sp_ext", 0.0))
            sp_kick_ext = float(pose.get("sp_kick_ext", 0.0))
            is_sp_punch = bool(pose.get("sp_punch", False))
            is_sp_kick = bool(pose.get("sp_kick", False))

            SP_S = 1.12
            has_sf = bool(pose.get("star_finger_len"))
            if has_sf:
                sp_off_x = min(sp_off_x, 12.0)
            max_x_bound = (canvas[0] * 0.5) - (26.0 if has_sf else 22.0)
            sf_extra = (float(pose.get("star_finger_len", 0.0)) * 1.15) if has_sf else 0.0
            reach_x = max(sp_ext if is_sp_punch else 0.0, sp_kick_ext if is_sp_kick else 0.0) * SP_S + sf_extra
            sp_off_x = max(-24.0, min(sp_off_x, max_x_bound - reach_x - (14.0 if has_sf else 16.0)))

            sp_hip = (hip_j[0] + sp_off_x, hip_j[1] + sp_off_y)
            sp_chest = (sp_hip[0] + (5.0 if (is_sp_punch or is_sp_kick) else 2.5) * SP_S, sp_hip[1] - 21.0 * SP_S)
            sp_sh = (sp_hip[0] + (4.2 if (is_sp_punch or is_sp_kick) else 2.0) * SP_S, sp_hip[1] - 18.5 * SP_S)
            sp_head = (sp_chest[0] + 2.2 * SP_S, sp_chest[1] - 9.5 * SP_S)

            sp_skin = (158, 114, 214)
            sp_hi = (194, 158, 240)
            sp_dark = (122, 82, 176)
            sp_scarf = (204, 74, 46)
            sp_scarf_hi = (236, 108, 68)
            sp_pauldron = (178, 146, 108)
            sp_pauldron_hi = (218, 192, 152)
            sp_gold = (228, 182, 64)
            sp_bright_gold = (252, 222, 108)
            sp_glove_boot = (30, 36, 34)
            sp_glove_hi = (48, 56, 54)
            sp_cloth = (224, 228, 236)
            sp_cloth_sh = (176, 184, 198)

            # Perna traseira do Star Platinum com detalhe dourado ondulado, joelheira redonda prateada e bota escura alta (imagem 5ea608.png)
            kb_sp = (sp_hip[0] - 8.5 * SP_S, sp_hip[1] + 8.0 * SP_S)
            ab_sp = (sp_hip[0] - 13.5 * SP_S, sp_hip[1] + 15.5 * SP_S)
            toeb_sp = (ab_sp[0] + 5.5 * SP_S, ab_sp[1] + 2.0 * SP_S)
            for outl in (True, False):
                line(sp_hip, kb_sp, 9.0 * SP_S, sp_dark, outl)
                line(kb_sp, ab_sp, 7.6 * SP_S, sp_dark, outl)
                line(_mix(kb_sp, ab_sp, 0.38), ab_sp, 8.2 * SP_S, sp_glove_boot, outl)
                line(ab_sp, toeb_sp, 5.8 * SP_S, sp_glove_boot, outl)
            # Faixa dourada na coxa traseira e borda na bota
            line(_mix(sp_hip, kb_sp, 0.25), _mix(sp_hip, kb_sp, 0.78), 1.5 * SP_S, sp_gold, False)
            line(_mix(kb_sp, ab_sp, 0.38), _add(_mix(kb_sp, ab_sp, 0.38), (3.5 * SP_S, -1.2 * SP_S)), 1.5 * SP_S, sp_pauldron, False)
            # Joelheira redonda prateada com aro bronze/dourado
            circle((kb_sp[0] + 1.2 * SP_S, kb_sp[1]), 3.3 * SP_S, sp_pauldron, True)
            circle((kb_sp[0] + 1.2 * SP_S, kb_sp[1]), 2.4 * SP_S, sp_cloth, False)

            # Perna frontal do Star Platinum
            if is_sp_kick:
                kf_sp = (sp_hip[0] + (10.0 + sp_kick_ext * 0.45) * SP_S, sp_hip[1] + 1.0 * SP_S)
                af_sp = (min(max_x_bound - 6.0, sp_hip[0] + (18.0 + sp_kick_ext) * SP_S), sp_hip[1] - 2.0 * SP_S)
                toef_sp = (min(max_x_bound - 2.0, af_sp[0] + 6.5 * SP_S), af_sp[1] - 1.5 * SP_S)
            else:
                kf_sp = (sp_hip[0] + 9.5 * SP_S, sp_hip[1] + 5.5 * SP_S)
                af_sp = (sp_hip[0] + 4.5 * SP_S, sp_hip[1] + 15.0 * SP_S)
                toef_sp = (af_sp[0] + 5.8 * SP_S, af_sp[1] + 2.0 * SP_S)
            for outl in (True, False):
                line(sp_hip, kf_sp, 9.2 * SP_S, sp_skin, outl)
                line(kf_sp, af_sp, 7.8 * SP_S, sp_skin, outl)
                line(_mix(kf_sp, af_sp, 0.38), af_sp, 8.4 * SP_S, sp_glove_boot, outl)
                line(af_sp, toef_sp, 6.0 * SP_S, sp_glove_boot, outl)
            # Detalhe dourado na coxa frontal e borda superior da bota
            line(_mix(sp_hip, kf_sp, 0.25), _mix(sp_hip, kf_sp, 0.78), 1.6 * SP_S, sp_gold, False)
            line(_mix(kf_sp, af_sp, 0.38), _add(_mix(kf_sp, af_sp, 0.38), (4.0 * SP_S, -1.2 * SP_S)), 1.6 * SP_S, sp_pauldron, False)
            circle((kf_sp[0] + 1.4 * SP_S, kf_sp[1] + 0.5 * SP_S), 3.5 * SP_S, sp_pauldron, True)
            circle((kf_sp[0] + 1.4 * SP_S, kf_sp[1] + 0.5 * SP_S), 2.5 * SP_S, sp_cloth, False)

            # Braço traseiro do Star Platinum (bíceps roxo musculoso + bracelete escuro + luva com tachas douradas)
            eb_sp = (sp_sh[0] - 5.5 * SP_S, sp_sh[1] + 5.5 * SP_S)
            hb_sp = (sp_sh[0] + 2.5 * SP_S, sp_sh[1] + 2.0 * SP_S)
            for outl in (True, False):
                line(sp_sh, eb_sp, 7.2 * SP_S, sp_dark, outl)
                line(eb_sp, hb_sp, 6.6 * SP_S, sp_glove_boot, outl)
            circle(hb_sp, 4.0 * SP_S, sp_glove_boot, True)
            circle(hb_sp, 3.0 * SP_S, sp_skin, False)
            for st_i in (-1.2, 0.0, 1.2):
                circle((hb_sp[0] + 1.2 * SP_S, hb_sp[1] + st_i * SP_S), 0.8 * SP_S, sp_bright_gold, False)

            # Tronco musculoso do Star Platinum (peitoral, gomos do abdômen e linhas douradas laterais)
            for outl in (True, False):
                line(sp_hip, sp_chest, 13.8 * SP_S, sp_skin, outl)
            # Iluminação do peitoral e divisão muscular do abdômen
            line((sp_chest[0] + 2.2 * SP_S, sp_chest[1] - 1.5 * SP_S), (sp_hip[0] + 2.4 * SP_S, sp_hip[1] - 2.0 * SP_S), 1.4 * SP_S, sp_dark, False)
            for abs_y in (-13.5, -9.8, -6.2, -2.8):
                line((sp_hip[0] - 1.2 * SP_S, sp_hip[1] + abs_y * SP_S), (sp_hip[0] + 5.8 * SP_S, sp_hip[1] + (abs_y - 0.6) * SP_S), 1.3 * SP_S, sp_dark, False)
            # Linha dourada sinuosa na lateral do tronco (imagem 5ea608.png)
            gold_side_pts = [
                (sp_chest[0] - 2.5 * SP_S, sp_chest[1] + 1.5 * SP_S),
                (sp_hip[0] - 1.2 * SP_S, sp_hip[1] - 12.0 * SP_S),
                (sp_hip[0] - 2.8 * SP_S, sp_hip[1] - 7.0 * SP_S),
                (sp_hip[0] - 1.5 * SP_S, sp_hip[1] - 2.0 * SP_S),
            ]
            pygame.draw.lines(surf, sp_gold, False, [T(pt) for pt in gold_side_pts], max(1, int(round(1.6 * S))))

            # Cachecol vermelho-alaranjado volumoso no pescoço (imagem 5ea608.png)
            scarf_sp = [
                (sp_chest[0] - 8.5 * SP_S, sp_chest[1] - 3.8 * SP_S),
                (sp_chest[0] + 8.2 * SP_S, sp_chest[1] - 3.8 * SP_S),
                (sp_chest[0] + 9.2 * SP_S, sp_chest[1] + 2.6 * SP_S),
                (sp_chest[0] - 9.0 * SP_S, sp_chest[1] + 2.8 * SP_S),
            ]
            poly(scarf_sp, sp_scarf, True)
            poly(scarf_sp, sp_scarf_hi, False)
            line((sp_chest[0] - 6.5 * SP_S, sp_chest[1] - 0.5 * SP_S), (sp_chest[0] + 7.2 * SP_S, sp_chest[1] + 0.4 * SP_S), 1.3 * SP_S, (148, 42, 24), False)

            # Cinto dourado segmentado, discos prateados nos quadris e tanga/pano branco drappeado (imagem 5ea608.png)
            line(_add(sp_hip, (-6.8 * SP_S, 0.0)), _add(sp_hip, (6.8 * SP_S, 0.0)), 4.0 * SP_S, sp_pauldron, True)
            line(_add(sp_hip, (-6.8 * SP_S, 0.0)), _add(sp_hip, (6.8 * SP_S, 0.0)), 3.0 * SP_S, sp_gold, False)
            loin_pts = [
                (sp_hip[0] - 3.8 * SP_S, sp_hip[1] + 0.8 * SP_S),
                (sp_hip[0] + 5.2 * SP_S, sp_hip[1] + 0.8 * SP_S),
                (sp_hip[0] + 6.4 * SP_S, sp_hip[1] + 10.5 * SP_S),
                (sp_hip[0] + 1.0 * SP_S, sp_hip[1] + 9.0 * SP_S),
                (sp_hip[0] - 3.2 * SP_S, sp_hip[1] + 11.2 * SP_S),
            ]
            poly(loin_pts, sp_cloth, True)
            poly(loin_pts, sp_cloth_sh, False)
            line((sp_hip[0] + 0.8 * SP_S, sp_hip[1] + 1.5 * SP_S), (sp_hip[0] + 1.2 * SP_S, sp_hip[1] + 8.8 * SP_S), 1.2 * SP_S, sp_cloth_sh, False)
            # Disco lateral prateado com aro dourado no quadril
            hip_disc = (sp_hip[0] - 3.6 * SP_S, sp_hip[1] + 0.4 * SP_S)
            circle(hip_disc, 3.4 * SP_S, sp_pauldron, True)
            circle(hip_disc, 2.5 * SP_S, sp_cloth, False)

            # Ombreiras bronze/bege escalonadas com frisos claros (imagem 5ea608.png)
            pauldron_poly = [
                (sp_sh[0] - 6.5 * SP_S, sp_sh[1] - 3.2 * SP_S),
                (sp_sh[0] + 5.8 * SP_S, sp_sh[1] - 3.2 * SP_S),
                (sp_sh[0] + 7.2 * SP_S, sp_sh[1] + 2.6 * SP_S),
                (sp_sh[0] - 5.5 * SP_S, sp_sh[1] + 2.6 * SP_S),
            ]
            poly(pauldron_poly, sp_pauldron, True)
            poly(pauldron_poly, sp_pauldron_hi, False)
            line((sp_sh[0] - 4.8 * SP_S, sp_sh[1] - 1.0 * SP_S), (sp_sh[0] + 5.5 * SP_S, sp_sh[1] - 1.0 * SP_S), 1.2 * SP_S, (124, 96, 66), False)
            line((sp_sh[0] - 4.2 * SP_S, sp_sh[1] + 1.0 * SP_S), (sp_sh[0] + 5.8 * SP_S, sp_sh[1] + 1.0 * SP_S), 1.2 * SP_S, (124, 96, 66), False)

            # Cabeça, cabelo flamejante roxo-escuro e tiara dourada com joia (imagem 5ea608.png)
            circle(sp_head, 8.2 * SP_S, sp_skin, True)
            sp_hair_spikes = [
                (sp_head[0] - 8.5 * SP_S, sp_head[1] + 4.5 * SP_S),
                (sp_head[0] - 12.5 * SP_S, sp_head[1] - 1.5 * SP_S),
                (sp_head[0] - 9.5 * SP_S, sp_head[1] - 5.5 * SP_S),
                (sp_head[0] - 14.5 * SP_S, sp_head[1] - 11.5 * SP_S),
                (sp_head[0] - 7.5 * SP_S, sp_head[1] - 11.5 * SP_S),
                (sp_head[0] - 10.5 * SP_S, sp_head[1] - 20.5 * SP_S),
                (sp_head[0] - 3.5 * SP_S, sp_head[1] - 15.0 * SP_S),
                (sp_head[0] + 0.5 * SP_S, sp_head[1] - 24.5 * SP_S),
                (sp_head[0] + 3.5 * SP_S, sp_head[1] - 15.5 * SP_S),
                (sp_head[0] + 8.5 * SP_S, sp_head[1] - 21.5 * SP_S),
                (sp_head[0] + 7.5 * SP_S, sp_head[1] - 12.5 * SP_S),
                (sp_head[0] + 13.5 * SP_S, sp_head[1] - 13.5 * SP_S),
                (sp_head[0] + 9.5 * SP_S, sp_head[1] - 6.5 * SP_S),
                (sp_head[0] + 8.2 * SP_S, sp_head[1] - 2.5 * SP_S),
                (sp_head[0] - 4.5 * SP_S, sp_head[1] - 2.5 * SP_S),
            ]
            poly(sp_hair_spikes, (34, 24, 54), True)
            circle(sp_head, 8.2 * SP_S, sp_skin, False)
            poly(sp_hair_spikes, (58, 42, 88), False)
            # Mechas iluminadas no cabelo
            line((sp_head[0] - 2.0 * SP_S, sp_head[1] - 8.5 * SP_S), (sp_head[0] + 0.5 * SP_S, sp_head[1] - 21.5 * SP_S), 1.3 * SP_S, (86, 64, 128), False)
            line((sp_head[0] + 3.0 * SP_S, sp_head[1] - 8.0 * SP_S), (sp_head[0] + 7.2 * SP_S, sp_head[1] - 18.5 * SP_S), 1.3 * SP_S, (86, 64, 128), False)
            # Tiara dourada com emblema central
            line((sp_head[0] - 7.5 * SP_S, sp_head[1] - 2.8 * SP_S), (sp_head[0] + 7.8 * SP_S, sp_head[1] - 2.8 * SP_S), 2.4 * SP_S, sp_gold, True)
            line((sp_head[0] - 7.5 * SP_S, sp_head[1] - 2.8 * SP_S), (sp_head[0] + 7.8 * SP_S, sp_head[1] - 2.8 * SP_S), 1.6 * SP_S, sp_bright_gold, False)
            circle((sp_head[0] + 4.5 * SP_S, sp_head[1] - 2.8 * SP_S), 1.6 * SP_S, sp_cloth, False)
            # Olhos esmeralda intensos e traço firme no rosto
            pygame.draw.line(surf, (24, 18, 36), T((sp_head[0] + 2.0 * SP_S, sp_head[1] - 1.0 * SP_S)), T((sp_head[0] + 7.2 * SP_S, sp_head[1] - 0.5 * SP_S)), w_(1.6 * SP_S))
            pygame.draw.line(surf, (75, 225, 165), T((sp_head[0] + 2.8 * SP_S, sp_head[1] + 0.5 * SP_S)), T((sp_head[0] + 6.8 * SP_S, sp_head[1] + 0.5 * SP_S)), w_(1.8 * SP_S))
            pygame.draw.line(surf, (94, 58, 142), T((sp_head[0] + 3.2 * SP_S, sp_head[1] + 4.4 * SP_S)), T((sp_head[0] + 6.4 * SP_S, sp_head[1] + 4.2 * SP_S)), w_(1.3 * SP_S))

            # Braço frontal do Star Platinum (bíceps roxo com friso dourado + antebraço escuro + luva com tachas douradas)
            if is_sp_punch:
                ef_sp = (sp_sh[0] + (8.0 + sp_ext * 0.45) * SP_S, sp_sh[1] + 1.0 * SP_S)
                hf_sp = (min(max_x_bound - 6.0, sp_sh[0] + (17.0 + sp_ext) * SP_S), sp_sh[1] + 0.5 * SP_S)
            else:
                ef_sp = (sp_sh[0] + 5.2 * SP_S, sp_sh[1] + 6.8 * SP_S)
                hf_sp = (sp_sh[0] + 11.2 * SP_S, sp_sh[1] + 1.8 * SP_S)
            for outl in (True, False):
                line(sp_sh, ef_sp, 7.2 * SP_S, sp_skin, outl)
                line(ef_sp, hf_sp, 6.6 * SP_S, sp_glove_boot, outl)
            line(_mix(sp_sh, ef_sp, 0.25), _mix(sp_sh, ef_sp, 0.85), 1.4 * SP_S, sp_gold, False)
            line(_mix(ef_sp, hf_sp, 0.12), _add(_mix(ef_sp, hf_sp, 0.12), (-2.0 * SP_S, -2.5 * SP_S)), 1.5 * SP_S, sp_pauldron, False)
            circle(hf_sp, 4.4 * SP_S, sp_glove_boot, True)
            circle(hf_sp, 3.4 * SP_S, sp_skin, False)
            for st_i in (-1.4, 0.0, 1.4):
                circle((hf_sp[0] + 1.4 * SP_S, hf_sp[1] + st_i * SP_S), 0.9 * SP_S, sp_bright_gold, False)

            if pose.get("star_finger_len"):
                sf_bound = (canvas[0] * 0.5) - 18.0
                ext_l = max(14.0, min(26.0, float(pose["star_finger_len"]) * 1.15))
                tip_f1 = (min(sf_bound, hf_sp[0] + ext_l), hf_sp[1] - 1.4)
                tip_f2 = (min(sf_bound, hf_sp[0] + ext_l * 0.86), hf_sp[1] + 1.6)
                for idx_fg, tip_f in enumerate((tip_f1, tip_f2)):
                    w_fg = 3.2 if idx_fg == 0 else 2.5
                    line(hf_sp, tip_f, w_fg, sp_dark, True)
                    line(hf_sp, tip_f, max(1.5, w_fg - 1.0), sp_hi if idx_fg == 0 else sp_skin, False)
                circle(tip_f1, 1.8, sp_hi, True)
                circle(tip_f1, 1.1, (238, 224, 255), False)

            if pose.get("ora_barrage"):
                phase_s = float(pose.get("ora_phase", 0.0))
                ext_f = (10.0 + 18.0 * abs(math.sin(phase_s * math.pi))) * SP_S
                ext_b = (10.0 + 18.0 * abs(math.cos(phase_s * math.pi))) * SP_S
                y_off_f = (-3.0 + 5.0 * math.sin(phase_s * math.pi * 2.0)) * SP_S
                y_off_b = (3.5 - 5.0 * math.sin(phase_s * math.pi * 2.0)) * SP_S

                sh_b_s = (sp_sh[0] - 3.0 * SP_S, sp_sh[1] - 2.0 * SP_S)
                el_b_s = (min(max_x_bound - 12.0, sh_b_s[0] + ext_b * 0.52), sh_b_s[1] + y_off_b * 0.5)
                fn_b_s = (min(max_x_bound - 5.0, sh_b_s[0] + ext_b), sh_b_s[1] + y_off_b)
                for outl_b in (True, False):
                    line(sh_b_s, el_b_s, 6.6 * SP_S, sp_dark, outl_b)
                    line(el_b_s, fn_b_s, 6.0 * SP_S, sp_glove_boot, outl_b)
                circle(fn_b_s, 4.2 * SP_S, sp_glove_boot, True)
                circle(fn_b_s, 3.2 * SP_S, sp_skin, False)

                sh_f_s = (sp_sh[0] + 1.0 * SP_S, sp_sh[1] + 1.0 * SP_S)
                el_f_s = (min(max_x_bound - 11.0, sh_f_s[0] + ext_f * 0.54), sh_f_s[1] + y_off_f * 0.5)
                fn_f_s = (min(max_x_bound - 4.0, sh_f_s[0] + ext_f), sh_f_s[1] + y_off_f)
                for outl_f in (True, False):
                    line(sh_f_s, el_f_s, 7.0 * SP_S, sp_skin, outl_f)
                    line(el_f_s, fn_f_s, 6.4 * SP_S, sp_glove_boot, outl_f)
                circle(fn_f_s, 4.5 * SP_S, sp_glove_boot, True)
                circle(fn_f_s, 3.5 * SP_S, sp_skin, False)
        except Exception:
            pass

    if rig.get("itachi_attire"):
        hip_it, chest_it, head_it = J["hip"], J["chest"], J["head"]
        if pose.get("itachi_susanoo"):
            for k_su in range(7):
                ang_su = math.radians(-160 + k_su * 48)
                sx1 = hip_it[0] + math.cos(ang_su) * 20.0
                sy1 = hip_it[1] - 15.0 + math.sin(ang_su) * 26.0
                sx2 = sx1 + math.cos(ang_su - 0.25) * 15.0
                sy2 = sy1 - 12.0 + math.sin(ang_su - 0.25) * 12.0
                line((sx1, sy1), (sx2, sy2), 4.2, (215, 65, 18), True)
                line((sx1, sy1), (sx2, sy2), 2.8, (255, 185, 65), False)

    if rig.get("broly_attire"):
        hip_br, chest_br, head_br = J["hip"], J["chest"], J["head"]
        pygame.draw.line(surf, (186, 126, 88), T((chest_br[0] - 5.0, chest_br[1] + 5.5)), T((chest_br[0] + 8.5, chest_br[1] + 5.5)), max(1, int(round(1.5 * S))))
        pygame.draw.line(surf, (186, 126, 88), T((chest_br[0] + 2.0, chest_br[1] + 5.5)), T((hip_br[0] + 2.0, hip_br[1] - 1.5)), max(1, int(round(1.4 * S))))
        knee_y_br = max(J["kf"][1], J["kb"][1]) + 2.0
        pelt_bot = min(knee_y_br, hip_br[1] + 19.5)
        pelt_back = [(hip_br[0] - 10.5, hip_br[1] - 2.0), (hip_br[0] + 1.0, hip_br[1] - 2.0), (hip_br[0] + 3.5, pelt_bot), (hip_br[0] - 5.0, pelt_bot - 2.0), (hip_br[0] - 11.0, pelt_bot + 1.0), (hip_br[0] - 17.5, pelt_bot - 2.5)]
        pelt_front = [(hip_br[0] + 2.0, hip_br[1] - 2.0), (hip_br[0] + 11.0, hip_br[1] - 2.0), (hip_br[0] + 16.5, pelt_bot - 1.5), (hip_br[0] + 10.5, pelt_bot + 1.0), (hip_br[0] + 5.5, pelt_bot - 2.0)]
        poly(pelt_back, (118, 138, 38), True)
        poly(pelt_back, (118, 138, 38), False)
        poly(pelt_front, (118, 138, 38), True)
        poly(pelt_front, (118, 138, 38), False)
        line(_add(hip_br, (-9.5, -1.0)), _add(hip_br, (9.5, -1.0)), 5.4, (144, 174, 48), True)
        line(_add(hip_br, (-9.5, -1.0)), _add(hip_br, (9.5, -1.0)), 5.4, (144, 174, 48), False)
        line(_add(hip_br, (-4.0, 0.5)), _add(hip_br, (2.5, 4.5)), 3.2, (226, 212, 168), True)
        line(_add(hip_br, (-4.0, 0.5)), _add(hip_br, (2.5, 4.5)), 2.8, (226, 212, 168), False)
        for hk_br, ek_br in ((J["hf"], J["ef"]), (J["hb"], J["eb"])):
            wrist_a = _mix(ek_br, hk_br, 0.65)
            wrist_b = _mix(ek_br, hk_br, 0.88)
            line(wrist_a, wrist_b, 8.6, (24, 24, 30), True)
            line(wrist_a, wrist_b, 8.2, (24, 24, 30), False)
    if rig.get("gohan_beast_attire"):
        hip_gb, chest_gb = J["hip"], J["chest"]
        # Cinto vermelho fino na cintura
        line(_add(hip_gb, (-7.5, -0.5)), _add(hip_gb, (7.5, -0.5)), 2.2, (205, 32, 46), True)
        line(_add(hip_gb, (-7.5, -0.5)), _add(hip_gb, (7.5, -0.5)), 1.8, (218, 38, 52), False)
        # Bracelete roxo um pouco menor nos pulsos
        for hk_gb, ek_gb in ((J["hf"], J["ef"]), (J["hb"], J["eb"])):
            wr_a = _mix(ek_gb, hk_gb, 0.74)
            wr_b = _mix(ek_gb, hk_gb, 0.90)
            line(wr_a, wr_b, 4.2, (124, 52, 205), True)
            line(wr_a, wr_b, 3.8, (138, 64, 224), False)
    if rig.get("final_form_frieza_attire"):
        hip_ff, chest_ff, sh_ff = J["hip"], J["chest"], J["sh"]
        tail_sw = float(pose.get("frieza_tail_swing", 0.0))
        t_p0 = (hip_ff[0] - 6.0, hip_ff[1] + 2.5)
        t_p1 = (hip_ff[0] - 18.0, hip_ff[1] + 10.0 + tail_sw * 0.4)
        t_p2 = (hip_ff[0] - 24.0 + tail_sw * 0.6, hip_ff[1] + 21.0 + tail_sw * 0.8)
        t_p3 = (hip_ff[0] - 12.0 + tail_sw * 1.1, hip_ff[1] + 27.0 + tail_sw)
        t_p4 = (hip_ff[0] + 4.0 + tail_sw * 1.5, hip_ff[1] + 24.0 + tail_sw * 0.7)
        for outl_t in (True, False):
            line(t_p0, t_p1, 7.6, skin, outl_t)
            line(t_p1, t_p2, 6.4, _shade(skin, 0.94), outl_t)
            line(t_p2, t_p3, 4.8, skin, outl_t)
            line(t_p3, t_p4, 3.2, skin, outl_t)
        gem_ff = (chest_ff[0] + 2.8, chest_ff[1] + 5.5)
        circle(gem_ff, 4.4, (132, 62, 186), True)
        circle(gem_ff, 3.6, (156, 82, 212), False)
        circle(_add(sh_ff, (-1.0, -0.5)), 5.4, (132, 62, 186), True)
        circle(_add(sh_ff, (-1.0, -0.5)), 4.6, (156, 82, 212), False)
        for hk_ff, ek_ff in ((J["hf"], J["ef"]), (J["hb"], J["eb"])):
            br_a, br_b = _mix(ek_ff, hk_ff, 0.25), _mix(ek_ff, hk_ff, 0.65)
            line(br_a, br_b, 8.2, skin, True)
            line(br_a, br_b, 7.6, skin, False)
            gem_arm = _mix(br_a, br_b, 0.5)
            circle(gem_arm, 2.4, (138, 66, 194), True)
            circle(gem_arm, 1.9, (162, 88, 218), False)
        for leg_k in ("kf", "kb"):
            kp_f, ap_f = J[leg_k], J["a" + leg_k[1]]
            gr_a, gr_b = _mix(kp_f, ap_f, 0.25), _mix(kp_f, ap_f, 0.72)
            line(gr_a, gr_b, 9.6, skin, True)
            line(gr_a, gr_b, 9.0, skin, False)
            gem_leg = _mix(gr_a, gr_b, 0.5)
            circle(gem_leg, 2.7, (138, 66, 194), True)
            circle(gem_leg, 2.1, (162, 88, 218), False)
    if rig.get("golden_frieza_attire"):
        hip_gf, chest_gf, sh_gf = J["hip"], J["chest"], J["sh"]
        tail_sw = float(pose.get("frieza_tail_swing", 0.0))
        # Cauda longa e curva dourada saindo da base do quadril/costas
        t_p0 = (hip_gf[0] - 6.0, hip_gf[1] + 2.5)
        t_p1 = (hip_gf[0] - 18.0, hip_gf[1] + 10.0 + tail_sw * 0.4)
        t_p2 = (hip_gf[0] - 24.0 + tail_sw * 0.6, hip_gf[1] + 21.0 + tail_sw * 0.8)
        t_p3 = (hip_gf[0] - 12.0 + tail_sw * 1.1, hip_gf[1] + 27.0 + tail_sw)
        t_p4 = (hip_gf[0] + 4.0 + tail_sw * 1.5, hip_gf[1] + 24.0 + tail_sw * 0.7)
        for outl_t in (True, False):
            line(t_p0, t_p1, 7.6, (216, 170, 44), outl_t)
            line(t_p1, t_p2, 6.4, (206, 158, 38), outl_t)
            line(t_p2, t_p3, 4.8, (216, 170, 44), outl_t)
            line(t_p3, t_p4, 3.2, (226, 184, 56), outl_t)
        # Gema/esfera roxa no centro do peito + ombreiras douradas
        gem_chest = (chest_gf[0] + 2.8, chest_gf[1] + 5.5)
        circle(gem_chest, 4.4, (132, 62, 186), True)
        circle(gem_chest, 3.6, (156, 82, 212), False)
        circle((gem_chest[0] - 1.1, gem_chest[1] - 1.1), 1.2, (238, 205, 255), False)
        circle(_add(sh_gf, (-1.0, -0.5)), 5.6, (218, 172, 46), True)
        circle(_add(sh_gf, (-1.0, -0.5)), 5.0, (228, 184, 54), False)
        # Braçadeiras douradas com gemas roxas nos antebraços
        for hk_gf, ek_gf in ((J["hf"], J["ef"]), (J["hb"], J["eb"])):
            br_a = _mix(ek_gf, hk_gf, 0.25)
            br_b = _mix(ek_gf, hk_gf, 0.65)
            line(br_a, br_b, 8.2, (238, 214, 118), True)
            line(br_a, br_b, 7.6, (242, 218, 124), False)
            gem_arm = _mix(br_a, br_b, 0.5)
            circle(gem_arm, 2.5, (138, 66, 194), True)
            circle(gem_arm, 2.0, (162, 88, 218), False)
        # Caneleiras douradas com gemas roxas nas pernas
        for leg_k in ("kf", "kb"):
            kp_g = J[leg_k]
            ap_g = J["a" + leg_k[1]]
            gr_a = _mix(kp_g, ap_g, 0.25)
            gr_b = _mix(kp_g, ap_g, 0.72)
            line(gr_a, gr_b, 9.6, (238, 214, 118), True)
            line(gr_a, gr_b, 9.0, (242, 218, 124), False)
            gem_leg = _mix(gr_a, gr_b, 0.5)
            circle(gem_leg, 2.8, (138, 66, 194), True)
            circle(gem_leg, 2.2, (162, 88, 218), False)
    if rig.get("todoroki_attire"):
        hip_td, chest_td = J["hip"], J["chest"]
        collar_td = [
            (chest_td[0] - 6.5, chest_td[1] + 2.0),
            (chest_td[0] - 6.5, chest_td[1] - 5.5),
            (chest_td[0] + 6.5, chest_td[1] - 5.5),
            (chest_td[0] + 6.5, chest_td[1] + 2.0),
        ]
        poly(collar_td, (28, 36, 92), True)
        poly(collar_td, (28, 36, 92), False)
        line((chest_td[0] - 5.0, chest_td[1] - 3.5), (chest_td[0] + 5.0, chest_td[1] - 3.5), 3.4, (196, 202, 214), True)
        line((chest_td[0] - 5.0, chest_td[1] - 3.5), (chest_td[0] + 5.0, chest_td[1] - 3.5), 3.4, (196, 202, 214), False)
        for sh_side in (-1.0, 1.0):
            line((chest_td[0] + sh_side * 5.0, chest_td[1] - 1.0), (chest_td[0] + sh_side * 6.5, chest_td[1] + 9.5), 4.2, (224, 228, 236), True)
            line((chest_td[0] + sh_side * 5.0, chest_td[1] - 1.0), (chest_td[0] + sh_side * 6.5, chest_td[1] + 9.5), 4.2, (224, 228, 236), False)
        line(_add(hip_td, (-7.8, 0.0)), _add(hip_td, (7.8, 0.0)), 5.0, (214, 198, 150), True)
        line(_add(hip_td, (-7.8, 0.0)), _add(hip_td, (7.8, 0.0)), 5.0, (214, 198, 150), False)
        for cyl_x in (-5.2, 4.2):
            line((cyl_x, hip_td[1] + 2.0), (cyl_x, hip_td[1] + 7.5), 3.2, (168, 174, 186), True)
            line((cyl_x, hip_td[1] + 2.0), (cyl_x, hip_td[1] + 7.5), 3.2, (168, 174, 186), False)
        for leg_k in ("kf", "kb"):
            kp_t = J[leg_k]
            ap_t = J["a" + leg_k[1]]
            cuff_p1 = (kp_t[0] + (ap_t[0] - kp_t[0]) * 0.62, kp_t[1] + (ap_t[1] - kp_t[1]) * 0.62)
            line(cuff_p1, ap_t, 8.8, (238, 240, 246), True)
            line(cuff_p1, ap_t, 8.8, (238, 240, 246), False)
        hf_pt = J["hf"]
        hb_pt = J["hb"]
        if pose.get("td_ice_hand"):
            for h_p, r_ic in ((hf_pt, 6.4), (hb_pt, 4.8)):
                tp_ic = T(h_p)
                pygame.draw.circle(surf, (70, 195, 255), tp_ic, max(2, int(round((r_ic + 2.8) * S))))
                pygame.draw.circle(surf, (175, 240, 255), tp_ic, max(2, int(round((r_ic + 1.0) * S))))
                pygame.draw.circle(surf, (242, 255, 255), tp_ic, max(1, int(round(r_ic * S))))
                shards = [
                    [(h_p[0] + 8.5, h_p[1]), (h_p[0] + 2.0, h_p[1] - 5.2), (h_p[0] + 3.5, h_p[1] + 0.5), (h_p[0] + 2.0, h_p[1] + 5.2)],
                    [(h_p[0] + 1.5, h_p[1] - 7.5), (h_p[0] - 2.5, h_p[1] - 2.0), (h_p[0] + 3.0, h_p[1] - 2.0)],
                    [(h_p[0] + 1.5, h_p[1] + 7.5), (h_p[0] - 2.5, h_p[1] + 2.0), (h_p[0] + 3.0, h_p[1] + 2.0)],
                ]
                for sh_p in shards:
                    pygame.draw.polygon(surf, (125, 226, 255), [T(pt_s) for pt_s in sh_p])
                    pygame.draw.polygon(surf, (245, 255, 255), [T(pt_s) for pt_s in sh_p], max(1, int(round(1.0 * S))))
        if pose.get("td_fire_hand"):
            for h_p, r_fr in ((hf_pt, 6.8), (hb_pt, 5.2)):
                tp_fr = T(h_p)
                pygame.draw.circle(surf, (255, 85, 20), tp_fr, max(2, int(round((r_fr + 2.6) * S))))
                pygame.draw.circle(surf, (255, 165, 35), tp_fr, max(2, int(round((r_fr + 0.8) * S))))
                pygame.draw.circle(surf, (255, 240, 155), tp_fr, max(1, int(round(r_fr * S))))
                fl_pts = [(h_p[0] + 8.5, h_p[1] - 1.5), (h_p[0] + 1.5, h_p[1] - 6.0), (h_p[0] - 2.0, h_p[1] + 1.5), (h_p[0] + 2.2, h_p[1] + 5.0)]
                pygame.draw.polygon(surf, (255, 120, 25), [T(p_f) for p_f in fl_pts])
        if pose.get("td_ice_foot"):
            tf_pt = J["toef"]
            tp_tf = T(tf_pt)
            pygame.draw.circle(surf, (70, 195, 255), tp_tf, max(2, int(round(9.4 * S))))
            pygame.draw.circle(surf, (180, 242, 255), tp_tf, max(2, int(round(7.2 * S))))
            pygame.draw.circle(surf, (245, 255, 255), tp_tf, max(1, int(round(4.6 * S))))
            foot_shards = [
                [(tf_pt[0] + 9.0, tf_pt[1] - 1.0), (tf_pt[0] + 2.5, tf_pt[1] - 6.0), (tf_pt[0] + 2.5, tf_pt[1] + 4.5)],
                [(tf_pt[0] + 1.0, tf_pt[1] - 8.5), (tf_pt[0] - 3.0, tf_pt[1] - 2.5), (tf_pt[0] + 3.5, tf_pt[1] - 2.5)],
            ]
            for fsh in foot_shards:
                pygame.draw.polygon(surf, (130, 228, 255), [T(pt_f) for pt_f in fsh])
        if pose.get("td_dual_hands"):
            for h_p, c_out, c_mid, c_in in (
                (hf_pt, (70, 195, 255), (175, 240, 255), (242, 255, 255)),
                (hb_pt, (255, 85, 20), (255, 165, 35), (255, 240, 155)),
            ):
                tp_dh = T(h_p)
                pygame.draw.circle(surf, c_out, tp_dh, max(2, int(round(9.4 * S))))
                pygame.draw.circle(surf, c_mid, tp_dh, max(2, int(round(7.2 * S))))
                pygame.draw.circle(surf, c_in, tp_dh, max(1, int(round(4.6 * S))))
        if pose.get("td_ice_slide"):
            hip_sl = J["hip"]
            tf_sl = J["toef"]
            tb_sl = J["toeb"]
            gy_sl = max(hip_sl[1] + 15.0, tf_sl[1] + 2.0, tb_sl[1] + 2.0)
            slide_p1 = (hip_sl[0] - 42.0, gy_sl)
            slide_p2 = (hip_sl[0] + 46.0, gy_sl + 1.0)
            line(slide_p1, slide_p2, 6.2, (75, 195, 255), True)
            line(slide_p1, slide_p2, 4.6, (215, 252, 255), False)
            for sx_o in (-34.0, -18.0, -2.0, 14.0, 30.0):
                sp_poly = [
                    (hip_sl[0] + sx_o - 3.5, gy_sl + 2.0),
                    (hip_sl[0] + sx_o, gy_sl - 5.5),
                    (hip_sl[0] + sx_o + 3.5, gy_sl + 2.0),
                ]
                pygame.draw.polygon(surf, (155, 236, 255), [T(pt_s) for pt_s in sp_poly])
            pygame.draw.circle(surf, (130, 228, 255), T(tf_sl), max(2, int(round(8.2 * S))))
            pygame.draw.circle(surf, (245, 255, 255), T(tf_sl), max(1, int(round(4.6 * S))))

        if pose.get("td_fire_foot"):
            tf_pt = J["toef"]
            tp_ff = T(tf_pt)
            pygame.draw.circle(surf, (255, 85, 20), tp_ff, max(2, int(round(9.4 * S))))
            pygame.draw.circle(surf, (255, 165, 35), tp_ff, max(2, int(round(7.0 * S))))
            pygame.draw.circle(surf, (255, 240, 155), tp_ff, max(1, int(round(4.6 * S))))
            fl_foot = [(tf_pt[0] + 9.0, tf_pt[1] - 1.5), (tf_pt[0] + 2.0, tf_pt[1] - 6.5), (tf_pt[0] - 2.5, tf_pt[1] + 1.5), (tf_pt[0] + 2.5, tf_pt[1] + 5.0)]
            pygame.draw.polygon(surf, (255, 120, 25), [T(p_ff) for p_ff in fl_foot])

        if rig.get("mui_attire"):
            c_m, hip_m, chest_m = J["head"], J["hip"], J["chest"]
        if rig.get("gohan_beast_attire"):
            # Mecha frontal caindo sobre a testa + olhos vermelhos intensos do Gohan Beast
            line((c[0] - 2.5, c[1] - 6.0), (c[0] + 1.5, c[1] + 3.5), 2.4, (226, 232, 248), True)
            line((c[0] - 2.5, c[1] - 6.0), (c[0] + 1.5, c[1] + 3.5), 2.0, (242, 246, 255), False)
            pygame.draw.line(surf, (235, 28, 48), T((c[0] + 2.8, c[1] + 0.4)), T((c[0] + 7.2, c[1] + 0.4)), w_(2.2))
            pygame.draw.circle(surf, (255, 70, 90), T((c[0] + 5.2, c[1] + 0.4)), max(1, int(round(1.1 * S))))
        if rig.get("mui_attire"):
            # Olhos prateados brilhantes caracteristicos do Instinto Superior com contorno escuro
            pygame.draw.line(surf, (18, 22, 32), T((c_m[0] + 2.4, c_m[1] + 0.4)), T((c_m[0] + 7.6, c_m[1] + 0.4)), w_(2.6))
            pygame.draw.line(surf, (225, 245, 255), T((c_m[0] + 3.0, c_m[1] + 0.4)), T((c_m[0] + 7.0, c_m[1] + 0.4)), w_(1.6))
            # Mechas prateadas / branco-azuladas espetadas no cabelo MUI
            for dx_s, dy_s, ex_s, ey_s in (
                (-6.5, -5.5, -11.5, -18.5),
                (-1.0, -7.0, -1.5, -26.5),
                (4.5, -6.0, 8.0, -21.0),
                (8.5, -4.5, 14.0, -13.5),
            ):
                pygame.draw.line(surf, (150, 175, 215), T((c_m[0] + dx_s, c_m[1] + dy_s)), T((c_m[0] + ex_s, c_m[1] + ey_s)), w_(1.7))
                pygame.draw.line(surf, (235, 248, 255), T((c_m[0] + dx_s + 0.9, c_m[1] + dy_s)), T((c_m[0] + ex_s + 0.9, c_m[1] + ey_s)), w_(1.1))
            # Faixa rasgada/escura na cintura sobre a calca laranja
            line(_add(hip_m, (-8.0, 1.5)), _add(hip_m, (8.0, 1.5)), 4.5, (28, 36, 78), True)
            line(_add(hip_m, (-8.0, 1.5)), _add(hip_m, (8.0, 1.5)), 4.5, (28, 36, 78), False)
            if rig.get("mui_attire") and (pose.get("mui_blue_trail") or pose.get("mui_pendulum")):
                hip_bt, head_bt = J["hip"], J["head"]
                if pose.get("mui_pendulum"):
                    arc_mui = []
                    for kp_m in range(-5, 6):
                        am = math.radians(-165 + kp_m * 16)
                        arc_mui.append(T((hip_bt[0] - 6.0 + math.cos(am) * 20.0, head_bt[1] - 3.0 + math.sin(am) * 14.0)))
                    if len(arc_mui) >= 2:
                        pygame.draw.lines(surf, (75, 175, 255), False, arc_mui, max(2, int(round(2.8 * S))))
                        pygame.draw.lines(surf, (225, 248, 255), False, arc_mui, max(1, int(round(1.3 * S))))
                for k_tr in range(1, 4):
                    ox_t = -k_tr * 10.0
                    pygame.draw.line(surf, (75, 175, 255), T((hip_bt[0] + ox_t, head_bt[1] - 4.0)), T((hip_bt[0] + ox_t - 7.0, hip_bt[1] + 8.0)), max(2, int(round((3.2 - k_tr * 0.6) * S))))
                    pygame.draw.line(surf, (215, 245, 255), T((hip_bt[0] + ox_t, head_bt[1] - 4.0)), T((hip_bt[0] + ox_t - 7.0, hip_bt[1] + 8.0)), max(1, int(round(1.4 * S))))
            if pose.get("mui_aura") or rig.get("mui_aura"):
                # Chamas/aura prateada e azulada envolvendo o corpo
                for k_au in range(8):
                    ang_a = math.radians(-160 + k_au * 46)
                    ax1 = hip_m[0] + math.cos(ang_a) * 15.0
                    ay1 = hip_m[1] - 14.0 + math.sin(ang_a) * 20.0
                    ax2 = ax1 + math.cos(ang_a - 0.25) * 11.0
                    ay2 = ay1 - 10.0 + math.sin(ang_a - 0.25) * 9.0
                    c_out_a = (95, 185, 255) if k_au % 2 == 0 else (215, 238, 255)
                    c_in_a = (242, 250, 255)
                    line((ax1, ay1), (ax2, ay2), 2.5, c_out_a, True)
                    line((ax1, ay1), (ax2, ay2), 2.2, c_in_a, False)
            if pose.get("mui_heaven_beam"):
                # Coluna de energia prateada e azulada descendo de cima para o impacto
                tp_b = T((hip_m[0] + 10.0, hip_m[1] - 18.0))
                pygame.draw.line(surf, (85, 180, 255), (int(tp_b[0]), 0), (int(tp_b[0]), int(tp_b[1] + 24 * S)), max(4, int(round(12 * S))))
                pygame.draw.line(surf, (238, 250, 255), (int(tp_b[0]), 0), (int(tp_b[0]), int(tp_b[1] + 24 * S)), max(2, int(round(6 * S))))

        if rig.get("sukuna_attire"):
            c_sk, hip_sk, chest_sk = J["head"], J["hip"], J["chest"]
            dom_on = bool(pose.get("sukuna_dominant") or rig.get("sukuna_dominant"))
            mk_col = (14, 10, 18) if not dom_on else (8, 4, 12)
            mk_w = 1.7 if not dom_on else 2.2
            # Marcas na testa (tres marcas verticais/inclinadas caracteristicas do Sukuna)
            pygame.draw.line(surf, mk_col, T((c_sk[0] + 1.5, c_sk[1] - 6.8)), T((c_sk[0] + 2.2, c_sk[1] - 3.6)), max(1, int(round(mk_w * S))))
            pygame.draw.line(surf, mk_col, T((c_sk[0] + 3.8, c_sk[1] - 7.2)), T((c_sk[0] + 3.8, c_sk[1] - 3.4)), max(1, int(round(mk_w * S))))
            pygame.draw.line(surf, mk_col, T((c_sk[0] + 6.0, c_sk[1] - 6.8)), T((c_sk[0] + 5.3, c_sk[1] - 3.6)), max(1, int(round(mk_w * S))))
            # Marca na ponte do nariz e ao redor do olho / bochecha / queixo
            pygame.draw.line(surf, mk_col, T((c_sk[0] + 2.5, c_sk[1] + 2.2)), T((c_sk[0] + 5.8, c_sk[1] + 2.4)), max(1, int(round(mk_w * S))))
            pygame.draw.line(surf, mk_col, T((c_sk[0] + 7.6, c_sk[1] + 1.8)), T((c_sk[0] + 9.4, c_sk[1] + 4.2)), max(1, int(round(1.5 * S))))
            pygame.draw.line(surf, mk_col, T((c_sk[0] + 8.4, c_sk[1] + 4.6)), T((c_sk[0] + 7.0, c_sk[1] + 7.4)), max(1, int(round(1.5 * S))))
            # Marcas nos ombros/bracos e tronco
            for j_key in ("ef", "eb", "hf", "hb"):
                jp = J.get(j_key)
                if jp is not None:
                    pygame.draw.line(surf, mk_col, T((jp[0] - 2.0, jp[1] - 1.5)), T((jp[0] + 2.0, jp[1] + 1.5)), max(1, int(round(1.4 * S))))
            pygame.draw.line(surf, mk_col, T((chest_sk[0] - 2.0, chest_sk[1] + 2.0)), T((chest_sk[0] + 2.0, chest_sk[1] + 5.0)), max(1, int(round(1.4 * S))))
            if dom_on:
                pygame.draw.line(surf, (235, 32, 58), T((c_sk[0] + 3.0, c_sk[1] + 0.5)), T((c_sk[0] + 7.2, c_sk[1] + 0.5)), max(1, int(round(2.1 * S))))

    if rig.get("orange_piccolo_attire"):
        # Identifica qual mão está efetivamente socando (estendida ou bem avançada)
        sf_v = float(pose.get("stretch_f", 1.0))
        sb_v = float(pose.get("stretch_b", 1.0))
        active_hand = None
        if sb_v > 1.25 and sb_v >= sf_v and J["hb"][0] > J["hf"][0] + 4.0:
            active_hand = J["hb"]
        elif sf_v > 1.08 or (abs(float(pose.get("lean", 6.0))) > 11.0 and J["hf"][0] > J["hip"][0] + 8.0):
            active_hand = J["hf"]
        # Identifica qual perna está efetivamente chutando (elevada/esticada)
        slf_v = float(pose.get("stretch_lf", 1.0))
        th_f, sh_f = pose.get("leg_f", (22.0, 3.0))
        th_b, sh_b = pose.get("leg_b", (-24.0, -10.0))
        active_foot = None
        if th_f > 48.0 or sh_f > 48.0 or slf_v > 1.12:
            active_foot = J["toef"]
        elif th_b > 42.0 or sh_b > 42.0:
            active_foot = J["toeb"]
        dust_pts = []
        if active_hand is not None:
            dust_pts.extend([
                (active_hand[0], active_hand[1], 4.0),
                (active_hand[0] - 4.5, active_hand[1] - 3.2, 2.1),
                (active_hand[0] - 7.0, active_hand[1] + 2.2, 1.7),
            ])
        if active_foot is not None:
            dust_pts.extend([
                (active_foot[0], active_foot[1], 3.8),
                (active_foot[0] - 4.5, active_foot[1] - 2.8, 2.0),
                (active_foot[0] - 6.5, active_foot[1] + 2.0, 1.6),
            ])
        for dx_p, dy_p, rad_p in dust_pts:
            pt_d = T((dx_p, dy_p))
            pygame.draw.circle(surf, (255, 208, 36, 215), pt_d, max(1, int(round((rad_p + 1.4) * S))))
            pygame.draw.circle(surf, (255, 252, 185, 255), pt_d, max(1, int(round(rad_p * S))))
    if rig.get("base_vegeta_attire"):
        # Biqueiras douradas nas botas brancas sem quadrado amarelo no braço
        for lk_bv in ("kf", "kb"):
            ap_bv = J["a" + lk_bv[1]]
            tp_bv = J["toe" + lk_bv[1]]
            toe_b = _mix(ap_bv, tp_bv, 0.52)
            line(toe_b, tp_bv, 5.4, (236, 188, 46), True)
            line(toe_b, tp_bv, 5.4, (236, 188, 46), False)
    if pose.get("god_red_paralyze_aura"):
        hip_gp = J["hip"]
        for k_gp in range(8):
            ang_gp = math.radians(-160 + k_gp * 46)
            gx1 = hip_gp[0] + math.cos(ang_gp) * 15.0
            gy1 = hip_gp[1] - 14.0 + math.sin(ang_gp) * 20.0
            gx2 = gx1 + math.cos(ang_gp - 0.25) * 11.0
            gy2 = gy1 - 10.0 + math.sin(ang_gp - 0.25) * 9.0
            line((gx1, gy1), (gx2, gy2), 2.8, (220, 24, 42), True)
            line((gx1, gy1), (gx2, gy2), 2.2, (255, 72, 88), False)
    if rig.get("mystic_gohan_attire"):
        hc_mg = J["head"]
        line((hc_mg[0] + 1.8, hc_mg[1] - 6.5), (hc_mg[0] + 3.6, hc_mg[1] - 1.2), 2.1, (24, 24, 34), True)
        line((hc_mg[0] + 1.8, hc_mg[1] - 6.5), (hc_mg[0] + 3.6, hc_mg[1] - 1.2), 1.8, (28, 28, 40), False)
        if pose.get("mystic_masenko_charge"):
            hf_mg = J["hf"]
            tp_mg = T(hf_mg)
            pygame.draw.circle(surf, (255, 138, 24), tp_mg, max(2, int(round(9.5 * S))))
            pygame.draw.circle(surf, (255, 225, 95), tp_mg, max(2, int(round(6.2 * S))))
            pygame.draw.circle(surf, (255, 255, 255), tp_mg, max(1, int(round(3.2 * S))))
    if rig.get("teen_gohan_attire"):
        hc_tg = J["head"]
        pygame.draw.line(surf, (186, 32, 42), T((hc_tg[0] + 1.5, hc_tg[1] - 3.5)), T((hc_tg[0] + 5.0, hc_tg[1] - 1.5)), max(1, int(round(1.3 * S))))
        for ak_tg in ("f", "b"):
            ek_t, hk_t = J["e" + ak_tg], J["h" + ak_tg]
            wr_a, wr_b = _mix(ek_t, hk_t, 0.72), _mix(ek_t, hk_t, 0.90)
            line(wr_a, wr_b, 4.0, (36, 118, 212), True)
            line(wr_a, wr_b, 3.6, (48, 138, 232), False)
    if rig.get("sanji_attire"):
        hip_sj, chest_sj, head_sj = J["hip"], J["chest"], J["head"]
        # Sobrancelha enrolada (espiral) e franja menor cobrindo parcialmente o olho esquerdo
        pygame.draw.circle(surf, (176, 136, 22), T((head_sj[0] + 3.4, head_sj[1] - 1.2)), max(1, int(round(1.4 * S))), max(1, int(round(1.1 * S))))
        bang_pts = [(head_sj[0] + 2.0, head_sj[1] - 6.2), (head_sj[0] + 6.4, head_sj[1] - 4.2), (head_sj[0] + 7.4, head_sj[1] + 2.4), (head_sj[0] + 4.4, head_sj[1] + 1.8)]
        poly(bang_pts, rig["hair"], True)
        poly(bang_pts, rig["hair"], False)
        # Cavanhaque no queixo do Sanji
        goatee_pts = [(head_sj[0] + 4.5, head_sj[1] + 6.8), (head_sj[0] + 7.2, head_sj[1] + 6.8), (head_sj[0] + 6.4, head_sj[1] + 9.6), (head_sj[0] + 4.8, head_sj[1] + 9.4)]
        poly(goatee_pts, (62, 48, 22), False)
        # Lapela/camisa dourada visível no peito + botões dourados do paletó azul-marinho
        lapel_pts = [(chest_sj[0] + 1.0, chest_sj[1] - 1.0), (chest_sj[0] + 5.8, chest_sj[1] + 1.0), (chest_sj[0] + 3.2, chest_sj[1] + 8.5)]
        poly(lapel_pts, (236, 184, 42), False)
        for by_o in (1.5, 5.2):
            pygame.draw.circle(surf, (242, 196, 52), T((chest_sj[0] + 4.4, chest_sj[1] + by_o)), max(1, int(round(1.35 * S))))
        # VFX de chamas nos pés com fade-in e fade-out suaves
        if pose.get("sanji_diable_flame") or pose.get("sanji_ifrit_flame"):
            fade_k = max(0.0, min(1.0, float(pose.get("flame_fade", 1.0))))
            if fade_k > 0.02:
                is_ifrit = bool(pose.get("sanji_ifrit_flame"))
                c_glow_s = (35, 135, 255) if is_ifrit else (235, 68, 15)
                c_mid_s = (75, 205, 255) if is_ifrit else (255, 145, 25)
                c_core_s = (235, 252, 255) if is_ifrit else (255, 245, 165)
                fl_layer = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
                a_glow = int(175 * fade_k)
                a_mid = int(225 * fade_k)
                a_core = int(250 * fade_k)
                sc_f = 0.45 + 0.55 * fade_k
                for foot_k in ("af", "ab", "toef", "toeb"):
                    fp_s = J.get(foot_k)
                    if fp_s is not None:
                        tp_f = T(fp_s)
                        r_g = max(1, int(round(7.5 * sc_f * S)))
                        r_m = max(1, int(round(5.0 * sc_f * S)))
                        r_c = max(1, int(round(2.5 * sc_f * S)))
                        pygame.draw.circle(fl_layer, c_glow_s + (a_glow,), tp_f, r_g)
                        pygame.draw.circle(fl_layer, c_mid_s + (a_mid,), tp_f, r_m)
                        pygame.draw.circle(fl_layer, c_core_s + (a_core,), tp_f, r_c)
                        for k_fl in range(6):
                            ang_f = math.radians(-165 + k_fl * 34)
                            f1 = (fp_s[0] + math.cos(ang_f) * 3.5 * sc_f, fp_s[1] + math.sin(ang_f) * 3.5 * sc_f)
                            f2 = (f1[0] + math.cos(ang_f - 0.25) * 10.5 * sc_f, f1[1] - 8.5 * sc_f + math.sin(ang_f - 0.25) * 8.5 * sc_f)
                            p1_t, p2_t = T(f1), T(f2)
                            pygame.draw.line(fl_layer, c_glow_s + (a_glow,), p1_t, p2_t, max(1, int(round(3.2 * S))))
                            pygame.draw.line(fl_layer, c_mid_s + (a_mid,), p1_t, p2_t, max(1, int(round(1.8 * S))))
                            m1_t, m2_t = T(_mix(f1, f2, 0.2)), T(_mix(f1, f2, 0.75))
                            pygame.draw.line(fl_layer, c_core_s + (a_core,), m1_t, m2_t, max(1, int(round(1.0 * S))))
                surf.blit(fl_layer, (0, 0))
    if rig.get("vegetto_attire"):
        c_vg, hip_vg, chest_vg, sh_vg = J["head"], J["hip"], J["chest"], J["sh"]
        navy_gi = (34, 78, 178)
        navy_dk = (24, 58, 142)
        orange_in = (242, 128, 26)
        sash_blue = (52, 132, 232)
        glove_w = (244, 246, 252)
        boot_w = (244, 246, 252)
        gold_tip = (232, 178, 44)
        # Camisa laranja por dentro do V do gi azul-marinho
        v_orange = [
            (chest_vg[0] - 2.5, chest_vg[1] - 2.0),
            (chest_vg[0] + 7.2, chest_vg[1] - 2.0),
            (chest_vg[0] + 3.2, chest_vg[1] + 7.5),
        ]
        poly(v_orange, orange_in, True)
        poly(v_orange, orange_in, False)
        # Borda laranja da manga no ombro
        circle(_add(sh_vg, (0.5, 0.5)), 4.6, orange_in, True)
        circle(_add(sh_vg, (0.5, 0.5)), 4.0, orange_in, False)
        # Faixa azul na cintura do Vegetto
        line(_add(hip_vg, (-7.8, -0.5)), _add(hip_vg, (7.8, -0.5)), 5.0, sash_blue, True)
        line(_add(hip_vg, (-7.8, -0.5)), _add(hip_vg, (7.8, -0.5)), 4.6, sash_blue, False)
        # Luvas brancas com punhos largos (como na imagem)
        for ak_vg in ("f", "b"):
            ek_v, hk_v = J["e" + ak_vg], J["h" + ak_vg]
            cuff_a = _mix(ek_v, hk_v, 0.52)
            cuff_b = _mix(ek_v, hk_v, 0.85)
            line(cuff_a, cuff_b, 6.8, glove_w, True)
            line(cuff_a, cuff_b, 6.2, glove_w, False)
            circle(hk_v, 4.4, glove_w, True)
            circle(hk_v, 4.2, glove_w, False)
        # Botas brancas com cano alto e biqueira dourada
        for lk_vg in ("kf", "kb"):
            kp_v = J[lk_vg]
            ap_v = J["a" + lk_vg[1]]
            tp_v = J["toe" + lk_vg[1]]
            shin_top = _mix(kp_v, ap_v, 0.34)
            line(shin_top, ap_v, 8.8, boot_w, True)
            line(shin_top, ap_v, 8.2, boot_w, False)
            line(ap_v, tp_v, 6.2, boot_w, True)
            line(ap_v, tp_v, 5.8, boot_w, False)
            toe_gold = _mix(ap_v, tp_v, 0.52)
            line(toe_gold, tp_v, 5.6, gold_tip, True)
            line(toe_gold, tp_v, 5.2, gold_tip, False)
        # Mecha dupla frontal caindo na testa + Brincos Potara dourados nas orelhas
        hair_c = rig["hair"]
        for fx0, fy0, fx1, fy1 in ((2.2, -6.5, 4.2, 0.8), (5.5, -6.0, 6.8, 0.4)):
            line((c_vg[0] + fx0, c_vg[1] + fy0), (c_vg[0] + fx1, c_vg[1] + fy1), 2.1, hair_c, True)
            line((c_vg[0] + fx0, c_vg[1] + fy0), (c_vg[0] + fx1, c_vg[1] + fy1), 1.8, hair_c, False)
        ear_pt = (c_vg[0] - 1.5, c_vg[1] + 4.8)
        line((ear_pt[0], ear_pt[1] - 2.0), ear_pt, 1.3, (242, 198, 52), False)
        circle(ear_pt, 2.2, (246, 206, 56), True)
        circle(ear_pt, 1.8, (255, 228, 92), False)
        # Spirit Sword (espada amarela com contorno branco)
        if pose.get("vegetto_spirit_sword"):
            hf_v = J["hf"]
            sw_len = float(pose.get("vegetto_sword_len", 58.0))
            sw_ang = math.radians(pose.get("vegetto_sword_angle", -8.0))
            tip_v = (hf_v[0] + math.cos(sw_ang) * sw_len, hf_v[1] + math.sin(sw_ang) * sw_len)
            pa_vs, pb_vs = T(hf_v), T(tip_v)
            w_out_vs = max(3, int(round(9.2 * S)))
            w_yel_vs = max(2, int(round(6.2 * S)))
            w_hi_vs = max(1, int(round(2.6 * S)))
            pygame.draw.line(surf, (248, 250, 255), pa_vs, pb_vs, w_out_vs)
            pygame.draw.circle(surf, (248, 250, 255), pa_vs, max(1, w_out_vs // 2))
            pygame.draw.circle(surf, (248, 250, 255), pb_vs, max(1, w_out_vs // 2))
            pygame.draw.line(surf, (252, 214, 42), pa_vs, pb_vs, w_yel_vs)
            pygame.draw.circle(surf, (252, 214, 42), pa_vs, max(1, w_yel_vs // 2))
            pygame.draw.circle(surf, (252, 214, 42), pb_vs, max(1, w_yel_vs // 2))
            pygame.draw.line(surf, (255, 244, 140), pa_vs, pb_vs, w_hi_vs)
            if pose.get("vegetto_sword_slash"):
                s_dir_v = float(pose.get("vegetto_slash_dir", -8.0))
                arc_v = []
                for k_sv in range(-3, 4):
                    a_sv = math.radians(s_dir_v + k_sv * 15.0)
                    arc_v.append(T((hf_v[0] + 6.0 + math.cos(a_sv) * (sw_len * 0.72), hf_v[1] + math.sin(a_sv) * (sw_len * 0.72))))
                if len(arc_v) >= 2:
                    pygame.draw.lines(surf, (248, 250, 255), False, arc_v, max(3, int(round(5.2 * S))))
                    pygame.draw.lines(surf, (252, 214, 42), False, arc_v, max(2, int(round(2.8 * S))))
        if pose.get("vegetto_gold_fist"):
            hf_v = J["hf"]
            tp_vg = T(hf_v)
            pygame.draw.circle(surf, (255, 196, 42), tp_vg, max(2, int(round(9.0 * S))))
            pygame.draw.circle(surf, (255, 242, 145), tp_vg, max(2, int(round(5.6 * S))))
            pygame.draw.circle(surf, (255, 255, 235), tp_vg, max(1, int(round(2.8 * S))))
    if rig.get("gogeta_attire"):
        c_gg, hip_gg, chest_gg, sh_gg = J["head"], J["hip"], J["chest"], J["sh"]
        vest_dark = (38, 42, 54)
        sash_gold = (224, 198, 54)
        belt_blue = (34, 112, 174)
        cuff_dark = (38, 42, 54)
        # Colete escuro da fusão Metamoru sobre o torso
        vest_pts = [
            (chest_gg[0] - 8.5, chest_gg[1] - 1.5),
            (chest_gg[0] + 7.5, chest_gg[1] - 1.5),
            (chest_gg[0] + 6.5, chest_gg[1] + 10.5),
            (chest_gg[0] - 8.5, chest_gg[1] + 10.5),
        ]
        poly(vest_pts, vest_dark, True)
        poly(vest_pts, vest_dark, False)
        # Abertura frontal do peitoral à mostra com definição muscular
        front_skin = [
            (chest_gg[0] + 1.5, chest_gg[1] - 1.0),
            (chest_gg[0] + 7.2, chest_gg[1] - 1.0),
            (chest_gg[0] + 6.2, chest_gg[1] + 10.0),
            (chest_gg[0] + 1.5, chest_gg[1] + 10.0),
        ]
        poly(front_skin, skin, False)
        pygame.draw.line(surf, (158, 102, 74), T((chest_gg[0] + 3.8, chest_gg[1] + 1.0)), T((chest_gg[0] + 3.8, chest_gg[1] + 9.5)), max(1, int(round(1.3 * S))))
        # Faixa amarela/dourada volumosa nas ombreiras/pescoço
        for sh_s in (-1.0, 1.0):
            sp_c = (chest_gg[0] + sh_s * 7.8, chest_gg[1] - 1.5)
            circle(sp_c, 4.8, sash_gold, True)
            circle(sp_c, 4.2, sash_gold, False)
        # Faixa azul na cintura + ponta caindo ao lado
        line(_add(hip_gg, (-8.0, -0.5)), _add(hip_gg, (8.0, -0.5)), 5.2, belt_blue, True)
        line(_add(hip_gg, (-8.0, -0.5)), _add(hip_gg, (8.0, -0.5)), 4.6, belt_blue, False)
        line(_add(hip_gg, (-4.5, 1.0)), _add(hip_gg, (-9.5, 13.0)), 3.2, belt_blue, True)
        line(_add(hip_gg, (-4.5, 1.0)), _add(hip_gg, (-9.5, 13.0)), 2.8, belt_blue, False)
        # Bracelete no pulso (mão permanece descoberta)
        for ak_gg in ("f", "b"):
            ek_g, hk_g = J["e" + ak_gg], J["h" + ak_gg]
            line(_mix(ek_g, hk_g, 0.78), _mix(ek_g, hk_g, 0.90), 5.6, cuff_dark, True)
            line(_mix(ek_g, hk_g, 0.78), _mix(ek_g, hk_g, 0.90), 5.0, cuff_dark, False)
            circle(hk_g, pose.get("fist_" + ak_gg, 3.8), skin, True)
            circle(hk_g, pose.get("fist_" + ak_gg, 3.8), skin, False)
        # Canelas envoltas em faixa azul + sapatos escuros
        for lk_gg in ("kf", "kb"):
            kp_g = J[lk_gg]
            ap_g = J["a" + lk_gg[1]]
            tp_g = J["toe" + lk_gg[1]]
            line(_mix(kp_g, ap_g, 0.36), ap_g, 8.6, belt_blue, True)
            line(_mix(kp_g, ap_g, 0.36), ap_g, 8.0, belt_blue, False)
            line(ap_g, tp_g, 6.4, cuff_dark, True)
            line(ap_g, tp_g, 5.8, cuff_dark, False)
        # Mecha dupla frontal caindo na testa
        hair_cg = rig["hair"]
        for fx0, fy0, fx1, fy1 in ((2.0, -6.5, 3.8, 0.6), (5.2, -6.0, 6.6, 0.2)):
            line((c_gg[0] + fx0, c_gg[1] + fy0), (c_gg[0] + fx1, c_gg[1] + fy1), 2.1, hair_cg, True)
            line((c_gg[0] + fx0, c_gg[1] + fy0), (c_gg[0] + fx1, c_gg[1] + fy1), 1.8, hair_cg, False)
        if pose.get("vegetto_gold_fist"):
            hf_g = J["hf"]
            tp_gg = T(hf_g)
            pygame.draw.circle(surf, (255, 196, 42), tp_gg, max(2, int(round(9.0 * S))))
            pygame.draw.circle(surf, (255, 242, 145), tp_gg, max(2, int(round(5.6 * S))))
            pygame.draw.circle(surf, (255, 255, 235), tp_gg, max(1, int(round(2.8 * S))))
    if rig.get("gogeta_ssj4_attire"):
        c_g4, hip_g4, chest_g4, sh_g4 = J["head"], J["hip"], J["chest"], J["sh"]
        fur_red = (138, 34, 42)
        vest_dk = (36, 38, 48)
        sh_gold = (232, 178, 42)
        sash_bl = (38, 132, 232)
        # Cauda vermelha longa curvada atrás do Gogeta SSJ4
        tail_pts = [
            (hip_g4[0] - 6.0, hip_g4[1] + 2.0),
            (hip_g4[0] - 20.0, hip_g4[1] + 6.0),
            (hip_g4[0] - 28.0, hip_g4[1] - 4.0),
            (hip_g4[0] - 24.0, hip_g4[1] - 18.0),
            (hip_g4[0] - 14.0, hip_g4[1] - 22.0),
        ]
        for out_t4 in (True, False):
            line(tail_pts[0], tail_pts[1], 6.4, fur_red, out_t4)
            line(tail_pts[1], tail_pts[2], 5.6, fur_red, out_t4)
            line(tail_pts[2], tail_pts[3], 4.8, fur_red, out_t4)
            line(tail_pts[3], tail_pts[4], 4.0, fur_red, out_t4)
        # Colete escuro da fusão com abertura no peito mostrando pele/pelagem
        vest4_pts = [
            (chest_g4[0] - 8.5, chest_g4[1] - 1.5),
            (chest_g4[0] + 7.5, chest_g4[1] - 1.5),
            (chest_g4[0] + 6.5, chest_g4[1] + 10.5),
            (chest_g4[0] - 8.5, chest_g4[1] + 10.5),
        ]
        poly(vest4_pts, vest_dk, True)
        poly(vest4_pts, vest_dk, False)
        front4 = [
            (chest_g4[0] + 1.5, chest_g4[1] - 1.0),
            (chest_g4[0] + 7.2, chest_g4[1] - 1.0),
            (chest_g4[0] + 6.2, chest_g4[1] + 10.0),
            (chest_g4[0] + 1.5, chest_g4[1] + 10.0),
        ]
        poly(front4, skin, False)
        # Ombreiras douradas + faixa azul na cintura
        for sh_s4 in (-1.0, 1.0):
            sp4 = (chest_g4[0] + sh_s4 * 7.8, chest_g4[1] - 1.5)
            circle(sp4, 4.8, sh_gold, True)
            circle(sp4, 4.2, sh_gold, False)
        line(_add(hip_g4, (-8.0, -0.5)), _add(hip_g4, (8.0, -0.5)), 5.2, sash_bl, True)
        line(_add(hip_g4, (-8.0, -0.5)), _add(hip_g4, (8.0, -0.5)), 4.6, sash_bl, False)
        line(_add(hip_g4, (-4.5, 1.0)), _add(hip_g4, (-9.5, 13.0)), 3.2, sash_bl, True)
        line(_add(hip_g4, (-4.5, 1.0)), _add(hip_g4, (-9.5, 13.0)), 2.8, sash_bl, False)
        # Bracelete no pulso (mão permanece descoberta)
        for ak_g4 in ("f", "b"):
            ek4, hk4 = J["e" + ak_g4], J["h" + ak_g4]
            line(_mix(ek4, hk4, 0.78), _mix(ek4, hk4, 0.90), 5.6, vest_dk, True)
            line(_mix(ek4, hk4, 0.78), _mix(ek4, hk4, 0.90), 5.0, vest_dk, False)
            circle(hk4, pose.get("fist_" + ak_g4, 3.8), skin, True)
            circle(hk4, pose.get("fist_" + ak_g4, 3.8), skin, False)
        # Canelas envoltas em faixa azul + sapatos escuros
        for lk_g4 in ("kf", "kb"):
            kp4 = J[lk_g4]
            ap4 = J["a" + lk_g4[1]]
            tp4 = J["toe" + lk_g4[1]]
            line(_mix(kp4, ap4, 0.36), ap4, 8.6, sash_bl, True)
            line(_mix(kp4, ap4, 0.36), ap4, 8.0, sash_bl, False)
            line(ap4, tp4, 6.4, vest_dk, True)
            line(ap4, tp4, 5.8, vest_dk, False)
        # Mecha dupla frontal caindo na testa no SSJ4
        for fx0, fy0, fx1, fy1 in ((2.0, -6.5, 3.8, 0.8), (5.2, -6.0, 6.6, 0.4)):
            line((c_g4[0] + fx0, c_g4[1] + fy0), (c_g4[0] + fx1, c_g4[1] + fy1), 2.1, rig["hair"], True)
            line((c_g4[0] + fx0, c_g4[1] + fy0), (c_g4[0] + fx1, c_g4[1] + fy1), 1.8, rig["hair"], False)
        if pose.get("vegetto_gold_fist"):
            hf_g4 = J["hf"]
            tp_g4 = T(hf_g4)
            pygame.draw.circle(surf, (255, 72, 88), tp_g4, max(2, int(round(9.0 * S))))
            pygame.draw.circle(surf, (255, 185, 195), tp_g4, max(2, int(round(5.6 * S))))
            pygame.draw.circle(surf, (255, 245, 245), tp_g4, max(1, int(round(2.8 * S))))
    if rig.get("luffy_gear4_attire"):
        c_g4, hip_g4, chest_g4, sh_g4 = J["head"], J["hip"], J["chest"], J["sh"]
        g4_blk = (16, 12, 22)
        g4_crimson = (176, 26, 54)
        g4_hi = (248, 165, 195)
        g4_red_tat = (178, 34, 42)
        g4_mus_sh = (158, 102, 74)

        # Sobrancelha e olho do Boundman posicionados no rosto antes dos braços/punhos de Haki
        pygame.draw.line(surf, (18, 14, 24), T((c_g4[0] + 1.6, c_g4[1] - 1.6)), T((c_g4[0] + 7.2, c_g4[1] - 0.8)), max(2, int(round(2.0 * S))))
        pygame.draw.line(surf, (245, 248, 252), T((c_g4[0] + 3.6, c_g4[1] + 0.6)), T((c_g4[0] + 6.2, c_g4[1] + 0.6)), max(1, int(round(1.6 * S))))
        pygame.draw.line(surf, (18, 14, 24), T((c_g4[0] + 4.8, c_g4[1] + 0.6)), T((c_g4[0] + 6.2, c_g4[1] + 0.6)), max(1, int(round(1.6 * S))))

        # Chapéu de palha pendurado nas costas + cordão no pescoço
        hat_c = (chest_g4[0] - 13.0, chest_g4[1] - 5.5)
        pygame.draw.ellipse(surf, (24, 16, 30), (int((hat_c[0] - 9.5) * B + dx) * S, int((hat_c[1] - 6.0) * B + dy) * S, max(4, int(19 * B * S)), max(3, int(12 * B * S))))
        pygame.draw.ellipse(surf, (236, 192, 62), (int((hat_c[0] - 8.5) * B + dx) * S, int((hat_c[1] - 5.0) * B + dy) * S, max(3, int(17 * B * S)), max(2, int(10 * B * S))))
        line((chest_g4[0] - 4.5, chest_g4[1] - 5.5), (chest_g4[0] + 6.5, chest_g4[1] - 3.0), 1.5, (238, 236, 232), False)

        # Tronco bem mais alto e gordo inflado do Boundman com músculos definidos e cicatriz em X
        belly_poly = [
            (chest_g4[0] - 17.5, chest_g4[1] - 3.5),
            (chest_g4[0] + 17.5, chest_g4[1] - 3.5),
            (hip_g4[0] + 18.8, hip_g4[1] + 3.0),
            (hip_g4[0] - 18.8, hip_g4[1] + 3.0),
        ]
        poly(belly_poly, skin, True)
        poly(belly_poly, skin, False)

        # Colete vermelho aberto nas laterais do tronco inflado
        for side_v, x_in, x_out in ((-1, -8.5, -18.5), (1, 10.5, 18.2)):
            vest_p = [
                (chest_g4[0] + x_in, chest_g4[1] - 3.0),
                (chest_g4[0] + x_out, chest_g4[1] - 2.0),
                (hip_g4[0] + x_out, hip_g4[1] - 1.0),
                (hip_g4[0] + x_in, hip_g4[1] - 1.0),
            ]
            poly(vest_p, (212, 34, 42), True)
            poly(vest_p, (212, 34, 42), False)

        # Marcas tribais vermelho-escuras de Haki no peitoral e ombros
        for tx0, ty0, tx1, ty1 in (
            (-8.5, -1.5, -3.0, 5.5),
            (-5.5, 2.0, -11.0, 6.8),
            (8.5, -1.5, 4.0, 5.5),
            (7.0, 2.0, 12.0, 6.8),
        ):
            line((chest_g4[0] + tx0, chest_g4[1] + ty0), (chest_g4[0] + tx1, chest_g4[1] + ty1), 2.8, g4_red_tat, False)

        # Cicatriz em X grande no centro do peito
        pygame.draw.line(surf, (176, 86, 82), T((chest_g4[0] - 3.0, chest_g4[1] + 1.0)), T((chest_g4[0] + 6.5, chest_g4[1] + 8.5)), max(1, int(round(2.0 * S))))
        pygame.draw.line(surf, (176, 86, 82), T((chest_g4[0] + 6.5, chest_g4[1] + 1.0)), T((chest_g4[0] - 3.0, chest_g4[1] + 8.5)), max(1, int(round(2.0 * S))))

        # Peitoral inferior e 6 gomos abdominais do Boundman mais largo
        pygame.draw.line(surf, g4_mus_sh, T((chest_g4[0] - 9.5, chest_g4[1] + 9.0)), T((chest_g4[0] + 10.5, chest_g4[1] + 9.0)), max(1, int(round(1.8 * S))))
        pygame.draw.line(surf, g4_mus_sh, T((chest_g4[0] + 1.8, chest_g4[1] + 9.0)), T((hip_g4[0] + 1.8, hip_g4[1] - 3.0)), max(1, int(round(1.6 * S))))
        for abs_y in (12.6, 16.4, 20.2):
            pygame.draw.line(surf, g4_mus_sh, T((chest_g4[0] - 7.0, chest_g4[1] + abs_y)), T((chest_g4[0] + 9.5, chest_g4[1] + abs_y)), max(1, int(round(1.5 * S))))

        # Faixa amarela larga na cintura + bermuda jeans azul com bainha branca fofa
        line(_add(hip_g4, (-17.5, 0.5)), _add(hip_g4, (17.5, 0.5)), 6.2, (244, 204, 48), True)
        line(_add(hip_g4, (-17.5, 0.5)), _add(hip_g4, (17.5, 0.5)), 5.4, (244, 204, 48), False)
        line(_add(hip_g4, (-12.5, 2.0)), _add(hip_g4, (-19.5, 11.0)), 3.6, (244, 204, 48), True)
        line(_add(hip_g4, (-12.5, 2.0)), _add(hip_g4, (-19.5, 11.0)), 3.0, (244, 204, 48), False)

        # Pernas mais altas e grossas com bermuda jeans + bainha branca fofa + Haki preto-carmim brilhante
        for lk_4 in ("kf", "kb"):
            hj_4 = J["hj" + lk_4[1]]
            kp_4 = J[lk_4]
            ap_4 = J["a" + lk_4[1]]
            tp_4 = J["toe" + lk_4[1]]
            for out_4 in (True, False):
                line(hj_4, kp_4, 13.6, (44, 78, 168), out_4)
                line(kp_4, ap_4, 9.6, g4_blk, out_4)
                line(ap_4, tp_4, 6.6, g4_red_tat, out_4)
            circle(kp_4, 6.4, (244, 246, 252), True)
            circle(kp_4, 5.6, (244, 246, 252), False)
            line(_add(kp_4, (0.0, -1.4)), _add(ap_4, (0.0, -1.4)), 2.5, g4_crimson, False)
            circle(_mix(kp_4, ap_4, 0.35), 1.8, g4_hi, False)

        # Braços gigantes 100% cobertos de Haki preto do ombro ao punho (sem cor de pele) + dobras retas/bruscas
        for ak_4 in ("b", "f"):
            el_4 = J["e" + ak_4]
            hn_4 = J["h" + ak_4]
            sh_o = (sh_g4[0] + (4.5 if ak_4 == "f" else -4.5), sh_g4[1])
            fr_4 = pose.get("fist_" + ak_4, 9.0 if ak_4 == "f" else 8.0)

            if ak_4 == "f" and pose.get("bm_curve_arm") and math.hypot(hn_4[0] - sh_o[0], hn_4[1] - sh_o[1]) > 4.0:
                prog_k = max(0.0, min(1.0, float(pose.get("bm_prog_k", 1.0))))
                step_h = float(pose.get("bm_curve_amp", 22.0)) * prog_k
                dx_c = hn_4[0] - sh_o[0]
                dy_c = hn_4[1] - sh_o[1]
                # Movimento progressivo: vai reto -> sobe -> desce -> vai reto até chegar no inimigo
                w1 = (sh_o[0] + dx_c * 0.25, sh_o[1] + dy_c * 0.25)
                w2 = (sh_o[0] + dx_c * 0.45, sh_o[1] + dy_c * 0.45 - step_h)
                w3 = (sh_o[0] + dx_c * 0.72, sh_o[1] + dy_c * 0.72 + step_h)
                w4 = (sh_o[0] + dx_c * 0.86, hn_4[1])
                pts_bm = [sh_o, w1, w2, w3, w4, hn_4]
                for out_c in (True, False):
                    col_c = (228, 32, 54) if out_c else g4_blk
                    w_c = w_(13.5, 2 if out_c else 0)
                    for idx_c in range(len(pts_bm) - 1):
                        pa_s, pb_s = T(pts_bm[idx_c]), T(pts_bm[idx_c + 1])
                        pygame.draw.line(surf, col_c, pa_s, pb_s, w_c)
                        pygame.draw.circle(surf, col_c, pb_s, max(1, w_c // 2))
            else:
                for out_a4 in (True, False):
                    line(sh_o, el_4, 14.2, g4_blk, out_a4)
                    line(el_4, hn_4, 13.8, g4_blk, out_a4)
                line(_add(sh_o, (0.0, -2.5)), _add(el_4, (0.0, -2.5)), 3.2, g4_crimson, False)
                line(_add(el_4, (0.0, -2.5)), _add(hn_4, (0.0, -2.5)), 3.2, g4_crimson, False)
            circle(hn_4, fr_4, g4_blk, True)
            circle(hn_4, fr_4, g4_blk, False)
            circle((hn_4[0] - fr_4 * 0.25, hn_4[1] - fr_4 * 0.25), max(2.5, fr_4 * 0.44), g4_crimson, False)
            circle((hn_4[0] - fr_4 * 0.32, hn_4[1] - fr_4 * 0.32), max(1.2, fr_4 * 0.20), g4_hi, False)

        # Punho colossal preto com apenas um contorno vermelho bem fino (sem detalhes internos vermelhos)
        def _draw_colossal_haki_fist(fc_pt, rad_c):
            thin_red = (228, 32, 54)
            pygame.draw.circle(surf, g4_blk, T(fc_pt), max(2, int(round(rad_c * S))))
            pygame.draw.circle(surf, thin_red, T(fc_pt), max(2, int(round((rad_c + 0.7) * S))), max(1, int(round(1.2 * S))))

        # Barragem estilo Stand no ataque I e O+L com punhos colossais de Haki cobrindo boa parte da tela (image_a580bc.jpg)
        if pose.get("bm_kong_organ_barrage"):
            phase_ko = float(pose.get("bm_barrage_phase", 0.0))
            reach_ko = max(68.0, math.hypot(J["hf"][0] - sh_g4[0], J["hf"][1] - sh_g4[1]))
            is_sup_ko = float(pose.get("fist_f", 20.0)) >= 25.0
            n_fists = 6 if is_sup_ko else 4
            for idx_b in range(n_fists):
                ang_ph = phase_ko * math.pi + idx_b * 1.05
                ext_ratio_b = 0.48 + 0.52 * abs(math.sin(ang_ph))
                cur_len_b = reach_ko * ext_ratio_b
                y_off_b = (-38.0 + (idx_b % 4) * 24.0) + 8.0 * math.sin(ang_ph * 2.0)
                sh_b_k = (sh_g4[0] + (4.0 if idx_b % 2 == 0 else -3.0), sh_g4[1] + y_off_b * 0.35)
                el_b_k = (sh_b_k[0] + cur_len_b * 0.52, sh_b_k[1] + y_off_b * 0.7)
                fn_b_k = (sh_b_k[0] + cur_len_b, sh_b_k[1] + y_off_b)
                for out_kb in (True, False):
                    line(sh_b_k, el_b_k, 22.0 if is_sup_ko else 18.0, g4_blk, out_kb)
                    line(el_b_k, fn_b_k, 21.0 if is_sup_ko else 17.5, g4_blk, out_kb)
                line(_add(sh_b_k, (0.0, -3.5)), _add(el_b_k, (0.0, -3.5)), 4.2, g4_crimson, False)
                line(_add(el_b_k, (0.0, -3.5)), _add(fn_b_k, (0.0, -3.5)), 4.2, g4_crimson, False)
                fr_kb = (104.0 if idx_b % 2 == 0 else 92.0) if is_sup_ko else (86.0 if idx_b % 2 == 0 else 76.0)
                _draw_colossal_haki_fist(fn_b_k, fr_kb)
        elif pose.get("bm_colossal_fist"):
            _draw_colossal_haki_fist(J["hf"], max(108.0, float(pose.get("fist_f", 108.0))))

        # Vapor branco característico do Gear Fourth
        steam_pts = [
            (chest_g4[0] - 19.0, chest_g4[1] - 4.5, 5.2),
            (chest_g4[0] - 14.0, chest_g4[1] - 10.5, 4.6),
            (chest_g4[0] + 17.5, chest_g4[1] - 7.0, 4.6),
            (hip_g4[0] - 20.0, hip_g4[1] - 9.0, 4.2),
        ]
        for sx_p, sy_p, sr_p in steam_pts:
            circle((sx_p, sy_p), sr_p, (245, 248, 255), True)
            circle((sx_p, sy_p), sr_p * 0.85, (250, 252, 255), False)



        if pose.get("luffy_kenbunshoku"):
            eye_pt = (c_g4[0] + 5.2, c_g4[1] + 0.6)
            pygame.draw.circle(surf, (255, 45, 55), T(eye_pt), max(2, int(round(3.8 * S))))
            pygame.draw.circle(surf, (255, 235, 120), T(eye_pt), max(1, int(round(1.9 * S))))
            for r_obs in (14.0, 21.0):
                pygame.draw.circle(surf, (255, 95, 105), T(c_g4), max(4, int(round(r_obs * S))), max(1, int(round(1.3 * S))))

        # Estiramento do Snakeman com curvas retas tipo degrau (exceto sp_ult / I+L que mantém sua base própria)
        if pose.get("sn_step_kink") and not pose.get("sn_keep_sp_ult"):
            sh_sn_a = (sh_sn[0] + 2.5, sh_sn[1] + 1.0)
            hn_sn_f = J["hf"]
            dx_s = hn_sn_f[0] - sh_sn_a[0]
            dy_s = hn_sn_f[1] - sh_sn_a[1]
            pk_s = max(0.15, min(1.0, float(pose.get("sn_prog_k", 1.0))))
            amp_s = float(pose.get("sn_step_amp", 20.0)) * pk_s
            pat_s = int(pose.get("sn_step_pat", 1))
            if pat_s == 1:
                # Degrau para cima e desce reto
                pts_s = [
                    sh_sn_a,
                    (sh_sn_a[0] + dx_s * 0.22, sh_sn_a[1] + dy_s * 0.22),
                    (sh_sn_a[0] + dx_s * 0.45, sh_sn_a[1] + dy_s * 0.45 - amp_s),
                    (sh_sn_a[0] + dx_s * 0.72, sh_sn_a[1] + dy_s * 0.72 - amp_s),
                    (sh_sn_a[0] + dx_s * 0.88, hn_sn_f[1]),
                    hn_sn_f,
                ]
            elif pat_s == 2:
                # Degrau para baixo e sobe reto
                pts_s = [
                    sh_sn_a,
                    (sh_sn_a[0] + dx_s * 0.25, sh_sn_a[1] + dy_s * 0.25),
                    (sh_sn_a[0] + dx_s * 0.48, sh_sn_a[1] + dy_s * 0.48 + amp_s),
                    (sh_sn_a[0] + dx_s * 0.75, sh_sn_a[1] + dy_s * 0.75 + amp_s),
                    (sh_sn_a[0] + dx_s * 0.90, hn_sn_f[1]),
                    hn_sn_f,
                ]
            else:
                # Degrau duplo alternado (cima -> baixo -> reto)
                pts_s = [
                    sh_sn_a,
                    (sh_sn_a[0] + dx_s * 0.20, sh_sn_a[1] + dy_s * 0.20 - amp_s * 0.85),
                    (sh_sn_a[0] + dx_s * 0.45, sh_sn_a[1] + dy_s * 0.45 - amp_s * 0.85),
                    (sh_sn_a[0] + dx_s * 0.65, sh_sn_a[1] + dy_s * 0.65 + amp_s),
                    (sh_sn_a[0] + dx_s * 0.85, sh_sn_a[1] + dy_s * 0.85 + amp_s),
                    hn_sn_f,
                ]
            for out_s in (True, False):
                c_s = (228, 32, 54) if out_s else sn_blk
                w_s = w_(10.5, 2 if out_s else 0)
                for idx_s in range(len(pts_s) - 1):
                    pa_s, pb_s = T(pts_s[idx_s]), T(pts_s[idx_s + 1])
                    pygame.draw.line(surf, c_s, pa_s, pb_s, w_s)
                    pygame.draw.circle(surf, c_s, pb_s, max(1, w_s // 2))
            fr_sn_e = float(pose.get("fist_f", 9.0))
            circle(hn_sn_f, fr_sn_e, sn_blk, True)
            circle(hn_sn_f, fr_sn_e, (228, 32, 54), False)
        if pose.get("luffy_haoshoku"):
            hf_h = J["hf"]
            for k_hq in range(8):
                ang_h = math.radians(k_hq * 45 + 12)
                p1_h = (hf_h[0] + math.cos(ang_h) * 8.0, hf_h[1] + math.sin(ang_h) * 8.0)
                p2_h = (hf_h[0] + math.cos(ang_h + 0.35) * 18.0, hf_h[1] + math.sin(ang_h + 0.35) * 18.0)
                p3_h = (hf_h[0] + math.cos(ang_h - 0.25) * 28.0, hf_h[1] + math.sin(ang_h - 0.25) * 28.0)
                pygame.draw.lines(surf, (235, 24, 46), False, [T(p1_h), T(p2_h), T(p3_h)], max(2, int(round(3.6 * S))))
                pygame.draw.lines(surf, (14, 10, 18), False, [T(p1_h), T(p2_h), T(p3_h)], max(1, int(round(1.8 * S))))

    if rig.get("luffy_snakeman_attire"):
        c_sn, hip_sn, chest_sn, sh_sn = J["head"], J["hip"], J["chest"], J["sh"]
        sn_blk = (16, 12, 22)
        sn_crim = (192, 24, 52)
        sn_hi = (252, 165, 192)
        sn_red_pant = (212, 42, 34)
        sn_mus = (158, 102, 74)

        # Sobrancelha e olho do Snakeman posicionados no rosto antes dos braços de Haki
        pygame.draw.line(surf, (18, 14, 24), T((c_sn[0] + 1.6, c_sn[1] - 1.6)), T((c_sn[0] + 7.2, c_sn[1] - 0.8)), max(2, int(round(2.0 * S))))
        pygame.draw.line(surf, (245, 248, 252), T((c_sn[0] + 3.6, c_sn[1] + 0.6)), T((c_sn[0] + 6.2, c_sn[1] + 0.6)), max(1, int(round(1.6 * S))))
        pygame.draw.line(surf, (215, 28, 48), T((c_sn[0] + 4.8, c_sn[1] + 0.6)), T((c_sn[0] + 6.2, c_sn[1] + 0.6)), max(1, int(round(1.6 * S))))

        # Vapor/fumaça branca característica do Gear Fourth Snakeman ao redor do corpo
        smoke_sn = [
            (chest_sn[0] - 16.5, chest_sn[1] - 6.0, 5.4),
            (chest_sn[0] - 11.5, chest_sn[1] - 12.0, 4.6),
            (chest_sn[0] + 15.0, chest_sn[1] - 8.5, 4.8),
            (hip_sn[0] - 17.5, hip_sn[1] - 10.0, 4.4),
        ]
        for sx_n, sy_n, sr_n in smoke_sn:
            circle((sx_n, sy_n), sr_n, (244, 248, 255), True)
            circle((sx_n, sy_n), sr_n * 0.85, (250, 252, 255), False)

        # Torso atlético e ágil do Snakeman (mais esguio que o Boundman) + cicatriz em X + marcas tribais vermelhas
        sn_torso = [
            (chest_sn[0] - 9.5, chest_sn[1] - 2.0),
            (chest_sn[0] + 9.5, chest_sn[1] - 2.0),
            (hip_sn[0] + 10.5, hip_sn[1] + 2.0),
            (hip_sn[0] - 10.5, hip_sn[1] + 2.0),
        ]
        poly(sn_torso, skin, True)
        poly(sn_torso, skin, False)

        # Colete preto aberto nas laterais
        for x_vi, x_vo in ((-5.5, -10.5), (6.5, 10.5)):
            vp_sn = [
                (chest_sn[0] + x_vi, chest_sn[1] - 2.0),
                (chest_sn[0] + x_vo, chest_sn[1] - 1.5),
                (hip_sn[0] + x_vo, hip_sn[1] - 1.0),
                (hip_sn[0] + x_vi, hip_sn[1] - 1.0),
            ]
            poly(vp_sn, sn_blk, True)
            poly(vp_sn, sn_blk, False)

        # Marcas tribais vermelho-escuras no ombro/peito e cicatriz em X
        line((chest_sn[0] - 6.0, chest_sn[1] - 0.5), (chest_sn[0] - 2.0, chest_sn[1] + 4.5), 2.4, sn_crim, False)
        line((chest_sn[0] + 6.0, chest_sn[1] - 0.5), (chest_sn[0] + 2.5, chest_sn[1] + 4.5), 2.4, sn_crim, False)
        pygame.draw.line(surf, (176, 86, 82), T((chest_sn[0] - 2.2, chest_sn[1] + 1.0)), T((chest_sn[0] + 4.8, chest_sn[1] + 7.2)), max(1, int(round(1.7 * S))))
        pygame.draw.line(surf, (176, 86, 82), T((chest_sn[0] + 4.8, chest_sn[1] + 1.0)), T((chest_sn[0] - 2.2, chest_sn[1] + 7.2)), max(1, int(round(1.7 * S))))
        for ay_sn in (10.5, 14.0, 17.5):
            pygame.draw.line(surf, sn_mus, T((chest_sn[0] - 4.5, chest_sn[1] + ay_sn)), T((chest_sn[0] + 6.5, chest_sn[1] + ay_sn)), max(1, int(round(1.3 * S))))

        # Faixa amarela na cintura + bermuda vermelha com bainha branca fofa
        line(_add(hip_sn, (-10.0, 0.0)), _add(hip_sn, (10.0, 0.0)), 4.6, (238, 194, 46), True)
        line(_add(hip_sn, (-10.0, 0.0)), _add(hip_sn, (10.0, 0.0)), 4.0, (238, 194, 46), False)

        for lk_s in ("kf", "kb"):
            hj_s = J["hj" + lk_s[1]]
            kp_s = J[lk_s]
            ap_s = J["a" + lk_s[1]]
            tp_s = J["toe" + lk_s[1]]
            for out_s in (True, False):
                line(hj_s, kp_s, 10.2, sn_red_pant, out_s)
                line(kp_s, ap_s, 7.6, sn_blk, out_s)
                line(ap_s, tp_s, 5.4, sn_crim, out_s)
            circle(kp_s, 5.0, (244, 246, 252), True)
            circle(kp_s, 4.4, (244, 246, 252), False)
            line(_add(kp_s, (0.0, -1.2)), _add(ap_s, (0.0, -1.2)), 2.2, sn_crim, False)
            circle(_mix(kp_s, ap_s, 0.40), 1.7, sn_hi, False)

        # Braços e punhos de Haki do Armamento preto com reflexos e marcas carmim brilhantes (como na imagem)
        for ak_s in ("b", "f"):
            el_s = J["e" + ak_s]
            hn_s = J["h" + ak_s]
            sh_s = (sh_sn[0] + (2.5 if ak_s == "f" else -2.5), sh_sn[1] + 1.0)
            mid_s = _mix(sh_s, el_s, 0.35)
            fr_s = pose.get("fist_" + ak_s, 6.2 if ak_s == "f" else 5.4)
            for out_as in (True, False):
                line(sh_s, mid_s, 8.6, skin, out_as)
                line(mid_s, el_s, 9.6, sn_blk, out_as)
                line(el_s, hn_s, 8.8, sn_blk, out_as)
            line(_add(mid_s, (0.0, -1.8)), _add(el_s, (0.0, -1.8)), 2.4, sn_crim, False)
            line(_add(el_s, (0.0, -1.8)), _add(hn_s, (0.0, -1.8)), 2.4, sn_crim, False)
            circle(_mix(el_s, hn_s, 0.45), 1.6, sn_hi, False)
            circle(hn_s, fr_s, sn_blk, True)
            circle(hn_s, fr_s, sn_blk, False)
            circle((hn_s[0] - fr_s * 0.25, hn_s[1] - fr_s * 0.25), max(1.8, fr_s * 0.42), sn_crim, False)
            circle((hn_s[0] - fr_s * 0.32, hn_s[1] - fr_s * 0.32), max(1.0, fr_s * 0.18), sn_hi, False)

        # Cabelo volumoso, esvoaçante e ondulado do Snakeman (em camadas pretas e cinza-prateadas, sem espinhos retos)
        sn_hair_poly = [
            (c_sn[0] - 9.0, c_sn[1] + 2.0),
            (c_sn[0] - 16.0, c_sn[1] - 4.0),
            (c_sn[0] - 13.0, c_sn[1] - 12.0),
            (c_sn[0] - 18.0, c_sn[1] - 19.0),
            (c_sn[0] - 9.0, c_sn[1] - 17.0),
            (c_sn[0] - 12.0, c_sn[1] - 26.0),
            (c_sn[0] - 4.0, c_sn[1] - 20.0),
            (c_sn[0] + 1.0, c_sn[1] - 28.0),
            (c_sn[0] + 6.0, c_sn[1] - 20.0),
            (c_sn[0] + 12.0, c_sn[1] - 25.0),
            (c_sn[0] + 10.0, c_sn[1] - 15.0),
            (c_sn[0] + 16.0, c_sn[1] - 16.0),
            (c_sn[0] + 11.0, c_sn[1] - 7.0),
            (c_sn[0] + 8.5, c_sn[1] - 2.0),
            (c_sn[0] + 3.0, c_sn[1] - 4.5),
            (c_sn[0] - 3.0, c_sn[1] - 2.5),
        ]
        poly(sn_hair_poly, (22, 18, 30), True)
        poly(sn_hair_poly, (24, 22, 34), False)
        for hx0, hy0, hx1, hy1 in (
            (-9.5, -10.5, -13.5, -16.5),
            (-4.5, -12.5, -6.5, -19.5),
            (1.5, -13.0, 2.5, -21.5),
            (6.5, -11.5, 9.5, -18.0),
        ):
            pygame.draw.line(surf, (118, 128, 152), T((c_sn[0] + hx0, c_sn[1] + hy0)), T((c_sn[0] + hx1, c_sn[1] + hy1)), max(1, int(round(1.4 * S))))


        if pose.get("luffy_kenbunshoku"):
            eye_pt = (c_sn[0] + 5.2, c_sn[1] + 0.6)
            pygame.draw.circle(surf, (255, 45, 55), T(eye_pt), max(2, int(round(3.8 * S))))
            pygame.draw.circle(surf, (255, 235, 120), T(eye_pt), max(1, int(round(1.9 * S))))
            for r_obs in (14.0, 21.0):
                pygame.draw.circle(surf, (255, 95, 105), T(c_sn), max(4, int(round(r_obs * S))), max(1, int(round(1.3 * S))))

        if pose.get("luffy_haoshoku"):
            hf_h = J["hf"]
            for k_hq in range(8):
                ang_h = math.radians(k_hq * 45 + 12)
                p1_h = (hf_h[0] + math.cos(ang_h) * 8.0, hf_h[1] + math.sin(ang_h) * 8.0)
                p2_h = (hf_h[0] + math.cos(ang_h + 0.35) * 18.0, hf_h[1] + math.sin(ang_h + 0.35) * 18.0)
                p3_h = (hf_h[0] + math.cos(ang_h - 0.25) * 28.0, hf_h[1] + math.sin(ang_h - 0.25) * 28.0)
                pygame.draw.lines(surf, (235, 24, 46), False, [T(p1_h), T(p2_h), T(p3_h)], max(2, int(round(3.6 * S))))
                pygame.draw.lines(surf, (14, 10, 18), False, [T(p1_h), T(p2_h), T(p3_h)], max(1, int(round(1.8 * S))))

    if rig.get("luffy_attire"):
        c_lf, hip_lf, chest_lf, sh_lf = J["head"], J["hip"], J["chest"], J["sh"]
        is_g5 = bool(pose.get("luffy_gear5", False))
        haki_blk = (16, 14, 24)
        haki_shine = (138, 76, 178)
        haki_hi = (225, 28, 56)

        # Capa preta de capitão elevada cobrindo bem os ombros e o pescoço/gola
        if rig.get("luffy_cape", True):
            cape_pts = [
                (sh_lf[0] + 4.5, sh_lf[1] - 8.5),
                (sh_lf[0] - 6.5, sh_lf[1] - 8.5),
                (sh_lf[0] - 15.5, sh_lf[1] - 2.0),
                (hip_lf[0] - 16.5, hip_lf[1] + 15.0),
                (hip_lf[0] - 4.5, hip_lf[1] + 15.5),
                (sh_lf[0] + 2.5, sh_lf[1] + 2.5),
            ]
            poly(cape_pts, (18, 16, 26), True)
            poly(cape_pts, (24, 22, 34), False)
            line((sh_lf[0] - 6.0, sh_lf[1] - 8.0), (sh_lf[0] + 4.2, sh_lf[1] - 8.0), 3.4, (24, 22, 34), True)
            line((sh_lf[0] - 5.5, sh_lf[1] - 7.8), (sh_lf[0] + 3.8, sh_lf[1] - 7.8), 2.2, (206, 32, 38), False)

        # Faixa roxa na cintura integrada ao quadril
        if not rig.get("luffy_classic_sprite"):
            sash_col = (128, 70, 182)
            line((hip_lf[0] - 4.5, hip_lf[1] - 0.5), (hip_lf[0] + 5.0, hip_lf[1] + 0.5), 4.2, sash_col, True)
            line((hip_lf[0] - 4.5, hip_lf[1] - 0.5), (hip_lf[0] + 5.0, hip_lf[1] + 0.5), 2.8, sash_col, False)

        if rig.get("straw_hat", False):
            hat_base_y = c_lf[1] - 5.2
            crown_poly = [
                (c_lf[0] - 6.2, hat_base_y),
                (c_lf[0] - 4.5, hat_base_y - 4.6),
                (c_lf[0] + 4.5, hat_base_y - 4.6),
                (c_lf[0] + 6.2, hat_base_y),
            ]
            poly(crown_poly, (24, 20, 28), True)
            poly(crown_poly, (234, 194, 94), False)
            line((c_lf[0] - 6.0, hat_base_y - 0.8), (c_lf[0] + 6.0, hat_base_y - 0.8), 2.0, (214, 34, 38), False)
            line((c_lf[0] - 11.5, hat_base_y + 0.5), (c_lf[0] + 11.5, hat_base_y + 0.5), 3.4, (24, 20, 28), False)
            line((c_lf[0] - 10.5, hat_base_y + 0.5), (c_lf[0] + 10.5, hat_base_y + 0.5), 1.8, (234, 194, 94), False)

        if pose.get("luffy_buso_arm"):
            arms_to_coat = ("f", "b") if pose.get("luffy_buso_both_arms", False) else ("f",)
            for ak_l in arms_to_coat:
                el_l, hn_l = J["e" + ak_l], J["h" + ak_l]
                mid_u_l = _mix(sh_lf, el_l, 0.35)
                fr_l = pose.get("fist_" + ak_l, 4.2)
                arm_w_l = 9.2 if pose.get("luffy_colossal_fist", False) else (8.2 if pose.get("luffy_double_elephant", False) else (max(7.6, fr_l * 1.15) if pose.get("elephant_giant", False) else 7.6))
                for out_l in (True, False):
                    line(mid_u_l, el_l, arm_w_l, haki_blk, out_l)
                    line(el_l, hn_l, arm_w_l * 0.95, haki_blk, out_l)
                line(_add(mid_u_l, (0.0, -1.5)), _add(el_l, (0.0, -1.5)), 2.0, haki_shine, False)
                line(_add(el_l, (0.0, -1.5)), _add(hn_l, (0.0, -1.5)), 2.0, haki_shine, False)
                circle(hn_l, fr_l, haki_blk, True)
                circle(hn_l, fr_l, haki_blk, False)
                circle((hn_l[0] - fr_l * 0.25, hn_l[1] - fr_l * 0.25), max(1.4, fr_l * 0.34), haki_hi, False)

        if pose.get("gigant_leg_no_haki"):
            kp_nh = J["kf"]
            ap_nh = J["af"]
            tp_nh = J["toef"]
            mid_nh = _mix(hip_lf, kp_nh, 0.40)
            skin_nh = rig.get("skin", (236, 182, 138))
            short_nh = rig.get("leg_up", (236, 176, 42))
            for out_nh in (True, False):
                line(hip_lf, mid_nh, 16.0, short_nh, out_nh)
                line(mid_nh, kp_nh, 16.0, skin_nh, out_nh)
                line(kp_nh, ap_nh, 15.0, skin_nh, out_nh)
                line(ap_nh, tp_nh, 13.0, skin_nh, out_nh)
            pygame.draw.circle(surf, (24, 20, 28), T(tp_nh), max(4, int(round(22.0 * S))))
            pygame.draw.circle(surf, skin_nh, T(tp_nh), max(3, int(round(20.0 * S))))

        if pose.get("luffy_buso_leg"):
            for lk_l in ("kf", "kb"):
                if lk_l == "kb" and not pose.get("luffy_buso_both_legs", False):
                    continue
                kp_l = J[lk_l]
                ap_l = J["a" + lk_l[1]]
                tp_l = J["toe" + lk_l[1]]
                mid_th = _mix(hip_lf, kp_l, 0.45)
                is_gig_leg = bool(pose.get("gigant_leg", False))
                leg_mult = 3.2 if is_gig_leg else 1.0
                for out_ll in (True, False):
                    line(mid_th, kp_l, 9.6 * leg_mult, haki_blk, out_ll)
                    line(kp_l, ap_l, 8.6 * leg_mult, haki_blk, out_ll)
                    line(ap_l, tp_l, 6.4 * leg_mult, haki_blk, out_ll)
                if is_gig_leg:
                    foot_center = _mix(ap_l, tp_l, 0.55)
                    pygame.draw.circle(surf, haki_blk, T(foot_center), max(4, int(round(32.0 * S))))
                    pygame.draw.circle(surf, (228, 32, 54), T(foot_center), max(4, int(round(33.2 * S))), max(1, int(round(1.6 * S))))
                else:
                    line(_add(kp_l, (0.0, -1.5)), _add(ap_l, (0.0, -1.5)), 2.0, haki_shine, False)

        if pose.get("luffy_fire_fist"):
            hf_l = J["hf"]
            fr_f = pose.get("fist_f", 5.5) + 3.2
            tp_ff = T(hf_l)
            pygame.draw.circle(surf, (255, 72, 20), tp_ff, max(3, int(round((fr_f + 3.0) * S))))
            pygame.draw.circle(surf, (255, 168, 35), tp_ff, max(2, int(round((fr_f + 1.0) * S))))
            pygame.draw.circle(surf, (255, 245, 175), tp_ff, max(1, int(round(fr_f * 0.65 * S))))
            for k_fl in range(6):
                ang_fl = math.radians(-165 + k_fl * 36)
                fl_a = (hf_l[0] + math.cos(ang_fl) * fr_f * 0.7, hf_l[1] + math.sin(ang_fl) * fr_f * 0.7)
                fl_b = (fl_a[0] - 6.0 + math.cos(ang_fl - 0.3) * 8.0, fl_a[1] - 5.0 + math.sin(ang_fl - 0.3) * 7.0)
                line(fl_a, fl_b, 2.4, (255, 95, 22), False)

        if pose.get("luffy_kenbunshoku"):
            eye_pt = (c_lf[0] + 5.0, c_lf[1] + 0.5)
            pygame.draw.circle(surf, (255, 45, 55), T(eye_pt), max(2, int(round(3.6 * S))))
            pygame.draw.circle(surf, (255, 235, 120), T(eye_pt), max(1, int(round(1.8 * S))))
            pygame.draw.line(surf, (255, 75, 85), T((eye_pt[0] - 5.0, eye_pt[1])), T((eye_pt[0] + 8.0, eye_pt[1] - 1.5)), max(1, int(round(1.4 * S))))
            for r_obs in (13.0, 19.0):
                pygame.draw.circle(surf, (255, 95, 105), T(c_lf), max(4, int(round(r_obs * S))), max(1, int(round(1.2 * S))))

        if pose.get("luffy_star_barrage"):
            hf_b = J["hf"]
            phase_b = float(pose.get("luffy_barrage_phase", 0.0))
            dx_span = hf_b[0] - sh_lf[0]
            dy_span = hf_b[1] - sh_lf[1]
            for idx_bar in range(7):
                t_bar = (phase_b + idx_bar * 0.43) % 1.0
                ext_frac = 0.38 + 0.62 * math.sin(t_bar * math.pi)
                y_jitter = (-13.0 + idx_bar * 4.3) + math.sin(phase_b * 3.1 + idx_bar * 1.7) * 4.5
                sx_bar = sh_lf[0] + 2.0
                sy_bar = sh_lf[1] + y_jitter * 0.45
                ex_bar = sh_lf[0] + dx_span * ext_frac
                ey_bar = sh_lf[1] + dy_span * ext_frac + y_jitter
                line((sx_bar, sy_bar), (ex_bar, ey_bar), 5.6, (16, 14, 24), True)
                line((sx_bar, sy_bar), (ex_bar, ey_bar), 4.2, (24, 20, 36), False)
                line((sx_bar, sy_bar - 1.2), (ex_bar, ey_bar - 1.2), 1.4, (235, 34, 62), False)
                if pose.get("luffy_giant_ball_barrage"):
                    rad_gb = 34.0 + (idx_bar % 3) * 4.0
                    pygame.draw.circle(surf, (16, 14, 24), T((ex_bar, ey_bar)), max(4, int(round(rad_gb * S))))
                    pygame.draw.circle(surf, (232, 32, 56), T((ex_bar, ey_bar)), max(4, int(round((rad_gb + 1.4) * S))), max(1, int(round(1.6 * S))))
                else:
                    circle((ex_bar, ey_bar), 5.4, (16, 14, 24), True)
                    circle((ex_bar, ey_bar), 4.2, (28, 22, 42), False)

        if pose.get("luffy_double_elephant"):
            rad_de = float(pose.get("fist_f", 22.0))
            for h_key, x_shift, y_shift in (("hb", -6.0, 9.0), ("hf", 2.0, -7.0)):
                if h_key in J:
                    hp_de = (J[h_key][0] + x_shift, J[h_key][1] + y_shift)
                    tp_de = T(hp_de)
                    pygame.draw.circle(surf, (16, 14, 24), tp_de, max(3, int(round(rad_de * S))))
                    pygame.draw.circle(surf, (228, 32, 54), tp_de, max(3, int(round((rad_de + 1.4) * S))), max(1, int(round(1.6 * S))))

        if pose.get("luffy_colossal_fist"):
            hf_col = J["hf"]
            rad_col = max(108.0, float(pose.get("fist_f", 108.0)))
            tp_col = T(hf_col)
            pygame.draw.circle(surf, (16, 14, 24), tp_col, max(3, int(round(rad_col * S))))
            pygame.draw.circle(surf, (228, 32, 54), tp_col, max(3, int(round((rad_col + 1.4) * S))), max(1, int(round(1.8 * S))))
            if pose.get("luffy_red_lightning"):
                for k_rl in range(6):
                    ang_rl = math.radians(k_rl * 60 + 20)
                    r1_pt = (hf_col[0] + math.cos(ang_rl) * (rad_col * 0.85), hf_col[1] + math.sin(ang_rl) * (rad_col * 0.85))
                    r2_pt = (hf_col[0] + math.cos(ang_rl + 0.25) * (rad_col + 18.0), hf_col[1] + math.sin(ang_rl + 0.25) * (rad_col + 18.0))
                    r3_pt = (hf_col[0] + math.cos(ang_rl - 0.18) * (rad_col + 34.0), hf_col[1] + math.sin(ang_rl - 0.18) * (rad_col + 34.0))
                    pygame.draw.lines(surf, (235, 26, 48), False, [T(r1_pt), T(r2_pt), T(r3_pt)], max(2, int(round(3.0 * S))))
                    pygame.draw.lines(surf, (14, 10, 20), False, [T(r1_pt), T(r2_pt), T(r3_pt)], max(1, int(round(1.5 * S))))
            if pose.get("luffy_fire_hand"):
                ff_alpha = max(0.0, min(1.0, float(pose.get("fire_fade", 1.0))))
                if ff_alpha > 0.02:
                    f_surf = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
                    cx_f, cy_f = tp_col
                    r_fist = max(14.0, rad_col * S)
                    sh_pt = T(sh_lf)
                    dx_tr = cx_f - sh_pt[0]
                    dy_tr = cy_f - sh_pt[1]
                    dist_tr = max(24.0, math.hypot(dx_tr, dy_tr))
                    ux_tr = dx_tr / dist_tr
                    uy_tr = dy_tr / dist_tr
                    nx_tr = -uy_tr
                    ny_tr = ux_tr
                    phase_tr = float(pose.get("luffy_barrage_phase", 0.0))
                    # 1) Giant trailing flame ribbons along the travel path
                    for r_i in range(9):
                        t_r = (r_i / 8.0)
                        lat_base = (-1.0 + 2.0 * ((r_i * 3) % 7) / 6.0) * (76.0 * S)
                        wave_lat = math.sin(phase_tr * 0.45 + r_i * 1.3) * (24.0 * S)
                        trail_len = min(dist_tr * 0.92, (140.0 + r_i * 52.0) * S)
                        lead_x = cx_f - ux_tr * (t_r * dist_tr * 0.22) + nx_tr * (lat_base * 0.45)
                        lead_y = cy_f - uy_tr * (t_r * dist_tr * 0.22) + ny_tr * (lat_base * 0.45)
                        tail_x = lead_x - ux_tr * trail_len + nx_tr * (lat_base + wave_lat)
                        tail_y = lead_y - uy_tr * trail_len + ny_tr * (lat_base + wave_lat)
                        mid_x = (lead_x + tail_x) * 0.5 + nx_tr * (wave_lat * 0.7)
                        mid_y = (lead_y + tail_y) * 0.5 + ny_tr * (wave_lat * 0.7)
                        w_rib = max(6, int(round((22.0 - r_i * 1.4) * S)))
                        col_rib = (255, 62, 16, int(195 * ff_alpha * (1.0 - 0.35 * t_r))) if r_i % 2 == 0 else (255, 178, 32, int(210 * ff_alpha * (1.0 - 0.3 * t_r)))
                        pygame.draw.line(f_surf, col_rib, (int(lead_x), int(lead_y)), (int(mid_x), int(mid_y)), w_rib)
                        pygame.draw.line(f_surf, col_rib, (int(mid_x), int(mid_y)), (int(tail_x), int(tail_y)), max(4, int(w_rib * 0.65)))
                    # 2) Direct flames burning ON THE FIST itself (licking flame tongues around the fist edge)
                    num_fist_flames = 18
                    for ff_i in range(num_fist_flames):
                        ang_ff = (ff_i / float(num_fist_flames)) * math.tau + phase_tr * 0.42
                        sway = math.sin(phase_tr * 0.65 + ff_i * 2.1) * 0.28
                        a_mid = ang_ff + sway
                        a_left = a_mid - 0.22
                        a_right = a_mid + 0.22
                        flame_reach = r_fist * (1.16 + 0.34 * abs(math.sin(phase_tr * 0.55 + ff_i * 1.7)))
                        p_base_l = (cx_f + math.cos(a_left) * (r_fist * 0.86), cy_f + math.sin(a_left) * (r_fist * 0.86))
                        p_base_r = (cx_f + math.cos(a_right) * (r_fist * 0.86), cy_f + math.sin(a_right) * (r_fist * 0.86))
                        p_tip_f = (cx_f + math.cos(a_mid) * flame_reach, cy_f + math.sin(a_mid) * flame_reach)
                        pygame.draw.polygon(f_surf, (255, 64, 14, int(225 * ff_alpha)), [p_base_l, p_tip_f, p_base_r])
                        inner_reach = r_fist * (1.02 + 0.20 * abs(math.cos(phase_tr * 0.5 + ff_i * 1.3)))
                        p_in_l = (cx_f + math.cos(a_mid - 0.13) * (r_fist * 0.90), cy_f + math.sin(a_mid - 0.13) * (r_fist * 0.90))
                        p_in_r = (cx_f + math.cos(a_mid + 0.13) * (r_fist * 0.90), cy_f + math.sin(a_mid + 0.13) * (r_fist * 0.90))
                        p_in_tip = (cx_f + math.cos(a_mid + sway * 0.5) * inner_reach, cy_f + math.sin(a_mid + sway * 0.5) * inner_reach)
                        pygame.draw.polygon(f_surf, (255, 204, 42, int(235 * ff_alpha)), [p_in_l, p_in_tip, p_in_r])
                    # Burning flame rim stroke hugging the fist
                    pygame.draw.circle(f_surf, (255, 130, 20, int(195 * ff_alpha)), (int(cx_f), int(cy_f)), max(4, int(round(r_fist * 1.02))), max(3, int(round(8.0 * S))))
                    pygame.draw.circle(f_surf, (255, 225, 72, int(215 * ff_alpha)), (int(cx_f), int(cy_f)), max(4, int(round(r_fist * 0.95))), max(2, int(round(4.5 * S))))
                    # 3) Sweeping flame tongues & sparks trailing behind
                    for fl_i in range(12):
                        ang_fl = math.atan2(-uy_tr, -ux_tr) + math.sin(phase_tr * 0.5 + fl_i * 1.1) * 0.85 + (fl_i - 5.5) * 0.19
                        fl_len = (58.0 + (fl_i % 4) * 28.0) * S
                        fl_w = max(5, int(round((14.0 - (fl_i % 3) * 3.0) * S)))
                        sx_fl = cx_f + math.cos(ang_fl) * (18.0 * S)
                        sy_fl = cy_f + math.sin(ang_fl) * (18.0 * S)
                        ex_fl = sx_fl + math.cos(ang_fl) * fl_len
                        ey_fl = sy_fl + math.sin(ang_fl) * fl_len
                        c_fl = (255, 210, 48, int(215 * ff_alpha)) if fl_i % 2 == 0 else (255, 76, 20, int(200 * ff_alpha))
                        pygame.draw.line(f_surf, c_fl, (int(sx_fl), int(sy_fl)), (int(ex_fl), int(ey_fl)), fl_w)
                    for sp_i in range(22):
                        back_p = ((sp_i * 0.19 + phase_tr * 0.04) % 1.0)
                        sp_lat = math.sin(sp_i * 2.3 + phase_tr * 0.4) * (95.0 * S)
                        sp_x = int(cx_f - ux_tr * (back_p * min(dist_tr, 420.0 * S)) + nx_tr * sp_lat)
                        sp_y = int(cy_f - uy_tr * (back_p * min(dist_tr, 420.0 * S)) + ny_tr * sp_lat)
                        sp_r = max(2, int(round((2.2 + (sp_i % 3) * 1.2) * S)))
                        sp_c = (255, 240, 130, int(225 * ff_alpha * (1.0 - 0.5 * back_p)))
                        pygame.draw.circle(f_surf, sp_c, (sp_x, sp_y), sp_r)
                    surf.blit(f_surf, (0, 0))

        if pose.get("luffy_haoshoku") or pose.get("luffy_red_lightning"):
            hf_h = J["hf"]
            for k_hq in range(8):
                ang_h = math.radians(k_hq * 45 + 15)
                p1_h = (hf_h[0] + math.cos(ang_h) * 6.0, hf_h[1] + math.sin(ang_h) * 6.0)
                p2_h = (hf_h[0] + math.cos(ang_h + 0.35) * 16.0, hf_h[1] + math.sin(ang_h + 0.35) * 16.0)
                p3_h = (hf_h[0] + math.cos(ang_h - 0.25) * 26.0, hf_h[1] + math.sin(ang_h - 0.25) * 26.0)
                pygame.draw.lines(surf, (235, 24, 46), False, [T(p1_h), T(p2_h), T(p3_h)], max(2, int(round(3.2 * S))))
                pygame.draw.lines(surf, (158, 48, 225) if pose.get("luffy_purple_lightning") else (14, 10, 18), False, [T(p1_h), T(p2_h), T(p3_h)], max(1, int(round(1.6 * S))))
    if rig.get("super_buu_attire") or rig.get("kid_buu_attire"):
        c_bu, hip_bu, chest_bu = J["head"], J["hip"], J["chest"]
        is_super = bool(rig.get("super_buu_attire"))
        pink_c = rig["skin"]
        pink_sh = _shade(pink_c, 0.84)
        vest_dk = (34, 36, 46)
        gold_c = (232, 186, 48)
        # Tronco rosado limpo (sem bloco preto no peito)
        for out_bu in (True, False):
            line(hip_bu, chest_bu, 14.0, pink_c, out_bu)
        # Cinto escuro com fivela dourada e letra 'M'
        line(_add(hip_bu, (-8.0, -0.5)), _add(hip_bu, (8.0, -0.5)), 5.0, vest_dk, True)
        line(_add(hip_bu, (-8.0, -0.5)), _add(hip_bu, (8.0, -0.5)), 4.4, vest_dk, False)
        buckle_b = [
            (hip_bu[0] - 1.5, hip_bu[1] - 2.5),
            (hip_bu[0] + 5.5, hip_bu[1] - 2.5),
            (hip_bu[0] + 4.8, hip_bu[1] + 2.8),
            (hip_bu[0] - 2.2, hip_bu[1] + 2.8),
        ]
        poly(buckle_b, gold_c, True)
        poly(buckle_b, gold_c, False)
        pygame.draw.lines(surf, (24, 16, 30), False, [
            T((hip_bu[0] - 0.5, hip_bu[1] + 1.2)),
            T((hip_bu[0] + 0.8, hip_bu[1] - 1.2)),
            T((hip_bu[0] + 1.8, hip_bu[1] + 0.8)),
            T((hip_bu[0] + 2.8, hip_bu[1] - 1.2)),
            T((hip_bu[0] + 4.0, hip_bu[1] + 1.2)),
        ], max(1, int(round(1.5 * S))))
        # Braceletes escuros com borda dourada nos pulsos
        for ak_b in ("f", "b"):
            ek_b, hk_b = J["e" + ak_b], J["h" + ak_b]
            wr_a = _mix(ek_b, hk_b, 0.72)
            wr_b = _mix(ek_b, hk_b, 0.90)
            line(wr_a, wr_b, 6.4, vest_dk, True)
            line(wr_a, wr_b, 5.8, vest_dk, False)
            line(_mix(wr_a, wr_b, 0.78), wr_b, 6.2, gold_c, False)
            circle(hk_b, pose.get("fist_" + ak_b, 3.8), pink_c, True)
            circle(hk_b, pose.get("fist_" + ak_b, 3.8), pink_c, False)
        # Detalhes nas botas escuras com ponta verde-oliva e faixa dourada
        for lk_b in ("kf", "kb"):
            ap_b = J["a" + lk_b[1]]
            tp_b = J["toe" + lk_b[1]]
            line((ap_b[0] - 3.0, ap_b[1] - 2.5), (ap_b[0] + 3.0, ap_b[1] - 2.5), 2.2, gold_c, False)
            line(_mix(ap_b, tp_b, 0.45), tp_b, 5.8, (118, 128, 54), True)
            line(_mix(ap_b, tp_b, 0.45), tp_b, 5.4, (118, 128, 54), False)
        # Antena/cauda rosada única, um pouco mais para a direita e um pouquinho mais grossa
        if is_super:
            ant_poly = [
                (c_bu[0] - 1.5, c_bu[1] - 7.5),
                (c_bu[0] - 3.5, c_bu[1] - 21.5),
                (c_bu[0] - 9.5, c_bu[1] - 24.5),
                (c_bu[0] - 12.8, c_bu[1] - 16.0),
                (c_bu[0] - 11.4, c_bu[1] - 7.5),
                (c_bu[0] - 9.2, c_bu[1] - 7.8),
                (c_bu[0] - 10.0, c_bu[1] - 15.2),
                (c_bu[0] - 7.8, c_bu[1] - 20.2),
                (c_bu[0] - 5.2, c_bu[1] - 18.0),
                (c_bu[0] - 3.8, c_bu[1] - 7.5),
            ]
        else:
            ant_poly = [
                (c_bu[0] - 0.8, c_bu[1] - 7.5),
                (c_bu[0] - 1.8, c_bu[1] - 17.5),
                (c_bu[0] - 6.0, c_bu[1] - 19.5),
                (c_bu[0] - 8.0, c_bu[1] - 13.0),
                (c_bu[0] - 6.0, c_bu[1] - 12.6),
                (c_bu[0] - 4.8, c_bu[1] - 16.6),
                (c_bu[0] - 3.0, c_bu[1] - 15.0),
                (c_bu[0] - 2.4, c_bu[1] - 7.5),
            ]
        poly(ant_poly, pink_c, True)
        poly(ant_poly, pink_c, False)
        for hole_pt in ((c_bu[0] - 4.5, c_bu[1] - 4.5), (c_bu[0] + 2.5, c_bu[1] - 5.5)):
            pygame.draw.circle(surf, (138, 58, 92), T(hole_pt), max(1, int(round(1.1 * S))))
    if rig.get("ssj3_attire"):
        c_s3, hip_s3 = J["head"], J["hip"]
        # Mechas bagunçadas conectadas direto da cabeça até a ponta longa
        messy_back = [
            (c_s3[0] - 8.0, c_s3[1] - 6.0),
            (c_s3[0] - 18.0, c_s3[1] + 6.0),
            (c_s3[0] - 26.0, c_s3[1] + 18.0),
            (c_s3[0] - 21.0, c_s3[1] + 22.0),
            (c_s3[0] - 29.0, c_s3[1] + 34.0),
            (c_s3[0] - 22.0, c_s3[1] + 38.0),
            (c_s3[0] - 26.0, c_s3[1] + 51.0),
            (c_s3[0] - 18.0, c_s3[1] + 46.0),
            (c_s3[0] - 14.0, c_s3[1] + 28.0),
            (c_s3[0] - 10.0, c_s3[1] + 8.0),
        ]
        poly(messy_back, rig["hair"], True)
        poly(messy_back, rig["hair"], False)
        # Mesmo estilo de brilho/sombra dupla das mechas do Teen Gohan SSJ na parte de cima e na parte longa
        sh_s3 = _shade(rig["hair"], 0.76)
        hi_s3 = (255, 246, 145)
        for dx_m, dy_m, ex_m, ey_m in (
            (-5.5, -5.5, -10.5, -17.5),
            (-0.5, -6.5, -1.0, -23.5),
            (4.5, -6.0, 7.5, -19.5),
            (-11.0, 4.0, -19.0, 26.0),
            (-14.5, 16.0, -21.5, 42.0),
        ):
            pygame.draw.line(surf, sh_s3, T((c_s3[0] + dx_m, c_s3[1] + dy_m)), T((c_s3[0] + ex_m, c_s3[1] + ey_m)), w_(1.6))
            pygame.draw.line(surf, hi_s3, T((c_s3[0] + dx_m + 1.0, c_s3[1] + dy_m)), T((c_s3[0] + ex_m + 1.0, c_s3[1] + ey_m)), w_(1.0))
        line((c_s3[0] + 3.2, c_s3[1] - 6.0), (c_s3[0] + 5.2, c_s3[1] - 0.5), 2.1, (255, 224, 58), True)
        line((c_s3[0] + 3.2, c_s3[1] - 6.0), (c_s3[0] + 5.2, c_s3[1] - 0.5), 1.8, (255, 238, 92), False)
        if pose.get("ssj3_dragon_fist"):
            hf_s3 = J["hf"]
            tp_df = T(hf_s3)
            pygame.draw.circle(surf, (255, 185, 25), tp_df, max(2, int(round(9.5 * S))))
            pygame.draw.circle(surf, (255, 235, 95), tp_df, max(2, int(round(6.2 * S))))
            pygame.draw.circle(surf, (255, 255, 220), tp_df, max(1, int(round(3.2 * S))))
    if pose.get("goku_black_ki_blade"):
        hf_gb = J["hf"]
        bl_len = float(pose.get("goku_black_blade_len", 46.0))
        bl_ang = math.radians(float(pose.get("goku_black_blade_ang", -8.0)))
        dx_b, dy_b = math.cos(bl_ang), math.sin(bl_ang)
        px_b, py_b = -dy_b, dx_b
        # Cobre a mão inteira desde o pulso/punho até a ponta da lâmina de energia rosa
        hand_cover = (hf_gb[0] - dx_b * 4.5, hf_gb[1] - dy_b * 4.5)
        tip_b = (hf_gb[0] + dx_b * bl_len, hf_gb[1] + dy_b * bl_len)
        mid_b = (hf_gb[0] + dx_b * (bl_len * 0.52), hf_gb[1] + dy_b * (bl_len * 0.52))
        aura_poly = [
            (hand_cover[0] + px_b * 10.5, hand_cover[1] + py_b * 10.5),
            (mid_b[0] + px_b * 12.5, mid_b[1] + py_b * 12.5),
            (tip_b[0] + dx_b * 6.5, tip_b[1] + dy_b * 6.5),
            (mid_b[0] - px_b * 11.5, mid_b[1] - py_b * 11.5),
            (hand_cover[0] - px_b * 10.5, hand_cover[1] - py_b * 10.5),
        ]
        poly(aura_poly, (135, 22, 92), False)
        blade_poly = [
            (hand_cover[0] + px_b * 6.8, hand_cover[1] + py_b * 6.8),
            (mid_b[0] + px_b * 7.2, mid_b[1] + py_b * 7.2),
            tip_b,
            (mid_b[0] - px_b * 5.8, mid_b[1] - py_b * 5.8),
            (hand_cover[0] - px_b * 6.8, hand_cover[1] - py_b * 6.8),
        ]
        poly(blade_poly, (248, 78, 176), True)
        poly(blade_poly, (248, 78, 176), False)
        line(hand_cover, tip_b, 3.0, (255, 238, 250), False)
    if pose.get("zamasu_ki_blade"):
        hf_zm = J["hf"]
        bl_len = float(pose.get("zamasu_blade_len", 46.0))
        bl_ang = math.radians(float(pose.get("zamasu_blade_ang", -8.0)))
        dx_b, dy_b = math.cos(bl_ang), math.sin(bl_ang)
        px_b, py_b = -dy_b, dx_b
        hand_cover = (hf_zm[0] - dx_b * 4.5, hf_zm[1] - dy_b * 4.5)
        tip_b = (hf_zm[0] + dx_b * bl_len, hf_zm[1] + dy_b * bl_len)
        mid_b = (hf_zm[0] + dx_b * (bl_len * 0.52), hf_zm[1] + dy_b * (bl_len * 0.52))
        aura_poly = [
            (hand_cover[0] + px_b * 10.5, hand_cover[1] + py_b * 10.5),
            (mid_b[0] + px_b * 12.5, mid_b[1] + py_b * 12.5),
            (tip_b[0] + dx_b * 6.5, tip_b[1] + dy_b * 6.5),
            (mid_b[0] - px_b * 11.5, mid_b[1] - py_b * 11.5),
            (hand_cover[0] - px_b * 10.5, hand_cover[1] - py_b * 10.5),
        ]
        poly(aura_poly, (98, 34, 178), False)
        blade_poly = [
            (hand_cover[0] + px_b * 6.8, hand_cover[1] + py_b * 6.8),
            (mid_b[0] + px_b * 7.2, mid_b[1] + py_b * 7.2),
            tip_b,
            (mid_b[0] - px_b * 5.8, mid_b[1] - py_b * 5.8),
            (hand_cover[0] - px_b * 6.8, hand_cover[1] - py_b * 6.8),
        ]
        poly(blade_poly, (186, 108, 255), True)
        poly(blade_poly, (196, 124, 255), False)
        line(hand_cover, tip_b, 3.0, (242, 224, 255), False)


    if rig.get("polnareff_attire"):
        # Traje do Jean Pierre Polnareff (conforme imagem 5f264b.jpg):
        # - Peitoral e ombros à mostra com top preto assimétrico de alça única na diagonal
        # - Calça branca larga com costuras, bolsos marrons compactos nas laterais e botões rosa no cós
        hip_p, chest_p, sh_p = J["hip"], J["chest"], J["sh"]
        pn_top = (22, 24, 34)
        pn_top_hi = (48, 52, 72)
        pn_pants = (228, 235, 242)
        pn_pants_sh = (168, 180, 194)
        pn_pouch = (118, 92, 48)
        pn_pouch_hi = (152, 120, 66)
        pn_pink = (218, 54, 118)

        # Peitoral musculoso exposto na parte superior do tronco (pele)
        upper_skin = [
            (chest_p[0] - 6.8, chest_p[1] - 3.2),
            (chest_p[0] + 6.5, chest_p[1] - 3.2),
            (chest_p[0] + 5.8, chest_p[1] + 1.5),
            (chest_p[0] - 6.5, chest_p[1] + 1.5),
        ]
        poly(upper_skin, skin, True)
        poly(upper_skin, _shade(skin, 0.85), False)

        # Top preto assimétrico cobrindo o abdômen/cintura com faixa superior e alça diagonal única
        bust_top = [
            (chest_p[0] - 6.6, chest_p[1] + 0.5),
            (chest_p[0] + 6.4, chest_p[1] + 0.5),
            (hip_p[0] + 4.8, hip_p[1] + 0.5),
            (hip_p[0] - 4.8, hip_p[1] + 0.5),
        ]
        poly(bust_top, pn_top, True)
        poly(bust_top, pn_top_hi, False)
        strap_p = [
            (chest_p[0] - 4.5, chest_p[1] + 0.5),
            (chest_p[0] - 1.0, chest_p[1] + 0.5),
            (chest_p[0] - 3.5, chest_p[1] - 4.2),
            (chest_p[0] - 6.5, chest_p[1] - 3.8),
        ]
        poly(strap_p, pn_top, True)
        poly(strap_p, pn_top_hi, False)
        line((chest_p[0] - 6.0, chest_p[1] + 0.8), (chest_p[0] + 5.8, chest_p[1] + 0.8), 1.4, pn_top_hi, False)
        line((chest_p[0] + 0.8, chest_p[1] + 1.4), (hip_p[0] + 0.8, hip_p[1] - 0.5), 1.2, (62, 68, 92), False)
        for ab_p in (2.6, 4.8):
            line((chest_p[0] - 2.4, chest_p[1] + ab_p), (chest_p[0] + 3.8, chest_p[1] + ab_p), 1.1, (62, 68, 92), False)

        # Cós da calça branca na cintura com dois botões/rebites rosa e bolsos marrons compactos nas laterais
        line(_add(hip_p, (-6.2, 0.2)), _add(hip_p, (6.2, 0.2)), 3.4, pn_pants_sh, True)
        line(_add(hip_p, (-6.2, 0.2)), _add(hip_p, (6.2, 0.2)), 2.6, pn_pants, False)
        circle((hip_p[0] + 1.2, hip_p[1] + 0.2), 1.1, pn_pink, False)
        circle((hip_p[0] + 3.8, hip_p[1] + 0.2), 1.1, pn_pink, False)
        for px_o in (-5.5, 4.8):
            pouch_p = [
                (hip_p[0] + px_o - 1.6, hip_p[1] + 0.5),
                (hip_p[0] + px_o + 1.6, hip_p[1] + 0.5),
                (hip_p[0] + px_o + 1.8, hip_p[1] + 3.8),
                (hip_p[0] + px_o - 1.8, hip_p[1] + 3.8),
            ]
            poly(pouch_p, pn_pouch, True)
            poly(pouch_p, pn_pouch_hi, False)

        # Detalhes de costura nas pernas da calça branca larga
        for lk_p in ("kf", "kb"):
            kp_p = J[lk_p]
            ap_p = J["a" + lk_p[1]]
            line(_mix(hip_p, kp_p, 0.25), _mix(kp_p, ap_p, 0.75), 1.2, pn_pants_sh, False)

        # Braço frontal do Polnareff desenhado POR CIMA da roupa (ombro/bíceps musculoso, bracelete escuro e mão)
        el_pf = (sh_p[0] + 6.5, sh_p[1] + 5.5)
        hd_pf = (sh_p[0] + 10.5, sh_p[1] - 0.5)
        br_pf = (32, 34, 44)
        for outl_pf in (True, False):
            line(sh_p, el_pf, 7.4, skin, outl_pf)
            line(el_pf, hd_pf, 6.4, skin, outl_pf)
        circle(sh_p, 4.0, skin, True)
        circle(sh_p, 3.3, skin, False)
        line(_mix(el_pf, hd_pf, 0.35), _mix(el_pf, hd_pf, 0.85), 6.6, br_pf, True)
        line(_mix(el_pf, hd_pf, 0.35), _mix(el_pf, hd_pf, 0.85), 5.6, (48, 52, 68), False)
        circle(hd_pf, 3.6, skin, True)
        circle(hd_pf, 3.6, skin, False)

    if rig.get("polnareff_stand"):
        try:
            hip_p = J.get("hip", (0.0, 0.0))
            sc_off_x = float(pose.get("sc_hover_x", 28.0))
            sc_off_y = float(pose.get("sc_hover_y", -16.0))
            sc_ext = float(pose.get("sc_ext", 0.0))
            sc_kick_ext = float(pose.get("sc_kick_ext", 0.0))
            is_sc_punch = bool(pose.get("sc_punch", False))
            is_sc_kick = bool(pose.get("sc_kick", False))
            is_sc_slash = bool(pose.get("sc_slash", False))
            armor_off = bool(pose.get("sc_armor_off", False))

            SC_S = 1.12
            has_thrust = bool(pose.get("sc_multi_thrust") or is_sc_punch or is_sc_slash)
            if has_thrust:
                sc_off_x = min(sc_off_x, 18.0)
            max_x_bound = (canvas[0] * 0.5) - (34.0 if has_thrust else 18.0)
            reach_x = max(sc_ext if (is_sc_punch or is_sc_slash) else 0.0, sc_kick_ext if is_sc_kick else 0.0) * SC_S
            sc_off_x = max(-24.0, min(sc_off_x, max_x_bound - reach_x - 14.0))

            sc_off_x, sc_off_y = stand_motion.position(pose, -24., 18., sc_off_y)
            sc_hip = (hip_p[0] + sc_off_x, hip_p[1] + sc_off_y)
            sc_chest = (sc_hip[0] + (5.0 if (is_sc_punch or is_sc_kick or is_sc_slash) else 2.2) * SC_S, sc_hip[1] - 21.0 * SC_S)
            sc_sh = (sc_hip[0] + (4.2 if (is_sc_punch or is_sc_kick or is_sc_slash) else 1.8) * SC_S, sc_hip[1] - 18.5 * SC_S)
            sc_head = (sc_chest[0] + 2.2 * SC_S, sc_chest[1] - 9.5 * SC_S)

            sc_armor = (196, 206, 220) if not armor_off else (112, 124, 142)
            sc_hi = (242, 248, 255) if not armor_off else (168, 184, 206)
            sc_dark = (96, 106, 124) if not armor_off else (56, 64, 80)
            sc_joint = (46, 52, 66)
            sc_blade = (232, 244, 255)
            sc_blade_glow = (120, 205, 255)

            if armor_off:
                for gh_off in (-16.0, -8.0):
                    gh_c = (sc_chest[0] + gh_off, sc_chest[1])
                    gh_h = (sc_hip[0] + gh_off, sc_hip[1])
                    line(gh_h, gh_c, 9.0 * SC_S, (125, 205, 255), False)
                    circle((sc_head[0] + gh_off, sc_head[1]), 6.5 * SC_S, (155, 220, 255), False)

            kb_sc = (sc_hip[0] - 7.5 * SC_S, sc_hip[1] + 8.0 * SC_S)
            ab_sc = (sc_hip[0] - 10.5 * SC_S, sc_hip[1] + 15.5 * SC_S)
            tipb_sc = (ab_sc[0] - 1.5 * SC_S, ab_sc[1] + 5.5 * SC_S)
            for outl in (True, False):
                line(sc_hip, kb_sc, (8.2 if not armor_off else 6.2) * SC_S, sc_dark, outl)
                line(kb_sc, ab_sc, (6.4 if not armor_off else 4.8) * SC_S, sc_dark, outl)
                line(ab_sc, tipb_sc, 2.6 * SC_S, sc_joint, outl)
            circle(kb_sc, 2.6 * SC_S, sc_armor, True)

            if is_sc_kick:
                kf_sc = (sc_hip[0] + (10.0 + sc_kick_ext * 0.45) * SC_S, sc_hip[1] + 1.0 * SC_S)
                af_sc = (min(max_x_bound - 6.0, sc_hip[0] + (18.0 + sc_kick_ext) * SC_S), sc_hip[1] - 1.5 * SC_S)
                tipf_sc = (min(max_x_bound - 2.0, af_sc[0] + 6.5 * SC_S), af_sc[1] - 1.5 * SC_S)
            else:
                kf_sc = (sc_hip[0] + 8.5 * SC_S, sc_hip[1] + 5.5 * SC_S)
                af_sc = (sc_hip[0] + 5.5 * SC_S, sc_hip[1] + 15.0 * SC_S)
                tipf_sc = (af_sc[0] + 1.0 * SC_S, af_sc[1] + 5.8 * SC_S)
            for outl in (True, False):
                line(sc_hip, kf_sc, (8.4 if not armor_off else 6.4) * SC_S, sc_armor, outl)
                line(kf_sc, af_sc, (6.6 if not armor_off else 5.0) * SC_S, sc_hi, outl)
                line(af_sc, tipf_sc, 2.6 * SC_S, sc_joint, outl)
            circle(kf_sc, 2.8 * SC_S, sc_hi, True)

            eb_sc = (sc_sh[0] - 6.0 * SC_S, sc_sh[1] + 5.5 * SC_S)
            hb_sc = (sc_sh[0] - 2.0 * SC_S, sc_sh[1] + 11.5 * SC_S)
            for outl in (True, False):
                line(sc_sh, eb_sc, 5.8 * SC_S, sc_joint, outl)
                line(eb_sc, hb_sc, 5.2 * SC_S, sc_dark, outl)
            line(hb_sc, (hb_sc[0] + 1.5 * SC_S, hb_sc[1] + 6.5 * SC_S), 2.0 * SC_S, sc_hi, True)

            for outl in (True, False):
                line(sc_hip, sc_chest, (12.8 if not armor_off else 9.8) * SC_S, sc_armor, outl)
            line((sc_hip[0] - 3.8 * SC_S, sc_hip[1] - 4.5 * SC_S), (sc_hip[0] + 4.2 * SC_S, sc_hip[1] - 4.5 * SC_S), 4.8 * SC_S, sc_joint, False)
            if not armor_off:
                line((sc_chest[0] + 1.8 * SC_S, sc_chest[1] - 2.0 * SC_S), (sc_chest[0] + 1.8 * SC_S, sc_chest[1] + 5.5 * SC_S), 1.4 * SC_S, sc_dark, False)
                for hdisc_off in (-4.2, 4.0):
                    circle((sc_hip[0] + hdisc_off * SC_S, sc_hip[1] + 0.5 * SC_S), 3.6 * SC_S, sc_dark, True)
                    circle((sc_hip[0] + hdisc_off * SC_S, sc_hip[1] + 0.5 * SC_S), 2.6 * SC_S, sc_hi, False)
            line(_add(sc_hip, (-5.8 * SC_S, 0.0)), _add(sc_hip, (5.8 * SC_S, 0.0)), 3.6 * SC_S, sc_dark, True)
            line(_add(sc_hip, (-5.8 * SC_S, 0.0)), _add(sc_hip, (5.8 * SC_S, 0.0)), 2.8 * SC_S, sc_hi, False)

            if not armor_off:
                pauldron_sc = [
                    (sc_sh[0] - 5.5 * SC_S, sc_sh[1] - 3.5 * SC_S),
                    (sc_sh[0] + 5.2 * SC_S, sc_sh[1] - 3.5 * SC_S),
                    (sc_sh[0] + 6.5 * SC_S, sc_sh[1] + 4.5 * SC_S),
                    (sc_sh[0] - 4.8 * SC_S, sc_sh[1] + 4.5 * SC_S),
                ]
                poly(pauldron_sc, sc_armor, True)
                poly(pauldron_sc, sc_hi, False)
                for sp_dx, sp_dy, sp_tx, sp_ty in (
                    (-3.5, -3.5, -5.5, -8.5),
                    (0.0, -3.5, 0.0, -9.5),
                    (3.5, -3.5, 5.5, -8.5),
                ):
                    p_sb = (sc_sh[0] + sp_dx * SC_S, sc_sh[1] + sp_dy * SC_S)
                    p_st = (sc_sh[0] + sp_tx * SC_S, sc_sh[1] + sp_ty * SC_S)
                    line(p_sb, p_st, 2.2 * SC_S, sc_dark, True)
                    line(p_sb, p_st, 1.4 * SC_S, sc_hi, False)

            circle(sc_head, 7.6 * SC_S, sc_armor, True)
            circle(sc_head, 7.6 * SC_S, sc_hi, False)
            line((sc_head[0] + 3.2 * SC_S, sc_head[1] - 7.5 * SC_S), (sc_head[0] + 3.6 * SC_S, sc_head[1] - 1.5 * SC_S), 1.6 * SC_S, sc_dark, False)
            visor_sc = [
                (sc_head[0] + 0.5 * SC_S, sc_head[1] - 1.5 * SC_S),
                (sc_head[0] + 7.2 * SC_S, sc_head[1] - 1.2 * SC_S),
                (sc_head[0] + 6.4 * SC_S, sc_head[1] + 6.2 * SC_S),
                (sc_head[0] + 0.8 * SC_S, sc_head[1] + 5.8 * SC_S),
            ]
            poly(visor_sc, sc_joint, False)
            for gr_x in (2.2, 4.0, 5.6):
                line((sc_head[0] + gr_x * SC_S, sc_head[1] + 1.4 * SC_S), (sc_head[0] + gr_x * SC_S, sc_head[1] + 5.8 * SC_S), 1.1 * SC_S, sc_hi, False)
            pygame.draw.line(surf, (255, 224, 72), T((sc_head[0] + 2.4 * SC_S, sc_head[1] - 0.2 * SC_S)), T((sc_head[0] + 6.4 * SC_S, sc_head[1] - 0.2 * SC_S)), w_(1.7 * SC_S))

            if is_sc_punch or is_sc_slash:
                ef_sc = (sc_sh[0] + (8.0 + sc_ext * 0.45) * SC_S, sc_sh[1] + 1.0 * SC_S)
                hf_sc = (min(max_x_bound - 18.0, sc_sh[0] + (16.5 + sc_ext) * SC_S), sc_sh[1] + 0.5 * SC_S)
            else:
                ef_sc = (sc_sh[0] + 5.0 * SC_S, sc_sh[1] + 6.5 * SC_S)
                hf_sc = (sc_sh[0] + 10.5 * SC_S, sc_sh[1] + 2.0 * SC_S)
            for outl in (True, False):
                line(sc_sh, ef_sc, 6.2 * SC_S, sc_joint, outl)
                line(ef_sc, hf_sc, 5.6 * SC_S, sc_armor, outl)
            circle(hf_sc, 3.8 * SC_S, sc_hi, True)
            circle(hf_sc, 3.0 * SC_S, sc_armor, False)

            safe_right = (canvas[0] * 0.5) - 10.0
            rapier_ang = math.radians(float(pose.get("sc_sword_angle", -6.0 if (is_sc_punch or is_sc_slash) else -28.0)))
            rapier_len = float(pose.get("sc_sword_len", 38.0 if (is_sc_punch or is_sc_slash) else 32.0))
            raw_tip_x = hf_sc[0] + math.cos(rapier_ang) * rapier_len
            if raw_tip_x > safe_right and math.cos(rapier_ang) > 0.05:
                rapier_len = max(14.0, (safe_right - hf_sc[0]) / math.cos(rapier_ang))
            tip_sc = (
                hf_sc[0] + math.cos(rapier_ang) * rapier_len,
                hf_sc[1] + math.sin(rapier_ang) * rapier_len,
            )
            circle((hf_sc[0] + math.cos(rapier_ang) * 3.5, hf_sc[1] + math.sin(rapier_ang) * 3.5), 4.2 * SC_S, sc_dark, True)
            circle((hf_sc[0] + math.cos(rapier_ang) * 3.5, hf_sc[1] + math.sin(rapier_ang) * 3.5), 3.0 * SC_S, sc_hi, False)
            line(hf_sc, tip_sc, 2.4 * SC_S, sc_blade_glow, True)
            line(hf_sc, tip_sc, 1.4 * SC_S, sc_blade, False)
            # Ponta afilada do florete bem visível sem corte na borda
            circle(tip_sc, 1.4 * SC_S, sc_blade, False)

            if is_sc_slash:
                r_sl = min(26.0, max(16.0, safe_right - hf_sc[0] - 2.0))
                s_deg = float(pose.get("sc_slash_deg", 8.0))
                pts_sl = []
                for k_sl in range(-4, 5):
                    a_sl = math.radians(s_deg + k_sl * 14.0)
                    pts_sl.append(T((min(safe_right, hf_sc[0] + math.cos(a_sl) * r_sl), hf_sc[1] + math.sin(a_sl) * r_sl)))
                if len(pts_sl) >= 2:
                    pygame.draw.lines(surf, sc_blade_glow, False, pts_sl, max(2, int(round(4.2 * S))))
                    pygame.draw.lines(surf, sc_blade, False, pts_sl, max(1, int(round(2.2 * S))))

            if pose.get("sc_multi_thrust"):
                phase_sc = float(pose.get("sc_phase", 0.0))
                for m_idx in range(5):
                    off_y_m = (-14.0 + m_idx * 7.0) + math.sin(phase_sc * math.pi * 2.0 + m_idx) * 3.0
                    off_x_m = 4.0 + ((m_idx * 6 + int(phase_sc * 20)) % 12)
                    p_m1 = (hf_sc[0] + off_x_m * 0.35, hf_sc[1] + off_y_m)
                    p_m2 = (min(safe_right, hf_sc[0] + off_x_m + 24.0), hf_sc[1] + off_y_m)
                    if p_m2[0] > p_m1[0] + 6.0:
                        line(p_m1, p_m2, 2.2, sc_blade_glow, True)
                        line(p_m1, p_m2, 1.2, sc_blade, False)
                        circle(p_m2, 1.2, sc_blade, False)
        except Exception:
            pass

    if (rig.get("pucci_attire") or rig.get("pucci_lua_attire")):
        hip_pu, chest_pu, sh_pu = J["hip"], J["chest"], J["sh"]
        pu_robe = (24, 26, 34)
        pu_robe_hi = (46, 50, 66)
        pu_gold = (226, 180, 84)
        pu_gold_hi = (252, 218, 130)

        robe_pu = [
            (chest_pu[0] - 6.8, chest_pu[1] - 3.5),
            (chest_pu[0] + 6.8, chest_pu[1] - 3.5),
            (hip_pu[0] + 5.0, hip_pu[1] + 0.5),
            (hip_pu[0] + 10.5, hip_pu[1] + 19.5),
            (hip_pu[0] + 2.2, hip_pu[1] + 16.0),
            (hip_pu[0] - 3.2, hip_pu[1] + 19.5),
            (hip_pu[0] - 11.2, hip_pu[1] + 19.0),
            (hip_pu[0] - 5.2, hip_pu[1] + 0.5),
        ]
        poly(robe_pu, pu_robe, True)
        poly(robe_pu, pu_robe_hi, False)

        line((chest_pu[0] + 1.0, chest_pu[1] - 2.5), (hip_pu[0] + 1.5, hip_pu[1] + 16.2), 2.5, pu_gold, False)
        line((chest_pu[0] + 2.5, chest_pu[1] - 2.5), (hip_pu[0] + 3.0, hip_pu[1] + 16.2), 1.4, pu_gold_hi, False)
        line((hip_pu[0] - 10.6, hip_pu[1] + 18.6), (hip_pu[0] - 3.2, hip_pu[1] + 19.0), 1.6, pu_gold, False)
        line((hip_pu[0] + 2.4, hip_pu[1] + 15.8), (hip_pu[0] + 9.8, hip_pu[1] + 19.0), 1.6, pu_gold, False)

        cross_y = chest_pu[1] + 1.4
        line((chest_pu[0] - 4.4, cross_y), (chest_pu[0] + 6.4, cross_y), 2.6, pu_gold, False)
        line((chest_pu[0] - 4.4, cross_y), (chest_pu[0] + 6.4, cross_y), 1.3, pu_gold_hi, False)
        for cx_end in (chest_pu[0] - 4.4, chest_pu[0] + 6.4):
            circle((cx_end, cross_y - 1.1), 1.2, pu_gold_hi, False)
            circle((cx_end, cross_y + 1.1), 1.2, pu_gold_hi, False)

        collar_pu = [
            (chest_pu[0] - 4.6, chest_pu[1] - 3.2),
            (chest_pu[0] - 4.2, chest_pu[1] - 6.2),
            (chest_pu[0] + 4.4, chest_pu[1] - 6.2),
            (chest_pu[0] + 4.8, chest_pu[1] - 3.2),
        ]
        poly(collar_pu, pu_robe, True)
        poly(collar_pu, pu_robe_hi, False)
        cleric_tab = [
            (chest_pu[0] + 1.4, chest_pu[1] - 5.6),
            (chest_pu[0] + 3.8, chest_pu[1] - 5.6),
            (chest_pu[0] + 3.8, chest_pu[1] - 3.6),
            (chest_pu[0] + 1.4, chest_pu[1] - 3.6),
        ]
        poly(cleric_tab, (226, 232, 242), True)
        poly(cleric_tab, (248, 252, 255), False)
        for pnd_x in (-2.4, -0.4):
            circle((chest_pu[0] + pnd_x, chest_pu[1] - 3.4), 0.9, pu_gold_hi, False)

        el_puf = (sh_pu[0] + 6.5, sh_pu[1] + 6.0)
        hd_puf = (sh_pu[0] + 10.5, sh_pu[1] + 0.5)
        for outl_pu in (True, False):
            line(sh_pu, el_puf, 6.8, pu_robe, outl_pu)
            line(el_puf, hd_puf, 5.8, pu_robe_hi if not outl_pu else pu_robe, outl_pu)
        line(_mix(el_puf, hd_puf, 0.72), _mix(el_puf, hd_puf, 0.90), 5.8, (168, 128, 48), True)
        line(_mix(el_puf, hd_puf, 0.72), _mix(el_puf, hd_puf, 0.90), 4.8, pu_gold_hi, False)
        circle(hd_puf, 3.4, skin, True)
        circle(hd_puf, 3.4, skin, False)

    if (rig.get("pucci_stand") or rig.get("pucci_lua_stand")):
        try:
            hip_pu = J.get("hip", (0.0, 0.0))
            ws_off_x = float(pose.get("ws_hover_x", 24.0))
            ws_off_y = float(pose.get("ws_hover_y", -16.0))
            raw_ext = float(pose.get("ws_ext", 0.0))
            raw_kick_ext = float(pose.get("ws_kick_ext", 0.0))
            # Sem esticar demais: extensão contida e natural
            ws_ext = min(6.0, raw_ext * 0.25)
            ws_kick_ext = min(6.0, raw_kick_ext * 0.25)
            is_ws_punch = bool(pose.get("ws_punch", False))
            is_ws_kick = bool(pose.get("ws_kick", False))
            is_ws_both = bool(pose.get("ws_both_arms", False))
            has_pistol = bool(pose.get("ws_pistol", False))
            disc_in_hand = str(pose.get("ws_disc_hand", "") or "") if pose.get("ws_disc_hit_landed", False) else ""

            WS_S = 1.12
            max_x_bound = (canvas[0] * 0.5) - 24.0
            ws_off_x = max(-20.0, min(ws_off_x, 30.0))

            ws_off_x, ws_off_y = stand_motion.position(pose, -20., 28., ws_off_y)
            ws_hip = (hip_pu[0] + ws_off_x, hip_pu[1] + ws_off_y)
            ws_chest = (ws_hip[0] + (3.2 if (is_ws_punch or is_ws_kick or is_ws_both) else 2.2) * WS_S, ws_hip[1] - 21.0 * WS_S)
            ws_sh = (ws_hip[0] + (2.6 if (is_ws_punch or is_ws_kick or is_ws_both) else 1.8) * WS_S, ws_hip[1] - 18.5 * WS_S)
            ws_head = (ws_chest[0] + 2.0 * WS_S, ws_chest[1] - 9.5 * WS_S)

            # Paleta fiel à referência do Whitesnake (image_601627.jpg)
            ws_body = (212, 214, 232)
            ws_body_hi = (238, 240, 252)
            ws_grid = (132, 128, 168)
            ws_gact = (62, 188, 106)
            ws_black = (24, 22, 36)
            ws_black_hi = (54, 48, 78)
            ws_gold = (238, 192, 56)

            # Perna traseira com malha de grade + letras verdes + bota preta com botões dourados
            kb_ws = (ws_hip[0] - 7.5 * WS_S, ws_hip[1] + 8.0 * WS_S)
            ab_ws = (ws_hip[0] - 11.0 * WS_S, ws_hip[1] + 15.0 * WS_S)
            toeb_ws = (ab_ws[0] + 5.2 * WS_S, ab_ws[1] + 2.0 * WS_S)
            for outl in (True, False):
                line(ws_hip, kb_ws, 8.6 * WS_S, ws_body, outl)
                line(kb_ws, ab_ws, 7.2 * WS_S, ws_body, outl)
                line(_mix(kb_ws, ab_ws, 0.35), ab_ws, 7.8 * WS_S, ws_black, outl)
                line(ab_ws, toeb_ws, 5.6 * WS_S, ws_black, outl)
            for st_f in (0.25, 0.55):
                sp_l = _mix(ws_hip, kb_ws, st_f)
                line((sp_l[0] - 3.0 * WS_S, sp_l[1]), (sp_l[0] + 3.0 * WS_S, sp_l[1]), 1.2 * WS_S, ws_gact, False)

            # Perna frontal com joelho escuro, grade/GACT e bota preta com rebites dourados
            if is_ws_kick:
                kf_ws = (ws_hip[0] + (8.5 + ws_kick_ext * 0.5) * WS_S, ws_hip[1] + 2.0 * WS_S)
                af_ws = (min(max_x_bound - 8.0, ws_hip[0] + (13.5 + ws_kick_ext) * WS_S), ws_hip[1] + 1.0 * WS_S)
                toef_ws = (min(max_x_bound - 4.0, af_ws[0] + 5.5 * WS_S), af_ws[1] + 1.0 * WS_S)
            else:
                kf_ws = (ws_hip[0] + 8.5 * WS_S, ws_hip[1] + 5.5 * WS_S)
                af_ws = (ws_hip[0] + 4.5 * WS_S, ws_hip[1] + 15.0 * WS_S)
                toef_ws = (af_ws[0] + 5.6 * WS_S, af_ws[1] + 2.0 * WS_S)
            for outl in (True, False):
                line(ws_hip, kf_ws, 8.8 * WS_S, ws_body, outl)
                line(kf_ws, af_ws, 7.4 * WS_S, ws_body, outl)
                line(_mix(kf_ws, af_ws, 0.35), af_ws, 8.0 * WS_S, ws_black, outl)
                line(af_ws, toef_ws, 5.8 * WS_S, ws_black, outl)
            circle((kf_ws[0] + 1.2 * WS_S, kf_ws[1]), 2.6 * WS_S, ws_black, True)
            for st_f in (0.25, 0.65):
                sp_r = _mix(ws_hip, kf_ws, st_f)
                line((sp_r[0] - 3.0 * WS_S, sp_r[1]), (sp_r[0] + 3.0 * WS_S, sp_r[1]), 1.2 * WS_S, ws_gact, False)
            for b_f in (0.45, 0.72):
                bp_w = _mix(kf_ws, af_ws, b_f)
                circle((bp_w[0] + 2.2 * WS_S, bp_w[1]), 1.1 * WS_S, ws_gold, False)

            # Braço traseiro com antebraço preto e anéis dourados
            if is_ws_both:
                eb_ws = (ws_sh[0] + (5.5 + ws_ext * 0.5) * WS_S, ws_sh[1] + 1.5 * WS_S)
                hb_ws = (ws_sh[0] + (10.5 + ws_ext) * WS_S, ws_sh[1] + 1.0 * WS_S)
            else:
                eb_ws = (ws_sh[0] - 5.2 * WS_S, ws_sh[1] + 5.5 * WS_S)
                hb_ws = (ws_sh[0] - 1.5 * WS_S, ws_sh[1] + 10.5 * WS_S)
            for outl in (True, False):
                line(ws_sh, eb_ws, 6.4 * WS_S, ws_body, outl)
                line(eb_ws, hb_ws, 5.8 * WS_S, ws_black, outl)
            circle(hb_ws, 3.6 * WS_S, ws_body, True)
            circle(hb_ws, 1.2 * WS_S, ws_gold, False)

            # Tronco musculoso com grade, marcações GACT, faixa frontal escura e saia/arreio preto com tachas douradas
            for outl in (True, False):
                line(ws_hip, ws_chest, 13.0 * WS_S, ws_body, outl)
            for rib_w in (-15.0, -11.0, -7.0, -3.0):
                p_w1 = (ws_hip[0] - 3.6 * WS_S, ws_hip[1] + rib_w * WS_S)
                p_w2 = (ws_hip[0] + 5.6 * WS_S, ws_hip[1] + (rib_w - 0.5) * WS_S)
                line(p_w1, p_w2, 1.3 * WS_S, ws_grid, False)
                line((p_w1[0] + 1.4 * WS_S, p_w1[1]), (p_w2[0] - 1.0 * WS_S, p_w2[1]), 1.1 * WS_S, ws_gact, False)

            line((ws_chest[0] + 1.6 * WS_S, ws_chest[1] - 2.0 * WS_S), (ws_hip[0] + 1.8 * WS_S, ws_hip[1] + 1.2 * WS_S), 3.4 * WS_S, ws_black, False)
            waist_ws = [
                (ws_hip[0] - 6.8 * WS_S, ws_hip[1] - 1.5 * WS_S),
                (ws_hip[0] + 6.8 * WS_S, ws_hip[1] - 1.5 * WS_S),
                (ws_hip[0] + 8.2 * WS_S, ws_hip[1] + 4.5 * WS_S),
                (ws_hip[0] + 2.0 * WS_S, ws_hip[1] + 2.8 * WS_S),
                (ws_hip[0] - 2.0 * WS_S, ws_hip[1] + 2.8 * WS_S),
                (ws_hip[0] - 8.2 * WS_S, ws_hip[1] + 4.5 * WS_S),
            ]
            poly(waist_ws, ws_black, True)
            poly(waist_ws, ws_black_hi, False)
            for st_x in (-4.4, -1.2, 2.2, 5.2):
                circle((ws_hip[0] + st_x * WS_S, ws_hip[1] + 1.4 * WS_S), 1.1 * WS_S, ws_gold, False)

            # Ombreira/capa preta com rebites dourados + coleira de espinhos dourados (image_601627.jpg)
            sh_mantle = [
                (ws_sh[0] - 7.6 * WS_S, ws_sh[1] - 3.2 * WS_S),
                (ws_sh[0] + 7.0 * WS_S, ws_sh[1] - 3.2 * WS_S),
                (ws_sh[0] + 8.2 * WS_S, ws_sh[1] + 2.8 * WS_S),
                (ws_sh[0] - 6.8 * WS_S, ws_sh[1] + 2.8 * WS_S),
            ]
            poly(sh_mantle, ws_black, True)
            poly(sh_mantle, ws_black_hi, False)
            for ms_x in (-4.8, -1.5, 2.0, 5.0):
                circle((ws_sh[0] + ms_x * WS_S, ws_sh[1] + 0.6 * WS_S), 1.1 * WS_S, ws_gold, False)
            line((ws_chest[0] - 4.2 * WS_S, ws_chest[1] - 4.5 * WS_S), (ws_chest[0] + 4.4 * WS_S, ws_chest[1] - 4.5 * WS_S), 2.4 * WS_S, ws_black, True)
            for spk_x in (-2.5, 0.2, 2.8):
                circle((ws_chest[0] + spk_x * WS_S, ws_chest[1] - 4.8 * WS_S), 1.3 * WS_S, ws_gold, False)

            # Cabeça com máscara preta de 4 pontas no topo e olhos claros
            circle(ws_head, 7.6 * WS_S, ws_body, True)
            mask_ws = [
                (ws_head[0] - 7.8 * WS_S, ws_head[1] + 2.2 * WS_S),
                (ws_head[0] - 7.4 * WS_S, ws_head[1] - 7.2 * WS_S),
                (ws_head[0] - 6.4 * WS_S, ws_head[1] - 13.8 * WS_S),
                (ws_head[0] - 3.4 * WS_S, ws_head[1] - 8.2 * WS_S),
                (ws_head[0] - 1.4 * WS_S, ws_head[1] - 14.8 * WS_S),
                (ws_head[0] + 1.2 * WS_S, ws_head[1] - 8.2 * WS_S),
                (ws_head[0] + 3.6 * WS_S, ws_head[1] - 14.2 * WS_S),
                (ws_head[0] + 5.6 * WS_S, ws_head[1] - 7.8 * WS_S),
                (ws_head[0] + 8.0 * WS_S, ws_head[1] - 12.2 * WS_S),
                (ws_head[0] + 7.6 * WS_S, ws_head[1] + 2.2 * WS_S),
                (ws_head[0] + 3.0 * WS_S, ws_head[1] + 1.5 * WS_S),
                (ws_head[0] - 2.4 * WS_S, ws_head[1] + 1.5 * WS_S),
            ]
            poly(mask_ws, ws_black, True)
            circle(ws_head, 7.6 * WS_S, ws_body, False)
            poly(mask_ws, ws_black_hi, False)
            pygame.draw.line(surf, (242, 248, 255), T((ws_head[0] + 2.4 * WS_S, ws_head[1] - 0.5 * WS_S)), T((ws_head[0] + 6.4 * WS_S, ws_head[1] - 0.5 * WS_S)), w_(1.7 * WS_S))
            pygame.draw.line(surf, (96, 86, 132), T((ws_head[0] + 3.0 * WS_S, ws_head[1] + 4.4 * WS_S)), T((ws_head[0] + 6.4 * WS_S, ws_head[1] + 4.2 * WS_S)), w_(1.3 * WS_S))

            # Braço frontal com extensão contida (sem esticar demais) + bracelete preto + anéis dourados
            if is_ws_punch or is_ws_both or has_pistol:
                ef_ws = (ws_sh[0] + (5.5 + ws_ext * 0.45) * WS_S, ws_sh[1] + 2.5 * WS_S)
                hf_ws = (ws_sh[0] + (10.5 + ws_ext) * WS_S, ws_sh[1] + 1.5 * WS_S)
            else:
                ef_ws = (ws_sh[0] + 4.8 * WS_S, ws_sh[1] + 6.2 * WS_S)
                hf_ws = (ws_sh[0] + 8.8 * WS_S, ws_sh[1] + 2.5 * WS_S)
            for outl in (True, False):
                line(ws_sh, ef_ws, 6.6 * WS_S, ws_body, outl)
                line(ef_ws, hf_ws, 6.0 * WS_S, ws_black, outl)
            circle(hf_ws, 3.8 * WS_S, ws_body, True)
            circle(hf_ws, 1.3 * WS_S, ws_gold, False)

            if has_pistol:
                gun_grip_top = (hf_ws[0] + 1.5 * WS_S, hf_ws[1] - 1.2 * WS_S)
                gun_grip_bot = (hf_ws[0] + 0.2 * WS_S, hf_ws[1] + 4.0 * WS_S)
                gun_barrel_end = (min((canvas[0] * 0.5) - 10.0, hf_ws[0] + 11.5 * WS_S), hf_ws[1] - 1.8 * WS_S)
                line(gun_grip_top, gun_grip_bot, 3.0 * WS_S, (28, 30, 38), True)
                line(gun_grip_top, gun_barrel_end, 3.4 * WS_S, (36, 40, 52), True)
                line(gun_grip_top, gun_barrel_end, 2.0 * WS_S, (124, 134, 154), False)
                circle(gun_barrel_end, 2.8 * WS_S, (255, 215, 75), False)
                circle(gun_barrel_end, 1.5 * WS_S, (255, 252, 220), False)

            if pose.get("ora_barrage"):
                phase_w = float(pose.get("ora_phase", 0.0))
                ext_wf = (4.0 + 5.5 * abs(math.sin(phase_w * math.pi))) * WS_S
                ext_wb = (4.0 + 5.5 * abs(math.cos(phase_w * math.pi))) * WS_S
                y_wf = (-2.0 + 3.0 * math.sin(phase_w * math.pi * 2.0)) * WS_S
                y_wb = (2.5 - 3.0 * math.sin(phase_w * math.pi * 2.0)) * WS_S
                for sh_w, ext_w, y_w, col_w in (
                    ((ws_sh[0] - 2.0 * WS_S, ws_sh[1] - 1.5 * WS_S), ext_wb, y_wb, ws_body),
                    ((ws_sh[0] + 1.5 * WS_S, ws_sh[1] + 1.0 * WS_S), ext_wf, y_wf, ws_body),
                ):
                    el_w = (sh_w[0] + ext_w * 0.55, sh_w[1] + y_w * 0.5)
                    fn_w = (sh_w[0] + 6.5 + ext_w, sh_w[1] + y_w)
                    for outl_w in (True, False):
                        line(sh_w, el_w, 6.2 * WS_S, col_w, outl_w)
                        line(el_w, fn_w, 5.6 * WS_S, ws_black, outl_w)
                    circle(fn_w, 3.8 * WS_S, ws_body, True)
                    circle(fn_w, 1.2 * WS_S, ws_gold, False)

            # Disco na mão após acertar o golpe e movimento de guardar no bolso/cintura
            if disc_in_hand:
                disc_col = (110, 238, 255) if disc_in_hand == "memory" else (255, 212, 62)
                pocket_pos = (ws_hip[0] + 2.0 * WS_S, ws_hip[1] + 2.0 * WS_S)
                hand_pos = (hf_ws[0] + 5.0 * WS_S, hf_ws[1] - 1.0 * WS_S)
                # Se estiver na segunda metade da animação, leva o disco da mão para o bolso
                u_disc = float(pose.get("ws_disc_u", 0.5))
                if u_disc >= 0.55:
                    t_pk = min(1.0, (u_disc - 0.55) / 0.45)
                    disc_pos = (hand_pos[0] + (pocket_pos[0] - hand_pos[0]) * t_pk,
                                hand_pos[1] + (pocket_pos[1] - hand_pos[1]) * t_pk)
                else:
                    disc_pos = hand_pos
                circle(disc_pos, 7.2 * WS_S, disc_col, False)
                circle(disc_pos, 5.6 * WS_S, (24, 28, 42), True)
                circle(disc_pos, 4.4 * WS_S, disc_col, False)
                circle(disc_pos, 1.8 * WS_S, (255, 255, 255), False)
        except Exception:
            pass
    if rig.get("cmoon_stand") and not pose.get("mih_active", False):
        try:
            hip_pu = J.get("hip", (0.0, 0.0))
            cm_off_x = float(pose.get("ws_hover_x", 24.0))
            cm_off_y = float(pose.get("ws_hover_y", -16.0))
            raw_ext = float(pose.get("ws_ext", 0.0))
            raw_kick_ext = float(pose.get("ws_kick_ext", 0.0))
            cm_ext = min(13.5, raw_ext * 0.52)
            cm_kick_ext = min(14.5, raw_kick_ext * 0.56)
            is_cm_punch = bool(pose.get("ws_punch", False))
            is_cm_kick = bool(pose.get("ws_kick", False))
            is_cm_both = bool(pose.get("ws_both_arms", False))

            CM_S = 1.14
            max_x_bound = (canvas[0] * 0.5) - 24.0
            cm_off_x = max(-20.0, min(cm_off_x, 30.0))

            cm_off_x, cm_off_y = stand_motion.position(pose, -20., 28., cm_off_y)
            cm_hip = (hip_pu[0] + cm_off_x, hip_pu[1] + cm_off_y)
            cm_chest = (cm_hip[0] + (3.2 if (is_cm_punch or is_cm_kick or is_cm_both) else 2.2) * CM_S, cm_hip[1] - 21.0 * CM_S)
            cm_sh = (cm_hip[0] + (2.6 if (is_cm_punch or is_cm_kick or is_cm_both) else 1.8) * CM_S, cm_hip[1] - 18.5 * CM_S)
            cm_head = (cm_chest[0] + 2.0 * CM_S, cm_chest[1] - 9.5 * CM_S)

            cm_skin = (206, 208, 228)
            cm_skin_sh = (146, 148, 178)
            cm_green = (118, 176, 92)
            cm_green_hi = (156, 214, 122)
            cm_green_sh = (76, 124, 62)
            cm_skirt = (176, 192, 82)
            cm_gold = (232, 192, 64)

            kb_cm = (cm_hip[0] - 7.5 * CM_S, cm_hip[1] + 8.0 * CM_S)
            ab_cm = (cm_hip[0] - 11.0 * CM_S, cm_hip[1] + 15.0 * CM_S)
            toeb_cm = (ab_cm[0] + 5.2 * CM_S, ab_cm[1] + 2.0 * CM_S)
            for outl in (True, False):
                line(cm_hip, kb_cm, 8.6 * CM_S, cm_skin_sh, outl)
                line(kb_cm, ab_cm, 7.2 * CM_S, cm_skin_sh, outl)
                line(ab_cm, toeb_cm, 5.6 * CM_S, cm_skin, outl)
            circle(kb_cm, 2.5 * CM_S, cm_skin_sh, True)

            if is_cm_kick:
                kf_cm = (min(max_x_bound - 12.0, cm_hip[0] + (9.5 + cm_kick_ext * 0.55) * CM_S), cm_hip[1] + 1.2 * CM_S)
                af_cm = (min(max_x_bound - 6.0, cm_hip[0] + (16.5 + cm_kick_ext * 1.15) * CM_S), cm_hip[1] - 0.5 * CM_S)
                toef_cm = (min(max_x_bound - 2.0, af_cm[0] + 6.5 * CM_S), af_cm[1] - 0.5 * CM_S)
            else:
                kf_cm = (cm_hip[0] + 8.5 * CM_S, cm_hip[1] + 5.5 * CM_S)
                af_cm = (cm_hip[0] + 4.5 * CM_S, cm_hip[1] + 15.0 * CM_S)
                toef_cm = (af_cm[0] + 5.6 * CM_S, af_cm[1] + 2.0 * CM_S)
            for outl in (True, False):
                line(cm_hip, kf_cm, 8.8 * CM_S, cm_skin, outl)
                line(kf_cm, af_cm, 7.4 * CM_S, cm_skin, outl)
                line(af_cm, toef_cm, 5.8 * CM_S, cm_skin, outl)
            circle((kf_cm[0] + 1.2 * CM_S, kf_cm[1]), 2.6 * CM_S, cm_skin_sh, True)
            line((toef_cm[0] - 2.0 * CM_S, toef_cm[1] - 1.5 * CM_S), (toef_cm[0] + 2.5 * CM_S, toef_cm[1] + 0.5 * CM_S), 1.4 * CM_S, cm_green, False)

            if is_cm_both:
                eb_cm = (cm_sh[0] + (5.5 + cm_ext * 0.5) * CM_S, cm_sh[1] + 1.5 * CM_S)
                hb_cm = (cm_sh[0] + (10.5 + cm_ext) * CM_S, cm_sh[1] + 1.0 * CM_S)
            else:
                eb_cm = (cm_sh[0] - 5.2 * CM_S, cm_sh[1] + 5.5 * CM_S)
                hb_cm = (cm_sh[0] - 1.5 * CM_S, cm_sh[1] + 10.5 * CM_S)
            for outl in (True, False):
                line(cm_sh, eb_cm, 6.4 * CM_S, cm_skin_sh, outl)
                line(eb_cm, hb_cm, 5.8 * CM_S, cm_green_sh, outl)
            circle(hb_cm, 3.6 * CM_S, cm_skin_sh, True)

            for outl in (True, False):
                line(cm_hip, cm_chest, 13.0 * CM_S, cm_skin, outl)
            line((cm_chest[0] + 1.8 * CM_S, cm_chest[1] - 1.5 * CM_S), (cm_hip[0] + 1.8 * CM_S, cm_hip[1] - 2.0 * CM_S), 1.3 * CM_S, cm_skin_sh, False)
            for abs_c in (-13.5, -9.5, -5.5):
                line((cm_hip[0] - 2.5 * CM_S, cm_hip[1] + abs_c * CM_S), (cm_hip[0] + 4.8 * CM_S, cm_hip[1] + (abs_c - 0.5) * CM_S), 1.2 * CM_S, cm_skin_sh, False)

            skirt_cm = [
                (cm_hip[0] - 6.8 * CM_S, cm_hip[1] + 0.5 * CM_S),
                (cm_hip[0] + 6.8 * CM_S, cm_hip[1] + 0.5 * CM_S),
                (cm_hip[0] + 7.8 * CM_S, cm_hip[1] + 6.2 * CM_S),
                (cm_hip[0] + 1.2 * CM_S, cm_hip[1] + 4.5 * CM_S),
                (cm_hip[0] - 7.5 * CM_S, cm_hip[1] + 6.5 * CM_S),
            ]
            poly(skirt_cm, cm_skirt, True)
            poly(skirt_cm, _shade(cm_skirt, 1.12), False)
            line(_add(cm_hip, (-6.8 * CM_S, -0.8 * CM_S)), _add(cm_hip, (6.8 * CM_S, -0.8 * CM_S)), 3.6 * CM_S, cm_green_sh, True)
            line(_add(cm_hip, (-6.8 * CM_S, -0.8 * CM_S)), _add(cm_hip, (6.8 * CM_S, -0.8 * CM_S)), 2.6 * CM_S, cm_green, False)
            circle((cm_hip[0] + 2.2 * CM_S, cm_hip[1] - 0.6 * CM_S), 1.7 * CM_S, cm_gold, False)

            mantle_cm = [
                (cm_sh[0] - 8.2 * CM_S, cm_sh[1] - 3.6 * CM_S),
                (cm_sh[0] + 7.4 * CM_S, cm_sh[1] - 3.6 * CM_S),
                (cm_sh[0] + 8.8 * CM_S, cm_sh[1] + 2.6 * CM_S),
                (cm_sh[0] - 7.4 * CM_S, cm_sh[1] + 2.6 * CM_S),
            ]
            poly(mantle_cm, cm_green, True)
            poly(mantle_cm, cm_green_hi, False)
            for arr_y in (-2.2, 0.8, 3.8):
                p_in = (cm_sh[0] - 6.8 * CM_S, cm_sh[1] + arr_y * CM_S)
                p_out = (cm_sh[0] - 11.2 * CM_S, cm_sh[1] + (arr_y - 0.8) * CM_S)
                line(p_in, p_out, 2.0 * CM_S, cm_green_sh, True)
                line(p_in, p_out, 1.3 * CM_S, cm_green_hi, False)

            circle(cm_head, 7.6 * CM_S, cm_green, True)
            circle(cm_head, 7.6 * CM_S, cm_green_hi, False)
            crest_cm = [
                (cm_head[0] - 2.0 * CM_S, cm_head[1] - 7.0 * CM_S),
                (cm_head[0] + 0.4 * CM_S, cm_head[1] - 13.8 * CM_S),
                (cm_head[0] + 2.6 * CM_S, cm_head[1] - 7.0 * CM_S),
            ]
            poly(crest_cm, cm_green_hi, True)
            poly(crest_cm, cm_green_hi, False)
            pygame.draw.line(surf, (224, 52, 42), T((cm_head[0] + 2.6 * CM_S, cm_head[1] - 0.5 * CM_S)), T((cm_head[0] + 6.4 * CM_S, cm_head[1] - 0.5 * CM_S)), w_(1.8 * CM_S))
            pygame.draw.line(surf, (238, 242, 248), T((cm_head[0] + 3.2 * CM_S, cm_head[1] + 4.2 * CM_S)), T((cm_head[0] + 6.2 * CM_S, cm_head[1] + 4.2 * CM_S)), w_(1.6 * CM_S))

            if is_cm_punch or is_cm_both:
                ef_cm = (min(max_x_bound - 11.0, cm_sh[0] + (6.5 + cm_ext * 0.55) * CM_S), cm_sh[1] + 2.0 * CM_S)
                hf_cm = (min(max_x_bound - 4.0, cm_sh[0] + (14.0 + cm_ext * 1.15) * CM_S), cm_sh[1] + 1.0 * CM_S)
            else:
                ef_cm = (cm_sh[0] + 4.8 * CM_S, cm_sh[1] + 6.2 * CM_S)
                hf_cm = (cm_sh[0] + 8.8 * CM_S, cm_sh[1] + 2.5 * CM_S)
            for outl in (True, False):
                line(cm_sh, ef_cm, 6.6 * CM_S, cm_skin, outl)
                line(ef_cm, hf_cm, 6.2 * CM_S, cm_green, outl)
            circle(hf_cm, 3.8 * CM_S, cm_skin, True)
            circle(hf_cm, 3.8 * CM_S, cm_skin, False)
        except Exception:
            pass

    if rig.get("cmoon_stand") and pose.get("mih_active", False):
        try:
            hip_pu = J.get("hip", (0.0, 0.0))
            mh_off_x = float(pose.get("ws_hover_x", 26.0))
            mh_off_y = float(pose.get("ws_hover_y", -16.0))
            mh_off_x, mh_off_y = stand_motion.position(pose, -20., 28., mh_off_y)
            mh_hip = (hip_pu[0] + mh_off_x, hip_pu[1] + mh_off_y)
            mh_chest = (mh_hip[0] + 3.0, mh_hip[1] - 24.0)
            mh_sh = (mh_hip[0] + 2.4, mh_hip[1] - 21.5)
            mh_head = (mh_chest[0] + 2.2, mh_chest[1] - 10.5)

            mh_white = (238, 242, 250)
            mh_silver = (166, 178, 202)
            mh_gold = (238, 192, 56)
            mh_pink = (224, 138, 214)
            mh_cyan = (128, 224, 242)

            for f_i in range(-5, 6):
                ang_f = -math.pi * 0.5 + f_i * 0.24
                fx_0 = mh_head[0] - 2.0
                fy_0 = mh_head[1] - 1.0
                fx_1 = fx_0 + math.cos(ang_f) * 18.0
                fy_1 = fy_0 + math.sin(ang_f) * 18.0
                col_feather = mh_pink if abs(f_i) >= 2 else mh_cyan
                line((fx_0, fy_0), (fx_1, fy_1), 3.2, (42, 46, 62), True)
                line((fx_0, fy_0), (fx_1, fy_1), 2.2, col_feather, False)

            tail_mh = [(mh_hip[0] - 4.0, mh_hip[1] - 2.0), (mh_hip[0] - 12.0, mh_hip[1] - 10.0), (mh_hip[0] - 10.0, mh_hip[1] - 20.0)]
            pygame.draw.lines(surf, mh_gold, False, [T(pt) for pt in tail_mh], max(2, int(round(3.0 * S))))

            for outl in (True, False):
                line(mh_hip, (mh_hip[0] - 8.0, mh_hip[1] + 15.0), 8.2, mh_white, outl)
                line(mh_hip, (mh_hip[0] + 7.0, mh_hip[1] + 15.0), 8.4, mh_white, outl)
                line(mh_hip, mh_chest, 12.6, mh_white, outl)
                line(mh_sh, (mh_sh[0] + 11.0, mh_sh[1] + 4.0), 6.2, mh_silver, outl)

            circle((mh_hip[0] - 3.5, mh_hip[1] + 1.0), 3.6, mh_gold, True)
            circle((mh_hip[0] - 3.5, mh_hip[1] + 1.0), 2.4, mh_cyan, False)
            circle(mh_head, 7.6, (28, 30, 42), True)
            circle(mh_head, 7.6, mh_silver, False)
            line((mh_head[0] - 6.8, mh_head[1] - 3.5), (mh_head[0] + 6.8, mh_head[1] - 3.5), 2.4, (72, 168, 128), False)
            circle((mh_head[0] + 4.2, mh_head[1] + 0.5), 2.6, mh_gold, True)
        except Exception:
            pass

    if pose.get("hit_purple_trail"):
        hf_pt = J["hf"]
        for k_tr in range(1, 6):
            oy_tr = (k_tr - 3) * 4.5
            x_start_h = hf_pt[0] - 28.0 - k_tr * 5.0
            x_end_h = hf_pt[0] + 12.0
            pygame.draw.line(surf, (155, 55, 245), T((x_start_h, hf_pt[1] + oy_tr)), T((x_end_h, hf_pt[1] + oy_tr)), max(2, int(round((3.6 - k_tr * 0.45) * S))))
            pygame.draw.line(surf, (232, 185, 255), T((x_start_h + 4.0, hf_pt[1] + oy_tr)), T((x_end_h, hf_pt[1] + oy_tr)), max(1, int(round(1.5 * S))))
    if pose.get("hand_chidori"):
        hf = J["hf"]
        cr = float(pose["hand_chidori"])
        tp_c = T(hf)
        pygame.draw.circle(surf, (58, 155, 255), tp_c, max(3, int(round((cr + 4.5) * S))))
        pygame.draw.circle(surf, (145, 220, 255), tp_c, max(2, int(round((cr + 2.0) * S))))
        pygame.draw.circle(surf, (242, 252, 255), tp_c, max(1, int(round(cr * S))))
        for k_l in range(7):
            ang_l = math.radians(k_l * 51.4 + (pose.get("kunai_angle", 0.0) * 0.4))
            p_l1 = (hf[0] + math.cos(ang_l) * (cr * 0.7), hf[1] + math.sin(ang_l) * (cr * 0.7))
            p_mid = (hf[0] + math.cos(ang_l + 0.35) * (cr + 7.5), hf[1] + math.sin(ang_l + 0.35) * (cr + 7.5))
            p_tip = (hf[0] + math.cos(ang_l - 0.25) * (cr + 15.0), hf[1] + math.sin(ang_l - 0.25) * (cr + 15.0))
            pygame.draw.lines(surf, (175, 236, 255), False, [T(p_l1), T(p_mid), T(p_tip)], max(2, int(round(2.2 * S))))
    if rig.get('god_duo')=='bills':
        for key in ('f','b'):
            e,h=J['e'+key],J['h'+key]
            line(_mix(e,h,.63),_mix(e,h,.86),5,(221,185,66),True)
            line(_mix(e,h,.63),_mix(e,h,.86),4,(221,185,66),False)
            line(_mix(e,h,.67),_mix(e,h,.73),4,(255,224,114),False)
    if rig.get('god_duo')=='whis':
        c=J['head']; h=J['hf']; ch=J['chest']
        # The ring is a separate graphic around the neck, not a filled aura.
        a=T((ch[0],ch[1]-5)); rw=w_(30*rig.get('angel_width',1.0));rh=w_(25)
        pygame.draw.ellipse(surf,OUT,(a[0]-rw/2,a[1]-rh/2,rw,rh),w_(3))
        pygame.draw.ellipse(surf,(129,219,250),(a[0]-rw/2,a[1]-rh/2,rw,rh),w_(2))
        # Avoid drawing the front of the ring over the face: the head is repainted above it.
        head()
        ang=math.radians(pose.get('staff_angle',-88)); vx,vy=math.cos(ang),math.sin(ang)
        low=(h[0]-vx*42,h[1]-vy*42);top=(h[0]+vx*43,h[1]+vy*43)
        line(low,top,2.6,_shade(rig['angel_staff'],.65) if rig.get('angel_staff') else (107,24,43) if rig.get('vados_attire') else (23,88,142),True);line(low,top,1.8,rig.get('angel_staff',(199,40,65) if rig.get('vados_attire') else (35,116,168)),False)
        line(low,(low[0]+vx*17,low[1]+vy*17),2.2,(224,189,73),False)
        line((top[0]-vx*13,top[1]-vy*13),top,3,(224,189,73),False)
        orb=(top[0]+vx*7,top[1]+vy*7);circle(orb,4.6,(28,35,49),True);circle(orb,4.3,(30,36,48),False);circle((orb[0]-1,orb[1]-1),1.2,(198,234,250),False)
        q=T(orb);pygame.draw.ellipse(surf,(131,218,250),(q[0]-w_(3),q[1]-w_(10),w_(6),w_(20)),w_(1))
    if rig.get('rocklee_attire') and pose.get('lee_style'):
        from renders.lee_fx import decorate
        return style_finish.apply_finish(decorate(surf,pose,J,T,anchor), rig)
    if rig.get('kisame_attire'):
        from renders.kisame_render import samehada
        samehada(surf,J,T,S,pose,rig)
    if rig.get('hidan_attire'):
        from renders.hidan_render import scythe
        scythe(surf,J,T,S,pose)
    if rig.get("luffy_base_rework"):
        from renders.luffy_classic_sprite import attack_fx
        attack_fx(surf,T,S,J,pose)
    if rig.get("luffy_pts"):
        from renders.luffy_pts_fx import decorate
        decorate(surf,T,S,J,pose,rig)
    body = style_finish.apply_finish(surf, rig)
    if rig.get("konan_attire"):
        from renders.konan_render import decorate as konan_decorate
        body=konan_decorate(body,J,T,S,pose,rig)
    if rig.get("sasori_attire"):
        from renders.sasori_render import decorate
        body=decorate(body,J,T,S,pose,rig)
    if rig.get("kisame_fusion"):
        from renders.kisame_render import fins
        body=fins(body,J,T,S,pose)
    if rig.get("kakuzu_form"):
        from renders.kakuzu_render import threads_behind
        body=threads_behind(body,J,T,S,pose)
    if rig.get("naruto_one_tail_attire"):
        from renders.kurama_cloak import cloak
        return cloak(body, pose, J, T, S)
    return body


# ------------------------------------------------------------------ clips
class Clip:
    def __init__(self, frames, mode="hold", fps=10):
        self.frames, self.mode, self.fps = frames, mode, fps
        self._flip = {}

    def index(self, t, u):
        n = len(self.frames)
        if n == 1 or self.mode == "hold":
            return 0
        if self.mode == "loop":
            return int(t * self.fps / 60.0) % n
        if self.mode == "cycle":
            return int(u * n) % n
        return min(n - 1, int(u * (n - 1) + 0.5))      # progress

    def get(self, t, u, flip):
        i = self.index(t, u)
        if not flip:
            return self.frames[i]
        if i not in self._flip:
            self._flip[i] = pygame.transform.flip(self.frames[i], True, False)
        return self._flip[i]


def _idle_poses(n=6):
    out = []
    for i in range(n):
        s = math.sin(2 * math.pi * i / n)
        out.append(full(P(hip=(0, round(s * 0.9, 2)), lean=6 + s * 1.2,
                          arm_f=(35 + s * 3, 120 + s * 4), arm_b=(-5 + s * 2, 85 + s * 3))))
    return out



def character_idle_poses(data, n=12, variant=None):
    """Postura individual; personagens novos podem fornecer poses['idle']."""
    from fight_stances import STANCES, idle_frames
    stance_id = "zoro" if data.id in ("zoro_wano", "zoro_king_skin") else "bills" if data.rig.get("god_variant") else "whis" if data.rig.get("angel_hair") else "obito" if data.rig.get("war_mask") else data.id
    if data.rig.get("luffy_base_rework"):
        stance_id = "luffy"
    if stance_id in STANCES and not data.rig.get("shoto_new_sprite") and not data.rig.get("deku_new_sprite") and not data.rig.get("byakuya_sprite") and not (data.rig.get("ichigo_rework") and variant != "vasto"):
        frames = [full(p) for p in idle_frames(stance_id, n, variant)]
        if data.rig.get("luffy_snakeman_attire"):
            for i, p in enumerate(frames):
                p["sn_steam_phase"] = math.tau * i / max(1, n)
        return frames
    keys = data.poses.get("idle")
    if keys:
        # Fecha o ciclo, incluindo o retorno ao primeiro quadro.
        return [sample(list(keys) + [keys[0]], i / float(n)) for i in range(n)]
    return _idle_poses(n)


def _pose_cycle(keys, n):
    if not keys:
        return []
    loop = list(keys) + [keys[0]]
    return [sample(loop, i / float(max(1, n))) for i in range(n)]


def _hash01(text):
    acc = 0
    for i, ch in enumerate(text):
        acc = (acc * 131 + ord(ch) + i * 17) % 104729
    return acc / 104729.0


def _cinematic_intro_keys(data):
    anime = (getattr(data, "anime", "") or "").lower()
    cid = (getattr(data, "id", "") or "").lower()
    h = _hash01(cid)
    sway = -1.4 + h * 2.8
    lean = -5.0 + h * 6.0
    if "demon slayer" in anime:
        return [
            P(lean=8 + sway * 0.4, head=(0, 1), hip=(0, 0), arm_f=(48, 142), arm_b=(12, 98), leg_f=(20, 4), leg_b=(-16, -8)),
            P(lean=3 + sway * 0.3, head=(0, 0), hip=(0, 0), arm_f=(80, 128), arm_b=(4, 90), leg_f=(22, 4), leg_b=(-18, -8)),
            P(lean=-2 + sway * 0.2, head=(0, -1), hip=(0, 0), arm_f=(110, 116), arm_b=(0, 86), leg_f=(24, 6), leg_b=(-20, -10)),
            P(lean=-6 + sway * 0.2, head=(0, -1), hip=(0, 0), arm_f=(136, 108), arm_b=(-8, 82), leg_f=(24, 5), leg_b=(-22, -10)),
        ]
    if "naruto" in anime:
        return [
            P(lean=2 + lean * 0.2, head=(0, 0), hip=(0, 0), arm_f=(30, 120), arm_b=(-8, 102), leg_f=(22, 2), leg_b=(-24, -10)),
            P(lean=-1 + lean * 0.2, head=(0, 0), hip=(0, 0), arm_f=(52, 142), arm_b=(18, 138), leg_f=(24, 6), leg_b=(-22, -8)),
            P(lean=-3 + lean * 0.25, head=(0, -1), hip=(0, 0), arm_f=(70, 152), arm_b=(24, 148), leg_f=(24, 8), leg_b=(-22, -8)),
            P(lean=-1 + lean * 0.2, head=(0, 0), hip=(0, 0), arm_f=(44, 136), arm_b=(8, 132), leg_f=(22, 4), leg_b=(-22, -8)),
        ]
    if "dragon ball" in anime:
        return [
            P(lean=4 + lean * 0.15, head=(0, 0), hip=(0, 0), arm_f=(40, 108), arm_b=(-8, 100), leg_f=(20, 2), leg_b=(-20, -8)),
            P(lean=2 + lean * 0.15, head=(0, -1), hip=(0, -1), arm_f=(64, 96), arm_b=(-22, 90), leg_f=(24, 6), leg_b=(-24, -8)),
            P(lean=-3 + lean * 0.2, head=(0, -1), hip=(0, -1), arm_f=(86, 92), arm_b=(-36, 86), leg_f=(24, 8), leg_b=(-24, -8)),
            P(lean=-1 + lean * 0.15, head=(0, -1), hip=(0, 0), arm_f=(58, 96), arm_b=(-18, 90), leg_f=(22, 5), leg_b=(-22, -8)),
        ]
    if "one piece" in anime:
        return [
            P(lean=6 + lean * 0.15, head=(0, 0), hip=(0, 0), arm_f=(42, 120), arm_b=(2, 90), leg_f=(20, 2), leg_b=(-18, -8)),
            P(lean=2 + lean * 0.15, head=(0, 0), hip=(0, -1), arm_f=(70, 112), arm_b=(-14, 82), leg_f=(24, 6), leg_b=(-22, -8)),
            P(lean=-2 + lean * 0.15, head=(0, -1), hip=(0, -1), arm_f=(92, 108), arm_b=(-28, 76), leg_f=(26, 8), leg_b=(-24, -8)),
            P(lean=-1 + lean * 0.15, head=(0, 0), hip=(0, 0), arm_f=(58, 112), arm_b=(-10, 82), leg_f=(22, 4), leg_b=(-20, -8)),
        ]
    if "jojo" in anime:
        return [
            P(lean=2 + sway * 0.5, head=(0, 0), hip=(0, 0), arm_f=(60, 146), arm_b=(-22, 72), leg_f=(26, 8), leg_b=(-24, -12)),
            P(lean=-2 + sway * 0.4, head=(1, -1), hip=(1, -1), arm_f=(92, 164), arm_b=(-42, 62), leg_f=(28, 10), leg_b=(-24, -14)),
            P(lean=-6 + sway * 0.3, head=(1, -1), hip=(2, -1), arm_f=(122, 172), arm_b=(-52, 52), leg_f=(30, 10), leg_b=(-26, -14)),
            P(lean=-3 + sway * 0.3, head=(0, -1), hip=(1, -1), arm_f=(88, 158), arm_b=(-34, 60), leg_f=(28, 8), leg_b=(-24, -12)),
        ]
    if "bleach" in anime or "jujutsu kaisen" in anime:
        return [
            P(lean=5 + lean * 0.15, head=(0, 0), hip=(0, 0), arm_f=(44, 128), arm_b=(4, 92), leg_f=(20, 2), leg_b=(-18, -8)),
            P(lean=1 + lean * 0.15, head=(0, 0), hip=(0, 0), arm_f=(70, 124), arm_b=(-10, 86), leg_f=(24, 6), leg_b=(-22, -8)),
            P(lean=-4 + lean * 0.2, head=(0, -1), hip=(0, -1), arm_f=(100, 118), arm_b=(-18, 80), leg_f=(24, 8), leg_b=(-22, -8)),
            P(lean=-2 + lean * 0.15, head=(0, 0), hip=(0, 0), arm_f=(66, 124), arm_b=(-8, 88), leg_f=(22, 4), leg_b=(-20, -8)),
        ]
    return [
        P(lean=4 + lean * 0.2, head=(0, 0), hip=(0, 0), arm_f=(42, 122), arm_b=(0, 92), leg_f=(20, 2), leg_b=(-18, -8)),
        P(lean=0 + lean * 0.2, head=(0, 0), hip=(0, 0), arm_f=(66, 128), arm_b=(-12, 86), leg_f=(24, 6), leg_b=(-22, -8)),
        P(lean=-4 + lean * 0.2, head=(0, -1), hip=(0, -1), arm_f=(96, 122), arm_b=(-18, 80), leg_f=(24, 8), leg_b=(-22, -8)),
        P(lean=-1 + lean * 0.2, head=(0, 0), hip=(0, 0), arm_f=(62, 124), arm_b=(-8, 86), leg_f=(22, 4), leg_b=(-20, -8)),
    ]


def _cinematic_win_keys(data):
    anime = (getattr(data, "anime", "") or "").lower()
    cid = (getattr(data, "id", "") or "").lower()
    h = _hash01(cid)
    sway = -1.0 + h * 2.0
    if "demon slayer" in anime:
        return [
            P(lean=-4, head=(0, -1), hip=(0, 0), arm_f=(152, 178), arm_b=(-10, 92), leg_f=(24, 4), leg_b=(-22, -8)),
            P(lean=-6, head=(0, -1), hip=(0, -0.5), arm_f=(144, 176), arm_b=(-14, 90), leg_f=(24, 4), leg_b=(-22, -8)),
            P(lean=-5, head=(0, -1), hip=(0, 0), arm_f=(150, 178), arm_b=(-10, 92), leg_f=(24, 4), leg_b=(-22, -8)),
            P(lean=-4, head=(0, -1), hip=(0, 0.5), arm_f=(156, 180), arm_b=(-8, 94), leg_f=(24, 4), leg_b=(-22, -8)),
        ]
    if "naruto" in anime:
        return [
            P(lean=-3, head=(0, -1), hip=(0, 0), arm_f=(126, 152), arm_b=(28, 138), leg_f=(24, 6), leg_b=(-24, -8)),
            P(lean=-4, head=(0, -1), hip=(0, 0), arm_f=(118, 150), arm_b=(20, 136), leg_f=(24, 6), leg_b=(-24, -8)),
            P(lean=-3, head=(0, -1), hip=(0, 0), arm_f=(126, 152), arm_b=(28, 138), leg_f=(24, 6), leg_b=(-24, -8)),
            P(lean=-2, head=(0, 0), hip=(0, 0), arm_f=(134, 154), arm_b=(36, 140), leg_f=(24, 6), leg_b=(-24, -8)),
        ]
    if "dragon ball" in anime:
        return [
            P(lean=-2, head=(0, -1), hip=(0, 0), arm_f=(170, 176), arm_b=(-18, 72), leg_f=(24, 6), leg_b=(-24, -8)),
            P(lean=-4, head=(0, -1), hip=(0, -0.5), arm_f=(176, 180), arm_b=(-14, 72), leg_f=(24, 6), leg_b=(-24, -8)),
            P(lean=-3, head=(0, -1), hip=(0, 0), arm_f=(170, 176), arm_b=(-18, 72), leg_f=(24, 6), leg_b=(-24, -8)),
            P(lean=-2, head=(0, 0), hip=(0, 0.5), arm_f=(164, 172), arm_b=(-20, 76), leg_f=(24, 6), leg_b=(-24, -8)),
        ]
    if "one piece" in anime:
        return [
            P(lean=-1, head=(0, -1), hip=(0, 0), arm_f=(150, 164), arm_b=(-20, 84), leg_f=(24, 6), leg_b=(-22, -8)),
            P(lean=-3, head=(0, -1), hip=(0, 0), arm_f=(156, 170), arm_b=(-24, 78), leg_f=(24, 6), leg_b=(-22, -8)),
            P(lean=-1, head=(0, -1), hip=(0, 0), arm_f=(150, 164), arm_b=(-20, 84), leg_f=(24, 6), leg_b=(-22, -8)),
            P(lean=0, head=(0, 0), hip=(0, 0.5), arm_f=(144, 160), arm_b=(-16, 86), leg_f=(24, 6), leg_b=(-22, -8)),
        ]
    if "jojo" in anime:
        return [
            P(lean=-6 + sway * 0.4, head=(1, -1), hip=(2, -1), arm_f=(124, 172), arm_b=(-52, 58), leg_f=(30, 10), leg_b=(-26, -14)),
            P(lean=-8 + sway * 0.4, head=(1, -1), hip=(2, -1), arm_f=(136, 180), arm_b=(-62, 54), leg_f=(30, 10), leg_b=(-26, -14)),
            P(lean=-7 + sway * 0.3, head=(1, -1), hip=(2, -1), arm_f=(130, 176), arm_b=(-58, 56), leg_f=(30, 10), leg_b=(-26, -14)),
            P(lean=-6 + sway * 0.3, head=(1, -1), hip=(2, -1), arm_f=(124, 172), arm_b=(-52, 58), leg_f=(30, 10), leg_b=(-26, -14)),
        ]
    if "bleach" in anime or "jujutsu kaisen" in anime:
        return [
            P(lean=-3, head=(0, -1), hip=(0, 0), arm_f=(154, 174), arm_b=(-10, 88), leg_f=(24, 6), leg_b=(-22, -8)),
            P(lean=-5, head=(0, -1), hip=(0, 0), arm_f=(148, 170), arm_b=(-16, 84), leg_f=(24, 6), leg_b=(-22, -8)),
            P(lean=-4, head=(0, -1), hip=(0, 0), arm_f=(152, 172), arm_b=(-12, 86), leg_f=(24, 6), leg_b=(-22, -8)),
            P(lean=-3, head=(0, 0), hip=(0, 0.5), arm_f=(156, 174), arm_b=(-8, 90), leg_f=(24, 6), leg_b=(-22, -8)),
        ]
    return [
        P(lean=-2, head=(0, -1), hip=(0, 0), arm_f=(160, 170), arm_b=(-10, 84), leg_f=(24, 6), leg_b=(-22, -8)),
        P(lean=-4, head=(0, -1), hip=(0, 0), arm_f=(154, 168), arm_b=(-16, 82), leg_f=(24, 6), leg_b=(-22, -8)),
        P(lean=-3, head=(0, -1), hip=(0, 0), arm_f=(160, 170), arm_b=(-10, 84), leg_f=(24, 6), leg_b=(-22, -8)),
        P(lean=-2, head=(0, 0), hip=(0, 0.5), arm_f=(156, 168), arm_b=(-8, 86), leg_f=(24, 6), leg_b=(-22, -8)),
    ]


def character_intro_poses(data, n=8):
    keys = data.poses.get("intro")
    if keys:
        return _pose_cycle(keys, n)
    return _pose_cycle(_cinematic_intro_keys(data), n)


def character_win_poses(data, n=8):
    keys = data.poses.get("win")
    if keys:
        return _pose_cycle(keys, n)
    return _pose_cycle(_cinematic_win_keys(data), n)


def current_idle_pose(data, clip, t, u=0.0, variant=None):
    poses = character_idle_poses(data, len(clip.frames), variant)
    return poses[clip.index(t, u)]

def _walk_poses(n=8):
    out = []
    for i in range(n):
        ph = 2 * math.pi * i / n
        legs = {}
        for key, off in (("leg_f", 0.0), ("leg_b", math.pi)):
            thigh = 30 * math.sin(ph + off)
            shin = thigh - 38 * max(0.0, math.cos(ph + off))
            legs[key] = (thigh, shin)
        out.append(full(P(lean=8, arm_f=(35 + 6 * math.sin(ph), 120), arm_b=(-5 - 6 * math.sin(ph), 85), **legs)))
    return out


def _win_poses(n=6):
    out = []
    for i in range(n):
        s = math.sin(2 * math.pi * i / n)
        out.append(full(P(lean=-2, hip=(0, round(s * 0.8, 2)), arm_f=(170 + s * 6, 175), arm_b=(-20, 80),
                          leg_f=(24, 4), leg_b=(-24, -8))))
    return out

def pose_key_for(move):
    return move.pose or SLOT_POSE.get(move.slot, "punch_light")


def clip_canvas_width(rig):
    """Shared canvas size for fight clips and lightweight menu previews."""
    return (
        max(248, rig.get("canvas_w", CW)) if (rig.get("polnareff_stand") or rig.get("pucci_stand") or rig.get("pucci_lua_stand")) else (
            max(200, rig.get("canvas_w", CW)) if rig.get("jotaro_stand") else (
                max(720, rig.get("canvas_w", CW)) if rig.get("luffy_snakeman_attire") else (
                    max(1380, rig.get("canvas_w", CW)) if rig.get("luffy_gear4_attire") else (
                        max(260, rig.get("canvas_w", CW)) if rig.get("orange_piccolo_attire") else rig.get("canvas_w", CW)
                    )
                )
            )
        )
    )


def build_clips(data, attack_frames=13):
    rig = data.rig
    cw = clip_canvas_width(rig)
    cx = cw // 2
    canvas = (cw, CH)
    anchor = (cx, GY)
    clips = {}
    clips["idle"] = Clip([render_pose(rig, p, canvas=canvas, anchor=anchor) for p in character_idle_poses(data)], "loop", 12)
    clips["intro"] = Clip([render_pose(rig, p, canvas=canvas, anchor=anchor) for p in character_intro_poses(data)], "once", 8)
    if rig.get("johnny_stand"):
        from characters.johnny import crawl_poses
        crawl = [render_pose(rig, full(p), canvas=canvas, anchor=anchor) for p in crawl_poses()]
        clips["walk_f"] = Clip(crawl, "cycle")
        # walk_b already reverses the distance phase in Fighter.anim_info.
        clips["walk_b"] = Clip(crawl, "cycle")
    elif rig.get("mirio_sprite"):
        from characters.mirio import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("kirishima_sprite"):
        from characters.kirishima import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("sukuna_itadori_sprite"):
        from characters.sukuna import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("sukuna_shinjuku_sprite"):
        from characters.sukuna_shinjuku import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("chad_sprite"):
        from characters.chad import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("tokoyami_sprite"):
        from characters.tokoyami import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("shigaraki_sprite"):
        from characters.shigaraki import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("uraraka_sprite"):
        from characters.uraraka import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("power_sprite"):
        from characters.power import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("matsumoto_sprite"):
        from characters.matsumoto import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("shanks_sprite"):
        from characters.shanks import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("saber_sprite"):
        from characters.saber import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("gilgamesh_sprite"):
        from characters.gilgamesh import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("roger_sprite"):
        from characters.gol_d_roger import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("qin_sprite"):
        from characters.qin_shi_huang import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("tesla_sprite"):
        from characters.nikola_tesla import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("kizaru_sprite"):
        from characters.kizaru import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("jogo_sprite"):
        from characters.jogo import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("endeavor_sprite"):
        from characters.endeavor import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("dabi_sprite"):
        from characters.dabi import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("all_might_sprite"):
        from characters.all_might import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("david_sprite"):
        from characters.david_martinez import run_poses
        frames=[render_pose(rig,p,canvas=canvas,anchor=anchor) for p in run_poses()]
        clips["walk_f"]=Clip(frames,"cycle")
        clips["walk_b"]=clips["walk_f"]
    elif rig.get("naruto_one_tail_attire"):
        from characters.naruto_one_tail import crawl_poses
        crawl = [render_pose(rig, full(p), canvas=canvas, anchor=anchor) for p in crawl_poses()]
        clips["walk_f"] = Clip(crawl, "cycle")
        clips["walk_b"] = Clip(crawl, "cycle")
    elif rig.get("jotaro_stand") or rig.get("dio_stand") or rig.get("josuke_stand") or rig.get("polnareff_stand") or (rig.get("pucci_stand") or rig.get("pucci_lua_stand")):
        wf_poses = [full(dict(p, sp_hover_x=32.0 + 2.0 * math.sin(2 * math.pi * idx / 8.0), sp_hover_y=-16.5, sc_hover_x=30.0 + 2.0 * math.sin(2 * math.pi * idx / 8.0), sc_hover_y=-16.5, ws_hover_x=30.0 + 2.0 * math.sin(2 * math.pi * idx / 8.0), ws_hover_y=-16.5)) for idx, p in enumerate(_walk_poses())]
        wb_poses = [full(dict(p, sp_hover_x=22.0 + 2.0 * math.sin(2 * math.pi * idx / 8.0), sp_hover_y=-15.5, sc_hover_x=22.0 + 2.0 * math.sin(2 * math.pi * idx / 8.0), sc_hover_y=-15.5, ws_hover_x=22.0 + 2.0 * math.sin(2 * math.pi * idx / 8.0), ws_hover_y=-15.5)) for idx, p in enumerate(_walk_poses())]
        clips["walk_f"] = Clip([render_pose(rig, p, canvas=canvas, anchor=anchor) for p in wf_poses], "cycle")
        clips["walk_b"] = Clip([render_pose(rig, p, canvas=canvas, anchor=anchor) for p in wb_poses], "cycle")
    else:
        clips["walk_f"] = Clip([render_pose(rig, p, canvas=canvas, anchor=anchor) for p in _walk_poses()], "cycle")
        clips["walk_b"] = clips["walk_f"]
    for name, p in STATIC.items():
        clips[name] = Clip([render_pose(rig, full(p), canvas=canvas, anchor=anchor)], "hold")
    clips["getup"] = Clip([render_pose(rig, sample(GETUP, i / 5.0), canvas=canvas, anchor=anchor) for i in range(6)], "progress")
    clips["win"] = Clip([render_pose(rig, p, canvas=canvas, anchor=anchor) for p in character_win_poses(data)], "loop", 8)
    for slot, move in data.moves.items():
        if rig.get("dio_stand") and slot not in data.poses:
            keys = [P(lean=4, sp_hover_x=26.0, sp_hover_y=-18.0),
                    P(lean=5, sp_hover_x=30.0, sp_hover_y=-16.0),
                    P(lean=5, sp_hover_x=30.0, sp_hover_y=-16.0),
                    P(lean=4, sp_hover_x=26.0, sp_hover_y=-18.0)]
        else:
            keys = data.poses.get(slot) or data.poses.get(move.pose) or ATTACKS.get(pose_key_for(move)) or ATTACKS["punch_light"]
        if (rig.get("jotaro_stand") or rig.get("dio_stand") or rig.get("josuke_stand") or rig.get("johnny_stand")) and slot not in data.poses:
            is_kick_slot = ("lk" in slot) or ("kick" in (move.name or "").lower())
            is_barrage_slot = (move.rehit > 0) or ("rush" in (move.name or "").lower()) or ("ora" in (move.name or "").lower()) or ("overdrive" in (move.name or "").lower())
            is_finger_slot = ("finger" in (move.name or "").lower()) and ("lp" not in slot) and ("lk" not in slot)
            mapped_keys = []
            for k_idx, k_item in enumerate(keys):
                kd = dict(k_item)
                kd["sp_hover_x"] = (12.0 if is_finger_slot else (30.0 if k_idx == 0 else (35.0 if k_idx in (1, 2) else 26.0)))
                kd["sp_hover_y"] = -15.0 if k_idx == 0 else (-13.5 if k_idx in (1, 2) else -16.0)
                if k_idx in (1, 2):
                    if is_kick_slot:
                        kd["sp_kick"] = True
                        kd["sp_kick_ext"] = 20.0 if k_idx == 1 else 18.0
                    else:
                        kd["sp_punch"] = True
                        kd["sp_ext"] = 22.0 if k_idx == 1 else 19.0
                elif k_idx == 0:
                    if is_kick_slot:
                        kd["sp_kick"] = True
                        kd["sp_kick_ext"] = 8.0
                    else:
                        kd["sp_punch"] = True
                        kd["sp_ext"] = 9.0
                if is_barrage_slot and k_idx in (1, 2):
                    kd["ora_barrage"] = True
                if is_finger_slot and k_idx in (1, 2):
                    kd["star_finger_len"] = 16.0
                mapped_keys.append(kd)
            keys = mapped_keys
        n_f = (max(16,min(96,move.active+move.startup+move.recovery)) if (rig.get("jotaro_stand") or rig.get("dio_stand") or rig.get("josuke_stand") or rig.get("johnny_stand")) else 12) if ((rig.get("jotaro_stand") or rig.get("dio_stand") or rig.get("josuke_stand") or rig.get("johnny_stand")) and slot in ("f_sk", "f_ult", "sk", "sk_ult", "f_hv", "hv", "cr_hv", "air_hv", "air_d_hv", "air_sk", "air_sk_ult", "throw")) else min(attack_frames, 10 if (rig.get("jotaro_stand") or rig.get("dio_stand") or rig.get("josuke_stand") or rig.get("johnny_stand")) else attack_frames)
        if rig.get("sukuna_itadori_sprite"):
            n_f=max(19,min(49,move.total+1))
        if rig.get("baryon_sprite"):
            n_f=max(19,min(97,move.total+1))
        if rig.get("banlight_sprite"):
            n_f = max(25,min(61,move.total+1)) if data.id=="ban" else max(15,min(41,move.total//2+1))
        if rig.get("hitsugaya_sprite"):
            n_f = max(13,min(45,move.total//2+1))
        if rig.get("yamamoto_sprite"):
            n_f = max(15,min(49,move.total//2+1))
        if rig.get("zaraki_sprite"):
            n_f = max(13,min(33,move.total//2+1))
        if rig.get("mayuri_sprite"):
            n_f = max(13,min(41,move.total//2+1))
        if rig.get("jotaro_stand") and slot == "hv_ult":
            n_f = 172
        lee_super = False
        if rig.get('rocklee_attire'):
            from lee_supers import spec, animation as lee_animation
            lee_super = spec(slot) is not None
            if lee_super: n_f = 3 * max(18, min(62, move.active)) + 1
        if rig.get("jiraiya_sprite"):
            n_f = max(18,min(90,move.total))
        if rig.get("hinata_shoyo_sprite"):
            n_f = 1  # Hinata attacks are drawn on demand by animation.fighter_frame
        deidara_move = rig.get("deidara_attire") and not slot.startswith("combo_")
        if deidara_move: n_f = max(24,min(100,move.total))
        guy_move = rig.get("guy_sprite") and not slot.startswith("combo_")
        if guy_move: n_f = max(25,min(193,move.total*2+1))
        neji_move = rig.get("neji_sprite") and not slot.startswith("combo_")
        if neji_move:
            n_f = 193 if slot in ("sk_ult","air_sk_ult","sp_ult","il_ult","air_sp_ult","air_il_ult") else max(25, min(145, move.total))
        gojo_move = rig.get("gojo_shinjuku") and not slot.startswith("combo_")
        if gojo_move: n_f = 3 * max(16,min(100,max(move.startup,move.active,move.recovery))) + 1
        zen_move = rig.get("zenitsu_sprite")
        tan_move = rig.get("tanjiro_sprite")
        tomi_move = rig.get("tomioka_sprite")
        shin_move = rig.get("shinobu_sprite")
        if rig.get("nezuko_sprite"): n_f = max(13,min(37,move.total))
        if zen_move: n_f = 3 * max(12,min(48,max(move.startup,move.active,move.recovery))) + 1
        if tan_move: n_f = 3 * max(12,min(48,max(move.startup,move.active,move.recovery))) + 1
        if tomi_move: n_f = 3 * max(12,min(48,max(move.startup,move.active,move.recovery))) + 1
        if shin_move: n_f = 3 * max(12,min(48,max(move.startup,move.active,move.recovery))) + 1
        if stand_motion.is_stand(rig) and attack_frames > 1:
            n_f = max(n_f, 3 * min(14, max(6, move.startup, move.recovery)) + 1)
        if rig.get("zoro_new_sprite"): n_f = max(19, min(49, move.total+1))
        frames = []
        for i in range(n_f):
            u_i = i / float(max(1, n_f - 1))
            ps = dict(sample(keys, u_i))
            if rig.get("shoto_new_sprite"):
                from characters.todoroki import pose_at as shoto_pose
                ps=shoto_pose(slot,u_i,move)
            if rig.get("david_sprite"):
                from characters.david_martinez import pose_at as david_pose
                ps=david_pose(slot,u_i,move)
            if rig.get("naruto_adult_sprite"):
                ps["adult_phase"] = u_i * move.total
            if rig.get("baryon_sprite"):
                from characters.naruto_baryon import pose_at as baryon_pose
                ps=baryon_pose(slot,u_i,move)
            if rig.get("banlight_sprite"):
                from characters.ban_light import pose_at as bl_pose
                ps = bl_pose(data.id,slot,u_i,move)
            if rig.get("hitsugaya_sprite"):
                from characters.hitsugaya import pose_at
                ps = pose_at(slot,u_i,move,rig["hitsugaya_form"])
            if rig.get("yamamoto_sprite"):
                from characters.yamamoto import pose_at as yamamoto_pose
                ps = yamamoto_pose(slot,u_i,move)
            if rig.get("zaraki_sprite"):
                from characters.zaraki import pose_at as zaraki_pose
                ps = zaraki_pose(slot,u_i,move)
            if rig.get("mayuri_sprite"):
                from characters.mayuri import pose_at as mayuri_pose
                ps = mayuri_pose(slot,u_i,move)
            if rig.get("nezuko_sprite"):
                from characters.nezuko import animation as nez_animation
                ps = full(nez_animation(slot,u_i,move))
            if rig.get("inosuke_sprite"):
                from characters.inosuke import animation as ino_animation
                ps = full(ino_animation(slot,u_i,move))
            if zen_move:
                from characters.zenitsu import animation as zen_animation
                ps = full(zen_animation(slot,u_i,move))
            if tan_move:
                from characters.tanjiro import animation as tan_animation
                ps = full(tan_animation(slot,u_i,move))
            if tomi_move:
                from characters.tomioka import animation as tomi_animation
                ps = full(tomi_animation(slot,u_i,move))
            if rig.get("johnny_stand"):
                from characters.johnny import animation as johnny_animation
                ps = full(johnny_animation(slot,u_i,move))
            if rig.get("muzan_sprite"):
                from characters.muzan import animation as muzan_animation
                ps = full(muzan_animation(slot,u_i,move,rig.get("muzan_form",0)))
            if rig.get("gyutaro_sprite"):
                from characters.gyutaro import animation as gyt_animation
                ps = full(gyt_animation(slot,u_i,move))
            if rig.get("gyokko_sprite"):
                from characters.gyokko import animation as gy_animation
                ps = full(gy_animation(slot,u_i,move))
            if rig.get("hantengu_sprite"):
                from characters.hantengu import animation as ht_animation
                ps = full(ht_animation(slot,u_i,move))
            if rig.get("akaza_sprite"):
                from characters.akaza import animation as akaza_animation
                ps = full(akaza_animation(slot,u_i,move))
            if rig.get("douma_sprite"):
                from characters.douma import animation as ice_animation
                ps = full(ice_animation(slot,u_i,move))
            if rig.get("kokushibo_sprite"):
                from characters.kokushibo import animation as moon_animation
                ps = full(moon_animation(slot,u_i,move))
            if rig.get("yoriichi_sprite"):
                from characters.yoriichi import animation as sun_animation
                ps = full(sun_animation(slot,u_i,move))
            if rig.get("obanai_sprite"):
                from characters.obanai import animation as snake_animation
                ps = full(snake_animation(slot,u_i,move))
            if rig.get("sanemi_sprite"):
                from characters.sanemi import animation as wind_animation
                ps = full(wind_animation(slot,u_i,move))
            if rig.get("gyomei_sprite"):
                from characters.gyomei import animation as stone_animation
                ps = full(stone_animation(slot,u_i,move))
            if rig.get("mitsuri_sprite"):
                from characters.mitsuri import animation as love_animation
                ps = full(love_animation(slot,u_i,move))
            if rig.get("tokito_sprite"):
                from characters.tokito import animation as mist_animation
                ps = full(mist_animation(slot,u_i,move))
            if rig.get("uzui_sprite"):
                from characters.uzui import animation as uz_animation
                ps = full(uz_animation(slot,u_i,move))
            if rig.get("rengoku_sprite"):
                from characters.rengoku import animation as ren_animation
                ps = full(ren_animation(slot,u_i,move))
            if shin_move:
                from characters.shinobu import animation as shin_animation
                ps = full(shin_animation(slot,u_i,move))
            if gojo_move:
                from characters.gojo import animation as gojo_animation
                ps = full(gojo_animation(slot,u_i,move))
            if deidara_move:
                from characters.deidara import animation as deidara_animation, spec as deidara_spec
                if deidara_spec(slot) or slot == "cr_sk": ps = full(deidara_animation(slot,u_i))
            if guy_move:
                from characters.might_guy import spec as guy_spec, animation as guy_animation
                if guy_spec(slot) or slot == "cr_sk": ps = full(guy_animation(slot,u_i))
            if neji_move:
                if rig.get("char_id") == "hinata":
                    from characters.hinata import spec as neji_spec, animation as neji_animation
                else:
                    from characters.neji import spec as neji_spec, animation as neji_animation
                if neji_spec(slot) or slot == "cr_sk": ps = full(neji_animation(slot,u_i))
            if rig.get("jiraiya_sprite"):
                ps["jir_u"] = u_i
            if rig.get("hinata_shoyo_sprite"):
                from characters.hinata_shoyo import pose_at as hs_pose
                ps = hs_pose(slot,u_i,move)
            if lee_super:
                from characters.rock_lee import GUARD
                ps = full(lee_animation(slot,u_i,GUARD))
            elif rig.get('rocklee_attire') and slot=='cr_sk':
                ps.update(lee_style='dash',lee_phase='prep',lee_power=math.sin(math.pi*u_i),lee_u=u_i,rocklee_aura='none')
            if ps.get("pucci_disc_hit_landed"):
                ps["ws_disc_hit_landed"] = True
                ps["ws_disc_u"] = u_i
            if rig.get("jotaro_stand") and slot == "hv_ult":
                if 1/3 <= u_i < 2/3:
                    q = (u_i - 1/3) * 3
                    ps = dict(full(keys[2] if q < .51 else keys[4] if q < .985 else keys[6]))
                elif u_i < 1/3:
                    ps = dict(sample([keys[0],keys[1],keys[1]],u_i*3))
                else:
                    ps = dict(sample([keys[6],keys[7]],(u_i-2/3)*3))
            if ps.get("ora_barrage"):
                ps["ora_phase"] = u_i * (92.0 if slot == "hv_ult" and rig.get("jotaro_stand") else 16.0 if (rig.get("jotaro_stand") or rig.get("dio_stand") or rig.get("josuke_stand") or rig.get("johnny_stand")) else 3.0)
                ps["sp_ext"] = 12.0 + 14.0 * abs(math.sin(u_i * 3.0 * math.pi))
            if ps.get("sc_multi_thrust"):
                ps["sc_phase"] = u_i * 3.0
                ps["sc_ext"] = 14.0 + 14.0 * abs(math.sin(u_i * 3.0 * math.pi))
            if ps.get("sanji_diable_flame") or ps.get("sanji_ifrit_flame"):
                f_in = min(1.0, u_i / 0.28)
                f_out = min(1.0, (1.0 - u_i) / 0.28)
                ps["flame_fade"] = max(0.0, min(f_in, f_out))
            if rig.get("luffy_snakeman_attire"):
                ps["sn_steam_phase"] = math.tau * u_i
                if ps.get("sn_arm_reach"):
                    ps["sn_arm_phase"] = u_i * float(ps.get("sn_arm_curves", 4)) * math.pi * 1.5
            if stand_motion.is_stand(rig): ps["stand_u"] = u_i
            fr = render_pose(rig, ps, canvas=canvas, anchor=anchor)
            if slot.startswith("combo_"):
                from combo_visuals import decorate
                fr = decorate(fr, data, ps, u_i)
            if rig.get("zoro_new_sprite") and not move.is_throw:
                from zoro_king_vfx import decorate as zoro_vfx
                fr = zoro_vfx(fr, slot, u_i)
            frames.append(fr)
        clips[slot] = Clip(frames, "progress")
    charge_keys = [
        P(lean=-8, hip=(-2, 1), arm_f=(-72, -35), fist_f=4.6, arm_b=(30, 120), deku_cowling=True),
        P(lean=-12, hip=(-3, 2), arm_f=(-82, -42), fist_f=5.4, arm_b=(20, 110), deku_cowling=True, deku_fajin=True),
        P(lean=-14, hip=(-3, 2), arm_f=(-88, -45), fist_f=6.2, arm_b=(15, 105), deku_cowling=True, deku_fajin=True),
    ]
    clips["punch_charge"] = Clip([render_pose(rig, sample(charge_keys, i / 4.0), canvas=canvas, anchor=anchor) for i in range(5)], "progress")
    if "vegetto_crossed_kicks" in data.poses:
        ck_keys = data.poses["vegetto_crossed_kicks"]
        clips["vegetto_crossed_kicks"] = Clip([render_pose(rig, sample(ck_keys, i / float(max(1, attack_frames - 1))), canvas=canvas, anchor=anchor) for i in range(attack_frames)], "progress")
    return clips


def render_portrait(data, size=52):
    """Native 56px portrait centered on the real head, using the unique stance."""
    rig = data.rig
    pose = character_idle_poses(data, 1)[0]
    frame = render_pose(rig, pose)
    j = skeleton(pose)
    b = float(pose.get("body_scale", rig.get("scale", 1.0)))
    dy = GY - _extent(j) * b if pose["ground"] else GY - 36
    hx, hy = CX + j["head"][0] * b, dy + j["head"][1] * b
    if rig.get("johnny_stand"): hx,hy=CX,GY-54*b
    out = pygame.Surface((56, 56), pygame.SRCALPHA)
    out.blit(frame, (int(round(28-hx)), int(round(29-hy))))
    return out


class SpriteBank:
    """Banco de sprites em cache (animações e retratos por personagem)."""

    def __init__(self):
        self._clips = {}
        self._portraits = {}

    def clips(self, data):
        if data.id not in self._clips:
            c = build_clips(data)
            try:
                from animation import load_external
                c.update(load_external(data.id))
            except Exception:
                pass
            self._clips[data.id] = c
        return self._clips[data.id]

    def portrait(self, data):
        if data.id not in self._portraits:
            self._portraits[data.id] = render_portrait(data)
        return self._portraits[data.id]

"""Guardas de espera em pixel art, inspiradas nas silhuetas dos animes.
Ângulos do rig: 0 = para baixo, 90 = frente, 180 = para cima.
Não altera hitboxes, atributos, movimentos ou temporização do combate.
"""
import math

# lean, braço próximo (ombro, antebraço), braço distante,
# perna próxima (coxa, canela), perna distante, ritmo/amplitude, detalhes do rig.
def stance(lean, af, ab, lf, lb, motion=1.0, **details):
    return dict(lean=lean, arm_f=af, arm_b=ab, leg_f=lf, leg_b=lb,
                motion=motion, **details)

STANCES = {
    "kaigaku": stance(-3,(42,128),(-12,105),(26,-8),(-25,-10),.65,sword_angle=-105.),
    "zenitsu": stance(5,(32,124),(16,139),(28,-10),(-29,-12),.8,sword_angle=-108.),
    "tanjiro": stance(10,(49,139),(35,145),(34,-6),(-35,-10),.8,sword_angle=-52.),
    "whis": stance(-4,(22,65),(-16,18),(12,2),(-17,-5),.35),
    "vados": stance(-4,(22,65),(-16,18),(12,2),(-17,-5),.35),
    "bills": stance(-5,(25,150),(-20,15),(18,1),(-23,-5),.65),
    # Dragon Ball: guardas, transformações e fusões individualizadas.
    'base_goku': stance(12, (48, 135), (-30, 144), (40,-8), (-36,-16), 1.7),
    'goku': stance(9, (42, 143), (-43, 134), (36,-6), (-38,-12), 1.6),
    'ssj3_goku': stance(5, (32, 132), (-49, 110), (34,-10), (-42,-10), .9),
    'god_goku': stance(2, (40, 146), (-25, 125), (30,-6), (-28,-8), 1.1),
    'goku_blue': stance(11, (58, 142), (-38, 150), (43,-17), (-35,-18), 1.35),
    'mui_goku': stance(-3, (9, 14), (-12, 20), (13,2), (-20,-5), .45),
    'goku_black': stance(-7, (12, 152), (-24, 18), (24,0), (-35,-7), .65),
    'base_vegeta': stance(-4, (45, 137), (-45, 145), (38,-8), (-41,-13), .9),
    'vegeta': stance(-6, (68, -157), (-56, 150), (32,-5), (-32,-7), .5),
    'god_vegeta': stance(3, (37, 155), (-35, 145), (37,-10), (-33,-13), 1.05),
    'vegeta_blue': stance(10, (56, 148), (-52, 150), (44,-15), (-39,-18), 1.3),
    'vegetto_base': stance(-7, (68, -150), (-60, 139), (21,2), (-29,-6), .45),
    'vegetto_ssj': stance(-3, (59, -151), (-65, 142), (29,-5), (-35,-8), .6),
    'vegetto_blue': stance(-8, (75, -156), (-53, 156), (28,0), (-33,-5), .55),
    'gogeta_base': stance(0, (15, 46), (-31, 52), (30,-5), (-30,-8), .75),
    'gogeta_ssj': stance(8, (46, 139), (-33, 126), (37,-11), (-39,-11), 1.15),
    'gogeta_blue': stance(4, (49, 142), (-37, 150), (41,-13), (-34,-13), .8),
    'gogeta_ssj4': stance(-11, (67, -145), (-63, 138), (35,-2), (-37,-5), .7),
    'teen_gohan': stance(14, (57, 155), (-32, 150), (42,-14), (-31,-18), 1.55),
    'mystic_gohan': stance(5, (35, 143), (-36, 107), (28,-5), (-36,-10), .8),
    'gohan_beast': stance(-5, (24, 33), (-29, 37), (39,-4), (-42,-8), .75),
    'broly': stance(15, (40, 75), (-48, 49), (49,-15), (-46,-20), 2.25),
    'piccolo': stance(5, (57, 146), (-41, 119), (33,-8), (-34,-13), .85),
    'orange_piccolo': stance(-2, (29, 43), (-35, 46), (38,-7), (-39,-10), .7),
    'final_form_frieza': stance(-8, (25, 145), (-18, 10), (17,1), (-20,-4), .6),
    'golden_frieza': stance(-12, (37, 158), (-29, 17), (22,-2), (-26,-5), .8),
    'super_buu': stance(8, (27, 25), (-41, 17), (31,-3), (-39,-12), 1.4),
    'kid_buu': stance(23, (58, 122), (-60, 77), (53,-23), (-43,-22), 2.9),
    'hit': stance(-4, (5, 28), (-11, 35), (19,1), (-22,-4), .3),
    'zamasu': stance(-7, (42, 159), (-22, 12), (18,2), (-26,-7), .45),
    # Naruto
    'might_guy': stance(4,(62,151),(-38,139),(27,-8),(-34,-12),1.0),
    'naruto_kid': stance(19, (57, 140), (-44, 150), (44,-17), (-42,-17), 2.2),
    'naruto': stance(14, (51, 135), (-35, 140), (40,-10), (-38,-20), 1.6),
    'naruto_adulto': stance(5, (46, 151), (-28, 133), (28,-7), (-28,-9), 1.1),
    'naruto_sage': stance(4, (37, 137), (-30, 120), (34,-10), (-34,-10), .7),
    'hiruzen': stance(13,(45,155),(26,144),(38,-16),(-38,-18),.65),
    'shikamaru': stance(3,(37,142),(-22,42),(17,-7),(-22,-10),.65),
    'tsunade': stance(5,(28,116),(-34,103),(28,-8),(-31,-12),.85),
    'sakura': stance(3,(52,28),(-78,15),(14,29),(-40,-12),.85),
    'sasuke_kid': stance(12, (58, 153), (-45, 103), (36,-12), (-41,-16), 1.1),
    'sasuke_cs2': stance(6, (52, 149), (-40, 114), (34,-10), (-40,-14), .95),
    'sasuke': stance(9, (30, 68), (-27, 130), (34,-8), (-36,-15), .8, sword_angle=-73),
    'konan': stance(-3,(22,96),(-28,65),(13,0),(-18,-4),.45),
    'shisui': stance(2,(10,35),(-18,22),(19,-3),(-24,-8),.65),
    'orochimaru': stance(-2,(22,140),(-20,130),(14,0),(-19,-5),.45),
    'sasori': stance(-2,(42,124),(-32,112),(17,-2),(-20,-7),.55),
    'kisame': stance(-2,(28,158),(-15,24),(22,-4),(-24,-8),.65,samehada_angle=-148),
    'obito': stance(-2,(35,145),(-12,10),(19,0),(-25,-5),.55),
    'tobi': stance(-2,(35,145),(-12,10),(19,0),(-25,-5),.55),
    'deidara': stance(-3,(25,127),(-30,46),(20,-4),(-24,-7),.5),
    'hidan': stance(-3,(26,122),(-18,30),(24,-5),(-28,-9),.65,scythe_angle=-67),
    'itachi': stance(-2, (8, 105), (-18, 34), (17,0), (-19,-5), .35),
    # One Piece
    'luffy': stance(18, (50, 145), (-46, 142), (45,-13), (-42,-18), 2.1),
    'luffy_gear5': stance(-8,(24,115),(-30,85),(29,-8),(-34,-12),2.3),
    'luffy_gear4': stance(9, (48, 132), (-42, 112), (52,-34), (-49,-25), 2.8, fist_f=7.0, fist_b=6.6),
    'luffy_snakeman': stance(11, (59, 144), (-33, 144), (41,-22), (-38,-24), 2.4, fist_f=6.5, fist_b=5.8),
    'zoro': stance(7, (22, 75), (-40, 35), (28,-8), (-30,-8), .65, sword_angle_f=24, sword_angle_b=150, sword_angle_m=-7),
    'sanji': stance(-8, (5, -10), (-13, 13), (17,-1), (-38,-15), .65),
    'whitebeard': stance(-3, (36, 132), (-34, 12), (33,-3), (-39,-5), .5, bisento_angle=-84, bisento_len=48),
    # Bleach
    'ichigo': stance(12, (43, 105), (-43, 123), (39,-10), (-43,-12), 1.0, sword_angle=-65),
    'ichigo_tybw': stance(6, (55, 85), (-51, 115), (39,-12), (-37,-13), .8, sword_angle=-60),
    'byakuya': stance(-4, (16, 58), (-15, 12), (18,1), (-22,-6), .4, sword_angle=-74),
    'rukia': stance(5, (47, 103), (-23, 137), (29,-6), (-36,-11), .7, sword_angle=-56),
    'uryu': stance(-4, (89, 94), (-26, 151), (22,-3), (-28,-7), .45, uryu_bow=True),
    'ulquiorra': stance(-6, (8, 28), (-10, 14), (15,1), (-18,-5), .35, sword_angle=-72),
    'aizen': stance(-4, (22,12), (-19,-11), (14,1), (-18,-3), .30, sword_angle=48, sword_len=39),
    'aizen_tybw': stance(-4, (22,12), (-19,-11), (14,1), (-18,-3), .30, sword_angle=48, sword_len=39),
    # Jujutsu Kaisen
    'yuji': stance(16, (54, 149), (-43, 157), (43,-15), (-38,-18), 1.8),
    'sukuna': stance(-9, (25, 151), (-32, 24), (32,-4), (-37,-6), .65),
    'gojo': stance(-4, (24,145), (-16,65), (18,3), (-27,-8), .45, fist_f=2.8),
    'megumi': stance(9, (51, 142), (-30, 111), (35,-9), (-35,-12), .95, fist_f=3.3, fist_b=3.3),
    # Hunter x Hunter
    'gon': stance(16, (38, 147), (-42, 129), (43,-15), (-39,-15), 1.9),
    'killua': stance(26, (49, 88), (-54, 67), (54,-21), (-44,-23), 1.65, fist_f=2.9, fist_b=2.9),
    # JoJo: posição dos usuários e do Stand, preservando os rigs existentes.
    'jotaro': stance(-8, (3, 15), (-5, 16), (23,0), (-29,-4), .45, sp_hover_x=27., sp_hover_y=-20.),
    'gappy': stance(-4, (25,115), (-18,85), (24,-6), (-25,-7), .65, sp_hover_x=27., sp_hover_y=-19.),
    'jolyne': stance(-4, (22,125), (-22,110), (24,-6), (-25,-7), .65, sp_hover_x=27., sp_hover_y=-19.),
    'johnny': stance(-14, (42,112), (-22,86), (78,20), (-62,28), .35, sp_hover_x=28., sp_hover_y=-20.),
    'giorno': stance(-6, (36,65), (-12,10), (22,-4), (-25,-6), .45, sp_hover_x=27., sp_hover_y=-19.),
    'josuke': stance(-7, (6, 18), (-6, 18), (22,0), (-27,-4), .5, sp_hover_x=27., sp_hover_y=-19.),
    'dio': stance(-17, (54, 158), (-62, 72), (32,-3), (-38,-8), .75, sp_hover_x=23., sp_hover_y=-18.),
    'polnareff': stance(-5, (42, 119), (-27, 134), (32,-9), (-40,-14), .8, sc_hover_x=30., sc_hover_y=-18.),
    'pucci': stance(2, (22, 133), (-20, 140), (19,-3), (-22,-5), .4, ws_hover_x=26., ws_hover_y=-18.),
    'pucci_lua_nova': stance(-9, (40, 147), (-38, 63), (24,-2), (-30,-6), .55, ws_hover_x=30., ws_hover_y=-20.),
    # My Hero Academia, One Punch Man, Record of Ragnarok e Hajime no Ippo.
    'deku': stance(22, (58, 151), (-38, 153), (48,-19), (-42,-20), 1.65),
    'todoroki': stance(2, (39, 105), (-31, 30), (29,-7), (-34,-10), .65),
    'saitama': stance(-2, (8, 13), (-10, 15), (12,1), (-16,-4), .4),
    'adam': stance(1, (31, 139), (-29, 119), (25,-5), (-30,-8), .75),
    'baki': stance(12, (47,144), (-35,155), (31,-9), (-33,-12), 1.9),
    'ippo': stance(23, (46, 165), (-22, 169), (48,-18), (-39,-23), 2.7),
}


def idle_frames(char_id, n=12, variant=None):
    """Gera uma sequência cíclica; mantém os pés estáveis e move o tronco/guarda."""
    base = dict(STANCES[char_id])
    amp = base.pop('motion')
    if variant == 'shoot':
        base.update(lean=27, arm_f=(38,125), arm_b=(-46,80), leg_f=(51,-23), leg_b=(-42,-20))
    elif variant == 'vasto':
        base.update(lean=21, arm_f=(28,70), arm_b=(-48,45), leg_f=(47,-15), leg_b=(-42,-20), sword_angle=-45)
    for i in range(n):
        wave = math.sin(2 * math.pi * i / n)
        wave2 = math.sin(2 * math.pi * i / n + math.pi / 3)
        p = dict(base)
        p['lean'] += amp * wave
        p['head'] = (1.0, .32 * amp * wave2)
        for key, sign in [('arm_f', 1), ('arm_b', -1)]:
            a,b = base[key]
            p[key] = (a + sign * amp * wave, b + sign * amp * 1.6 * wave2)
        for key in ('sp_hover_y', 'sc_hover_y', 'ws_hover_y'):
            if key in base:
                p[key] += 1.3 * wave
        yield p

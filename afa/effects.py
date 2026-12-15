"""Efeitos visuais: partículas, faíscas de impacto, ondas, rastros,
tremor de câmera, flash de tela e desenho de projéteis."""
import math
import random

import pygame

import settings
from settings import INTERNAL_W, INTERNAL_H, GROUND_Y

SPARK = {
    "light": ((255, 255, 210), (255, 220, 90), 16, 5),
    "medium": ((255, 230, 150), (255, 150, 40), 24, 7),
    "heavy": ((255, 200, 120), (255, 70, 30), 34, 10),
    "ultimate": ((255, 255, 255), (120, 190, 255), 50, 14),
}


class Effects:
    def __init__(self):
        self.parts = []      # partículas: [x, y, vx, vy, life, max, color, size, gravity]
        self.sparks = []     # [x, y, t, kind, rot, blocked]
        self.jotaro_hits = []
        self.nk_video_hits = []
        self.nk1_video_hits = []
        self.sasuke_video_hits = []
        self.sakura_hits = []
        self.shikamaru_hits = []
        self.itachi_hits = []
        self.orochimaru_hits = []
        self.shisui_hits = []
        self.rukia_hits = []
        self.tsunade_hits = []
        self.sasuke_cs2_hits = []
        self.diavolo_hits = []
        self.kira_hits = []
        self.valentine_hits = []
        self.josuke_hits = []
        self.lee_hits = []
        self.luffy_stardust_hits = []
        self.jonathan_hits = []
        self.tanjiro_hits = []
        self.zen_dashes = []
        self.nez_cinema = 0.0
        self.nez_cinema_max = 1.0
        self.zen_cinema = 0.0
        self.zen_cinema_max = 1.0
        self.zen_cinema_dark = False
        self.jotaro_time_stop = False
        self.dio_time_stop = False
        self.jotaro_time_origin = (INTERNAL_W / 2, GROUND_Y - 64)
        self.minato_marks = []
        self.minato_trails = []
        self.rings = []      # [x, y, t, max_r, color]
        self.ghosts = []     # [surface, x, y, life, max]
        self.deku_bolts = [] # [pts, life, max, color, width]
        self.deku_winds = [] # [x, y, vx, vy, length, life, max, color, width]
        self.ice_trails = [] # [x0, x1, y, life, max]
        self.fuga_pillars = [] # [x, y_top, y_bot, life, max]
        self.mui_trails = []   # [x0, x1, y, dir, life, max]
        self.aizen_hypnosis_timer = 0.0
        self.aizen_illusion_clones = [] # [x, y, dir, life, max]
        self.kawarimi_logs = [] # [x, y, life, max]
        self.naruto_clones = [] # [x, y, dir, pose_slot, life, max]
        self.gamakichi_summons = [] # [x, y, dir, life, max]
        self.sage_clones = [] # [x, y, dir, pose_slot, life, max]
        self.naruto_kid_clones = [] # [x, y, dir, life, max]
        self.mk2_arms = [] # [x0, y0, x1, y1, width, life, max]
        self.mk2_fox_heads = [] # [x, y, dir, life, max]
        self.bm_arms = [] # [x0, y0, x1, y1, col_main, col_edge, width, life, max]
        self.aizen_glass_shatter_timer = 0.0
        self.aizen_glass_origin = (INTERNAL_W // 2, INTERNAL_H // 2)
        self.wb_ground_cracks = [] # [x, dir, life, max]
        self.adam_bursts = [] # [x, y, direction, style, age, duration]
        self.adam_trails = [] # [x0, y0, x1, y1, color, width, life, max]
        self.adam_afterimages = [] # [x, y, dir, color, life, max]

        self.shake = 0.0
        self.flash = 0.0
        self.mih_white_fade = 0.0
        self.flash_color = (255, 255, 255)
        self.lanza_fade_timer = 0.0
        self.lanza_fade_dur = 0.95
        self.dark = 0.0
        self.kageyoshi_dark = 0.0
        self.void_timer = 0.0
        self.void_elapsed = 0.0
        self.sukuna_domain_timer = 0.0
        self.shrine_slashes = [] # [x0, y0, x1, y1, life, max]
        self.time_stop_timer = 0.0
        self.tsukuyomi_timer = 0.0
        self.time_stop_max = 5.0
        self.time = 0.0
        self.last_cam_x = 0.0
        self._shadow = pygame.Surface((48, 12), pygame.SRCALPHA)
        pygame.draw.ellipse(self._shadow, (0, 0, 0, 90), (0, 0, 48, 12))

    def spawn_adam_trail(self, x0, y0, x1, y1, color=(255, 255, 255), width=4, life=0.18):
        self.adam_trails.append([float(x0), float(y0), float(x1), float(y1), tuple(color), int(width), float(life), float(life)])

    def spawn_adam_afterimage(self, x, y, direction=1, color=(244, 224, 212), life=0.16):
        # Cada imagem representa um braço/punho sólido, não uma silhueta translúcida.
        self.adam_afterimages.append([float(x), float(y), 1 if direction >= 0 else -1, (244, 224, 212), float(life), float(life)])

    def spawn_adam_hit_impact(self, x, y, direction=1, heavy_hit=False, slot="", final=True):
        """VFX exclusivamente no contato confirmado pelo combate."""
        d = 1 if direction >= 0 else -1
        style = ("red" if slot in ("sp_ult", "il_ult", "air_sp_ult", "air_il_ult") else
                 "blue" if slot == "cr_ult" and final else
                 "green" if slot == "f_ult" else
                 "gold" if heavy_hit or final else "orange")
        duration = 0.48 if style in ("blue", "red") else 0.19 if style == "green" else 0.15
        self.adam_bursts.append([x,y,d,style,0.0,duration])
        colors = {"red": [(255,45,35),(255,135,65),(255,245,225)],
                  "blue": [(235,250,255),(75,155,255),(150,224,255)],
                  "green": [(105,255,105),(230,255,220),(25,195,92)]}.get(style, [(255,255,210),(255,194,54),(255,88,18)])
        self.burst(x,y, 24 if heavy_hit else 6, colors, speed=235 if heavy_hit else 135,
                   life=0.30 if heavy_hit else 0.14,size=3,gravity=90)
        if heavy_hit or style in ("red", "blue"):
            self.rings.append([x,y,0.0,84 if style in ("red","blue") else 40,colors[0]])
            self.shake=max(self.shake,0.65 if style in ("red","blue") else 0.35)
        if style == "blue":
            self.burst(x,GROUND_Y-4,22,[(112,89,68),(166,136,100),(220,185,139)],speed=185,life=0.45,size=4,gravity=350)

    def spawn_adam_melee_vfx(self, x, y, direction=1, kind="basic"):
        d = 1 if direction >= 0 else -1
        if kind == "lp":
            # Soco de Adão (J): pequena distorção branca no impacto
            self.rings.append([x + d * 54, y - 48, 0.0, 22, (255, 255, 255)])
            self.burst(x + d * 54, y - 48, 5, [(255, 255, 255)], speed=95, life=0.16, size=2, gravity=80)
        elif kind == "lk":
            # Chute Rápido (K): chute lateral no abdômen
            self.spawn_adam_trail(x + d * 12, y - 38, x + d * 72, y - 44, (255, 255, 255), 3, 0.14)
            self.burst(x + d * 64, y - 42, 6, [(255, 255, 255), (235, 244, 255)], speed=120, life=0.20, size=2, gravity=120)
        elif kind == "hv":
            # U: barragem contínua com uma única mão avançando e recuando.
            for idx in range(9):
                ox = 34 + (idx % 3) * 17
                oy = -48 - ((idx * 13) % 30)
                px, py = x + d * ox, y + oy
                self.spawn_adam_afterimage(px, py, d, (244, 224, 212), 0.18)
                self.spawn_adam_trail(px - d * 25, py + 2, px + d * 13, py - 2,
                                      (255, 255, 255), 4, 0.15)
            self.rings.append([x + d * 86, y - 54, 0.0, 48, (255, 255, 255)])
            self.burst(x + d * 86, y - 54, 16, [(255, 255, 255), (255, 186, 78)], speed=205, life=0.28, size=3, gravity=120)
        elif kind == "sp":
            # Soco Relâmpago (I): linha branca atravessando até o impacto
            self.spawn_adam_trail(x - d * 60, y - 48, x + d * 210, y - 48, (255, 255, 255), 5, 0.20)
            self.rings.append([x + d * 140, y - 48, 0.0, 44, (255, 255, 255)])
            self.burst(x + d * 140, y - 48, 12, [(255, 255, 255)], speed=220, life=0.25, size=2, gravity=100)
        elif kind == "sk":
            # O: chute machado — a perna sobe e desce verticalmente como uma lâmina.
            self.spawn_adam_trail(x + d * 34, y - 142, x + d * 72, y - 12, (255, 255, 255), 7, 0.22)
            self.spawn_adam_trail(x + d * 40, y - 136, x + d * 72, y - 14, (255, 208, 104), 3, 0.20)
            self.rings.append([x + d * 72, y - 12, 0.0, 56, (255, 255, 255)])
            self.burst(x + d * 72, y - 12, 20, [(255, 255, 255), (255, 190, 72), (255, 112, 48)], speed=220, life=0.32, size=3, gravity=170)
        elif kind == "ult":
            # Sequência de Zeus (L): múltiplos braços/imagens residuais batendo muito rápido + explosão branca e dourada
            for idx_a in range(14):
                ax = x + d * (10 + idx_a * 12)
                ay = y - 22 - ((idx_a * 11) % 52)
                self.spawn_adam_afterimage(ax, ay, d, (255, 246, 196), 0.26)
                self.spawn_adam_trail(ax - d * 24, ay + ((idx_a % 3) - 1) * 6, ax + d * 42, ay - ((idx_a % 3) - 1) * 6, (255, 255, 255), 4, 0.22)
            fx = x + d * 112
            fy = y - 50
            self.rings.append([fx, fy, 0.0, 114, (255, 255, 255)])
            self.rings.append([fx, fy, 0.0, 84, (255, 212, 58)])
            self.rings.append([fx, fy, 0.0, 52, (255, 255, 255)])
            self.burst(fx, fy, 44, [(255, 255, 255), (255, 214, 58), (255, 246, 196)], speed=340, life=0.52, size=3, gravity=120)
            self.flash = max(self.flash, 0.44)
            self.flash_color = (255, 250, 215)
        elif kind == "f_lp":
            # Investida Divina (D + J)
            self.spawn_adam_trail(x + d * 10, y - 52, x + d * 82, y - 52, (255, 255, 255), 4, 0.16)
            self.rings.append([x + d * 76, y - 52, 0.0, 30, (255, 255, 255)])
            self.burst(x + d * 76, y - 52, 8, [(255, 255, 255)], speed=150, life=0.22, size=2, gravity=140)
        elif kind == "f_lk":
            # Chute Giratório (D + K)
            self.spawn_adam_trail(x + d * 8, y - 34, x + d * 88, y - 40, (255, 255, 255), 5, 0.18)
            self.rings.append([x + d * 78, y - 36, 0.0, 42, (255, 255, 255)])
            self.burst(x + d * 78, y - 36, 10, [(255, 255, 255), (255, 224, 110)], speed=175, life=0.26, size=2, gravity=180)
        elif kind == "f_hv":
            # Barragem de Socos (D + U): vários socos alternados + gancho final que lança para longe
            for idx_b in range(8):
                bx = x + d * (18 + idx_b * 14)
                by = y - 34 - ((idx_b * 10) % 40)
                self.spawn_adam_afterimage(bx, by, d, (244, 224, 212), 0.20)
                self.spawn_adam_trail(bx - d * 14, by, bx + d * 28, by - 6, (255, 255, 255), 3, 0.18)
            self.rings.append([x + d * 94, y - 62, 0.0, 62, (255, 186, 78)])
            self.rings.append([x + d * 94, y - 62, 0.0, 38, (255, 255, 235)])
            self.burst(x + d * 94, y - 62, 22, [(255, 255, 255), (255, 174, 48), (255, 62, 30)], speed=260, life=0.36, size=3, gravity=160)
        elif kind == "f_sp":
            # Barragem de Vinte Golpes: deslocamento contínuo com punhos sobrepostos.
            for idx_20 in range(18):
                px_20 = x + d * (12 + idx_20 * 9)
                py_20 = y - 24 - ((idx_20 * 13) % 46)
                self.spawn_adam_afterimage(px_20, py_20, d, (244, 224, 212), 0.22)
                self.spawn_adam_trail(px_20 - d * 20, py_20, px_20 + d * 30, py_20 - 4, (255, 245, 220), 4, 0.18)
            self.rings.append([x + d * 168, y - 50, 0.0, 82, (255, 142, 54)])
            self.burst(x + d * 168, y - 50, 28, [(255, 255, 255), (255, 170, 55), (255, 66, 36)], speed=280, life=0.38, size=3, gravity=130)
        elif kind == "f_sk":
            # Ruptura de Energia: linha verde rápida que acompanha o avanço e corta a tela.
            self.spawn_adam_afterimage(x - d * 34, y, d, (110, 255, 140), 0.22)
            self.spawn_adam_trail(x - d * 12, y - 46, x + d * 126, y - 52, (70, 255, 125), 7, 0.22)
            self.spawn_adam_trail(x + d * 6, y - 46, x + d * 126, y - 52, (220, 255, 224), 2, 0.20)
            self.rings.append([x + d * 118, y - 52, 0.0, 70, (85, 255, 140)])
            self.burst(x + d * 118, y - 52, 18, [(80, 255, 130), (220, 255, 225)], speed=225, life=0.30, size=3, gravity=100)
        elif kind == "f_ult":
            # Punho de Zeus (D + L): sequência em velocidades absurdas + soco reto com grande distorção visual no ar
            for idx_z in range(12):
                zx = x + d * (14 + idx_z * 13)
                zy = y - 26 - ((idx_z * 9) % 44)
                self.spawn_adam_afterimage(zx, zy, d, (255, 248, 210), 0.24)
                self.spawn_adam_trail(zx - d * 20, zy, zx + d * 36, zy, (255, 255, 255), 4, 0.20)
            fx = x + d * 116
            fy = y - 50
            self.rings.append([fx, fy, 0.0, 124, (255, 255, 255)])
            self.rings.append([fx, fy, 0.0, 88, (255, 220, 84)])
            self.burst(fx, fy, 36, [(255, 255, 255), (255, 220, 84)], speed=320, life=0.46, size=3, gravity=110)
            self.flash = max(self.flash, 0.36)
            self.flash_color = (255, 255, 255)
        elif kind == "cr_lp":
            # Soco Baixo (S + J)
            self.spawn_adam_trail(x + d * 10, y - 28, x + d * 64, y - 28, (255, 255, 255), 3, 0.14)
            self.burst(x + d * 58, y - 28, 6, [(255, 255, 255)], speed=110, life=0.18, size=2, gravity=120)
        elif kind == "cr_lk":
            # Chute Rasteiro (S + K)
            self.spawn_adam_trail(x + d * 10, y - 10, x + d * 84, y - 10, (255, 255, 255), 4, 0.16)
            self.burst(x + d * 74, y - 10, 8, [(255, 255, 255)], speed=130, life=0.22, size=2, gravity=160)
        elif kind == "cr_hv":
            # Gancho Ascendente (S + U): gancho de baixo para cima lançando ao ar
            self.spawn_adam_trail(x + d * 22, y - 18, x + d * 64, y - 86, (255, 255, 255), 5, 0.20)
            self.rings.append([x + d * 64, y - 78, 0.0, 48, (255, 255, 255)])
            self.burst(x + d * 64, y - 78, 14, [(255, 255, 255), (255, 232, 140)], speed=200, life=0.30, size=2, gravity=140)
        elif kind == "cr_sp":
            # Esquiva dos Olhos (S + I): olhos dourados e aparece atrás do inimigo
            self.spawn_adam_afterimage(x - d * 36, y, d, (255, 214, 68), 0.22)
            self.rings.append([x, y - 48, 0.0, 44, (255, 214, 68)])
            self.burst(x, y - 48, 10, [(255, 214, 68), (255, 255, 255)], speed=150, life=0.24, size=2, gravity=90)
        elif kind == "cr_sk":
            # Reflexo Divino (S + O): postura defensiva / esquiva automática
            self.rings.append([x, y - 40, 0.0, 46, (255, 224, 96)])
            self.burst(x, y - 40, 10, [(255, 224, 96), (255, 255, 255)], speed=140, life=0.24, size=2, gravity=80)
        elif kind == "cr_ult":
            # Punho Celestial (S + L): onda de choque branca e dourada espalhando pela arena
            self.rings.append([x + d * 30, y - 8, 0.0, 145, (255, 255, 255)])
            self.rings.append([x + d * 30, y - 8, 0.0, 112, (255, 214, 64)])
            self.rings.append([x + d * 30, y - 8, 0.0, 76, (255, 246, 196)])
            self.burst(x + d * 40, y - 8, 32, [(255, 255, 255), (255, 214, 64)], speed=310, life=0.45, size=3, gravity=220)
            self.flash = max(self.flash, 0.36)
            self.flash_color = (255, 250, 220)
        elif kind == "air_lp":
            # Soco Aéreo (Ar + J): rastro branco
            self.spawn_adam_trail(x + d * 10, y - 46, x + d * 72, y - 46, (255, 255, 255), 4, 0.16)
            self.burst(x + d * 64, y - 46, 7, [(255, 255, 255)], speed=130, life=0.20, size=2, gravity=100)
        elif kind == "air_lk":
            # Chute Aéreo (Ar + K): chute lateral no ar
            self.spawn_adam_trail(x + d * 12, y - 38, x + d * 76, y - 42, (255, 255, 255), 4, 0.16)
            self.burst(x + d * 68, y - 40, 8, [(255, 255, 255)], speed=150, life=0.22, size=2, gravity=120)
        elif kind == "air_hv":
            # Barragem Aérea (Ar + U): sequência de socos rápidos no ar e golpe para baixo
            for idx_ah in range(8):
                ax = x + d * (16 + idx_ah * 13)
                ay = y - 28 - ((idx_ah * 9) % 36)
                self.spawn_adam_afterimage(ax, ay, d, (244, 224, 212), 0.20)
                self.spawn_adam_trail(ax - d * 14, ay, ax + d * 28, ay + 8, (255, 255, 255), 3, 0.18)
            self.rings.append([x + d * 76, y - 24, 0.0, 56, (255, 255, 255)])
            self.burst(x + d * 76, y - 24, 16, [(255, 255, 255)], speed=220, life=0.30, size=2, gravity=200)
        elif kind == "d_air_hv":
            # Soco Descendente (Ar + ↓ + U): explosão branca no chão
            self.spawn_adam_trail(x + d * 10, y - 56, x + d * 64, y + 4, (255, 255, 255), 5, 0.20)
            self.rings.append([x + d * 48, y, 0.0, 84, (255, 255, 255)])
            self.burst(x + d * 48, y, 22, [(255, 255, 255)], speed=250, life=0.36, size=3, gravity=220)
        elif kind == "air_sp":
            # Reflexo de Zeus (Ar + I): avanço aéreo extremamente rápido
            self.spawn_adam_trail(x - d * 24, y - 44, x + d * 110, y - 44, (255, 255, 255), 5, 0.18)
            self.spawn_adam_afterimage(x + d * 20, y - 44, d, (255, 244, 185), 0.20)
            self.rings.append([x + d * 88, y - 44, 0.0, 48, (255, 255, 255)])
            self.burst(x + d * 88, y - 44, 14, [(255, 255, 255), (255, 224, 96)], speed=220, life=0.28, size=2, gravity=110)
        elif kind == "air_sk":
            # Esquiva Aérea (Ar + O): desaparece e reaparece atrás com chute que derruba
            self.spawn_adam_afterimage(x - d * 36, y, d, (255, 214, 68), 0.20)
            self.spawn_adam_trail(x + d * 10, y - 38, x + d * 82, y - 34, (255, 255, 255), 4, 0.18)
            self.rings.append([x + d * 74, y - 36, 0.0, 44, (255, 255, 255)])
            self.burst(x + d * 74, y - 36, 12, [(255, 255, 255), (255, 214, 68)], speed=190, life=0.26, size=2, gravity=150)
        elif kind == "air_ult":
            # Punho do Pai (Ar + L): punho com aura dourada e enorme onda de choque ao atingir o chão
            self.rings.append([x + d * 40, y - 8, 0.0, 152, (255, 214, 64)])
            self.rings.append([x + d * 40, y - 8, 0.0, 114, (255, 255, 255)])
            self.burst(x + d * 45, y - 8, 34, [(255, 214, 64), (255, 255, 255)], speed=320, life=0.46, size=3, gravity=220)
            self.flash = max(self.flash, 0.38)
            self.flash_color = (255, 248, 200)
        elif kind == "sk_ult":
            # Contra-ataque dos Olhos (J + K): olhos dourados, desvia e devolve o golpe
            self.spawn_adam_afterimage(x - d * 34, y, d, (255, 214, 64), 0.24)
            self.rings.append([x + d * 74, y - 48, 0.0, 78, (255, 214, 64)])
            self.rings.append([x + d * 74, y - 48, 0.0, 50, (255, 255, 255)])
            self.burst(x + d * 74, y - 48, 22, [(255, 214, 64), (255, 255, 255)], speed=250, life=0.38, size=3, gravity=120)
        elif kind == "sp_ult":
            # Milhões de Socos (O + L): barragem absurda com imagens residuais + explosão dourada gigantesca
            for idx_m in range(16):
                mx = x + d * (12 + idx_m * 11)
                my = y - 20 - ((idx_m * 11) % 54)
                self.spawn_adam_afterimage(mx, my, d, (255, 220, 84), 0.28)
                self.spawn_adam_trail(mx - d * 24, my + ((idx_m % 3) - 1) * 6, mx + d * 44, my - ((idx_m % 3) - 1) * 6, (255, 246, 196), 4, 0.24)
            fx = x + d * 118
            fy = y - 50
            self.rings.append([fx, fy, 0.0, 148, (255, 212, 54)])
            self.rings.append([fx, fy, 0.0, 112, (255, 232, 128)])
            self.rings.append([fx, fy, 0.0, 74, (255, 255, 255)])
            self.burst(fx, fy, 48, [(255, 212, 54), (255, 246, 196), (255, 255, 255)], speed=360, life=0.55, size=3, gravity=120)
            self.flash = max(self.flash, 0.45)
            self.flash_color = (255, 238, 150)
        elif kind == "il_ult":
            # Last Arc Finish: clarão dourado, rajada de golpes e explosão final laranja/branca.
            self.dark = max(self.dark, 0.40)
            fx = x + d * 102
            fy = y - 50
            self.spawn_adam_trail(x - d * 18, fy, fx + d * 56, fy, (255, 245, 210), 7, 0.30)
            self.rings.append([fx, fy, 0.0, 190, (255, 255, 245)])
            self.rings.append([fx, fy, 0.0, 152, (255, 194, 52)])
            self.rings.append([fx, y - 10, 0.0, 220, (255, 114, 34)])
            self.burst(fx, fy, 58, [(255, 255, 255), (255, 190, 48), (255, 82, 32)], speed=390, life=0.62, size=4, gravity=230)
            # Detritos em arco para simular o chão se rompendo.
            self.burst(fx, y - 4, 24, [(150, 120, 92), (205, 176, 130), (255, 196, 90)], speed=250, life=0.58, size=5, gravity=360)
            self.flash = max(self.flash, 0.56)
            self.flash_color = (255, 248, 220)
        elif kind == "air_sk_ult":
            # Barragem Divina Aérea (Ar + O + L): imagens residuais ao redor + soco cruzado lançando contra o chão
            for idx_ad in range(12):
                ax = x + d * (12 + idx_ad * 12)
                ay = y - 24 - ((idx_ad * 10) % 48)
                self.spawn_adam_afterimage(ax, ay, d, (255, 246, 196), 0.24)
                self.spawn_adam_trail(ax - d * 18, ay, ax + d * 34, ay + 6, (255, 255, 255), 4, 0.20)
            self.rings.append([x + d * 88, y - 32, 0.0, 92, (255, 255, 255)])
            self.rings.append([x + d * 88, y - 32, 0.0, 62, (255, 214, 64)])
            self.burst(x + d * 88, y - 32, 30, [(255, 255, 255), (255, 214, 64)], speed=300, life=0.44, size=3, gravity=220)
        elif kind == "air_sp_ult":
            # Punho que Ultrapassa o Tempo — Aéreo (Ar + I + L): grande explosão branca e dourada no céu
            self.dark = max(self.dark, 0.36)
            fx = x + d * 96
            fy = y - 52
            self.spawn_adam_trail(x - d * 14, fy, fx + d * 46, fy, (255, 255, 255), 6, 0.24)
            self.rings.append([fx, fy, 0.0, 145, (255, 255, 255)])
            self.rings.append([fx, fy, 0.0, 108, (255, 214, 64)])
            self.rings.append([fx, fy, 0.0, 70, (255, 248, 204)])
            self.burst(fx, fy, 42, [(255, 255, 255), (255, 214, 64)], speed=340, life=0.48, size=3, gravity=100)
            self.flash = max(self.flash, 0.44)
            self.flash_color = (255, 252, 232)
        else:
            self.spawn_adam_trail(x + d * 12, y - 48, x + d * 66, y - 48, (255, 255, 255), 3, 0.14)
            self.rings.append([x + d * 56, y - 48, 0.0, 26, (255, 255, 255)])
            self.burst(x + d * 52, y - 48, 6, [(255, 255, 255)], speed=120, life=0.22, size=2, gravity=120)

    # ------------------------------------------------------------ spawning
    def burst(self, x, y, n, colors, speed=120, life=0.4, size=2, gravity=300, direction=0, spread=math.pi * 2):
        for _ in range(n):
            a = random.uniform(0, spread) - spread / 2 + (0 if direction == 0 else (0 if direction > 0 else math.pi))
            if direction == 0:
                a = random.uniform(0, math.pi * 2)
            v = random.uniform(0.4, 1.0) * speed
            self.parts.append([x, y, math.cos(a) * v, math.sin(a) * v, life * random.uniform(0.6, 1.0),
                               life, random.choice(colors), size, gravity])

    def spawn_deku_lightning(self, x, y, count=3, reach=36, spread=math.pi * 2, direction=0, width=2):
        for _ in range(count):
            if direction == 0:
                ang = random.uniform(0, math.tau)
            else:
                base_a = 0.0 if direction > 0 else math.pi
                ang = base_a + random.uniform(-spread * 0.5, spread * 0.5)
            segs = random.randint(3, 4)
            pts = [(x, y)]
            cx, cy = x, y
            step = reach / segs
            for _s in range(segs):
                jitter = random.uniform(-0.55, 0.55)
                cx += math.cos(ang + jitter) * step
                cy += math.sin(ang + jitter) * step
                pts.append((cx, cy))
            col = random.choice([(68, 232, 134), (110, 248, 168), (52, 210, 118)])
            self.deku_bolts.append([pts, 0.18, 0.18, col, width])

    def spawn_deku_wind(self, x, y, direction=1, count=4, speed=230, length=26, spread_y=26, width=2):
        d = 1 if direction >= 0 else -1
        for _ in range(count):
            wy = y + random.uniform(-spread_y, spread_y)
            wx = x + random.uniform(-8, 8)
            vx = d * speed * random.uniform(0.75, 1.25)
            vy = random.uniform(-22, 22)
            ln = length * random.uniform(0.75, 1.35)
            col = random.choice([(225, 255, 240), (165, 245, 208), (110, 235, 175)])
            self.deku_winds.append([wx, wy, vx, vy, ln, 0.24, 0.24, col, width])

    def spawn_fuga_pillar(self, x, y_bot=GROUND_Y + 4, y_top=12, life=0.65):
        getattr(self, 'fuga_pillars', []).append([float(x), float(y_top), float(y_bot), float(life), float(life)])
        self.burst(x, y_bot - 12, 26, [(255, 250, 200), (255, 150, 35), (235, 55, 15)],
                   speed=210, life=0.55, size=4, gravity=-140)
        self.rings.append([x, y_bot - 24, 0.0, 68, (255, 130, 30)])
        self.shake = max(self.shake, 1.35)
        self.flash, self.flash_color = 0.55, (255, 175, 75)

    def add_ghost(self, surf, x, y, life=0.28):
        self.ghosts.append([surf.copy(), x, y, life, life])

    def handle(self, ev, sprite_of):
        t = ev["type"]
        if t=='luffy_stardust_hit':
            big=ev['slot'] in ('sp_ult','sk_ult','ult','f_ult')
            self.luffy_stardust_hits.append([ev['x'],ev['y'],0.,.23 if ev['final'] else .095,ev['dir'],ev['slot'],ev['final'],ev['seed']])
            return
        if t == 'gojo_energy_impact':
            x,y=ev['x'],ev['y'];style=ev['style'];final=ev['final']
            colors=((170,242,255),(26,129,255),(240,255,255)) if style.startswith('blue') else ((255,49,83),(255,155,171),(255,245,236)) if style.startswith('red') else ((159,30,245),(243,79,255),(255,230,255))
            self.burst(x,y,25 if final else 6,colors,speed=240 if final else 115,life=.42 if final else .16,size=3 if final else 2,gravity=0)
            if final:
                radius=112 if style in ('fusion','blue_max','purple') else 60
                self.rings.append([x,y,0.,radius,colors[0]])
                self.rings.append([x,y,0.,radius*.65,colors[2]])
                if style in ('blue_max','fusion'):
                    self.burst(x,GROUND_Y-4,21,[(74,62,56),(126,108,90),(164,144,123)],speed=220,life=.60,size=5,gravity=320)
                self.shake=max(self.shake,.78 if radius>100 else .36)
            return
        if t == 'nez_cinema':
            self.nez_cinema=self.nez_cinema_max=ev['life']
            return
        if t == 'zen_cinema':
            self.zen_cinema=self.zen_cinema_max=ev['life']
            self.zen_cinema_dark=ev.get('dark',False)
            return
        if t == 'zen_dash':
            _sty = str(ev['style'])
            life=.25 if _sty in ('dragon','kai_dragon') else (.20 if _sty.startswith('ino_') else .16)
            self.zen_dashes.append([ev['x0'],ev['x1'],ev['y'],0.,life,ev['style'],ev['seed']])
            return
        if t == 'tanjiro_hit':
            x,y=ev['x'],ev['y']; heavy=ev.get('heavy',False);style=ev.get('style','cut')
            self.tanjiro_hits.append([x,y,0.,.28 if heavy else .15,ev.get('dir',1),style,heavy,ev.get('seed',0)])
            fire=style.startswith('ren_') or style in ('fire','firewheel','dragon','final','firefall','fireline','flare')
            colors=[(255,248,222),(255,178,63),(255,93,23)] if fire else [(255,251,225),(255,170,59),(105,210,255)]
            if style.startswith("kai_"):
                colors=[(8,10,20),(19,33,86),(37,60,138),(56,80,169)]
            elif style.startswith("zen_"):
                colors=[(255,255,235),(255,211,46),(82,194,255),(34,111,255)]
            elif style.startswith("ino_"):
                colors=[(255,255,255),(215,236,250),(140,186,230),(88,126,168)]
            if style.startswith("shin_"):
                colors=[(255,230,255),(216,112,255),(128,42,230)]
            self.burst(x,y,18 if heavy else 7,colors,speed=205 if heavy else 130,life=.32 if heavy else .19,size=3 if heavy else 2,gravity=30)
            if heavy:self.rings.append([x,y,0.,44,(39,62,145) if style.startswith("kai_") else (203,111,255) if style.startswith("shin_") else (255,170,61)])
            return
        if t == "neji_hit":
            self.burst(ev["x"],ev["y"],9 if ev.get("heavy") else 5,[(255,255,255),(119,226,255),(57,139,243)],speed=165,life=.18,size=2,gravity=0)
            return
        if t == "lee_super_hit":
            self.lee_hits.append([ev["x"],ev["y"],0.,.30 if ev.get("final") else .14,ev.get("dir",1),ev.get("final",False)])
            self.shake=max(self.shake,.8 if ev.get("final") else .12)
            if ev.get("final"):
                self.burst(ev["x"],ev["y"],15,[(255,226,155),(255,255,239),(219,166,112)],speed=145,life=.34,size=3)
            return
        if ev.get("chibaku_stone", False):
            self.shake = max(self.shake, 0.6 if ev.get("chibaku_final") else 0.12)
            if ev.get("chibaku_final"):
                self.burst(ev["x"], ev["y"], 40, [(63,57,49),(105,96,84),(160,148,130)], speed=210, life=.58, size=5, gravity=320)
            return
        if t == "adam_hit_impact":
            self.spawn_adam_hit_impact(ev["x"], ev["y"], ev.get("dir", 1), ev.get("heavy", False), ev.get("slot", ""), ev.get("final", True))
        elif t == "sage_frog_wave":
            wx_s, wy_s = ev["x"], ev["y"]
            dir_w = ev.get("dir", 1)
            is_v = bool(ev.get("vertical", False))
            self.rings.append([wx_s, wy_s, 0.0, 44, (255, 212, 58)])
            for k_w in range(10):
                ang_w = (-math.pi * 0.5 + random.uniform(-0.4, 0.4)) if is_v else (random.uniform(-0.55, 0.55) + (0.0 if dir_w >= 0 else math.pi))
                spd_w = random.uniform(110, 260)
                self.parts.append([wx_s, wy_s, math.cos(ang_w) * spd_w, math.sin(ang_w) * spd_w,
                                   0.26, 0.26, (255, 224, 88), 4, 0])
        elif t == "sage_gamakichi":
            gx_m, gy_m, gdir_m = ev["x"], ev["y"], ev.get("dir", 1)
            self.gamakichi_summons.append([gx_m, gy_m, gdir_m, 0.55, 0.55])
            self.shake = max(self.shake, 0.85)
            self.rings.append([gx_m, gy_m - 24.0, 0.0, 56, (245, 248, 255)])
            for _ in range(18):
                ang_gm = random.uniform(0, math.tau)
                spd_gm = random.uniform(65, 190)
                col_gm = random.choice([(245, 248, 255), (255, 214, 72), (212, 186, 142)])
                self.parts.append([gx_m, gy_m - 22.0, math.cos(ang_gm) * spd_gm, math.sin(ang_gm) * spd_gm - 30.0,
                                   0.42, 0.42, col_gm, random.randint(4, 7), 0])
        elif t == "sage_double_odama":
            dx_o, dy_o, ddir_o = ev["x"], ev["y"], ev.get("dir", 1)
            self.shake = max(self.shake, 1.15)
            self.sage_clones.append([dx_o - 28.0, dy_o + 42.0, ddir_o, "ult", 0.48, 0.48])
            self.sage_clones.append([dx_o + 34.0, dy_o + 42.0, ddir_o, "f_ult", 0.48, 0.48])
            for off_o in (-28.0, 34.0):
                px_o = dx_o + off_o
                self.rings.append([px_o, dy_o, 0.0, 48, (115, 218, 255)])
                self.rings.append([px_o, dy_o, 0.0, 36, (255, 214, 68)])
                for _ in range(12):
                    ang_o = random.uniform(0, math.tau)
                    spd_o = random.uniform(70, 210)
                    self.parts.append([px_o, dy_o, math.cos(ang_o) * spd_o, math.sin(ang_o) * spd_o,
                                       0.38, 0.38, random.choice([(120, 224, 255), (255, 216, 75), (245, 248, 255)]), 5, 0])
        elif t == "sage_clone_burst":
            cx_s, cy_s, dir_s = ev["x"], ev["y"], ev.get("dir", 1)
            cnt_s = int(ev.get("count", 1))
            offs_s = (-34.0, 38.0) if cnt_s >= 2 else (dir_s * 34.0,)
            sage_anim_pool = ("lp", "lk", "f_lp", "f_lk", "hv", "cr_lk", "cr_hv", "air_lk")
            for idx_sc, ox_s in enumerate(offs_s):
                px_s = cx_s + ox_s
                c_dir_s = -dir_s if (cnt_s >= 2 and idx_sc == 0) else dir_s
                c_pose_s = sage_anim_pool[(idx_sc + random.randint(0, len(sage_anim_pool) - 1)) % len(sage_anim_pool)]
                self.rings.append([px_s, cy_s, 0.0, 34, (255, 222, 92)])
                self.sage_clones.append([px_s, cy_s + 38.0, c_dir_s, c_pose_s, 0.44, 0.44])
                for _ in range(10):
                    ang_s = random.uniform(0, math.tau)
                    spd_s = random.uniform(45, 135)
                    self.parts.append([px_s, cy_s, math.cos(ang_s) * spd_s, math.sin(ang_s) * spd_s,
                                       0.34, 0.34, random.choice([(245, 248, 255), (255, 218, 82)]), 5, 0])
        elif t == "sage_petrify_fx":
            px_p, py_p = ev["x"], ev["y"]
            self.rings.append([px_p, py_p, 0.0, 46, (176, 224, 96)])
            for _ in range(16):
                ang_p = random.uniform(0, math.tau)
                spd_p = random.uniform(55, 165)
                col_p = random.choice([(168, 216, 88), (142, 148, 158), (255, 224, 92)])
                self.parts.append([px_p, py_p, math.cos(ang_p) * spd_p, math.sin(ang_p) * spd_p,
                                   0.45, 0.45, col_p, 5, 0])
        elif t == "mk2_gold_spark":
            gx_s, gy_s = ev["x"], ev["y"]
            self.rings.append([gx_s, gy_s, 0.0, 28, (255, 216, 68)])
            for _ in range(8):
                ang_g = random.uniform(0, math.tau)
                spd_g = random.uniform(45, 145)
                self.parts.append([gx_s, gy_s, math.cos(ang_g) * spd_g, math.sin(ang_g) * spd_g,
                                   0.26, 0.26, random.choice([(255, 224, 78), (255, 246, 156)]), 4, 0])
        elif t == "mk2_golden_line":
            lx0, lx1, ly_g = ev["x0"], ev["x1"], ev["y"]
            self.mk2_arms.append([lx0, ly_g, lx1, ly_g, 6, 0.34, 0.34])
            for k_l in range(12):
                u_l = k_l / 11.0
                self.parts.append([lx0 + (lx1 - lx0) * u_l, ly_g + random.uniform(-6, 6),
                                   random.uniform(-20, 20), random.uniform(-20, 20), 0.30, 0.30, (255, 232, 95), 4, 0])
        elif t == "mk2_chakra_sub_fx":
            sx0, sy0, sx1, sy1 = ev["x0"], ev["y0"], ev["x1"], ev["y1"]
            for px_s, py_s in ((sx0, sy0), (sx1, sy1)):
                self.rings.append([px_s, py_s, 0.0, 36, (255, 214, 62)])
                for _ in range(16):
                    ang_s = random.uniform(0, math.tau)
                    spd_s = random.uniform(50, 170)
                    self.parts.append([px_s, py_s, math.cos(ang_s) * spd_s, math.sin(ang_s) * spd_s,
                                       0.34, 0.34, random.choice([(255, 224, 78), (255, 168, 36), (255, 248, 175)]), 4, 0])
        elif t == "mk2_chakra_arms":
            ax0, ay0, dir_a = ev["x"], ev["y"], ev.get("dir", 1)
            cnt_a = int(ev.get("count", 1))
            is_v = bool(ev.get("vertical", False))
            is_dive = bool(ev.get("dive", False))
            is_storm = bool(ev.get("storm", False))
            is_long = bool(ev.get("long", False))
            reach_a = 112.0 if is_long else (78.0 if cnt_a == 1 else 68.0)
            for idx_a in range(cnt_a):
                if is_v:
                    x_st, y_st = ax0 + dir_a * 44.0, GROUND_Y
                    x_en, y_en = x_st + dir_a * 12.0, GROUND_Y - 88.0
                elif is_dive:
                    x_st, y_st = ax0, ay0
                    x_en, y_en = ax0 + dir_a * 28.0, GROUND_Y
                elif is_storm:
                    ang_st = -0.8 + idx_a * 0.45
                    x_st, y_st = ax0, ay0 + (idx_a - 1.5) * 8.0
                    x_en = ax0 + dir_a * math.cos(ang_st) * 74.0
                    y_en = ay0 + math.sin(ang_st) * 58.0
                else:
                    oy_a = (idx_a - (cnt_a - 1) * 0.5) * 11.0
                    x_st, y_st = ax0 - dir_a * 8.0, ay0 + oy_a
                    x_en, y_en = ax0 + dir_a * reach_a, ay0 + oy_a * 0.6
                self.mk2_arms.append([x_st, y_st, x_en, y_en, 10 if (is_dive or is_long) else 8, 0.30, 0.30])
                for _ in range(5):
                    self.parts.append([x_en, y_en, random.uniform(-60, 60), random.uniform(-60, 60),
                                       0.26, 0.26, (255, 224, 82), 4, 0])
        elif t == "mk2_chakra_trap_fx":
            tx_p, ty_p = ev["x"], ev["y"]
            self.rings.append([tx_p, ty_p - 6.0, 0.0, 44, (255, 212, 58)])
            for off_t in (-16.0, -6.0, 6.0, 16.0):
                self.mk2_arms.append([tx_p + off_t, ty_p, tx_p + off_t * 0.4, ty_p - 34.0, 6, 0.45, 0.45])
        elif t == "mk2_kurama_head_fx":
            self.mk2_fox_heads.append([ev["x"], ev["y"], ev.get("dir", 1), 0.42, 0.42])
            self.shake = max(self.shake, 1.15)
            self.rings.append([ev["x"], ev["y"], 0.0, 64, (255, 204, 52)])
        elif t == "mk2_kurama_barrage_fx":
            bx_k, by_k, dir_k = ev["x"], ev["y"], ev.get("dir", 1)
            is_fin_k = bool(ev.get("final", False))
            for k_arm in range(4 if not is_fin_k else 6):
                side_k = -1 if (k_arm % 2 == 0) else 1
                oy_k = (k_arm - 2) * 12.0
                self.mk2_arms.append([bx_k + side_k * 64.0, by_k + oy_k, bx_k - side_k * 8.0, by_k + oy_k * 0.4,
                                      14 if is_fin_k else 10, 0.28, 0.28])
            self.rings.append([bx_k, by_k, 0.0, 68 if is_fin_k else 38, (255, 196, 48)])
            if is_fin_k:
                self.shake = max(self.shake, 1.35)
                self.flash, self.flash_color = 0.35, (255, 224, 96)
        elif t == "megumi_taijutsu_hit":
            tx_j = float(ev.get("x", 0.0))
            ty_j = float(ev.get("y", 320.0))
            is_fin = bool(ev.get("finisher", False))
            self.rings.append([tx_j, ty_j, 0.0, 56 if is_fin else 28, (255, 255, 255)])
            self.rings.append([tx_j, ty_j, 0.0, 74 if is_fin else 38, (255, 148, 36)])
            n_st = 14 if is_fin else 6
            for _s_i in range(n_st):
                a_st = random.uniform(0.0, math.tau)
                sp_st = random.uniform(75.0 if is_fin else 50.0, 260.0 if is_fin else 150.0)
                col_st = (255, 255, 255) if (_s_i % 2 == 0) else (255, 155, 38)
                self.parts.append([
                    tx_j, ty_j,
                    math.cos(a_st) * sp_st, math.sin(a_st) * sp_st,
                    0.36 if is_fin else 0.24, 0.36 if is_fin else 0.24,
                    col_st, 6 if is_fin else 4, 0,
                ])
            if is_fin:
                self.shake = max(self.shake, 0.85)
        elif t == "megumi_kick_flash":
            kx_f = float(ev.get("x", 0.0))
            ky_f = float(ev.get("y", 320.0))
            kd_f = 1 if ev.get("dir", 1) >= 0 else -1
            self.rings.append([kx_f, ky_f, 0.0, 32, (255, 145, 32)])
            self.burst(kx_f, ky_f, 8, [(255, 155, 36), (255, 235, 165)], speed=130, life=0.22, size=3, gravity=0, direction=kd_f, spread=math.pi * 0.9)
        elif t == "megumi_dark_slash_fx":
            sx_d = float(ev.get("x", 0.0))
            sy_d = float(ev.get("y", 320.0))
            sd_f = 1 if ev.get("dir", 1) >= 0 else -1
            if not hasattr(self, "megumi_dark_slashes"):
                self.megumi_dark_slashes = []
            self.megumi_dark_slashes.append({
                "x": sx_d, "y": sy_d, "dir": sd_f, "t": 0.0, "life": 0.28, "max_life": 0.28
            })
            for _p_i in range(16):
                ang_p = random.uniform(-0.85, 0.85)
                if sd_f < 0:
                    ang_p = math.pi - ang_p
                spd_p = random.uniform(65.0, 195.0)
                col_p = (188, 72, 255) if (_p_i % 2 == 0) else (128, 36, 220)
                self.parts.append([
                    sx_d + sd_f * random.uniform(12.0, 68.0),
                    sy_d + random.uniform(-24.0, 24.0),
                    math.cos(ang_p) * spd_p, math.sin(ang_p) * spd_p - 15.0,
                    0.38, 0.38, col_p, 4, 0,
                ])
        elif t == "megumi_dog_bite_flash":
            bx_d = float(ev.get("x", 0.0))
            by_d = float(ev.get("y", 320.0))
            self.rings.append([bx_d, by_d, 0.0, 38, (255, 255, 255)])
            self.burst(bx_d, by_d, 10, [(255, 255, 255), (215, 230, 255)], speed=140, life=0.24, size=3, gravity=0)
        elif t == "megumi_tongue_hit_flash":
            tx_t = float(ev.get("x", 0.0))
            ty_t = float(ev.get("y", 320.0))
            self.rings.append([tx_t, ty_t, 0.0, 24, (255, 255, 255)])
            self.burst(tx_t, ty_t, 7, [(255, 255, 255), (255, 185, 215)], speed=105, life=0.20, size=3, gravity=0)
        elif t == "megumi_nue_strike_fx":
            nx_e = float(ev.get("x", 0.0))
            ny_e = float(ev.get("y", 300.0))
            self.rings.append([nx_e, ny_e, 0.0, 52, (186, 76, 255)])
            if not hasattr(self, "nue_stun_bolts"):
                self.nue_stun_bolts = []
            for _b_i in range(6):
                ang_b = _b_i * (math.tau / 6.0) + random.uniform(-0.25, 0.25)
                pts_b = [(nx_e, ny_e)]
                cx_b, cy_b = nx_e, ny_e
                for _seg in range(4):
                    ang_b += random.uniform(-0.55, 0.55)
                    slen = random.uniform(18.0, 32.0)
                    cx_b += math.cos(ang_b) * slen
                    cy_b += math.sin(ang_b) * slen
                    pts_b.append((cx_b, cy_b))
                col_b = (178, 72, 255) if (_b_i % 2 == 0) else (88, 195, 255)
                self.nue_stun_bolts.append([pts_b, 0.24, 0.24, col_b, 3])

        elif t == "megumi_toad_frame":
            self._active_megumi_toads = ev.get("toads", [])
        elif t == "nue_stun_purple_bolt":
            bx_s = float(ev.get("x", 0.0))
            by_s = float(ev.get("y", 280.0))
            if not hasattr(self, "nue_stun_bolts"):
                self.nue_stun_bolts = []
            for _b_i in range(2):
                ang_b = random.uniform(0.0, math.tau)
                pts_b = [(bx_s, by_s)]
                cur_x, cur_y = bx_s, by_s
                for _seg in range(3):
                    step_ang = ang_b + random.uniform(-0.65, 0.65)
                    seg_len = random.uniform(12.0, 22.0)
                    cur_x += math.cos(step_ang) * seg_len
                    cur_y += math.sin(step_ang) * seg_len
                    pts_b.append((cur_x, cur_y))
                self.nue_stun_bolts.append([pts_b, 0.14, 0.14, (175, 72, 255), 3])
        elif t == "megumi_water_jet_hit":
            hx_w = float(ev.get("x", 0.0))
            hy_w = float(ev.get("y", 280.0))
            dir_w = 1 if ev.get("dir", 1) >= 0 else -1
            self.rings.append([hx_w, hy_w, 0.0, 54, (48, 162, 255)])
            self.rings.append([hx_w, hy_w, 0.0, 34, (232, 250, 255)])
            for _sp_i in range(24):
                ang_w = random.uniform(-math.pi * 0.9, math.pi * 0.9)
                if dir_w < 0:
                    ang_w = math.pi - ang_w
                spd_w = random.uniform(85.0, 240.0)
                col_w = (240, 252, 255) if (_sp_i % 2 == 0) else (42, 148, 248)
                self.parts.append([
                    hx_w + random.uniform(-8.0, 8.0),
                    hy_w + random.uniform(-8.0, 8.0),
                    math.cos(ang_w) * spd_w,
                    math.sin(ang_w) * spd_w - 35.0,
                    0.44,
                    0.44,
                    col_w,
                    random.randint(5, 8),
                    0,
                ])
        elif t == "megumi_shikigami_vfx":
            mx_e, my_e = ev.get("x", 0.0), ev.get("y", 360.0)
            tx_e, ty_e = ev.get("tx", mx_e + 60.0), ev.get("ty", my_e)
            dir_e = 1 if ev.get("dir", 1) >= 0 else -1
            sl_e = ev.get("slot", "")
            if sl_e == "lp":
                # Clarão branco + linhas de velocidade no impacto
                self.rings.append([tx_e, ty_e - 42.0, 0.0, 26, (250, 252, 255)])
                for l_i in range(6):
                    self.parts.append([tx_e - dir_e * (8 + l_i * 5), ty_e - 42.0 + (l_i - 2.5) * 4, dir_e * 210, (l_i - 2.5) * 18, 0.22, 0.22, (245, 248, 255), 3, 0])
            elif sl_e == "lk":
                # Pequena onda de ar atrás da perna na altura da cintura
                self.rings.append([mx_e - dir_e * 24.0, my_e - 28.0, 0.0, 34, (215, 232, 252)])
            elif sl_e == "hv":
                # Aura preta e azul-escura + partículas de sombra
                self.rings.append([tx_e, ty_e - 36.0, 0.0, 36, (44, 68, 148)])
                for _ in range(14):
                    a_s = random.uniform(0, math.tau)
                    sp_s = random.uniform(55, 165)
                    self.parts.append([tx_e, ty_e - 36.0, math.cos(a_s) * sp_s, math.sin(a_s) * sp_s, 0.34, 0.34, (28, 34, 62), 5, 0])
            elif sl_e in ("f_lk", "cr_lk"):
                # Sombra esticada pelo chão / faixa de sombra na rasteira
                self.rings.append([mx_e + dir_e * 26.0, my_e - 4.0, 0.0, 44, (22, 26, 46)])
                for _ in range(10):
                    self.parts.append([mx_e + random.uniform(-10, 35) * dir_e, my_e - 4.0, dir_e * random.uniform(60, 150), -random.uniform(10, 45), 0.30, 0.30, (24, 28, 52), 4, 0])
            elif sl_e == "air_lp":
                # Pequenas linhas brancas acompanhando o braço no ar
                for l_i in range(5):
                    self.parts.append([mx_e + dir_e * 18.0, my_e - 32.0 + (l_i - 2) * 4, dir_e * 180, (l_i - 2) * 12, 0.22, 0.22, (245, 248, 255), 3, 0])
            elif sl_e == "air_lk":
                # Pequena distorção azulada no ponto de impacto
                self.rings.append([tx_e, ty_e - 32.0, 0.0, 36, (92, 185, 255)])
            elif sl_e == "air_d_hv":
                # Mergulho sombrio: explosão circular ao atingir o chão
                self.rings.append([tx_e, 360.0 - 4.0, 0.0, 52, (42, 62, 132)])
                for _ in range(16):
                    a_d = random.uniform(-math.pi, 0.0)
                    sp_d = random.uniform(70, 190)
                    self.parts.append([tx_e, 360.0 - 4.0, math.cos(a_d) * sp_d, math.sin(a_d) * sp_d, 0.36, 0.36, (26, 30, 54), 5, 0])
            elif sl_e == "sp_ult":
                # Nue: Tempestade Elétrica — raios espalhados pelo chão com fade-out
                for r_i in range(6):
                    rx_b = tx_e + (r_i - 2.5) * 34.0
                    self.rings.append([rx_b, 360.0 - 4.0, 0.0, 46, (125, 218, 255)])
                    for _ in range(6):
                        self.parts.append([rx_b, 360.0 - 6.0, random.uniform(-80, 80), -random.uniform(50, 170), 0.45, 0.45, (220, 248, 255), 4, 0])
            elif sl_e in ("ult", "air_sk_ult"):
                # Elefante Máximo / Inundação: onda azulada com espuma branca, respingos e partículas azuis
                self.rings.append([tx_e, 360.0 - 6.0, 0.0, 58, (58, 165, 255)])
                for _ in range(20):
                    a_w = random.uniform(-math.pi, 0.0)
                    sp_w = random.uniform(75, 210)
                    col_w = (238, 250, 255) if random.random() < 0.45 else (56, 168, 255)
                    self.parts.append([tx_e + random.uniform(-18, 18), 360.0 - 6.0, math.cos(a_w) * sp_w, math.sin(a_w) * sp_w, 0.42, 0.42, col_w, 5, 0])
            elif sl_e == "air_sp_ult":
                # Caçada das Dez Sombras: poça de sombra ampla e explosão de partículas escuras
                self.rings.append([tx_e, 360.0 - 4.0, 0.0, 62, (24, 28, 48)])
                for _ in range(22):
                    a_t = random.uniform(0, math.tau)
                    sp_t = random.uniform(60, 200)
                    self.parts.append([tx_e, 360.0 - 18.0, math.cos(a_t) * sp_t, math.sin(a_t) * sp_t, 0.44, 0.44, (22, 24, 40), 6, 0])
            else:
                col_e = (115, 205, 255) if sl_e in ("sk", "f_sp", "air_sk") else (36, 42, 72)
                self.rings.append([mx_e, my_e - 6.0, 0.0, 40, col_e])
                self.rings.append([tx_e, ty_e - 24.0, 0.0, 34, col_e])
                for _ in range(12):
                    ang_m = random.uniform(0, math.tau)
                    spd_m = random.uniform(50, 165)
                    self.parts.append([
                        tx_e + random.uniform(-14, 14),
                        ty_e - 24.0 + random.uniform(-14, 14),
                        math.cos(ang_m) * spd_m,
                        math.sin(ang_m) * spd_m - 20.0,
                        0.36,
                        0.36,
                        col_e,
                        random.randint(4, 7),
                        0,
                    ])
        elif t == "sasuke_lion_slam_ground":
            sx_l, sy_l = ev.get("x", 0.0), ev.get("y", 360.0)
            self.rings.append([sx_l, sy_l - 6.0, 0.0, 44, (238, 224, 192)])
            for _ in range(16):
                ang_l = random.uniform(-math.pi, 0.0)
                spd_l = random.uniform(60, 195)
                self.parts.append([
                    sx_l + random.uniform(-16, 16),
                    sy_l - 4.0,
                    math.cos(ang_l) * spd_l,
                    math.sin(ang_l) * spd_l - 25.0,
                    0.38,
                    0.38,
                    (226, 206, 172),
                    random.randint(5, 8),
                    0,
                ])
        elif t == "sasuke_sharingan_afterimage":
            x0_s, x1_s, y_s = ev.get("x0", ev.get("x1", 0.0)), ev.get("x1", 0.0), ev.get("y", 260.0)
            self.rings.append([x1_s, y_s, 0.0, 38, (238, 34, 54)])
            for step_i in range(4):
                frac_s = step_i / 3.0
                px_s = x0_s + (x1_s - x0_s) * frac_s
                for _ in range(5):
                    self.parts.append([
                        px_s + random.uniform(-10, 10),
                        y_s + random.uniform(-18, 18),
                        random.uniform(-45, 45),
                        random.uniform(-35, 25),
                        0.34,
                        0.34,
                        (238, 28, 48),
                        random.randint(5, 9),
                        0,
                    ])
        elif t == "naruto_shuriken_clone_combo":
            cx_k, cy_k = ev["x"], ev["y"]
            dir_k = ev.get("dir", 1)
            self.rings.append([cx_k, cy_k - 32.0, 0.0, 42, (245, 250, 255)])
            for _ in range(18):
                ang_k = random.uniform(0, math.tau)
                spd_k = random.uniform(55, 165)
                self.parts.append([cx_k, cy_k - 32.0, math.cos(ang_k) * spd_k, math.sin(ang_k) * spd_k - 18.0,
                                   0.38, 0.38, (245, 248, 255), random.randint(5, 8), 0])
            self.naruto_kid_clones.append([cx_k - dir_k * 20.0, cy_k, dir_k, 0.48, 0.48])
        if t == "vl_revive_burst":
            rx_v, ry_v = ev["x"], ev["y"]
            self.shake = max(self.shake, 1.85)
            self.flash, self.flash_color = 0.85, (255, 245, 240)
            self.rings.append([rx_v, ry_v, 0.0, 125, (235, 36, 44)])
            self.rings.append([rx_v, ry_v, 0.0, 85, (255, 248, 242)])
            for _ in range(36):
                ang_v = random.uniform(0, math.tau)
                spd_v = random.uniform(80, 290)
                col_v = random.choice([(235, 36, 44), (255, 248, 242), (24, 18, 30), (255, 162, 48)])
                self.parts.append([rx_v, ry_v, math.cos(ang_v) * spd_v, math.sin(ang_v) * spd_v,
                                   0.55, 0.55, col_v, random.randint(4, 8), 0])
        elif t == "vl_claw_slash":
            sx_v, sy_v, dir_v = ev["x"], ev["y"], ev.get("dir", 1)
            is_hv_v = bool(ev.get("heavy", False))
            self.rings.append([sx_v, sy_v, 0.0, 52 if is_hv_v else 30, (228, 34, 42)])
            for k_sl in range(10 if is_hv_v else 6):
                ang_s = random.uniform(-0.8, 0.8) + (0.0 if dir_v >= 0 else math.pi)
                spd_s = random.uniform(60, 185)
                col_s = random.choice([(248, 250, 255), (228, 34, 42), (22, 18, 28)])
                self.parts.append([sx_v, sy_v, math.cos(ang_s) * spd_s, math.sin(ang_s) * spd_s,
                                   0.30, 0.30, col_s, 4 if col_s == (22, 18, 28) else 5, 0])
        elif t == "vl_roar_fx":
            rx_o, ry_o = ev["x"], ev["y"]
            self.shake = max(self.shake, 1.2)
            self.rings.append([rx_o, ry_o, 0.0, 115, (232, 36, 44)])
            self.rings.append([rx_o, ry_o, 0.0, 72, (26, 20, 32)])
            for _ in range(24):
                ang_r = random.uniform(0, math.tau)
                spd_r = random.uniform(110, 290)
                self.parts.append([rx_o, ry_o, math.cos(ang_r) * spd_r, math.sin(ang_r) * spd_r,
                                   0.42, 0.42, random.choice([(232, 36, 44), (26, 20, 32), (255, 245, 245)]), 5, 0])
        elif t == "vl_sonido_fx":
            x0_v, y0_v, x1_v, y1_v = ev["x0"], ev["y0"], ev["x1"], ev["y1"]
            dir_sn = ev.get("dir", 1)
            self.flash, self.flash_color = max(self.flash, 0.25), (235, 38, 46)
            self.mui_trails.append([x0_v, x1_v, y1_v, dir_sn, 0.30, 0.30])
            for k_sn in range(12):
                u_sn = k_sn / 11.0
                px_sn = x0_v + (x1_v - x0_v) * u_sn
                py_sn = y0_v + (y1_v - y0_v) * u_sn
                self.parts.append([px_sn, py_sn, random.uniform(-45, 45), random.uniform(-45, 45),
                                   0.32, 0.32, random.choice([(248, 250, 255), (232, 36, 44), (24, 18, 30)]), 4, 0])
        elif t == "vl_tail_fx":
            tx_v, ty_v, dir_t = ev["x"], ev["y"], ev.get("dir", 1)
            self.rings.append([tx_v + dir_t * 32.0, ty_v, 0.0, 56, (232, 36, 44)])
            for _ in range(12):
                ang_t = random.uniform(-1.2, 0.4) + (0.0 if dir_t >= 0 else math.pi)
                spd_t = random.uniform(80, 210)
                self.parts.append([tx_v, ty_v, math.cos(ang_t) * spd_t, math.sin(ang_t) * spd_t,
                                   0.34, 0.34, random.choice([(248, 250, 255), (232, 36, 44), (24, 18, 30)]), 4, 0])
        elif t == "vl_instinct_fx":
            ix_v, iy_v = ev["x"], ev["y"]
            self.rings.append([ix_v, iy_v, 0.0, 48, (232, 36, 44)])
            for _ in range(14):
                ang_i = random.uniform(0, math.tau)
                spd_i = random.uniform(60, 180)
                self.parts.append([ix_v, iy_v, math.cos(ang_i) * spd_i, math.sin(ang_i) * spd_i,
                                   0.34, 0.34, random.choice([(232, 36, 44), (248, 250, 255), (24, 18, 30)]), 4, 0])
        elif t == "vl_cero_barrage_fx":
            bx_v, by_v, tx_v = ev["x"], ev["y"], ev["tx"]
            self.shake = max(self.shake, 1.45)
            self.flash, self.flash_color = 0.55, (255, 242, 240)
            for idx_b in range(5):
                oy_b = (idx_b - 2) * 14.0
                self.rings.append([bx_v, by_v + oy_b, 0.0, 36 if idx_b < 4 else 88, (235, 34, 42)])
                self.mui_trails.append([bx_v, tx_v, by_v + oy_b, ev.get("dir", 1), 0.36, 0.36])
            for _ in range(28):
                ang_b = random.uniform(0, math.tau)
                spd_b = random.uniform(80, 280)
                self.parts.append([tx_v, by_v, math.cos(ang_b) * spd_b, math.sin(ang_b) * spd_b,
                                   0.45, 0.45, random.choice([(235, 34, 42), (24, 18, 30), (255, 250, 248)]), 6, 0])
        if t == "uryu_hirenkyaku_fx":
            x0_u, y0_u, x1_u, y1_u = ev["x0"], ev["y0"], ev["x1"], ev["y1"]
            self.mui_trails.append([x0_u, x1_u, y1_u, ev.get("dir", 1), 0.28, 0.28])
            for k_u in range(10):
                u_f = k_u / 9.0
                self.parts.append([x0_u + (x1_u - x0_u) * u_f, y0_u + (y1_u - y0_u) * u_f,
                                   random.uniform(-35, 35), random.uniform(-35, 35), 0.28, 0.28, (110, 224, 255), 4, 0])
        elif t == "uryu_blut_fx":
            self.rings.append([ev["x"], ev["y"], 0.0, 48, (88, 214, 255)])
        elif t == "uryu_vollstandig_fx":
            self.shake = max(self.shake, 1.35)
            self.flash, self.flash_color = 0.55, (185, 240, 255)
            self.rings.append([ev["x"], ev["y"], 0.0, 96, (88, 214, 255)])
            for _ in range(24):
                ang_u = random.uniform(0, math.tau)
                spd_u = random.uniform(80, 250)
                self.parts.append([ev["x"], ev["y"], math.cos(ang_u) * spd_u, math.sin(ang_u) * spd_u,
                                   0.42, 0.42, random.choice([(88, 214, 255), (235, 252, 255)]), 5, 0])
        elif t == "uryu_antithesis_fx":
            self.shake = max(self.shake, 1.25)
            self.flash, self.flash_color = 0.50, (210, 244, 255)
            for ax_p, ay_p in ((ev["x0"], ev["y0"]), (ev["x1"], ev["y1"])):
                self.rings.append([ax_p, ay_p, 0.0, 62, (110, 224, 255)])
                for _ in range(14):
                    ang_a = random.uniform(0, math.tau)
                    spd_a = random.uniform(60, 200)
                    self.parts.append([ax_p, ay_p, math.cos(ang_a) * spd_a, math.sin(ang_a) * spd_a,
                                       0.36, 0.36, (165, 236, 255), 4, 0])
        if t == "bm_vfx":
            sl_v = ev.get("slot", "")
            bx_v, by_v = ev["x"], ev["y"]
            tx_v, ty_v = ev.get("tx", bx_v + ev.get("dir", 1) * 90.0), ev.get("ty", by_v)
            gy_v = ev.get("ground_y", GROUND_Y)
            dir_v = ev.get("dir", 1)
            is_fin_v = bool(ev.get("final", False))

            if sl_v == "lp":
                # Soco de Haki (J): rastro fino branco + estrela branca + partículas de Haki vermelho
                self.bm_arms.append([bx_v, by_v, tx_v, ty_v, (26, 20, 32), (225, 36, 56), 7, 0.22, 0.22])
                self.parts.append([tx_v, ty_v, 0.0, 0.0, 0.22, 0.22, (255, 252, 250), 7, 0])
                for _ in range(7):
                    self.parts.append([tx_v, ty_v, random.uniform(-120, 120), random.uniform(-120, 120),
                                       0.26, 0.26, (225, 36, 56), 4, 0])
            elif sl_v == "lk":
                # Chute Elástico (K): arco branco curvo + círculo de vento branco rápido
                self.rings.append([tx_v, ty_v, 0.0, 36, (248, 252, 255)])
                for k_c in range(6):
                    a_c = -0.6 + k_c * 0.25
                    self.parts.append([bx_v + dir_v * 28.0, by_v + math.sin(a_c) * 18.0,
                                       dir_v * 180.0, math.sin(a_c) * 120.0, 0.22, 0.22, (248, 252, 255), 4, 0])
            elif sl_v == "hv":
                # Kong Gun (U): rastro vermelho-escuro e preto + explosão branca grande + onda circular de pressão
                self.bm_arms.append([bx_v, by_v, tx_v, ty_v, (24, 18, 28), (185, 24, 38), 12, 0.28, 0.28])
                self.shake = max(self.shake, 0.75)
                self.rings.append([tx_v, ty_v, 0.0, 62, (250, 252, 255)])
                for _ in range(14):
                    ang_k = random.uniform(0, math.tau)
                    spd_k = random.uniform(60, 210)
                    self.parts.append([tx_v, ty_v, math.cos(ang_k) * spd_k, math.sin(ang_k) * spd_k,
                                       0.34, 0.34, random.choice([(250, 252, 255), (225, 36, 56), (24, 18, 28)]), 5, 0])
            elif sl_v in ("sp", "f_sp", "cr_sp", "air_sp", "sk_ult"):
                # Kong Organ / variações: punhos gigantes pretos e vermelhos + flashes brancos
                cnt_o = 5 if sl_v == "sk_ult" else 3
                for idx_o in range(cnt_o):
                    oy_o = (idx_o - cnt_o * 0.5) * 14.0
                    ox_o = random.uniform(-16.0, 24.0)
                    self.bm_arms.append([bx_v, by_v + oy_o, tx_v + ox_o, ty_v + oy_o * 0.6,
                                          (24, 18, 28), (225, 36, 56), 11 if sl_v == "sk_ult" else 9, 0.24, 0.24])
                self.flash, self.flash_color = max(self.flash, 0.28 if is_fin_v else 0.12), (252, 252, 255)
                self.rings.append([tx_v, ty_v, 0.0, 74 if is_fin_v else 34, (130, 224, 255) if sl_v == "sk_ult" else (252, 252, 255)])
                for _ in range(18 if is_fin_v else 7):
                    ang_o = random.uniform(0, math.tau)
                    spd_o = random.uniform(70, 240)
                    self.parts.append([tx_v, ty_v, math.cos(ang_o) * spd_o, math.sin(ang_o) * spd_o,
                                       0.32, 0.32, random.choice([(252, 252, 255), (225, 36, 56), (130, 224, 255)]), 5, 0])
            elif sl_v in ("sk", "f_sk", "air_sk", "air_sk_ult"):
                # Vai reto -> sobe -> desce -> vai reto até o inimigo
                dx_p = tx_v - bx_v
                dy_p = ty_v - by_v
                u1 = (bx_v + dx_p * 0.25, by_v + dy_p * 0.25)
                u2 = (bx_v + dx_p * 0.45, by_v + dy_p * 0.45 - 30.0)
                u3 = (bx_v + dx_p * 0.72, by_v + dy_p * 0.72 + 30.0)
                u4 = (bx_v + dx_p * 0.86, ty_v)
                w_py = 12 if sl_v == "air_sk_ult" else 9
                chain_p = [(bx_v, by_v), u1, u2, u3, u4, (tx_v, ty_v)]
                for idx_p in range(len(chain_p) - 1):
                    self.bm_arms.append([chain_p[idx_p][0], chain_p[idx_p][1], chain_p[idx_p + 1][0], chain_p[idx_p + 1][1],
                                          (22, 18, 28), (228, 32, 54), w_py, 0.28, 0.28])
                self.parts.append([u2[0], u2[1], 0.0, 0.0, 0.26, 0.26, (252, 252, 255), 6, 0])
                self.parts.append([u3[0], u3[1], 0.0, 0.0, 0.26, 0.26, (252, 252, 255), 6, 0])
                if is_fin_v:
                    self.rings.append([tx_v, ty_v, 0.0, 58, (235, 38, 56)])
            elif sl_v == "ult":
                # King Kong Gun (L): punhos gigantes pretos/vermelhos + onda de vento branca + explosão circular
                self.bm_arms.append([bx_v, by_v - 8.0, tx_v, ty_v, (20, 16, 26), (235, 36, 56), 16, 0.36, 0.36])
                self.shake = max(self.shake, 1.35)
                self.flash, self.flash_color = 0.55, (252, 252, 255)
                self.rings.append([tx_v, ty_v, 0.0, 96, (252, 252, 255)])
                self.rings.append([tx_v, ty_v, 0.0, 64, (235, 36, 56)])
                for _ in range(26):
                    ang_u = random.uniform(0, math.tau)
                    spd_u = random.uniform(80, 270)
                    self.parts.append([tx_v, ty_v, math.cos(ang_u) * spd_u, math.sin(ang_u) * spd_u,
                                       0.42, 0.42, random.choice([(252, 252, 255), (235, 36, 56), (24, 18, 28)]), 6, 0])
            elif sl_v == "f_ult":
                # Culverin: Ricochete (D + L): mudanças de direção + arcos brancos de vento + explosão final
                b_x = bx_v + dir_v * (45.0 if not is_fin_v else 85.0)
                b_y = by_v + (-28.0 if not is_fin_v else 0.0)
                self.bm_arms.append([bx_v, by_v, b_x, b_y, (24, 18, 28), (225, 36, 56), 12, 0.28, 0.28])
                self.rings.append([b_x, b_y, 0.0, 42 if not is_fin_v else 82, (252, 252, 255)])
                if is_fin_v:
                    self.shake = max(self.shake, 1.2)
                    self.rings.append([tx_v, ty_v, 0.0, 74, (225, 36, 56)])
            elif sl_v == "sp_ult":
                # King Kong Gun: Ultimate (I + L) sem projétil azul — impacto direto colossal de Haki preto/vermelho + clarão branco
                self.bm_arms.append([bx_v, by_v, tx_v, ty_v, (20, 16, 26), (240, 42, 62), 24, 0.45, 0.45])
                self.shake = max(self.shake, 1.75)
                self.flash, self.flash_color = 0.85, (255, 255, 255)
                for r_sp in (58, 102, 152):
                    self.rings.append([tx_v, ty_v, 0.0, r_sp, (235, 36, 56) if r_sp == 102 else (252, 252, 255)])
                for _ in range(34):
                    ang_sp = random.uniform(0, math.tau)
                    spd_sp = random.uniform(90, 310)
                    self.parts.append([tx_v, ty_v, math.cos(ang_sp) * spd_sp, math.sin(ang_sp) * spd_sp,
                                       0.48, 0.48, random.choice([(252, 252, 255), (235, 36, 56), (22, 18, 28)]), 6, 0])
            elif sl_v == "air_sp_ult":
                # Kong Gun: Impacto Celestial (Ar + I + L): arcos brancos e azuis + explosão circular gigantesca no solo
                self.shake = max(self.shake, 1.65)
                self.flash, self.flash_color = 0.70, (235, 248, 255)
                for r_ci in (62, 112, 162):
                    self.rings.append([bx_v, gy_v - 12.0, 0.0, r_ci, (88, 212, 255) if r_ci == 112 else (248, 252, 255)])
                for _ in range(28):
                    ang_ci = random.uniform(0, math.tau)
                    spd_ci = random.uniform(85, 290)
                    self.parts.append([bx_v, gy_v - 12.0, math.cos(ang_ci) * spd_ci, math.sin(ang_ci) * spd_ci,
                                       0.45, 0.45, random.choice([(88, 212, 255), (248, 252, 255), (24, 18, 28)]), 6, 0])
            else:
                # Demais golpes do Boundman (D+J, D+K, D+U, S+J, S+K, S+U, S+O, S+L, Ar+J, Ar+K, Ar+U, Ar+↓+U, J+K)
                self.bm_arms.append([bx_v, by_v, tx_v, ty_v, (24, 18, 28), (225, 36, 56), 10, 0.28, 0.28])
                self.rings.append([bx_v + dir_v * 32.0, ty_v if sl_v == "cr_sk" else by_v, 0.0, 44, (250, 252, 255)])
                for _ in range(10):
                    ang_g = random.uniform(0, math.tau)
                    spd_g = random.uniform(55, 195)
                    col_g = (110, 216, 255) if sl_v == "cr_sk" else random.choice([(250, 252, 255), (225, 36, 56)])
                    self.parts.append([bx_v + dir_v * 32.0, ty_v, math.cos(ang_g) * spd_g, math.sin(ang_g) * spd_g,
                                       0.30, 0.30, col_g, 4, 0])
        if t == "sn_vfx":
            sl_sv = ev.get("slot", "")
            bx_sv, by_sv = ev["x"], ev["y"]
            tx_sv, ty_sv = ev.get("tx", bx_sv + ev.get("dir", 1) * 90.0), ev.get("ty", by_sv)
            dir_sv = ev.get("dir", 1)
            is_fin_sv = bool(ev.get("final", False))
            self.rings.append([tx_sv, ty_sv, 0.0, 72 if sl_sv in ("ult", "f_ult", "cr_ult", "air_ult", "sk_ult", "air_sk_ult", "air_sp_ult") else 36, (252, 252, 255)])
            for _ in range(12 if is_fin_sv else 6):
                ang_sv = random.uniform(0, math.tau)
                spd_sv = random.uniform(60, 220)
                self.parts.append([tx_sv, ty_sv, math.cos(ang_sv) * spd_sv, math.sin(ang_sv) * spd_sv,
                                   0.30, 0.30, random.choice([(252, 252, 255), (228, 32, 54)]), 4, 0])
        elif t == "naruto_kid_clone_burst":
            cx_n, cy_n = ev["x"], ev["y"]
            dir_n = ev.get("dir", 1)
            cnt_n = int(ev.get("count", 3))
            offs = (dir_n * 34.0,) if cnt_n == 1 else (-36.0, 28.0, 56.0)
            for idx_c, off_n in enumerate(offs):
                px_n = cx_n + off_n
                c_dir = -dir_n if (cnt_n > 1 and idx_c == 0) else dir_n
                self.rings.append([px_n, cy_n - 30.0, 0.0, 28, (240, 246, 255)])
                self.naruto_kid_clones.append([px_n, cy_n, c_dir, 0.44, 0.44])
                for _ in range(10):
                    ang_n = random.uniform(0, math.tau)
                    spd_n = random.uniform(45, 130)
                    self.parts.append([px_n, cy_n - 30.0, math.cos(ang_n) * spd_n, math.sin(ang_n) * spd_n,
                                       0.34, 0.34, (245, 248, 254), random.randint(4, 6), 0])
        elif t == "naruto_clone_burst":
            cx_n, cy_n = ev["x"], ev["y"]
            dir_n = ev.get("dir", 1)
            cnt_n = int(ev.get("count", 3))
            offs = (dir_n * 34.0,) if cnt_n == 1 else (-36.0, 28.0, 56.0)
            clone_moves = ("lp", "lk", "f_lp", "f_lk", "hv", "cr_lk")
            for idx_c, off_n in enumerate(offs):
                px_n = cx_n + off_n
                c_dir = -dir_n if (cnt_n > 1 and idx_c == 0) else dir_n
                c_pose = clone_moves[(idx_c + random.randint(0, len(clone_moves) - 1)) % len(clone_moves)]
                self.rings.append([px_n, cy_n, 0.0, 30, (240, 246, 255)])
                self.naruto_clones.append([px_n, cy_n + 38.0, c_dir, c_pose, 0.42, 0.42])
                for _ in range(10):
                    ang_n = random.uniform(0, math.tau)
                    spd_n = random.uniform(45, 130)
                    self.parts.append([px_n, cy_n, math.cos(ang_n) * spd_n, math.sin(ang_n) * spd_n,
                                       0.34, 0.34, (245, 248, 254), random.randint(4, 6), 0])
        elif t == "naruto_kawarimi_log":
            lx0, ly0 = ev["x0"], ev["y0"]
            lx1, ly1 = ev["x1"], ev["y1"]
            dir_k = ev.get("dir", 1)
            if ev.get("sage"):
                self.flash, self.flash_color = 0.25, (255, 224, 92)
                self.rings.append([lx1, ly1 - 38.0, 0.0, 38, (255, 214, 68)])
            self.kawarimi_logs.append([lx0, ly0, 0.65, 0.65])
            self.rings.append([lx0, ly0 - 28.0, 0.0, 46, (245, 250, 255)])
            for _ in range(18):
                ang_k = random.uniform(0, math.tau)
                spd_k = random.uniform(60, 175)
                self.parts.append([lx0, ly0 - 28.0, math.cos(ang_k) * spd_k, math.sin(ang_k) * spd_k - 25.0,
                                   0.42, 0.42, (245, 248, 254), random.randint(5, 8), 0])
            self.mui_trails.append([lx0, lx1, ly1 - 38.0, dir_k, 0.28, 0.28])
            for k_b in range(8):
                u_b = k_b / 7.0
                self.parts.append([lx0 + (lx1 - lx0) * u_b, ly1 - 38.0, random.uniform(-25, 25), random.uniform(-25, 25),
                                   0.25, 0.25, (95, 198, 255), 4, 0])
        elif t == "naruto_taju_swarm":
            tx_t, ty_t = ev["x"], ev["y"]
            is_fin = bool(ev.get("final", False))
            taju_slots = ("lp", "lk", "f_lp", "f_lk", "hv", "cr_lk")
            for k_nc in range(0 if ev.get("adult") else 4):
                off_x_nc = random.choice((-46.0, -28.0, 28.0, 46.0))
                dir_nc = 1 if off_x_nc < 0 else -1
                sl_nc = taju_slots[(k_nc + random.randint(0, 5)) % len(taju_slots)]
                self.naruto_clones.append([tx_t + off_x_nc, ty_t + 38.0, dir_nc, sl_nc, 0.30, 0.30])
            for _ in range(14 if not is_fin else 36):
                ox_s = random.uniform(-110.0, 110.0)
                oy_s = random.uniform(-55.0, 35.0)
                sx_s = tx_t + ox_s
                sy_s = ty_t + oy_s
                col_s = random.choice([(245, 248, 255), (225, 236, 250), (110, 205, 255)])
                self.parts.append([sx_s, sy_s, -ox_s * 1.6, -oy_s * 1.4,
                                   0.36 if not is_fin else 0.55, 0.36 if not is_fin else 0.55, col_s, random.randint(4, 7), 0])
            for ang_c in (-0.5, 0.0, 0.5):
                self.parts.append([tx_t - math.cos(ang_c) * 48.0, ty_t - math.sin(ang_c) * 32.0,
                                   math.cos(ang_c) * 320.0, math.sin(ang_c) * 220.0, 0.24, 0.24, (110, 210, 255), 5, 0])
            if is_fin:
                self.shake = max(self.shake, 1.15)
                for r_f in (55, 95, 145):
                    self.rings.append([tx_t, ty_t, 0.0, r_f, (242, 248, 255)])
        if t == "cmoon_gravity_wave":
            gx_c, gy_c = ev["x"], ev["y"]
            self.shake = max(self.shake, 0.85)
            for r_g, col_g in ((42, (118, 226, 138)), (82, (175, 245, 195))):
                self.rings.append([gx_c, gy_c, 0.0, r_g, col_g])
            for _ in range(14):
                ang_g = random.uniform(0, math.tau)
                spd_g = random.uniform(80, 240)
                self.parts.append([gx_c, gy_c, math.cos(ang_g) * spd_g, math.sin(ang_g) * spd_g,
                                   0.35, 0.35, (128, 232, 152), 4, 0])
        elif t == "mih_blue_trail":
            x0_b, y0_b = ev["x0"], ev["y0"]
            x1_b, y1_b = ev["x1"], ev["y1"]
            dir_b = ev.get("dir", 1)
            self.mui_trails.append([x0_b, x1_b, y0_b, dir_b, 0.32, 0.32])
            for k_b in range(10):
                u_b = k_b / 9.0
                px_b = x0_b + (x1_b - x0_b) * u_b
                py_b = y0_b + (y1_b - y0_b) * u_b
                self.parts.append([px_b, py_b, random.uniform(-40, 40), random.uniform(-40, 40),
                                   0.26, 0.26, (95, 195, 255) if k_b % 2 == 0 else (185, 238, 255), 4, 0])
        elif t == "mih_evolution_flash":
            ex_m, ey_m = ev["x"], ev["y"]
            self.shake = max(self.shake, 1.45)
            self.flash, self.flash_color = 1.0, (255, 255, 255)
            self.mih_white_fade = 2.0
            for r_m, col_m in ((70, (245, 250, 255)), (130, (235, 165, 245)), (195, (145, 215, 255))):
                self.rings.append([ex_m, ey_m, 0.0, r_m, col_m])
            for _ in range(34):
                ang_m = random.uniform(0, math.tau)
                spd_m = random.uniform(120, 440)
                self.parts.append([ex_m, ey_m, math.cos(ang_m) * spd_m, math.sin(ang_m) * spd_m,
                                   0.55, 0.55, random.choice([(250, 252, 255), (235, 175, 245), (175, 225, 255)]), random.randint(4, 7), 0])
        elif t == "mih_time_accel_fx":
            ax_m, ay_m = ev["x"], ev["y"]
            for r_t in (48, 96):
                self.rings.append([ax_m, ay_m, 0.0, r_t, (225, 238, 255)])
            for _ in range(18):
                ang_t = random.uniform(0, math.tau)
                spd_t = random.uniform(110, 320)
                self.parts.append([ax_m, ay_m, math.cos(ang_t) * spd_t, math.sin(ang_t) * spd_t,
                                   0.38, 0.38, (235, 244, 255), 4, 0])
        elif t == "pucci_illusion_clone":
            self.aizen_illusion_clones.append([ev.get("x", 0.0), ev.get("y", GROUND_Y), ev.get("dir", 1), 1.35, 1.35])
            for _ in range(10):
                ang_pi = random.uniform(0, math.tau)
                spd_pi = random.uniform(60, 180)
                self.parts.append([ev.get("x", 0.0), ev.get("y", GROUND_Y) - 42,
                                   math.cos(ang_pi) * spd_pi, math.sin(ang_pi) * spd_pi,
                                   0.35, 0.35, (215, 185, 255), 4, 0])
        elif t == "pucci_disc_extract":
            dx_e, dy_e = ev["x"], ev["y"]
            ax_e, ay_e = ev.get("ax", dx_e), ev.get("ay", dy_e)
            dk_e = ev.get("disc_kind", "memory")
            ring_col = (110, 238, 255) if dk_e == "memory" else (255, 212, 62)
            core_col = (245, 252, 255) if dk_e == "memory" else (215, 125, 255)
            self.shake = max(self.shake, 1.25 if dk_e == "memory" else 1.85)
            self.flash, self.flash_color = (0.40 if dk_e == "memory" else 0.65), ring_col
            for r_d in (45, 85, 130, 175):
                self.rings.append([dx_e, dy_e, 0.0, r_d, ring_col])
            for tr_i in range(16):
                u_tr = tr_i / 15.0
                px_tr = dx_e + (ax_e - dx_e) * u_tr
                py_tr = dy_e + (ay_e - dy_e) * u_tr - math.sin(u_tr * math.pi) * 18.0
                self.parts.append([px_tr, py_tr, (ax_e - dx_e) * 0.6, (ay_e - dy_e) * 0.6,
                                   0.55, 0.55, ring_col if tr_i % 2 == 0 else core_col, 6, 0])
            for ring_i in range(28):
                ang_d = (ring_i / 28.0) * math.tau
                spd_d = random.uniform(95, 320)
                self.parts.append([dx_e + math.cos(ang_d) * 18.0, dy_e + math.sin(ang_d) * 18.0,
                                   math.cos(ang_d) * spd_d, math.sin(ang_d) * spd_d,
                                   0.65, 0.65, ring_col if ring_i % 2 == 0 else core_col, random.randint(5, 8), 0])
        elif t == "polnareff_armor_shed":
            sx_a, sy_a = ev["x"], ev["y"]
            self.shake = max(self.shake, 1.1)
            self.flash, self.flash_color = 0.35, (215, 242, 255)
            for r_a, col_a in ((65, (245, 252, 255)), (115, (145, 215, 255))):
                self.rings.append([sx_a, sy_a, 0.0, r_a, col_a])
            # Placas metálicas da armadura do Silver Chariot sendo lançadas para fora
            for p_i in range(18):
                ang_p = (p_i / 18.0) * math.tau + random.uniform(-0.15, 0.15)
                spd_p = random.uniform(180, 420)
                col_pl = random.choice([(215, 225, 238), (165, 180, 200), (245, 252, 255)])
                self.parts.append([sx_a, sy_a, math.cos(ang_p) * spd_p, math.sin(ang_p) * spd_p - 60,
                                   0.55, 0.55, col_pl, random.randint(5, 8), 0])
        elif t == "polnareff_speed_slash":
            x0_s, y0_s = ev["x0"], ev["y0"]
            x1_s, y1_s = ev["x1"], ev["y1"]
            tx_s, ty_s = ev["tx"], ev["ty"]
            st_s = ev.get("step", 0)
            # Rastro de velocidade entre a posição anterior e o novo ângulo de ataque
            for tr_k in range(10):
                u_t = tr_k / 9.0
                px_t = x0_s + (x1_s - x0_s) * u_t
                py_t = y0_s + (y1_s - y0_s) * u_t
                self.parts.append([px_t, py_t, random.uniform(-30, 30), random.uniform(-30, 30),
                                   0.22, 0.22, (165, 225, 255), 4, 0])
            # Cortes em múltiplos ângulos cruzando o adversário
            ang_sl = (-0.65 + (st_s % 5) * 0.34)
            dx_sl = math.cos(ang_sl) * 54.0
            dy_sl = math.sin(ang_sl) * 42.0
            for sl_k in range(12):
                u_s = (sl_k / 11.0) * 2.0 - 1.0
                cx_sl = tx_s + dx_sl * u_s
                cy_sl = ty_s + dy_sl * u_s
                col_sl = (255, 255, 255) if sl_k % 2 == 0 else (130, 210, 255)
                self.parts.append([cx_sl, cy_sl, dx_sl * 1.4, dy_sl * 1.4, 0.20, 0.20, col_sl, 4, 0])
            self.rings.append([tx_s, ty_s, 0.0, 48, (185, 232, 255)])
        if t == "hit":
            kind = ev["strength"]
            is_deku = bool(ev.get("deku_ofa_hit", False))
            self.sparks.append([ev["x"], ev["y"], 0.0, kind, random.uniform(0, 3), False])
            if ev.get("orange_piccolo_dust"):
                self.burst(ev["x"], ev["y"], 14, [(255, 224, 65), (255, 192, 32), (255, 250, 185)],
                           speed=135, life=0.45, size=4, gravity=-35, direction=ev.get("dir", 1), spread=math.pi * 1.4)
                self.rings.append([ev["x"], ev["y"], 0.0, 28, (255, 220, 65)])
            c0, c1, _, n = SPARK.get(kind, SPARK["medium"])
            if is_deku:
                self.burst(ev["x"], ev["y"], n + 2, [(68, 232, 134), (185, 255, 215), (240, 255, 248)],
                           speed=105 + n * 7, life=0.34, direction=ev["dir"], spread=math.pi * 1.15)
                b_cnt = 2 if kind in ("light", "medium") else (3 if kind == "heavy" else 5)
                b_reach = 26 if kind in ("light", "medium") else (38 if kind == "heavy" else 54)
                self.spawn_deku_lightning(ev["x"], ev["y"], count=b_cnt, reach=b_reach,
                                          spread=math.pi * 1.35, direction=ev["dir"],
                                          width=2 if kind != "ultimate" else 3)
                w_cnt = 4 if kind in ("light", "medium") else (7 if kind == "heavy" else 11)
                w_len = 24 if kind in ("light", "medium") else (38 if kind == "heavy" else 56)
                self.spawn_deku_wind(ev["x"], ev["y"], direction=ev["dir"], count=w_cnt,
                                     speed=250 if kind in ("light", "medium") else 340,
                                     length=w_len, spread_y=22 if kind in ("light", "medium") else 36,
                                     width=3 if kind == "ultimate" else 2)
                self.rings.append([ev["x"], ev["y"], 0.0, 22 if kind in ("light", "medium") else (36 if kind == "heavy" else 56), (95, 242, 165)])
            else:
                self.burst(ev["x"], ev["y"], n, [c0, c1], speed=90 + n * 8, life=0.35,
                           direction=ev["dir"], spread=math.pi * 1.1)
                if kind in ("heavy", "ultimate"):
                    self.rings.append([ev["x"], ev["y"], 0.0, 26 if kind == "heavy" else 44, c1])
            is_hk = bool(ev.get("deku_hitkill", False))
            self.shake = max(self.shake, ev.get("shake", 0.0) + (2.2 if is_hk else (0.15 if kind != "light" else 0.0)))
            if is_hk:
                self.rings.append([ev["x"], ev["y"], 0.0, 82, (95, 242, 165)])
            if ev.get("sukuna_fuga_explode"):
                px_hit = ev.get("sukuna_fuga_pillar_x", ev["x"])
                self.spawn_fuga_pillar(px_hit, y_bot=GROUND_Y + 6, y_top=4, life=1.15)
                self.spawn_fuga_pillar(px_hit - 34, y_bot=GROUND_Y + 6, y_top=14, life=0.95)
                self.spawn_fuga_pillar(px_hit + 34, y_bot=GROUND_Y + 6, y_top=14, life=0.95)
            if ev.get("polnareff_thousand_thrusts"):
                hx_p, hy_p = ev["x"], ev["y"]
                for _ in range(14):
                    ang_t = random.uniform(-0.65, 0.65)
                    spd_t = random.uniform(220, 520)
                    col_t = random.choice([(245, 250, 255), (185, 225, 255), (130, 195, 255)])
                    self.parts.append([hx_p + random.uniform(-24, 24), hy_p + random.uniform(-26, 26),
                                       ev.get("dir", 1) * math.cos(ang_t) * spd_t, math.sin(ang_t) * spd_t,
                                       0.28, 0.28, col_t, random.randint(3, 5), 0])
                self.rings.append([hx_p, hy_p, 0.0, 62, (215, 240, 255)])
            if ev.get("polnareff_celestial_boom"):
                hx_c, hy_c = ev["x"], ev["y"]
                self.shake = max(self.shake, 1.45)
                self.flash, self.flash_color = 0.45, (210, 240, 255)
                for r_c, col_c in ((85, (245, 252, 255)), (135, (140, 210, 255)), (185, (85, 165, 255))):
                    self.rings.append([hx_c, hy_c, 0.0, r_c, col_c])
                for _ in range(32):
                    ang_c = random.uniform(0, math.tau)
                    spd_c = random.uniform(140, 480)
                    col_pc = random.choice([(245, 252, 255), (155, 220, 255), (95, 175, 255)])
                    self.parts.append([hx_c, hy_c, math.cos(ang_c) * spd_c, math.sin(ang_c) * spd_c, 0.45, 0.45, col_pc, random.randint(4, 7), 0])
            if ev.get("ulquiorra_lanza_hit"):
                self.lanza_fade_dur = 0.95
                self.lanza_fade_timer = 0.95
                self.shake = max(self.shake, 2.2)
                hx_l, hy_l = ev["x"], ev["y"]
                for r_mult, col_ring in ((1.0, (225, 255, 236)), (1.55, (110, 252, 174)), (2.1, (48, 226, 130))):
                    self.rings.append([hx_l, hy_l, 0.0, int(190 * r_mult), col_ring])
                for _ in range(42):
                    ang_e = random.uniform(0, math.tau)
                    spd_e = random.uniform(140, 560)
                    col_p = random.choice([(240, 255, 246), (135, 255, 185), (56, 235, 138)])
                    self.parts.append([hx_l, hy_l, math.cos(ang_e) * spd_e, math.sin(ang_e) * spd_e, 0.55, 0.55, col_p, random.randint(4, 8), 0])
            if ev.get("flash") or ev.get("dead"):
                self.flash, self.flash_color = 0.55 if ev.get("dead") else 0.4, ((140, 255, 190) if is_deku else (255, 255, 255))
        elif t == "block":
            self.sparks.append([ev["x"], ev["y"], 0.0, "light", 0.0, True])
            self.burst(ev["x"], ev["y"], 5, [(170, 220, 255), (255, 255, 255)], speed=80, life=0.25,
                       direction=-ev["dir"], spread=math.pi * 0.8)
        elif t == "land":
            n = 10 if ev.get("heavy") else 4
            self.burst(ev["x"], GROUND_Y + 1, n, [(210, 180, 140), (170, 140, 100)], speed=70,
                       life=0.4, size=2, gravity=-40, direction=1, spread=math.pi)
            if ev.get("heavy"):
                self.shake = max(self.shake, 0.25)
        elif t == "aizen_illusion":
            self.aizen_illusion_clones.append([ev.get("x", 0.0), ev.get("y", GROUND_Y), ev.get("dir", 1), 0.75, 0.75])
            self.burst(ev.get("x", 0.0), ev.get("y", GROUND_Y - 36), 14, [(165, 115, 255), (90, 215, 255), (240, 235, 255)], speed=130, life=0.35, gravity=0)
        elif t == "whitebeard_quake":
            self.wb_ground_cracks.append([ev.get("x", 0.0), ev.get("dir", 1), 1.35, 1.35])
            self.shake = max(self.shake, 1.45 if ev.get("heavy") else 0.95)
            self.burst(ev.get("x", 0.0), GROUND_Y - 10, 18 if ev.get("heavy") else 10,
                       [(195, 238, 255), (245, 252, 255), (145, 130, 115)], speed=175, life=0.45, size=3, gravity=160)
        elif t == "aizen_glass_shatter":
            self.aizen_glass_shatter_timer = 1.15
            self.aizen_glass_origin = (int(ev.get("x", INTERNAL_W // 2)), int(ev.get("y", INTERNAL_H // 2)))
            self.shake = max(self.shake, 1.35)
        elif t == "aizen_hypnosis":
            self.aizen_hypnosis_timer = max(self.aizen_hypnosis_timer, 6.5)
            for k_c in range(-3, 4):
                cx_i = ev.get("x", 320.0) + k_c * 44.0
                self.aizen_illusion_clones.append([cx_i, ev.get("y", GROUND_Y), 1 if k_c <= 0 else -1, 2.2, 2.2])
        elif t == "obito_phase":
            self.burst(ev["x"],ev["y"],12,[(33,31,46),(192,185,220),(245,244,255)],speed=105,life=.28,size=3,gravity=0)
            self.rings.append([ev["x"],ev["y"],0.0,42,(185,177,216)])
        elif t == "jotaro_time_resume":
            self.time_stop_timer = 0.0
        elif t == "sasuke_video_hit":
            self.sasuke_video_hits.append([ev["x"],ev["y"],0.,.22 if ev.get("final") else .13,ev.get("heavy",False),ev.get("dir",1),ev.get("style","impact"),ev.get("final",False)])
        elif t == "ninja_video_hit":
            k=ev.get('style','jab');heavy=ev.get('heavy',False)
            col=(255,103,183) if k=='byakuya_petal' else (246,32,55) if k=='ichigo_crimson' else (255,185,35) if k=='ichigo_gold' else (255,170,35) if k in ('kurama','goldarm','pillar','bijuu','fire') else (210,98,255) if k in ('susanoo','arrow','indra','blackfire') else (85,185,255)
            self.rings.append([ev['x'],ev['y'],0.,46 if heavy else 28,col])
            self.burst(ev['x'],ev['y'],14 if heavy else 8,[col,(255,250,239)],speed=185,life=.19,size=3,gravity=0)
        elif t == "rukia_ice_hit":
            self.rukia_hits.append([ev["x"],ev["y"],0.,.28 if ev.get("heavy") else .18,ev.get("heavy",False),ev.get("dir",1)])
        elif t == "sakura_hit":
            self.sakura_hits.append([ev["x"],ev["y"],0.,.23 if ev.get("final") else .13,ev.get("heavy",False),ev.get("dir",1),ev.get("style","jab"),ev.get("final",False)])
        elif t in ("orochimaru_hit","shisui_hit"):
            hits=self.orochimaru_hits if t=="orochimaru_hit" else self.shisui_hits
            hits.append([ev["x"],ev["y"],0.,.23 if ev.get("final") else .14,ev.get("heavy",False),ev.get("dir",1),ev.get("style","palm"),ev.get("final",False)])
        elif t == "itachi_hit":
            self.itachi_hits.append([ev["x"],ev["y"],0.,.23 if ev.get("final") else .13,ev.get("heavy",False),ev.get("dir",1),ev.get("style","jab"),ev.get("final",False)])
        elif t == "shikamaru_hit":
            self.shikamaru_hits.append([ev["x"],ev["y"],0.,.23 if ev.get("final") else .13,ev.get("heavy",False),ev.get("dir",1),ev.get("style","jab"),ev.get("final",False)])
        elif t == "tsunade_hit":
            self.tsunade_hits.append([ev["x"],ev["y"],0.,.23 if ev.get("final") else .13,ev.get("heavy",False),ev.get("dir",1),ev.get("style","jab"),ev.get("final",False)])
        elif t == "sasuke_cs2_hit":
            self.sasuke_cs2_hits.append([ev["x"],ev["y"],0.,.22 if ev.get("final") else .13,ev.get("heavy",False),ev.get("dir",1),ev.get("style","impact"),ev.get("final",False)])
        elif t == "nk_video_hit":
            self.nk_video_hits.append([ev["x"],ev["y"],0.,.22 if ev.get("final") else .13,ev.get("heavy",False),ev.get("dir",1),ev.get("style","clone"),ev.get("final",False)])
        elif t == "nk1_video_hit":
            self.nk1_video_hits.append([ev["x"],ev["y"],0.,.22 if ev.get("final") else .13,ev.get("heavy",False),ev.get("dir",1),ev.get("style","claw"),ev.get("final",False)])
        elif t == "diavolo_hit":
            self.diavolo_hits.append([ev["x"],ev["y"],0.,.23 if ev.get("heavy") else .13,ev.get("heavy",False),ev.get("dir",1)])
        elif t == "kira_hit":
            self.kira_hits.append([ev["x"],ev["y"],0.,.23 if ev.get("heavy") else .13,ev.get("heavy",False),ev.get("dir",1)])
        elif t == "josuke_hit":
            self.josuke_hits.append([ev["x"],ev["y"],0.,.22 if ev.get("heavy") else .13,ev.get("heavy",False),ev.get("dir",1)])
        elif t == "jotaro_hit":
            self.jotaro_hits.append([ev["x"],ev["y"],0.,.20 if ev.get("heavy") else .12,ev.get("heavy",False),ev.get("dir",1)])
        elif t == "jonathan_hit":
            self.jonathan_hits.append([ev["x"],ev["y"],0.,.26 if ev.get("heavy") else .15,ev.get("style","hamon"),ev.get("heavy",False),ev.get("dir",1)])
        elif t == "pain_hit":
            x,y=ev["x"],ev["y"];heavy=ev.get("heavy",False);gravity=ev.get("gravity",False)
            colors=[(255,255,255),(213,189,255),(154,65,243)] if gravity else [(255,255,235),(255,188,75),(249,84,24)]
            self.burst(x,y,18 if heavy else 8,colors,speed=230 if heavy else 145,life=.24 if heavy else .15,size=3 if heavy else 2,gravity=80)
            if heavy:self.rings.append([x,y,0.0,58,colors[1]])
        elif t == "baki_hit":
            x,y=ev["x"],ev["y"]; heavy=ev.get("heavy",False)
            style=ev.get("tybw_style", "")
            colors=([(245,255,255),(83,217,255),(37,103,247)] if style in ("ray","blue") else [(255,245,255),(216,119,255),(145,35,230)] if style in ("coffin","final","orb") else [(255,250,225),(255,185,78),(238,75,34)])
            if ev.get("gear5"):colors=[(255,255,252),(215,231,255),(255,200,75)]
            self.burst(x,y,22 if heavy else 7,colors,speed=260 if heavy else 175,life=.26 if heavy else .14,size=4 if heavy else 2,gravity=65)
            self.rings.append([x,y,0.0,65 if heavy else 24,colors[1]])
            if heavy:self.shake=max(self.shake,.7)
        elif t == "mui_video_hit":
            x,y=ev["x"],ev["y"]
            heavy=ev.get("heavy",False)
            self.burst(x,y,18 if heavy else 8,[(255,251,224),(255,177,32),(255,67,15)],speed=250 if heavy else 170,life=.23 if heavy else .13,size=4 if heavy else 3,gravity=0)
            self.rings.append([x,y,0.0,68 if heavy else 23,(220,246,255)])
            if heavy:self.shake=max(self.shake,.75)
        elif t == "mui_blue_trail":
            self.mui_trails.append([ev.get("x0", 0.0), ev.get("x1", 0.0), ev.get("y", GROUND_Y - 40),
                                    ev.get("dir", 1), 0.24, 0.24])
            self.burst(ev.get("x1", 0.0), ev.get("y", GROUND_Y - 40), 4,
                       [(85, 195, 255), (185, 238, 255), (240, 252, 255)],
                       speed=110, life=0.22, size=2, gravity=0)
        elif t == "minato_mark":
            self.minato_marks.append([ev["x"], 4.0])
        elif t == "teleport":
            if ev.get("minato"):
                self.minato_trails.append([ev["x0"],ev["x1"],ev["y"]-36,.20])
            for side_x in (ev["x0"], ev["x1"]):
                if ev.get("minato"):
                    self.rings.append([side_x, ev["y"] - 42, 0.0, 28, (255, 235, 115)])
                self.burst(side_x, ev["y"] - 36, 12 if ev.get("minato") else 12, [(255, 255, 220), (255, 201, 36)] if ev.get("minato") else [(255, 255, 255), (150, 220, 255)], speed=150,
                           life=0.35, gravity=0)
            sp = sprite_of(ev["side"])
            if sp:
                self.add_ghost(sp[0], ev["x0"], ev["y"] + 0, 0.14 if ev.get("minato") else 0.35)
        elif t == "projectile":
            if not ev.get("dio_knives") and not ev.get("tsukuyomi_domain") and not ev.get("gojo_domain") and not (ev.get("time_stop") and (ev.get("time_stop_jotaro") or ev.get("time_stop_dio"))):
                self.burst(ev["x"], ev["y"], 14, list(ev["colors"]), speed=120, life=0.35, gravity=0,
                           direction=ev["dir"], spread=math.pi * 1.1)
            if ev.get("kageyoshi"):
                self.kageyoshi_dark = max(self.kageyoshi_dark, 0.88)
                self.burst(ev["x"], GROUND_Y - 16, 32, [(255, 95, 175), (245, 45, 140), (255, 215, 238)],
                           speed=180, life=0.55, size=4, gravity=-40)
                self.rings.append([ev["x"], GROUND_Y - 24, 0.0, 74, (255, 95, 175)])
            if ev.get("kirin"):
                self.dark = max(self.dark, 0.78)
                self.flash = max(self.flash, 0.35)
            if ev.get("gojo_domain"):
                self.void_elapsed = 0.0
                self.void_timer = max(self.void_timer, 6.0)
            if ev.get("sukuna_domain"):
                self.sukuna_domain_timer = max(self.sukuna_domain_timer, 10.0)
            if ev.get("tsukuyomi_domain"):
                self.tsukuyomi_timer = max(self.tsukuyomi_timer, 8.0)
                self.flash = 0.0
                self.dark = 0.0
            if ev.get("time_stop"):
                self.jotaro_time_stop = ev.get("time_stop_jotaro",False)
                self.dio_time_stop = ev.get("time_stop_dio",False)
                if self.jotaro_time_stop or self.dio_time_stop:
                    self.jotaro_time_origin = (ev["x"] + ev.get("dir", 1) * 37, ev["y"] - 13)
                self.time_stop_max = ev.get("time_stop_ticks",300) / 60.0
                self.time_stop_timer = max(self.time_stop_timer, self.time_stop_max)
        elif t == "black_flash_crit":
            bx, by = ev["x"], ev["y"]
            self.shake = max(self.shake, 0.85)
            self.flash, self.flash_color = 0.45, (235, 30, 50)
            self.rings.append([bx, by, 0.0, 48, (225, 24, 48)])
            self.rings.append([bx, by, 0.0, 34, (14, 10, 18)])
            self.burst(bx, by, 18, [(225, 24, 48), (16, 12, 22), (255, 85, 105)],
                       speed=190, life=0.45, size=4, gravity=0)
        elif t == "super":
            self.flash, self.flash_color = 0.7, (255, 255, 255)
            self.dark = 0.45
            self.shake = max(self.shake, 0.5)
            self.rings.append([ev["x"], ev["y"], 0.0, 70, (255, 240, 160)])
        elif t == "sukuna_domain_end":
            self.sukuna_domain_timer = 0.0
            self.shrine_slashes.clear()
        elif t == "ko":
            self.flash, self.flash_color = 0.8, (255, 255, 255)
            self.shake = max(self.shake, 1.0)
        elif t == "clone_smoke":
            sx, sy = ev["x"], ev["y"]
            self.rings.append([sx, sy, 0.0, 28, (235, 240, 248)])
            self.burst(sx, sy, 18, [(245, 248, 252), (215, 222, 232), (185, 194, 206)],
                       speed=85, life=0.45, size=5, gravity=-35)
        elif t == "deku_delaware":
            dx_p, dy_p, d_dir = ev["x"], ev["y"], ev["dir"]
            is_ch = bool(ev.get("charged", False))
            is_hk = bool(ev.get("hitkill", False))
            self.spawn_deku_lightning(dx_p, dy_p, count=8 if (is_ch or is_hk) else 5,
                                      reach=60 if (is_ch or is_hk) else 38,
                                      spread=math.pi * 1.25, direction=d_dir,
                                      width=3 if (is_ch or is_hk) else 2)
            self.spawn_deku_wind(dx_p, dy_p, direction=d_dir,
                                 count=14 if (is_ch or is_hk) else 8,
                                 speed=420 if (is_ch or is_hk) else 310,
                                 length=52 if (is_ch or is_hk) else 34,
                                 spread_y=32 if (is_ch or is_hk) else 20,
                                 width=3 if (is_ch or is_hk) else 2)
            if is_hk:
                self.shake = max(self.shake, 2.4)
                self.rings.append([dx_p, dy_p, 0.0, 82, (95, 242, 165)])
        elif t == "hit_purple_trail":
            hx0, hx1, hy_t = ev.get("x0", 0.0), ev.get("x1", 0.0), ev.get("y", GROUND_Y - 42)
            dx_h = 1.0 if hx1 >= hx0 else -1.0
            for k_p in range(8):
                frac_p = k_p / 7.0
                px_s = hx0 + (hx1 - hx0) * frac_p
                py_s = hy_t + (k_p % 3 - 1) * 5.0
                self.parts.append([px_s, py_s, dx_h * 160.0, 0.0, 0.30, 0.30, (176, 66, 255), 4, 0])
            self.rings.append([hx1, hy_t, 0.0, 28, (176, 66, 255)])
        elif t == "throw":
            self.burst(ev["x"], ev["y"], 8, [(255, 255, 255)], speed=70, life=0.25)
        elif t == "tech":
            self.rings.append([ev["x"], ev["y"], 0.0, 30, (150, 220, 255)])
        elif t == "todoroki_ice_trail":
            self.ice_trails.append([ev["x0"], ev["x1"], ev.get("y", GROUND_Y), 0.55, 0.55])
            self.burst(ev["x1"], GROUND_Y - 4, 5, [(185, 245, 255), (105, 215, 255), (245, 255, 255)],
                       speed=95, life=0.30, size=3, gravity=120, direction=-ev.get("dir", 1), spread=math.pi * 0.65)
        elif t == "luffy_kenbunshoku":
            kx, ky = ev["x"], ev["y"]
            self.rings.append([kx, ky, 0.0, 34, (255, 65, 80)])
            self.rings.append([kx, ky, 0.0, 22, (255, 225, 110)])
            self.burst(kx, ky, 10, [(255, 65, 80), (255, 225, 110)], speed=95, life=0.30, size=2, gravity=0)
            if ev.get("dodge") and "x0" in ev:
                self.burst(ev["x0"], ky + 12, 12, [(255, 85, 95), (255, 240, 170)], speed=130, life=0.32, size=3, gravity=0)
        elif t == "luffy_do_white_ring_blast":
            dx_w, dy_w, dw_d = ev["x"], ev["y"], ev.get("dir", 1)
            self.rings.append([dx_w, dy_w, 0.0, 170, (255, 255, 255)])
            self.rings.append([dx_w, dy_w, 0.0, 125, (240, 246, 255)])
            self.burst(dx_w, dy_w, 42, [(255, 255, 255), (235, 34, 58), (255, 140, 60), (24, 20, 32)],
                       speed=310, life=0.38, size=6, gravity=0, direction=dw_d, spread=math.pi * 2.0)
        elif t == "luffy_L_colossal_blast":
            lx_c, ly_c, ld_c = ev["x"], ev["y"], ev.get("dir", 1)
            self.rings.append([lx_c, ly_c, 0.0, 175, (255, 255, 255)])
            self.rings.append([lx_c, ly_c, 0.0, 140, (235, 38, 62)])
            self.rings.append([lx_c, ly_c, 0.0, 105, (255, 220, 140)])
            self.burst(lx_c, ly_c, 48, [(255, 255, 255), (235, 38, 62), (255, 130, 55), (30, 22, 38)],
                       speed=330, life=0.42, size=6, gravity=0, direction=ld_c, spread=math.pi * 2.0)
        elif t == "luffy_bazooka_circle_blast":
            bx_c, by_c, bd_c = ev["x"], ev["y"], ev.get("dir", 1)
            self.rings.append([bx_c, by_c, 0.0, 95, (255, 255, 255)])
            self.rings.append([bx_c, by_c, 0.0, 65, (255, 235, 190)])
            self.burst(bx_c, by_c, 28, [(255, 255, 255), (240, 246, 255), (255, 120, 70)],
                       speed=250, life=0.32, size=5, gravity=0, direction=bd_c, spread=math.pi * 2.0)
        elif t == "luffy_buso":
            bx, by = ev["x"], ev["y"]
            self.rings.append([bx, by, 0.0, 38, (148, 72, 215)])
            self.rings.append([bx, by, 0.0, 26, (22, 18, 32)])
            self.burst(bx, by, 14, [(22, 18, 32), (148, 72, 215), (235, 195, 255)], speed=150, life=0.35, size=3, gravity=0)
        elif t == "luffy_haoshoku":
            hx, hy = ev["x"], ev["y"]
            self.shake = max(self.shake, 1.15)
            self.flash, self.flash_color = 0.35, (235, 28, 48)
            self.rings.append([hx, hy, 0.0, 68, (235, 28, 48)])
            self.rings.append([hx, hy, 0.0, 48, (14, 10, 18)])
            self.burst(hx, hy, 22, [(235, 28, 48), (14, 10, 18), (255, 110, 125)], speed=210, life=0.45, size=4, gravity=0)
            for k_b in range(8):
                ang_b = k_b * (math.tau / 8.0) + 0.2
                pts_b = [
                    (hx + math.cos(ang_b) * 10, hy + math.sin(ang_b) * 10),
                    (hx + math.cos(ang_b + 0.32) * 34, hy + math.sin(ang_b + 0.32) * 34),
                    (hx + math.cos(ang_b - 0.22) * 62, hy + math.sin(ang_b - 0.22) * 62),
                ]
                self.deku_bolts.append([pts_b, 0.24, 0.24, (235, 28, 48), 3])
                self.deku_bolts.append([pts_b, 0.24, 0.24, (14, 10, 18), 2])
        elif t == "snakeman_ld_huge_white_explosion":
            hx_b, hy_b, hd_b = ev["x"], ev["y"], ev.get("dir", 1)
            self.rings.append([hx_b, hy_b, 0.0, 195, (255, 255, 255)])
            self.rings.append([hx_b, hy_b, 0.0, 155, (245, 250, 255)])
            self.rings.append([hx_b, hy_b, 0.0, 115, (255, 255, 255)])
            self.burst(hx_b, hy_b, 54, [(255, 255, 255), (242, 248, 255), (225, 236, 252)],
                       speed=360, life=0.45, size=7, gravity=0, direction=hd_b, spread=math.pi * 2.0)
        elif t == "snakeman_l_white_explosion":
            ex_b, ey_b, ed_b = ev["x"], ev["y"], ev.get("dir", 1)
            self.rings.append([ex_b, ey_b, 0.0, 125, (255, 255, 255)])
            self.rings.append([ex_b, ey_b, 0.0, 95, (240, 248, 255)])
            self.burst(ex_b, ey_b, 36, [(255, 255, 255), (242, 246, 255), (220, 232, 250)],
                       speed=290, life=0.38, size=6, gravity=0, direction=ed_b, spread=math.pi * 2.0)
        elif t == "snakeman_air_wind_blast":
            wx_b, wy_b, wd_b = ev["x"], ev["y"], ev.get("dir", 1)
            self.rings.append([wx_b, wy_b, 0.0, 76, (255, 255, 255)])
            self.burst(wx_b, wy_b, 22, [(255, 255, 255), (235, 245, 255), (225, 28, 56)],
                       speed=240, life=0.32, size=4, gravity=0, direction=wd_b, spread=math.pi * 2.0)
        elif t == "snakeman_strike_fx":
            sx_f, sy_f, d_f = ev["x"], ev["y"], ev.get("dir", 1)
            is_hv_sn = bool(ev.get("heavy", False))
            self.rings.append([sx_f, sy_f, 0.0, 48 if is_hv_sn else 30, (225, 28, 56)])
            self.burst(sx_f, sy_f, 16 if is_hv_sn else 9, [(225, 28, 56), (18, 12, 24), (255, 195, 215)],
                       speed=195 if is_hv_sn else 130, life=0.35, size=3, gravity=0, direction=d_f, spread=math.pi * 1.2)
            for k_z in range(4 if is_hv_sn else 2):
                s_sign = 1.0 if (k_z % 2 == 0) else -1.0
                pts_z = [
                    (sx_f - d_f * (38.0 + k_z * 14.0), sy_f + s_sign * 14.0),
                    (sx_f - d_f * (18.0 + k_z * 8.0), sy_f - s_sign * 12.0),
                    (sx_f, sy_f + s_sign * 4.0),
                ]
                self.deku_bolts.append([pts_z, 0.20, 0.20, (225, 28, 56), 3 if is_hv_sn else 2])
        elif t == "clash":
            self.rings.append([ev["x"], ev["y"], 0.0, 30, (255, 255, 255)])
            self.burst(ev["x"], ev["y"], 14, [(255, 255, 255), (255, 220, 120)], speed=160, life=0.35, gravity=0)

    def projectile_trail(self, p):
        if p.data.name.startswith("subaru:"):return
        if getattr(p.data, "time_stop", False) and getattr(getattr(p.owner, "data", None), "id", "") in ("jotaro","dio"):
            return
        if p.data.name.startswith(("hashirama:","gaara:","dio:roller:","gojo:","tobirama:","hiruzen:","tsunade:","shikamaru:","itachi_video:","hidan:","kakuzu:","kisame:","sasori:","konan:","orochimaru:","shisui:","ninja_video:","ichigo_video:","ichigo_tybw_video:","byakuya_video:","grimmjow_video:","yoruichi_video:","urahara_video:","orihime_video:","yhwach_video:","renji_video:","zaraki_video:","yamamoto_video:","hitsugaya_video:","eren_video:","meliodas_video:","escanor_video:")):
            return  # All wood, leaves and chakra particles belong to the dedicated renderer.
        if getattr(p.data, "chibaku_tensei", False):
            return  # Debris is handled by chibaku_render.
        if getattr(p.data, "dio_knives", False):
            return
        if getattr(p.data, "kageyoshi_blades", False):
            self.kageyoshi_dark = max(self.kageyoshi_dark, 0.35)
        w, h = p.data.size
        c = p.data.colors
        if p.is_continuous_beam:
            ln = p.cur_len
            for _ in range(4):
                dist = random.uniform(0, ln)
                px = p.x + p.facing * dist
                py = p.y + random.uniform(-h * 0.45, h * 0.45)
                self.parts.append([px, py, p.facing * random.uniform(60, 180),
                                   random.uniform(-45, 45), 0.25, 0.25, random.choice(c), 3, 0])
            self.shake = max(self.shake, 0.22)
            return
        for _ in range(2):
            self.parts.append([p.x - p.facing * w * 0.4 + random.uniform(-4, 4),
                               p.y + random.uniform(-h / 3, h / 3), -p.facing * random.uniform(10, 50),
                               random.uniform(-15, 15), 0.3, 0.3, random.choice(c), 2, 0])

    # -------------------------------------------------------------- update
    def update(self, dt):
        self.time += dt
        for hit in self.luffy_stardust_hits:hit[2]+=dt
        self.luffy_stardust_hits=[h for h in self.luffy_stardust_hits if h[2]<h[3]]
        self.nez_cinema=max(0.,self.nez_cinema-dt)
        self.zen_cinema=max(0.,self.zen_cinema-dt)
        for dash in self.zen_dashes:dash[3]+=dt
        self.zen_dashes=[dash for dash in self.zen_dashes if dash[3]<dash[4]]
        for hit in self.tanjiro_hits:hit[2]+=dt
        self.tanjiro_hits=[hit for hit in self.tanjiro_hits if hit[2]<hit[3]]
        for hit in self.lee_hits:hit[2]+=dt
        self.lee_hits=[hit for hit in self.lee_hits if hit[2]<hit[3]]
        for hit in self.sasuke_video_hits:hit[2]+=dt
        self.sasuke_video_hits=[h for h in self.sasuke_video_hits if h[2]<h[3]]
        for hit in self.sakura_hits:hit[2]+=dt
        self.sakura_hits=[h for h in self.sakura_hits if h[2]<h[3]]
        for hit in self.orochimaru_hits:hit[2]+=dt
        self.orochimaru_hits=[h for h in self.orochimaru_hits if h[2]<h[3]]
        for hit in self.rukia_hits:hit[2]+=dt
        self.rukia_hits=[h for h in self.rukia_hits if h[2]<h[3]]
        for hit in self.shisui_hits:hit[2]+=dt
        self.shisui_hits=[h for h in self.shisui_hits if h[2]<h[3]]
        for hit in self.itachi_hits:hit[2]+=dt
        self.itachi_hits=[h for h in self.itachi_hits if h[2]<h[3]]
        for hit in self.shikamaru_hits:hit[2]+=dt
        self.shikamaru_hits=[h for h in self.shikamaru_hits if h[2]<h[3]]
        for hit in self.tsunade_hits:hit[2]+=dt
        self.tsunade_hits=[h for h in self.tsunade_hits if h[2]<h[3]]
        for hit in self.sasuke_cs2_hits:hit[2]+=dt
        self.sasuke_cs2_hits=[h for h in self.sasuke_cs2_hits if h[2]<h[3]]
        for hit in self.nk_video_hits:hit[2]+=dt
        self.nk_video_hits=[h for h in self.nk_video_hits if h[2]<h[3]]
        for hit in self.nk1_video_hits:hit[2]+=dt
        self.nk1_video_hits=[h for h in self.nk1_video_hits if h[2]<h[3]]
        for hit in self.diavolo_hits:hit[2]+=dt
        self.diavolo_hits=[h for h in self.diavolo_hits if h[2]<h[3]]
        for hit in self.kira_hits:hit[2]+=dt
        self.kira_hits=[h for h in self.kira_hits if h[2]<h[3]]
        for hit in self.valentine_hits:hit[2]+=dt
        self.valentine_hits=[h for h in self.valentine_hits if h[2]<h[3]]
        for hit in self.josuke_hits:hit[2]+=dt
        self.josuke_hits=[h for h in self.josuke_hits if h[2]<h[3]]
        for hit in self.jotaro_hits:hit[2]+=dt
        self.jotaro_hits=[hit for hit in self.jotaro_hits if hit[2]<hit[3]]
        for hit in self.jonathan_hits:hit[2]+=dt
        self.jonathan_hits=[hit for hit in self.jonathan_hits if hit[2]<hit[3]]
        for burst in self.adam_bursts:
            burst[4] += dt
        self.adam_bursts = [b for b in self.adam_bursts if b[4] < b[5]]
        if not hasattr(self, 'fuga_pillars'):
            self.fuga_pillars = []
        for p in self.parts:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[3] += p[8] * dt
            p[4] -= dt
        self.parts = [p for p in self.parts if p[4] > 0]
        for x0_s, y0_s, x1_s, y1_s, l_s, m_s in self.shrine_slashes:
            vis = max(0.0, min(1.0, l_s / max(0.01, m_s)))
            th_out = max(4, int(15 * vis))
            th_in = max(2, int(8 * vis))
        for s in self.sparks:
            s[2] += dt
        self.sparks = [s for s in self.sparks if s[2] < 0.22]
        if hasattr(self, "megumi_dark_slashes"):
            for ds in self.megumi_dark_slashes:
                ds["t"] += dt
            self.megumi_dark_slashes = [ds for ds in self.megumi_dark_slashes if ds["t"] < ds["life"]]
        for tr in self.minato_trails: tr[3] -= dt
        self.minato_trails = [tr for tr in self.minato_trails if tr[3] > 0]
        for mark in self.minato_marks:
            mark[1] -= dt
        self.minato_marks = [mark for mark in self.minato_marks if mark[1] > 0]
        for r in self.rings:
            r[2] += dt
        self.rings = [r for r in self.rings if r[2] < 0.35]
        for g in self.ghosts:
            g[3] -= dt
        self.ghosts = [g for g in self.ghosts if g[3] > 0]
        for nb in getattr(self, "nue_stun_bolts", []):
            nb[1] -= dt
        self.nue_stun_bolts = [nb for nb in getattr(self, "nue_stun_bolts", []) if nb[1] > 0]
        for b in self.deku_bolts:
            b[1] -= dt
        self.deku_bolts = [b for b in self.deku_bolts if b[1] > 0]
        for w in self.deku_winds:
            w[0] += w[2] * dt
            w[1] += w[3] * dt
            w[5] -= dt
        self.deku_winds = [w for w in self.deku_winds if w[5] > 0]
        for tr in self.ice_trails:
            tr[3] -= dt
        self.ice_trails = [tr for tr in self.ice_trails if tr[3] > 0]
        for mt in getattr(self, 'mui_trails', []):
            mt[4] -= dt
        self.mui_trails = [mt for mt in getattr(self, 'mui_trails', []) if mt[4] > 0]
        self.aizen_hypnosis_timer = max(0.0, getattr(self, 'aizen_hypnosis_timer', 0.0) - dt)
        self.aizen_glass_shatter_timer = max(0.0, getattr(self, 'aizen_glass_shatter_timer', 0.0) - dt)
        for gc in getattr(self, 'wb_ground_cracks', []):
            gc[2] -= dt
        self.wb_ground_cracks = [gc for gc in getattr(self, 'wb_ground_cracks', []) if gc[2] > 0]
        # Vida dos rastros e braços residuais do Adão.
        for at in getattr(self, 'adam_trails', []):
            at[6] -= dt
        self.adam_trails = [at for at in getattr(self, 'adam_trails', []) if at[6] > 0]
        for aa in getattr(self, 'adam_afterimages', []):
            aa[4] -= dt
        self.adam_afterimages = [aa for aa in getattr(self, 'adam_afterimages', []) if aa[4] > 0]

        for ic in getattr(self, 'aizen_illusion_clones', []):
            ic[3] -= dt
        self.aizen_illusion_clones = [ic for ic in getattr(self, 'aizen_illusion_clones', []) if ic[3] > 0]
        for kl in getattr(self, 'kawarimi_logs', []):
            kl[2] -= dt
        self.kawarimi_logs = [kl for kl in getattr(self, 'kawarimi_logs', []) if kl[2] > 0]
        kept_nc = []
        for nc in getattr(self, 'naruto_clones', []):
            nc[4] -= dt
            if nc[4] > 0:
                kept_nc.append(nc)
            else:
                for _ in range(7):
                    ang_d = random.uniform(0, math.tau)
                    spd_d = random.uniform(35, 105)
                    self.parts.append([nc[0], nc[1] - 36.0, math.cos(ang_d) * spd_d, math.sin(ang_d) * spd_d,
                                       0.28, 0.28, (242, 246, 252), 4, 0])
        self.naruto_clones = kept_nc
        for gm in getattr(self, 'gamakichi_summons', []):
            gm[3] -= dt
        self.gamakichi_summons = [gm for gm in getattr(self, 'gamakichi_summons', []) if gm[3] > 0]
        kept_sc = []
        for sc in getattr(self, 'sage_clones', []):
            sc[4] -= dt
            if sc[4] > 0:
                kept_sc.append(sc)
            else:
                for _ in range(7):
                    ang_sd = random.uniform(0, math.tau)
                    spd_sd = random.uniform(35, 110)
                    self.parts.append([sc[0], sc[1] - 36.0, math.cos(ang_sd) * spd_sd, math.sin(ang_sd) * spd_sd,
                                       0.28, 0.28, random.choice([(245, 248, 254), (255, 222, 92)]), 4, 0])
        self.sage_clones = kept_sc
        kept_nkc = []
        for nkc in getattr(self, 'naruto_kid_clones', []):
            nkc[3] -= dt
            if nkc[3] > 0:
                kept_nkc.append(nkc)
            else:
                self.rings.append([nkc[0], nkc[1] - 32.0, 0.0, 34, (242, 246, 254)])
                for _ in range(12):
                    ang_kd = random.uniform(0, math.tau)
                    spd_kd = random.uniform(45, 130)
                    self.parts.append([nkc[0], nkc[1] - 32.0, math.cos(ang_kd) * spd_kd, math.sin(ang_kd) * spd_kd,
                                       0.32, 0.32, (245, 248, 255), 5, 0])
        self.naruto_kid_clones = kept_nkc
        for ma in getattr(self, 'mk2_arms', []):
            ma[5] -= dt
        self.mk2_arms = [ma for ma in getattr(self, 'mk2_arms', []) if ma[5] > 0]
        for fh in getattr(self, 'mk2_fox_heads', []):
            fh[3] -= dt
        self.mk2_fox_heads = [fh for fh in getattr(self, 'mk2_fox_heads', []) if fh[3] > 0]
        for ba in getattr(self, 'bm_arms', []):
            ba[7] -= dt
        self.bm_arms = [ba for ba in getattr(self, 'bm_arms', []) if ba[7] > 0]

        for fp in getattr(self, 'fuga_pillars', []):
            fp[3] -= dt
        self.fuga_pillars = [fp for fp in getattr(self, 'fuga_pillars', []) if fp[3] > 0]
        self.shake = max(0.0, self.shake - dt * 2.4)
        self.flash = max(0.0, self.flash - dt * 2.2)
        self.mih_white_fade = max(0.0, getattr(self, 'mih_white_fade', 0.0) - dt * 1.0)
        self.lanza_fade_timer = max(0.0, getattr(self, 'lanza_fade_timer', 0.0) - dt)
        self.dark = max(0.0, self.dark - dt * 0.6)
        self.kageyoshi_dark = max(0.0, self.kageyoshi_dark - dt * 1.4)
        self.void_timer = max(0.0, self.void_timer - dt)
        self.void_elapsed = self.void_elapsed + dt if self.void_timer > 0 else 0.0
        self.sukuna_domain_timer = max(0.0, self.sukuna_domain_timer - dt)
        for sl in self.shrine_slashes:
            sl[4] -= dt
        self.shrine_slashes = [sl for sl in self.shrine_slashes if sl[4] > 0]
        if self.sukuna_domain_timer <= 0:
            self.shrine_slashes.clear()
        else:
            # Cortes fixos (sem girar): aparecem, cortam e somem em ciclos rápidos sem parar
            batch_idx = int(self.time * 28.0)
            for _ in range(10):
                sx_c = random.uniform(0, INTERNAL_W)
                sy_c = random.uniform(0, INTERNAL_H)
                fixed_angles = (-0.75, -0.35, 0.0, 0.35, 0.75, 1.15, -1.15, 1.57)
                ang_c = fixed_angles[(batch_idx + len(self.shrine_slashes)) % len(fixed_angles)]
                ln_c = random.uniform(130, 270)
                dx_c = math.cos(ang_c) * ln_c * 0.5
                dy_c = math.sin(ang_c) * ln_c * 0.5
                max_l = random.uniform(0.08, 0.16)
                self.shrine_slashes.append([sx_c - dx_c, sy_c - dy_c, sx_c + dx_c, sy_c + dy_c, max_l, max_l])
        self.time_stop_timer = max(0.0, self.time_stop_timer - dt)
        self.tsukuyomi_timer = max(0.0, self.tsukuyomi_timer - dt)

    def shake_offset(self):
        if self.shake <= 0.02:
            return 0, 0
        m = self.shake * 6
        return int(random.uniform(-m, m)), int(random.uniform(-m, m) * 0.6)

    # ---------------------------------------------------------------- draw
    def draw_shadow(self, surf, sx, alt):
        k = max(0.4, 1.0 - alt / 160.0)
        w, h = int(48 * k), int(12 * k)
        img = pygame.transform.scale(self._shadow, (w, h))
        surf.blit(img, (int(sx - w / 2), GROUND_Y - h // 2 + 1))

    def draw_back(self, surf, cam):
        self.last_cam_x = float(cam)
        if self.nez_cinema>0:
            elapsed=self.nez_cinema_max-self.nez_cinema
            q=min(1.,elapsed/.15,self.nez_cinema/.20)
            layer=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
            layer.fill((18,0,13,round(170*q)))
            rng=random.Random(91); w,h=surf.get_size()
            for j in range(38):
                y=rng.randrange(h); x=(rng.randrange(-260,w)+elapsed*980)%(w+260)-260
                col=(255,35,94) if j%4 else (255,206,231)
                pygame.draw.line(layer,col+(round(110*q),),(round(x),y),(round(x+rng.randrange(80,260)),y),1+j%3)
            for y in (4,h-5):pygame.draw.line(layer,(255,39,100,round(225*q)),(0,y),(w,y),4)
            surf.blit(layer,(0,0))
        if self.zen_cinema>0:
            # Golden speed-line backdrop, independent of the arena, fades both ends.
            elapsed=self.zen_cinema_max-self.zen_cinema
            q=min(1.,elapsed/.13,self.zen_cinema/.18)
            layer=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
            layer.fill((10,6,15,round(175*q)))
            rng=random.Random(47)
            for j in range(30):
                y=rng.randrange(20,surf.get_height()-20)
                length=rng.randrange(60,240); x=(rng.randrange(-240,surf.get_width())+elapsed*1450)%(surf.get_width()+240)-240
                col=((9,11,20) if j%5 else (39,62,145)) if self.zen_cinema_dark else ((255,173,27) if j%5 else (60,160,255))
                pygame.draw.line(layer,col+(round((70+j%4*23)*q),),(round(x),y),(round(x+length),y),1+j%3)
            surf.blit(layer,(0,0))
        from sprites import GY
        for mx,life in self.minato_marks:
            x=int(mx-cam); y=int(GROUND_Y)-2
            pygame.draw.ellipse(surf,(255,207,56),(x-12,y-4,24,7),1)
            pygame.draw.line(surf,(39,39,48),(x,y-1),(x,y-15),3)
            pygame.draw.polygon(surf,(211,219,230),[(x,y-22),(x-5,y-10),(x,y-13),(x+5,y-10)])
            pygame.draw.circle(surf,(255,239,132),(x,y-4),3,1)
        for gx_w, gdir_w, gl_w, gm_w in getattr(self, 'wb_ground_cracks', []):
            gk_w = max(0.0, min(1.0, gl_w / max(0.01, gm_w)))
            sx_w = int(gx_w - cam)
            sy_w = int(GROUND_Y)
            for k_f in range(7):
                fx_a = sx_w + int(gdir_w * k_f * 26)
                fx_b = fx_a + int(gdir_w * 18)
                fy_b = sy_w + ((k_f % 3) * 3) + 2
                pygame.draw.line(surf, (145, 225, 255), (fx_a, sy_w), (fx_b, fy_b), max(1, int(3 * gk_w)))
                pygame.draw.line(surf, (245, 252, 255), (fx_a, sy_w - 2), (fx_b, fy_b - 2), max(1, int(2 * gk_w)))
        for x0_a, y0_a, x1_a, y1_a, w_a, l_a, m_a in getattr(self, 'mk2_arms', []):
            k_a = max(0.0, min(1.0, l_a / max(0.01, m_a)))
            p0_s = (int(x0_a - cam), int(y0_a))
            p1_s = (int(x1_a - cam), int(y1_a))
            th_a = max(2, int(w_a * k_a))
            pygame.draw.line(surf, (255, 148, 24), p0_s, p1_s, th_a + 4)
            pygame.draw.line(surf, (255, 224, 78), p0_s, p1_s, th_a)
            pygame.draw.circle(surf, (255, 152, 28), p1_s, max(4, th_a))
            pygame.draw.circle(surf, (255, 242, 145), p1_s, max(2, th_a - 2))
        for fx_h, fy_h, dir_h, l_h, m_h in getattr(self, 'mk2_fox_heads', []):
            sxh = int(fx_h - cam)
            syh = int(fy_h)
            fox_pts = [
                (sxh - dir_h * 26, syh - 28),
                (sxh - dir_h * 10, syh - 14),
                (sxh + dir_h * 24, syh - 6),
                (sxh + dir_h * 32, syh + 4),
                (sxh + dir_h * 12, syh + 16),
                (sxh - dir_h * 22, syh + 14),
            ]
            pygame.draw.polygon(surf, (255, 158, 28), fox_pts)
            pygame.draw.polygon(surf, (255, 236, 128), fox_pts, 2)
            pygame.draw.circle(surf, (255, 68, 36), (sxh + dir_h * 6, syh - 4), 4)
        for x0_b, y0_b, x1_b, y1_b, cm_b, ce_b, w_b, l_b, m_b in getattr(self, 'bm_arms', []):
            k_b = max(0.0, min(1.0, l_b / max(0.01, m_b)))
            p0_b = (int(x0_b - cam), int(y0_b))
            p1_b = (int(x1_b - cam), int(y1_b))
            th_b = max(2, int(w_b * k_b))
            pygame.draw.line(surf, ce_b, p0_b, p1_b, th_b + 4)
            pygame.draw.line(surf, cm_b, p0_b, p1_b, th_b)
            pygame.draw.circle(surf, ce_b, p1_b, max(5, th_b))
            pygame.draw.circle(surf, cm_b, p1_b, max(3, th_b - 2))
        if getattr(self, "megumi_dark_slashes", None):
            for ds in self.megumi_dark_slashes:
                prog_d = max(0.0, min(1.0, ds["t"] / max(0.01, ds["max_life"])))
                alpha_d = int(245 * (1.0 - prog_d))
                if alpha_d > 0:
                    sx_c = int(ds["x"] - cam)
                    sy_c = int(ds["y"])
                    df = 1 if ds.get("dir", 1) >= 0 else -1
                    spread_open = 6.0 + 34.0 * min(1.0, prog_d * 1.8)
                    reach_l = int(28 + 68 * min(1.0, prog_d * 1.6))
                    pts_outer = [
                        (sx_c + df * 6, sy_d_0 := sy_c - 6),
                        (sx_c + df * reach_l, sy_c - int(spread_open)),
                        (sx_c + df * (reach_l + 14), sy_c),
                        (sx_c + df * reach_l, sy_c + int(spread_open)),
                        (sx_c + df * 6, sy_c + 6),
                    ]
                    tmp_ds = pygame.Surface((220, 140), pygame.SRCALPHA)
                    off_x, off_y = 60, 70
                    rel_pts = [(px - sx_c + off_x, py - sy_c + off_y) for px, py in pts_outer]
                    pygame.draw.polygon(tmp_ds, (158, 52, 245, alpha_d), rel_pts)
                    pygame.draw.lines(tmp_ds, (238, 195, 255, alpha_d), False, rel_pts[1:4], 3)
                    surf.blit(tmp_ds, (sx_c - off_x, sy_c - off_y))

        if getattr(self, "_active_megumi_toads", None):
            for td_st in self._active_megumi_toads:
                tx_s = int(td_st["x"] - cam)
                ty_s = int(td_st["y"])
                tng_x = int(td_st.get("tongue_x", td_st["x"]) - cam)
                tng_y = int(td_st.get("tongue_y", td_st["y"]))
                t_pts = []
                for seg_i in range(9):
                    u_s = seg_i / 8.0
                    px_t = int(tx_s + (tng_x - tx_s) * u_s)
                    py_t = int(ty_s + (tng_y - ty_s) * u_s + math.sin(u_s * math.pi * 2.0 + td_st.get('tongue_len', 0.0) * 0.14) * 3.5 * math.sin(u_s * math.pi))
                    t_pts.append((px_t, py_t))
                if len(t_pts) >= 2:
                    pygame.draw.lines(surf, (186, 78, 128), False, t_pts, 10)
                    pygame.draw.lines(surf, (248, 152, 192), False, t_pts, 5)
                pygame.draw.circle(surf, (255, 196, 220), (tng_x, tng_y), 5)
                pygame.draw.ellipse(surf, (88, 138, 46), (tx_s - 22, ty_s - 14, 44, 28))
                pygame.draw.circle(surf, (244, 248, 255), (tx_s + 8, ty_s - 12), 6)
                pygame.draw.circle(surf, (18, 22, 28), (tx_s + 10, ty_s - 12), 3)
        if getattr(self, 'naruto_kid_clones', None):
            if not hasattr(self, '_naruto_kid_clone_cache'):
                try:
                    from characters.naruto_kid import build as _build_nk_clone
                    import sprites as _sp_nk
                    _nk_d = _build_nk_clone()
                    self._naruto_kid_clone_cache = {}
                    for _sl in ("lp", "lk", "f_lp", "f_lk", "hv", "cr_hv"):
                        _klist = _nk_d.poses.get(_sl) or _sp_nk.ATTACKS.get(_sp_nk.pose_key_for(_nk_d.moves[_sl]))
                        _p_mid = _sp_nk.sample(_klist, 0.55)
                        _s_r = _sp_nk.render_pose(_nk_d.rig, _p_mid)
                        self._naruto_kid_clone_cache[(_sl, 1)] = _s_r
                        self._naruto_kid_clone_cache[(_sl, -1)] = pygame.transform.flip(_s_r, True, False)
                except Exception:
                    self._naruto_kid_clone_cache = {}
            combo_seq_nk = ("lp", "f_lp", "lk", "f_lk", "hv", "cr_hv")
            for cx_nk, cy_nk, dir_nk, l_nk, m_nk in self.naruto_kid_clones:
                prog_nk = 1.0 - (l_nk / max(0.01, m_nk))
                sl_cur = combo_seq_nk[min(len(combo_seq_nk) - 1, int(prog_nk * len(combo_seq_nk)))]
                spr_nkc = self._naruto_kid_clone_cache.get((sl_cur, 1 if dir_nk >= 0 else -1))
                if spr_nkc is not None:
                    tmp_nkc = spr_nkc.copy()
                    alpha_nkc = max(140, min(255, int(255 * min(1.0, (l_nk / max(0.01, m_nk)) * 2.5))))
                    tmp_nkc.set_alpha(alpha_nkc)
                    surf.blit(tmp_nkc, (int(cx_nk - cam) - tmp_nkc.get_width() // 2, int(cy_nk) - GY))
        if getattr(self, 'sage_clones', None):
            if not hasattr(self, '_sage_clone_cache'):
                try:
                    from characters.naruto_sage import build as _build_sg_clone
                    import sprites as _sp_sg
                    _sg_d = _build_sg_clone()
                    self._sage_clone_cache = {}
                    for _sl in ("lp", "lk", "f_lp", "f_lk", "hv", "cr_lk", "cr_hv", "air_lk", "ult", "f_ult"):
                        _klist = _sg_d.poses.get(_sl) or _sp_sg.ATTACKS.get(_sp_sg.pose_key_for(_sg_d.moves[_sl]))
                        _p_mid = _sp_sg.sample(_klist, 0.55)
                        _s_r = _sp_sg.render_pose(_sg_d.rig, _p_mid)
                        self._sage_clone_cache[(_sl, 1)] = _s_r
                        self._sage_clone_cache[(_sl, -1)] = pygame.transform.flip(_s_r, True, False)
                except Exception:
                    self._sage_clone_cache = {}
            for cx_s, cy_s, dir_s, p_sl_s, l_s, m_s in self.sage_clones:
                spr_sc = self._sage_clone_cache.get((p_sl_s, 1 if dir_s >= 0 else -1))
                if spr_sc is not None:
                    tmp_sc = spr_sc.copy()
                    alpha_sc = max(65, min(235, int(235 * (l_s / max(0.01, m_s)))))
                    tmp_sc.set_alpha(alpha_sc)
                    surf.blit(tmp_sc, (int(cx_s - cam) - tmp_sc.get_width() // 2, int(cy_s) - GY))
        if getattr(self, 'naruto_clones', None):
            if not hasattr(self, '_naruto_clone_cache'):
                try:
                    from characters.naruto import build as _build_nr_clone
                    import sprites as _sp_nr
                    _nr_d = _build_nr_clone()
                    self._naruto_clone_cache = {}
                    for _sl in ("lp", "lk", "f_lp", "f_lk", "hv", "cr_lk"):
                        _klist = _nr_d.poses.get(_sl) or _sp_nr.ATTACKS.get(_sp_nr.pose_key_for(_nr_d.moves[_sl]))
                        _p_mid = _sp_nr.sample(_klist, 0.55)
                        _s_r = _sp_nr.render_pose(_nr_d.rig, _p_mid)
                        self._naruto_clone_cache[(_sl, 1)] = _s_r
                        self._naruto_clone_cache[(_sl, -1)] = pygame.transform.flip(_s_r, True, False)
                except Exception:
                    self._naruto_clone_cache = {}
            for cx_n, cy_n, dir_n, p_sl, l_n, m_n in self.naruto_clones:
                spr_c = self._naruto_clone_cache.get((p_sl, 1 if dir_n >= 0 else -1))
                if spr_c is not None:
                    tmp_c = spr_c.copy()
                    alpha_c = max(60, min(235, int(235 * (l_n / max(0.01, m_n)))))
                    tmp_c.set_alpha(alpha_c)
                    surf.blit(tmp_c, (int(cx_n - cam) - tmp_c.get_width() // 2, int(cy_n) - GY))
        for gx_k, gy_k, gdir_k, gl_k, gm_k in getattr(self, 'gamakichi_summons', []):
            sx_g = int(gx_k - cam)
            sy_g = int(gy_k)
            jump_off = int(math.sin((1.0 - gl_k / max(0.01, gm_k)) * math.pi) * 26)
            by_g = sy_g - 22 - jump_off
            pygame.draw.ellipse(surf, (218, 86, 46), (sx_g - 18, by_g - 14, 36, 26))
            pygame.draw.ellipse(surf, (244, 168, 112), (sx_g - 12, by_g - 6, 24, 14))
            pygame.draw.rect(surf, (46, 62, 112), (sx_g - 15, by_g - 3, 30, 5))
            eye_x = sx_g + (8 if gdir_k >= 0 else -8)
            pygame.draw.circle(surf, (255, 224, 68), (eye_x, by_g - 13), 5)
            pygame.draw.circle(surf, (24, 24, 32), (eye_x + (1 if gdir_k >= 0 else -1), by_g - 13), 2)
        for lx_k, ly_k, l_k, m_k in getattr(self, 'kawarimi_logs', []):
            sx_l = int(lx_k - cam)
            sy_l = int(ly_k)
            pygame.draw.rect(surf, (88, 52, 28), (sx_l - 8, sy_l - 26, 16, 26))
            pygame.draw.rect(surf, (124, 78, 44), (sx_l - 6, sy_l - 24, 12, 22))
            pygame.draw.ellipse(surf, (216, 182, 134), (sx_l - 8, sy_l - 29, 16, 6))
            pygame.draw.ellipse(surf, (148, 104, 62), (sx_l - 5, sy_l - 28, 10, 4), 1)
        for cx_a, cy_a, dir_a, l_a, m_a in getattr(self, 'aizen_illusion_clones', []):
            vis_a = max(0.0, min(1.0, l_a / max(0.01, m_a)))
            sx_a = int(cx_a - cam)
            sy_a = int(cy_a)
            pygame.draw.ellipse(surf, (135, 75, 235), (sx_a - 14, sy_a - 54, 28, 52), 2)
            pygame.draw.circle(surf, (175, 125, 255), (sx_a, sy_a - 60), 7, 2)
            pygame.draw.line(surf, (95, 215, 255), (sx_a - 16, sy_a - 28), (sx_a + 16, sy_a - 28), max(1, int(2 * vis_a)))
        for surface, x, y, life, mx in self.ghosts:
            surface.set_alpha(int(120 * life / mx))
            surf.blit(surface, (int(x - cam) - surface.get_width() // 2, int(y) - GY))

    def draw_front(self, surf, cam):
        from renders.luffy_stardust_fx import impact
        for x,y,age,life,direction,slot,final,seed in self.luffy_stardust_hits:
            impact(surf,x-cam,y,age/life,direction,slot,final,seed)
        from renders.tanjiro_render import hit_impact as tan_hit
        from renders.zenitsu_render import hit_impact as zen_hit, dash_path
        from renders.kaigaku_render import hit_impact as kai_hit, dash_path as kai_dash
        from renders.inosuke_render import hit_impact as ino_hit, dash_path as ino_dash_path
        from renders.nezuko_render import hit_impact as nez_hit
        from renders.tomioka_render import hit_impact as tomi_hit
        from renders.shinobu_render import hit_impact as shin_hit
        from renders.gyutaro_render import hit_impact as gyt_hit
        from renders.gyokko_render import hit_impact as gy_hit
        from renders.hantengu_render import hit_impact as ht_hit
        from renders.akaza_render import hit_impact as akaza_hit
        from renders.douma_render import hit_impact as ice_hit
        from renders.kokushibo_render import hit_impact as moon_hit
        from renders.yoriichi_render import hit_impact as sun_hit
        from renders.obanai_render import hit_impact as snake_hit
        from renders.sanemi_render import hit_impact as wind_hit
        from renders.gyomei_render import hit_impact as stone_hit
        from renders.mitsuri_render import hit_impact as love_hit
        from renders.tokito_render import hit_impact as mist_hit
        from renders.uzui_render import hit_impact as uz_hit
        from renders.rengoku_render import hit_impact as ren_hit
        for x0,x1,y,age,life,style,seed in self.zen_dashes:
            if str(style).startswith("ino_"):
                ino_dash_path(surf,x0-cam,x1-cam,y,age,life,style,seed)
            elif str(style).startswith("kai_"):
                kai_dash(surf,x0-cam,x1-cam,y,age,life,style,seed)
            else:
                dash_path(surf,x0-cam,x1-cam,y,age,life,style,seed)
        for x,y,age,life,direction,style,heavy,seed in self.tanjiro_hits:
            (gyt_hit if str(style).startswith("gyutaro_") else gy_hit if str(style).startswith("gyokko_") else ht_hit if str(style).startswith("hantengu_") else akaza_hit if str(style).startswith("akaza_") else ice_hit if str(style).startswith("douma_") else moon_hit if str(style).startswith("moon_") else sun_hit if str(style).startswith("sun_") else snake_hit if str(style).startswith("snake_") else wind_hit if str(style).startswith("wind_") else stone_hit if str(style).startswith("stone_") else love_hit if str(style).startswith("love_") else mist_hit if str(style).startswith("mist_") else uz_hit if str(style).startswith("uz_") else ren_hit if str(style).startswith("ren_") else nez_hit if str(style).startswith("nez_") else shin_hit if str(style).startswith("shin_") else tomi_hit if str(style).startswith("tomi_") else ino_hit if str(style).startswith("ino_") else kai_hit if str(style).startswith("kai_") else zen_hit if str(style).startswith("zen_") else tan_hit)(surf,x-cam,y,age,life,direction,style,heavy,seed)
        from renders.lee_fx import impact as lee_impact
        for x,y,age,life,direction,final in self.lee_hits:lee_impact(surf,x-cam,y,age,life,direction,final)
        from renders.sasuke_kid_video import impact as sasuke_impact
        for x,y,age,life,heavy,direction,style,final in self.sasuke_video_hits:sasuke_impact(surf,x-cam,y,age,life,heavy,direction,style,final)
        from renders.sakura_render import impact as sakura_impact
        for x,y,age,life,heavy,direction,style,final in self.sakura_hits:sakura_impact(surf,x-cam,y,age,life,heavy,direction,style,final)
        from renders.orochimaru_render import impact as oro_impact
        for x,y,age,life,heavy,direction,style,final in self.orochimaru_hits:oro_impact(surf,x-cam,y,age,life,heavy,direction,style,final)
        from renders.rukia_ice import impact as rukia_impact
        for x,y,age,life,heavy,direction in self.rukia_hits:rukia_impact(surf,x-cam,y,age,life,heavy,direction)
        from renders.shisui_render import impact as shisui_impact
        for x,y,age,life,heavy,direction,style,final in self.shisui_hits:shisui_impact(surf,x-cam,y,age,life,heavy,direction,style,final)
        from renders.itachi_video_render import impact as itachi_impact
        for x,y,age,life,heavy,direction,style,final in self.itachi_hits:itachi_impact(surf,x-cam,y,age,life,heavy,direction,style,final)
        from renders.shikamaru_render import impact as shikamaru_impact
        for x,y,age,life,heavy,direction,style,final in self.shikamaru_hits:shikamaru_impact(surf,x-cam,y,age,life,heavy,direction,style,final)
        from renders.tsunade_render import impact as tsunade_impact
        for x,y,age,life,heavy,direction,style,final in self.tsunade_hits:tsunade_impact(surf,x-cam,y,age,life,heavy,direction,style,final)
        from renders.sasuke_cs2_render import impact as sasuke_cs2_impact
        for x,y,age,life,heavy,direction,style,final in getattr(self,'sasuke_cs2_hits',[]):sasuke_cs2_impact(surf,x-cam,y,age,life,heavy,direction,style,final)
        from renders.naruto_kid_render import impact as nk_impact
        for x,y,age,life,heavy,direction,style,final in self.nk_video_hits:nk_impact(surf,x-cam,y,age,life,heavy,direction,style,final)
        from renders.naruto_one_tail_render import impact as nk1_impact
        for x,y,age,life,heavy,direction,style,final in self.nk1_video_hits:nk1_impact(surf,x-cam,y,age,life,heavy,direction,style,final)
        from renders.diavolo_render import impact as diavolo_impact
        for x,y,age,life,heavy,direction in self.diavolo_hits:diavolo_impact(surf,x-cam,y,age,life,heavy,direction)
        from renders.kira_render import impact as kira_impact
        for x,y,age,life,heavy,direction in self.kira_hits:kira_impact(surf,x-cam,y,age,life,heavy,direction)
        from renders.valentine_render import impact as valentine_impact
        for x,y,age,life,heavy,direction in self.valentine_hits:valentine_impact(surf,x-cam,y,age,life,heavy,direction)
        from renders.josuke_render import impact as diamond_impact
        for x,y,age,life,heavy,direction in self.josuke_hits:diamond_impact(surf,x-cam,y,age,life,heavy,direction)
        from renders.jotaro_render import impact
        for x,y,age,life,heavy,direction in self.jotaro_hits:impact(surf,x-cam,y,age,life,heavy,direction)
        from renders.jonathan_render import impact as jon_impact
        for x,y,age,life,style,heavy,direction in self.jonathan_hits:jon_impact(surf,x-cam,y,age,life,style,heavy,direction)
        from renders.minato_render import teleport_trail
        for x0,x1,y,life in self.minato_trails:
            teleport_trail(surf,x0-cam,x1-cam,y,life/.20)
        for x0_m, x1_m, y_m, dir_m, l_m, m_m in getattr(self, 'mui_trails', []):
            k_m = max(0.0, min(1.0, l_m / max(0.01, m_m)))
            sx_a = int(x0_m - cam)
            sx_b = int(x1_m - cam)
            sy_m = int(y_m)
            for off_y, th_m, col_m in ((-12, 3, (65, 165, 255)), (0, 5, (110, 210, 255)), (12, 3, (195, 242, 255))):
                if k_m > 0.15:
                    pygame.draw.line(surf, col_m, (sx_a, sy_m + off_y), (sx_b, sy_m + off_y), max(1, int(round(th_m * k_m))))
        for r in self.rings:
            try:
                t = r[2] / 0.35
                rad = min(600, max(0, int(r[3] * t)))
                if rad > 1:
                    pygame.draw.circle(surf, r[4], (int(r[0] - cam), int(r[1])), rad, min(4, rad))
            except Exception:
                pass
        for nb in getattr(self, "nue_stun_bolts", []):
            if len(nb) >= 2:
                pts = nb[0]
                col = nb[3] if len(nb) > 3 else (175, 72, 255)
                width = nb[4] if len(nb) > 4 else 3
                spts = [(int(px - cam), int(py)) for px, py in pts]
                if len(spts) >= 2:
                    pygame.draw.lines(surf, col, False, spts, max(2, width + 1))
                    pygame.draw.lines(surf, (246, 226, 255), False, spts, max(1, width - 1))
        for pts, life, mx, col, width in self.deku_bolts:
            spts = [(int(px - cam), int(py)) for px, py in pts]
            if len(spts) >= 2:
                pygame.draw.lines(surf, col, False, spts, width + 1)
                pygame.draw.lines(surf, (230, 255, 240), False, spts, max(1, width - 1))
        for wx, wy, vx, vy, ln, life, mx, col, width in self.deku_winds:
            k = life / mx
            cur_ln = ln * (0.4 + 0.6 * k)
            sgn = 1 if vx >= 0 else -1
            x0, y0 = int(wx - cam), int(wy)
            x1, y1 = int(wx - sgn * cur_ln - cam), int(wy - vy * 0.04)
            pygame.draw.line(surf, col, (x0, y0), (x1, y1), width)
            if k > 0.45:
                pygame.draw.line(surf, (245, 255, 250), (x0, y0), (int((x0 + x1) * 0.5), int((y0 + y1) * 0.5)), 1)
        for bx,by,bd,style,age,life in self.adam_bursts:
            k = age/life
            x,y = int(bx-cam),int(by)
            if style == "green":
                for n in range(4):
                    r = 25 + n*8 + int(k*15)
                    # Arcos verdes/brancos em leque, como a rajada à distância do vídeo.
                    points = [(x+bd*int(math.cos(-1.15+i*0.23+n*0.11)*r),
                               y+int(math.sin(-1.15+i*0.23+n*0.11)*r)) for i in range(11)]
                    pygame.draw.lines(surf,(22,176,73),False,points,6)
                    pygame.draw.lines(surf,(120,255,125),False,points,4)
                    pygame.draw.lines(surf,(248,255,239),False,points,2)
                continue
            big = style in ("red","blue")
            r = (66 if big else 29 if style=="gold" else 21)*(0.5+0.8*k)
            outer,inner = ((235,32,20),(255,95,55)) if style=="red" else ((56,139,255),(173,225,255)) if style=="blue" else ((255,112,24),(255,213,83))
            # Explosão estrelada com pontas alongadas e centro branco.
            for n in range(12 if big else 8):
                angle=n*math.tau/(12 if big else 8) + 0.27 + k*0.6
                length=r*(1.0 if n%2==0 else 0.55)*(1.0-k*0.55)
                if style=="blue" and math.sin(angle)<0: length*=1.8
                if style=="red" and math.cos(angle)*bd>0: length*=1.5
                tip=(int(x+math.cos(angle)*length),int(y+math.sin(angle)*length))
                q1=(int(x+math.cos(angle+1.57)*r*0.13),int(y+math.sin(angle+1.57)*r*0.13))
                q2=(int(x+math.cos(angle-1.57)*r*0.13),int(y+math.sin(angle-1.57)*r*0.13))
                pygame.draw.polygon(surf,outer,[q1,tip,q2])
                pygame.draw.line(surf,inner,(x,y),tip,2 if big else 1)
            if k<0.72:
                pygame.draw.circle(surf,inner,(x,y),max(2,int(r*0.29*(1-k))))
                pygame.draw.circle(surf,(255,255,248),(x,y),max(1,int(r*0.16*(1-k))))
        # Rastros e punhos do Adão usam coordenadas do mundo, como os impactos.
        for ai in getattr(self, "adam_afterimages", ()):
            ax, ay, adir, acol, alife, amax = ai
            ak = max(0.0, min(1.0, alife / max(0.01, amax)))
            sx = int(ax - cam)
            sy = int(ay)
            arm_w = max(7, int(11 * ak))
            fist_r = max(6, int(9 * ak))
            p_sh = (sx - adir * 8, sy - 52)
            p_el = (sx + adir * 10, sy - 56)
            p_hd = (sx + adir * 31, sy - 50)
            # Contorno escuro + preenchimento de pele totalmente opaco.
            pygame.draw.line(surf, (28, 22, 20), p_sh, p_el, arm_w + 4)
            pygame.draw.line(surf, (244, 224, 212), p_sh, p_el, arm_w)
            pygame.draw.line(surf, (28, 22, 20), p_el, p_hd, arm_w + 4)
            pygame.draw.line(surf, (244, 224, 212), p_el, p_hd, arm_w)
            pygame.draw.circle(surf, (28, 22, 20), p_hd, fist_r + 2)
            pygame.draw.circle(surf, (244, 224, 212), p_hd, fist_r)
            pygame.draw.line(surf, (255, 250, 240), (p_hd[0] - adir * 3, p_hd[1] - 3),
                             (p_hd[0] + adir * 3, p_hd[1] - 3), 2)
        for tr in getattr(self, "adam_trails", ()):
            x0, y0, x1, y1, tcol, tw, tlife, tmax = tr
            tk = max(0.0, min(1.0, tlife / max(0.01, tmax)))
            pygame.draw.line(surf, tcol, (int(x0 - cam), int(y0)), (int(x1 - cam), int(y1)), max(1, int(tw * tk + 1)))
        for s in self.sparks:
            self._draw_spark(surf, s, cam)
        for p in self.parts:
            k = p[4] / p[5]
            sz = max(1, int(p[7] * (0.6 + k * 0.6)))
            pygame.draw.rect(surf, p[6], (int(p[0] - cam), int(p[1]), sz, sz))

        wf_t = getattr(self, "mih_white_fade", 0.0)
        if wf_t > 0.0:
            # Fade in rápido (2.0 -> 1.75), branco puro por ~1.5s, e fade out suave (0.35 -> 0.0) = ~2s no total
            if wf_t > 1.75:
                a_frac = (2.0 - wf_t) / 0.25
            elif wf_t < 0.35:
                a_frac = wf_t / 0.35
            else:
                a_frac = 1.0
            alpha_w = max(0, min(255, int(255 * max(0.0, min(1.0, a_frac)))))
            if alpha_w > 0:
                ov_w = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
                ov_w.fill((255, 255, 255, alpha_w))
                surf.blit(ov_w, (0, 0))

    def _draw_spark(self, surf, s, cam):
        x, y, t, kind, rot, blocked = s
        k = t / 0.22
        x = int(x - cam)
        y = int(y)
        if blocked:
            r = int(5 + 12 * k)
            pygame.draw.circle(surf, (170, 220, 255), (x, y), r, 2)
            pygame.draw.circle(surf, (255, 255, 255), (x, y), max(1, int(r * 0.4)))
            return
        c0, c1, size, _ = SPARK[kind]
        rays = 8
        r_out = size * (0.5 + k)
        r_in = size * 0.25 * (1.0 - k)
        for i in range(rays):
            a = rot + i * math.tau / rays
            ln = r_out * (1.0 if i % 2 == 0 else 0.55)
            pygame.draw.line(surf, c1, (x + math.cos(a) * r_in, y + math.sin(a) * r_in),
                             (x + math.cos(a) * ln, y + math.sin(a) * ln), 3 if i % 2 == 0 else 2)
        if k < 0.6:
            pygame.draw.circle(surf, c0, (x, y), max(1, int(size * 0.45 * (1 - k))))

    def draw_sukuna_domain_bg(self, surf, t):
        if self.sukuna_domain_timer > 0:
            from renders.malevolent_shrine import draw
            draw(surf, t, min(1.0, self.sukuna_domain_timer / 0.25))

    def draw_unlimited_void_bg(self, surf, t):
        if self.void_timer <= 0:
            return
        from renders.gojo_render import unlimited_void
        unlimited_void(surf, t, self.void_timer, self.void_elapsed)

    def apply_time_stop_filter(self, surf, cam=0):
        if self.time_stop_timer <= 0.0:
            return
        try:
            w, h = surf.get_size()
            elapsed = max(0.0, self.time_stop_max - self.time_stop_timer)
            if self.jotaro_time_stop:
                from renders.jotaro_render import time_stop_visual
                x, y = self.jotaro_time_origin
                time_stop_visual(surf, x-cam, y, elapsed, self.time_stop_timer)
                return
            if self.dio_time_stop:
                from renders.dio_render import time_stop_visual
                x,y = self.jotaro_time_origin
                time_stop_visual(surf,elapsed,self.time_stop_timer,x-cam,y)
                return
            if elapsed < 0.6:
                # Efeito de cores invertidas apenas nos primeiros 0,6s (em 1/2 resolução para manter FPS alto)
                hw, hh = max(1, w // 2), max(1, h // 2)
                half = pygame.transform.scale(surf, (hw, hh))
                inv_half = pygame.Surface((hw, hh))
                inv_half.fill((255, 255, 255))
                inv_half.blit(half, (0, 0), special_flags=pygame.BLEND_RGB_SUB)
                surf.blit(pygame.transform.scale(inv_half, (w, h)), (0, 0))
            # No restante dos 5 segundos, mantém o jogo um pouquinho mais escurecido
            dim = pygame.Surface((w, h), pygame.SRCALPHA)
            dim.fill((8, 6, 16, 62))
            surf.blit(dim, (0, 0))
        except Exception:
            pass

    def apply_tsukuyomi_filter(self, surf):
        if self.tsukuyomi_timer <= 0.0:
            return
        try:
            w, h = surf.get_size()
            inv = pygame.Surface((w, h))
            inv.fill((255, 255, 255))
            inv.blit(surf, (0, 0), special_flags=pygame.BLEND_RGB_SUB)
            surf.blit(inv, (0, 0))
        except Exception:
            pass


    def draw_tsukuyomi_crucifixion(self, surf, fx_world, fy_world, cam, t):
        if self.tsukuyomi_timer <= 0.0:
            return
        cx = int(fx_world - cam)
        cy = int(fy_world - 44)
        # Cruz sombria com contorno vermelho/roxo do Tsukuyomi envolvendo o adversário imóvel
        v_top = max(8, cy - 58)
        v_bot = min(INTERNAL_H - 6, cy + 48)
        h_left = cx - 34
        h_right = cx + 34
        h_y = cy - 18
        pygame.draw.line(surf, (155, 25, 45), (cx, v_top), (cx, v_bot), 10)
        pygame.draw.line(surf, (14, 10, 18), (cx, v_top), (cx, v_bot), 6)
        pygame.draw.line(surf, (155, 25, 45), (h_left, h_y), (h_right, h_y), 9)
        pygame.draw.line(surf, (14, 10, 18), (h_left, h_y), (h_right, h_y), 5)
        # Correntes / estacas prendendo o adversário à cruz
        for wx, wy in ((cx, h_y), (h_left + 8, h_y), (h_right - 8, h_y), (cx, cy + 16)):
            pygame.draw.circle(surf, (235, 55, 75), (wx, wy), 4)
            pygame.draw.circle(surf, (18, 12, 22), (wx, wy), 2)

    def draw_overlay(self, surf):
        if getattr(self, 'aizen_glass_shatter_timer', 0.0) > 0.0:
            gk = min(1.0, self.aizen_glass_shatter_timer / 1.15)
            ox_g, oy_g = getattr(self, 'aizen_glass_origin', (INTERNAL_W // 2, INTERNAL_H // 2))
            cam_shift = float(getattr(self, 'last_cam_x', 0.0))
            screen_x = int(ox_g - cam_shift)
            cx_g = max(48, min(INTERNAL_W - 48, screen_x))
            cy_g = max(48, min(INTERNAL_H - 48, int(oy_g)))
            for k_cr in range(14):
                ang_g = k_cr * (math.tau / 14.0) + 0.12 * math.sin(k_cr * 2.1)
                rad_g = int((95 + (k_cr % 4) * 58) * (1.15 - 0.25 * gk))
                mx_g = cx_g + int(math.cos(ang_g + 0.18) * (rad_g * 0.52))
                my_g = cy_g + int(math.sin(ang_g + 0.18) * (rad_g * 0.52))
                ex_g = cx_g + int(math.cos(ang_g) * rad_g)
                ey_g = cy_g + int(math.sin(ang_g) * rad_g)
                pygame.draw.line(surf, (155, 225, 255), (cx_g, cy_g), (mx_g, my_g), max(1, int(3 * gk)))
                pygame.draw.line(surf, (245, 252, 255), (mx_g, my_g), (ex_g, ey_g), max(1, int(2 * gk)))
            for k_rg, r_ring in enumerate((34, 78, 132)):
                pts_rg = []
                for v_i in range(10):
                    a_v = v_i * (math.tau / 10.0) + k_rg * 0.35
                    jr_v = r_ring + ((v_i * 11 + k_rg * 7) % 15) - 7
                    pts_rg.append((cx_g + int(math.cos(a_v) * jr_v), cy_g + int(math.sin(a_v) * jr_v)))
                if len(pts_rg) >= 3:
                    pygame.draw.lines(surf, (225, 246, 255), True, pts_rg, max(1, int(2 * gk)))
        if self.kageyoshi_dark > 0:
            kd = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
            kd.fill((8, 4, 18, int(min(1.0, self.kageyoshi_dark) * 205)))
            surf.blit(kd, (0, 0))
        if self.dark > 0:
            d = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
            d.fill((0, 0, 20, int(min(1.0, self.dark / 0.45) * 130)))
            surf.blit(d, (0, 0))
        if getattr(self, "lanza_fade_timer", 0.0) > 0.0:
            dur_l = max(0.01, float(getattr(self, "lanza_fade_dur", 0.95)))
            elapsed_l = dur_l - self.lanza_fade_timer
            fade_in_t = 0.16
            if elapsed_l < fade_in_t:
                alpha_f = elapsed_l / fade_in_t
            else:
                alpha_f = max(0.0, (dur_l - elapsed_l) / max(0.01, dur_l - fade_in_t))
            ov_l = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
            ov_l.fill((224, 255, 234, int(min(1.0, alpha_f) * 245)))
            surf.blit(ov_l, (0, 0))
        if self.flash > 0:
            f = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
            f.fill(self.flash_color + (int(min(1.0, self.flash) * 200),))
            surf.blit(f, (0, 0))


def draw_projectile(surf, p, cam, t):
    if p.data.name.startswith("mirio:"):
        from renders.mirio_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("kirishima:"):
        from renders.kirishima_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("sukuna_itadori:"):
        from renders.sukuna_itadori_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("sukuna_shinjuku:"):
        from renders.sukuna_shinjuku_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("chad:"):
        from renders.chad_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("tokoyami:"):
        from renders.tokoyami_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("shigaraki:"):
        from renders.shigaraki_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("uraraka:"):
        from renders.uraraka_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("power:"):
        from renders.power_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("matsumoto:"):
        from renders.matsumoto_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("shanks:"):
        from renders.shanks_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("saber:"):
        from renders.saber_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("gilgamesh:"):
        from renders.gilgamesh_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("roger:"):
        from renders.roger_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("zeus:"):
        from renders.zeus_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("qin:"):
        from renders.qin_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("tesla:"):
        from renders.tesla_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("kizaru:"):
        from renders.kizaru_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("jogo:"):
        from renders.jogo_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("endeavor:"):
        from renders.endeavor_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("dabi:"):
        from renders.dabi_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("all_might:"):
        from renders.all_might_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("bakugo:"):
        from renders.bakugo_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("shoto_new:"):
        from renders.shoto_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("deku_new:"):
        from renders.deku_new_fx import projectile
        projectile(surf,p,cam,t)
        return
    if p.data.name.startswith("kaneki:"):
        from renders.kaneki_fx import projectile
        projectile(surf,p,cam,t)
        return
    # Dispatch Re:Zero effects directly instead of scanning legacy renderers.
    if p.data.name.startswith('subaru:'):
        from renders.subaru_render import projectile as draw_subaru
        draw_subaru(surf, p, cam, t)
        return
    if p.data.name.startswith('david:'):
        from renders.david_render import projectile as draw_david
        draw_david(surf, p, cam, t)
        return
    from renders.hinata_shoyo_fx import projectile as haikyuu_projectile
    if haikyuu_projectile(surf,p,cam,t):return
    from renders.naruto_adult_fx import projectile as adult_projectile
    if adult_projectile(surf,p,cam,t):return
    from renders.rukia_ice import projectile as rukia_projectile
    if rukia_projectile(surf,p,cam,t):return
    from renders.sasuke_kid_video import projectile as sasuke_projectile
    if sasuke_projectile(surf,p,cam,t):return
    from renders.sasuke_cs2_render import projectile as sasuke_cs2_projectile
    if sasuke_cs2_projectile(surf,p,cam,t):return
    from renders.nezuko_render import projectile as draw_nezuko
    if draw_nezuko(surf,p,cam,t):return
    from renders.gojo_render import projectile as draw_gojo
    if draw_gojo(surf,p,cam,t):return
    from renders.deidara_render import projectile as draw_deidara
    if draw_deidara(surf,p,cam,t):return
    from renders.guy_render import projectile as draw_guy
    if draw_guy(surf,p,cam,t):return
    from renders.neji_render import projectile as draw_neji
    if draw_neji(surf,p,cam,t):return
    from renders.jiraiya_render import projectile as draw_jiraiya
    if draw_jiraiya(surf,p,cam,t):return
    from renders.dio_render import projectile as draw_dio
    if draw_dio(surf,p,cam,t):return
    from renders.kira_render import projectile as draw_kira
    if draw_kira(surf,p,cam,t):return
    from renders.josuke_render import projectile as draw_josuke
    if draw_josuke(surf,p,cam,t):return
    from renders.joseph_render import projectile as draw_joseph
    if draw_joseph(surf,p,cam,t):return
    from renders.jonathan_render import projectile as draw_jonathan
    if draw_jonathan(surf,p,cam,t):return
    from renders.jotaro_render import projectile as draw_jotaro
    if draw_jotaro(surf,p,cam,t):return
    if getattr(p.data, "chibaku_tensei", False):
        from renders.chibaku_render import draw
        draw(surf, p, cam, t)
        return  # Never reach the generic orb fallback.
    from renders.pain_render import projectile as draw_pain
    if draw_pain(surf,p,cam,t):return
    from renders.gear5_render import projectile as draw_g5
    if draw_g5(surf,p,cam,t):return
    from renders.aizen_tybw_render import projectile as draw_tybw
    if draw_tybw(surf,p,cam,t):return
    from renders.minato_render import projectile as draw_minato
    if draw_minato(surf,p,cam,t):return
    from renders.hashirama_render import projectile as draw_hashirama
    if draw_hashirama(surf,p,cam,t):return
    from renders.kisame_render import projectile as draw_kisame
    if draw_kisame(surf,p,cam,t):return
    from renders.sasori_render import projectile as draw_sasori
    if draw_sasori(surf,p,cam,t):return
    from renders.konan_render import projectile as draw_konan
    if draw_konan(surf,p,cam,t):return
    from renders.orochimaru_render import projectile as draw_orochimaru
    if draw_orochimaru(surf,p,cam,t):return
    from renders.grimmjow_render import projectile as draw_grimmjow
    if draw_grimmjow(surf,p,cam,t):return
    from renders.baryon_render import projectile as draw_baryon
    if draw_baryon(surf,p,cam,t):return
    from renders.six_paths_render import projectile as draw_six
    if draw_six(surf,p,cam,t):return
    from renders.banlight_render import projectile as draw_banlight
    if draw_banlight(surf,p,cam,t):return
    from renders.escanor_render import projectile as draw_esc
    if draw_esc(surf,p,cam,t):return
    from renders.meliodas_render import projectile as draw_mel
    if draw_mel(surf,p,cam,t):return
    from renders.eren_render import projectile as draw_eren
    if draw_eren(surf,p,cam,t):return
    from renders.hitsugaya_render import projectile as draw_hitsugaya
    if draw_hitsugaya(surf,p,cam,t):return
    from renders.yamamoto_render import projectile as draw_yamamoto
    if draw_yamamoto(surf,p,cam,t):return
    from renders.zaraki_render import projectile as draw_zaraki
    if draw_zaraki(surf,p,cam,t):return
    from renders.renji_render import projectile as draw_renji
    if draw_renji(surf,p,cam,t):return
    from renders.yhwach_render import projectile as draw_yhwach
    if draw_yhwach(surf,p,cam,t):return
    from renders.orihime_render import projectile as draw_orihime
    if draw_orihime(surf,p,cam,t):return
    from renders.mayuri_render import projectile as draw_mayuri
    if draw_mayuri(surf,p,cam,t):return
    from renders.urahara_render import projectile as draw_urahara
    if draw_urahara(surf,p,cam,t):return
    from renders.yoruichi_render import projectile as draw_yoruichi
    if draw_yoruichi(surf,p,cam,t):return
    from renders.byakuya_render import projectile as draw_byakuya
    if draw_byakuya(surf,p,cam,t):return
    from renders.ichigo_tybw_video import projectile as draw_tybw_video
    if draw_tybw_video(surf,p,cam,t):return
    from renders.ichigo_rework_render import projectile as draw_ichigo_video
    if draw_ichigo_video(surf,p,cam,t):return
    from renders.ninja_rework_render import projectile as draw_ninja_video
    if draw_ninja_video(surf,p,cam,t):return
    from renders.shisui_render import projectile as draw_shisui
    if draw_shisui(surf,p,cam,t):return
    from renders.kakuzu_render import projectile as draw_kakuzu
    if draw_kakuzu(surf,p,cam,t):return
    from renders.hidan_render import projectile as draw_hidan
    if draw_hidan(surf,p,cam,t):return
    from renders.shikamaru_render import projectile as draw_shikamaru
    if draw_shikamaru(surf,p,cam,t):return
    from renders.itachi_video_render import projectile as draw_itachi
    if draw_itachi(surf,p,cam,t):return
    from renders.tsunade_render import projectile as draw_tsunade
    if draw_tsunade(surf,p,cam,t):return
    from renders.hiruzen_render import projectile as draw_hiruzen
    if draw_hiruzen(surf,p,cam,t):return
    from renders.tobirama_render import projectile as draw_tobirama
    if draw_tobirama(surf,p,cam,t):return
    from renders.gaara_render import projectile as draw_gaara
    if draw_gaara(surf,p,cam,t):return
    from renders.kakashi_render import projectile as draw_kakashi
    if draw_kakashi(surf,p,cam,t):return
    from renders.obito_render import projectile as draw_obito
    if draw_obito(surf,p,cam,t):return
    from renders.madara_render import projectile as draw_madara
    if draw_madara(surf,p,cam,t):return
    from renders.god_duo_render import projectile as draw_gods
    if draw_gods(surf,p,cam,t):
        return
    from renders.mui_render import projectile as draw_mui
    if draw_mui(surf,p,cam,t):
        return
    from renders.megumi_render import projectile as draw_megumi
    if draw_megumi(surf, p, cam, t):
        return
    if getattr(p.data, "megumi_front_kick", False):
        fk_d = 1 if getattr(p, "facing", 1) >= 0 else -1
        pygame.draw.line(tmp, (248, 250, 255, 220), (cx - fk_d * 26, cy + 6), (cx + fk_d * 18, cy - 4), 6)
        import math as _m_tw
        ow_p = getattr(p, "owner", None)
        base_wx = getattr(ow_p, "x", p.x)
        dir_s = 1 if getattr(p, "facing", 1) >= 0 else -1
        ground_scr_y = 316
        ex_pos = int((base_wx - dir_s * 62.0) - cam)
        r_el = 84
        leg_h = 52
        ey_pos = int(ground_scr_y - leg_h - int(r_el * 0.14))

        pink_e = (224, 152, 182)
        pink_dk = (182, 114, 144)
        gold_e = (236, 192, 48)
        crim_e = (186, 36, 48)
        nail_e = (42, 34, 44)

        pygame.draw.lines(surf, pink_e, False, [
            (ex_pos - dir_s * int(r_el * 0.82), ey_pos - int(r_el * 0.12)),
            (ex_pos - dir_s * int(r_el * 1.12), ey_pos - int(r_el * 0.34)),
            (ex_pos - dir_s * int(r_el * 1.04), ey_pos + int(r_el * 0.14)),
        ], 4)
        pygame.draw.ellipse(surf, pink_e, (ex_pos - int(r_el * 0.86), ey_pos - int(r_el * 0.54), int(r_el * 1.48), int(r_el * 0.90)))
        pygame.draw.arc(surf, crim_e, (ex_pos - int(r_el * 0.56), ey_pos - int(r_el * 0.52), int(r_el * 0.74), int(r_el * 0.56)), 0.2, 2.5, 6)

        for lx_o in (-0.54, -0.24, 0.20, 0.46):
            lx_p = ex_pos + int(r_el * lx_o)
            top_l = ey_pos + int(r_el * 0.12)
            bot_l = ground_scr_y
            pygame.draw.rect(surf, pink_e, (lx_p - 8, top_l, 16, max(8, bot_l - top_l)))
            pygame.draw.circle(surf, gold_e, (lx_p, top_l + max(6, (bot_l - top_l) // 2)), 5, 2)
            pygame.draw.circle(surf, nail_e, (lx_p, bot_l - 2), 3)

        hx_e = ex_pos + dir_s * int(r_el * 0.44)
        hy_e = ey_pos - int(r_el * 0.22)
        pygame.draw.ellipse(surf, pink_dk, (hx_e - int(r_el * 0.38), hy_e - int(r_el * 0.34), int(r_el * 0.62), int(r_el * 0.62)))
        pygame.draw.circle(surf, pink_e, (hx_e + dir_s * int(r_el * 0.14), hy_e - 3), int(r_el * 0.36))
        trunk_start = (hx_e + dir_s * int(r_el * 0.28), hy_e + 2)
        trunk_tip = (hx_e + dir_s * int(r_el * 0.76), hy_e + 6)
        pygame.draw.line(surf, pink_e, trunk_start, trunk_tip, 14)
        pygame.draw.line(surf, gold_e, (hx_e + dir_s * int(r_el * 0.56), hy_e + 3), (hx_e + dir_s * int(r_el * 0.66), hy_e + 6), 4)
        pygame.draw.line(surf, (248, 246, 238), (hx_e + dir_s * int(r_el * 0.20), hy_e + 11), (hx_e + dir_s * int(r_el * 0.50), hy_e + 2), 5)

        jx0, jy0 = float(trunk_tip[0] + dir_s * 6), float(trunk_tip[1])
        tgt_wx = getattr(p, "jet_target_x", base_wx + dir_s * 260.0)
        tgt_wy = getattr(p, "jet_target_y", float(ground_scr_y - 34.0))
        tx_scr = float(tgt_wx - cam)
        ty_scr = float(tgt_wy)
        dx_j = tx_scr - jx0
        dy_j = ty_scr - jy0
        full_dist = max(40.0, _m_tw.hypot(dx_j, dy_j))
        reach = min(540.0, full_dist + 28.0)
        ux_j = dx_j / full_dist
        uy_j = dy_j / full_dist
        jx1 = jx0 + ux_j * reach
        jy1 = jy0 + uy_j * reach

        thin_h = int(14 + 2.5 * _m_tw.sin(t * 36.0))
        pygame.draw.line(surf, (32, 128, 236), (int(jx0), int(jy0)), (int(jx1), int(jy1)), thin_h)
        pygame.draw.line(surf, (124, 212, 255), (int(jx0), int(jy0)), (int(jx1), int(jy1)), max(4, thin_h // 2))
        for k_w in range(max(4, int(reach // 42))):
            frac_w = (k_w + 0.5) / max(1, int(reach // 42))
            wx_p = int(jx0 + ux_j * (reach * frac_w) - uy_j * (_m_tw.sin(t * 28.0 + k_w * 1.4) * 4.0))
            wy_p = int(jy0 + uy_j * (reach * frac_w) + ux_j * (_m_tw.sin(t * 28.0 + k_w * 1.4) * 4.0))
            pygame.draw.circle(surf, (238, 252, 255), (wx_p, wy_p), 3)
        pygame.draw.circle(surf, (238, 252, 255), (int(jx1), int(jy1)), 7)
        return

    if "Special Beam Cannon" in getattr(p.data, "name", "") or "Makankosappo" in getattr(p.data, "name", ""):
        import math as _m_mk
        bx = int(p.x - cam)
        by = int(p.y)
        dir_s = 1 if getattr(p, "dir", 1) >= 0 else -1
        beam_len = min(540, max(120, int(getattr(p, "cur_w", 0) or p.data.size[0])))
        end_x = bx + dir_s * beam_len
        # Raio lilás com borda/núcleo brilhante começando exatamente na bolinha amarela
        pygame.draw.line(surf, (135, 52, 225), (bx, by), (end_x, by), 22)
        pygame.draw.line(surf, (186, 108, 255), (bx, by), (end_x, by), 13)
        pygame.draw.line(surf, (245, 225, 255), (bx, by), (end_x, by), 5)
        pts_y1, pts_y2 = [], []
        steps_mk = max(16, beam_len // 10)
        for i_m in range(steps_mk + 1):
            frac_m = i_m / float(steps_mk)
            px_m = bx + dir_s * int(frac_m * beam_len)
            phase_m = frac_m * 14.0 - t * 24.0 * dir_s
            off_y = int(_m_mk.sin(phase_m) * 14.0)
            pts_y1.append((px_m, by + off_y))
            pts_y2.append((px_m, by - off_y))
        if len(pts_y1) >= 2:
            pygame.draw.lines(surf, (255, 212, 52), False, pts_y1, 3)
            pygame.draw.lines(surf, (255, 245, 145), False, pts_y2, 2)
        # Bolinha / brilho amarelo bem marcado no início do Makankosappo
        r_orb = int(15 + 2.5 * _m_mk.sin(t * 32.0))
        pygame.draw.circle(surf, (255, 195, 35), (bx, by), r_orb + 5)
        pygame.draw.circle(surf, (255, 228, 75), (bx, by), r_orb)
        pygame.draw.circle(surf, (255, 255, 220), (bx, by), max(4, r_orb // 2))
        return
    d = p.data
    if getattr(d, "time_stop", False):
        return
    core, glow = d.colors
    w, h = d.size
    x, y = int(p.x - cam), int(p.y)
    flick = 1.0 + 0.10 * math.sin(t * 48 + p.age)
    if p.is_continuous_beam:
        # Rajada contínua gigante: nasce na esfera das mãos (x, y) e se estende por cur_len
        ln = max(16, int(p.cur_len))
        fade = min(1.0, p.life / 12.0)  # afina suavemente nos últimos frames antes de acabar
        hh = max(6, int(h * flick * fade))
        pad = 36
        tmp = pygame.Surface((ln + pad * 2, int(h * 1.9) + pad * 2), pygame.SRCALPHA)
        cy = tmp.get_height() // 2
        sx = pad if p.facing > 0 else tmp.get_width() - pad
        ex = sx + p.facing * ln
        x_left = min(sx, ex)

        # 1) Aura externa ampla da rajada
        outer_h = int(hh * 1.55)
        pygame.draw.rect(tmp, glow + (85,), (x_left, cy - outer_h // 2, ln, outer_h), border_radius=outer_h // 2)
        # 2) Corpo principal colorido da rajada
        mid_h = int(hh * 1.05)
        pygame.draw.rect(tmp, glow + (205,), (x_left, cy - mid_h // 2, ln, mid_h), border_radius=mid_h // 2)
        # 3) Núcleo interno incandescente
        core_h = max(4, int(hh * 0.52))
        pygame.draw.rect(tmp, core + (250,), (x_left, cy - core_h // 2, ln, core_h), border_radius=core_h // 2)

        if getattr(d, "gogeta_bbk_cone", False):
            cone_len = max(24, ln)
            h_start = max(10, int(hh * 0.24))
            h_end = max(36, int(hh * 1.42))
            cone_poly = [
                (sx, cy - h_start),
                (ex, cy - h_end),
                (ex, cy + h_end),
                (sx, cy + h_start),
            ]
            # Camada externa de energia ciano-azulada abrindo em cone
            pygame.draw.polygon(tmp, (45, 165, 245) + (115,), cone_poly)
            # Raios/estrias de energia abrindo dentro do cone
            num_rays = 28
            for r_i in range(num_rays):
                frac_r = (r_i / float(max(1, num_rays - 1))) * 2.0 - 1.0
                ry_end = cy + int(frac_r * h_end * 0.96)
                ry_start = cy + int(frac_r * h_start * 0.85)
                ray_col = (155, 238, 255, 175) if r_i % 2 == 0 else (75, 195, 255, 145)
                pygame.draw.line(tmp, ray_col, (sx, ry_start), (ex, ry_end), 2)
            # Núcleo central abrindo mais suave
            inner_poly = [
                (sx, cy - max(6, h_start // 2)),
                (ex, cy - max(18, int(h_end * 0.56))),
                (ex, cy + max(18, int(h_end * 0.56))),
                (sx, cy + max(6, h_start // 2)),
            ]
            pygame.draw.polygon(tmp, (150, 232, 255) + (125,), inner_poly)
            # Anéis verticais/elípticos de energia azul ao redor da esfera central (como na imagem)
            for ring_idx, (rw_o, rh_o) in enumerate(((16, 86), (26, 118), (38, 142))):
                pul_r = 1.0 + 0.06 * math.sin(t * 24.0 + ring_idx * 1.4)
                erect = pygame.Rect(
                    sx - int(rw_o * pul_r),
                    cy - int(rh_o * pul_r),
                    int(rw_o * 2 * pul_r),
                    int(rh_o * 2 * pul_r),
                )
                pygame.draw.ellipse(tmp, (95, 215, 255, 215 - ring_idx * 35), erect, max(2, 4 - ring_idx))
            # Esfera branca incandescente na origem do cone
            orb_r = max(14, int(hh * 0.42 * flick))
            pygame.draw.circle(tmp, (120, 220, 255, 165), (sx, cy), int(orb_r * 1.38))
            pygame.draw.circle(tmp, (220, 248, 255, 245), (sx, cy), int(orb_r * 1.10))
            pygame.draw.circle(tmp, (255, 255, 255, 255), (sx, cy), orb_r)
            surf.blit(tmp, (x - sx, y - cy))
            return
        if getattr(d, "majin_beam", False):
            mb_h = max(14, int(hh * 0.92))
            pygame.draw.rect(tmp, (245, 92, 168, 185), (x_left, cy - mb_h // 2, ln, mb_h), border_radius=mb_h // 2)
            pygame.draw.rect(tmp, (255, 225, 240, 250), (x_left, cy - max(4, mb_h // 3), ln, max(8, (mb_h * 2) // 3)), border_radius=max(4, mb_h // 3))
            pygame.draw.circle(tmp, (255, 145, 198, 235), (sx, cy), max(8, int(mb_h * 0.72)))
            pygame.draw.circle(tmp, (255, 255, 255, 255), (sx, cy), max(4, int(mb_h * 0.36)))
            surf.blit(tmp, (x - sx, y - cy))
            return
        if getattr(d, "majin_up_kamehameha", False):
            up_h = max(24, int(p.cur_len))
            up_w = max(22, int(w * flick * fade))
            tmp_u = pygame.Surface((up_w + 48, up_h + 48), pygame.SRCALPHA)
            ucx = tmp_u.get_width() // 2
            uby = tmp_u.get_height() - 24
            uty = uby - up_h
            pygame.draw.rect(tmp_u, (242, 108, 178, 150), (ucx - up_w // 2, uty, up_w, up_h), border_radius=up_w // 2)
            pygame.draw.rect(tmp_u, (252, 165, 210, 235), (ucx - max(6, int(up_w * 0.34)), uty, max(12, int(up_w * 0.68)), up_h), border_radius=max(6, int(up_w * 0.34)))
            pygame.draw.rect(tmp_u, (255, 245, 250, 255), (ucx - max(3, int(up_w * 0.16)), uty, max(6, int(up_w * 0.32)), up_h), border_radius=max(3, int(up_w * 0.16)))
            pygame.draw.circle(tmp_u, (255, 145, 200, 240), (ucx, uby), max(8, int(up_w * 0.42)))
            pygame.draw.circle(tmp_u, (255, 255, 255, 255), (ucx, uby), max(4, int(up_w * 0.20)))
            surf.blit(tmp_u, (x - ucx, y - uby))
            return
        if getattr(d, "vegetto_final_kamehameha", False):
            gold_outer = (255, 206, 48, 215)
            gold_arc = (255, 238, 120, 240)
            blue_core = (65, 195, 255, 245)
            white_center = (240, 252, 255, 255)
            pygame.draw.rect(tmp, gold_outer, (x_left, cy - int(hh * 0.68), ln, int(hh * 1.36)), border_radius=max(6, int(hh * 0.68)))
            pygame.draw.rect(tmp, blue_core, (x_left, cy - int(hh * 0.44), ln, int(hh * 0.88)), border_radius=max(4, int(hh * 0.44)))
            pygame.draw.rect(tmp, white_center, (x_left, cy - max(3, int(hh * 0.20)), ln, max(6, int(hh * 0.40))), border_radius=max(3, int(hh * 0.20)))
            pts_g1, pts_g2 = [], []
            steps_fk = max(14, ln // 14)
            for i_fk in range(steps_fk + 1):
                frac_fk = i_fk / float(steps_fk)
                px_fk = sx + p.facing * int(frac_fk * ln)
                off_fk = int(math.sin(frac_fk * 12.0 - t * 26.0 * p.facing) * (hh * 0.48))
                pts_g1.append((px_fk, cy + off_fk))
                pts_g2.append((px_fk, cy - off_fk))
            if len(pts_g1) >= 2:
                pygame.draw.lines(tmp, gold_arc, False, pts_g1, 4)
                pygame.draw.lines(tmp, gold_arc, False, pts_g2, 4)
            pygame.draw.circle(tmp, (255, 214, 58, 235), (sx, cy), max(10, int(hh * 0.68)))
            pygame.draw.circle(tmp, (90, 210, 255, 250), (sx, cy), max(7, int(hh * 0.46)))
            pygame.draw.circle(tmp, (255, 255, 255, 255), (sx, cy), max(4, int(hh * 0.24)))
        if getattr(d, "makankosappo_beam", False):
            # Makankosappo: raio azul mais fino envolvido por ondas espirais vermelhas
            wave_pts_top = []
            wave_pts_bot = []
            seg_step = 10
            num_steps = max(2, ln // seg_step)
            for s_idx in range(num_steps + 1):
                d_cur = min(ln, s_idx * seg_step)
                wx = sx + p.facing * d_cur
                phase_w = (d_cur * 0.055) - (t * 28.0)
                amp_w = max(5, int((hh * 1.15) * fade))
                wy1 = cy + int(math.sin(phase_w) * amp_w)
                wy2 = cy + int(math.sin(phase_w + math.pi) * amp_w)
                wave_pts_top.append((wx, wy1))
                wave_pts_bot.append((wx, wy2))
            if len(wave_pts_top) >= 2:
                pygame.draw.lines(tmp, (225, 32, 52, 235), False, wave_pts_top, max(2, int(round(3.2 * fade))))
                pygame.draw.lines(tmp, (255, 95, 110, 245), False, wave_pts_top, max(1, int(round(1.4 * fade))))
            if len(wave_pts_bot) >= 2:
                pygame.draw.lines(tmp, (225, 32, 52, 235), False, wave_pts_bot, max(2, int(round(3.2 * fade))))
                pygame.draw.lines(tmp, (255, 95, 110, 245), False, wave_pts_bot, max(1, int(round(1.4 * fade))))
            step = 34
            offset = int((t * 560) % step)
            dist = offset
            while dist < ln - 8:
                rx = sx + p.facing * dist
                rw = max(5, int(10 * fade))
                rh = max(10, int(outer_h * 1.45))
                pygame.draw.ellipse(tmp, (235, 38, 58, 215), (rx - rw // 2, cy - rh // 2, rw, rh), 2)
                dist += step
        else:
            # 4) Ondas/anéis de pressão viajando pela rajada contínua
            step = 54
            offset = int((t * 520) % step)
            dist = offset
            while dist < ln - 10:
                rx = sx + p.facing * dist
                rw = max(6, int(14 * fade))
                rh = int(outer_h * 1.12)
                pygame.draw.ellipse(tmp, core + (170,), (rx - rw // 2, cy - rh // 2, rw, rh), 2)
                dist += step

        if getattr(d, "ssj3_gold_aura_beam", False):
            aura_h = int(outer_h * 1.32)
            pygame.draw.rect(tmp, (255, 210, 45, 95), (x_left, cy - aura_h // 2, ln, aura_h), border_radius=aura_h // 2)
            for k_gl in range(6):
                gx_p = x_left + int(((t * 620 + k_gl * 95) % max(12, ln)))
                gy_p = cy + int(math.sin(t * 28.0 + k_gl * 1.7) * (outer_h * 0.65))
                pygame.draw.circle(tmp, (255, 240, 120, 220), (gx_p, gy_p), max(2, int(4 * fade)))
        # 5) Esfera de disparo pulsante nas mãos do personagem (origem)
        r0 = max(6, int(hh * 0.72))
        pygame.draw.circle(tmp, glow + (130,), (sx, cy), int(r0 * 1.35))
        pygame.draw.circle(tmp, glow + (230,), (sx, cy), r0)
        pygame.draw.circle(tmp, core + (255,), (sx, cy), max(3, int(r0 * 0.6)))

        # 6) Cabeça explosiva na ponta da rajada
        r1 = max(6, int(hh * 0.65))
        pygame.draw.circle(tmp, glow + (160,), (ex, cy), int(r1 * 1.25))
        pygame.draw.circle(tmp, core + (245,), (ex, cy), max(3, int(r1 * 0.65)))

        surf.blit(tmp, (x - sx, y - cy))
        return

    pad = 48
    tmp = pygame.Surface((int(w + pad * 2 + 120), int(h + pad * 2 + 90)), pygame.SRCALPHA)
    cx, cy = tmp.get_width() // 2, tmp.get_height() // 2
    if d.kind == "beam":
        tail = int(w * 1.2)
        for i in range(6):
            frac = i / 6.0
            tw = int(tail * (1 - frac * 0.7))
            th = int(h * (0.45 + 0.5 * (1 - frac)) * flick)
            ox = -p.facing * int(frac * tail * 0.5)
            pygame.draw.ellipse(tmp, glow + (40 + i * 6,), (cx - tw // 2 + ox, cy - th // 2, tw, th))
        pygame.draw.ellipse(tmp, glow + (150,), (cx - w // 2, cy - int(h * 0.5 * flick), w, int(h * flick)))
        pygame.draw.ellipse(tmp, core, (cx - int(w * 0.38), cy - int(h * 0.3), int(w * 0.76), int(h * 0.6)))
        if getattr(d, "pucci_gunshot", False):
            dir_g = 1 if p.facing >= 0 else -1
            gl_x = max(36, int(w * 0.45))
            pygame.draw.line(tmp, (255, 185, 45, 165), (cx - dir_g * gl_x, cy), (cx + dir_g * gl_x, cy), 8)
            pygame.draw.line(tmp, (255, 245, 180, 250), (cx - dir_g * int(gl_x * 0.6), cy), (cx + dir_g * gl_x, cy), 4)
            pygame.draw.circle(tmp, (255, 255, 240, 255), (cx + dir_g * gl_x, cy), 4)
        if getattr(d, "cmoon_gravity_crush", False) or getattr(d, "cmoon_gravity_sphere", False):
            pygame.draw.circle(tmp, (95, 215, 130, 145), (cx, cy), max(14, int(max(w, h) * 0.48 * flick)))
            pygame.draw.circle(tmp, (195, 250, 210, 225), (cx, cy), max(8, int(min(w, h) * 0.36)))
            pygame.draw.circle(tmp, (245, 255, 248, 255), (cx, cy), max(4, int(min(w, h) * 0.18)))
        if getattr(d, "mih_speed_wave", False):
            dir_mw = 1 if p.facing >= 0 else -1
            pygame.draw.ellipse(tmp, (215, 235, 255, 155), (cx - w // 2, cy - int(h * 0.55 * flick), w, int(h * 1.1 * flick)))
            pygame.draw.line(tmp, (255, 255, 255, 250), (cx - dir_mw * (w // 2), cy), (cx + dir_mw * (w // 2), cy), 4)
        if getattr(d, "pucci_acid_blast", False):
            pygame.draw.ellipse(tmp, (145, 225, 75, 165), (cx - w // 2, cy - int(h * 0.55 * flick), w, int(h * 1.1 * flick)))
            pygame.draw.ellipse(tmp, (215, 255, 155, 235), (cx - int(w * 0.36), cy - int(h * 0.32), int(w * 0.72), int(h * 0.64)))
            for dr_i in range(-2, 3):
                pygame.draw.circle(tmp, (185, 248, 110, 220), (cx + dr_i * 11, cy + int(math.sin(t * 22.0 + dr_i) * 6)), 4)
        if getattr(d, "pucci_flying_disc", False):
            pygame.draw.ellipse(tmp, (120, 225, 255, 165), (cx - w // 2, cy - h // 2, w, h))
            pygame.draw.ellipse(tmp, (235, 245, 255, 250), (cx - int(w * 0.42), cy - int(h * 0.38), int(w * 0.84), int(h * 0.76)), 3)
            pygame.draw.circle(tmp, (255, 225, 95, 255), (cx, cy), max(3, int(h * 0.22)))
        if getattr(d, "polnareff_rapier_thrust", False):
            dir_pr = 1 if p.facing >= 0 else -1
            rl_p = max(56, int(w * 0.48 * flick))
            p_tail_p = (cx - dir_pr * rl_p, cy)
            p_tip_p = (cx + dir_pr * rl_p, cy)
            pygame.draw.line(tmp, (110, 190, 255, 130), p_tail_p, p_tip_p, 12)
            pygame.draw.line(tmp, (215, 240, 255, 240), p_tail_p, p_tip_p, 6)
            pygame.draw.line(tmp, (255, 255, 255, 255), p_tail_p, p_tip_p, 2)
            hilt_x = cx - dir_pr * int(rl_p * 0.72)
            pygame.draw.ellipse(tmp, (180, 195, 215, 245), (hilt_x - 5, cy - 11, 10, 22), 2)
        if getattr(d, "polnareff_slash_wave", False):
            dir_sw = 1 if p.facing >= 0 else -1
            arc_r = max(24, int(h * 0.48 * flick))
            pts_arc = []
            for k_sw in range(-5, 6):
                ang_sw = (k_sw / 5.0) * 1.15
                ax_s = cx + dir_sw * int(math.cos(ang_sw) * arc_r * 0.85)
                ay_s = cy + int(math.sin(ang_sw) * arc_r)
                pts_arc.append((ax_s, ay_s))
            if len(pts_arc) >= 2:
                pygame.draw.lines(tmp, (115, 195, 255, 175), False, pts_arc, 9)
                pygame.draw.lines(tmp, (240, 250, 255, 250), False, pts_arc, 4)
        if getattr(d, "ulquiorra_lanza", False):
            dir_lz = 1 if p.facing >= 0 else -1
            ll_z = max(72, int(w * 0.48 * flick))
            lw_z = max(5, int(h * 0.22 * flick))
            p_tail = (cx - dir_lz * ll_z, cy)
            p_tip = (cx + dir_lz * ll_z, cy)
            pygame.draw.line(tmp, (42, 228, 128, 120), p_tail, p_tip, lw_z * 2)
            pygame.draw.line(tmp, (110, 252, 174, 245), p_tail, p_tip, lw_z)
            pygame.draw.line(tmp, (245, 255, 250, 255), p_tail, p_tip, max(2, lw_z // 2))
            head_tri = [
                (cx + dir_lz * (ll_z + 16), cy),
                (cx + dir_lz * (ll_z - 8), cy - max(4, int(lw_z * 1.25))),
                (cx + dir_lz * (ll_z - 8), cy + max(4, int(lw_z * 1.25))),
            ]
            pygame.draw.polygon(tmp, (125, 255, 182, 245), head_tri)
            pygame.draw.polygon(tmp, (250, 255, 252, 255), head_tri, 1)





    elif getattr(d, "kageyoshi_blades", False):
        # Escurece bastante o cenário e desenha fileiras de lâminas gigantes VERTICAIS saindo do chão desde trás do Byakuya até o adversário
        dark_veil = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
        dark_veil.fill((5, 2, 14, 215))
        surf.blit(dark_veil, (0, 0))

        dir_k = 1 if p.facing >= 0 else -1
        start_x = int(p.owner.x - dir_k * 36 - cam)
        head_x = int(p.x - cam)
        span_dx = head_x - start_x
        if abs(span_dx) < 28:
            span_dx = dir_k * 56

        num_blades = 9
        for idx_b in range(num_blades):
            u_b = idx_b / float(max(1, num_blades - 1))
            bx = start_x + int(span_dx * u_b)
            # Lâmina gigante vertical saindo do chão para cima
            persp = 0.72 + 0.38 * u_b
            blade_h = int((185 * persp) * flick)
            base_y = GROUND_Y + 4
            tip_y = max(18, base_y - blade_h)
            tilt_x = int(dir_k * 10 * persp)

            # Aura externa rosa neon intensa (vertical)
            pygame.draw.line(surf, (235, 30, 128), (bx, base_y), (bx + tilt_x, tip_y), max(7, int(18 * persp)))
            # Corpo rosa brilhante
            pygame.draw.line(surf, (255, 115, 188), (bx, base_y), (bx + tilt_x, tip_y), max(4, int(11 * persp)))
            # Fio central incandescente branco-rosado
            pygame.draw.line(surf, (255, 236, 246), (bx, base_y), (bx + tilt_x, tip_y), max(2, int(4 * persp)))

            # Ponta afiada tipo katana no topo
            tip_poly = [
                (bx + tilt_x - max(2, int(4 * persp)), tip_y + 8),
                (bx + tilt_x + max(2, int(4 * persp)), tip_y + 8),
                (bx + tilt_x + int(dir_k * 3), tip_y - 10),
            ]
            pygame.draw.polygon(surf, (255, 236, 246), tip_poly)

            # Brilho rosa na base onde a lâmina emerge do chão
            base_r = max(6, int(12 * persp * flick))
            pygame.draw.circle(surf, (255, 75, 165), (bx, GROUND_Y), base_r)
            pygame.draw.circle(surf, (255, 215, 238), (bx, GROUND_Y), max(2, base_r // 2))

        # Pétalas rosas flutuando entre as lâminas verticais
        for k_pt in range(20):
            frac_pt = ((k_pt / 20.0) + t * 0.4) % 1.0
            px_t = start_x + int(span_dx * frac_pt)
            py_t = GROUND_Y - 24 - int(((k_pt * 37 + int(t * 95)) % 155))
            pygame.draw.polygon(surf, (255, 120, 190), [
                (px_t, py_t - 5), (px_t + 6, py_t), (px_t, py_t + 5), (px_t - 5, py_t)
            ])
        return
    elif getattr(d, "gojo_blue", False):
        r_gb = max(14, int(min(w, h) * 0.48 * flick))
        pygame.draw.circle(tmp, (35, 110, 255) + (115,), (cx, cy), int(r_gb * 1.25))
        pygame.draw.circle(tmp, (65, 165, 255) + (225,), (cx, cy), r_gb)
        pygame.draw.circle(tmp, (195, 240, 255) + (250,), (cx, cy), max(4, int(r_gb * 0.55)))
    elif getattr(d, "gojo_red", False):
        # Projétil vermelho super rápido com rastro vermelho bem marcado
        r_gr = max(6, int(min(w, h) * 0.42 * flick))
        for k_tr in range(5):
            frac_t = (k_tr + 1) / 5.0
            tx_p = int(cx - p.facing * frac_t * 36.0)
            ty_p = int(cy + math.sin(t * 35.0 + k_tr) * 2.0)
            tr_r = max(2, int(r_gr * (1.0 - 0.72 * frac_t)))
            pygame.draw.circle(tmp, (230, 22, 42) + (int(195 * (1.0 - 0.75 * frac_t)),), (tx_p, ty_p), tr_r)
        pygame.draw.circle(tmp, (240, 32, 52) + (245,), (cx, cy), r_gr)
        pygame.draw.circle(tmp, (255, 210, 220) + (255,), (cx, cy), max(2, int(r_gr * 0.52)))
    elif getattr(d, "gogeta_soul_punisher", False):
        r_sp = max(28, int(min(w, h) * 0.48 * flick))
        # Esfera multicolorida iridescente (ciano, rosa/magenta, dourado e borda verde/azul)
        pygame.draw.circle(tmp, (255, 115, 195) + (115,), (cx, cy), int(r_sp * 1.18))
        pygame.draw.circle(tmp, (72, 225, 145) + (235,), (cx, cy), r_sp)
        pygame.draw.circle(tmp, (78, 185, 255) + (245,), (cx, cy), max(10, int(r_sp * 0.88)))
        pygame.draw.circle(tmp, (245, 110, 195) + (210,), (cx + int(r_sp * 0.24), cy - int(r_sp * 0.14)), max(8, int(r_sp * 0.62)))
        pygame.draw.circle(tmp, (255, 236, 130) + (235,), (cx - int(r_sp * 0.10), cy + int(r_sp * 0.12)), max(6, int(r_sp * 0.44)))
        pygame.draw.arc(tmp, (255, 248, 180) + (255,), (cx - int(r_sp * 0.45), cy - int(r_sp * 0.45), int(r_sp * 0.90), int(r_sp * 0.90)), 0.3, 4.4, 3)
        # Estrelinhas / brilhos cintilantes ao redor e dentro da esfera como na imagem
        spark_coords = [
            (0.0, 0.0, 9), (-0.42, -0.35, 6), (0.45, -0.28, 7), (-0.32, 0.44, 6),
            (0.38, 0.42, 6), (0.0, -0.82, 7), (-0.75, 0.12, 6), (0.78, 0.16, 6),
            (-0.55, -0.78, 5), (0.58, -0.72, 5), (-0.65, 0.68, 5), (0.62, 0.72, 5),
        ]
        for idx_s, (sx_f, sy_f, arm_l) in enumerate(spark_coords):
            st_x = cx + int(sx_f * r_sp * 1.15)
            st_y = cy + int(sy_f * r_sp * 1.15)
            al = max(3, int(arm_l * (0.75 + 0.35 * math.sin(t * 28.0 + idx_s))))
            pygame.draw.line(tmp, (255, 255, 255) + (255,), (st_x - al, st_y), (st_x + al, st_y), 2)
            pygame.draw.line(tmp, (255, 255, 255) + (255,), (st_x, st_y - al), (st_x, st_y + al), 2)
            pygame.draw.circle(tmp, (255, 255, 255) + (255,), (st_x, st_y), 2)
    elif getattr(d, "vanishing_ball", False):
        r_vb = max(24, int(min(w, h) * 0.46 * flick))
        pygame.draw.circle(tmp, (245, 96, 172, 125), (cx, cy), int(r_vb * 1.28))
        pygame.draw.circle(tmp, (242, 82, 162, 235), (cx, cy), r_vb)
        pygame.draw.circle(tmp, (255, 195, 225, 245), (cx, cy), max(8, int(r_vb * 0.68)))
        pygame.draw.circle(tmp, (255, 248, 252, 255), (cx, cy), max(4, int(r_vb * 0.36)))
        # Raios elétricos brilhantes ao redor da Vanishing Ball como na imagem
        for k_lt in range(8):
            ang_l = t * 18.0 + k_lt * (math.tau / 8.0)
            p0_l = (cx + int(math.cos(ang_l) * r_vb * 0.45), cy + int(math.sin(ang_l) * r_vb * 0.45))
            p1_l = (cx + int(math.cos(ang_l + 0.16) * r_vb * 0.92), cy + int(math.sin(ang_l + 0.16) * r_vb * 0.92))
            p2_l = (cx + int(math.cos(ang_l - 0.12) * r_vb * 1.38), cy + int(math.sin(ang_l - 0.12) * r_vb * 1.38))
            pygame.draw.lines(tmp, (115, 215, 255, 235), False, [p0_l, p1_l, p2_l], 3)
            pygame.draw.lines(tmp, (255, 255, 255, 255), False, [p0_l, p1_l, p2_l], 1)
    elif getattr(d, "planet_burst", False):
        r_pb = max(36, int(min(w, h) * 0.48 * flick))
        pygame.draw.circle(tmp, (242, 78, 158, 130), (cx, cy), int(r_pb * 1.25))
        pygame.draw.circle(tmp, (232, 62, 142, 245), (cx, cy), r_pb)
        pygame.draw.circle(tmp, (255, 175, 215, 245), (cx, cy), max(12, int(r_pb * 0.64)))
        pygame.draw.circle(tmp, (255, 245, 250, 255), (cx, cy), max(6, int(r_pb * 0.28)))
    elif getattr(d, "sn_stretching_arm", False):
        sx_w = getattr(p, "start_x", p.x - p.facing * 40.0)
        sy_w = getattr(p, "start_y", p.y)
        x0_s = int(sx_w - cam)
        y0_s = int(sy_w)
        x1_s = int(p.x - cam)
        y1_s = int(p.y)
        dx_arm = x1_s - x0_s
        dy_arm = y1_s - y0_s
        dist_arm = math.hypot(dx_arm, dy_arm)
        if dist_arm >= 4.0:
            nx_a = -dy_arm / dist_arm
            ny_a = dx_arm / dist_arm
            segs_n = max(10, min(28, int(dist_arm // 14) + 8))
            waves_n = 3.5 if getattr(d, "sn_king_cobra", False) else 2.5
            amp_base = (24.0 if getattr(d, "sn_king_cobra", False) else 17.0) * min(1.0, dist_arm / 55.0)
            arm_pts = []
            for i_s in range(segs_n + 1):
                u_s = i_s / float(segs_n)
                env_s = math.sin(u_s * math.pi)
                off_n = math.sin(u_s * math.pi * waves_n - t * 28.0 * (1 if p.facing >= 0 else -1)) * amp_base * env_s
                px_a = int(x0_s + dx_arm * u_s + nx_a * off_n)
                py_a = int(y0_s + dy_arm * u_s + ny_a * off_n)
                arm_pts.append((px_a, py_a))
            if len(arm_pts) >= 2:
                w_out = 16 if getattr(d, "sn_king_cobra", False) else 12
                w_in = 11 if getattr(d, "sn_king_cobra", False) else 8
                pygame.draw.lines(surf, (24, 14, 30), False, arm_pts, w_out)
                pygame.draw.lines(surf, (18, 12, 24), False, arm_pts, w_in)
                pygame.draw.lines(surf, (215, 28, 56), False, [(px_v, py_v - 2) for px_v, py_v in arm_pts], 2)
        fist_r = int((15 if getattr(d, "sn_king_cobra", False) else 10) * flick)
        pygame.draw.circle(surf, (235, 28, 56), (x1_s, y1_s), int(fist_r * 1.25))
        pygame.draw.circle(surf, (18, 12, 24), (x1_s, y1_s), fist_r)
        pygame.draw.circle(surf, (215, 28, 56), (x1_s - int(fist_r * 0.25), y1_s - int(fist_r * 0.25)), max(3, int(fist_r * 0.45)))
        pygame.draw.circle(surf, (255, 210, 225), (x1_s - int(fist_r * 0.32), y1_s - int(fist_r * 0.32)), max(2, int(fist_r * 0.18)))
        return
    elif getattr(d, "sn_snake_strike", False):
        r_sn = max(14, int(min(w, h) * 0.46 * flick))
        dir_sn = 1 if p.facing >= 0 else -1
        pts_snake = []
        for k_pt in range(7):
            u_pt = k_pt / 6.0
            px_s = cx - dir_sn * int(u_pt * r_sn * 3.4)
            py_s = cy + int(math.sin(u_pt * math.pi * 3.0 + t * 26.0 + p.age * 0.35) * (16.0 * u_pt))
            pts_snake.append((px_s, py_s))
        pts_snake.reverse()
        if len(pts_snake) >= 2:
            pygame.draw.lines(tmp, (20, 14, 28, 255), False, pts_snake, max(7, int(r_sn * 0.62)))
            pygame.draw.lines(tmp, (225, 28, 56, 245), False, [(px_v, py_v - 2) for px_v, py_v in pts_snake], max(2, int(r_sn * 0.22)))
        pygame.draw.circle(tmp, (245, 32, 62, 135), (cx, cy), int(r_sn * 1.25))
        pygame.draw.circle(tmp, (18, 12, 24, 255), (cx, cy), r_sn)
        pygame.draw.circle(tmp, (215, 28, 56, 250), (cx - int(r_sn * 0.22), cy - int(r_sn * 0.22)), max(4, int(r_sn * 0.46)))
        pygame.draw.circle(tmp, (255, 195, 215, 255), (cx - int(r_sn * 0.30), cy - int(r_sn * 0.30)), max(2, int(r_sn * 0.20)))
    elif getattr(d, "sn_king_cobra", False):
        r_kc = max(34, int(min(w, h) * 0.52 * flick))
        dir_kc = 1 if p.facing >= 0 else -1
        pts_cobra = []
        for k_c in range(9):
            u_c = k_c / 8.0
            px_c = cx - dir_kc * int(u_c * r_kc * 3.8)
            py_c = cy + int(math.sin(u_c * math.pi * 4.0 + t * 30.0 + p.age * 0.35) * (24.0 * u_c))
            pts_cobra.append((px_c, py_c))
        pts_cobra.reverse()
        if len(pts_cobra) >= 2:
            pygame.draw.lines(tmp, (235, 24, 48, 240), False, pts_cobra, max(10, int(r_kc * 0.50)))
            pygame.draw.lines(tmp, (16, 12, 22, 255), False, pts_cobra, max(6, int(r_kc * 0.30)))
        pygame.draw.circle(tmp, (235, 24, 48, 155), (cx, cy), int(r_kc * 1.32))
        pygame.draw.circle(tmp, (16, 12, 22, 245), (cx, cy), r_kc)
        pygame.draw.circle(tmp, (225, 32, 62, 250), (cx, cy), max(12, int(r_kc * 0.62)))
        pygame.draw.circle(tmp, (255, 235, 245, 255), (cx, cy), max(5, int(r_kc * 0.28)))
    elif getattr(d, "g4_culverin", False):
        r_cv = max(18, int(min(w, h) * 0.48 * flick))
        dir_cv = 1 if p.facing >= 0 else -1
        elbow_x = cx - dir_cv * int(r_cv * 1.45)
        elbow_y = cy + int(math.sin(t * 20.0 + p.age * 0.25) * 22.0)
        start_x = elbow_x - dir_cv * int(r_cv * 1.35)
        start_y = cy - int(math.sin(t * 20.0 + p.age * 0.25) * 14.0)
        pygame.draw.lines(tmp, (24, 16, 30, 255), False, [(start_x, start_y), (elbow_x, elbow_y), (cx, cy)], max(10, int(r_cv * 0.85)))
        pygame.draw.lines(tmp, (18, 14, 26, 255), False, [(start_x, start_y), (elbow_x, elbow_y), (cx, cy)], max(7, int(r_cv * 0.65)))
        pygame.draw.lines(tmp, (186, 28, 58, 240), False, [(start_x, start_y - 2), (elbow_x, elbow_y - 2), (cx, cy - 2)], max(2, int(r_cv * 0.20)))
        pygame.draw.circle(tmp, (235, 28, 56, 130), (cx, cy), int(r_cv * 1.25))
        pygame.draw.circle(tmp, (18, 14, 26, 255), (cx, cy), r_cv)
        pygame.draw.circle(tmp, (186, 28, 58, 245), (cx - int(r_cv * 0.22), cy - int(r_cv * 0.22)), max(5, int(r_cv * 0.46)))
        pygame.draw.circle(tmp, (250, 175, 200, 255), (cx - int(r_cv * 0.30), cy - int(r_cv * 0.30)), max(2, int(r_cv * 0.20)))
    elif getattr(d, "g4_king_kong_boom", False):
        r_kk = max(44, int(min(w, h) * 0.56 * flick))
        pygame.draw.circle(tmp, (235, 24, 48, 155), (cx, cy), int(r_kk * 1.35))
        pygame.draw.circle(tmp, (16, 12, 22, 235), (cx, cy), r_kk)
        pygame.draw.circle(tmp, (225, 32, 62, 245), (cx, cy), max(16, int(r_kk * 0.68)))
        pygame.draw.circle(tmp, (255, 235, 245, 255), (cx, cy), max(7, int(r_kk * 0.32)))
        for k_lt in range(10):
            ang_l = t * 24.0 + k_lt * (math.tau / 10.0)
            p0 = (cx + int(math.cos(ang_l) * r_kk * 0.35), cy + int(math.sin(ang_l) * r_kk * 0.35))
            p1 = (cx + int(math.cos(ang_l + 0.28) * r_kk * 0.96), cy + int(math.sin(ang_l + 0.28) * r_kk * 0.96))
            p2 = (cx + int(math.cos(ang_l - 0.20) * r_kk * 1.48), cy + int(math.sin(ang_l - 0.20) * r_kk * 1.48))
            pygame.draw.lines(tmp, (235, 24, 48, 250), False, [p0, p1, p2], 5)
            pygame.draw.lines(tmp, (14, 10, 18, 255), False, [p0, p1, p2], 2)
    elif getattr(d, "g4_ground_quake", False):
        qw = max(36, int(w * 0.50 * flick))
        qh = max(18, int(h * 0.48 * flick))
        pygame.draw.ellipse(tmp, (235, 28, 56, 145), (cx - qw, cy - qh, qw * 2, qh * 2))
        pygame.draw.ellipse(tmp, (18, 14, 26, 240), (cx - int(qw * 0.85), cy - int(qh * 0.78), int(qw * 1.7), int(qh * 1.56)), 4)
        pygame.draw.ellipse(tmp, (255, 195, 215, 255), (cx - int(qw * 0.55), cy - int(qh * 0.48), int(qw * 1.1), int(qh * 0.96)))
    elif getattr(d, "luffy_red_roc_explosion", False):
        r_ex = max(36, int(min(w, h) * 0.54 * flick))
        pygame.draw.circle(tmp, (235, 28, 48, 145), (cx, cy), int(r_ex * 1.32))
        pygame.draw.circle(tmp, (255, 95, 20, 235), (cx, cy), r_ex)
        pygame.draw.circle(tmp, (255, 215, 65, 245), (cx, cy), max(14, int(r_ex * 0.65)))
        pygame.draw.circle(tmp, (255, 252, 225, 255), (cx, cy), max(6, int(r_ex * 0.32)))
        for k_lt in range(8):
            ang_l = t * 22.0 + k_lt * (math.tau / 8.0)
            p0 = (cx + int(math.cos(ang_l) * r_ex * 0.4), cy + int(math.sin(ang_l) * r_ex * 0.4))
            p1 = (cx + int(math.cos(ang_l + 0.25) * r_ex * 0.95), cy + int(math.sin(ang_l + 0.25) * r_ex * 0.95))
            p2 = (cx + int(math.cos(ang_l - 0.18) * r_ex * 1.42), cy + int(math.sin(ang_l - 0.18) * r_ex * 1.42))
            pygame.draw.lines(tmp, (235, 28, 48, 245), False, [p0, p1, p2], 4)
            pygame.draw.lines(tmp, (14, 10, 18, 255), False, [p0, p1, p2], 2)
    elif getattr(d, "majin_rain_spawner", False):
        return
    elif getattr(d, "human_extinction", False):
        r_he = max(24, int(min(w, h) * 0.44 * flick))
        for k_he in range(10):
            ang_h = t * 20.0 + k_he * (math.tau / 10.0)
            hx_p = cx + int(math.cos(ang_h) * r_he * 0.75)
            hy_p = cy + int(math.sin(ang_h) * r_he * 0.65)
            pygame.draw.circle(tmp, (248, 138, 192, 225), (hx_p, hy_p), 6)
            pygame.draw.circle(tmp, (255, 250, 220, 255), (hx_p, hy_p), 3)
    elif getattr(d, "name", "") in ("Stardust Breaker", "Stardust Breaker Aéreo", "Soul Punisher", "Soul Punisher Aéreo"):
        r_sp = max(16, int(min(w, h) * 0.48 * flick))
        pygame.draw.circle(tmp, (255, 115, 195) + (115,), (cx, cy), int(r_sp * 1.18))
        pygame.draw.circle(tmp, (72, 225, 145) + (235,), (cx, cy), r_sp)
        pygame.draw.circle(tmp, (78, 185, 255) + (245,), (cx, cy), max(6, int(r_sp * 0.88)))
        pygame.draw.circle(tmp, (245, 110, 195) + (210,), (cx + int(r_sp * 0.24), cy - int(r_sp * 0.14)), max(5, int(r_sp * 0.62)))
        pygame.draw.circle(tmp, (255, 236, 130) + (235,), (cx - int(r_sp * 0.10), cy + int(r_sp * 0.12)), max(4, int(r_sp * 0.44)))
        pygame.draw.arc(tmp, (255, 248, 180) + (255,), (cx - int(r_sp * 0.45), cy - int(r_sp * 0.45), int(r_sp * 0.90), int(r_sp * 0.90)), 0.3, 4.4, 2)
        spark_coords = [
            (0.0, 0.0, 6), (-0.45, -0.35, 4), (0.48, -0.25, 5), (-0.35, 0.42, 4),
            (0.42, 0.38, 4), (0.0, -0.88, 5), (-0.78, 0.12, 4), (0.82, 0.16, 4),
        ]
        for idx_s, (sx_f, sy_f, arm_l) in enumerate(spark_coords):
            st_x = cx + int(sx_f * r_sp * 1.15)
            st_y = cy + int(sy_f * r_sp * 1.15)
            al = max(2, int(arm_l * (0.75 + 0.35 * math.sin(t * 28.0 + idx_s))))
            pygame.draw.line(tmp, (255, 255, 255) + (255,), (st_x - al, st_y), (st_x + al, st_y), 2)
            pygame.draw.line(tmp, (255, 255, 255) + (255,), (st_x, st_y - al), (st_x, st_y + al), 2)
            pygame.draw.circle(tmp, (255, 255, 255) + (255,), (st_x, st_y), 1)
    elif getattr(d, "gojo_purple", False):
        # Fusão nítida entre Azul e Vermelho formando o Roxo central
        r_gp = max(24, int(min(w, h) * 0.46 * flick))
        merge_u = min(1.0, p.age / 16.0)
        sep = int((1.0 - merge_u) * 34.0)
        orb_r = max(7, int(14.0 * (1.0 - 0.25 * merge_u) * flick))

        red_pos = (cx - sep, cy + int(math.sin(t * 24.0) * 3.0))
        blue_pos = (cx + sep, cy - int(math.sin(t * 24.0) * 3.0))

        # Faixa de energia ligando o Vermelho e o Azul durante a fusão
        if merge_u < 0.95:
            pygame.draw.line(tmp, (175, 75, 245) + (int(180 * (1.0 - merge_u * 0.5)),), red_pos, blue_pos, max(3, int(orb_r * 0.7)))

        # Esfera Vermelha (Red)
        pygame.draw.circle(tmp, (235, 35, 55) + (155,), red_pos, int(orb_r * 1.3))
        pygame.draw.circle(tmp, (245, 45, 65) + (245,), red_pos, orb_r)
        pygame.draw.circle(tmp, (255, 210, 220) + (255,), red_pos, max(3, orb_r // 2))

        # Esfera Azul (Blue)
        pygame.draw.circle(tmp, (45, 130, 255) + (155,), blue_pos, int(orb_r * 1.3))
        pygame.draw.circle(tmp, (75, 175, 255) + (245,), blue_pos, orb_r)
        pygame.draw.circle(tmp, (210, 245, 255) + (255,), blue_pos, max(3, orb_r // 2))

        # Núcleo Roxo (Hollow Purple) no centro da fusão
        purple_r = max(9, int(r_gp * (0.42 + 0.58 * merge_u)))
        pygame.draw.circle(tmp, (125, 35, 215) + (165,), (cx, cy), int(purple_r * 1.28))
        pygame.draw.circle(tmp, (170, 70, 250) + (248,), (cx, cy), purple_r)
        pygame.draw.circle(tmp, (242, 215, 255) + (255,), (cx, cy), max(4, int(purple_r * 0.52)))
    elif getattr(d, "gojo_domain", False) or getattr(d, "tsukuyomi_domain", False):
        # Não desenha bola/círculo gigante cobrindo a tela no domínio
        return
    elif getattr(d, "yuji_blood", False):
        r_bl = max(14, int(min(w, h) * 0.48 * flick))
        pygame.draw.circle(tmp, (145, 16, 28) + (150,), (cx, cy), int(r_bl * 1.25))
        pygame.draw.ellipse(tmp, (195, 24, 38) + (240,), (cx - int(r_bl * 1.15), cy - int(r_bl * 0.65), int(r_bl * 2.3), int(r_bl * 1.3)))
        pygame.draw.ellipse(tmp, (255, 110, 120) + (250,), (cx - int(r_bl * 0.85), cy - int(r_bl * 0.35), int(r_bl * 1.7), int(r_bl * 0.7)))
        for k_dr in range(6):
            a_dr = t * 14.0 + k_dr * 1.05
            dx_p = cx + int(math.cos(a_dr) * r_bl * 0.85)
            dy_p = cy + int(math.sin(a_dr) * r_bl * 0.65)
            pygame.draw.circle(tmp, (220, 32, 48) + (235,), (dx_p, dy_p), 3)
    elif getattr(d, "sukuna_domain", False):
        # Cortes gigantes estáticos (sem girar): aparecem, cortam e somem sem parar pela tela inteira
        pulse_slot = int(t * 24.0)
        angles_fixed = (-0.85, -0.42, 0.0, 0.42, 0.85, 1.35, -1.35, 1.57)
        for k_sd in range(40):
            # Cada corte tem sua própria janela de vida (aparece -> corta -> some)
            local_ph = ((pulse_slot + k_sd * 3) % 7) / 7.0
            if local_ph > 0.68:
                continue
            vis_sd = 1.0 - (local_ph / 0.68)
            seed_step = (pulse_slot + k_sd * 3) // 7
            sx_d = int(((k_sd * 131 + seed_step * 97) % (INTERNAL_W - 40)) + 20)
            sy_d = int(((k_sd * 73 + seed_step * 61) % (INTERNAL_H - 30)) + 15)
            ang_d = angles_fixed[(k_sd + seed_step) % len(angles_fixed)]
            ln_d = 95 + (k_sd % 5) * 32
            xa_d = sx_d - int(math.cos(ang_d) * ln_d)
            ya_d = sy_d - int(math.sin(ang_d) * ln_d)
            xb_d = sx_d + int(math.cos(ang_d) * ln_d)
            yb_d = sy_d + int(math.sin(ang_d) * ln_d)
            w_out = max(4, int(15 * vis_sd))
            w_in = max(2, int(8 * vis_sd))
            pygame.draw.line(surf, (255, 255, 255), (xa_d, ya_d), (xb_d, yb_d), w_out)
            pygame.draw.line(surf, (12, 10, 16), (xa_d, ya_d), (xb_d, yb_d), w_in)
        return
    elif getattr(d, "yuji_dismantle", False):
        r_dm = max(24, int(min(w, h) * 0.52 * flick))
        is_sukuna_cut = getattr(getattr(getattr(p, "owner", None), "data", None), "id", "") == "sukuna"
        for k_sl in range(5):
            off_y = (k_sl - 2) * 14
            ang_sl = -0.38 + (k_sl % 2) * 0.76
            x_a = cx - int(math.cos(ang_sl) * r_dm)
            y_a = cy + off_y - int(math.sin(ang_sl) * r_dm * 0.55)
            x_b = cx + int(math.cos(ang_sl) * r_dm)
            y_b = cy + off_y + int(math.sin(ang_sl) * r_dm * 0.55)
            if is_sukuna_cut:
                # Cortes do Sukuna: pretos com bordas brancas
                pygame.draw.line(tmp, (255, 255, 255) + (255,), (x_a, y_a), (x_b, y_b), 10)
                pygame.draw.line(tmp, (12, 10, 16) + (255,), (x_a, y_a), (x_b, y_b), 5)
            else:
                pygame.draw.line(tmp, (155, 25, 45) + (190,), (x_a, y_a), (x_b, y_b), 9)
                pygame.draw.line(tmp, (255, 95, 115) + (245,), (x_a, y_a), (x_b, y_b), 4)
                pygame.draw.line(tmp, (255, 235, 240) + (255,), (x_a, y_a), (x_b, y_b), 2)
    elif getattr(d, "sakura_petals", False):
        r_p = max(22, int(min(w, h) * 0.52 * flick))
        pygame.draw.circle(tmp, glow + (135,), (cx, cy), int(r_p * 1.25))
        pygame.draw.circle(tmp, (255, 190, 218) + (65,), (cx, cy), int(r_p * 0.85), 2)
        for k_pt in range(15):
            ang_pt = t * 22.0 + k_pt * (2.0 * math.pi / 15.0) + p.age * 0.32
            dist_pt = r_p * (0.18 + 0.78 * ((k_pt % 4) / 3.0))
            px_t = cx + int(math.cos(ang_pt) * dist_pt)
            py_t = cy + int(math.sin(ang_pt) * dist_pt)
            rot_p = ang_pt + math.sin(t * 16 + k_pt) * 0.7
            pet_poly = [
                (px_t + int(math.cos(rot_p) * 7), py_t + int(math.sin(rot_p) * 7)),
                (px_t + int(math.cos(rot_p + 2.1) * 5), py_t + int(math.sin(rot_p + 2.1) * 5)),
                (px_t + int(math.cos(rot_p - 2.1) * 5), py_t + int(math.sin(rot_p - 2.1) * 5)),
            ]
            pygame.draw.polygon(tmp, (248, 125, 175) + (245,), pet_poly)
            pygame.draw.polygon(tmp, (255, 235, 245) + (255,), pet_poly, 1)
    elif getattr(d, "getsuga_cross", False):
        r_c = max(26, int(min(w, h) * 0.54 * flick))
        rot_c = t * 18.0 + p.age * 0.30
        pygame.draw.circle(tmp, glow + (125,), (cx, cy), int(r_c * 1.25))
        pygame.draw.circle(tmp, (120, 210, 255) + (80,), (cx, cy), int(r_c * 0.92), 2)
        for k_arm in range(4):
            a_arm = rot_c + k_arm * (math.pi * 0.5)
            ax = int(math.cos(a_arm) * r_c)
            ay = int(math.sin(a_arm) * r_c)
            pygame.draw.line(tmp, (12, 10, 22) + (250,), (cx, cy), (cx + ax, cy + ay), 15)
            pygame.draw.line(tmp, glow + (240,), (cx, cy), (cx + ax, cy + ay), 9)
            pygame.draw.line(tmp, core + (255,), (cx, cy), (cx + ax, cy + ay), 4)
        for k_sp in range(8):
            a_sp = -rot_c * 0.7 + k_sp * (math.pi * 0.25)
            sx_p = cx + int(math.cos(a_sp) * r_c * 0.78)
            sy_p = cy + int(math.sin(a_sp) * r_c * 0.78)
            pygame.draw.circle(tmp, core + (235,), (sx_p, sy_p), 2)
        pygame.draw.circle(tmp, core + (255,), (cx, cy), max(6, int(r_c * 0.28)))
    elif getattr(d, "dark_getsuga", False):
        r_dg = max(20, int(min(w, h) * 0.52 * flick))
        # Getsuga Tenshou: crescente de energia espiritual negro-azulada com borda brilhante
        pygame.draw.ellipse(tmp, glow + (130,), (cx - r_dg - 4, cy - r_dg - 4, (r_dg + 4) * 2, (r_dg + 4) * 2))
        pygame.draw.arc(tmp, (16, 14, 24) + (255,), (cx - r_dg, cy - r_dg, r_dg * 2, r_dg * 2),
                        -math.pi * 0.55, math.pi * 0.55, 11)
        pygame.draw.arc(tmp, glow + (245,), (cx - int(r_dg * 0.92), cy - int(r_dg * 0.92), int(r_dg * 1.84), int(r_dg * 1.84)),
                        -math.pi * 0.50, math.pi * 0.50, 6)
        pygame.draw.arc(tmp, core + (255,), (cx - int(r_dg * 0.84), cy - int(r_dg * 0.84), int(r_dg * 1.68), int(r_dg * 1.68)),
                        -math.pi * 0.45, math.pi * 0.45, 2)
    elif getattr(d, "electric_web", False):
        r_w = max(18, int(min(w, h) * 0.46 * flick))
        # Teias elétricas em volta gerando malha de raios azul-ciano
        nodes = []
        for k_n in range(8):
            ang_n = (2.0 * math.pi * k_n / 8.0) + t * 8.0
            nx_p = cx + int(math.cos(ang_n) * r_w)
            ny_p = cy + int(math.sin(ang_n) * r_w)
            nodes.append((nx_p, ny_p))
        for idx_n in range(len(nodes)):
            a_pt = nodes[idx_n]
            b_pt = nodes[(idx_n + 1) % len(nodes)]
            c_pt = nodes[(idx_n + 3) % len(nodes)]
            mid_ab = ((a_pt[0] + b_pt[0]) // 2 + int(math.sin(t * 35 + idx_n) * 4),
                      (a_pt[1] + b_pt[1]) // 2 + int(math.cos(t * 35 + idx_n) * 4))
            pygame.draw.line(tmp, (80, 195, 255) + (215,), a_pt, mid_ab, 3)
            pygame.draw.line(tmp, (80, 195, 255) + (215,), mid_ab, b_pt, 3)
            pygame.draw.line(tmp, (230, 250, 255) + (245,), a_pt, mid_ab, 1)
            pygame.draw.line(tmp, (230, 250, 255) + (245,), mid_ab, b_pt, 1)
            pygame.draw.line(tmp, (110, 215, 255) + (165,), a_pt, c_pt, 2)
    elif getattr(d, "golden_dragon_fist", False):
        r_x = max(56, int(w * 0.52 * flick))
        r_y = max(56, int(h * 0.52 * flick))
        dir_f = 1 if p.facing >= 0 else -1
        wave_k = math.sin(t * 22.0 + p.age * 0.25) * 12.0
        pts_body = [
            (cx - dir_f * int(r_x * 0.72), cy + int(r_y * 0.25)),
            (cx - dir_f * int(r_x * 0.32), cy - int(r_y * 0.35 + wave_k)),
            (cx + dir_f * int(r_x * 0.08), cy + int(r_y * 0.30 - wave_k)),
            (cx + dir_f * int(r_x * 0.48), cy - int(r_y * 0.12)),
        ]
        pygame.draw.lines(tmp, (235, 135, 15) + (195,), False, pts_body, 28)
        pygame.draw.lines(tmp, (255, 205, 42) + (248,), False, pts_body, 16)
        pygame.draw.lines(tmp, (255, 250, 195) + (255,), False, pts_body, 7)
        hx_d, hy_d = pts_body[-1]
        snout_pts = [(hx_d - dir_f * 14, hy_d - 20), (hx_d + dir_f * 38, hy_d - 8), (hx_d + dir_f * 30, hy_d + 6), (hx_d - dir_f * 12, hy_d + 5)]
        jaw_pts = [(hx_d - dir_f * 10, hy_d + 6), (hx_d + dir_f * 28, hy_d + 16), (hx_d - dir_f * 12, hy_d + 22)]
        horn1 = [(hx_d - dir_f * 6, hy_d - 16), (hx_d - dir_f * 38, hy_d - 42), (hx_d - dir_f * 22, hy_d - 18)]
        for poly_d in (snout_pts, jaw_pts, horn1):
            pygame.draw.polygon(tmp, (255, 195, 35) + (245,), poly_d)
            pygame.draw.polygon(tmp, (255, 250, 195) + (255,), poly_d, 3)
        pygame.draw.circle(tmp, (235, 32, 48) + (255,), (hx_d + dir_f * 8, hy_d - 7), 4)
    elif getattr(d, "kirin_dragon", False):
        r_x = max(54, int(w * 0.52 * flick))
        r_y = max(66, int(h * 0.52 * flick))
        dir_f = 1 if p.facing >= 0 else -1
        wave_k = math.sin(t * 24.0 + p.age * 0.25) * 11.0

        # Dragão gigante e bem mais grosso descendo do topo da tela
        pts_body = [
            (cx - dir_f * int(r_x * 0.62), cy - r_y),
            (cx - dir_f * int(r_x * 0.18 + wave_k), cy - int(r_y * 0.52)),
            (cx + dir_f * int(r_x * 0.32 - wave_k), cy - int(r_y * 0.05)),
            (cx - dir_f * int(r_x * 0.08 + wave_k), cy + int(r_y * 0.42)),
            (cx + dir_f * int(r_x * 0.42), cy + int(r_y * 0.78)),
        ]
        pygame.draw.lines(tmp, (55, 185, 255) + (185,), False, pts_body, 26)
        pygame.draw.lines(tmp, (115, 228, 255) + (245,), False, pts_body, 14)
        pygame.draw.lines(tmp, (242, 254, 255) + (255,), False, pts_body, 6)

        # Crina grossa de raios / chifres elétricos ao longo do dorso e da cabeça
        for idx_s, (bx_s, by_s) in enumerate(pts_body[1:4]):
            for ang_off in (-0.95, -0.40, 0.35):
                base_a = (-math.pi * 0.5 if dir_f > 0 else -math.pi * 0.5) + ang_off
                ln_s = 32 + (idx_s % 2) * 10
                ex_s = bx_s + dir_f * int(math.cos(base_a) * ln_s)
                ey_s = by_s + int(math.sin(base_a) * ln_s)
                pygame.draw.line(tmp, (105, 222, 255) + (235,), (bx_s, by_s), (ex_s, ey_s), 7)
                pygame.draw.line(tmp, (245, 255, 255) + (255,), (bx_s, by_s), (ex_s, ey_s), 2)

        # Patas/garras elétricas grossas
        for px_g, py_g, g_ang in (
            (pts_body[2][0], pts_body[2][1], 0.55),
            (pts_body[3][0], pts_body[3][1], 0.75),
        ):
            gx_mid = px_g + dir_f * 26
            gy_mid = py_g + 16
            gx_tip = gx_mid + dir_f * int(math.cos(g_ang) * 22)
            gy_tip = gy_mid + int(math.sin(g_ang) * 22)
            pygame.draw.lines(tmp, (110, 225, 255) + (235,), False, [(px_g, py_g), (gx_mid, gy_mid), (gx_tip, gy_tip)], 7)
            pygame.draw.lines(tmp, (245, 255, 255) + (255,), False, [(px_g, py_g), (gx_mid, gy_mid), (gx_tip, gy_tip)], 2)

        # Cabeça maior e mais grossa do dragão
        hx_d, hy_d = pts_body[-1]
        snout_pts = [
            (hx_d - dir_f * 14, hy_d - 18),
            (hx_d + dir_f * 36, hy_d - 8),
            (hx_d + dir_f * 28, hy_d + 6),
            (hx_d - dir_f * 12, hy_d + 4),
        ]
        jaw_pts = [
            (hx_d - dir_f * 10, hy_d + 5),
            (hx_d + dir_f * 26, hy_d + 14),
            (hx_d - dir_f * 12, hy_d + 20),
        ]
        horn1 = [(hx_d - dir_f * 6, hy_d - 14), (hx_d - dir_f * 36, hy_d - 38), (hx_d - dir_f * 20, hy_d - 16)]
        horn2 = [(hx_d - dir_f * 12, hy_d - 10), (hx_d - dir_f * 42, hy_d - 24), (hx_d - dir_f * 22, hy_d - 8)]
        for poly_d in (snout_pts, jaw_pts, horn1, horn2):
            pygame.draw.polygon(tmp, (95, 215, 255) + (235,), poly_d)
            pygame.draw.polygon(tmp, (242, 254, 255) + (255,), poly_d, 3)
        pygame.draw.circle(tmp, (255, 255, 255) + (255,), (hx_d + dir_f * 6, hy_d - 6), 3)
    elif getattr(d, "todoroki_ice_barrage", False):
        r_w = max(36, int(w * 0.52 * flick))
        r_h = max(24, int(h * 0.50 * flick))
        dir_ib = 1 if p.facing >= 0 else -1
        for k_s in range(6):
            frac_s = (k_s / 5.0) - 0.5
            ox_s = int(frac_s * r_w * 1.45)
            oy_s = int(math.sin(t * 22.0 + k_s * 1.4) * (r_h * 0.42))
            ang_s = math.atan2(oy_s, dir_ib * 26.0 + ox_s * 0.25)
            tip_p = (cx + ox_s + int(math.cos(ang_s) * 18), cy + oy_s + int(math.sin(ang_s) * 18))
            wing1 = (cx + ox_s + int(math.cos(ang_s + 2.35) * 9), cy + oy_s + int(math.sin(ang_s + 2.35) * 9))
            wing2 = (cx + ox_s + int(math.cos(ang_s - 2.35) * 9), cy + oy_s + int(math.sin(ang_s - 2.35) * 9))
            pygame.draw.polygon(tmp, (70, 195, 255) + (235,), [tip_p, wing1, wing2])
            pygame.draw.polygon(tmp, (245, 255, 255) + (255,), [tip_p, wing1, wing2], 1)
        pygame.draw.ellipse(tmp, (125, 226, 255) + (120,), (cx - int(r_w * 0.65), cy - int(r_h * 0.55), int(r_w * 1.3), int(r_h * 1.1)))
    elif getattr(d, "todoroki_fire_barrage", False):
        r_w = max(36, int(w * 0.52 * flick))
        r_h = max(24, int(h * 0.50 * flick))
        dir_fb = 1 if p.facing >= 0 else -1
        pygame.draw.ellipse(tmp, (220, 45, 15) + (175,), (cx - int(r_w * 0.72), cy - int(r_h * 0.62), int(r_w * 1.44), int(r_h * 1.24)))
        for k_j in range(7):
            ph_j = t * 28.0 + k_j * 1.1
            ang_j = -0.55 + k_j * 0.18 + math.sin(ph_j) * 0.14
            ln_j = r_w * (0.52 + 0.28 * math.sin(ph_j * 0.9 + k_j))
            jx_e = cx + dir_fb * int(math.cos(ang_j) * ln_j)
            jy_e = cy + int(math.sin(ang_j) * r_h * 0.75)
            pygame.draw.line(tmp, (255, 95, 20) + (235,), (cx, cy), (jx_e, jy_e), 7)
            pygame.draw.line(tmp, (255, 235, 130) + (250,), (cx, cy), (jx_e, jy_e), 3)
            pygame.draw.circle(tmp, (255, 248, 200) + (245,), (jx_e, jy_e), max(3, int(r_h * 0.16 * flick)))
    elif getattr(d, "todoroki_dual_elemental", False):
        r_w = max(32, int(w * 0.52 * flick))
        r_h = max(26, int(h * 0.50 * flick))
        dir_de = 1 if p.facing >= 0 else -1

        # 1) Bloco e projéteis de Gelo cristalino azul-ciano
        ice_cx = cx - dir_de * int(r_w * 0.32)
        ice_main = [
            (ice_cx - dir_de * int(r_w * 0.78), cy + int(r_h * 0.36)),
            (ice_cx - dir_de * int(r_w * 0.14), cy - int(r_h * 0.96)),
            (ice_cx + dir_de * int(r_w * 0.74), cy - int(r_h * 0.18)),
            (ice_cx + dir_de * int(r_w * 0.38), cy + int(r_h * 0.84)),
            (ice_cx - dir_de * int(r_w * 0.48), cy + int(r_h * 0.74)),
        ]
        pygame.draw.polygon(tmp, (45, 145, 235) + (155,), [(px_i - dir_de * 5, py_i) for px_i, py_i in ice_main])
        pygame.draw.polygon(tmp, (95, 208, 255) + (242,), ice_main)
        pygame.draw.polygon(tmp, (238, 253, 255) + (255,), ice_main, 2)
        # Projéteis de gelo (lanças/cristais) voando à frente e ao redor
        for k_ip in range(5):
            ang_ip = -1.6 + k_ip * 0.80 + t * 10.0
            dist_ip = r_w * (0.68 + 0.24 * (k_ip % 2))
            ix_p = ice_cx + int(math.cos(ang_ip) * dist_ip)
            iy_p = cy + int(math.sin(ang_ip) * r_h * 0.78)
            tip_ang = math.atan2(iy_p - cy, (ix_p - ice_cx) + dir_de * 18.0)
            p_a = (ix_p + int(math.cos(tip_ang) * 12), iy_p + int(math.sin(tip_ang) * 12))
            p_b = (ix_p + int(math.cos(tip_ang + 2.35) * 7), iy_p + int(math.sin(tip_ang + 2.35) * 7))
            p_c = (ix_p + int(math.cos(tip_ang - 2.35) * 7), iy_p + int(math.sin(tip_ang - 2.35) * 7))
            pygame.draw.polygon(tmp, (145, 232, 255) + (245,), [p_a, p_b, p_c])
            pygame.draw.polygon(tmp, (255, 255, 255) + (255,), [p_a, p_b, p_c], 1)

        # 2) Rajadas de Fogo intensas laranja-dourado com labaredas e jatos flamejantes
        fire_cx = cx + dir_de * int(r_w * 0.36)
        pygame.draw.ellipse(tmp, (215, 38, 12) + (220,), (fire_cx - int(r_w * 0.74), cy - int(r_h * 0.72), int(r_w * 1.48), int(r_h * 1.44)))
        for k_fb in range(8):
            ph_fb = t * 28.0 + k_fb * 1.05
            ang_fb = -0.95 + k_fb * 0.28 + math.sin(ph_fb) * 0.16
            len_fb = r_w * (0.62 + 0.28 * math.sin(ph_fb * 0.9 + k_fb))
            fx_b = fire_cx + math.cos(ang_fb) * len_fb
            fy_b = cy + math.sin(ang_fb) * (r_h * 0.85) - 2
            jet_pts = [
                (fire_cx, cy + int(math.sin(ang_fb) * 6)),
                (int(fx_b - math.sin(ang_fb) * 7), int(fy_b + math.cos(ang_fb) * 7)),
                (int(fx_b + math.cos(ang_fb) * 11), int(fy_b + math.sin(ang_fb) * 11)),
                (int(fx_b + math.sin(ang_fb) * 7), int(fy_b - math.cos(ang_fb) * 7)),
            ]
            pygame.draw.polygon(tmp, (255, 95, 18) + (238,), jet_pts)
            pygame.draw.polygon(tmp, (255, 205, 65) + (245,), [
                (fire_cx, cy),
                (int((fire_cx + fx_b) * 0.5 - math.sin(ang_fb) * 4), int((cy + fy_b) * 0.5 + math.cos(ang_fb) * 4)),
                (int(fx_b), int(fy_b)),
                (int((fire_cx + fx_b) * 0.5 + math.sin(ang_fb) * 4), int((cy + fy_b) * 0.5 - math.cos(ang_fb) * 4)),
            ])
            pygame.draw.circle(tmp, (255, 240, 120) + (250,), (int(fx_b), int(fy_b)), max(3, int(r_h * 0.15 * flick)))
        pygame.draw.ellipse(tmp, (255, 250, 215) + (250,), (fire_cx - int(r_w * 0.36), cy - int(r_h * 0.34), int(r_w * 0.72), int(r_h * 0.68)))

    elif getattr(d, "todoroki_ice", False):
        r_ic_w = max(20, int(w * 0.50 * flick))
        r_ic_h = max(22, int(h * 0.50 * flick))
        pygame.draw.ellipse(tmp, (55, 165, 245) + (120,), (cx - int(r_ic_w * 1.18), cy - int(r_ic_h * 1.15), int(r_ic_w * 2.36), int(r_ic_h * 2.3)))
        main_spike = [
            (cx - int(r_ic_w * 0.85), cy + int(r_ic_h * 0.40)),
            (cx - int(r_ic_w * 0.32), cy - int(r_ic_h * 0.96)),
            (cx + int(r_ic_w * 0.88), cy - int(r_ic_h * 0.12)),
            (cx + int(r_ic_w * 0.45), cy + int(r_ic_h * 0.85)),
            (cx - int(r_ic_w * 0.45), cy + int(r_ic_h * 0.78)),
        ]
        pygame.draw.polygon(tmp, (75, 185, 250) + (235,), main_spike)
        pygame.draw.polygon(tmp, (155, 235, 255) + (245,), [
            (cx - int(r_ic_w * 0.45), cy + int(r_ic_h * 0.25)),
            (cx - int(r_ic_w * 0.25), cy - int(r_ic_h * 0.82)),
            (cx + int(r_ic_w * 0.52), cy - int(r_ic_h * 0.08)),
            (cx + int(r_ic_w * 0.18), cy + int(r_ic_h * 0.62)),
        ])
        pygame.draw.polygon(tmp, (242, 254, 255) + (255,), main_spike, 2)
        pygame.draw.line(tmp, (255, 255, 255) + (255,), (cx - int(r_ic_w * 0.25), cy - int(r_ic_h * 0.82)),
                         (cx + int(r_ic_w * 0.18), cy + int(r_ic_h * 0.62)), 2)
        pygame.draw.line(tmp, (220, 248, 255) + (230,), (cx - int(r_ic_w * 0.75), cy + int(r_ic_h * 0.20)),
                         (cx + int(r_ic_w * 0.72), cy - int(r_ic_h * 0.06)), 2)
        for k_sh in range(6):
            ang_sh = k_sh * (math.tau / 6.0) + t * 11.0
            sx_o = cx + int(math.cos(ang_sh) * r_ic_w * 0.82)
            sy_o = cy + int(math.sin(ang_sh) * r_ic_h * 0.82)
            sh_poly = [
                (sx_o + int(math.cos(ang_sh) * 8), sy_o + int(math.sin(ang_sh) * 8)),
                (sx_o + int(math.cos(ang_sh + 2.2) * 5), sy_o + int(math.sin(ang_sh + 2.2) * 5)),
                (sx_o + int(math.cos(ang_sh - 2.2) * 5), sy_o + int(math.sin(ang_sh - 2.2) * 5)),
            ]
            pygame.draw.polygon(tmp, (185, 244, 255) + (240,), sh_poly)
            pygame.draw.polygon(tmp, (255, 255, 255) + (255,), sh_poly, 1)
    elif getattr(d, "sukuna_fuga_vertical_pillar", False):
        # Coluna de fogo bem larga, estritamente vertical e reta (sem formato oval), do chão até o topo da tela
        col_x = int(p.x - cam)
        top_y = 0
        bot_y = GROUND_Y + 6
        h_col = max(24, bot_y - top_y)
        fade_v = max(0.35, min(1.0, p.life / 10.0))

        w_outer = max(64, int(148 * fade_v))
        w_mid = max(44, int(106 * fade_v))
        w_inner = max(26, int(66 * fade_v))
        w_core = max(14, int(34 * fade_v))

        tmp_v = pygame.Surface((w_outer + 32, h_col + 16), pygame.SRCALPHA)
        cx_v = tmp_v.get_width() // 2
        y_a = 0
        y_b = h_col + 12

        # Faixas verticais retas e largas (sem elipses/ovais)
        pygame.draw.rect(tmp_v, (190, 22, 10) + (195,), (cx_v - w_outer // 2, y_a, w_outer, y_b - y_a))
        pygame.draw.rect(tmp_v, (255, 78, 14) + (232,), (cx_v - w_mid // 2, y_a, w_mid, y_b - y_a))
        pygame.draw.rect(tmp_v, (255, 168, 38) + (248,), (cx_v - w_inner // 2, y_a, w_inner, y_b - y_a))
        pygame.draw.rect(tmp_v, (255, 252, 220) + (255,), (cx_v - w_core // 2, y_a, w_core, y_b - y_a))

        # Colunas/faixas verticais retas de fogo subindo pela coluna até o topo
        for k_fv in range(8):
            off_x = int(((k_fv - 3.5) / 3.5) * (w_outer * 0.42))
            streak_h = 68 + (k_fv % 4) * 34
            streak_w = max(8, int(w_outer * 0.14))
            sy_top = int((h_col - streak_h) - ((t * 360 + k_fv * 55) % max(24, h_col - streak_h)))
            pygame.draw.rect(tmp_v, (255, 115, 20) + (225,), (cx_v + off_x - streak_w // 2, sy_top, streak_w, streak_h))
            pygame.draw.rect(tmp_v, (255, 238, 140) + (245,), (cx_v + off_x - max(2, streak_w // 4), sy_top + 6, max(4, streak_w // 2), max(16, streak_h - 12)))

        surf.blit(tmp_v, (col_x - cx_v, top_y))
        return
    elif getattr(d, "fire_blast", False):
        r_x = max(10, int(w * 0.46 * flick))
        r_y = max(10, int(h * 0.44 * flick))
        # Base flamejante com línguas de fogo alongadas
        pygame.draw.ellipse(tmp, (220, 45, 15) + (215,), (cx - r_x, cy - r_y, r_x * 2, r_y * 2))
        for k_fl in range(7):
            phase_fl = t * 26.0 + k_fl * 1.15
            ang_fl = -math.pi * 0.85 + k_fl * (math.pi * 0.28) + math.sin(phase_fl) * 0.20
            len_fl = r_x * (0.55 + 0.22 * math.sin(phase_fl * 0.8 + k_fl))
            fx_l = cx + p.facing * (r_x * 0.12) + math.cos(ang_fl) * len_fl
            fy_l = cy + math.sin(ang_fl) * (r_y * 0.88) - 3
            tongue_pts = [
                (cx + p.facing * int(r_x * 0.1), cy + int(math.sin(ang_fl) * 5)),
                (int(fx_l - math.sin(ang_fl) * 7), int(fy_l + math.cos(ang_fl) * 7)),
                (int(fx_l + math.cos(ang_fl) * 9), int(fy_l + math.sin(ang_fl) * 9)),
                (int(fx_l + math.sin(ang_fl) * 7), int(fy_l - math.cos(ang_fl) * 7)),
            ]
            pygame.draw.polygon(tmp, (255, 110, 20) + (235,), tongue_pts)
            pygame.draw.circle(tmp, (255, 225, 85) + (240,), (int(fx_l), int(fy_l)), max(3, int(min(w, h) * 0.14 * flick)))
        pygame.draw.ellipse(tmp, (255, 252, 220) + (245,), (cx - int(r_x * 0.5), cy - int(r_y * 0.42), int(r_x), int(r_y * 0.84)))
    elif getattr(d, "amaterasu_flame", False):
        # Chamas negras onduladas subindo como labaredas (conforme imagem enviada, sem formato de bola)
        span_w = max(24, int(w * 0.46 * flick))
        flame_h = max(24, int(h * 0.52 * flick))
        num_tongues = 9
        for k_a in range(num_tongues):
            frac_x = (k_a / max(1, num_tongues - 1)) - 0.5
            bx = cx + int(frac_x * span_w * 2.0)
            by = cy + int(flame_h * 0.65)
            wave_p = t * 22.0 + k_a * 1.35
            t_pts = []
            steps_y = 5
            for sy_i in range(steps_y + 1):
                u_y = sy_i / float(steps_y)
                py_s = by - int(u_y * flame_h * 1.35)
                px_s = bx + int(math.sin(wave_p + u_y * 3.2) * (5.0 + 4.0 * u_y))
                half_w = max(2, int((7.5 * (1.0 - 0.65 * u_y)) * flick))
                t_pts.append((px_s - half_w, py_s))
            for sy_i in range(steps_y, -1, -1):
                u_y = sy_i / float(steps_y)
                py_s = by - int(u_y * flame_h * 1.35)
                px_s = bx + int(math.sin(wave_p + u_y * 3.2) * (5.0 + 4.0 * u_y))
                half_w = max(2, int((7.5 * (1.0 - 0.65 * u_y)) * flick))
                t_pts.append((px_s + half_w, py_s))
            if len(t_pts) >= 3:
                pygame.draw.polygon(tmp, (14, 10, 18) + (248,), t_pts)
                pygame.draw.lines(tmp, (58, 44, 72) + (180,), False, t_pts[:steps_y + 1], 1)
    elif getattr(d, "vegetto_spirit_sword", False):
        r_x = max(28, int(w * 0.48 * flick))
        r_y = max(14, int(h * 0.44 * flick))
        dir_vs = 1 if p.facing >= 0 else -1
        pts_vs = [
            (cx - dir_vs * r_x, cy),
            (cx + dir_vs * int(r_x * 0.25), cy - r_y),
            (cx + dir_vs * r_x, cy),
            (cx + dir_vs * int(r_x * 0.25), cy + r_y),
        ]
        pygame.draw.polygon(tmp, (248, 250, 255) + (255,), [(px + dir_vs * 3, py) for px, py in pts_vs])
        pygame.draw.polygon(tmp, (252, 214, 42) + (250,), pts_vs)
        pygame.draw.polygon(tmp, (248, 250, 255) + (255,), pts_vs, 2)
    elif getattr(d, "slash_wave", False):
        r_x = max(8, int(w * 0.48 * flick))
        r_y = max(12, int(h * 0.52 * flick))
        pygame.draw.arc(tmp, glow + (210,), (cx - r_x, cy - r_y, r_x * 2, r_y * 2),
                        -math.pi * 0.45, math.pi * 0.45, max(3, int(min(w, h) * 0.24)))
        pygame.draw.arc(tmp, core + (250,), (cx - int(r_x * 0.78), cy - int(r_y * 0.85), int(r_x * 1.56), int(r_y * 1.7)),
                        -math.pi * 0.35, math.pi * 0.35, max(2, int(min(w, h) * 0.14)))
    elif getattr(d, "bijuu_orb", False):
        r = int(max(w, h) * 0.48 * flick)
        # Borda/halo roxo escuro intenso (estilo da primeira foto)
        pygame.draw.circle(tmp, (95, 45, 155) + (115,), (cx, cy), int(r * 1.12))
        pygame.draw.circle(tmp, (58, 28, 96) + (235,), (cx, cy), r)
        # Corpo preto/roxo profundo da Bijuu Dama
        pygame.draw.circle(tmp, (24, 18, 36) + (250,), (cx, cy), max(4, int(r * 0.88)))
        pygame.draw.circle(tmp, (42, 24, 68) + (210,), (cx - int(r * 0.14), cy - int(r * 0.12)), max(3, int(r * 0.62)))
        # Pontos sutis de chakra brilhante no interior da esfera
        for dx_p, dy_p, col_p in (
            (-0.22, -0.18, (110, 195, 255)),
            (0.18, -0.24, (255, 85, 70)),
            (-0.12, 0.25, (110, 195, 255)),
            (0.24, 0.14, (255, 85, 70)),
            (0.04, 0.02, (145, 95, 255)),
        ):
            pygame.draw.circle(tmp, col_p + (220,), (cx + int(r * dx_p), cy + int(r * dy_p)), max(2, int(r * 0.06)))
    elif getattr(d, "sage_toad_petrify", False):
        pygame.draw.ellipse(tmp, (158, 214, 72, 175), (cx - w // 2, cy - int(h * 0.55 * flick), w, int(h * 1.1 * flick)))
        pygame.draw.ellipse(tmp, (218, 248, 128, 240), (cx - int(w * 0.34), cy - int(h * 0.32), int(w * 0.68), int(h * 0.64)))
    elif getattr(d, "sage_goemon_fire", False):
        r_fx = max(24, int(w * 0.50 * flick))
        r_fy = max(20, int(h * 0.50 * flick))
        pygame.draw.ellipse(tmp, (235, 95, 24, 175), (cx - r_fx, cy - r_fy, r_fx * 2, r_fy * 2))
        pygame.draw.ellipse(tmp, (255, 185, 42, 230), (cx - int(r_fx * 0.78), cy - int(r_fy * 0.78), int(r_fx * 1.56), int(r_fy * 1.56)))
        pygame.draw.ellipse(tmp, (255, 245, 165, 250), (cx - int(r_fx * 0.45), cy - int(r_fy * 0.45), int(r_fx * 0.90), int(r_fy * 0.90)))
    elif getattr(d, "sage_cho_odama", False):
        r_c = int(max(w, h) * 0.50 * flick)
        pygame.draw.circle(tmp, (255, 206, 56, 130), (cx, cy), int(r_c * 1.18))
        pygame.draw.circle(tmp, (72, 188, 255, 215), (cx, cy), r_c)
        pygame.draw.circle(tmp, (165, 234, 255, 240), (cx, cy), max(4, int(r_c * 0.72)))
        pygame.draw.circle(tmp, (255, 255, 255, 255), (cx, cy), max(3, int(r_c * 0.42)))
        pygame.draw.ellipse(tmp, (255, 224, 82, 235), (cx - int(r_c * 0.88), cy - int(r_c * 0.42), int(r_c * 1.76), int(r_c * 0.84)), 3)
    elif getattr(d, "giant_shuriken", False):
        r_gs = int(max(w, h) * 0.48 * flick)
        rot_gs = t * 24.0 + p.age * 0.5
        for k_b in range(4):
            ang_b = rot_gs + k_b * (math.pi * 0.5)
            bx0 = cx + math.cos(ang_b) * (r_gs * 0.34)
            by0 = cy + math.sin(ang_b) * (r_gs * 0.34)
            bx_tip = cx + math.cos(ang_b + 0.32) * (r_gs * 1.02)
            by_tip = cy + math.sin(ang_b + 0.32) * (r_gs * 1.02)
            bx_mid = cx + math.cos(ang_b + 0.12) * (r_gs * 0.68)
            by_mid = cy + math.sin(ang_b + 0.12) * (r_gs * 0.68)
            perp_x = -math.sin(ang_b + 0.25) * (r_gs * 0.14)
            perp_y = math.cos(ang_b + 0.25) * (r_gs * 0.14)
            blade_pts = [
                (bx0 - perp_x * 0.6, by0 - perp_y * 0.6),
                (bx_mid + perp_x, by_mid + perp_y),
                (bx_tip, by_tip),
                (bx_mid - perp_x * 0.5, by_mid - perp_y * 0.5),
                (bx0 + perp_x * 0.6, by0 + perp_y * 0.6),
            ]
            pygame.draw.polygon(tmp, (34, 36, 44, 245), blade_pts)
            pygame.draw.polygon(tmp, (118, 124, 138, 220), blade_pts, 2)
        pygame.draw.circle(tmp, (92, 96, 108, 245), (cx, cy), max(6, int(r_gs * 0.38)), 4)
        pygame.draw.circle(tmp, (32, 34, 42, 230), (cx, cy), max(4, int(r_gs * 0.24)), 2)
    elif getattr(d, "mk2_mini_bijuudama", False):
        r_mb = int(max(w, h) * 0.50 * flick)
        pygame.draw.circle(tmp, (255, 206, 52, 165), (cx, cy), int(r_mb * 1.28))
        pygame.draw.circle(tmp, (118, 48, 198, 235), (cx, cy), r_mb)
        pygame.draw.circle(tmp, (26, 18, 38, 252), (cx, cy), max(4, int(r_mb * 0.72)))
    elif getattr(d, "mk2_bijuudama_shuriken", False):
        r_bs = int(max(w, h) * 0.50 * flick)
        rot_bs = t * 28.0 + p.age * 0.5
        pygame.draw.circle(tmp, (255, 198, 48, 135), (cx, cy), int(r_bs * 1.32))
        pygame.draw.circle(tmp, (88, 206, 255, 175), (cx, cy), int(r_bs * 1.04), 3)
        for k_b in range(4):
            ang_b = rot_bs + k_b * (math.pi * 0.5)
            p_tip = (cx + math.cos(ang_b) * (r_bs * 1.06), cy + math.sin(ang_b) * (r_bs * 1.06))
            p_l = (cx + math.cos(ang_b + 0.42) * (r_bs * 0.42), cy + math.sin(ang_b + 0.42) * (r_bs * 0.42))
            p_r = (cx + math.cos(ang_b - 0.42) * (r_bs * 0.42), cy + math.sin(ang_b - 0.42) * (r_bs * 0.42))
            pygame.draw.polygon(tmp, (255, 212, 64, 240), [p_tip, p_l, p_r])
            pygame.draw.polygon(tmp, (255, 248, 175, 250), [
                (cx + math.cos(ang_b) * (r_bs * 0.80), cy + math.sin(ang_b) * (r_bs * 0.80)),
                (cx + math.cos(ang_b + 0.24) * (r_bs * 0.28), cy + math.sin(ang_b + 0.24) * (r_bs * 0.28)),
                (cx + math.cos(ang_b - 0.24) * (r_bs * 0.28), cy + math.sin(ang_b - 0.24) * (r_bs * 0.28)),
            ])
        pygame.draw.circle(tmp, (124, 52, 206, 235), (cx, cy), max(6, int(r_bs * 0.34)))
        pygame.draw.circle(tmp, (24, 16, 36, 255), (cx, cy), max(4, int(r_bs * 0.24)))
    elif getattr(d, "vl_cero_beam", False):
        r_c = max(14, int(min(w, h) * 0.48 * flick))
        len_c = max(36, int(w * flick))
        dir_c = 1 if p.facing >= 0 else -1
        x_a, x_b = (cx, cx + dir_c * len_c) if dir_c >= 0 else (cx - len_c, cx)
        x_lo, x_hi = min(x_a, x_b), max(x_a, x_b)
        pygame.draw.rect(tmp, (24, 18, 30, 220), (x_lo - 4, cy - r_c - 4, max(16, x_hi - x_lo + 8), r_c * 2 + 8))
        pygame.draw.rect(tmp, (232, 34, 42, 245), (x_lo, cy - r_c, max(12, x_hi - x_lo), r_c * 2))
        pygame.draw.rect(tmp, (255, 248, 248, 255), (x_lo, cy - max(2, r_c // 2), max(12, x_hi - x_lo), max(4, r_c)))
        pygame.draw.circle(tmp, (255, 110, 96, 240), (cx, cy), r_c + 4)
    elif getattr(d, "vl_gran_rey_cero", False):
        r_gr = max(28, int(min(w, h) * 0.50 * flick))
        len_gr = max(64, int(w * flick))
        dir_gr = 1 if p.facing >= 0 else -1
        x_a, x_b = (cx, cx + dir_gr * len_gr) if dir_gr >= 0 else (cx - len_gr, cx)
        x_lo, x_hi = min(x_a, x_b), max(x_a, x_b)
        pygame.draw.rect(tmp, (22, 16, 28, 235), (x_lo - 8, cy - r_gr - 8, max(24, x_hi - x_lo + 16), r_gr * 2 + 16))
        pygame.draw.rect(tmp, (158, 18, 28, 245), (x_lo - 3, cy - r_gr - 3, max(20, x_hi - x_lo + 6), r_gr * 2 + 6))
        pygame.draw.rect(tmp, (238, 36, 44, 250), (x_lo, cy - int(r_gr * 0.72), max(16, x_hi - x_lo), int(r_gr * 1.44)))
        pygame.draw.rect(tmp, (255, 250, 250, 255), (x_lo, cy - max(4, r_gr // 3), max(16, x_hi - x_lo), max(8, (r_gr * 2) // 3)))
        pygame.draw.circle(tmp, (142, 16, 26, 245), (cx, cy), r_gr + 8)
        pygame.draw.circle(tmp, (255, 250, 250, 255), (cx, cy), max(6, r_gr // 2))
    elif getattr(d, "uryu_arrow", False) or getattr(d, "uryu_explosive_arrow", False) or getattr(d, "uryu_licht_rain", False):
        r_arr = max(8, int(min(w, h) * 0.45 * flick))
        len_arr = max(24, int(w * 0.65 * flick))
        ang_arr = math.atan2(getattr(p, "vy", 0.0), getattr(p, "vx", 1.0) if getattr(p, "vx", 0.0) != 0 else p.facing * 300.0)
        dx_a, dy_a = math.cos(ang_arr), math.sin(ang_arr)
        tail_pt = (cx - int(dx_a * len_arr), cy - int(dy_a * len_arr))
        tip_pt = (cx + int(dx_a * len_arr * 0.55), cy + int(dy_a * len_arr * 0.55))
        pygame.draw.line(tmp, (56, 188, 255, 220), tail_pt, tip_pt, max(3, int(r_arr * 0.55)))
        pygame.draw.line(tmp, (238, 252, 255, 255), tail_pt, tip_pt, max(2, int(r_arr * 0.28)))
        pygame.draw.circle(tmp, (150, 234, 255, 245), tip_pt, max(3, int(r_arr * 0.42)))
    elif getattr(d, "uryu_sprenger_mine", False):
        r_sp = max(14, int(max(w, h) * 0.48 * flick))
        pygame.draw.circle(tmp, (88, 214, 255, 130), (cx, cy), r_sp, 2)
        pygame.draw.circle(tmp, (224, 248, 255, 210), (cx, cy), max(4, r_sp // 2), 2)
    elif getattr(d, "uryu_vollstandig_arrow", False) or getattr(d, "uryu_supreme_arrow", False):
        is_sup_u = bool(getattr(d, "uryu_supreme_arrow", False))
        r_va = max(24, int(min(w, h) * 0.50 * flick))
        len_va = max(60, int(w * flick))
        dir_va = 1 if p.facing >= 0 else -1
        x_a, x_b = (cx - dir_va * len_va // 2, cx + dir_va * len_va // 2)
        x_lo, x_hi = min(x_a, x_b), max(x_a, x_b)
        pygame.draw.rect(tmp, (52, 178, 255, 165), (x_lo, cy - r_va, max(20, x_hi - x_lo), r_va * 2))
        pygame.draw.rect(tmp, (152, 234, 255, 235), (x_lo, cy - int(r_va * 0.62), max(16, x_hi - x_lo), int(r_va * 1.24)))
        pygame.draw.rect(tmp, (248, 254, 255, 255), (x_lo, cy - max(4, r_va // 3), max(16, x_hi - x_lo), max(8, (r_va * 2) // 3)))
        if is_sup_u:
            pygame.draw.circle(tmp, (220, 248, 255, 230), (cx + dir_va * (len_va // 2), cy), int(r_va * 1.15))
    elif getattr(d, "shuriken", False):
        is_sup = bool(getattr(d, "supreme_rasenshuriken", False))
        r = int(max(w, h) * (0.52 if is_sup else 0.48) * flick)
        rot = t * (28.0 if is_sup else 22.0) + p.age * 0.45
        pygame.draw.circle(tmp, glow + (95 if is_sup else 75,), (cx, cy), int(r * (1.50 if is_sup else 1.35)))
        if is_sup:
            pygame.draw.circle(tmp, (245, 252, 255, 195), (cx, cy), int(r * 1.25), 3)
            pygame.draw.circle(tmp, (130, 225, 255, 210), (cx, cy), int(r * 1.05), 2)
        pygame.draw.circle(tmp, glow + (165,), (cx, cy), int(r * 0.95))
        for k_blade in range(4):
            ang = rot + k_blade * (math.pi / 2.0)
            bx = cx + math.cos(ang) * (r * 0.52)
            by = cy + math.sin(ang) * (r * 0.52)
            p1 = (bx + math.cos(ang) * (r * 0.58), by + math.sin(ang) * (r * 0.58))
            p2 = (bx + math.cos(ang + 1.8) * (r * 0.36), by + math.sin(ang + 1.8) * (r * 0.36))
            p3 = (bx + math.cos(ang - 1.8) * (r * 0.36), by + math.sin(ang - 1.8) * (r * 0.36))
            pygame.draw.polygon(tmp, glow + (225,), [p1, p2, p3])
            pygame.draw.polygon(tmp, core + (245,), [
                (cx + math.cos(ang) * (r * 0.92), cy + math.sin(ang) * (r * 0.92)),
                (cx + math.cos(ang + 0.35) * (r * 0.35), cy + math.sin(ang + 0.35) * (r * 0.35)),
                (cx + math.cos(ang - 0.35) * (r * 0.35), cy + math.sin(ang - 0.35) * (r * 0.35)),
            ])
        pygame.draw.circle(tmp, glow + (235,), (cx, cy), max(4, int(r * 0.42)))
        pygame.draw.circle(tmp, core + (255,), (cx, cy), max(2, int(r * 0.24)))
        if getattr(d, "sage_rasenshuriken", False):
            pygame.draw.circle(tmp, (255, 214, 62, 220), (cx, cy), int(r * 1.04), 3)
    elif getattr(d, "gon_nen_blade", False):
        bl_w = max(24, int(w * 0.48 * flick))
        bl_h = max(10, int(h * 0.45 * flick))
        dir_b = 1 if p.facing >= 0 else -1
        pts_b = [
            (cx - dir_b * bl_w, cy),
            (cx + dir_b * int(bl_w * 0.25), cy - bl_h),
            (cx + dir_b * bl_w, cy),
            (cx + dir_b * int(bl_w * 0.25), cy + bl_h),
        ]
        pygame.draw.polygon(tmp, glow + (225,), pts_b)
        pygame.draw.polygon(tmp, core + (255,), [
            (cx - dir_b * int(bl_w * 0.75), cy),
            (cx + dir_b * int(bl_w * 0.2), cy - max(3, bl_h // 2)),
            (cx + dir_b * int(bl_w * 0.8), cy),
            (cx + dir_b * int(bl_w * 0.2), cy + max(3, bl_h // 2)),
        ])
    elif getattr(d, "gon_shockwave", False):
        sw_w = max(36, int(w * 0.48 * flick))
        sw_h = max(14, int(h * 0.46 * flick))
        pygame.draw.ellipse(tmp, glow + (135,), (cx - sw_w, cy - sw_h, sw_w * 2, sw_h * 2))
        pygame.draw.ellipse(tmp, glow + (225,), (cx - int(sw_w * 0.82), cy - int(sw_h * 0.72), int(sw_w * 1.64), int(sw_h * 1.44)), 4)
        pygame.draw.ellipse(tmp, core + (255,), (cx - int(sw_w * 0.52), cy - int(sw_h * 0.45), int(sw_w * 1.04), int(sw_h * 0.90)))
    elif getattr(d, "frieza_supernova", False):
        r_sn = max(92, int(min(w, h) * 0.48 * flick))
        # Supernova colossal igual a image_8082af.jpg: nucleo vermelho/laranja/amarelo vibrante com celulas de plasma e borda escura
        pygame.draw.circle(tmp, (255, 115, 25) + (95,), (cx, cy), int(r_sn * 1.12))
        pygame.draw.circle(tmp, (215, 26, 8) + (255,), (cx, cy), r_sn)
        pygame.draw.circle(tmp, (248, 62, 12) + (255,), (cx + int(r_sn * 0.08), cy - int(r_sn * 0.05)), max(20, int(r_sn * 0.90)))
        # Celulas/aglomerados incandescentes laranja e amarelo-ouro em camadas
        for k_cl in range(68):
            ang_c = k_cl * 2.3999632 + t * (1.8 if k_cl % 2 == 0 else -1.3) + p.age * 0.04
            rad_f = (((k_cl * 37) % 100) / 100.0) ** 0.58 * 0.84
            px_c = cx + int(math.cos(ang_c) * r_sn * rad_f)
            py_c = cy + int(math.sin(ang_c) * r_sn * rad_f)
            cell_r = max(5, int((11 + (k_cl % 5) * 4) * (1.0 - 0.25 * rad_f) * flick))
            c_tone = (255, 232, 65, 235) if k_cl % 5 == 0 else ((255, 178, 28, 225) if k_cl % 2 == 0 else (255, 112, 18, 215))
            cell_poly = []
            for v_c in range(5):
                av = ang_c * 0.7 + v_c * (math.tau / 5.0)
                jr = cell_r * (0.72 + 0.35 * ((v_c + k_cl) % 3) / 2.0)
                cell_poly.append((px_c + int(math.cos(av) * jr), py_c + int(math.sin(av) * jr * 0.85)))
            pygame.draw.polygon(tmp, c_tone, cell_poly)
        # Pontos de brilho amarelo intenso na regiao central/superior como na foto
        for k_br in range(14):
            ang_b = k_br * 1.95 + t * 2.4
            df_b = 0.14 + 0.52 * ((k_br * 19) % 10) / 10.0
            bx_s = cx + int(math.cos(ang_b) * r_sn * df_b)
            by_s = cy + int(math.sin(ang_b) * r_sn * df_b)
            br_rad = max(6, int((12 + (k_br % 3) * 5) * flick))
            pygame.draw.circle(tmp, (255, 245, 120) + (215,), (bx_s, by_s), br_rad)
        # Anel de borda vermelho-vinho escuro ao redor da esfera
        pygame.draw.circle(tmp, (118, 12, 10) + (250,), (cx, cy), r_sn, 8)
    elif getattr(d, "frieza_purple_stones", False):
        dir_st = 1 if p.facing >= 0 else -1
        # Desenha um enxame de 16 pedras irregulares com bordas roxas indo em direção ao inimigo
        for k_st in range(16):
            ph_st = (t * 9.5 + k_st * 0.37) % 1.0
            sx_o = cx + int((0.5 - ph_st) * (w * 0.72) * dir_st + math.sin(t * 22.0 + k_st * 2.1) * 14)
            sy_o = cy + int(math.sin(k_st * 2.7 + t * 14.0) * (h * 0.42))
            rad_st = max(5, int((8 + (k_st % 4) * 3) * flick))
            rot_st = t * (8.0 + (k_st % 3) * 3.0) * dir_st + k_st * 0.9
            rock_pts = []
            for v_i in range(6):
                ang_v = rot_st + v_i * (math.tau / 6.0)
                j_r = rad_st * (0.72 + 0.36 * ((v_i + k_st) % 3) / 2.0)
                rock_pts.append((sx_o + int(math.cos(ang_v) * j_r), sy_o + int(math.sin(ang_v) * j_r)))
            pygame.draw.polygon(tmp, (155, 48, 235) + (245,), [(px_v + dir_st * 2, py_v) for px_v, py_v in rock_pts])
            pygame.draw.polygon(tmp, (118, 98, 78) + (255,), rock_pts)
            pygame.draw.polygon(tmp, (186, 86, 255) + (255,), rock_pts, 2)
    elif getattr(d, "frieza_purple_pink_orb", False):
        r_pp = max(14, int(min(w, h) * 0.48 * flick))
        pygame.draw.circle(tmp, (255, 95, 195) + (150,), (cx, cy), int(r_pp * 1.28))
        pygame.draw.circle(tmp, (245, 70, 180) + (245,), (cx, cy), r_pp)
        pygame.draw.circle(tmp, (142, 42, 224) + (255,), (cx, cy), max(4, int(r_pp * 0.72)))
        pygame.draw.circle(tmp, (215, 155, 255) + (255,), (cx, cy), max(2, int(r_pp * 0.34)))
    elif getattr(d, "gon_nen_ball", False):
        r_gn = max(14, int(min(w, h) * 0.48 * flick))
        pygame.draw.circle(tmp, glow + (115,), (cx, cy), int(r_gn * 1.32))
        pygame.draw.circle(tmp, glow + (225,), (cx, cy), r_gn)
        pygame.draw.circle(tmp, core + (255,), (cx, cy), max(4, int(r_gn * 0.56)))
    elif getattr(d, "killua_bolt", False):
        bw = max(24, int(w * 0.48 * flick))
        bh = max(12, int(h * 0.45 * flick))
        dir_kl = 1 if p.facing >= 0 else -1
        for k_z in range(2):
            off_y = (k_z * 2 - 1) * max(4, bh // 3)
            pts_z = [
                (cx - dir_kl * bw, cy + off_y),
                (cx - dir_kl * (bw // 2), cy + off_y - bh),
                (cx, cy + off_y + max(3, bh // 2)),
                (cx + dir_kl * (bw // 2), cy + off_y - bh),
                (cx + dir_kl * bw, cy + off_y),
            ]
            pygame.draw.lines(tmp, glow + (225,), False, pts_z, 5)
            pygame.draw.lines(tmp, core + (255,), False, pts_z, 2)
    elif getattr(d, "killua_storm", False):
        r_ks = max(26, int(min(w, h) * 0.48 * flick))
        for k_st in range(8):
            ang_s = t * 24.0 + k_st * (math.tau / 8.0)
            p1 = (cx + int(math.cos(ang_s) * (r_ks * 0.25)), cy + int(math.sin(ang_s) * (r_ks * 0.25)))
            p2 = (cx + int(math.cos(ang_s + 0.35) * (r_ks * 0.68)), cy + int(math.sin(ang_s + 0.35) * (r_ks * 0.68)))
            p3 = (cx + int(math.cos(ang_s - 0.15) * r_ks), cy + int(math.sin(ang_s - 0.15) * r_ks))
            pygame.draw.lines(tmp, glow + (230,), False, [p1, p2, p3], 4)
            pygame.draw.lines(tmp, core + (255,), False, [p1, p2, p3], 2)
    elif getattr(d, "deku_wind", False):
        r_x = max(14, int(w * 0.48 * flick))
        r_y = max(8, int(h * 0.46 * flick))
        pygame.draw.ellipse(tmp, (68, 224, 128) + (175,), (cx - r_x, cy - r_y, r_x * 2, r_y * 2), 3)
        pygame.draw.line(tmp, (230, 255, 240) + (245,), (cx - r_x, cy), (cx + r_x, cy), 3)
    elif getattr(d, "deku_smash_wave", False):
        r_x = max(24, int(w * 0.52 * flick))
        r_y = max(18, int(h * 0.52 * flick))
        dir_dw = 1 if p.facing >= 0 else -1
        for k_w in range(5):
            frac_w = (k_w + 1) / 5.0
            wx_t = cx - dir_dw * int(frac_w * 38)
            wy_t = cy + int(math.sin(t * 32.0 + k_w * 1.4) * 6)
            pygame.draw.arc(tmp, (145, 250, 185) + (int(180 * (1.0 - 0.65 * frac_w)),),
                            (wx_t - r_x, wy_t - r_y, r_x * 2, r_y * 2),
                            -math.pi * 0.45, math.pi * 0.45, 3)
        pygame.draw.circle(tmp, (52, 210, 115) + (135,), (cx, cy), int(max(r_x, r_y) * 1.22))
        pygame.draw.arc(tmp, (68, 224, 128) + (245,),
                        (cx - r_x, cy - r_y, r_x * 2, r_y * 2),
                        -math.pi * 0.50, math.pi * 0.50, 8)
        pygame.draw.arc(tmp, (245, 255, 248) + (255,),
                        (cx - int(r_x * 0.78), cy - int(r_y * 0.78), int(r_x * 1.56), int(r_y * 1.56)),
                        -math.pi * 0.42, math.pi * 0.42, 4)
    elif getattr(d, "deku_fajin_wave", False):
        r_x = max(20, int(w * 0.48 * flick))
        r_y = max(16, int(h * 0.48 * flick))
        pygame.draw.circle(tmp, (58, 218, 178) + (135,), (cx, cy), int(max(r_x, r_y) * 1.20))
        pygame.draw.ellipse(tmp, (72, 195, 235) + (220,), (cx - r_x, cy - r_y, r_x * 2, r_y * 2))
        pygame.draw.ellipse(tmp, (215, 255, 248) + (255,), (cx - int(r_x * 0.55), cy - int(r_y * 0.55), int(r_x * 1.1), int(r_y * 1.1)))
    elif getattr(d, "deku_blackwhip", False):
        dir_b = 1 if p.facing >= 0 else -1
        span_b = max(24, int(w * 0.48))
        start_b = (cx - dir_b * span_b, cy)
        end_b = (cx + dir_b * span_b, cy)
        pts_bw = []
        for k_w in range(9):
            u_w = k_w / 8.0
            wx_p = start_b[0] + (end_b[0] - start_b[0]) * u_w
            wy_p = cy + int(math.sin(t * 28.0 + k_w * 1.3) * 6.0)
            pts_bw.append((wx_p, wy_p))
        if len(pts_bw) >= 2:
            pygame.draw.lines(tmp, (110, 52, 175) + (205,), False, pts_bw, 6)
            pygame.draw.lines(tmp, (18, 12, 26) + (255,), False, pts_bw, 3)
    elif getattr(d, "dio_knives", False):
        dir_k = 1 if p.facing >= 0 else -1
        # Faca do DIO baseada na imagem: cabo marrom com marcações douradas, guarda dourada e lâmina metálica nítida
        pommel_x = cx - dir_k * 22
        guard_x = cx - dir_k * 4
        mid_b_x = cx + dir_k * 12
        tip_x = cx + dir_k * 23

        # Cabo de madeira marrom com contorno escuro
        handle_poly = [
            (pommel_x, cy - 3.5),
            (guard_x, cy - 3.0),
            (guard_x, cy + 3.0),
            (pommel_x, cy + 4.2),
        ]
        pygame.draw.polygon(tmp, (24, 16, 30) + (255,), handle_poly)
        pygame.draw.polygon(tmp, (112, 58, 44) + (255,), handle_poly)
        pygame.draw.polygon(tmp, (24, 16, 30) + (255,), handle_poly, 1)

        # Detalhes/entalhes dourados no cabo (como na foto)
        for k_g in range(4):
            gx_pos = pommel_x + dir_k * (4.0 + k_g * 3.8)
            pygame.draw.line(tmp, (236, 194, 56) + (255,), (gx_pos, cy - 2.2), (gx_pos, cy + 2.2), 1)
        # Pomo triangular dourado na extremidade do cabo
        pom_tri = [
            (pommel_x + dir_k * 1.0, cy - 2.6),
            (pommel_x + dir_k * 1.0, cy + 2.8),
            (pommel_x + dir_k * 5.2, cy + 0.2),
        ]
        pygame.draw.polygon(tmp, (238, 196, 58) + (255,), pom_tri)

        # Guarda metálica dourada
        guard_rect = (min(guard_x - dir_k * 2, guard_x + dir_k * 2), cy - 5.5, 4, 11)
        pygame.draw.rect(tmp, (24, 16, 30) + (255,), guard_rect)
        pygame.draw.rect(tmp, (226, 178, 44) + (255,), (guard_rect[0] + 1, guard_rect[1] + 1, max(1, guard_rect[2] - 2), max(1, guard_rect[3] - 2)))

        # Lâmina metálica com chanfro/fio brilhante e ponta pontiaguda
        blade_full = [
            (guard_x + dir_k * 2, cy - 3.6),
            (mid_b_x, cy - 3.6),
            (tip_x, cy),
            (mid_b_x, cy + 3.6),
            (guard_x + dir_k * 2, cy + 3.6),
        ]
        pygame.draw.polygon(tmp, (24, 16, 30) + (255,), blade_full)
        pygame.draw.polygon(tmp, (176, 186, 200) + (255,), blade_full)
        bevel_poly = [
            (guard_x + dir_k * 2, cy - 1.2),
            (mid_b_x, cy - 1.2),
            (tip_x - dir_k * 1, cy),
            (mid_b_x, cy + 1.4),
            (guard_x + dir_k * 2, cy + 1.4),
        ]
        pygame.draw.polygon(tmp, (238, 244, 252) + (255,), bevel_poly)
        pygame.draw.line(tmp, (252, 255, 255) + (255,), (guard_x + dir_k * 2, cy - 1.2), (mid_b_x, cy - 1.2), 1)
        pygame.draw.polygon(tmp, (24, 16, 30) + (255,), blade_full, 1)
    elif getattr(d, "dio_stingy_eyes", False):
        dir_s = 1 if p.facing >= 0 else -1
        for k_s, dy_s in enumerate((-4, 4)):
            sy_p = cy + dy_s
            pygame.draw.line(tmp, glow + (195,), (cx - dir_s * 18, sy_p), (cx + dir_s * 24, sy_p), 6)
            pygame.draw.line(tmp, core + (255,), (cx - dir_s * 20, sy_p), (cx + dir_s * 26, sy_p), 2)
    elif getattr(d, 'wb_quake_wave', False) or getattr(d, 'wb_quake_mega', False) or getattr(d, 'wb_quake_air', False) or getattr(d, 'wb_fissure_ground', False) or getattr(d, 'wb_space_crack', False):
        qw_x = max(28, int(w * 0.48 * flick))
        qw_y = max(28, int(h * 0.48 * flick))
        if getattr(d, 'wb_quake_mega', False):
            qw_x = int(qw_x * 1.4)
            qw_y = int(qw_y * 1.4)
        pygame.draw.circle(tmp, (125, 215, 255) + (155,), (cx, cy), int(max(qw_x, qw_y) * 1.12), 4)
        pygame.draw.circle(tmp, (235, 250, 255) + (235,), (cx, cy), int(max(qw_x, qw_y) * 0.85), 2)
        for k_q in range(10):
            aq = k_q * (math.tau / 10.0) + t * 4.0
            qx_e = cx + int(math.cos(aq) * qw_x * 0.92)
            qy_e = cy + int(math.sin(aq) * qw_y * 0.92)
            pygame.draw.line(tmp, (245, 253, 255) + (245,), (cx, cy), (qx_e, qy_e), 2)
    elif getattr(d, 'aizen_kurohitsugi', False) or getattr(d, 'aizen_kurohitsugi_mega', False) or getattr(d, 'aizen_kurohitsugi_celestial', False):
        bw_k = max(26, int(w * 0.44 * flick))
        bh_k = max(34, int(h * 0.48 * flick))
        if getattr(d, 'aizen_kurohitsugi_mega', False) or getattr(d, 'aizen_kurohitsugi_celestial', False):
            bw_k = int(bw_k * 1.45)
            bh_k = int(bh_k * 1.45)
        box_r = pygame.Rect(cx - bw_k, cy - bh_k, bw_k * 2, bh_k * 2)
        pygame.draw.rect(tmp, (14, 10, 22) + (248,), box_r)
        pygame.draw.rect(tmp, (165, 85, 255) + (235,), box_r, 3)
        for k_ln in range(-3, 4):
            off_l = int(k_ln * (bw_k * 0.25))
            pygame.draw.line(tmp, (195, 130, 255) + (210,), (cx + off_l, cy - bh_k), (cx + off_l, cy + bh_k), 2)
            pygame.draw.line(tmp, (110, 210, 255) + (185,), (cx - bw_k, cy + off_l), (cx + bw_k, cy + off_l), 1)
    elif getattr(d, 'aizen_sokatsui', False):
        rs_x = max(18, int(w * 0.48 * flick))
        rs_y = max(18, int(h * 0.48 * flick))
        pygame.draw.circle(tmp, (45, 130, 255) + (150,), (cx, cy), int(max(rs_x, rs_y) * 1.25))
        pygame.draw.ellipse(tmp, (75, 175, 255) + (235,), (cx - rs_x, cy - rs_y, rs_x * 2, rs_y * 2))
        pygame.draw.ellipse(tmp, (225, 248, 255) + (255,), (cx - int(rs_x * 0.55), cy - int(rs_y * 0.55), int(rs_x * 1.1), int(rs_y * 1.1)))
    elif getattr(d, 'aizen_byakurai', False):
        dir_by = 1 if p.facing >= 0 else -1
        ln_by = max(32, int(w * 0.52))
        pygame.draw.line(tmp, (110, 210, 255) + (220,), (cx - dir_by * ln_by, cy), (cx + dir_by * ln_by, cy), 7)
        pygame.draw.line(tmp, (245, 252, 255) + (255,), (cx - dir_by * ln_by, cy), (cx + dir_by * ln_by, cy), 3)
    elif getattr(d, 'aizen_reiatsu_wave', False):
        rw_x = max(26, int(w * 0.50 * flick))
        rw_y = max(24, int(h * 0.48 * flick))
        pygame.draw.ellipse(tmp, (135, 75, 235) + (145,), (cx - rw_x, cy - rw_y, rw_x * 2, rw_y * 2), 4)
        pygame.draw.ellipse(tmp, (185, 145, 255) + (215,), (cx - int(rw_x * 0.72), cy - int(rw_y * 0.72), int(rw_x * 1.44), int(rw_y * 1.44)), 2)
    elif getattr(d, "goku_black_lo_orb", False):
        r_lo = max(24, int(min(w, h) * 0.44 * flick))
        pygame.draw.circle(tmp, (255, 224, 62, 255), (cx, cy), r_lo + 4)
        pygame.draw.circle(tmp, (16, 14, 22, 255), (cx, cy), r_lo)
        pygame.draw.circle(tmp, (255, 214, 48, 255), (cx, cy), r_lo, 4)
        pygame.draw.circle(tmp, (42, 36, 56, 180), (cx - int(r_lo * 0.22), cy - int(r_lo * 0.22)), max(4, int(r_lo * 0.35)))
    elif getattr(d, "zamasu_lo_orb", False):
        r_zl = max(24, int(min(w, h) * 0.44 * flick))
        pygame.draw.circle(tmp, (255, 72, 168, 255), (cx, cy), r_zl + 4)
        pygame.draw.circle(tmp, (16, 14, 22, 255), (cx, cy), r_zl)
        pygame.draw.circle(tmp, (255, 62, 162, 255), (cx, cy), r_zl, 4)
        pygame.draw.circle(tmp, (48, 24, 46, 180), (cx - int(r_zl * 0.22), cy - int(r_zl * 0.22)), max(4, int(r_zl * 0.35)))
    elif getattr(d, "zamasu_ki_blast", False):
        # Ki blast divino de Kaioshin: feixe/esfera de energia lilás-dourada com núcleo branco brilhante (não verde sólido)
        rw_zk = max(14, int(w * 0.46 * flick))
        rh_zk = max(10, int(h * 0.44 * flick))
        dir_zk = 1 if p.facing >= 0 else -1
        for k_t in range(4):
            ox_t = -dir_zk * (k_t + 1) * 7
            pygame.draw.ellipse(tmp, (158, 86, 245, max(35, 130 - k_t * 28)), (cx - rw_zk + ox_t, cy - rh_zk, rw_zk * 2, rh_zk * 2))
        pygame.draw.ellipse(tmp, (186, 108, 255, 225), (cx - rw_zk, cy - rh_zk, rw_zk * 2, rh_zk * 2))
        pygame.draw.ellipse(tmp, (248, 235, 255, 255), (cx - int(rw_zk * 0.62), cy - int(rh_zk * 0.55), int(rw_zk * 1.24), int(rh_zk * 1.1)))
    elif getattr(d, "zamasu_justice_pillar", False):
        # Pilar divino celeste/lilás surgindo do solo com raios dourados
        pw_z = max(24, int(w * 0.42 * flick))
        ph_z = max(90, int(h * 0.85))
        pygame.draw.rect(tmp, (155, 78, 242, 115), (cx - int(pw_z * 1.35), cy - ph_z // 2, int(pw_z * 2.7), ph_z))
        pygame.draw.rect(tmp, (204, 132, 255, 215), (cx - pw_z // 2, cy - ph_z // 2, pw_z, ph_z))
        pygame.draw.rect(tmp, (252, 245, 255, 255), (cx - max(4, pw_z // 4), cy - ph_z // 2, max(8, pw_z // 2), ph_z))
        for k_sp in range(-2, 3):
            sx_z = cx + k_sp * 14
            pygame.draw.line(tmp, (255, 224, 92, 230), (sx_z, cy + ph_z // 2), (sx_z + k_sp * 6, cy - ph_z // 2), 2)
    elif getattr(d, "zamasu_lightning_abs", False):
        # Lightning of Absolution: descarga elétrica divina lilás/dourada caindo do céu
        r_la = max(38, int(min(w, h) * 0.46 * flick))
        pygame.draw.ellipse(tmp, (148, 72, 238, 105), (cx - int(r_la * 1.2), cy - int(r_la * 0.6), int(r_la * 2.4), int(r_la * 1.2)))
        for k_zl in range(12):
            ang_z = (k_zl * math.tau / 12.0) + t * 14.0
            p0_z = (cx + int(math.cos(ang_z) * 8), cy - r_la + int(math.sin(ang_z) * 14))
            p1_z = (cx + int(math.cos(ang_z + 0.35) * (r_la * 0.65)), cy + int(math.sin(ang_z) * 18))
            p2_z = (cx + int(math.cos(ang_z - 0.25) * r_la), cy + r_la)
            pygame.draw.lines(tmp, (186, 108, 255, 240), False, [p0_z, p1_z, p2_z], 4)
            pygame.draw.lines(tmp, (252, 242, 255, 255), False, [p0_z, p1_z, p2_z], 2)
    elif getattr(d, "zamasu_blades_judgment", False):
        # Blades of Judgment: lâminas de energia lilás-violeta com fios brancos
        r_bj = max(24, int(min(w, h) * 0.44 * flick))
        for k_bj in range(6):
            ang_bj = t * 18.0 + k_bj * (math.tau / 6.0)
            bx_j = cx + int(math.cos(ang_bj) * (r_bj * 0.55))
            by_j = cy + int(math.sin(ang_bj) * (r_bj * 0.55))
            tip_j = (bx_j + int(math.cos(ang_bj) * 22), by_j + int(math.sin(ang_bj) * 22))
            w1_j = (bx_j + int(math.cos(ang_bj + 2.2) * 9), by_j + int(math.sin(ang_bj + 2.2) * 9))
            w2_j = (bx_j + int(math.cos(ang_bj - 2.2) * 9), by_j + int(math.sin(ang_bj - 2.2) * 9))
            pygame.draw.polygon(tmp, (176, 92, 252, 245), [tip_j, w1_j, w2_j])
            pygame.draw.polygon(tmp, (248, 232, 255, 255), [tip_j, w1_j, w2_j], 1)
    elif getattr(d, "aizen_hado_99", False):
        # Hadō #99: blocos e pilares levantados do solo moldados em CINCO dragões gigantes de energia/pedra + Reiatsu roxo/dourado
        r_99 = max(56, int(min(w, h) * 0.48 * flick))
        pygame.draw.circle(tmp, (128, 52, 232, 95), (cx, cy), int(r_99 * 1.28))
        for k_bl in range(8):
            ang_b = (k_bl * math.tau / 8.0) + t * 2.2
            bx_p = cx + int(math.cos(ang_b) * (r_99 * 0.72))
            by_p = cy + int(math.sin(ang_b) * (r_99 * 0.58))
            bw_p, bh_p = 18, 28
            brect = pygame.Rect(bx_p - bw_p // 2, by_p - bh_p // 2, bw_p, bh_p)
            pygame.draw.rect(tmp, (54, 46, 68, 225), brect)
            pygame.draw.rect(tmp, (186, 118, 255, 245), brect, 2)
        for d_idx in range(5):
            dir_99 = 1 if p.facing >= 0 else -1
            pts_dr = []
            for seg_i in range(9):
                u_s = seg_i / 8.0
                sx_d = cx + dir_99 * int((u_s - 0.35) * r_99 * 2.1)
                sy_d = cy + int((d_idx - 2) * 16 + math.sin(u_s * 6.5 - t * 14.0 + d_idx * 1.3) * (18 * (0.4 + 0.6 * u_s)))
                pts_dr.append((sx_d, sy_d))
            if len(pts_dr) >= 2:
                pygame.draw.lines(tmp, (72, 48, 96, 235), False, pts_dr, 12)
                pygame.draw.lines(tmp, (196, 118, 255, 250), False, pts_dr, 6)
                pygame.draw.lines(tmp, (252, 240, 255, 255), False, pts_dr, 2)
                hx_d, hy_d = pts_dr[-1]
                pygame.draw.circle(tmp, (186, 92, 255, 245), (hx_d, hy_d), 10)
                pygame.draw.circle(tmp, (255, 232, 110, 255), (hx_d + dir_99 * 4, hy_d - 2), 4)
    elif getattr(d, "ichigo_tybw_getsuga", False):
        dir_ig = 1 if p.facing >= 0 else -1
        gw_i = max(24, int(w * 0.48 * flick))
        gh_i = max(28, int(h * 0.48 * flick))
        arc_pts_o = []
        arc_pts_i = []
        for k_g in range(-7, 8):
            ang_g = (k_g / 7.0) * 1.15
            px_o = cx + dir_ig * int(math.cos(ang_g) * gw_i * 0.65)
            py_o = cy + int(math.sin(ang_g) * gh_i)
            px_i = cx + dir_ig * int(math.cos(ang_g) * gw_i * 0.35 - dir_ig * 8)
            py_i = cy + int(math.sin(ang_g) * gh_i * 0.85)
            arc_pts_o.append((px_o, py_o))
            arc_pts_i.append((px_i, py_i))
        poly_g = arc_pts_o + list(reversed(arc_pts_i))
        if len(poly_g) >= 3:
            pygame.draw.polygon(tmp, (14, 16, 26, 248), poly_g)
            pygame.draw.polygon(tmp, (36, 178, 255, 240), poly_g, 5)
            pygame.draw.lines(tmp, (215, 248, 255, 255), False, arc_pts_o, 2)
        for k_gp in range(5):
            px_gp = cx - dir_ig * (12 + k_gp * 11)
            py_gp = cy + int(math.sin(t * 16.0 + k_gp * 1.4) * (gh_i * 0.55))
            pygame.draw.circle(tmp, (65, 198, 255, max(50, 220 - k_gp * 35)), (px_gp, py_gp), max(2, 5 - k_gp // 2))
    elif getattr(d, "ichigo_tybw_low_getsuga", False):
        dir_lg = 1 if p.facing >= 0 else -1
        gw_l = max(28, int(w * 0.48 * flick))
        gh_l = max(12, int(h * 0.44 * flick))
        pts_lo = []
        pts_li = []
        for k_l in range(-6, 7):
            ang_l = (k_l / 6.0) * 1.05
            pts_lo.append((cx + dir_lg * int(math.cos(ang_l) * gw_l * 0.65), cy + int(math.sin(ang_l) * gh_l)))
            pts_li.append((cx + dir_lg * int(math.cos(ang_l) * gw_l * 0.32 - dir_lg * 6), cy + int(math.sin(ang_l) * gh_l * 0.75)))
        poly_l = pts_lo + list(reversed(pts_li))
        if len(poly_l) >= 3:
            pygame.draw.polygon(tmp, (14, 16, 26, 248), poly_l)
            pygame.draw.polygon(tmp, (36, 178, 255, 240), poly_l, 4)
            pygame.draw.lines(tmp, (215, 248, 255, 255), False, pts_lo, 2)
    elif getattr(d, "ichigo_tybw_piercing_getsuga", False):
        bw_pg = max(36, int(w * 0.48 * flick))
        bh_pg = max(16, int(h * 0.44 * flick))
        pygame.draw.rect(tmp, (28, 162, 255, 130), (cx - bw_pg, cy - int(bh_pg * 1.35), bw_pg * 2, int(bh_pg * 2.7)))
        pygame.draw.rect(tmp, (14, 16, 26, 248), (cx - bw_pg, cy - bh_pg, bw_pg * 2, bh_pg * 2))
        pygame.draw.rect(tmp, (68, 205, 255, 245), (cx - bw_pg, cy - bh_pg, bw_pg * 2, bh_pg * 2), 3)
        pygame.draw.line(tmp, (225, 250, 255, 255), (cx - bw_pg, cy - bh_pg), (cx + bw_pg, cy - bh_pg), 2)
        pygame.draw.line(tmp, (225, 250, 255, 255), (cx - bw_pg, cy + bh_pg), (cx + bw_pg, cy + bh_pg), 2)
    elif getattr(d, "ichigo_tybw_jujisho", False):
        r_jj = max(44, int(min(w, h) * 0.46 * flick))
        pygame.draw.circle(tmp, (36, 165, 255, 95), (cx, cy), int(r_jj * 1.25))
        for ang_c in (-0.785, 0.785):
            dx_c, dy_c = math.cos(ang_c), math.sin(ang_c)
            p_start = (cx - int(dx_c * r_jj), cy - int(dy_c * r_jj))
            p_end = (cx + int(dx_c * r_jj), cy + int(dy_c * r_jj))
            pygame.draw.line(tmp, (32, 160, 255, 240), p_start, p_end, 16)
            pygame.draw.line(tmp, (14, 14, 24, 250), p_start, p_end, 8)
            pygame.draw.line(tmp, (205, 245, 255, 255), p_start, p_end, 3)
        pygame.draw.circle(tmp, (255, 255, 255, 255), (cx, cy), max(6, int(r_jj * 0.16)))
    elif getattr(d, "ichigo_tybw_horn_getsuga", False):
        dir_hg = 1 if p.facing >= 0 else -1
        rw_h = max(64, int(w * 0.50 * flick))
        rh_h = max(64, int(h * 0.50 * flick))
        pygame.draw.ellipse(tmp, (24, 158, 255, 130), (cx - int(rw_h * 1.15), cy - int(rh_h * 1.15), int(rw_h * 2.3), int(rh_h * 2.3)))
        pts_ho = []
        pts_hi = []
        for k_h in range(-9, 10):
            ang_h = (k_h / 9.0) * 1.32
            pts_ho.append((cx + dir_hg * int(math.cos(ang_h) * rw_h * 0.75), cy + int(math.sin(ang_h) * rh_h)))
            pts_hi.append((cx + dir_hg * int(math.cos(ang_h) * rw_h * 0.36 - dir_hg * 14), cy + int(math.sin(ang_h) * rh_h * 0.88)))
        poly_h = pts_ho + list(reversed(pts_hi))
        if len(poly_h) >= 3:
            pygame.draw.polygon(tmp, (12, 14, 24, 252), poly_h)
            pygame.draw.polygon(tmp, (48, 195, 255, 245), poly_h, 6)
            pygame.draw.lines(tmp, (220, 250, 255, 255), False, pts_ho, 3)
    elif getattr(d, "ichigo_tybw_reiatsu_burst", False):
        r_rb = max(42, int(min(w, h) * 0.45 * flick))
        pygame.draw.circle(tmp, (38, 175, 255, 110), (cx, cy), r_rb)
        pygame.draw.circle(tmp, (16, 18, 32, 195), (cx, cy), int(r_rb * 0.65))
        pygame.draw.circle(tmp, (165, 236, 255, 245), (cx, cy), int(r_rb * 0.82), 3)
    elif getattr(d, "rukia_ice_wave", False):
        dir_rk = 1 if p.facing >= 0 else -1
        rw_i = max(24, int(w * 0.46 * flick))
        rh_i = max(18, int(h * 0.44 * flick))
        pygame.draw.ellipse(tmp, (150, 224, 255, 130), (cx - rw_i, cy - rh_i, rw_i * 2, rh_i * 2))
        pygame.draw.ellipse(tmp, (238, 250, 255, 240), (cx - int(rw_i * 0.72), cy - int(rh_i * 0.72), int(rw_i * 1.44), int(rh_i * 1.44)))
        for k_ic in range(4):
            ang_ic = -0.8 + k_ic * 0.52
            tip_i = (cx + dir_rk * int(math.cos(ang_ic) * rw_i * 0.9), cy + int(math.sin(ang_ic) * rh_i * 0.9))
            b1_i = (cx + int(math.cos(ang_ic + 1.4) * 9), cy + int(math.sin(ang_ic + 1.4) * 9))
            b2_i = (cx + int(math.cos(ang_ic - 1.4) * 9), cy + int(math.sin(ang_ic - 1.4) * 9))
            pygame.draw.polygon(tmp, (125, 212, 255, 235), [tip_i, b1_i, b2_i])
            pygame.draw.polygon(tmp, (250, 253, 255, 255), [tip_i, b1_i, b2_i], 1)
    elif getattr(d, "rukia_tsukishiro", False):
        r_ts = max(36, int(min(w, h) * 0.46 * flick))
        pygame.draw.ellipse(tmp, (220, 245, 255, 95), (cx - int(r_ts * 1.15), cy - int(r_ts * 0.42), int(r_ts * 2.3), int(r_ts * 0.84)))
        pygame.draw.ellipse(tmp, (245, 252, 255, 225), (cx - r_ts, cy - int(r_ts * 0.34), r_ts * 2, int(r_ts * 0.68)), 3)
        pw_t = max(14, int(r_ts * 0.42))
        ph_t = max(48, int(r_ts * 1.35))
        pygame.draw.rect(tmp, (165, 228, 255, 195), (cx - pw_t // 2, cy - ph_t, pw_t, ph_t))
        pygame.draw.rect(tmp, (248, 253, 255, 250), (cx - pw_t // 4, cy - ph_t, pw_t // 2, ph_t))
    elif getattr(d, "rukia_hakuren", False):
        dir_hk = 1 if p.facing >= 0 else -1
        hw_r = max(42, int(w * 0.48 * flick))
        hh_r = max(34, int(h * 0.46 * flick))
        pygame.draw.ellipse(tmp, (135, 218, 255, 130), (cx - hw_r, cy - hh_r, hw_r * 2, hh_r * 2))
        pygame.draw.ellipse(tmp, (244, 251, 255, 245), (cx - int(hw_r * 0.75), cy - int(hh_r * 0.75), int(hw_r * 1.5), int(hh_r * 1.5)))
        for k_hr in range(6):
            ang_hr = -1.1 + k_hr * 0.44
            p_tip = (cx + dir_hk * int(math.cos(ang_hr) * hw_r), cy + int(math.sin(ang_hr) * hh_r))
            pygame.draw.line(tmp, (96, 196, 255, 235), (cx, cy), p_tip, 4)
            pygame.draw.line(tmp, (252, 254, 255, 255), (cx, cy), p_tip, 2)
    elif getattr(d, "rukia_shirafune", False):
        dir_sf = 1 if p.facing >= 0 else -1
        sl_r = max(48, int(w * 0.48 * flick))
        sw_r = max(12, int(h * 0.36 * flick))
        p_a = (cx - dir_sf * (sl_r // 2), cy)
        p_b = (cx + dir_sf * sl_r, cy)
        pygame.draw.line(tmp, (140, 222, 255, 210), p_a, p_b, max(4, sw_r))
        pygame.draw.line(tmp, (250, 253, 255, 255), p_a, p_b, max(2, sw_r // 2))
    elif getattr(d, "rukia_ice_prison", False):
        r_ip = max(38, int(min(w, h) * 0.46 * flick))
        for k_ip in range(6):
            ang_ip = k_ip * (math.tau / 6.0) + t * 2.0
            px_i = cx + int(math.cos(ang_ip) * r_ip * 0.72)
            py_i = cy + int(math.sin(ang_ip) * r_ip * 0.62)
            cr_pts = [
                (px_i, py_i - 16),
                (px_i + 7, py_i),
                (px_i, py_i + 14),
                (px_i - 7, py_i),
            ]
            pygame.draw.polygon(tmp, (150, 226, 255, 225), cr_pts)
            pygame.draw.polygon(tmp, (252, 254, 255, 255), cr_pts, 2)
    elif getattr(d, "rukia_glacial_burst", False):
        r_gb = max(48, int(min(w, h) * 0.48 * flick))
        pygame.draw.circle(tmp, (150, 226, 255, 115), (cx, cy), r_gb)
        pygame.draw.circle(tmp, (242, 251, 255, 235), (cx, cy), int(r_gb * 0.76), 4)
        for k_gb in range(8):
            ang_gb = k_gb * (math.tau / 8.0)
            gx_p = cx + int(math.cos(ang_gb) * r_gb * 0.85)
            gy_p = cy + int(math.sin(ang_gb) * r_gb * 0.85)
            pygame.draw.circle(tmp, (252, 254, 255, 250), (gx_p, gy_p), 5)
    elif getattr(d, "rukia_bankai_togame", False):
        r_bt = max(68, int(min(w, h) * 0.50 * flick))
        pygame.draw.circle(tmp, (220, 244, 255, 130), (cx, cy), r_bt)
        pygame.draw.circle(tmp, (125, 208, 255, 220), (cx, cy), int(r_bt * 0.82), 5)
        pygame.draw.circle(tmp, (252, 254, 255, 250), (cx, cy), int(r_bt * 0.45))
    elif getattr(d, "rukia_absolute_zero", False):
        rw_az = max(78, int(w * 0.50 * flick))
        rh_az = max(72, int(h * 0.50 * flick))
        pygame.draw.ellipse(tmp, (165, 232, 255, 135), (cx - rw_az, cy - rh_az, rw_az * 2, rh_az * 2))
        pygame.draw.ellipse(tmp, (246, 252, 255, 245), (cx - int(rw_az * 0.78), cy - int(rh_az * 0.78), int(rw_az * 1.56), int(rh_az * 1.56)))
        for k_az in range(10):
            ang_az = k_az * (math.tau / 10.0) + t * 3.0
            ax_p = cx + int(math.cos(ang_az) * rw_az * 0.88)
            ay_p = cy + int(math.sin(ang_az) * rh_az * 0.88)
            c_pts = [
                (ax_p, ay_p - 18),
                (ax_p + 10, ay_p),
                (ax_p, ay_p + 18),
                (ax_p - 10, ay_p),
            ]
            pygame.draw.polygon(tmp, (132, 214, 255, 235), c_pts)
            pygame.draw.polygon(tmp, (255, 255, 255, 255), c_pts, 2)
    elif getattr(d, "ulquiorra_cero", False):
        dir_uq = 1 if p.facing >= 0 else -1
        bw_c = max(48, int(w * 0.50 * flick))
        bh_c = max(14, int(h * 0.44 * flick))
        x_left = cx - bw_c if dir_uq >= 0 else cx - bw_c
        # Raio contínuo tipo Kamehameha: aura verde externa, corpo verde vibrante e núcleo branco-esmeralda
        pygame.draw.rect(tmp, (42, 224, 124, 110), (x_left, cy - int(bh_c * 1.55), bw_c * 2, int(bh_c * 3.1)))
        pygame.draw.rect(tmp, (48, 226, 130, 235), (x_left, cy - bh_c, bw_c * 2, bh_c * 2))
        pygame.draw.rect(tmp, (120, 252, 175, 250), (x_left, cy - int(bh_c * 0.62), bw_c * 2, max(4, int(bh_c * 1.24))))
        pygame.draw.rect(tmp, (235, 255, 244, 255), (x_left, cy - int(bh_c * 0.28), bw_c * 2, max(2, int(bh_c * 0.56))))
        # Faíscas/raios energéticos ao longo do feixe contínuo
        for k_cp in range(6):
            px_cp = cx - dir_uq * (bw_c - 8 - k_cp * max(8, (bw_c * 2) // 6))
            py_cp = cy + int(math.sin(t * 20.0 + k_cp * 1.5) * (bh_c * 1.15))
            pygame.draw.circle(tmp, (165, 255, 205, 235), (px_cp, py_cp), 3)
    elif getattr(d, "ulquiorra_low_cero", False):
        dir_lc = 1 if p.facing >= 0 else -1
        bw_l = max(46, int(w * 0.50 * flick))
        bh_l = max(10, int(h * 0.44 * flick))
        pygame.draw.rect(tmp, (42, 224, 124, 110), (cx - bw_l, cy - int(bh_l * 1.5), bw_l * 2, int(bh_l * 3.0)))
        pygame.draw.rect(tmp, (48, 226, 130, 235), (cx - bw_l, cy - bh_l, bw_l * 2, bh_l * 2))
        pygame.draw.rect(tmp, (232, 255, 242, 255), (cx - bw_l, cy - max(2, bh_l // 2), bw_l * 2, max(3, bh_l)))
    elif getattr(d, "ulquiorra_cero_oscuras", False):
        r_co = max(48, int(min(w, h) * 0.48 * flick))
        pygame.draw.circle(tmp, (42, 228, 124, 145), (cx, cy), int(r_co * 1.18))
        pygame.draw.circle(tmp, (14, 14, 20, 252), (cx, cy), int(r_co * 0.86))
        pygame.draw.circle(tmp, (68, 245, 148, 245), (cx, cy), int(r_co * 0.86), 5)
        for k_co in range(8):
            ang_co = k_co * (math.tau / 8.0) + t * 2.5
            ox_c = cx + int(math.cos(ang_co) * r_co * 0.95)
            oy_c = cy + int(math.sin(ang_co) * r_co * 0.95)
            pygame.draw.circle(tmp, (92, 252, 165, 235), (ox_c, oy_c), 4)
    elif getattr(d, "ulquiorra_prison", False):
        r_pr = max(34, int(min(w, h) * 0.46 * flick))
        pygame.draw.circle(tmp, (56, 228, 138, 105), (cx, cy), r_pr)
        pygame.draw.circle(tmp, (145, 255, 192, 240), (cx, cy), r_pr, 3)
        pygame.draw.circle(tmp, (220, 255, 235, 220), (cx, cy), int(r_pr * 0.55), 2)
    elif getattr(d, "ulquiorra_reiatsu_burst", False):
        r_rb = max(46, int(min(w, h) * 0.48 * flick))
        pygame.draw.circle(tmp, (42, 220, 124, 120), (cx, cy), r_rb)
        pygame.draw.circle(tmp, (14, 14, 20, 215), (cx, cy), int(r_rb * 0.65))
        pygame.draw.circle(tmp, (92, 248, 162, 245), (cx, cy), int(r_rb * 0.85), 4)
    elif getattr(d, "ulquiorra_murcielago_slash", False):
        dir_ms = 1 if p.facing >= 0 else -1
        mw_s = max(42, int(w * 0.48 * flick))
        mh_s = max(24, int(h * 0.44 * flick))
        slash_pts = [
            (cx - dir_ms * mw_s, cy + mh_s),
            (cx + dir_ms * int(mw_s * 0.4), cy - int(mh_s * 0.2)),
            (cx + dir_ms * mw_s, cy - mh_s),
            (cx + dir_ms * int(mw_s * 0.1), cy + int(mh_s * 0.25)),
        ]
        pygame.draw.polygon(tmp, (56, 235, 142, 235), slash_pts)
        pygame.draw.polygon(tmp, (225, 255, 236, 255), slash_pts, 2)
    elif getattr(d, "ulquiorra_lanza", False):
        dir_lz = 1 if p.facing >= 0 else -1
        ll_z = max(56, int(w * 0.48 * flick))
        lw_z = max(12, int(h * 0.36 * flick))
        p_tail = (cx - dir_lz * ll_z, cy)
        p_tip = (cx + dir_lz * ll_z, cy)
        pygame.draw.line(tmp, (52, 228, 134, 150), p_tail, p_tip, lw_z * 2)
        pygame.draw.line(tmp, (130, 252, 184, 245), p_tail, p_tip, lw_z)
        pygame.draw.line(tmp, (240, 255, 246, 255), p_tail, p_tip, max(2, lw_z // 2))
        head_tri = [
            (cx + dir_lz * (ll_z + 14), cy),
            (cx + dir_lz * (ll_z - 8), cy - lw_z),
            (cx + dir_lz * (ll_z - 8), cy + lw_z),
        ]
        pygame.draw.polygon(tmp, (235, 255, 244, 255), head_tri)
    elif getattr(d, "ulquiorra_segunda_etapa_cero", False):
        dir_se = 1 if p.facing >= 0 else -1
        bw_se = max(68, int(w * 0.50 * flick))
        bh_se = max(24, int(h * 0.44 * flick))
        x_se = cx - bw_se
        # Feixe contínuo gigantesco tipo Kamehameha (Cero Oscuras da Segunda Etapa):
        # aura verde externa, corpo negro/verde-escuro, faixa verde brilhante e núcleo branco-esmeralda
        pygame.draw.rect(tmp, (42, 235, 128, 125), (x_se, cy - int(bh_se * 1.45), bw_se * 2, int(bh_se * 2.9)))
        pygame.draw.rect(tmp, (14, 14, 22, 250), (x_se, cy - bh_se, bw_se * 2, bh_se * 2))
        pygame.draw.rect(tmp, (56, 238, 138, 245), (x_se, cy - int(bh_se * 0.68), bw_se * 2, max(6, int(bh_se * 1.36))))
        pygame.draw.rect(tmp, (16, 18, 28, 245), (x_se, cy - int(bh_se * 0.36), bw_se * 2, max(4, int(bh_se * 0.72))))
        pygame.draw.rect(tmp, (224, 255, 238, 255), (x_se, cy - int(bh_se * 0.14), bw_se * 2, max(2, int(bh_se * 0.28))))
        # Raios e partículas ao longo do feixe contínuo
        for k_sb in range(7):
            px_sb = cx - dir_se * (bw_se - 10 - k_sb * max(10, (bw_se * 2) // 7))
            py_sb = cy + int(math.sin(t * 22.0 + k_sb * 1.4) * (bh_se * 1.05))
            pygame.draw.circle(tmp, (140, 255, 192, 240), (px_sb, py_sb), 4)
    if getattr(d, "megumi_divine_dog", False):
        pygame.draw.ellipse(tmp, (12, 14, 24, 155), (cx - 34, min(h - 14, cy + 28), 68, 14))
        # Cão Divino (Totality / Demon Dog) — lobo sombrio com crina/cauda espetada, 7 pontos vermelhos na testa, focinho e pata brancos
        r_dd = max(28, int(max(w, h) * 0.58 * flick))
        fd = 1 if p.facing >= 0 else -1
        w_anim = math.sin(t * 22.0 + p.age * 0.45)
        c_dark = (22, 24, 38, 255)
        c_shade = (38, 42, 62, 255)
        c_white = (232, 236, 242, 255)
        c_red = (212, 32, 46, 255)
        c_eye = (252, 226, 54, 255)
        # Cauda e crina longa ondulante atrás do dorso
        for k_sp in range(7):
            sp_ang = -2.55 + k_sp * 0.22 + w_anim * 0.08
            sp_len = r_dd * (1.28 - (k_sp % 3) * 0.16)
            p_tip = (cx + fd * int(math.cos(sp_ang) * sp_len), cy + int(math.sin(sp_ang) * sp_len))
            p_b1 = (cx - fd * int(r_dd * 0.15), cy - int(r_dd * 0.45) + k_sp * 3)
            p_b2 = (cx - fd * int(r_dd * 0.35), cy + int(r_dd * 0.10) + k_sp * 3)
            pygame.draw.polygon(tmp, c_dark if k_sp % 2 == 0 else c_shade, [p_b1, p_tip, p_b2])
        # Tronco e perna traseira escura
        pygame.draw.polygon(tmp, c_dark, [(cx - fd * int(r_dd * 0.78), cy + int(r_dd * 0.38)), (cx - fd * int(r_dd * 0.55), cy - int(r_dd * 0.25)), (cx + fd * int(r_dd * 0.35), cy - int(r_dd * 0.22)), (cx + fd * int(r_dd * 0.15), cy + int(r_dd * 0.42))])
        # Pata dianteira branca musculosa com garras escuras
        arm_x = cx + fd * int(r_dd * 0.22 + w_anim * 4)
        arm_y = cy + int(r_dd * 0.08)
        pygame.draw.polygon(tmp, c_white, [(arm_x - fd * int(r_dd * 0.10), arm_y), (arm_x + fd * int(r_dd * 0.16), arm_y + int(r_dd * 0.05)), (arm_x + fd * int(r_dd * 0.32), cy + int(r_dd * 0.62)), (arm_x - fd * int(r_dd * 0.12), cy + int(r_dd * 0.64))])
        for g_i in range(3):
            pygame.draw.line(tmp, c_dark, (arm_x + fd * int(r_dd * (0.12 + g_i * 0.09)), cy + int(r_dd * 0.62)), (arm_x + fd * int(r_dd * (0.18 + g_i * 0.10)), cy + int(r_dd * 0.74)), 2)
        # Cabeça de lobo, orelhas pontudas, focinho/bochecha brancos e mandíbula espetada
        hx, hy = cx + fd * int(r_dd * 0.32), cy - int(r_dd * 0.26 + w_anim * 2)
        pygame.draw.polygon(tmp, c_dark, [(hx - fd * int(r_dd * 0.24), hy - int(r_dd * 0.62)), (hx - fd * int(r_dd * 0.04), hy - int(r_dd * 0.22)), (hx - fd * int(r_dd * 0.42), hy - int(r_dd * 0.20))])
        pygame.draw.polygon(tmp, c_dark, [(hx + fd * int(r_dd * 0.06), hy - int(r_dd * 0.56)), (hx + fd * int(r_dd * 0.22), hy - int(r_dd * 0.22)), (hx - fd * int(r_dd * 0.08), hy - int(r_dd * 0.22))])
        pygame.draw.polygon(tmp, c_dark, [(hx - fd * int(r_dd * 0.42), hy - int(r_dd * 0.22)), (hx + fd * int(r_dd * 0.24), hy - int(r_dd * 0.32)), (hx + fd * int(r_dd * 0.58), hy + int(r_dd * 0.04)), (hx + fd * int(r_dd * 0.16), hy + int(r_dd * 0.22)), (hx - fd * int(r_dd * 0.34), hy + int(r_dd * 0.14))])
        # Marca branca no focinho/bochecha e barba/pelo inferior
        pygame.draw.polygon(tmp, c_white, [(hx + fd * int(r_dd * 0.02), hy - int(r_dd * 0.08)), (hx + fd * int(r_dd * 0.58), hy + int(r_dd * 0.04)), (hx + fd * int(r_dd * 0.28), hy + int(r_dd * 0.14)), (hx + fd * int(r_dd * 0.12), hy + int(r_dd * 0.24)), (hx - fd * int(r_dd * 0.14), hy + int(r_dd * 0.16))])
        for b_i in range(4):
            pygame.draw.line(tmp, c_white, (hx + fd * int(r_dd * (0.04 + b_i * 0.08)), hy + int(r_dd * 0.14)), (hx + fd * int(r_dd * (0.01 + b_i * 0.08)), hy + int(r_dd * 0.46)), 2)
        # Coroa de 7 pontos vermelhos na testa + olhos amarelos brilhantes
        for rd_i in range(7):
            a_rd = rd_i * (2.0 * math.pi / 7.0)
            rx_p = hx - fd * int(r_dd * 0.06) + int(math.cos(a_rd) * r_dd * 0.09)
            ry_p = hy - int(r_dd * 0.20) + int(math.sin(a_rd) * r_dd * 0.09)
            pygame.draw.circle(tmp, c_red, (rx_p, ry_p), max(1, int(r_dd * 0.032)))
        pygame.draw.ellipse(tmp, c_eye, (hx + fd * int(r_dd * 0.14) - 3, hy - int(r_dd * 0.10) - 2, 6, 4))
        pygame.draw.circle(tmp, (20, 22, 32, 255), (hx + fd * int(r_dd * 0.15), hy - int(r_dd * 0.10)), 1)
    elif getattr(d, "megumi_nue", False) or getattr(d, "megumi_nue_storm", False):
        # Nue encorpado e detalhado conforme a referência (tronco largo com penas, asa aberta densa, máscara clara, crista e garras)
        r_nu = max(36, int(max(w, h) * 0.68 * flick))
        fn = 1 if p.facing >= 0 else -1
        flap = math.sin(t * 18.0 + p.age * 0.38)
        c_plum = (158, 72, 42, 255)
        c_plum_lt = (178, 86, 50, 255)
        c_plum_dk = (104, 42, 24, 255)
        c_mask = (228, 224, 214, 255)
        c_talon = (32, 28, 30, 255)
        # Asa principal ampla e volumosa com 13 penas sobrepostas em camadas
        for f_idx in range(13):
            t_f = f_idx / 12.0
            ang_f = -math.pi + t_f * 0.72 + flap * 0.14 * (1.0 - t_f * 0.30)
            len_f = r_nu * (1.52 - abs(t_f - 0.35) * 0.38)
            root_x = cx - fn * int(r_nu * 0.14)
            root_y = cy - int(r_nu * 0.16) + int(t_f * r_nu * 0.34)
            tip_x = root_x + fn * int(math.cos(ang_f) * len_f)
            tip_y = root_y + int(math.sin(ang_f) * len_f)
            mid_x = root_x + fn * int(math.cos(ang_f + 0.16) * len_f * 0.62)
            mid_y = root_y + int(math.sin(ang_f + 0.16) * len_f * 0.62) + 6
            col_f = c_plum_lt if f_idx % 3 == 0 else (c_plum if f_idx % 2 == 0 else c_plum_dk)
            pygame.draw.polygon(tmp, col_f, [(root_x, root_y - 6), (mid_x, mid_y), (tip_x, tip_y), (root_x, root_y + 8)])
        # Tronco largo e peito emplumado (evitando silhueta magra)
        body_poly = [(cx - fn * int(r_nu * 0.48), cy - int(r_nu * 0.28)), (cx + fn * int(r_nu * 0.36), cy - int(r_nu * 0.26)), (cx + fn * int(r_nu * 0.44), cy + int(r_nu * 0.28)), (cx + fn * int(r_nu * 0.28), cy + int(r_nu * 0.68)), (cx - fn * int(r_nu * 0.28), cy + int(r_nu * 0.48)), (cx - fn * int(r_nu * 0.52), cy + int(r_nu * 0.10))]
        pygame.draw.polygon(tmp, c_plum, body_poly)
        pygame.draw.polygon(tmp, c_plum_dk, body_poly, 2)
        # Tufos de penas no peito e flanco
        for tu_i in range(5):
            ty_u = cy - int(r_nu * 0.08) + tu_i * int(r_nu * 0.11)
            pygame.draw.line(tmp, c_plum_dk, (cx - fn * int(r_nu * 0.05), ty_u), (cx + fn * int(r_nu * 0.18), ty_u + 4), 3)
        # Asa direita volumosa descendo na lateral do corpo
        rwing_poly = [(cx + fn * int(r_nu * 0.16), cy - int(r_nu * 0.22)), (cx + fn * int(r_nu * 0.56), cy - int(r_nu * 0.12)), (cx + fn * int(r_nu * 0.66), cy + int(r_nu * 0.42)), (cx + fn * int(r_nu * 0.52), cy + int(r_nu * 0.88)), (cx + fn * int(r_nu * 0.26), cy + int(r_nu * 0.52))]
        pygame.draw.polygon(tmp, c_plum_dk, rwing_poly)
        pygame.draw.polygon(tmp, c_plum, [(cx + fn * int(r_nu * 0.20), cy - int(r_nu * 0.18)), (cx + fn * int(r_nu * 0.50), cy - int(r_nu * 0.08)), (cx + fn * int(r_nu * 0.56), cy + int(r_nu * 0.62)), (cx + fn * int(r_nu * 0.28), cy + int(r_nu * 0.46))])
        # Cabeça larga, crista de penas espetadas e máscara facial clara com olho âmbar e dentes
        nhx, nhy = cx + fn * int(r_nu * 0.12), cy - int(r_nu * 0.36) + int(flap * 3)
        pygame.draw.circle(tmp, c_plum, (nhx, nhy), max(10, int(r_nu * 0.28)))
        for cr_i in range(9):
            cr_a = -2.55 + cr_i * 0.22 + flap * 0.05
            pygame.draw.line(tmp, c_plum_lt if cr_i % 2 == 0 else c_plum, (nhx, nhy - 4), (nhx + fn * int(math.cos(cr_a) * r_nu * 0.42), nhy - 4 + int(math.sin(cr_a) * r_nu * 0.42)), 3)
        pygame.draw.ellipse(tmp, c_mask, (nhx - int(r_nu * 0.16), nhy - int(r_nu * 0.14), int(r_nu * 0.38), int(r_nu * 0.28)))
        pygame.draw.circle(tmp, (245, 182, 36, 255), (nhx + fn * int(r_nu * 0.09), nhy - int(r_nu * 0.02)), max(2, int(r_nu * 0.065)))
        for dt_i in range(4):
            pygame.draw.rect(tmp, c_mask, (nhx - int(r_nu * 0.02) + dt_i * int(r_nu * 0.045), nhy + int(r_nu * 0.13), 3, 5))
        # Garras escuras firmes abaixo do corpo e raios elétricos azuis/brancos
        pygame.draw.lines(tmp, c_talon, False, [(cx + fn * int(r_nu * 0.12), cy + int(r_nu * 0.56)), (cx + fn * int(r_nu * 0.24), cy + int(r_nu * 0.76)), (cx + fn * int(r_nu * 0.52), cy + int(r_nu * 0.72))], 4)
        pygame.draw.line(tmp, c_talon, (cx + fn * int(r_nu * 0.26), cy + int(r_nu * 0.76)), (cx + fn * int(r_nu * 0.46), cy + int(r_nu * 0.84)), 3)
        pygame.draw.lines(tmp, (178, 74, 255, 255), False, [(cx - fn * int(r_nu * 1.28), cy - int(r_nu * 0.35) + int(flap * 8)), (cx - fn * int(r_nu * 0.55), cy - int(r_nu * 0.06)), (cx + fn * int(r_nu * 0.25), cy + int(r_nu * 0.24))], 3)
        pygame.draw.lines(tmp, (246, 226, 255, 255), False, [(cx - fn * int(r_nu * 1.05), cy - int(r_nu * 0.22) + int(flap * 8)), (cx - fn * int(r_nu * 0.42), cy + int(r_nu * 0.08)), (cx + fn * int(r_nu * 0.32), cy + int(r_nu * 0.14))], 2)
        purple_bolt_pts = [
            (cx - fn * int(r_nu * 1.32), cy - int(r_nu * 0.42) + int(flap * 10)),
            (cx - fn * int(r_nu * 0.72), cy - int(r_nu * 0.24)),
            (cx - fn * int(r_nu * 0.22), cy + int(r_nu * 0.14)),
            (cx + fn * int(r_nu * 0.38), cy - int(r_nu * 0.18)),
        ]
        pygame.draw.lines(tmp, (175, 72, 255, 255), False, purple_bolt_pts, 4)
        pygame.draw.lines(tmp, (245, 225, 255, 255), False, purple_bolt_pts, 2)

    elif getattr(d, "megumi_max_elephant", False) or getattr(d, "megumi_flood_wave", False):
        # Elefante Máximo — elefante rosado com detalhes vermelhos e dourados, tromba erguida, presa e onda de água
        r_el = max(34, int(max(w, h) * 0.60 * flick))
        fe = 1 if p.facing >= 0 else -1
        tr_sw = math.sin(t * 16.0 + p.age * 0.35) * 7.0
        c_pink = (224, 152, 182, 255)
        c_pink_dk = (182, 114, 144, 255)
        c_crim = (186, 36, 48, 255)
        c_gold = (236, 192, 48, 255)
        c_nail = (42, 34, 44, 255)
        # Cauda fina rosada e corpo grande
        pygame.draw.lines(tmp, c_pink, False, [(cx - fe * int(r_el * 0.85), cy - int(r_el * 0.15)), (cx - fe * int(r_el * 1.12), cy - int(r_el * 0.35)), (cx - fe * int(r_el * 1.05), cy + int(r_el * 0.12))], 3)
        pygame.draw.ellipse(tmp, c_pink, (cx - int(r_el * 0.88), cy - int(r_el * 0.56), int(r_el * 1.48), int(r_el * 0.92)))
        # Faixa vermelha no dorso e marca circular dourada
        pygame.draw.arc(tmp, c_crim, (cx - int(r_el * 0.55), cy - int(r_el * 0.54), int(r_el * 0.72), int(r_el * 0.56)), 0.2, 2.5, 5)
        pygame.draw.circle(tmp, c_gold, (cx - fe * int(r_el * 0.32), cy - int(r_el * 0.22)), max(4, int(r_el * 0.13)), 3)
        # Quatro patas com anéis/círculos dourados e unhas escuras
        for lx_o in (-0.56, -0.26, 0.18, 0.46):
            px_l = cx + int(r_el * lx_o)
            pygame.draw.rect(tmp, c_pink, (px_l - int(r_el * 0.14), cy + int(r_el * 0.12), int(r_el * 0.28), int(r_el * 0.64)))
            pygame.draw.line(tmp, c_gold, (px_l - int(r_el * 0.14), cy + int(r_el * 0.24)), (px_l + int(r_el * 0.14), cy + int(r_el * 0.24)), 3)
            pygame.draw.circle(tmp, c_gold, (px_l, cy + int(r_el * 0.48)), max(4, int(r_el * 0.13)), 2)
            for u_i in range(3):
                pygame.draw.circle(tmp, c_nail, (px_l + int((u_i - 1) * r_el * 0.08), cy + int(r_el * 0.75)), max(2, int(r_el * 0.05)))
        # Cabeça com coroa dourada, orelha larga, presa branca e tromba erguida
        hx_e, hy_e = cx + fe * int(r_el * 0.42), cy - int(r_el * 0.24)
        pygame.draw.polygon(tmp, c_gold, [(hx_e - int(r_el * 0.14), hy_e - int(r_el * 0.46)), (hx_e + int(r_el * 0.14), hy_e - int(r_el * 0.46)), (hx_e + int(r_el * 0.10), hy_e - int(r_el * 0.26)), (hx_e - int(r_el * 0.10), hy_e - int(r_el * 0.26))])
        pygame.draw.ellipse(tmp, c_pink_dk, (hx_e - int(r_el * 0.44), hy_e - int(r_el * 0.36), int(r_el * 0.68), int(r_el * 0.66)))
        pygame.draw.circle(tmp, c_pink, (hx_e + fe * int(r_el * 0.16), hy_e - int(r_el * 0.04)), max(8, int(r_el * 0.36)))
        trunk_pts = [(hx_e + fe * int(r_el * 0.28), hy_e + int(r_el * 0.02)), (hx_e + fe * int(r_el * 0.56), hy_e - int(r_el * 0.16) + int(tr_sw * 0.4)), (hx_e + fe * int(r_el * 0.78), hy_e - int(r_el * 0.58) + int(tr_sw)), (hx_e + fe * int(r_el * 0.92), hy_e - int(r_el * 0.42) + int(tr_sw))]
        pygame.draw.lines(tmp, c_pink, False, trunk_pts, max(6, int(r_el * 0.22)))
        pygame.draw.line(tmp, c_gold, (hx_e + fe * int(r_el * 0.74), hy_e - int(r_el * 0.50) + int(tr_sw * 0.8)), (hx_e + fe * int(r_el * 0.84), hy_e - int(r_el * 0.44) + int(tr_sw * 0.8)), 3)
        pygame.draw.lines(tmp, (248, 246, 238, 255), False, [(hx_e + fe * int(r_el * 0.22), hy_e + int(r_el * 0.12)), (hx_e + fe * int(r_el * 0.46), hy_e + int(r_el * 0.04)), (hx_e + fe * int(r_el * 0.58), hy_e - int(r_el * 0.14))], max(3, int(r_el * 0.11)))
        # Onda de água azulada com espuma branca
        pygame.draw.ellipse(tmp, (38, 142, 242, 195), (cx - int(r_el * 1.08), cy + int(r_el * 0.26), int(r_el * 2.16), int(r_el * 0.54)))
        pygame.draw.ellipse(tmp, (236, 252, 255, 235), (cx - int(r_el * 0.84), cy + int(r_el * 0.32), int(r_el * 1.68), int(r_el * 0.28)))
    elif getattr(d, "megumi_toad", False):
        is_giant_cap = bool(getattr(d, "megumi_toad_giant_capture", False))
        r_td = max(42 if is_giant_cap else 24, int(max(w, h) * (0.62 if is_giant_cap else 0.52) * flick))
        ft = 1 if p.facing >= 0 else -1
        w_flap = math.sin(t * 22.0 + p.age * 0.4) * (10.0 if is_giant_cap else 7.0)
        pygame.draw.polygon(tmp, (244, 248, 255, 255), [(cx - ft * int(r_td * 0.25), cy - int(r_td * 0.16)), (cx - ft * int(r_td * 1.18), cy - int(r_td * 0.68) + int(w_flap)), (cx - ft * int(r_td * 0.92), cy - int(r_td * 0.32) + int(w_flap)), (cx - ft * int(r_td * 1.05), cy - int(r_td * 0.08))])
        pygame.draw.ellipse(tmp, (84, 138, 44, 255), (cx - int(r_td * 0.72), cy - int(r_td * 0.34), int(r_td * 1.44), int(r_td * 0.78)))
        pygame.draw.ellipse(tmp, (224, 214, 142, 250), (cx - int(r_td * 0.46), cy + int(r_td * 0.05), int(r_td * 0.92), int(r_td * 0.36)))
        pygame.draw.circle(tmp, (244, 248, 255, 255), (cx + ft * int(r_td * 0.28), cy - int(r_td * 0.38)), max(6, int(r_td * 0.22)))
        pygame.draw.circle(tmp, (18, 22, 28, 255), (cx + ft * int(r_td * 0.33), cy - int(r_td * 0.38)), max(3, int(r_td * 0.11)))
        tng_reach = int(r_td * (1.85 if is_giant_cap else 1.25))
        tng_end_x = cx + ft * tng_reach
        tng_end_y = cy + int(math.sin(t * 24.0 + p.age * 0.3) * (8 if is_giant_cap else 4))
        pygame.draw.line(tmp, (16, 30, 86, 235), (cx + ft * int(r_td * 0.42), cy + int(r_td * 0.06)), (tng_end_x, tng_end_y), 12 if is_giant_cap else 7)
        pygame.draw.line(tmp, (38, 76, 184, 255), (cx + ft * int(r_td * 0.42), cy + int(r_td * 0.06)), (tng_end_x, tng_end_y), 6 if is_giant_cap else 4)
        pygame.draw.circle(tmp, (68, 128, 238, 255), (tng_end_x, tng_end_y), 7 if is_giant_cap else 4)
    elif getattr(d, "megumi_shadow_hands", False) or getattr(d, "megumi_shadow_prison", False):
        r_sh = max(24, int(max(w, h) * 0.52 * flick))
        sway = math.sin(t * 18.0 + p.age * 0.4) * 6.0
        pygame.draw.ellipse(tmp, (14, 16, 28, 248), (cx - r_sh, cy + int(r_sh * 0.25), r_sh * 2, max(10, int(r_sh * 0.58))))
        for m_i in range(3):
            mx_s = cx + int((m_i - 1) * r_sh * 0.52)
            pygame.draw.line(tmp, (20, 22, 36, 255), (mx_s, cy + int(r_sh * 0.36)), (mx_s + int(sway), cy - int(r_sh * 0.48)), max(4, int(r_sh * 0.18)))
            pygame.draw.circle(tmp, (58, 84, 164, 240), (mx_s + int(sway), cy - int(r_sh * 0.48)), max(3, int(r_sh * 0.14)))
    elif getattr(d, "megumi_shikigami_combo", False) or getattr(d, "megumi_ten_shadows_swarm", False):
        r_sw = max(30, int(max(w, h) * 0.54 * flick))
        sw_a = math.sin(t * 20.0 + p.age * 0.45) * 6.0
        pygame.draw.ellipse(tmp, (14, 16, 30, 240), (cx - r_sw, cy + int(r_sw * 0.25), r_sw * 2, max(10, int(r_sw * 0.58))))
        # Cão Divino + Nue + Sapo + Elefante combinados
        pygame.draw.polygon(tmp, (22, 24, 38, 255), [(cx - int(r_sw * 0.82), cy + int(r_sw * 0.25)), (cx - int(r_sw * 0.50), cy - int(r_sw * 0.52) + int(sw_a * 0.5)), (cx - int(r_sw * 0.18), cy + int(r_sw * 0.25))])
        pygame.draw.circle(tmp, (232, 236, 242, 255), (cx - int(r_sw * 0.36), cy - int(r_sw * 0.12)), max(4, int(r_sw * 0.18)))
        pygame.draw.polygon(tmp, (156, 72, 42, 255), [(cx + int(r_sw * 0.04), cy - int(r_sw * 0.15)), (cx + int(r_sw * 1.02), cy - int(r_sw * 0.68) + int(sw_a)), (cx + int(r_sw * 0.68), cy + int(r_sw * 0.15))])
        pygame.draw.ellipse(tmp, (224, 152, 182, 255), (cx - int(r_sw * 0.10), cy - int(r_sw * 0.05), int(r_sw * 0.62), int(r_sw * 0.40)))
        pygame.draw.ellipse(tmp, (88, 138, 46, 255), (cx - int(r_sw * 0.45), cy + int(r_sw * 0.12), int(r_sw * 0.42), int(r_sw * 0.26)))
        pygame.draw.line(tmp, (115, 215, 255, 255), (cx - r_sw, cy - int(r_sw * 0.20)), (cx + r_sw, cy + int(r_sw * 0.20)), 3)
    elif True:
            r = int(max(w, h) * 0.5 * flick)
            pygame.draw.circle(tmp, glow + (70,), (cx, cy), int(r * 1.7))
            pygame.draw.circle(tmp, glow + (200,), (cx, cy), r)
            pygame.draw.circle(tmp, core, (cx, cy), max(2, int(r * 0.55)))
    surf.blit(tmp, (x - cx, y - cy))

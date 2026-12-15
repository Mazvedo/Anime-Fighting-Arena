"""HUD da luta: vida, energia, cronômetro, rounds, combos e anúncios."""
import math

import pygame

import ui
from settings import INTERNAL_W, INTERNAL_H, MAX_ENERGY, INTRO_FRAMES, KI_BARS, KI_PER_BAR
from ki import color as ki_color

BAR_W, BAR_H = 262, 16
HP_GREEN, HP_ORANGE, HP_RED = (84, 230, 96), (255, 150, 38), (230, 60, 50)
HP_DAMAGE = (255, 194, 105)


def kakuzu_layers(fraction):
    q=max(0.,min(1.,fraction))*3
    return min(1.,q),max(0.,min(1.,q-1)),max(0.,q-2)

def health_layers(fraction):
    """Frações das barras sobrepostas: reserva laranja e vida verde."""
    fraction = max(0.0, min(1.0, fraction))
    return min(1.0, 2.0 * fraction), max(0.0, 2.0 * fraction - 1.0)


class Hud:
    def __init__(self):
        self.shown = [1.0, 1.0]      # barra de dano "atrasada"
        self.t = 0

    def _sync_health_bars(self, match):
        # draw() can run before the first simulation tick, including team intros.
        if len(self.shown) != len(match.fighters):
            self.shown = [max(0.0, min(1.0, f.health / f.data.max_health))
                          for f in match.fighters]

    def update(self, match):
        self.t += 1
        self._sync_health_bars(match)
        for i, f in enumerate(match.fighters):
            target = max(0.0, min(1.0, f.health / f.data.max_health))
            if self.shown[i] > target:
                if f.combo_hits == 0 or f.hitstop == 0:
                    self.shown[i] = max(target, self.shown[i] - 0.004)
            else:
                self.shown[i] = target

    def draw(self, surf, match, names):
        self._sync_health_bars(match)
        if hasattr(match,"teams"):
            return self._draw_teams(surf,match)
        f0, f1 = match.fighters[:2]
        self._health(surf, 14, 14, f0, 0, match, False)
        self._health(surf, INTERNAL_W - 14 - BAR_W, 14, f1, 1, match, True)
        self._timer(surf, match)
        ui.text(surf, "P1  " + names[0], (16, 58), 16, (255, 255, 255))
        ui.text(surf, names[1] + "  P2" if not match.training else names[1] + "  (BONECO)", (INTERNAL_W - 16, 58), 16, (255, 255, 255), align="right")
        self._energy(surf, 14, 34, f0, False)
        self._energy(surf, INTERNAL_W - 14 - BAR_W, 34, f1, True)
        if not match.training:
            self._pips(surf, match)
        self._combo(surf, match)
        self._announce(surf, match)

    def _draw_teams(self,surf,match):
        self._timer(surf,match)
        for side in (0,1):
            mirror=bool(side);x=INTERNAL_W-14-BAR_W if mirror else 14
            for j,f in enumerate(match.members_of(side)):
                y=9+j*43
                self._health(surf,x,y+12,f,f.side,match,mirror)
                self._energy(surf,x,y+30,f,mirror,show_label=False)
                tag=('P%d'%(side+1) if f is match.human_fighter(side) and (match.mode=='teams_local' or (match.mode=='teams_cpu' and side==0)) else 'CPU')
                label=f'{f.data.name} [{tag}]' if f.health>0 else f'{f.data.name} [KO]'
                ui.text(surf,label,(x+BAR_W if mirror else x,y-1),13,(230,235,255) if f.health>0 else (160,145,145),align='right' if mirror else 'left')
            for i in range(match.rounds_to_win):
                xx=24+i*16 if side==0 else INTERNAL_W-24-i*16
                pygame.draw.circle(surf,(255,214,80) if i<match.wins[side] else (60,60,80),(xx,103),4)
        self._announce(surf,match)

    def _health(self, surf, x, y, f, i, match, mirror):
        pygame.draw.rect(surf, (10, 10, 20), (x - 2, y - 2, BAR_W + 4, BAR_H + 4))
        pygame.draw.rect(surf, (30, 24, 35), (x, y, BAR_W, BAR_H))
        reserve, green = health_layers(f.health / f.data.max_health)
        lag_reserve, _ = health_layers(self.shown[i])

        def span(fr):
            w = int(BAR_W * fr)
            return (x + BAR_W - w, w) if not mirror else (x, w)

        def fill(fr, color, shine=False):
            bx, bw = span(fr)
            if bw > 0:
                pygame.draw.rect(surf, color, (bx, y, bw, BAR_H))
                if shine:
                    hi = tuple(round(v + (255-v)*.65) for v in color)
                    pygame.draw.rect(surf, hi, (bx, y + 2, bw, 3))

        if f.data.id == 'kakuzu':
            reserve,green,blue=kakuzu_layers(f.health/f.data.max_health)
            lag_reserve,_,_=kakuzu_layers(self.shown[match.fighters.index(f)])
            if green==0 and lag_reserve>reserve:fill(lag_reserve,HP_DAMAGE)
            fill(reserve,HP_RED if reserve<=.30 else HP_ORANGE,True)
            fill(green,HP_GREEN,True)
            fill(blue,(55,149,255),True)
            pygame.draw.rect(surf,(255,214,80),(x-2,y-2,BAR_W+4,BAR_H+4),2)
            return
        # A reserva aparece por trás da verde conforme a primeira camada diminui.
        # O indicador de dano atrasado só é visível na segunda camada.
        if green == 0 and lag_reserve > reserve:
            fill(lag_reserve, HP_DAMAGE)
        fill(reserve, HP_RED if reserve <= 0.30 else HP_ORANGE, True)
        fill(green, HP_GREEN, True)
        pygame.draw.rect(surf, (255, 214, 80), (x - 2, y - 2, BAR_W + 4, BAR_H + 4), 2)

    def _timer(self, surf, match):
        cx = INTERNAL_W // 2
        pygame.draw.rect(surf, (10, 10, 20), (cx - 25, 8, 50, 34))
        pygame.draw.rect(surf, (255, 214, 80), (cx - 25, 8, 50, 34), 2)
        if match.training:
            ui.text(surf, "TREINO", (cx, 18), 18, ui.GOLD, align="center")
        elif match.infinite_time:
            # Draw the infinity symbol directly: independent of font glyph coverage.
            pts = [(round(cx + 16*math.sin(a*math.tau/64)),
                    round(25 + 7*math.sin(2*a*math.tau/64))) for a in range(64)]
            pygame.draw.lines(surf, (255, 255, 255), True, pts, 3)
        else:
            secs = (match.time_left + 59) // 60
            ui.text(surf, "%02d" % secs, (cx, 12), 36, (255, 80, 60) if secs <= 10 else (255, 255, 255), align="center")

    def _energy(self, surf, x, y, f, mirror, show_label=True):
        w, h, gap = BAR_W, 10, 3
        col = ki_color(f.data)
        pygame.draw.rect(surf, (10, 10, 20), (x-2,y-2,w+4,h+4))
        usable = w - (KI_BARS-1)*gap
        for i in range(KI_BARS):
            index = KI_BARS-1-i if mirror else i
            sx = x + round(index*usable/KI_BARS) + index*gap
            sw = round((index+1)*usable/KI_BARS)-round(index*usable/KI_BARS)
            frac = max(0., min(1., (f.energy-i*KI_PER_BAR)/KI_PER_BAR))
            fw = round(sw*frac)
            pygame.draw.rect(surf,(38,34,49),(sx,y,sw,h))
            if fw:
                fx = sx+sw-fw if mirror else sx
                pygame.draw.rect(surf,col,(fx,y,fw,h))
                hi = tuple(round(v+(255-v)*.48) for v in col)
                pygame.draw.rect(surf,hi,(fx,y+1,fw,2))
            pygame.draw.rect(surf,(83,78,100),(sx,y,sw,h),1)
        label = "KI MAX" if f.energy >= MAX_ENERGY-.001 else "KI %d/4" % int(f.energy/KI_PER_BAR)
        if getattr(f,'ki_charging',False) and f.state=='ground': label += " +"
        if show_label:ui.text(surf,label,(x+w if mirror else x,y+10),10,col,align="right" if mirror else "left")

    def _pips(self, surf, match):
        for side in (0, 1):
            for i in range(match.rounds_to_win):
                x = (24 + i * 16) if side == 0 else (INTERNAL_W - 24 - i * 16)
                filled = i < match.wins[side]
                pygame.draw.circle(surf, (10, 10, 20), (x, 84), 6)
                pygame.draw.circle(surf, (255, 214, 80) if filled else (60, 60, 80), (x, 84), 5)

    def _combo(self, surf, match):
        for atk in (0, 1):
            defender = match.fighters[1 - atk]
            data = None
            if defender.combo_hits >= 2:
                data = (defender.combo_hits, defender.combo_damage, 100)
            elif match.combo_display[atk]:
                data = match.combo_display[atk]
            if not data:
                continue
            hits, dmg, life = data
            x = 20 if atk == 0 else INTERNAL_W - 20
            al = "left" if atk == 0 else "right"
            pulse = 1 if defender.combo_hits >= 2 else 0
            ui.text(surf, str(hits), (x, 96), 54 if pulse else 46, (255, 214, 80), align=al)
            ui.text(surf, "GOLPES" if hits > 1 else "GOLPE", (x, 138), 20, (255, 255, 255), align=al)
            ui.text(surf, "DANO %d" % dmg, (x, 156), 16, (255, 190, 120), align=al)

    def _announce(self, surf, match):
        cx, cy = INTERNAL_W // 2, 140
        ph, t = match.phase, match.phase_t
        if ph == "intro":
            t=max(0,t-max(0,getattr(match,"intro_duration",INTRO_FRAMES)-INTRO_FRAMES))
            if t < 80:
                k = min(1.0, t / 14.0)
                ui.text(surf, "PRÓXIMO LUTADOR" if getattr(match,"relay_intro",False) else ("ROUND %d" % match.round_no if not match.training else "TREINAMENTO"),
                        (cx, cy - 20 + int((1 - k) * -30)), 38 if getattr(match,"relay_intro",False) else 64, (255, 255, 255), align="center")
            elif t < INTRO_FRAMES:
                ui.text(surf, "LUTE!", (cx, cy - 20), 72, (255, 90, 50), align="center")
        elif ph == "ko":
            kind, winner = match.round_result
            ui.text(surf, "K.O." if kind == "ko" else "TEMPO!", (cx, cy - 20), 86, (255, 70, 50), align="center")
        elif ph == "round_end":
            kind, winner = match.round_result
            if winner is None:
                msg = "EMPATE"
            else:
                msg = ("VITÓRIA DA EQUIPE %d" if hasattr(match,"teams") else "VITÓRIA DO P%d") % (winner + 1)
            ui.text(surf, msg, (cx, cy), 44, (255, 214, 80), align="center")
        elif ph == "match_end":
            msg = "EMPATE" if match.winner is None else ("EQUIPE %d VENCEU!" if hasattr(match,"teams") else "P%d VENCEU!") % (match.winner + 1)
            ui.text(surf, msg, (cx, cy), 56, (255, 214, 80), align="center")

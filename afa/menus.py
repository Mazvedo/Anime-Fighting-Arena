import arcade
"""Menus: principal, modo, seleção de personagens/arena e configurações."""
import math
import random

import pygame

import settings
import ui
from settings import INTERNAL_W, INTERNAL_H, user
from controls import menu_action
from characters import ROSTER, Entry, is_playable, load_character
from characters.roster import SKINS, SKIN_BASE
from stages import STAGE_LIST, StageInfo, load_stage

RANDOM_ID = "__random__"

_bg_cache = {}


class Scene:
    def __init__(self, game):
        self.game = game
        self.t = 0.0

    def handle_event(self, ev):
        pass

    def update(self, dt):
        self.t += dt

    def draw(self, surf):
        pass


def draw_menu_bg(surf, t):
    if "g" not in _bg_cache:
        _bg_cache["g"] = ui.gradient(INTERNAL_W, INTERNAL_H, (12, 14, 44), (74, 26, 78))
    surf.blit(_bg_cache["g"], (0, 0))
    off = int(t * 40) % 120
    for i in range(-2, 8):
        x = i * 120 + off
        pygame.draw.polygon(surf, (28, 30, 78), [(x, 0), (x + 40, 0), (x - 120, INTERNAL_H), (x - 160, INTERNAL_H)])
    pygame.draw.rect(surf, (255, 214, 80), (0, INTERNAL_H - 6, INTERNAL_W, 2))


class MenuList:
    """Lista vertical com itens: dict(label, action, enabled, note, left, right)."""

    def __init__(self, items):
        self.items = items
        self.i = 0

    def _label(self, it):
        return it["label"]() if callable(it["label"]) else it["label"]

    def move(self, d):
        n = len(self.items)
        for _ in range(n):
            self.i = (self.i + d) % n
            if self.items[self.i].get("enabled", True):
                return

    def handle(self, action):
        it = self.items[self.i]
        if action == "up":
            self.move(-1)
        elif action == "down":
            self.move(1)
        elif action == "confirm" and it.get("enabled", True) and it.get("action"):
            it["action"]()
        elif action == "left" and it.get("left"):
            it["left"]()
        elif action == "right" and it.get("right"):
            it["right"]()

    def draw(self, surf, cx, y, size=30, spacing=36, t=0.0):
        for n, it in enumerate(self.items):
            sel = n == self.i
            enabled = it.get("enabled", True)
            col = (255, 214, 80) if sel and enabled else (255, 255, 255) if enabled else (110, 110, 130)
            label = self._label(it)
            yy = y + n * spacing
            if sel:
                w = ui.text_width(label, size)
                bob = int(math.sin(t * 8) * 2)
                ui.text(surf, ">", (cx - w // 2 - 22 + bob, yy), size, col)
                ui.text(surf, "<", (cx + w // 2 + 8 - bob, yy), size, col)
            ui.text(surf, label, (cx, yy), size, col, align="center")
            if it.get("note") and sel:
                ui.text(surf, it["note"], (cx, yy + size - 6), 14, (180, 180, 210), align="center")


def draw_title(surf, t):
    bob = int(math.sin(t * 2) * 3)
    ui.text(surf, "ANIME", (INTERNAL_W // 2, 34 + bob), 80, (255, 214, 80), align="center")
    ui.text(surf, "FIGHTING ARENA", (INTERNAL_W // 2, 92 + bob), 54, (255, 255, 255), align="center")


class MainMenuScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.feature = 0
        self.models = {}
        self.menu = MenuList([
            dict(label="Jogar", action=lambda: game.set_scene(ModeSelectScene(game))),
            dict(label="Treinamento", action=lambda: game.set_scene(CharSelectScene(game, "training"))),
            dict(label="Configurações", action=lambda: game.set_scene(SettingsScene(game))),
            dict(label="Sair", action=game.quit),
        ])

    def handle_event(self, ev):
        a = menu_action(ev)
        if a:
            if a[1] in ("left","right"):
                self.feature = (self.feature + (1 if a[1]=="right" else -1)) % len(arcade.FEATURES)
            self.menu.handle(a[1])

    def draw(self, surf):
        arcade.home(self, surf)


class ModeSelectScene(Scene):
    DIFFS = ["facil", "normal", "dificil"]
    DIFF_LABELS = {"facil": "Fácil", "normal": "Normal", "dificil": "Difícil"}

    def __init__(self, game):
        super().__init__(game)
        self.diff = user.get("cpu_difficulty", "normal")
        if self.diff not in self.DIFFS:
            self.diff = "normal"
        self.menu = MenuList([
            dict(label="Jogo Local", action=lambda: game.set_scene(BattleTypeScene(game, "versus", self.diff)),
                 note="2 jogadores no mesmo computador"),
            dict(label="Contra CPU", action=lambda: game.set_scene(BattleTypeScene(game, "cpu", self.diff)),
                 note="P1 contra inteligência artificial"),
            dict(label="CPU x CPU", action=lambda: game.set_scene(BattleTypeScene(game, "cpu_vs_cpu", self.diff)),
                 note="Assista às CPUs lutando"),
            dict(label=lambda: "Dificuldade CPU: %s" % self.DIFF_LABELS[self.diff],
                 action=lambda: self._cycle_diff(1),
                 left=lambda: self._cycle_diff(-1),
                 right=lambda: self._cycle_diff(1),
                 note="Esquerda/Direita ou J para alternar"),
            dict(label="Voltar", action=lambda: game.set_scene(MainMenuScene(game))),
        ])

    def _cycle_diff(self, d):
        i = self.DIFFS.index(self.diff)
        self.diff = self.DIFFS[(i + d) % len(self.DIFFS)]
        user["cpu_difficulty"] = self.diff
        user.save()

    def handle_event(self, ev):
        if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
            sw,sh=self.game.screen.get_size();my=ev.pos[1]*INTERNAL_H/sh;mx=ev.pos[0]*INTERNAL_W/sw
            i=int((my-151)//29)
            if 0<=i<len(self.menu.items) and abs(mx-INTERNAL_W/2)<220 and my-151-i*29<21+5:
                self.menu.i=i;self.menu.handle('confirm')
            return
        a = menu_action(ev)
        if a:
            if a[1] == "back":
                self.game.set_scene(MainMenuScene(self.game))
            else:
                self.menu.handle(a[1])

    def draw(self, surf):
        draw_menu_bg(surf, self.t)
        draw_title(surf, self.t)
        self.menu.draw(surf, INTERNAL_W // 2, 151, 21, 29, self.t)


TEAM_MODES = {'versus':'teams_local','cpu':'teams_cpu','cpu_vs_cpu':'teams_cpu_vs_cpu'}

class BattleTypeScene(Scene):
    def __init__(self, game, mode, cpu_difficulty='normal'):
        super().__init__(game)
        self.mode,self.cpu_difficulty=mode,cpu_difficulty
        self.menu=MenuList([
            dict(label='Individual',action=lambda:game.set_scene(CharSelectScene(game,mode,cpu_difficulty)),note='1 contra 1'),
            dict(label='Times',action=lambda:game.set_scene(TeamSelectScene(game,TEAM_MODES[mode],cpu_difficulty)),note='2v2, 2v1 ou 1v2 simultâneos'),
            dict(label='Voltar',action=lambda:game.set_scene(ModeSelectScene(game)))])
    def handle_event(self,ev):
        if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
            sw,sh=self.game.screen.get_size();my=ev.pos[1]*INTERNAL_H/sh;mx=ev.pos[0]*INTERNAL_W/sw
            i=int((my-184)//46)
            if 0<=i<len(self.menu.items) and abs(mx-INTERNAL_W/2)<220 and my-184-i*46<24+5:
                self.menu.i=i;self.menu.handle('confirm')
            return
        a=menu_action(ev)
        if a:
            if a[1]=='back':self.game.set_scene(ModeSelectScene(self.game))
            else:self.menu.handle(a[1])
    def draw(self,surf):
        draw_menu_bg(surf,self.t);draw_title(surf,self.t)
        ui.text(surf,{'versus':'JOGO LOCAL','cpu':'CONTRA CPU','cpu_vs_cpu':'CPU VS CPU'}[self.mode],(INTERNAL_W//2,151),23,ui.GOLD,align='center')
        self.menu.draw(surf,INTERNAL_W//2,184,24,46,self.t)

class CharSelectScene(Scene):
    """Layout inspirado na imagem de referência: dois painéis laterais altos para os
    lutadores com espaços dedicados abaixo para os personagens em destaque, título
    centralizado no topo, grade ampla ao centro e barra inferior completa."""
    COLS = 24
    SIDE_W = 84
    SIDE_X = 5
    PANEL_Y = 42
    PANEL_H = 204
    SKIN_Y = 250
    SKIN_H = 24

    def __init__(self, game, mode, cpu_difficulty="normal"):
        super().__init__(game)
        self.mode = mode
        self.cpu_difficulty = cpu_difficulty
        self.entries = {e.id: e for e in ROSTER}
        self.data = {i: load_character(i) for i in self.entries if is_playable(i)}
        self.ids = [i for i in self.entries if SKIN_BASE.get(i, i) == i]
        self.skin_choice = [{}, {}]
        self.ids.insert(0, RANDOM_ID)
        self.entries[RANDOM_ID] = Entry(RANDOM_ID, "Aleatório", "Todos os personagens", ui.GOLD)
        self.cur = [0, 2 if 2 < len(self.ids) else 0]
        self.chosen = [None, None]
        self.locked = [False, False]
        self.step = 0
        self._grid = None
        self._slots = self._build_slots(len(self.ids))

    def _target(self, player):
        if self.mode == "training":
            return self.step
        if self.mode in ("cpu", "cpu_vs_cpu"):
            return 0 if not self.locked[0] else 1
        if player in (1, 2):
            return player - 1
        return 0 if not self.locked[0] else 1

    def _build_slots(self, n_items):
        """Build the roster layout row by row.

        Rows that overlap the side character panels use the classic centered
        layout. Once the grid reaches the space below the side panels, the row
        expands horizontally so the portraits start much closer to the left
        border and go almost to the right border as requested by the user.
        """
        if n_items <= 0:
            return tuple()

        gap = 1
        vgap = 4
        top = self.PANEL_Y
        top_left = self.SIDE_X + self.SIDE_W + 3
        full_margin = 7
        upper_cols = self.COLS
        upper_available_w = INTERNAL_W - 2 * top_left
        tile_w = max(1, (upper_available_w - (upper_cols - 1) * gap) // upper_cols)
        tile_h = 27
        row_step = tile_h + vgap
        expanded_start_row = max(0, ((self.PANEL_Y + self.PANEL_H + 8) - top) // row_step + 1)
        lower_cols = max(upper_cols, (INTERNAL_W - 2 * full_margin + gap) // (tile_w + gap))

        slots = []
        idx = 0
        row = 0
        while idx < n_items:
            expanded = row >= expanded_start_row
            cols = lower_cols if expanded else upper_cols
            available_left = full_margin if expanded else top_left
            available_w = INTERNAL_W - 2 * available_left
            grid_w = cols * tile_w + (cols - 1) * gap
            x0 = available_left + max(0, (available_w - grid_w) // 2)
            y = top + row * row_step
            for col in range(cols):
                if idx >= n_items:
                    break
                x = x0 + col * (tile_w + gap)
                slots.append((x, y, tile_w, tile_h))
                idx += 1
            row += 1
        return tuple(slots)

    def _base_id(self, p):
        return self.ids[self.cur[p] % len(self.ids)]

    def _skin_options(self, base):
        return tuple(i for i in SKINS.get(base, (base,)) if i in self.data)

    def _selected_id(self, p):
        base = self._base_id(p)
        options = self._skin_options(base)
        return options[self.skin_choice[p].get(base, 0) % len(options)] if options else base

    def _cycle_skin(self, p):
        if self.locked[p]: return
        base = self._base_id(p)
        options = self._skin_options(base)
        if len(options)>1:
            self.skin_choice[p][base] = (self.skin_choice[p].get(base,0)+1)%len(options)
            if getattr(self.game, 'audio', None): self.game.audio.menu('skin')

    def _random_id(self, excluded=()):
        excluded = {SKIN_BASE.get(i,i) for i in excluded}
        bases = [i for i in self.ids if i in self.data and i not in excluded]
        return random.choice(self._skin_options(random.choice(bases))) if bases else None

    def _skin_rect(self,p):
        x=self.SIDE_X if p==0 else INTERNAL_W-self.SIDE_X-self.SIDE_W
        return pygame.Rect(x,self.SKIN_Y,self.SIDE_W,self.SKIN_H)

    def _mouse_skin(self, ev):
        if ev.type != pygame.MOUSEBUTTONDOWN or ev.button != 1: return False
        sw,sh=self.game.screen.get_size()
        pos=(ev.pos[0]*INTERNAL_W/sw, ev.pos[1]*INTERNAL_H/sh)
        for p in (0,1):
            if self._skin_rect(p).collidepoint(pos):
                allowed = (p==self.team_side) if hasattr(self,'team_side') else (p==self._target(p+1))
                if allowed:self._cycle_skin(p)
                return True
        return False

    def _draw_skin(self,surf,p):
        cid=self.chosen[p] if self.locked[p] else self._selected_id(p)
        base=SKIN_BASE.get(cid,cid)
        options=self._skin_options(base)
        if len(options)<2:return
        x,y,w,h=self._skin_rect(p)
        col=(135,145,180) if self.locked[p] else ui.GOLD
        ui.panel(surf,(x,y,w,h),fill=(18,22,36),border=col)
        ui.text(surf,'SKIN %d/%d'%(options.index(cid)+1,len(options)),(x+w//2,y+2),11,col,align='center')
        hint='U / Y' if p==0 or self.mode not in ('versus','teams_local') else 'NUM4 / Y'
        ui.text(surf,hint,(x+w//2,y+13),9,(220,225,240),align='center')

    def handle_event(self, ev):
        if self._mouse_skin(ev):return
        a = menu_action(ev)
        if not a:
            return
        player, act = a
        p = self._target(player)
        n = len(self.ids)
        if n == 0:
            return
        if act == "back":
            if self.mode == "training":
                if self.step == 1:
                    self.step, self.locked[0] = 0, False
                else:
                    self.game.set_scene(MainMenuScene(self.game))
            elif self.locked[p]:
                self.locked[p] = False
            elif player == 0 and self.locked[0]:
                self.locked[0] = False
            else:
                self.game.set_scene(BattleTypeScene(self.game,self.mode,self.cpu_difficulty))
            return
        if self.locked[p]:
            return
        c = self.cur[p] % n
        if act == "skin":
            self._cycle_skin(p)
        elif act == "left":
            self.cur[p] = (c - 1) % n
        elif act == "right":
            self.cur[p] = (c + 1) % n
        elif act == "down":
            self.cur[p] = (c + self.COLS) % n
        elif act == "up":
            self.cur[p] = (c - self.COLS) % n
        elif act == "confirm" and 0 <= c < len(self.ids):
            cid = self._selected_id(p)
            if cid == RANDOM_ID:
                cid = self._random_id()
            if cid not in self.data:
                return
            self.chosen[p] = cid
            self.locked[p] = True
            if self.mode == "training" and self.step == 0:
                self.step = 1
                self.locked[1] = False
            if all(self.locked) or (self.mode == "training" and self.step == 1 and self.locked[1]):
                self.game.set_scene(StageSelectScene(self.game, self.mode, tuple(self.chosen), self.cpu_difficulty))

    def _side_fighter_panel(self, surf, p, x, y, w, h):
        cid = self.chosen[p] if self.locked[p] and self.chosen[p] else self._selected_id(p)
        e = self.entries[cid]
        border_col = (255, 90, 80) if p == 0 else (90, 160, 255)
        ui.panel(surf, (x, y, w, h), fill=(12, 14, 28), border=border_col)

        tag = ("CPU 1" if self.mode in ("cpu_vs_cpu","teams_cpu_vs_cpu") else "P1") if p == 0 else (
            "P2" if self.mode in ("versus","teams_local") else ("CPU 2" if self.mode in ("cpu_vs_cpu","teams_cpu_vs_cpu") else ("CPU" if self.mode in ("cpu","teams_cpu") else "BONECO"))
        )
        ui.text(surf, tag + (" PRONTO" if self.locked[p] else ""), (x + w // 2, y + 6), 14, border_col, align="center")

        if cid == RANDOM_ID:
            ui.text(surf, "?", (x + w // 2, y + 48), 112, ui.GOLD, align="center")
            ui.text(surf, "ALEATÓRIO", (x + w // 2, y + h - 30), 15, ui.GOLD, align="center")
            ui.text(surf, "SURPRESA", (x + w // 2, y + h - 15), 11, (215, 220, 240), align="center")
        elif cid in self.data:
            try:
                big = self.game.sprites.menu_preview(self.data[cid], int(self.t * 60), self.locked[p], p == 1, w, h)
            except Exception:
                # A bad optional preview must not block selection.
                big = None
            if big is not None:
                bw, bh = big.get_size()
                surf.blit(big, (x + w // 2 - bw // 2, y + h - 42 - bh))
            for label,yy,size,col in ((e.name.upper(),y+h-30,15,e.accent),(e.anime,y+h-15,11,(215,220,240))):
                while size>6 and ui.text_width(label,size)>w-6:size-=1
                ui.text(surf,label,(x+w//2,yy),size,col,align='center')
        else:
            ui.text(surf, "?", (x + w // 2, y + h // 2 - 28), 64, (80, 85, 115), align="center")
            ui.text(surf, e.name.upper(), (x + w // 2, y + h - 28), 14, (150, 155, 175), align="center")
            ui.text(surf, "EM BREVE", (x + w // 2, y + h - 14), 11, (140, 145, 170), align="center")

    def draw(self, surf):
        draw_menu_bg(surf, self.t)

        # Cabeçalho centralizado no topo como na referência
        ui.panel(surf, (INTERNAL_W // 2 - 122, 6, 244, 26), fill=(18, 22, 36), border=(220, 225, 240))
        ui.text(surf, "SELECT YOUR CHARACTER", (INTERNAL_W // 2, 12), 18, (255, 255, 255), align="center")

        side_w = self.SIDE_W
        left_x = self.SIDE_X
        right_x = INTERNAL_W - self.SIDE_X - side_w
        panel_y = self.PANEL_Y
        panel_h = self.PANEL_H

        self._side_fighter_panel(surf, 0, left_x, panel_y, side_w, panel_h)
        self._side_fighter_panel(surf, 1, right_x, panel_y, side_w, panel_h)
        for p in (0,1):self._draw_skin(surf,p)
        ui.text(surf,'SKINS: U (P1) / NUM4 (P2) / Y ou Triangulo / clique no botao',(INTERNAL_W//2,INTERNAL_H-23),11,(220,225,240),align='center')

        # The roster and tile layout stay unchanged while the cursor moves.
        n = len(self.ids)
        if self._grid is None:
            grid = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
            for i, cid in enumerate(self.ids):
                x, y, tw, th = self._slots[i]
                ok = cid in self.data
                pygame.draw.rect(grid, (16, 18, 36), (x, y, tw, th))
                if cid == RANDOM_ID:
                    pygame.draw.rect(grid, (42, 34, 63), (x, y, tw, th))
                    ui.text(grid, "?", (x + tw // 2, y + 3), min(th-5,tw-4), ui.GOLD, align="center")
                elif ok:
                    port = self.game.sprites.portrait(self.data[cid])
                    # Crop the centered face without stretching narrow tiles.
                    pw,ph=port.get_size(); crop_w=min(pw,max(1,round(ph*tw/th)))
                    port=port.subsurface(pygame.Rect((pw-crop_w)//2,0,crop_w,ph))
                    grid.blit(pygame.transform.scale(port, (tw, th)), (x, y))
                    if len(self._skin_options(cid))>1:
                        pygame.draw.rect(grid,ui.GOLD,(x+tw-4,y+2,3,3))
                else:
                    ui.text(grid, "?", (x + tw // 2, y + max(2, (th - 14) // 2)), 15, (185, 190, 215), align="center")
                pygame.draw.rect(grid, (115, 125, 175), (x, y, tw, th), 1)
            self._grid = grid
        surf.blit(self._grid, (0, 0))

        # Cursores de seleção P1 (vermelho) e P2 (azul)
        for p in (0, 1):
            if self.mode == "training" and p != self.step and not self.locked[p]:
                continue
            i = self.cur[p] % max(1, n)
            x, y, tw, th = self._slots[i]
            pad_p = p
            col = (255, 255, 255) if self.locked[p] else ((255, 85, 75) if p == 0 else (85, 165, 255))
            pygame.draw.rect(surf, col, (x - pad_p, y - pad_p, tw + pad_p * 2, th + pad_p * 2), 2)

class TeamSelectScene(CharSelectScene):
    """Sequential team selection. Repeating the first fighter means solo."""
    def __init__(self, game, mode, cpu_difficulty="normal"):
        super().__init__(game, mode, cpu_difficulty)
        self.teams = [[], []]
        self.team_side = 0

    def handle_event(self, ev):
        p = self.team_side
        if self._mouse_skin(ev):return
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            sw, sh = self.game.screen.get_size()
            mx, my = ev.pos[0]*INTERNAL_W/sw, ev.pos[1]*INTERNAL_H/sh
            idx = next((i for i,r in enumerate(self._slots) if pygame.Rect(r).collidepoint(mx,my)), None)
            if idx is None:return
            self.cur[p] = idx
            act = 'confirm'
        else:
            a=menu_action(ev)
            if not a:return
            act=a[1]
        if act == 'back':
            if self.teams[p]:
                self.teams[p].clear();self.chosen[p]=None
            elif p:
                self.team_side=0;self.teams[0].clear();self.locked[0]=False;self.chosen[0]=None
            else:self.game.set_scene(BattleTypeScene(self.game,next(k for k,v in TEAM_MODES.items() if v==self.mode),self.cpu_difficulty))
            return
        if act=='skin':
            self._cycle_skin(p);return
        if act in ('left','right','up','down'):
            self.cur[p]=(self.cur[p]+{'left':-1,'right':1,'up':-self.COLS,'down':self.COLS}[act])%len(self.ids)
            return
        if act != 'confirm':return
        cid=self._selected_id(p)
        if cid==RANDOM_ID:
            cid=self._random_id(self.teams[p])
        if cid not in self.data:return
        base=SKIN_BASE.get(cid,cid)
        if not self.teams[p]:
            self.teams[p].append(cid);self.chosen[p]=cid;self.cur[p]=self.ids.index(base)
            self.skin_choice[p][base]=self._skin_options(base).index(cid)
            return
        if base!=SKIN_BASE.get(self.teams[p][0],self.teams[p][0]):self.teams[p].append(cid)
        self.locked[p]=True
        if p==0:self.team_side=1
        else:
            teams=tuple(tuple(t) for t in self.teams)
            self.game.set_scene(StageSelectScene(self.game,self.mode,tuple(t[0] for t in teams),self.cpu_difficulty,teams=teams))

    def draw(self,surf):
        super().draw(surf)
        ui.panel(surf,(0,0,INTERNAL_W,37),fill=(14,19,35))
        ui.text(surf,'TIMES - EQUIPE %d / LUTADOR %d'%(self.team_side+1,len(self.teams[self.team_side])+1),(INTERNAL_W//2,3),19,ui.GOLD,align='center')
        ui.text(surf,'Escolha outro para dupla; confirme o mesmo para solo.',(INTERNAL_W//2,22),14,(235,240,255),align='center')
        for i,team in enumerate(self.teams):
            x=self.SIDE_X if i==0 else INTERNAL_W-self.SIDE_X-self.SIDE_W
            w=self.SIDE_W
            ui.panel(surf,(x,278,w,59),fill=(14,19,35))
            for k,cid in enumerate(team):
                name=self.entries[cid].name
                size=12
                while ui.text_width(name,size)>w-8 and size>6:size-=1
                ui.text(surf,name,(x+4,283+k*16),size,(235,240,255))
            if self.locked[i]:ui.text(surf,'SOLO' if len(team)==1 else 'DUPLA',(x+w//2,318),12,ui.GOLD,align='center')


def selection_scene(game, mode, cpu_difficulty="normal"):
    return TeamSelectScene(game,mode,cpu_difficulty) if mode.startswith('teams_') else CharSelectScene(game,mode,cpu_difficulty)

class StageSelectScene(Scene):
    """Carrossel circular: o índice lógico e a posição visual são independentes."""
    SLIDE_TIME = 0.24
    SPACING = 402
    PREVIEW_W, PREVIEW_H = 416, 234

    def __init__(self, game, mode, ids, cpu_difficulty="normal", teams=None):
        super().__init__(game)
        self.mode, self.ids, self.cpu_difficulty = mode, ids, cpu_difficulty
        self.teams = teams
        self.cur = 0
        self.position = 0.0
        self.target = 0
        self.slide_from = 0.0
        self.slide_elapsed = self.SLIDE_TIME
        self.thumbs = {}
        self.stages = [s for s in STAGE_LIST if s.factory]
        self.stages.append(StageInfo(RANDOM_ID, "Cenário aleatório", "Todas as arenas", None))
        for s in self.stages:
            if s.factory:
                # Renderiza a arena real na resolução original, não a miniatura antiga.
                self.thumbs[s.id] = load_stage(s.id).thumbnail((INTERNAL_W, INTERNAL_H))

    def _move(self, direction):
        if len(self.stages) <= 1:
            return
        self.cur = (self.cur + direction) % len(self.stages)
        self.slide_from = self.position
        self.target += direction
        self.slide_elapsed = 0.0

    def update(self, dt):
        super().update(dt)
        if self.slide_elapsed < self.SLIDE_TIME:
            self.slide_elapsed = min(self.SLIDE_TIME, self.slide_elapsed + dt)
            u = self.slide_elapsed / self.SLIDE_TIME
            # Ease-out cúbico, inclusive ao navegar rapidamente durante a transição.
            eased = 1.0 - (1.0 - u) ** 3
            self.position = self.slide_from + (self.target - self.slide_from) * eased
            if self.slide_elapsed >= self.SLIDE_TIME:
                self.position = float(self.cur)
                self.target = self.cur
                self.slide_from = self.position

    def handle_event(self, ev):
        a = menu_action(ev)
        if not a:
            return
        act = a[1]
        if act == "back":
            self.game.set_scene(selection_scene(self.game, self.mode, self.cpu_difficulty))
        elif act in ("left", "up"):
            self._move(-1)
        elif act in ("right", "down"):
            self._move(1)
        elif act == "confirm":
            from scenes import VSScene
            stage_id = self.stages[self.cur].id
            if stage_id == RANDOM_ID:
                candidates = [s.id for s in self.stages if s.factory]
                if not candidates:
                    return
                stage_id = random.choice(candidates)
            self.game.set_scene(VSScene(self.game, self.ids[0], self.ids[1], stage_id, self.mode, self.cpu_difficulty, teams=self.teams))

    def _draw_preview(self, surf, index):
        distance = index - self.position
        focus = max(0.0, 1.0 - abs(distance))
        scale = 0.78 + 0.22 * focus
        w = round(self.PREVIEW_W * scale)
        h = round(self.PREVIEW_H * scale)
        x = round(INTERNAL_W / 2 + distance * self.SPACING - w / 2)
        y = round(190 - h / 2)
        rect = pygame.Rect(x, y, w, h)
        if not rect.colliderect(surf.get_rect()):
            return
        stage = self.stages[index % len(self.stages)]
        pygame.draw.rect(surf, (9, 10, 22), rect.inflate(12, 12), border_radius=4)
        preview = self.thumbs.get(stage.id)
        if stage.id == RANDOM_ID:
            pygame.draw.rect(surf, (20, 20, 40), rect)
            # Moldura interna discreta; a interrogação permanece legível nos vizinhos.
            pygame.draw.rect(surf, (65, 57, 92), rect.inflate(-16, -16), 1)
            size = max(40, round(h * .67))
            _, glyph_h = ui.font(size).size("?")
            ui.text(surf, "?", (rect.centerx, rect.centery - glyph_h // 2), size, ui.GOLD, align="center")
        elif preview is not None:
            surf.blit(pygame.transform.scale(preview, (w, h)), rect)
        else:
            pygame.draw.rect(surf, (20, 20, 40), rect)
            ui.text(surf, stage.name, (rect.centerx, rect.centery), 20, align="center")
        if focus < 1.0:
            shade = pygame.Surface((w, h), pygame.SRCALPHA)
            shade.fill((8, 9, 22, round(150 * (1.0 - focus))))
            surf.blit(shade, rect)
        border = tuple(round(a + (b - a) * focus) for a, b in zip((80, 80, 120), ui.GOLD))
        pygame.draw.rect(surf, border, rect.inflate(4, 4), 2, border_radius=2)
        if focus > 0.8:
            pygame.draw.line(surf, ui.GOLD, (x + w // 2 - 34, y - 4), (x + w // 2 + 34, y - 4), 2)

    def draw(self, surf):
        draw_menu_bg(surf, self.t)
        cx = INTERNAL_W // 2
        stage = self.stages[self.cur]
        # Cabeçalho fixo, atualizado imediatamente ao mudar a seleção.
        ui.text(surf, "ESCOLHA A ARENA", (cx, 7), 17, (185, 185, 215), align="center")
        title_size = 36
        while ui.text_width(stage.name.upper(), title_size) > INTERNAL_W - 40 and title_size > 18:
            title_size -= 1
        ui.text(surf, stage.name.upper(), (cx, 24), title_size, ui.GOLD, align="center")
        ui.text(surf, stage.anime, (cx, 53), 16, (235, 235, 250), align="center")

        # Desenha vizinhos primeiro; a arena mais próxima do centro fica por cima.
        base = math.floor(self.position)
        indices = sorted(range(base - 1, base + 3), key=lambda i: abs(i - self.position), reverse=True)
        old_clip = surf.get_clip()
        surf.set_clip(old_clip.clip(pygame.Rect(0, 69, INTERNAL_W, 244)))
        for index in indices:
            self._draw_preview(surf, index)
        surf.set_clip(old_clip)

        # Setas fixas, separadas da faixa que desliza.
        for x, direction in ((36, -1), (INTERNAL_W - 36, 1)):
            pygame.draw.circle(surf, (16, 18, 35), (x, 190), 19)
            pygame.draw.circle(surf, ui.GOLD, (x, 190), 19, 1)
            pygame.draw.lines(surf, (255, 255, 255), False,
                              [(x - direction * 4, 180), (x + direction * 5, 190), (x - direction * 4, 200)], 3)

        n = len(self.stages)
        for i in range(n):
            x = cx + (i - (n - 1) / 2) * 15
            selected = i == self.cur
            pygame.draw.circle(surf, ui.GOLD if selected else (110, 110, 145), (round(x), 320), 4 if selected else 2)
        ui.text(surf, "%02d / %02d" % (self.cur + 1, n), (INTERNAL_W - 12, 314), 16, (210, 210, 235), align="right")
        ui.text(surf, "A / D ou setas: navegar   |   Enter / J: confirmar   |   Esc: voltar",
                (cx, 337), 16, (230, 230, 245), align="center")


class SettingsScene(Scene):
    TIMES = [30, 60, 99, 0]
    ROUNDS = [1, 2, 3]

    def __init__(self, game):
        super().__init__(game)
        self.menu = MenuList([
            dict(label=lambda: "Tela cheia: %s" % ("SIM" if user["fullscreen"] else "NÃO"),
                 action=self._fs, left=self._fs, right=self._fs),
            dict(label=lambda: "Tempo do round: " + ("Infinito" if user["round_time"] == 0 else "%ds" % user["round_time"]),
                 action=lambda: self._cycle("round_time", self.TIMES, 1),
                 left=lambda: self._cycle("round_time", self.TIMES, -1),
                 right=lambda: self._cycle("round_time", self.TIMES, 1)),
            dict(label=lambda: "Rounds para vencer: %d" % user["rounds_to_win"],
                 action=lambda: self._cycle("rounds_to_win", self.ROUNDS, 1),
                 left=lambda: self._cycle("rounds_to_win", self.ROUNDS, -1),
                 right=lambda: self._cycle("rounds_to_win", self.ROUNDS, 1)),
            dict(label=lambda: "Mostrar hitboxes: %s" % ("SIM" if user["show_hitboxes"] else "NÃO"),
                 action=self._hb, left=self._hb, right=self._hb),
            dict(label=lambda: "Efeitos sonoros: %d%%" % int(user["volume"] * 100),
                 left=lambda: self._vol(-0.1), right=lambda: self._vol(0.1), action=lambda: self._vol(0.1)),
            dict(label=lambda: "Música: %d%%" % round(user["music_volume"] * 100),
                 left=lambda: self._music_vol(-0.05), right=lambda: self._music_vol(0.05), action=lambda: self._music_vol(0.05)),
            dict(label="Controles USB", action=lambda: game.set_scene(GamepadSettingsScene(game))),
            dict(label="Voltar", action=self._back),
        ])

    def _fs(self):
        self.game.toggle_fullscreen()

    def _hb(self):
        user["show_hitboxes"] = not user["show_hitboxes"]

    def _vol(self, d):
        user["volume"] = round(max(0.0, min(1.0, user["volume"] + d)), 1)

    def _music_vol(self, d):
        user["music_volume"] = round(max(0.0, min(1.0, user["music_volume"] + d)), 2)

    def _cycle(self, key, values, d):
        i = values.index(user[key]) if user[key] in values else 0
        user[key] = values[(i + d) % len(values)]

    def _back(self):
        user.save()
        self.game.set_scene(MainMenuScene(self.game))

    def handle_event(self, ev):
        a = menu_action(ev)
        if a:
            if a[1] == "back":
                self._back()
            else:
                self.menu.handle(a[1])

    def draw(self, surf):
        draw_menu_bg(surf, self.t)
        ui.text(surf, "CONFIGURAÇÕES", (INTERNAL_W // 2, 16), 36, (255, 255, 255), align="center")
        self.menu.draw(surf, INTERNAL_W // 2, 49, 21, 27, self.t)
        lines = ["P1: A/D mover  W pular  S agachar  J soco  K chute  U forte  I especial  O habilidade  L supremo",
                 "P2: setas + Numpad 1/2/4/5/6/3 (ou , . / ; ' Shift direito) | Ki: Ctrl direito",
                 "Ki: segure ESPAÇO ou J+U | USB: X+Y (Quadrado+Triângulo) | J+K: arremesso | Esc: pausa"]
        for i, l in enumerate(lines):
            ui.text(surf, l, (INTERNAL_W // 2, 276 + i * 18), 14, (200, 200, 230), align="center")


class GamepadSettingsScene(Scene):
    """Configuração persistente, sem alterar o teclado ou o menu fixo A/B."""
    def __init__(self, game):
        super().__init__(game)
        from gamepads import LABELS, DEFAULT_MAP, mapping, PHYSICAL
        self.labels, self.default, self.mapping, self.physical = LABELS, DEFAULT_MAP, mapping, PHYSICAL
        names = dict(lp='Ataque J', lk='Ataque K', hv='Ataque U', sp='Especial I', sk='Habilidade O', ult='Supremo L', guard='Defesa', dash='Dash')
        items = [dict(label=lambda: 'Primeiro controle: P%d' % user['gamepad_first_player'],
                      action=self._player, left=self._player, right=self._player),
                 dict(label=lambda: 'Vibracao: ' + ('SIM' if user['gamepad_rumble'] else 'NAO'),
                      action=self._rumble, left=self._rumble, right=self._rumble)]
        for key, title in names.items():
            items.append(dict(label=lambda k=key,t=title: t + ': ' + self.labels[self.mapping(user)[k]],
                              left=lambda k=key: self._change(k,-1), right=lambda k=key: self._change(k,1),
                              action=lambda k=key: self._change(k,1)))
        items += [dict(label='Restaurar botoes', action=self._reset), dict(label='Voltar', action=self._back)]
        self.menu=MenuList(items)

    def _player(self):
        user['gamepad_first_player']=3-user['gamepad_first_player'] if user['gamepad_first_player'] in (1,2) else 1
        self.game.gamepads.reassign(); user.save()

    def _rumble(self):
        user['gamepad_rumble']=not user['gamepad_rumble']; user.save()

    def _change(self, key, direction):
        mp=self.mapping(user); old=mp[key]; new=self.physical[(self.physical.index(old)+direction)%len(self.physical)]
        # Troca os botões em vez de atribuir a mesma tecla a duas ações.
        for other in mp:
            if other!=key and mp[other]==new: mp[other]=old; break
        mp[key]=new; user['gamepad_map']=mp; user.save(); self.game.gamepads.clear()

    def _reset(self):
        user['gamepad_map']={}; user.save(); self.game.gamepads.clear()

    def _back(self):
        user.save(); self.game.set_scene(SettingsScene(self.game))

    def handle_event(self, ev):
        a=menu_action(ev)
        if a:
            if a[1]=='back': self._back()
            else: self.menu.handle(a[1])

    def draw(self,surf):
        draw_menu_bg(surf,self.t)
        ui.text(surf,'CONTROLES USB',(INTERNAL_W//2,8),30,(255,255,255),align='center')
        self.menu.draw(surf,INTERNAL_W//2,43,18,22,self.t)
        pads=self.game.gamepads
        for i in (1,2):
            p=pads.for_player(i)
            name=p.name[:38] if p else 'sem controle (teclado disponivel)'
            ui.text(surf,'P%d: %s'%(i,name),(12,310+(i-1)*15),14,(200,220,240))
        ui.text(surf,'Ki: X+Y / Quadrado+Triângulo | A/X: confirmar | B: voltar | Start: pausa',(INTERNAL_W//2,343),13,(200,200,230),align='center')

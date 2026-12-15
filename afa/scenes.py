import anime_vfx
import arcade
import math
"""Cena de luta (com pausa/treino) e tela de resultado."""
import pygame

import settings
import ui
from settings import (INTERNAL_W, INTERNAL_H, GROUND_Y, SIM_DT, MAX_FRAME_TIME,
                      MATCH_END_FRAMES, user)
from controls import KeyboardController, KEYMAP_P1, KEYMAP_P2, menu_action
from gamepads import MENU_EVENT, merge
from characters import load_character
from stages import load_stage
from match import Match
from effects import Effects, draw_projectile
from hud import Hud
from renders.ki_render import aura as ki_aura
from ai import TrainingDummy, DUMMY_MODES, DUMMY_LABELS, BattleAI
from animation import fighter_frame
from player import S_ATTACK, S_HIT, S_BLOCK, S_AIRHIT
from menus import Scene, MenuList, MainMenuScene, CharSelectScene, selection_scene, draw_menu_bg
from sprites import CX, GY

HP_LABELS = {"refill": "Reabastecer", "infinite": "Infinita", "normal": "Normal"}


class VSScene(Scene):
    """Tela estática VS que exibe os dois personagens e carrega a luta em segundo plano."""

    def __init__(self, game, id1, id2, stage_id, mode, cpu_difficulty="normal", teams=None):
        super().__init__(game)
        self.ids = (id1, id2)
        self.teams = teams
        self.reserve_names = [load_character(t[1]).name if len(t)>1 else None for t in teams] if teams else []
        self.stage_id = stage_id
        self.mode = mode
        self.cpu_difficulty = cpu_difficulty
        self.preload = {}
        self.ready = False
        self.fade = False
        self.fade_alpha = 0.0
        self.min_show = 0.55
        self.elapsed = 0.0
        self.progress = 0
        self.total_steps = 7
        self.steps = [self._load_char1, self._load_char2, self._load_stage, self._load_portraits, self._load_clips1, self._load_clips2, self._mark_ready]
        self.stage_thumb = None
        self.portraits = [None, None]
        self.font_timer = 0.0

    def _load_char1(self):
        self.preload["d1"] = load_character(self.ids[0])

    def _load_char2(self):
        self.preload["d2"] = load_character(self.ids[1])

    def _load_stage(self):
        self.preload["stage"] = load_stage(self.stage_id)
        try:
            self.stage_thumb = self.preload["stage"].thumbnail((INTERNAL_W, INTERNAL_H))
        except Exception:
            self.stage_thumb = None

    def _load_portraits(self):
        d1 = self.preload.get("d1")
        d2 = self.preload.get("d2")
        if d1 is not None:
            self.portraits[0] = self.game.sprites.portrait(d1)
        if d2 is not None:
            self.portraits[1] = self.game.sprites.portrait(d2)

    def _load_clips1(self):
        d1 = self.preload.get("d1")
        if d1 is None:
            return
        c = self.preload.get("clips", [None, None])
        c[0] = self.game.sprites.clips(d1)
        self.preload["clips"] = c

    def _load_clips2(self):
        d2 = self.preload.get("d2")
        if d2 is None:
            return
        c = self.preload.get("clips", [None, None])
        c[1] = self.game.sprites.clips(d2)
        self.preload["clips"] = c

    def _mark_ready(self):
        self.ready = True

    def handle_event(self, ev):
        # Tela automática; ignora entradas para não quebrar o preload.
        return

    def update(self, dt):
        super().update(dt)
        self.elapsed += dt
        self.font_timer += dt
        if self.steps:
            step = self.steps.pop(0)
            step()
            self.progress = self.total_steps - len(self.steps)
            return
        if self.ready and self.elapsed >= self.min_show:
            self.fade = True
        if self.fade:
            self.fade_alpha = min(255.0, self.fade_alpha + dt * 420.0)
            if self.fade_alpha >= 255.0:
                self.game.set_scene(FightScene(self.game, self.ids[0], self.ids[1], self.stage_id, self.mode, self.cpu_difficulty, preload=self.preload, teams=self.teams))

    def _draw_bg(self, surf):
        surf.fill((8, 8, 14))
        if self.stage_thumb is not None:
            bg = pygame.transform.scale(self.stage_thumb, (INTERNAL_W, INTERNAL_H))
            bg = bg.copy()
            shade = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
            shade.fill((0, 0, 0, 160))
            bg.blit(shade, (0, 0))
            surf.blit(bg, (0, 0))
        for i in range(0, INTERNAL_W + 160, 160):
            pygame.draw.polygon(surf, (20, 20, 40), [(i, 0), (i + 60, 0), (i - 30, INTERNAL_H), (i - 90, INTERNAL_H)])

    def _draw_portrait(self, surf, side, x, y):
        p = self.portraits[side]
        if p is None:
            # silhueta simples enquanto carrega
            col = (65, 65, 90)
            pygame.draw.ellipse(surf, col, (x - 72, y - 138, 144, 196))
            return
        scale = 4.8
        img = pygame.transform.scale(p, (int(p.get_width() * scale), int(p.get_height() * scale)))
        if side == 1:
            img = pygame.transform.flip(img, True, False)
        shadow = pygame.Surface(img.get_size(), pygame.SRCALPHA)
        shadow.blit(img, (0, 0))
        shadow.fill((0, 0, 0, 120), special_flags=pygame.BLEND_RGBA_MULT)
        surf.blit(shadow, (x - img.get_width() // 2 + 6, y - img.get_height() // 2 + 10))
        surf.blit(img, (x - img.get_width() // 2, y - img.get_height() // 2))

    def draw(self, surf):
        self._draw_bg(surf)
        left = self.preload.get("d1")
        right = self.preload.get("d2")

        self._draw_portrait(surf, 0, 190, 176)
        self._draw_portrait(surf, 1, INTERNAL_W - 190, 176)

        # center plate
        pygame.draw.rect(surf, (10, 12, 26), (INTERNAL_W // 2 - 74, 64, 148, 86), border_radius=8)
        pygame.draw.rect(surf, (255, 208, 56), (INTERNAL_W // 2 - 74, 64, 148, 86), 4, border_radius=8)
        ui.text(surf, "VS", (INTERNAL_W // 2, 79), 44, (255, 255, 255), align="center")

        if left is not None:
            ui.text(surf, left.name.upper(), (32, 44), 20, (255, 255, 255))
            ui.text(surf, left.anime, (32, 67), 12, (255, 220, 140))
        if right is not None:
            ui.text(surf, right.name.upper(), (INTERNAL_W - 32, 44), 20, (255, 255, 255), align="right")
            ui.text(surf, right.anime, (INTERNAL_W - 32, 67), 12, (255, 220, 140), align="right")

        if self.teams:
            ui.text(surf,"%d x %d - SIMULTÂNEO"%(len(self.teams[0]),len(self.teams[1])),(INTERNAL_W//2,154),15,ui.GOLD,align="center")
            for i,t in enumerate(self.teams):
                if len(t)>1:
                    name=self.reserve_names[i]
                    ui.text(surf,"+ "+name,(32 if i==0 else INTERNAL_W-32,86),12,(230,240,255),align="left" if i==0 else "right")
        stage = self.preload.get("stage")
        stage_name = stage.name.upper() if stage is not None else "CARREGANDO CENÁRIO..."
        ui.text(surf, stage_name, (INTERNAL_W // 2, INTERNAL_H - 52), 16, (245, 245, 255), align="center")

        # progress bar
        bx, by, bw, bh = 116, INTERNAL_H - 32, INTERNAL_W - 232, 10
        pygame.draw.rect(surf, (16, 18, 36), (bx, by, bw, bh), border_radius=5)
        fill = int(bw * (self.progress / max(1, self.total_steps)))
        if fill > 0:
            pygame.draw.rect(surf, (255, 210, 68), (bx, by, fill, bh), border_radius=5)
        pygame.draw.rect(surf, (255, 255, 255), (bx, by, bw, bh), 2, border_radius=5)
        msg = "CARREGANDO LUTA..." if not self.ready else "PRONTO!"
        dots = "." * int((self.font_timer * 3.0) % 4)
        ui.text(surf, msg + (dots if msg.startswith("CARREGANDO") else ""), (INTERNAL_W // 2, INTERNAL_H - 18), 12, (255, 255, 255), align="center")

        if self.fade_alpha > 0.0:
            ov = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
            ov.fill((0, 0, 0, int(self.fade_alpha)))
            surf.blit(ov, (0, 0))


class FightScene(Scene):
    def __init__(self, game, id1, id2, stage_id, mode, cpu_difficulty="normal", preload=None, teams=None):
        super().__init__(game)
        self.ids, self.stage_id, self.mode, self.cpu_difficulty = (id1, id2), stage_id, mode, cpu_difficulty
        self.teams = teams
        self.training = mode == "training"
        preload = preload or {}
        d1 = preload.get("d1") or load_character(id1)
        d2 = preload.get("d2") or load_character(id2)
        self.stage = preload.get("stage") or load_stage(stage_id)
        if teams:
            from team_match import TeamMatch
            self.match=TeamMatch(teams,self.stage,mode,user["round_time"],user["rounds_to_win"])
        else:
            self.match = Match(d1, d2, self.stage, mode, user["round_time"], user["rounds_to_win"])
        from cinematic_intros import Director, length
        self.intro_director=Director()
        self.match.intro_duration=length(self.match)
        self.match.edo_difficulty=cpu_difficulty
        self.clips = preload.get("clips") or [game.sprites.clips(d1), game.sprites.clips(d2)]
        if teams:
            self.clips=[game.sprites.clips(f.data) for f in self.match.fighters]
        if any(f.data.id=="orochimaru" for f in self.match.main_fighters):
            for cid in ("hashirama","tobirama"):
                game.sprites.clips(load_character(cid))
        self.fx = Effects()
        self.hud = Hud()
        self.art = arcade.CombatArt()
        self.pad = [KeyboardController(KEYMAP_P1), KeyboardController(KEYMAP_P2)]
        self.dummy = TrainingDummy("stand")
        self.ai_p1 = BattleAI(cpu_difficulty, seed=101)
        self.ai_p2 = BattleAI(cpu_difficulty, seed=202)
        self.team_ai = [BattleAI(cpu_difficulty,seed=303+i*101) for i in range(len(self.match.fighters))] if teams else []
        self.world = pygame.Surface((INTERNAL_W, INTERNAL_H))
        self.acc = 0.0
        self.paused = False
        self.menu = self._build_menu()

    # ------------------------------------------------------------ pause menu
    def _build_menu(self):
        m = self.match
        cfg = m.training_cfg
        hb = dict(label=lambda: "Mostrar hitboxes: %s" % ("SIM" if user["show_hitboxes"] else "NÃO"),
                  action=self._toggle_hb, left=self._toggle_hb, right=self._toggle_hb)
        back = dict(label="Seleção de personagens", action=lambda: self.game.set_scene(selection_scene(self.game, self.mode, self.cpu_difficulty)))
        main = dict(label="Menu principal", action=lambda: self.game.set_scene(MainMenuScene(self.game)))
        cont = dict(label="Continuar", action=self._resume)
        if not self.training:
            return MenuList([cont, hb,
                             dict(label="Reiniciar partida", action=self._restart), back, main])

        def cyc(key, values, d):
            i = values.index(cfg[key])
            cfg[key] = values[(i + d) % len(values)]
            if key == "dummy":
                self.dummy.mode = cfg[key]
        hp_vals, en_vals = ["refill", "infinite", "normal"], ["infinite", "normal"]
        return MenuList([
            cont,
            dict(label=lambda: "Boneco: %s" % DUMMY_LABELS[cfg["dummy"]],
                 action=lambda: cyc("dummy", DUMMY_MODES, 1), left=lambda: cyc("dummy", DUMMY_MODES, -1),
                 right=lambda: cyc("dummy", DUMMY_MODES, 1)),
            dict(label=lambda: "Vida: %s" % HP_LABELS[cfg["hp"]],
                 action=lambda: cyc("hp", hp_vals, 1), left=lambda: cyc("hp", hp_vals, -1),
                 right=lambda: cyc("hp", hp_vals, 1)),
            dict(label=lambda: "Energia: %s" % ("Infinita" if cfg["energy"] == "infinite" else "Normal"),
                 action=lambda: cyc("energy", en_vals, 1), left=lambda: cyc("energy", en_vals, -1),
                 right=lambda: cyc("energy", en_vals, 1)),
            dict(label="Resetar posições", action=lambda: (self.match.reset_training(), self._resume())),
            hb, back, main])

    def _toggle_hb(self):
        user["show_hitboxes"] = not user["show_hitboxes"]

    def _resume(self):
        self.paused = False
        self.game.gamepads.clear()

    def _restart(self):
        self.game.set_scene(FightScene(self.game, self.ids[0], self.ids[1], self.stage_id, self.mode, self.cpu_difficulty, teams=self.teams))

    # ------------------------------------------------------------ events
    def handle_event(self, ev):
        if (ev.type == MENU_EVENT and ev.action == "pause") or (ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE):
            self.paused = not self.paused
            self.game.gamepads.clear()
            for p in self.pad: p.pending.clear(); p.chord.clear()
            return
        from cinematic_intros import active
        if not self.paused and active(self.match) and ((ev.type == pygame.KEYDOWN and ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER)) or (ev.type == MENU_EVENT and getattr(ev,"action",None) in ("confirm","select","accept"))):
            self.match.phase_t=self.match.intro_duration-settings.INTRO_FRAMES
            return
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_F1:
                self._toggle_hb()
                return
        if self.paused:
            a = menu_action(ev)
            if a:
                self.menu.handle(a[1])
            return
        for p in self.pad:
            p.handle_event(ev)

    # ------------------------------------------------------------ update
    def _sprite_of(self, side):
        f = self.match.fighters[side]
        return fighter_frame(self.clips[side], f, bank=self.game.sprites), f

    def update(self, dt):
        super().update(dt)
        if self.paused:
            self.game.gamepads.clear()
            self.menu_t = self.t
            return
        m = self.match
        audio = getattr(self.game, 'audio', None)
        self.acc += min(dt, MAX_FRAME_TIME)
        steps = 0
        while self.acc >= SIM_DT and steps < 8:
            self.acc -= SIM_DT
            steps += 1
            c1 = merge(self.pad[0].consume(), self.game.gamepads.consume(1))
            c2 = merge(self.pad[1].consume(), self.game.gamepads.consume(2))
            if self.teams:
                human={}
                if self.mode!='teams_cpu_vs_cpu':
                    human[m.human_fighter(0)]=c1
                    if self.mode=='teams_local':human[m.human_fighter(1)]=c2
                controls=[human[f] if f in human else self.team_ai[i].controls(f,m.opponent(f),m) for i,f in enumerate(m.main_fighters)]
                c1,c2=controls[:2]
                m.extra_controls=tuple(controls[2:])
            elif self.mode == "cpu_vs_cpu":
                c1 = self.ai_p1.controls(m.fighters[0], m.opponent(m.fighters[0]), m)
                c2 = self.ai_p2.controls(m.fighters[1], m.opponent(m.fighters[1]), m)
            elif self.mode in ("cpu","teams_cpu"):
                c2 = self.ai_p2.controls(m.fighters[1], m.opponent(m.fighters[1]), m)
            elif self.training and m.training_cfg["dummy"] != "player":
                c2 = self.dummy.controls(m.fighters[1], m.fighters[0])
            before = [(f.stats["hits"], f.stats["damage"]) for f in m.fighters]
            previous = tuple(m.fighters)
            audio_before = [(f.state, f.walk_phase) for f in m.fighters] if audio else []
            old_phase = m.phase
            m.step(c1, c2)
            if old_phase != m.phase and m.phase == "intro":
                from cinematic_intros import length
                m.intro_duration=length(m)
            if audio:
                if old_phase != m.phase and m.phase == 'fight': audio.event({'type':'round_start'})
                if tuple(m.fighters)==previous:
                    for f, prior in zip(m.fighters,audio_before):audio.observe(f, prior, m.camera_x)
            if tuple(m.fighters)!=previous:
                self.clips=[self.game.sprites.clips(f.data) for f in m.fighters]
                self.hud.shown=[max(0,f.health/f.data.max_health) for f in m.fighters]
                if tuple(m.fighters[:2])!=previous[:2]:
                    self.ai_p1=BattleAI(self.cpu_difficulty,seed=101)
                    self.ai_p2=BattleAI(self.cpu_difficulty,seed=202)
            self.art.observe(self)
            for i, f in enumerate(m.fighters):
                if i>=2:continue
                if f.stats["hits"] > before[i][0] and (self.mode in ("versus","teams_local") or (i == 0 and self.mode in ("cpu", "training","teams_cpu")) or (i == 1 and self.training and m.training_cfg["dummy"] == "player")):
                    strong = f.stats["damage"] - before[i][1] >= 100
                    self.game.gamepads.rumble(i+1, strong)
            self.hud.update(m)
            if m.over and m.phase_t > MATCH_END_FRAMES:
                if audio: audio.stop_charge()
                self.game.set_scene(ResultScene(self.game, m, self.ids, self.stage_id, self.cpu_difficulty))
                return
        if steps >= 8:
            self.acc = 0.0
        for ev in m.events:
            if audio: audio.event(ev, m.camera_x)
            self.art.event(ev,m)
            if not ev['type'].startswith('sfx_'):
                self.fx.handle(ev, lambda s: (self._sprite_of(s)[0], None))
        m.events.clear()
        if audio: audio.charge_update(m.fighters if m.phase=='fight' else ())
        for i, f in enumerate(m.fighters):
            if getattr(f.data, "id", "") == "todoroki" and f.state == S_ATTACK and f.move and f.move.name == "Ice Slide":
                if f.move_f % 2 == 0:
                    prev_x = f.x - f.facing * 24.0
                    self.fx.handle({"type": "todoroki_ice_trail", "x0": prev_x, "x1": f.x, "y": GROUND_Y - f.alt, "dir": f.facing}, lambda s: (None, None))
        for i, f in enumerate(m.fighters):
            if getattr(f, "unlimited_void_timer", 0) > 0:
                self.fx.void_timer = max(self.fx.void_timer, f.unlimited_void_timer / 60.0)
            if getattr(f, "tsukuyomi_timer", 0) > 0:
                self.fx.tsukuyomi_timer = max(self.fx.tsukuyomi_timer, f.tsukuyomi_timer / 60.0)
            if getattr(f.data, "id", "") == "sukuna":
                bg_t = getattr(f, "sukuna_domain_bg_timer", 0)
                if bg_t > 0:
                    self.fx.sukuna_domain_timer = bg_t / 60.0
                else:
                    self.fx.sukuna_domain_timer = 0.0
            if getattr(f, "time_stop_timer", 0) > 0:
                self.fx.time_stop_max = float(getattr(f, "time_stop_max_sec", 5.0))
                self.fx.time_stop_timer = max(self.fx.time_stop_timer, f.time_stop_timer / 60.0)
            if f.trail > 0 and f.t % 3 == 0:
                self.fx.add_ghost(self._sprite_of(i)[0], f.x, GROUND_Y - f.alt, 0.22)
            if getattr(f.data, "id", "") == "deku" and f.state == S_ATTACK and f.move:
                if f.move_f % (2 if "delaware" in f.move.name.lower() else 3) == 0:
                    is_kick = ("manchester" in f.move.name.lower()) or ("st. louis" in f.move.name.lower())
                    hx_off = f.facing * (30 + (f.move_f % 4) * 6)
                    hy_off = 28 if f.move.slot.startswith("cr_") else (36 if is_kick else 50)
                    gx, gy = f.x + hx_off, GROUND_Y - f.alt - hy_off
                    heavy_move = f.move.cost >= 25 or f.move.slot in ("hv", "f_hv", "cr_hv", "air_hv", "air_d_hv")
                    self.fx.spawn_deku_wind(
                        gx, gy,
                        direction=f.facing,
                        count=2 if heavy_move else 1,
                        speed=260 if heavy_move else 200,
                        length=28 if heavy_move else 18,
                        spread_y=20 if heavy_move else 12,
                        width=2,
                    )
        cam = int(round(m.camera_x))
        for p in m.projectiles:
            self.fx.projectile_trail(p)
        self.fx.update(dt)

    def draw(self, surf):
        m, w = self.match, self.world
        cam = int(round(m.camera_x))
        self.stage.draw(w, cam, self.t)
        from cinematic_intros import active
        if active(m):
            self.intro_director.draw(w,m)
            surf.blit(w,(0,0))
            if self.paused:
                veil=pygame.Surface((INTERNAL_W,INTERNAL_H),pygame.SRCALPHA);veil.fill((0,0,0,150));surf.blit(veil,(0,0))
                ui.text(surf,"PAUSA",(INTERNAL_W//2,40),48,(255,214,80),align="center")
                self.menu.draw(surf,INTERNAL_W//2,100,24,30,self.t)
            return
        self.fx.draw_unlimited_void_bg(w, self.t)
        self.fx.draw_back(w, cam)
        from renders.naruto_kid_render import backdrop as naruto_kid_backdrop
        naruto_kid_backdrop(w, m.fighters, cam)
        from renders.naruto_one_tail_render import backdrop as naruto_one_tail_backdrop
        naruto_one_tail_backdrop(w, m.fighters, cam)
        from renders.sasuke_kid_video import backdrop as sasuke_backdrop
        sasuke_backdrop(w,m.fighters,cam)
        from renders.sakura_render import backdrop as sakura_backdrop
        sakura_backdrop(w,m.fighters,cam)
        from renders.sasuke_cs2_render import backdrop as sasuke_cs2_backdrop
        sasuke_cs2_backdrop(w,m.fighters,cam)
        from renders.jonathan_render import backdrop as jonathan_backdrop
        jonathan_backdrop(w, m.fighters, cam)
        from renders.kira_render import backdrop as kira_backdrop
        kira_backdrop(w, m.fighters, cam)
        from renders.diavolo_render import backdrop as diavolo_backdrop
        diavolo_backdrop(w, m.fighters, cam)
        from renders.joseph_render import backdrop as joseph_backdrop
        joseph_backdrop(w, m.fighters, cam)
        from renders.valentine_render import backdrop as valentine_backdrop
        valentine_backdrop(w, m.fighters, cam)
        from renders.adam_render import backdrop
        backdrop(w, m.fighters)
        from renders.megumi_render import backdrop as megumi_backdrop
        megumi_backdrop(w, m.fighters)
        from renders.mui_render import backdrop as mui_backdrop
        mui_backdrop(w, m.fighters)
        from renders.baki_render import backdrop as baki_backdrop
        baki_backdrop(w, m.fighters)
        from renders.god_duo_render import backdrop as gods_backdrop
        gods_backdrop(w, m.fighters)
        from renders.obito_render import backdrop as obito_backdrop
        obito_backdrop(w,m.fighters)
        from renders.aizen_tybw_render import backdrop as tybw_backdrop
        tybw_backdrop(w,m.fighters)
        from renders.gear5_render import backdrop as g5_backdrop
        g5_backdrop(w,m.fighters)
        from renders.shikamaru_render import backdrop as shikamaru_backdrop
        shikamaru_backdrop(w,m.fighters,cam)
        from renders.kisame_render import backdrop as kisame_backdrop
        kisame_backdrop(w,m.fighters,cam)
        from renders.sasori_render import backdrop as sasori_backdrop
        sasori_backdrop(w,m.fighters,cam)
        from renders.konan_render import backdrop as konan_backdrop
        konan_backdrop(w,m.fighters,cam)
        from renders.orochimaru_render import backdrop as orochimaru_backdrop
        orochimaru_backdrop(w,m.fighters,cam)
        from renders.kakuzu_render import backdrop as kakuzu_backdrop
        kakuzu_backdrop(w,m.fighters,cam)
        from renders.hidan_render import backdrop as hidan_backdrop
        hidan_backdrop(w,m.fighters,cam)
        from renders.itachi_video_render import backdrop as itachi_backdrop
        itachi_backdrop(w,m.fighters,cam)
        from renders.pain_render import backdrop as pain_backdrop
        pain_backdrop(w,m.fighters,m.projectiles,cam)
        from renders.gedo_render import background as gedo_background, is_gedo
        for proj in m.projectiles:
            if is_gedo(proj) and not proj.dead:
                gedo_background(w,proj,cam)
        from renders.hashirama_render import background as hashirama_background
        hashirama_background(w,m.fighters,m.projectiles,cam)
        from renders.hiruzen_render import background as hiruzen_background
        hiruzen_background(w,m.fighters,m.projectiles,cam)
        from renders.tobirama_render import background as tobirama_background
        tobirama_background(w,m.fighters,m.projectiles,cam)
        from renders.gaara_render import background as gaara_background
        gaara_background(w,m.fighters,m.projectiles,cam)
        from renders.shisui_render import backdrop as shisui_backdrop, hidden as shisui_hidden, cinema_foreground
        from renders.ninja_rework_render import backdrop as ninja_video_backdrop
        ninja_video_backdrop(w,m.fighters,cam)
        from renders.ichigo_tybw_video import backdrop as ichigo_tybw_backdrop
        ichigo_tybw_backdrop(w,m.fighters,cam)
        from renders.ichigo_rework_render import backdrop as ichigo_backdrop
        ichigo_backdrop(w,m.fighters,cam)
        from renders.rukia_ice import backdrop as rukia_backdrop
        rukia_backdrop(w,m.fighters,cam)
        from renders.grimmjow_render import backdrop as grimmjow_backdrop
        grimmjow_backdrop(w,m.fighters,cam)
        from renders.hinata_shoyo_fx import backdrop as haikyuu_backdrop
        haikyuu_backdrop(w,m.fighters,cam)
        from renders.subaru_render import backdrop as subaru_backdrop
        subaru_backdrop(w,m,cam)
        from renders.david_render import backdrop as david_backdrop
        david_backdrop(w,m,cam)
        from renders.shoto_fx import backdrop as shoto_backdrop
        shoto_backdrop(w,m.fighters,cam)
        from renders.bakugo_fx import backdrop as bakugo_backdrop
        bakugo_backdrop(w,m.fighters,cam)
        from renders.all_might_fx import backdrop as all_might_backdrop
        all_might_backdrop(w,m.fighters,cam)
        from renders.mirio_fx import backdrop as mirio_backdrop
        mirio_backdrop(w,m.fighters,cam)
        from renders.kirishima_fx import backdrop as kirishima_backdrop
        kirishima_backdrop(w,m.fighters,cam)
        from renders.dabi_fx import backdrop as dabi_backdrop
        dabi_backdrop(w,m.fighters,cam)
        from renders.jogo_fx import backdrop as jogo_backdrop
        jogo_backdrop(w,m.fighters,cam)
        from renders.kizaru_fx import backdrop as kizaru_backdrop
        kizaru_backdrop(w,m.fighters,cam)
        from renders.zeus_fx import backdrop as zeus_backdrop
        zeus_backdrop(w,m.fighters,cam)
        from renders.qin_fx import backdrop as qin_backdrop
        qin_backdrop(w,m.fighters,cam)
        from renders.tesla_fx import backdrop as tesla_backdrop
        tesla_backdrop(w,m.fighters,cam)
        from renders.roger_fx import backdrop as roger_backdrop
        roger_backdrop(w,m.fighters,cam)
        from renders.shanks_fx import backdrop as shanks_backdrop
        shanks_backdrop(w,m.fighters,cam)
        from renders.matsumoto_fx import backdrop as matsumoto_backdrop
        matsumoto_backdrop(w,m.fighters,cam)
        from renders.power_fx import backdrop as power_backdrop
        power_backdrop(w,m.fighters,cam)
        from renders.endeavor_fx import backdrop as endeavor_backdrop
        endeavor_backdrop(w,m.fighters,cam)
        from renders.sukuna_shinjuku_fx import backdrop as shinjuku_backdrop
        shinjuku_backdrop(w,m.fighters,cam)
        from renders.sukuna_itadori_fx import backdrop as sukuna_backdrop
        sukuna_backdrop(w,m.fighters,cam)
        from renders.chad_fx import backdrop as chad_backdrop
        chad_backdrop(w,m.fighters,cam)
        from renders.tokoyami_fx import backdrop as tokoyami_backdrop
        tokoyami_backdrop(w,m.fighters,cam)
        from renders.shigaraki_fx import backdrop as shigaraki_backdrop
        shigaraki_backdrop(w,m.fighters,cam)
        from renders.uraraka_fx import backdrop as uraraka_backdrop
        uraraka_backdrop(w,m.fighters,cam)
        from renders.deku_new_fx import backdrop as deku_backdrop
        deku_backdrop(w,m.fighters,cam)
        from renders.kaneki_fx import backdrop as kaneki_backdrop
        kaneki_backdrop(w,m.fighters,cam)
        from renders.baryon_render import backdrop as baryon_backdrop
        baryon_backdrop(w,m.fighters,cam)
        from renders.six_paths_render import backdrop as six_backdrop
        six_backdrop(w,m.fighters,cam)
        from renders.escanor_render import backdrop as esc_backdrop
        esc_backdrop(w,m.fighters,cam)
        from renders.meliodas_render import backdrop as mel_backdrop
        mel_backdrop(w,m.fighters,cam)
        from renders.eren_render import backdrop as eren_backdrop
        eren_backdrop(w,m.fighters,cam)
        from renders.hitsugaya_render import backdrop as hitsugaya_backdrop
        hitsugaya_backdrop(w,m.fighters,cam)
        from renders.yamamoto_render import backdrop as yamamoto_backdrop
        yamamoto_backdrop(w,m.fighters,cam)
        from renders.zaraki_render import backdrop as zaraki_backdrop
        zaraki_backdrop(w,m.fighters,cam)
        from renders.renji_render import backdrop as renji_backdrop
        renji_backdrop(w,m.fighters,cam)
        from renders.yhwach_render import backdrop as yhwach_backdrop
        yhwach_backdrop(w,m.fighters,cam)
        from renders.orihime_render import backdrop as orihime_backdrop
        orihime_backdrop(w,m.fighters,cam)
        from renders.urahara_render import backdrop as urahara_backdrop
        urahara_backdrop(w,m.fighters,cam)
        from renders.yoruichi_render import backdrop as yoruichi_backdrop
        yoruichi_backdrop(w,m.fighters,cam)
        from renders.byakuya_render import backdrop as byakuya_backdrop
        byakuya_backdrop(w,m.fighters,cam)
        shisui_backdrop(w,m.fighters,cam)
        # Replace the entire arena, before fighters, impacts and HUD.
        from renders.malevolent_shrine import backdrop as malevolent_shrine_backdrop
        if not malevolent_shrine_backdrop(w, m.fighters, m.projectiles, self.t):
            self.fx.draw_sukuna_domain_bg(w, self.t)
        from renders.luffy_stardust_fx import backdrop as luffy_backdrop
        luffy_backdrop(w,m.fighters)
        for f in m.fighters:
            if getattr(f,"hakai_erased",False) and f.health<=0:
                from renders.god_duo_render import hakai_particles
                hakai_particles(w,f,m.tick,cam)
                continue
            if getattr(f,"edo_gone",False): continue
            if shisui_hidden(f): continue
            self.fx.draw_shadow(w, f.x - cam, f.alt)
            if self.teams and f.health>0:
                col=(255,95,90) if m.team_of(f)==0 else (86,170,255)
                pygame.draw.ellipse(w,col,(round(f.x-cam-16),round(GROUND_Y+1),32,6),1)
            if f.data.rig.get("luffy_base_rework"):
                from renders.luffy_stardust_fx import aura as luffy_aura
                luffy_aura(w,f,cam,m.tick)
            else:
                ki_aura(w, f, cam)
        order = sorted(range(len(m.fighters)), key=lambda i: 1 if m.fighters[i].state == S_ATTACK else 0)
        for i in order:
            f = m.fighters[i]
            if getattr(f,"edo_gone",False) or shisui_hidden(f) or (getattr(f,"hakai_erased",False) and f.health<=0): continue
            if getattr(f, "chibaku_trapped", False) and any(getattr(p.data, "chibaku_tensei", False) and getattr(p, "rock_formed", False) and not p.dead and not m.allied(p.owner,f) for p in m.projectiles):
                continue
            from renders.kizaru_dash import draw as draw_kizaru_dash
            if draw_kizaru_dash(w, f, cam):
                continue  # light form replaces the fighter sprite only during dash
            frame = fighter_frame(self.clips[i], f, bank=self.game.sprites)
            if f.data.id == "david_martinez":
                from renders.david_render import afterimages
                afterimages(w, f, frame, cam, GY)
            if f.state == S_ATTACK and f.move and getattr(f.move, "spawn_clone", False):
                cnt = max(1, int(getattr(f.move, "clone_count", 1)))
                for c_idx in range(1, cnt + 1):
                    clone_surf = frame.copy()
                    off_x = f.facing * (28 * c_idx)
                    off_y = -14 if getattr(f.move, "slot", "").startswith("air_") else 0
                    w.blit(clone_surf, (int(f.x + off_x - cam) - clone_surf.get_width() // 2, int(GROUND_Y - f.alt + off_y) - GY))
            jitter = (1 if (f.hitstop // 2) % 2 else -1) if (f.hitstop > 0 and f.state in (S_HIT, S_BLOCK, S_AIRHIT)) else 0
            blit_x = int(f.x - cam) - frame.get_width() // 2 + jitter * 2
            blit_y = int(GROUND_Y - f.alt) - GY
            if f.hitstop and f.state in (S_HIT,S_AIRHIT,S_BLOCK):
                arcade.rim(w,frame,blit_x,blit_y,(90,220,255) if f.state==S_BLOCK else arcade.WHITE)
            elif f.state == S_ATTACK and f.move and getattr(f.move,"cost",0)>0:
                arcade.rim(w,frame,blit_x,blit_y,arcade.ACCENTS.get(f.data.id,arcade.GOLD))
            if getattr(f,"edo_owner",None) is not None:
                ui.text(w,f.data.name.split()[0]+" [CPU]",(int(f.x-cam),int(GROUND_Y-f.alt-98)),10,(180,224,255),align="center")
            if getattr(f, "god_paralyze_timer", 0) > 0:
                try:
                    m_par = pygame.mask.from_surface(frame, threshold=16)
                    for ox_p, oy_p in ((-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2), (2, -2), (-2, 2), (2, 2)):
                        for px_m, py_m in m_par.outline():
                            pygame.draw.circle(w, (245, 38, 52), (blit_x + px_m + ox_p, blit_y + py_m + oy_p), 2)
                except Exception:
                    pygame.draw.rect(w, (245, 38, 52), (blit_x, blit_y, frame.get_width(), frame.get_height()), 2)
            if getattr(f.data, "rig", {}).get("mystic_gohan_attire"):
                try:
                    m_mg = pygame.mask.from_surface(frame, threshold=16)
                    for ox_g, oy_g in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        for px_g, py_g in m_mg.outline():
                            gx_p, gy_p = blit_x + px_g + ox_g, blit_y + py_g + oy_g
                            if 0 <= gx_p < w.get_width() and 0 <= gy_p < w.get_height():
                                w.set_at((gx_p, gy_p), (255, 255, 255))
                except Exception:
                    pass
            if getattr(f.data, "id", "") == "teen_gohan" and f.state == S_ATTACK and f.move and getattr(f.move, "slot", "") == "sk_ult":
                try:
                    if not hasattr(self, "_goku_spirit_clips"):
                        self._goku_spirit_clips = self.game.sprites.clips(load_character("goku"))
                    gk_clip = self._goku_spirit_clips.get("kamehameha") or self._goku_spirit_clips["idle"]
                    u_gk = min(1.0, max(0.0, float(getattr(f, "move_f", 0)) / float(max(1, getattr(f.move, "total_frames", 40)))))
                    gk_fr = gk_clip.get(f.t, u_gk, f.facing < 0).copy()
                    gk_fr.set_alpha(255)
                    gx_spirit = int(f.x - f.facing * 26 - cam) - gk_fr.get_width() // 2 + jitter * 2
                    gy_spirit = int(GROUND_Y - f.alt) - GY - 4
                    w.blit(gk_fr, (gx_spirit, gy_spirit))
                except Exception:
                    pass
            from renders.megumi_render import fighter_layer
            from renders.mui_render import fighter_layer as mui_layer
            from renders.baki_render import fighter_layer as baki_layer
            from renders.god_duo_render import fighter_layer as gods_layer
            from renders.obito_render import fighter_layer as obito_layer
            from renders.aizen_tybw_render import fighter_layer as tybw_layer
            from renders.gear5_render import fighter_layer as g5_layer
            from renders.pain_render import fighter_layer as pain_layer
            from renders.guy_render import fighter_layer as guy_layer
            from renders.zenitsu_render import fighter_layer as zenitsu_layer
            from renders.tanjiro_render import fighter_layer as tanjiro_layer
            from renders.inosuke_render import fighter_layer as inosuke_layer
            from renders.nezuko_render import fighter_layer as nezuko_layer
            from renders.tomioka_render import fighter_layer as tomioka_layer
            from renders.shinobu_render import fighter_layer as shinobu_layer
            from renders.gappy_render import fighter_layer as gappy_layer
            from renders.jolyne_render import fighter_layer as jolyne_layer
            from renders.johnny_render import fighter_layer as johnny_layer
            from renders.giorno_render import fighter_layer as giorno_layer
            from renders.josuke_render import fighter_layer as josuke_layer
            from renders.muzan_render import fighter_layer as muzan_layer
            from renders.gyutaro_render import fighter_layer as gyutaro_layer
            from renders.gyokko_render import fighter_layer as gyokko_layer
            from renders.hantengu_render import fighter_layer as hantengu_layer
            from renders.akaza_render import fighter_layer as akaza_layer
            from renders.douma_render import fighter_layer as douma_layer
            from renders.kokushibo_render import fighter_layer as kokushibo_layer
            from renders.yoriichi_render import fighter_layer as yoriichi_layer
            from renders.obanai_render import fighter_layer as obanai_layer
            from renders.sanemi_render import fighter_layer as sanemi_layer
            from renders.gyomei_render import fighter_layer as gyomei_layer
            from renders.mitsuri_render import fighter_layer as mitsuri_layer
            from renders.tokito_render import fighter_layer as tokito_layer
            from renders.uzui_render import fighter_layer as uzui_layer
            from renders.rengoku_render import fighter_layer as rengoku_layer
            from renders.gojo_render import fighter_layer as gojo_layer
            from renders.neji_render import fighter_layer as neji_layer
            from renders.kakashi_render import fighter_layer as kakashi_layer
            if not zenitsu_layer(w,f,frame,cam,GY) and not tanjiro_layer(w,f,frame,cam,GY) and not inosuke_layer(w,f,frame,cam,GY) and not nezuko_layer(w,f,frame,cam,GY) and not tomioka_layer(w,f,frame,cam,GY) and not shinobu_layer(w,f,frame,cam,GY) and not gappy_layer(w,f,frame,cam,GY) and not jolyne_layer(w,f,frame,cam,GY) and not johnny_layer(w,f,frame,cam,GY) and not giorno_layer(w,f,frame,cam,GY) and not josuke_layer(w,f,frame,cam,GY) and not muzan_layer(w,f,frame,cam,GY) and not gyutaro_layer(w,f,frame,cam,GY) and not gyokko_layer(w,f,frame,cam,GY) and not hantengu_layer(w,f,frame,cam,GY) and not akaza_layer(w,f,frame,cam,GY) and not douma_layer(w,f,frame,cam,GY) and not kokushibo_layer(w,f,frame,cam,GY) and not yoriichi_layer(w,f,frame,cam,GY) and not obanai_layer(w,f,frame,cam,GY) and not sanemi_layer(w,f,frame,cam,GY) and not gyomei_layer(w,f,frame,cam,GY) and not mitsuri_layer(w,f,frame,cam,GY) and not tokito_layer(w,f,frame,cam,GY) and not uzui_layer(w,f,frame,cam,GY) and not rengoku_layer(w,f,frame,cam,GY) and not gojo_layer(w,f,frame,cam,GY) and not guy_layer(w,f,frame,cam,GY) and not neji_layer(w,f,frame,cam,GY) and not kakashi_layer(w,f,frame,cam,GY) and not pain_layer(w,f,frame,cam,GY) and not g5_layer(w,f,frame,cam,GY) and not tybw_layer(w,f,frame,cam,GY) and not obito_layer(w,f,frame,cam,GY) and not gods_layer(w, f, frame, cam, GY) and not baki_layer(w, f, frame, cam, GY) and not mui_layer(w, f, frame, cam, GY) and not fighter_layer(w, f, frame, cam, GY):
                w.blit(frame, (blit_x, blit_y))
            if getattr(f.data, "id", "") == "goku_blue" and getattr(f, "kaioken_blue_active", False):
                import math as _math_kb
                kx_c = int(f.x - cam) + jitter * 2
                ky_c = int(GROUND_Y - f.alt) - 38
                pul_k = 1.0 + 0.12 * _math_kb.sin(self.t * 30.0)
                ks = pygame.Surface((136, 136), pygame.SRCALPHA)
                pygame.draw.circle(ks, (45, 165, 255, 75), (68, 68), int(48 * pul_k))
                pygame.draw.circle(ks, (155, 55, 235, 115), (68, 68), int(40 * pul_k), 4)
                pygame.draw.circle(ks, (245, 42, 65, 175), (68, 68), int(33 * pul_k), 3)
                for k_f in range(10):
                    ang_f = self.t * 16.0 + k_f * (_math_kb.tau / 10.0)
                    r1_f = 22.0 * pul_k
                    r2_f = (36.0 + 8.0 * abs(_math_kb.sin(self.t * 22.0 + k_f))) * pul_k
                    c_f = (255, 55, 75, 220) if k_f % 2 == 0 else (185, 75, 255, 210)
                    pygame.draw.line(ks, c_f, (68 + int(_math_kb.cos(ang_f) * r1_f), 68 + int(_math_kb.sin(ang_f) * r1_f)), (68 + int(_math_kb.cos(ang_f) * r2_f), 68 + int(_math_kb.sin(ang_f) * r2_f)), 3)
                w.blit(ks, (kx_c - 68, ky_c - 68))
            if f.state == S_ATTACK and f.move and getattr(f.move, "frieza_purple_flight", False):
                import math as _math_sc
                ax_c = int(f.x - cam) + jitter * 2
                ay_c = int(GROUND_Y - f.alt) - 38
                pulse_a = 1.0 + 0.10 * _math_sc.sin(self.t * 28.0)
                aura_s = pygame.Surface((132, 132), pygame.SRCALPHA)
                pygame.draw.circle(aura_s, (145, 42, 235, 95), (66, 66), int(48 * pulse_a))
                pygame.draw.circle(aura_s, (176, 78, 255, 165), (66, 66), int(38 * pulse_a), 4)
                for k_fl in range(10):
                    ang_fl = self.t * 14.0 + k_fl * (_math_sc.tau / 10.0)
                    r_in = 24.0 * pulse_a
                    r_out = (38.0 + 8.0 * abs(_math_sc.sin(self.t * 20.0 + k_fl))) * pulse_a
                    p_a = (66 + int(_math_sc.cos(ang_fl) * r_in), 66 + int(_math_sc.sin(ang_fl) * r_in))
                    p_b = (66 + int(_math_sc.cos(ang_fl + 0.18) * r_out), 66 + int(_math_sc.sin(ang_fl + 0.18) * r_out))
                    p_c = (66 + int(_math_sc.cos(ang_fl - 0.18) * r_out), 66 + int(_math_sc.sin(ang_fl - 0.18) * r_out))
                    pygame.draw.polygon(aura_s, (188, 92, 255, 215), [p_a, p_b, p_c])
                w.blit(aura_s, (ax_c - 66, ay_c - 66))
        from renders.naruto_adult_fx import draw_clones
        draw_clones(w,m,cam)
        from renders.hinata_shoyo_fx import fighter_fx as haikyuu_fx
        for f in m.fighters: haikyuu_fx(w,f,cam)
        from renders.baryon_render import fighter_fx as baryon_fx
        for f in m.fighters: baryon_fx(w,f,cam)
        from renders.david_render import fighter_fx as david_fx
        for f in m.fighters: david_fx(w,f,cam)
        from renders.shoto_fx import fighter_fx as shoto_fx
        for f in m.fighters: shoto_fx(w,f,cam)
        from renders.bakugo_fx import fighter_fx as bakugo_fx
        for f in m.fighters: bakugo_fx(w,f,cam)
        from renders.all_might_fx import fighter_fx as all_might_fx
        for f in m.fighters: all_might_fx(w,f,cam)
        from renders.mirio_fx import fighter_fx as mirio_fx
        for f in m.fighters: mirio_fx(w,f,cam)
        from renders.kirishima_fx import fighter_fx as kirishima_fx
        for f in m.fighters: kirishima_fx(w,f,cam)
        from renders.dabi_fx import fighter_fx as dabi_fx
        for f in m.fighters: dabi_fx(w,f,cam)
        from renders.jogo_fx import fighter_fx as jogo_fx
        for f in m.fighters: jogo_fx(w,f,cam)
        from renders.kizaru_fx import fighter_fx as kizaru_fx
        for f in m.fighters: kizaru_fx(w,f,cam)
        from renders.zeus_fx import fighter_fx as zeus_fx
        for f in m.fighters: zeus_fx(w,f,cam)
        from renders.qin_fx import fighter_fx as qin_fx
        for f in m.fighters: qin_fx(w,f,cam)
        from renders.tesla_fx import fighter_fx as tesla_fx
        for f in m.fighters: tesla_fx(w,f,cam)
        from renders.saber_fx import fighter_fx as saber_fx
        for f in m.fighters: saber_fx(w,f,cam)
        from renders.gilgamesh_fx import fighter_fx as gilgamesh_fx
        for f in m.fighters: gilgamesh_fx(w,f,cam)
        from renders.roger_fx import fighter_fx as roger_fx
        for f in m.fighters: roger_fx(w,f,cam)
        from renders.shanks_fx import fighter_fx as shanks_fx
        for f in m.fighters: shanks_fx(w,f,cam)
        from renders.matsumoto_fx import fighter_fx as matsumoto_fx
        for f in m.fighters: matsumoto_fx(w,f,cam)
        from renders.power_fx import fighter_fx as power_fx
        for f in m.fighters: power_fx(w,f,cam)
        from renders.endeavor_fx import fighter_fx as endeavor_fx
        for f in m.fighters: endeavor_fx(w,f,cam)
        from renders.sukuna_shinjuku_fx import fighter_fx as shinjuku_fx
        for f in m.fighters: shinjuku_fx(w,f,cam)
        from renders.sukuna_itadori_fx import fighter_fx as sukuna_fx
        for f in m.fighters: sukuna_fx(w,f,cam)
        from renders.chad_fx import fighter_fx as chad_fx
        for f in m.fighters: chad_fx(w,f,cam)
        from renders.tokoyami_fx import fighter_fx as tokoyami_fx
        for f in m.fighters: tokoyami_fx(w,f,cam)
        from renders.shigaraki_fx import fighter_fx as shigaraki_fx
        for f in m.fighters: shigaraki_fx(w,f,cam)
        from renders.uraraka_fx import fighter_fx as uraraka_fx
        for f in m.fighters: uraraka_fx(w,f,cam)
        from renders.deku_new_fx import fighter_fx as deku_fx
        for f in m.fighters: deku_fx(w,f,cam)
        from renders.kaneki_fx import fighter_fx as kaneki_fx
        for f in m.fighters: kaneki_fx(w,f,cam)
        from renders.six_paths_render import fighter_fx as six_fx
        for f in m.fighters: six_fx(w,f,cam)
        from renders.banlight_render import fighter_fx as bl_fx
        for f in m.fighters: bl_fx(w,f,cam)
        from renders.subaru_render import fighter_fx as subaru_fx
        for f in m.fighters: subaru_fx(w,f,cam)
        from renders.escanor_render import fighter_fx as esc_fx
        for f in m.fighters: esc_fx(w,f,cam)
        from renders.meliodas_render import fighter_fx as mel_fx
        for f in m.fighters: mel_fx(w,f,cam)
        from renders.eren_render import fighter_fx as eren_fx
        for f in m.fighters: eren_fx(w,f,cam)
        from renders.hitsugaya_render import fighter_fx as hitsugaya_fx
        for f in m.fighters: hitsugaya_fx(w,f,cam)
        from renders.yamamoto_render import fighter_fx as yamamoto_fx
        for f in m.fighters: yamamoto_fx(w,f,cam)
        from renders.zaraki_render import fighter_fx as zaraki_fx
        for f in m.fighters: zaraki_fx(w,f,cam)
        from renders.naruto_kid_render import charge as nk_charge
        for f in m.fighters: nk_charge(w,f,cam,self.t)
        from renders.naruto_one_tail_render import charge as nk1_charge
        for f in m.fighters: nk1_charge(w,f,cam,self.t)
        from renders.gaara_render import charge as gaara_charge
        for f in m.fighters: gaara_charge(w,f,cam)
        from renders.subaru_render import draw_assists
        draw_assists(w,m,cam)
        for fighter in m.fighters:
            anime_vfx.fighter(w, fighter, cam)
        for p in m.projectiles:
            draw_projectile(w, p, cam, self.t)
            anime_vfx.projectile(w, p, cam)
        for idx_sn, f_sn in enumerate(m.fighters):
            if getattr(f_sn.data, "id", "") == "luffy_snakeman" and f_sn.state == S_ATTACK and f_sn.move:
                slot_sn = getattr(f_sn.move, "slot", "")
                if slot_sn.startswith("combo_"):
                    continue
                opp_sn = m.opponent(f_sn)
                if slot_sn == "sp_ult":
                    from player import snakeman_li_arm_state
                    pts_w, (fwx, fwy), _, _ = snakeman_li_arm_state(f_sn, opp_sn)
                    pts_scr = [(int(px_w - cam), int(py_w)) for px_w, py_w in pts_w]
                    ex_sn, ey_sn = int(fwx - cam), int(fwy)
                    if len(pts_scr) >= 2:
                        pygame.draw.lines(w, (24, 14, 30), False, pts_scr, 15)
                        pygame.draw.lines(w, (16, 12, 22), False, pts_scr, 10)
                        pygame.draw.lines(w, (225, 28, 56), False, [(px_v, py_v - 2) for px_v, py_v in pts_scr], 2)
                        for jx, jy in pts_scr[1:-1]:
                            pygame.draw.circle(w, (16, 12, 22), (jx, jy), 6)
                            pygame.draw.circle(w, (225, 28, 56), (jx, jy), 3)
                    fist_rad = 14
                    pygame.draw.circle(w, (235, 28, 56), (ex_sn, ey_sn), fist_rad + 3)
                    pygame.draw.circle(w, (16, 12, 22), (ex_sn, ey_sn), fist_rad)
                    pygame.draw.circle(w, (225, 28, 56), (ex_sn - fist_rad // 4, ey_sn - fist_rad // 4), max(3, fist_rad // 2))
                    pygame.draw.circle(w, (255, 215, 225), (ex_sn - fist_rad // 3, ey_sn - fist_rad // 3), max(2, fist_rad // 4))
                elif slot_sn == "sp":
                    from player import snakeman_i_rain_12_arms
                    rain_state = snakeman_i_rain_12_arms(f_sn, opp_sn)
                    for up_p in rain_state.get("up_punches", []):
                        u_pts_s = [(int(px_w - cam), int(py_w)) for px_w, py_w in up_p.get("pts", [])]
                        f_sn_y = float(GROUND_Y - getattr(f_sn, "alt", 0.0) - getattr(getattr(f_sn, "data", None), "stand_h", 86.0) * 0.64)
                        ufx_s, ufy_s = int(up_p.get("fist", (f_sn.x, f_sn_y))[0] - cam), int(up_p.get("fist", (f_sn.x, f_sn_y))[1])
                        if len(u_pts_s) >= 2:
                            pygame.draw.lines(w, (145, 22, 38), False, u_pts_s, 12)
                            pygame.draw.lines(w, (18, 12, 22), False, u_pts_s, 8)
                            pygame.draw.lines(w, (225, 28, 56), False, [(px_v, py_v - 2) for px_v, py_v in u_pts_s], 2)
                        pygame.draw.circle(w, (155, 20, 36), (ufx_s, ufy_s), 11)
                        pygame.draw.circle(w, (16, 12, 22), (ufx_s, ufy_s), 8)
                    arms_list_s = rain_state.get("arms", [])
                    if arms_list_s:
                        shared_alpha_s = pygame.Surface(w.get_size(), pygame.SRCALPHA)
                        for arm_d in arms_list_s:
                            a_k = float(arm_d.get("alpha", 1.0))
                            if a_k <= 0.02:
                                continue
                            pts_r = [(int(px_w - cam), int(py_w)) for px_w, py_w in arm_d["pts"]]
                            fx_r, fy_r = int(arm_d["fist"][0] - cam), int(arm_d["fist"][1])
                            if len(pts_r) >= 2:
                                pygame.draw.lines(shared_alpha_s, (145, 22, 38, int(235 * a_k)), False, pts_r, 13)
                                pygame.draw.lines(shared_alpha_s, (18, 12, 22, int(245 * a_k)), False, pts_r, 8)
                                pygame.draw.lines(shared_alpha_s, (225, 28, 56, int(220 * a_k)), False, [(px_v, py_v - 2) for px_v, py_v in pts_r], 2)
                            pygame.draw.circle(shared_alpha_s, (155, 20, 36, int(245 * a_k)), (fx_r, fy_r), 12)
                            pygame.draw.circle(shared_alpha_s, (16, 12, 22, int(250 * a_k)), (fx_r, fy_r), 9)
                            if arm_d.get("just_impacted"):
                                pygame.draw.circle(shared_alpha_s, (255, 255, 255, int(235 * a_k)), (fx_r, fy_r), 18)
                        w.blit(shared_alpha_s, (0, 0))
                elif slot_sn == "air_sp_ult":
                    from player import snakeman_air_il_web_arms
                    web_state = snakeman_air_il_web_arms(f_sn, opp_sn)
                    web_surf = pygame.Surface(w.get_size(), pygame.SRCALPHA)
                    for arm_w in web_state.get("arms", []):
                        pts_w_scr = [(int(px_w - cam), int(py_w)) for px_w, py_w in arm_w.get("pts", [])]
                        fx_w, fy_w = int(arm_w["fist"][0] - cam), int(arm_w["fist"][1])
                        if len(pts_w_scr) >= 2:
                            pygame.draw.lines(web_surf, (175, 22, 42, 235), False, pts_w_scr, 11)
                            pygame.draw.lines(web_surf, (16, 12, 22, 245), False, pts_w_scr, 6)
                        pygame.draw.circle(web_surf, (175, 22, 42, 245), (fx_w, fy_w), 11)
                        pygame.draw.circle(web_surf, (16, 12, 22, 250), (fx_w, fy_w), 8)
                    if web_state.get("any_converged", False):
                        tx_s, ty_s = int(web_state["target"][0] - cam), int(web_state["target"][1])
                        pygame.draw.circle(web_surf, (255, 255, 255, 195), (tx_s, ty_s), 36)
                        pygame.draw.circle(web_surf, (255, 255, 255, 110), (tx_s, ty_s), 58)
                    w.blit(web_surf, (0, 0))
                elif slot_sn == "air_sk_ult":
                    from player import snakeman_air_ol_barrage_arms
                    air_ol_list = snakeman_air_ol_barrage_arms(f_sn, opp_sn)
                    for o_arm in air_ol_list:
                        sx_o, sy_o = int(o_arm["start"][0] - cam), int(o_arm["start"][1])
                        fx_o, fy_o = int(o_arm["fist"][0] - cam), int(o_arm["fist"][1])
                        w_o = int(o_arm.get("width", 6))
                        # Rastro preto afilado descendo em altíssima velocidade (estilo chuva de socos pretos)
                        poly_streak = [
                            (sx_o - max(1, w_o // 4), sy_o),
                            (sx_o + max(1, w_o // 4), sy_o),
                            (fx_o + max(2, w_o // 2 + 1), fy_o),
                            (fx_o - max(2, w_o // 2 + 1), fy_o),
                        ]
                        pygame.draw.polygon(w, (10, 8, 14), poly_streak)
                        pygame.draw.line(w, (45, 16, 26), (sx_o, sy_o), (fx_o, fy_o), 1)
                        pygame.draw.circle(w, (110, 18, 34), (fx_o, fy_o), w_o + 2)
                        pygame.draw.circle(w, (10, 8, 14), (fx_o, fy_o), w_o)
                        if o_arm.get("impact"):
                            pygame.draw.circle(w, (245, 245, 250), (fx_o, fy_o), w_o + 5, 2)
                elif slot_sn in ("sk", "f_sk"):
                    from player import snakeman_o_barrage_arms
                    barrage_list = snakeman_o_barrage_arms(f_sn, opp_sn)
                    for b_arm in barrage_list:
                        sx_b, sy_b = int(b_arm["start"][0] - cam), int(b_arm["start"][1])
                        fx_b, fy_b = int(b_arm["fist"][0] - cam), int(b_arm["fist"][1])
                        pygame.draw.line(w, (150, 22, 40), (sx_b, sy_b), (fx_b, fy_b), 9)
                        pygame.draw.line(w, (18, 12, 22), (sx_b, sy_b), (fx_b, fy_b), 5)
                        pygame.draw.line(w, (235, 34, 62), (sx_b, sy_b - 2), (fx_b, fy_b - 2), 2)
                        pygame.draw.circle(w, (165, 22, 40), (fx_b, fy_b), 10)
                        pygame.draw.circle(w, (16, 12, 22), (fx_b, fy_b), 7)
                elif slot_sn in ("lp", "f_lp", "cr_lp", "air_lp"):
                    from player import snakeman_j_punch_arm_state
                    j_pts, (jfx, jfy), j_prog = snakeman_j_punch_arm_state(f_sn, opp_sn)
                    j_scr = [(int(px_w - cam), int(py_w)) for px_w, py_w in j_pts]
                    ex_j, ey_j = int(jfx - cam), int(jfy)
                    if len(j_scr) >= 2 and j_prog > 0.02:
                        pygame.draw.lines(w, (24, 14, 30), False, j_scr, 13)
                        pygame.draw.lines(w, (16, 12, 22), False, j_scr, 8)
                        pygame.draw.lines(w, (225, 28, 56), False, [(px_v, py_v - 2) for px_v, py_v in j_scr], 2)
                    fist_r_j = 11
                    pygame.draw.circle(w, (235, 28, 56), (ex_j, ey_j), fist_r_j + 2)
                    pygame.draw.circle(w, (16, 12, 22), (ex_j, ey_j), fist_r_j)
                    pygame.draw.circle(w, (225, 28, 56), (ex_j - fist_r_j // 4, ey_j - fist_r_j // 4), max(2, fist_r_j // 2))
                elif slot_sn == "f_ult":
                    from player import snakeman_ld_zigzag_arm_state
                    pts_ld, (fx_ld, fy_ld), going_out_ld, prog_ld, dash_ld = snakeman_ld_zigzag_arm_state(f_sn, opp_sn)
                    pts_scr = [(int(px_w - cam), int(py_w)) for px_w, py_w in pts_ld]
                    ex_sn, ey_sn = int(fx_ld - cam), int(fy_ld)
                    if len(pts_scr) >= 2:
                        pygame.draw.lines(w, (24, 14, 30), False, pts_scr, 16)
                        pygame.draw.lines(w, (16, 12, 22), False, pts_scr, 11)
                        pygame.draw.lines(w, (225, 28, 56), False, [(px_v, py_v - 2) for px_v, py_v in pts_scr], 2)
                        for jx, jy in pts_scr[1:-1]:
                            pygame.draw.circle(w, (16, 12, 22), (jx, jy), 6)
                            pygame.draw.circle(w, (225, 28, 56), (jx, jy), 3)
                    fist_rad = 16 if dash_ld else 14
                    pygame.draw.circle(w, (235, 28, 56), (ex_sn, ey_sn), fist_rad + 3)
                    pygame.draw.circle(w, (16, 12, 22), (ex_sn, ey_sn), fist_rad)
                    pygame.draw.circle(w, (225, 28, 56), (ex_sn - fist_rad // 4, ey_sn - fist_rad // 4), max(3, fist_rad // 2))
                    if (going_out_ld and prog_ld >= 0.88) or (not going_out_ld and prog_ld >= 0.68):
                        exp_surf = pygame.Surface(w.get_size(), pygame.SRCALPHA)
                        pygame.draw.circle(exp_surf, (255, 255, 255, 235), (ex_sn, ey_sn), 96)
                        pygame.draw.circle(exp_surf, (255, 255, 255, 165), (ex_sn, ey_sn), 148)
                        pygame.draw.circle(exp_surf, (255, 255, 255, 95), (ex_sn, ey_sn), 195)
                        w.blit(exp_surf, (0, 0))
                elif slot_sn in ("ult", "air_ult"):
                    from player import snakeman_l_arm_state
                    pts_a, (fx_a, fy_a), going_out_l, prog_l, pts_b, (fx_b, fy_b) = snakeman_l_arm_state(f_sn, opp_sn)
                    for arm_pts_w, (arm_fx, arm_fy) in ((pts_a, (fx_a, fy_a)), (pts_b, (fx_b, fy_b))):
                        pts_scr = [(int(px_w - cam), int(py_w)) for px_w, py_w in arm_pts_w]
                        ex_sn, ey_sn = int(arm_fx - cam), int(arm_fy)
                        if len(pts_scr) >= 2:
                            pygame.draw.lines(w, (24, 14, 30), False, pts_scr, 14)
                            pygame.draw.lines(w, (16, 12, 22), False, pts_scr, 9)
                            pygame.draw.lines(w, (225, 28, 56), False, [(px_v, py_v - 2) for px_v, py_v in pts_scr], 2)
                            for jx, jy in pts_scr[1:-1]:
                                pygame.draw.circle(w, (16, 12, 22), (jx, jy), 5)
                                pygame.draw.circle(w, (225, 28, 56), (jx, jy), 2)
                        fist_rad = 14
                        pygame.draw.circle(w, (235, 28, 56), (ex_sn, ey_sn), fist_rad + 3)
                        pygame.draw.circle(w, (16, 12, 22), (ex_sn, ey_sn), fist_rad)
                        pygame.draw.circle(w, (225, 28, 56), (ex_sn - fist_rad // 4, ey_sn - fist_rad // 4), max(3, fist_rad // 2))
                    if (going_out_l and prog_l >= 0.90) or (not going_out_l and prog_l >= 0.72):
                        tx_s, ty_s = int(fx_a - cam), int(fy_a)
                        exp_surf = pygame.Surface(w.get_size(), pygame.SRCALPHA)
                        pygame.draw.circle(exp_surf, (255, 255, 255, 215), (tx_s, ty_s), 64)
                        pygame.draw.circle(exp_surf, (255, 255, 255, 130), (tx_s, ty_s), 98)
                        pygame.draw.circle(exp_surf, (255, 255, 255, 70), (tx_s, ty_s), 124)
                        w.blit(exp_surf, (0, 0))
                elif slot_sn not in ("lk", "f_lk", "cr_lk", "air_lk", "air_sk_ult"):
                    from player import snakeman_defined_path_arm_state
                    pts_w, (fwx, fwy), _, _ = snakeman_defined_path_arm_state(f_sn, opp_sn)
                    pts_scr = [(int(px_w - cam), int(py_w)) for px_w, py_w in pts_w]
                    ex_sn, ey_sn = int(fwx - cam), int(fwy)
                    if len(pts_scr) >= 2:
                        pygame.draw.lines(w, (24, 14, 30), False, pts_scr, 14)
                        pygame.draw.lines(w, (16, 12, 22), False, pts_scr, 9)
                        pygame.draw.lines(w, (225, 28, 56), False, [(px_v, py_v - 2) for px_v, py_v in pts_scr], 2)
                        for jx, jy in pts_scr[1:-1]:
                            pygame.draw.circle(w, (16, 12, 22), (jx, jy), 5)
                            pygame.draw.circle(w, (225, 28, 56), (jx, jy), 2)
                    fist_rad = 12
                    pygame.draw.circle(w, (235, 28, 56), (ex_sn, ey_sn), fist_rad + 2)
                    pygame.draw.circle(w, (16, 12, 22), (ex_sn, ey_sn), fist_rad)
                    pygame.draw.circle(w, (225, 28, 56), (ex_sn - fist_rad // 4, ey_sn - fist_rad // 4), max(2, fist_rad // 2))
        self.fx.draw_front(w, cam)
        cinema_foreground(w,m,cam)
        self.art.impacts(w,m,cam)
        for f_cr in m.fighters:
            if getattr(f_cr, "tsukuyomi_timer", 0) > 0:
                self.fx.draw_tsukuyomi_crucifixion(w, f_cr.x, GROUND_Y - f_cr.alt, cam, self.t)
        if user["show_hitboxes"]:
            self._debug(w, cam)
        surf.fill((0, 0, 0))
        ox, oy = self.fx.shake_offset()
        surf.blit(w, (ox, oy))
        self.fx.draw_overlay(surf)
        names = (
            (m.fighter_names[0] + (" [CPU]" if self.mode == "cpu_vs_cpu" else "")).upper(),
            (m.fighter_names[1] + (" [CPU]" if self.mode in ("cpu", "cpu_vs_cpu", "teams_cpu") else "")).upper(),
        )
        self.hud.draw(surf, m, names)
        self.art.overlay(surf,m)

        for idx_f, f_obj in enumerate(() if self.teams else m.fighters):
            if getattr(f_obj.data, "id", "") == "goku_blue":
                kk_on = getattr(f_obj, "kaioken_blue_active", False)
                tag_kb = "SSJ BLUE KAIOKEN: ATIVO!" if kk_on else "SSJ BLUE KAIOKEN [O+L]"
                col_kb = (255, 75, 115) if kk_on else (95, 205, 255)
                if idx_f == 0:
                    ui.text(surf, tag_kb, (16, 92), 14, col_kb, align="left")
                else:
                    ui.text(surf, tag_kb, (INTERNAL_W - 16, 92), 14, col_kb, align="right")
        for idx_f, f_obj in enumerate(() if self.teams else m.fighters):
            if getattr(f_obj.data, "id", "") == "broly":
                fg_v = int(round(float(getattr(f_obj, "broly_fury_gauge", 0.0))))
                is_max_f = fg_v >= 100 or getattr(f_obj, "broly_fury_active", False)
                tag_br = "FÚRIA SAIYAJIN: MAX! (+35% DANO)" if is_max_f else f"FÚRIA SAIYAJIN: {fg_v}%"
                col_br = (115, 255, 95) if is_max_f else (155, 235, 115)
                if idx_f == 0:
                    ui.text(surf, tag_br, (16, 92), 14, col_br, align="left")
                else:
                    ui.text(surf, tag_br, (INTERNAL_W - 16, 92), 14, col_br, align="right")
        for idx_f, f_obj in enumerate(() if self.teams else m.fighters):
            if getattr(f_obj.data, "id", "") == "sukuna":
                dom_t = getattr(f_obj, "sukuna_dominant_timer", 0)
                dom_g = int(round(float(getattr(f_obj, "sukuna_domain_gauge", 0.0))))
                if dom_t > 0:
                    tag_sk = "SUKUNA DOMINANTE! (CORTES +35% / BF +65%)"
                    col_sk = (255, 65, 95)
                else:
                    tag_sk = f"DOMÍNIO DO SUKUNA: {dom_g}%"
                    col_sk = (225, 115, 135)
                if idx_f == 0:
                    ui.text(surf, tag_sk, (16, 92), 14, col_sk, align="left")
                else:
                    ui.text(surf, tag_sk, (INTERNAL_W - 16, 92), 14, col_sk, align="right")
        for idx_f, f_obj in enumerate(() if self.teams else m.fighters):
            if getattr(f_obj.data, "id", "") == "mui_goku":
                perf = getattr(f_obj, "mui_perfect_timer", 0) > 0
                cnt_r = getattr(f_obj, "mui_counter_ready", False)
                tag_mui = "INSTINTO PERFEITO!" if perf else ("CONTRA-ATAQUE PRONTO!" if cnt_r else "AUTONOMOUS ULTRA INSTINCT")
                col_mui = (235, 250, 255) if perf else ((125, 225, 255) if cnt_r else (185, 215, 245))
                if idx_f == 0:
                    ui.text(surf, tag_mui, (16, 92), 14, col_mui, align="left")
                else:
                    ui.text(surf, tag_mui, (INTERNAL_W - 16, 92), 14, col_mui, align="right")
        for idx_f, f_obj in enumerate(() if self.teams else m.fighters):
            if getattr(f_obj.data, "id", "") == "deku":
                tag_m = "FULL COWL 100%" if f_obj.data.rig.get("deku_form") else "ONE FOR ALL"
                col_m = (95, 225, 255) if f_obj.data.rig.get("deku_form") else (85, 235, 135)
                if idx_f == 0:
                    ui.text(surf, tag_m, (16, 92), 14, col_m, align="left")
                else:
                    ui.text(surf, tag_m, (INTERNAL_W - 16, 92), 14, col_m, align="right")
        self.fx.apply_time_stop_filter(surf, cam)
        self.fx.apply_tsukuyomi_filter(surf)
        if self.paused:
            veil = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
            veil.fill((0, 0, 0, 150))
            surf.blit(veil, (0, 0))
            ui.text(surf, "PAUSA", (INTERNAL_W // 2, 40), 48, (255, 214, 80), align="center")
            self.menu.draw(surf, INTERNAL_W // 2, 100, 24, 30, self.t)

    def _debug(self, w, cam):
        for f in self.match.fighters:
            for hb in f.hurtboxes():
                pygame.draw.rect(w, (60, 140, 255), (int(hb.x - cam), int(hb.y), int(hb.w), int(hb.h)), 1)
            pb = f.pushbox()
            pygame.draw.rect(w, (60, 220, 90), (int(pb.x - cam), int(pb.y), int(pb.w), int(pb.h)), 1)
            box = f.active_hitbox()
            if box:
                pygame.draw.rect(w, (255, 60, 60), (int(box.x - cam), int(box.y), int(box.w), int(box.h)), 2)
        for p in self.match.projectiles:
            b = p.box()
            pygame.draw.rect(w, (255, 230, 60), (int(b.x - cam), int(b.y), int(b.w), int(b.h)), 1)
        ui.text(w, "%s / %s" % (self.match.fighters[0].state, self.match.fighters[1].state), (8, 70), 14, (255, 255, 255))


class ResultScene(Scene):
    def __init__(self, game, match, ids, stage_id, cpu_difficulty="normal"):
        super().__init__(game)
        self.ids, self.stage_id = ids, stage_id
        self.mode, self.cpu_difficulty = match.mode, cpu_difficulty
        self.teams = getattr(match,"teams",None)
        self.winner = match.winner
        self.wins = list(match.wins)
        self.stats = [dict(f.stats) for f in match.main_fighters]
        self.datas = [f.data for f in match.main_fighters]
        if self.teams:
            groups=[match.members_of(i) for i in (0,1)]
            self.stats=[{k:(max(f.stats[k] for f in g) if k=='max_combo' else sum(f.stats[k] for f in g)) for k in g[0].stats} for g in groups]
            self.datas=[next((f.data for f in g if f.health>0),g[0].data) for g in groups]
        self.clips = [game.sprites.clips(d) for d in self.datas]
        self.stage = match.stage
        self.menu = MenuList([
            dict(label="Revanche", action=self._rematch),
            dict(label="Seleção de personagens", action=lambda: game.set_scene(selection_scene(game, self.mode, self.cpu_difficulty))),
            dict(label="Menu principal", action=lambda: game.set_scene(MainMenuScene(game))),
        ])

    def _rematch(self):
        self.game.set_scene(FightScene(self.game, self.ids[0], self.ids[1], self.stage_id, self.mode, self.cpu_difficulty, teams=self.teams))

    def handle_event(self, ev):
        a = menu_action(ev)
        if a:
            if a[1] == "back":
                self.game.set_scene(MainMenuScene(self.game))
            else:
                self.menu.handle(a[1])

    def draw(self, surf):
        self.stage.draw(surf, (self.stage.width - INTERNAL_W) / 2, self.t)
        veil = pygame.Surface((INTERNAL_W, INTERNAL_H), pygame.SRCALPHA)
        veil.fill((8, 8, 24, 170))
        surf.blit(veil, (0, 0))
        cx = INTERNAL_W // 2
        if self.winner is None:
            ui.text(surf, "EMPATE", (cx, 14), 64, (255, 214, 80), align="center")
            sides = (0, 1)
        else:
            d = self.datas[self.winner]
            ui.text(surf, "VITÓRIA!", (cx, 10), 64, (255, 214, 80), align="center")
            ui.text(surf, ("EQUIPE %d" % (self.winner+1)) if self.teams else "%s  (P%d)" % (d.name.upper(), self.winner + 1), (cx, 66), 30, d.accent, align="center")
            sides = (self.winner,)
        for s in sides:
            clip = self.clips[s]["win" if self.winner is not None else "idle"]
            fr = clip.get(int(self.t * 60), 0, False)
            big = pygame.transform.scale(fr, (fr.get_width() * 2, fr.get_height() * 2))
            x = cx if self.winner is not None else (150 if s == 0 else INTERNAL_W - 150)
            surf.blit(big, (x - big.get_width() // 2, 262 - big.get_height()))
        labels = [("Rounds", "%d", None), ("Golpes", "%d", "hits"), ("Dano", "%d", "damage"),
                  ("Combo máx.", "%d", "max_combo"), ("Bloqueios", "%d", "blocked")]
        ui.panel(surf, (cx - 120, 94, 240, 108), fill=(14, 14, 34))
        for i, (lab, fmt, key) in enumerate(labels):
            y = 100 + i * 20
            v0 = self.wins[0] if key is None else self.stats[0][key]
            v1 = self.wins[1] if key is None else self.stats[1][key]
            ui.text(surf, fmt % v0, (cx - 100, y), 18, (255, 120, 110))
            ui.text(surf, lab, (cx, y), 16, (255, 255, 255), align="center")
            ui.text(surf, fmt % v1, (cx + 100, y), 18, (120, 170, 255), align="right")
        self.menu.draw(surf, cx, 276, 22, 24, self.t)

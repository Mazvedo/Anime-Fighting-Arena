from player import ultimate_active
"""Partida: rounds, tempo, câmera, empurrão entre lutadores e projéteis.
Puro (sem pygame): recebe Controls por tick e emite eventos para os efeitos."""
import settings
from settings import (INTERNAL_W, INTRO_FRAMES, KO_SLOWMO_FRAMES, ROUND_END_FRAMES,
                      MATCH_END_FRAMES, ENERGY_REGEN, MAX_ENERGY, CAM_MARGIN, WALL_MARGIN)
from geometry import clamp
from inputs import NEUTRAL
from attacks import Projectile
from player import (Fighter, S_GROUND, S_KO, S_HIT, S_AIRHIT, S_THROWN, S_ATTACK, S_JUMP)
import combat
from settings import GROUND_Y


class Match:
    def __init__(self, data1, data2, stage, mode="versus", round_time=99, rounds_to_win=2):
        self.stage = stage
        self.mode = mode
        self.training = mode == "training"
        self.round_time = round_time
        self.infinite_time = round_time == 0
        self.fighter_names = (data1.name, data2.name)
        self.rounds_to_win = rounds_to_win
        self.fighters = (Fighter(data1, 0), Fighter(data2, 1))
        self.projectiles = []
        self.subaru_assists = []
        self.events = []
        self.wins = [0, 0]
        self.round_no = 0
        self.tick = 0
        self.camera_x = 0.0
        self.combo_display = [None, None]     # (hits, dano, timer) por atacante
        self.winner = None                     # lado vencedor da partida (None = empate)
        self.over = False
        self.round_result = None               # ("ko"|"time", lado vencedor ou None)
        self.training_cfg = {"hp": "refill", "energy": "infinite", "dummy": "stand"}
        self._refill_t = 0
        self.start_round()

    # ---------------------------------------------------------------- rounds
    def start_round(self):
        self._clear_edo()
        cx = self.stage.width / 2.0
        for i, f in enumerate(self.fighters):
            if getattr(f, 'vl_active', False):
                f.deactivate_vasto_lorde()
            f.vl_revive_checked = False
            f.subaru_revive_checked = False
            f.subaru_revive_flash = 0
            f.reset_round(cx + (-90 if i == 0 else 90), 1 if i == 0 else -1)
        self.projectiles = []
        self.subaru_assists = []
        self.events.append({"type": "sukuna_domain_end"})
        self.camera_x = clamp(cx - INTERNAL_W / 2.0, 0, self.stage.width - INTERNAL_W)
        self.phase, self.phase_t = "intro", 0
        self.time_left = self.round_time * 60
        self.round_no += 1
        self.round_result = None
        self.combo_display = [None, None]
        if self.training:
            self.phase = "intro"

    def _begin_fight(self):
        self.phase, self.phase_t = "fight", 0
        for f in self.fighters:
            f.state, f.state_t = S_GROUND, 0

    def _end_round(self, kind):
        from eren_rumbling import stop
        stop(self)
        f0, f1 = self.fighters[:2]
        if kind == "ko":
            d0, d1 = f0.health <= 0, f1.health <= 0
            winner = None if d0 == d1 else (1 if d0 else 0)
        else:
            p0, p1 = f0.health / f0.data.max_health, f1.health / f1.data.max_health
            winner = None if abs(p0 - p1) < 1e-9 else (0 if p0 > p1 else 1)
        self._retire_all_edo()
        self.round_result = (kind, winner)
        if winner is None:
            self.wins[0] += 1
            self.wins[1] += 1
        else:
            self.wins[winner] += 1
        self.phase, self.phase_t = "ko", 0
        self.events.append({"type": "ko" if kind == "ko" else "timeup"})
        if kind == "time":
            for f in self.fighters:
                if f.state not in (S_KO,):
                    f.vx = 0.0

    def _after_ko(self):
        kind, winner = self.round_result
        for i, f in enumerate(self.main_fighters):
            if winner == i or (winner is None and f.health > 0):
                f.set_win()
        self.phase, self.phase_t = "round_end", 0

    def _finish_round(self):
        t = self.rounds_to_win
        if max(self.wins) >= t:
            self.over = True
            self.winner = None if self.wins[0] == self.wins[1] else (0 if self.wins[0] > self.wins[1] else 1)
            self.phase, self.phase_t = "match_end", 0
        else:
            self.start_round()

    # ---------------------------------------------------------------- helpers
    def limits(self):
        stage_lo, stage_hi = getattr(self.stage, "fighter_bounds", (WALL_MARGIN, self.stage.width - WALL_MARGIN))
        lo = max(stage_lo, self.camera_x + CAM_MARGIN)
        hi = min(stage_hi, self.camera_x + INTERNAL_W - CAM_MARGIN)
        return lo, hi

    @property
    def main_fighters(self):
        return tuple(f for f in self.fighters if not getattr(f, 'edo_owner', None))

    def team_of(self, f):
        owner = getattr(f, 'edo_owner', None)
        return self.team_of(owner) if owner is not None else f.side

    def allied(self, a, b):
        return self.team_of(a) == self.team_of(b)

    def opponents(self, fighter):
        enemies = [f for f in self.fighters if not self.allied(f, fighter)]
        return [f for f in enemies if f.health > 0] or [f for f in enemies if not getattr(f, 'edo_owner', None)]

    def opponent(self, fighter, box=None):
        enemies = self.opponents(fighter)
        grabbed = getattr(fighter, 'grabbing', None) or getattr(fighter, 'grabbed_by', None)
        if grabbed in enemies: return grabbed
        if box is not None:
            overlaps = [f for f in enemies if not f.invulnerable and any(box.overlaps(h) for h in f.hurtboxes())]
            if overlaps: enemies = overlaps
        return min(enemies, key=lambda f: abs(f.x-fighter.x)+abs(f.alt-fighter.alt)*.5)

    def projectile_target(self, projectile):
        enemies = self.opponents(projectile.owner)
        if len(enemies)==1: return enemies[0]
        box = projectile.box()
        overlaps = [f for f in enemies if not f.invulnerable and any(box.overlaps(h) for h in f.hurtboxes())]
        return min(overlaps or enemies, key=lambda f: abs(f.x-projectile.x)+abs(f.alt-projectile.owner.alt)*.3)

    def _clear_edo(self):
        self.fighters = self.main_fighters
        self._edo_ai = {}
        for key in ("_pending_clone_hits","_active_clone_boxes","_megumi_toads"):
            if hasattr(self,key): setattr(self,key,[])
        self.combo_display = [None]*len(self.fighters)

    def _spawn_edo(self, owner):
        from characters import load_character
        from ai import BattleAI
        if self.phase != 'fight' or owner.health <= 0: return
        present = {f.data.id for f in self.fighters if getattr(f,'edo_owner',None) is owner and f.health > 0}
        lo,hi = self.limits()
        for j,cid in enumerate(('hashirama','tobirama')):
            if cid in present: continue
            data = load_character(cid)
            data.max_health = 1
            f = Fighter(data,len(self.fighters))
            f.edo_owner = owner
            f.reset_round(clamp(owner.x-owner.facing*(44+j*40),lo,hi),owner.facing)
            f.state = S_GROUND
            f.energy = settings.KI_PER_BAR*2
            self.fighters += (f,)
            self.combo_display.append(None)
            self._edo_ai[f] = BattleAI(getattr(self,'edo_difficulty','normal'),seed=701+self.tick+f.side*131)
            self.events.append({'type':'clone_smoke','x':f.x,'y':GROUND_Y-40})

    def _retire_edo(self, f):
        if getattr(f,'edo_gone',False): return
        f.edo_gone = True
        f.dead = True
        f.health = 0
        f.state = S_KO
        f.move = None
        f.ki_charging = False
        f.trail = 0
        f.vx = f.vy = f.push = 0
        if f.grabbing is not None:
            target = f.grabbing
            target.grabbed_by = None
            if target.state == S_THROWN: target.state = S_GROUND
            f.grabbing = None
        if f.grabbed_by is not None:
            f.grabbed_by.grabbing = None
            f.grabbed_by = None
        self._edo_ai.pop(f,None)
        self.events.append({'type':'clone_smoke','x':f.x,'y':GROUND_Y-f.alt-40})
        self.projectiles = [p for p in self.projectiles if p.owner is not f]

    def _cleanup_edo(self):
        for f in self.fighters:
            owner = getattr(f,'edo_owner',None)
            if owner is not None and (f.health<=0 or owner.health<=0): self._retire_edo(f)

    def _retire_all_edo(self):
        for f in self.fighters:
            if getattr(f,'edo_owner',None) is not None: self._retire_edo(f)

    def spawn_projectile(self, owner, data):
        if data.name.startswith("subaru:"):
            from subaru_assists import summon
            summon(self,owner,data)
            return
        if owner.data.id == "orochimaru" and data.name.startswith("orochimaru:edo:"):
            self._spawn_edo(owner)
            return
        fx, h = data.spawn
        x = owner.x + owner.facing * fx
        y = GROUND_Y - owner.alt - h
        if data.name.startswith("sukuna_itadori:") and data.speed==0:
            target=self.opponent(owner)
            kind=data.name.split(':')[1]
            limit=600 if kind in ('storm','shrine','flame') else 300 if kind=='beam' else 210
            x=owner.x+owner.facing*min(limit,max(25,(target.x-owner.x)*owner.facing))
            y=GROUND_Y-target.alt-(65 if kind=='flame' else 44)
        if data.name.startswith('deku_new:finale:1:'):
            # Punches fall diagonally from the airborne fighter to the arena floor.
            # Preserve the original horizontal reach; the attack is not a global hit.
            y = GROUND_Y - h
        if data.name.startswith("eren_video:founder:"):
            target = self.opponent(owner)
            x = owner.x + owner.facing * min(420, max(50, (target.x-owner.x)*owner.facing))
            y = GROUND_Y - target.alt - 44
        if data.name.startswith(('nezuko:pillar','nezuko:flare')):
            target=self.opponent(owner)
            x=owner.x+owner.facing*min(310,max(36,(target.x-owner.x)*owner.facing))
            y=GROUND_Y-target.alt-data.size[1]*.44
        if data.name.startswith("duo:") and (data.name.split(":",2)[1] in ("pillar","sun","rain","burst","vortex","final") or (data.speed==0 and data.size[0]>=200 and data.name.split(":",2)[1] in ("blade","arrow","laser","electric","dash","impact","tails","shield","sonic","cards","rush"))):
            target = self.opponent(owner)
            x, y = target.x, GROUND_Y - target.alt - 44
        if data.name.startswith("obito:") and data.name.split(":",2)[1] in ("wood","woodfire","airfire","lightning","statue","kamui"):
            target=self.opponent(owner)
            x,y=target.x,GROUND_Y-target.alt-44
        if data.name.startswith(("tybw:","g5:")):
            target=self.opponent(owner)
            x,y=target.x,GROUND_Y-target.alt-44
        if data.name.startswith(("kakashi:dogs:","kakashi:water:","kakashi:pillar:","kakashi:arc:","kakashi:kamui:")):
            target=self.opponent(owner)
            x,y=target.x,GROUND_Y-target.alt-44
        if data.name.startswith("gaara:"):
            target=self.opponent(owner)
            x,y=target.x,GROUND_Y-target.alt-44
        if data.name.startswith(("jiraiya:rasengan:","jiraiya:giant:","jiraiya:toad:","jiraiya:smalltoad:","jiraiya:stomach:")):
            target = self.opponent(owner)
            # Rasengan needs close range; summons can appear further forward.
            limit = 120 if data.name.startswith("jiraiya:rasengan:") else 260
            x = owner.x + owner.facing * min(limit, max(25, (target.x-owner.x)*owner.facing))
            y = GROUND_Y - target.alt - 44
        if data.name.startswith(("hashirama:","dio:roller:")) or (data.name.startswith(("tobirama:","hiruzen:")) and data.speed==0):
            target = self.opponent(owner)
            x, y = target.x, GROUND_Y - target.alt - 44
        if data.name.startswith(("itachi_video:","hidan:","kakuzu:","kisame:","sasori:","konan:","orochimaru:","shisui:","ninja_video:","ichigo_video:","ichigo_tybw_video:","byakuya_video:","grimmjow_video:","yoruichi_video:","urahara_video:","orihime_video:","yhwach_video:","renji_video:")) and data.speed==0:
            target=self.opponent(owner)
            x=owner.x+owner.facing*min(520,max(25,(target.x-owner.x)*owner.facing))
            y=GROUND_Y-target.alt-44
        if data.name.startswith(("urahara_video:shield:","orihime_video:shield:","orihime_video:reflect:")):
            x,y=owner.x+owner.facing*55,GROUND_Y-owner.alt-50
        if data.name.startswith("shisui:cinema:"):
            target=self.opponent(owner)
            x,y=target.x,GROUND_Y-target.alt-44
        if data.name.startswith("deidara:") and data.name != "deidara:bird":
            target=self.opponent(owner)
            reach=100 if data.name.endswith(":burst") else 320 if data.name.endswith(":spiders") else 520
            x=owner.x+owner.facing*min(reach,max(24,(target.x-owner.x)*owner.facing))
            y=GROUND_Y-target.alt-40
        if data.name.startswith('banlight:light_yagami:car:'):
            from dataclasses import replace
            x = 0.0 if owner.facing > 0 else float(self.stage.width)
            y = GROUND_Y - data.size[1] / 2
            data = replace(data, lifetime=round((self.stage.width+180)*60/(data.speed*1.30))+10)
        elif data.name.startswith(('banlight:light_yagami:misa:', 'banlight:light_yagami:rem:', 'banlight:light_yagami:police:')):
            target = self.opponent(owner)
            x = owner.x + owner.facing*min(330,max(35,(target.x-owner.x)*owner.facing))
            y = GROUND_Y-48
        if data.name.startswith("sixpaths:") and data.speed==0:
            target=self.opponent(owner)
            x=owner.x+owner.facing*min(420,max(28,(target.x-owner.x)*owner.facing))
            y=GROUND_Y-target.alt-44
        if data.name.startswith('tesla:'):
            target=self.opponent(owner)
            reach=450 if 'ult' in data.name else 200
            x=owner.x+owner.facing*min(reach,max(24,(target.x-owner.x)*owner.facing))
            y=GROUND_Y-target.alt-48
        if data.name.startswith('kizaru:') and data.speed == 0:
            kind=data.name.split(':')[1]
            if kind in ('burst','pillar','rain'):
                target=self.opponent(owner)
                x=owner.x+owner.facing*min(460 if 'ult' in data.name else 220,max(24,(target.x-owner.x)*owner.facing))
                y=GROUND_Y-target.alt-data.size[1]*.43
        if data.name.startswith('jogo:') and data.speed == 0:
            target = self.opponent(owner)
            reach = 480 if 'ult' in data.name else 260
            x = owner.x + owner.facing * min(reach, max(24, (target.x-owner.x)*owner.facing))
            y = GROUND_Y - data.size[1]*.43
        proj_obj = Projectile(owner, data, x, y, owner.facing)
        if data.name.startswith(('itachi_video:','hidan:','kakuzu:','kisame:','sasori:','konan:','orochimaru:','shisui:','ninja_video:','ichigo_video:','ichigo_tybw_video:','byakuya_video:','grimmjow_video:','yoruichi_video:','urahara_video:','orihime_video:','yhwach_video:','renji_video:')) and data.speed>0 and owner.alt>0:
            import math
            target=self.opponent(owner)
            proj_obj.x=owner.x+owner.facing*min(22,abs(target.x-owner.x)*.5)
            proj_obj.y=GROUND_Y-owner.alt-44
            dx=target.x-proj_obj.x;dy=GROUND_Y-target.alt-38-proj_obj.y
            length=max(1.,math.hypot(dx,dy));proj_obj.vx=data.speed*dx/length;proj_obj.vy=data.speed*dy/length
        if data.name.startswith('gojo:') and owner.move:
            proj_obj.gojo_slot=owner.move.slot
        if data.name.startswith('gojo:') and not data.gojo_domain and owner.move and owner.move.slot.startswith('air_'):
            # Aim the fictional aerial projectile toward the target's current screen position.
            import math
            target = self.opponent(owner)
            proj_obj.x = owner.x + owner.facing*12
            proj_obj.y = GROUND_Y-owner.alt-42
            dx,dy = target.x-proj_obj.x, GROUND_Y-target.alt-40-proj_obj.y
            length=max(1.,math.hypot(dx,dy));speed=max(360.,data.speed*1.30)
            proj_obj.vx=speed*dx/length;proj_obj.vy=speed*dy/length

        if owner.data.id == "pain":
            proj_obj.pain_slot = getattr(owner.move, "slot", "")
        if getattr(owner.data, "id", "") == "deku":
            proj_obj.deku_smash_mult = float(getattr(owner, "active_smash_mult", 1.0))
            proj_obj.deku_smash_hitkill = bool(getattr(owner, "active_smash_hitkill", False))
            if getattr(data, "deku_smash_wave", False):
                self.events.append({
                    "type": "deku_delaware",
                    "x": x,
                    "y": y,
                    "dir": owner.facing,
                    "charged": proj_obj.deku_smash_mult > 1.05 or proj_obj.deku_smash_hitkill,
                    "hitkill": proj_obj.deku_smash_hitkill,
                })
        self.projectiles.append(proj_obj)
        if getattr(owner.data, "id", "") == "goku_blue" and getattr(owner, "move", None) and owner.move.slot == "sk_ult":
            owner.kaioken_blue_active = not getattr(owner, "kaioken_blue_active", False)
        if getattr(data, "time_stop", False):
            ts_ticks = int(getattr(data, "time_stop_ticks", 300))
            owner.time_stop_max_sec = max(1.0, ts_ticks / 60.0)
            owner.time_stop_timer = max(getattr(owner, "time_stop_timer", 0), ts_ticks)
            owner.time_stop_frozen_opp = False
            for opp in self.fighters:
                if not self.allied(opp, owner):
                    opp.time_stop_max_sec = max(1.0, ts_ticks / 60.0)
                    opp.time_stop_timer = max(getattr(opp, "time_stop_timer", 0), ts_ticks)
                    opp.time_stop_frozen_opp = True
                    opp.vx = 0.0
                    opp.vy = 0.0
                    opp.push = 0.0
                    if not ultimate_active(opp):
                        opp.move = None
                    opp.buffer.clear()
        if getattr(data, "sukuna_domain", False):
            owner.sukuna_domain_bg_timer = max(getattr(owner, "sukuna_domain_bg_timer", 0), 600)
        if getattr(data, "gojo_domain", False):
            for opp in self.fighters:
                if not self.allied(opp, owner):
                    opp.unlimited_void_timer = max(opp.unlimited_void_timer, 360)
                    if not ultimate_active(opp):
                        opp.vx = 0.0
                        opp.vy = 0.0
                        opp.push = 0.0
                        opp.move = None
                        opp.buffer.clear()
                        if opp.state != "ko":
                            opp.state = "hit"
                            opp.stun = max(opp.stun, 8)
        if getattr(data, "tsukuyomi_domain", False):
            for opp in self.fighters:
                if not self.allied(opp, owner):
                    opp.tsukuyomi_timer = max(getattr(opp, "tsukuyomi_timer", 0), 480)
                    opp.tsukuyomi_crucified = True
                    if not ultimate_active(opp):
                        opp.vx = 0.0
                        opp.vy = 0.0
                        opp.push = 0.0
                        opp.move = None
                        opp.buffer.clear()
                        if opp.state != "ko":
                            opp.state = "hit"
                            opp.stun = max(opp.stun, 8)
        self.events.append({"type": "projectile", "x": x, "y": y, "dir": owner.facing,
                            "kind": data.kind, "colors": data.colors, "sfx_name": data.name, "sfx_cid": owner.data.id, "sfx_flags": tuple(k for k in ("time_stop","gojo_domain","tsukuyomi_domain","sukuna_domain","amaterasu_flame","electric_web","kirin_dragon","killua_bolt","killua_storm","todoroki_ice","todoroki_fire_barrage","fire_blast","sukuna_fuga","chibaku_tensei","slash_wave","kageyoshi_blades","shuriken") if getattr(data,k,False)), "chibaku_stone": getattr(data, "chibaku_tensei", False), "kirin": getattr(data, "kirin_dragon", False), "kageyoshi": getattr(data, "kageyoshi_blades", False), "gojo_domain": getattr(data, "gojo_domain", False), "tsukuyomi_domain": getattr(data, "tsukuyomi_domain", False), "time_stop": getattr(data, "time_stop", False), "time_stop_jotaro": owner.data.id == "jotaro", "time_stop_dio": owner.data.id == "dio", "time_stop_ticks": getattr(data,"time_stop_ticks",300), "dio_knives": getattr(data, "dio_knives", False)})

    def release_throw(self, attacker):
        combat.release_throw(self, attacker)

    def tech_throw(self, a, d):
        combat.tech_throw(self, a, d)

    def superfreeze(self, owner):
        for f in self.fighters:
            f.hitstop = max(f.hitstop, 26)
        self.events.append({"type": "super", "side": owner.side,
                            "x": owner.x, "y": GROUND_Y - 40})

    # ------------------------------------------------------------------ step
    def step(self, c1, c2):
        self.tick += 1
        self.phase_t += 1
        ph = self.phase
        f0, f1 = self.fighters[:2]
        if ph == "intro":
            for f, o in ((f0, f1), (f1, f0)):
                f.update(NEUTRAL, o, self)
            self._camera()
            if self.phase_t >= getattr(self, "intro_duration", INTRO_FRAMES):
                self._begin_fight()
        elif ph == "fight":
            self._fight_tick(c1, c2)
        elif ph == "ko":
            if self.phase_t % 3 == 0:          # câmera lenta
                self._fight_tick(NEUTRAL, NEUTRAL, ko=True)
            if self.phase_t >= KO_SLOWMO_FRAMES:
                self._after_ko()
        elif ph == "round_end":
            for f, o in ((f0, f1), (f1, f0)):
                f.update(NEUTRAL, o, self)
            self._camera()
            if self.phase_t >= ROUND_END_FRAMES:
                self._finish_round()
        elif ph == "match_end":
            for f, o in ((f0, f1), (f1, f0)):
                f.update(NEUTRAL, o, self)

    def _fight_tick(self, c1, c2, ko=False):
        if not ko:
            changing = [f for f in self.fighters if f.state in ("hitsugaya_transform","eren_transform","meliodas_transform","escanor_transform","six_transform","kaneki_transform","deku_transform","zeus_transform","pts_transform")]
            if changing:
                from hitsugaya_evolution import advance
                from eren_evolution import advance as eren_advance
                from meliodas_evolution import advance as mel_advance
                from escanor_evolution import advance as esc_advance
                from six_paths_evolution import advance as six_advance
                from deku_evolution import advance as deku_advance
                from kaneki_evolution import advance as kaneki_advance
                from zeus_evolution import advance as zeus_advance
                from luffy_pts_evolution import advance as pts_advance
                for f in changing:
                    (pts_advance if f.state == "pts_transform" else zeus_advance if f.state == "zeus_transform" else deku_advance if f.state == "deku_transform" else kaneki_advance if f.state == "kaneki_transform" else six_advance if f.state == "six_transform" else esc_advance if f.state == "escanor_transform" else mel_advance if f.state == "meliodas_transform" else eren_advance if f.state == "eren_transform" else advance)(f)
                return
        for _f in self.fighters:
            if getattr(_f, "unlimited_void_timer", 0) > 0:
                _f.hitstop = 0
        self._cleanup_edo()
        controls = (c1, c2) + tuple(getattr(self, "extra_controls", ()))
        for i, f in enumerate(self.fighters):
            if getattr(f,'edo_owner',None) is not None:
                if f.health <= 0 or ko: continue
                opp = self.opponent(f)
                ctrl = self._edo_ai[f].controls(f,opp,self)
            else:
                opp = self.opponent(f)
                ctrl = controls[i] if i < len(controls) else NEUTRAL
            f.update(NEUTRAL if ko or f.health<=0 else ctrl, opp, self)
            if not ko and f.state in ("hitsugaya_transform","eren_transform","meliodas_transform","escanor_transform","six_transform","kaneki_transform","deku_transform","zeus_transform","pts_transform"):
                return
        from eren_rumbling import advance as rumbling_advance, restore_anchors
        rumbling_advance(self,ko)
        from subaru_assists import advance as subaru_advance
        subaru_advance(self,ko)
        for idx, p in enumerate(self.projectiles):
            opp = self.projectile_target(p)
            ts_active = bool(getattr(opp, "time_stop_frozen_opp", False) and getattr(opp, "time_stop_timer", 0) > 0)
            p.update(opp, time_stopped=ts_active)
            if getattr(p.data, "majin_rain_spawner", False) and not p.dead and p.age <= 180 and (p.age % 6 == 0):
                from attacks import Projectile, ProjectileData
                w_idx = getattr(p, "rain_wave_idx", 0)
                setattr(p, "rain_wave_idx", w_idx + 1)
                for r_i in range(4):
                    rx_w = self.camera_x + 42.0 + (((w_idx * 4 + r_i) * 127) % max(120, INTERNAL_W - 65))
                    drop_d = ProjectileData(
                        name="Ki Blast da Chuva",
                        damage=max(34, int(round(p.data.damage))),
                        speed=p.facing * 75.0,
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
                    self.projectiles.append(Projectile(p.owner, drop_d, rx_w, 8.0, p.facing))
            if getattr(p.data, "sukuna_domain", False):
                p.x = opp.x
                p.y = GROUND_Y - 120
                if p.dead or p.life <= 0:
                    p.owner.sukuna_domain_bg_timer = 0
                    self.events.append({"type": "sukuna_domain_end"})
                else:
                    p.owner.sukuna_domain_bg_timer = p.life
            if getattr(p.data, "sukuna_fuga", False) and not getattr(p, "fuga_pillar_spawned", False):
                if abs(p.x - opp.x) <= 72.0 and abs(p.y - (GROUND_Y - opp.alt - 42.0)) <= 72.0:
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
                    vp_proj = Projectile(p.owner, v_pillar_data, opp.x, GROUND_Y - 190, p.facing)
                    vp_proj.cur_len = 360.0
                    self.projectiles.append(vp_proj)
            lo, hi = -80, self.stage.width + 80
            if getattr(p.data, "sukuna_fuga", False) and (p.dead or p.life <= 1 or p.x < lo or p.x > hi):
                self.events.append({"type": "hit", "x": p.x, "y": p.y, "dir": p.facing, "strength": "ultimate", "shake": 1.35, "flash": True, "dead": False, "sukuna_fuga_explode": True})
                p.dead = True
            elif not p.is_continuous_beam and (p.x < lo or p.x > hi):
                p.dead = True
        minato_kunai = [p for p in self.projectiles if p.data.name == "minato:kunai"]
        combat.resolve(self)
        from uraraka_gravity import advance as uraraka_advance
        uraraka_advance(self)
        from kira_regen import advance as kira_advance
        kira_advance(self,ko)
        self._cleanup_edo()
        for p in minato_kunai:
            if p.dead:
                self.events.append({"type":"minato_mark", "x":clamp(p.x, WALL_MARGIN, self.stage.width-WALL_MARGIN)})
        self._separate()
        restore_anchors(self)
        if hasattr(self.stage, "fighter_bounds"):
            lo, hi = self.limits()
            for f in self.fighters:
                f.x = clamp(f.x, lo, hi)
        self._camera()
        self._bookkeeping(ko)

    def _separate(self):
        if len(self.fighters)==2:
            self._separate_pair(*self.fighters)
            return
        from itertools import combinations
        alive = [f for f in self.fighters if f.health > 0]
        for a,b in combinations(alive,2): self._separate_pair(a,b)

    def _separate_pair(self, a, b):
        lo, hi = self.limits()
        for _ in range(3):
            for f in (a, b):
                f.x = clamp(f.x, lo, hi)
            # Zenitsu may occupy the opponent's space during the three-frame
            # dash; regular push collision resumes immediately afterwards.
            def passing(f):
                if f.data.id not in ('zenitsu','kaigaku') or f.state!='attack' or not f.move: return False
                from characters.zenitsu import dash_spec
                cfg=dash_spec(f.move.slot)
                if not cfg:return False
                gap=max(4,f.move.rehit or cfg[3]);t=f.move_f-f.move.startup+2
                return 0<=t<cfg[2]*gap and t%gap<=2
            if passing(a) or passing(b):break
            ba, bb = a.pushbox(), b.pushbox()
            if not ba.overlaps(bb):
                break
            ov = min(ba.right, bb.right) - max(ba.left, bb.left)
            d = 1 if a.x < b.x else -1 if a.x > b.x else (1 if a.side == 0 else -1)
            wall_a = (a.x <= lo + 0.01) if d > 0 else (a.x >= hi - 0.01)
            wall_b = (b.x >= hi - 0.01) if d > 0 else (b.x <= lo + 0.01)
            if wall_a and not wall_b:
                ma, mb = 0.0, ov
            elif wall_b and not wall_a:
                ma, mb = ov, 0.0
            elif a.alt > 0 and b.alt == 0:
                ma, mb = ov, 0.0
            elif b.alt > 0 and a.alt == 0:
                ma, mb = 0.0, ov
            else:
                ma = mb = ov / 2.0
            a.x -= d * ma
            b.x += d * mb

    def _camera(self):
        xs = [f.x for f in self.fighters if f.health>0 or not getattr(f,"edo_owner",None)]
        target = clamp((min(xs)+max(xs))/2.0 - INTERNAL_W/2.0,0,self.stage.width-INTERNAL_W)
        self.camera_x += (target - self.camera_x) * 0.18
        self.camera_x = clamp(self.camera_x, 0, self.stage.width - INTERNAL_W)

    def _bookkeeping(self, ko):
        for i, f in enumerate(self.fighters):
            if getattr(f,"edo_owner",None) is not None and f.health<=0: continue
            if f.combo_hits > 0 and f.state not in (S_HIT, S_AIRHIT, S_THROWN):
                if f.combo_hits >= 2 and f.combo_by is not None:
                    self.combo_display[f.combo_by.side] = (f.combo_hits, f.combo_damage, 100)
                f.combo_hits = f.combo_damage = 0
            # Regeneração passiva, sem acumular com carga manual ou ataques.
            if not ko and f.state in (S_GROUND, S_JUMP) and f.hitstop <= 0 and not f.ki_charging:
                f.energy = min(MAX_ENERGY, f.energy + ENERGY_REGEN * settings.SIM_DT)
                nearest = round(f.energy / settings.KI_PER_BAR) * settings.KI_PER_BAR
                if abs(f.energy - nearest) < 1e-7:
                    f.energy = nearest
        for _f_sb in self.fighters:
            if getattr(_f_sb, 'subaru_revive_flash', 0) > 0:
                _f_sb.subaru_revive_flash -= 1
        for i in range(len(self.combo_display)):
            cd = self.combo_display[i]
            if cd:
                self.combo_display[i] = (cd[0], cd[1], cd[2] - 1) if cd[2] > 1 else None
        if ko:
            return
        if self.training:
            self._training_rules()
            return
        if not self.infinite_time:
            self.time_left -= 1
        f0, f1 = self.fighters[:2]
        import random as _rng_vl
        for _f_vl in self.fighters:
            if getattr(getattr(_f_vl, "data", None), "id", "") == "ichigo" and _f_vl.health <= 0:
                if not getattr(_f_vl, "vl_revive_checked", False):
                    _f_vl.vl_revive_checked = True
                    if not getattr(_f_vl, "vl_active", False) and _rng_vl.random() < 0.50:
                        _f_vl.activate_vasto_lorde(self)
        dead = f0.health <= 0 or f1.health <= 0
        if dead and not self._someone_flying():
            self._end_round("ko")
        elif not self.infinite_time and self.time_left <= 0 and not dead:
            self.time_left = 0
            self._end_round("time")

    def _someone_flying(self):
        return False

    def _training_rules(self):
        cfg = self.training_cfg
        for f in self.main_fighters:
            if cfg["energy"] == "infinite":
                f.energy = MAX_ENERGY
            if cfg["hp"] == "infinite":
                f.health = f.data.max_health
        busy = any(f.state in (S_HIT, S_AIRHIT, S_THROWN) for f in self.main_fighters)
        if cfg["hp"] == "refill":
            if busy:
                self._refill_t = 0
            else:
                self._refill_t += 1
                if self._refill_t > 70:
                    for f in self.main_fighters:
                        if f.state != S_KO:
                            f.health = f.data.max_health
        elif cfg["hp"] == "normal":
            if any(f.state == S_KO for f in self.main_fighters):
                self._refill_t += 1
                if self._refill_t > 90:
                    self.reset_training()
        for f in self.main_fighters:
            if f.health <= 0 and cfg["hp"] != "normal":
                f.health = 1

    def reset_training(self):
        self._clear_edo()
        cx = self.stage.width / 2.0
        for i, f in enumerate(self.fighters):
            if getattr(f, 'vl_active', False):
                f.deactivate_vasto_lorde()
            f.vl_revive_checked = False
            f.subaru_revive_checked = False
            f.subaru_revive_flash = 0
            f.reset_round(cx + (-90 if i == 0 else 90), 1 if i == 0 else -1)
            f.state = S_GROUND
        self.projectiles = []
        self.subaru_assists = []
        self._refill_t = 0
        self.phase = "fight"
        self.camera_x = clamp(cx - INTERNAL_W / 2.0, 0, self.stage.width - INTERNAL_W)

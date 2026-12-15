"""Controladores não-humanos: boneco de treino e IA de combate inteligente e tática."""
import random
from inputs import Controls, NEUTRAL
from settings import MAX_ENERGY, GROUND_Y, KI_PER_BAR, WALL_MARGIN, SIM_DT

DUMMY_MODES = ["stand", "crouch", "jump", "block", "crouch_block", "player"]
DUMMY_LABELS = {
    "stand": "Parado",
    "crouch": "Agachado",
    "jump": "Pulando",
    "block": "Bloqueando em pé",
    "crouch_block": "Bloqueando agachado",
    "player": "Controle do P2",
}

CPU_DIFFICULTIES = ["facil", "normal", "dificil"]
CPU_DIFFICULTY_LABELS = {
    "facil": "Fácil",
    "normal": "Normal",
    "dificil": "Difícil",
}

CHAR_AI_PROFILES = {
    "mui_goku": dict(preferred_range=95.0, block_rate=0.92, jump_rate=0.45,
                     zoning_bias=0.50, combo_bias=0.98, ult_bias=0.98, dash_rate=0.82),
    "goku": dict(preferred_range=125.0, block_rate=0.82, jump_rate=0.38,
                 zoning_bias=0.62, combo_bias=0.94, ult_bias=0.95, dash_rate=0.68),
    "vegeta": dict(preferred_range=145.0, block_rate=0.84, jump_rate=0.35,
                   zoning_bias=0.72, combo_bias=0.92, ult_bias=0.95, dash_rate=0.62),
    "naruto": dict(preferred_range=95.0, block_rate=0.80, jump_rate=0.42,
                   zoning_bias=0.48, combo_bias=0.96, ult_bias=0.94, dash_rate=0.72),
    "sasuke_kid": dict(preferred_range=105.0, block_rate=0.88, jump_rate=0.46,
                       zoning_bias=0.56, combo_bias=0.97, ult_bias=0.96, dash_rate=0.82),
    "sasuke_cs2": dict(preferred_range=108.0, block_rate=0.89, jump_rate=0.48,
                       zoning_bias=0.58, combo_bias=0.98, ult_bias=0.97, dash_rate=0.84),
    "sasuke": dict(preferred_range=115.0, block_rate=0.85, jump_rate=0.38,
                   zoning_bias=0.58, combo_bias=0.95, ult_bias=0.94, dash_rate=0.68),
    "obito": dict(preferred_range=128.0, block_rate=0.90, jump_rate=0.34,
                  zoning_bias=0.74, combo_bias=0.94, ult_bias=0.97, dash_rate=0.76),
    "tobi": dict(preferred_range=128.0, block_rate=0.90, jump_rate=0.34,
                  zoning_bias=0.74, combo_bias=0.94, ult_bias=0.97, dash_rate=0.76),
    "luffy_gear5": dict(preferred_range=112.0, block_rate=0.83, jump_rate=0.53,
                        zoning_bias=0.46, combo_bias=0.96, ult_bias=0.95, dash_rate=0.76),
    "luffy": dict(preferred_range=105.0, block_rate=0.78, jump_rate=0.40,
                  zoning_bias=0.42, combo_bias=0.96, ult_bias=0.94, dash_rate=0.70),
    "zoro": dict(preferred_range=88.0, block_rate=0.82, jump_rate=0.36,
                 zoning_bias=0.35, combo_bias=0.96, ult_bias=0.95, dash_rate=0.70),
    "ichigo": dict(preferred_range=98.0, block_rate=0.84, jump_rate=0.38,
                   zoning_bias=0.52, combo_bias=0.95, ult_bias=0.94, dash_rate=0.70),
    "byakuya": dict(preferred_range=135.0, block_rate=0.86, jump_rate=0.34,
                    zoning_bias=0.70, combo_bias=0.92, ult_bias=0.94, dash_rate=0.60),
    "yuji": dict(preferred_range=72.0, block_rate=0.80, jump_rate=0.42,
                 zoning_bias=0.15, combo_bias=0.98, ult_bias=0.96, dash_rate=0.78),
    "megumi": dict(preferred_range=125.0, block_rate=0.86, jump_rate=0.45,
                   zoning_bias=0.68, combo_bias=0.96, ult_bias=0.95, dash_rate=0.76),
    "gojo": dict(preferred_range=120.0, block_rate=0.88, jump_rate=0.42,
                 zoning_bias=0.66, combo_bias=0.96, ult_bias=0.98, dash_rate=0.72),
    "gon": dict(preferred_range=80.0, block_rate=0.82, jump_rate=0.42,
                zoning_bias=0.38, combo_bias=0.96, ult_bias=0.95, dash_rate=0.74),
    "killua": dict(preferred_range=84.0, block_rate=0.85, jump_rate=0.46,
                   zoning_bias=0.42, combo_bias=0.97, ult_bias=0.96, dash_rate=0.80),
}


class TrainingDummy:
    def __init__(self, mode="stand"):
        self.mode = mode
        self.t = 0

    def controls(self, me, opp):
        self.t += 1
        back_left = me.facing > 0
        if self.mode == "crouch":
            return Controls(down=True)
        if self.mode == "jump":
            return Controls(up=(self.t % 100) == 0) if me.state != "jump" else NEUTRAL
        if self.mode == "block":
            return Controls(left=back_left, right=not back_left)
        if self.mode == "crouch_block":
            return Controls(left=back_left, right=not back_left, down=True)
        return NEUTRAL


class BattleAI:
    """IA tática avançada para Contra CPU e CPU x CPU: defesa inteligente, pulo/agachamento,
    carga de Ki, anti-spam de golpes e uso de combinações (O+L, I+L, U+L, U+D)."""

    def __init__(self, difficulty="normal", seed=None):
        self.difficulty = difficulty if difficulty in CPU_DIFFICULTIES else "normal"
        self.rng = random.Random(seed)
        self.t = 0
        self.decision_cd = 0
        self.active_dir = "fwd"
        self.dir_timer = 0
        self.last_dash_t = -99
        self.last_jump_t = -99
        self.last_crouch_t = -99
        self.last_charge_t = -99
        self.charge_hold_ticks = 0
        self.last_round_no = -1
        self.recent_moves = []
        self.opp_crouch_streak = 0
        self.same_move_streak = 0
        self.last_selected_btn = None
        self.neutral_pause_ticks = 0
        self.last_block_t = -99
        self.last_backstep_t = -99
        self.last_special_t = -99
        self.last_ult_t = -999
        self.threat_key = None
        self.threat_seen = 0
        self.guard_commit = False
        self.guard_until = 0
        self.guard_low = False
        self.last_threat_frame = -1
        self.last_observe_t = -99
        self.charge_goal = 0.0
        self.retreat_ticks = 0
        self.charge_seen = None
        self.reserve_until = 2700
        self.spend_until = 0
        self.ready_since = None
        self.observed_move = None
        self.observed_frame = -1
        self.foot_until = 0
        self.foot_dir = None
        self.last_foot_t = -99
        self.slot_history = []
        self.last_cancel_t = -99

    def _sync_round(self, match):
        if match is not None and getattr(match, "round_no", -1) != self.last_round_no:
            self.last_round_no = match.round_no
            self.decision_cd = 0
            self.active_dir = "fwd"
            self.dir_timer = 0
            self.last_dash_t = -99
            self.last_jump_t = -99
            self.last_crouch_t = -99
            self.last_charge_t = -99
            self.charge_hold_ticks = 0
            self.recent_moves = []
            self.opp_crouch_streak = 0
            self.same_move_streak = 0
            self.last_selected_btn = None
            self.neutral_pause_ticks = 0
            self.last_block_t = -99
            self.last_backstep_t = -99
            self.last_special_t = -99
            self.last_ult_t = -999
            self.threat_key = None
            self.threat_seen = 0
            self.guard_commit = False
            self.guard_until = 0
            self.guard_low = False
            self.last_threat_frame = -1
            self.last_observe_t = -99
            self.charge_goal = 0.0
            self.retreat_ticks = 0
            self.charge_seen = None
            self.reserve_until = self.t + self.rng.randint(1500, 2400)
            # Some rounds open with cheaper specials before building a reserve.
            self.spend_until = self.t + 660 if self.reserve_until % 5 == 0 else 0
            self.ready_since = None
            self.observed_move = None
            self.observed_frame = -1
            self.foot_until = 0
            self.foot_dir = None
            self.last_foot_t = -99
            self.slot_history = []
            self.last_cancel_t = -99

    def _diff_params(self):
        if self.difficulty == "facil":
            return dict(interval=8, press_prob=0.70, block_prob=0.78, ult_prob=0.80,
                        combo_prob=0.82, dash_prob=0.58, jump_prob=0.42, crouch_prob=0.36,
                        punish_prob=0.70, charge_prob=0.65, reaction=7, guard_hold=12, cpu_v_cpu_scale=0.95)
        if self.difficulty == "dificil":
            return dict(interval=4, press_prob=0.91, block_prob=0.96, ult_prob=0.98,
                        combo_prob=0.99, dash_prob=0.88, jump_prob=0.54, crouch_prob=0.46,
                        punish_prob=0.98, charge_prob=0.92, reaction=3, guard_hold=9, cpu_v_cpu_scale=1.0)
        return dict(interval=6, press_prob=0.83, block_prob=0.90, ult_prob=0.92,
                    combo_prob=0.94, dash_prob=0.76, jump_prob=0.48, crouch_prob=0.40,
                    punish_prob=0.88, charge_prob=0.80, reaction=5, guard_hold=11, cpu_v_cpu_scale=0.98)

    def _dir_flags(self, me, dir_name):
        left = right = up = down = False
        if dir_name == "fwd":
            if me.facing > 0:
                right = True
            else:
                left = True
        elif dir_name == "back":
            if me.facing > 0:
                left = True
            else:
                right = True
        elif dir_name == "down":
            down = True
        elif dir_name == "down_back":
            down = True
            if me.facing > 0:
                left = True
            else:
                right = True
        elif dir_name == "jump_fwd":
            up = True
            if me.facing > 0:
                right = True
            else:
                left = True
        elif dir_name == "jump_back":
            up = True
            if me.facing > 0:
                left = True
            else:
                right = True
        elif dir_name == "jump_up":
            up = True
        return left, right, up, down

    def _move_for_btn(self, me, btn):
        moves = getattr(me.data, "moves", {}) or {}
        if btn == "throw":
            return moves.get("throw")
        if me.alt > 0 or getattr(me, "state", "") == "jump":
            if btn == "sk_ult" and "air_sk_ult" in moves:
                return moves.get("air_sk_ult")
            if btn == "sp_ult" and "air_sp_ult" in moves:
                return moves.get("air_sp_ult")
            if getattr(me, "down", False) and ("air_d_" + btn) in moves:
                return moves.get("air_d_" + btn)
            return moves.get("air_" + btn) or moves.get(btn)
        if btn in ("sk_ult", "sp_ult", "hv_ult"):
            return moves.get(btn) or moves.get("ult")
        if getattr(me, "down", False) and ("cr_" + btn) in moves:
            return moves.get("cr_" + btn)
        if getattr(me, "fwd", False) and ("f_" + btn) in moves:
            return moves.get("f_" + btn)
        if btn in ("lp", "lk"):
            return me._resolve_move(btn)
        return moves.get(btn)

    def _effective_range(self, me, mv):
        if mv is None:
            return 0.0
        if getattr(mv, "projectile", None) is not None:
            proj = mv.projectile
            if getattr(proj, "extend_speed", 0.0) > 0:
                return min(660.0, float(proj.size[0]))
            spd = abs(float(getattr(proj, "speed", 0.0)))
            life = float(getattr(proj, "lifetime", 0)) / 60.0
            spawn_x = float(getattr(proj, "spawn", (28.0, 0.0))[0])
            reach = spawn_x + spd * min(life, 0.85) + float(proj.size[0]) * 0.5
            return max(140.0, min(580.0, reach))
        if getattr(mv, "teleport", None) is not None:
            return 220.0
        hb = getattr(mv, "hitbox", None)
        base_r = 60.0
        if hb:
            base_r = max(base_r, float(hb[0]) + float(hb[2]) * 0.90)
        mv_vx = float(getattr(mv, "move_vx", 0.0))
        mw = getattr(mv, "move_window", None)
        if mv_vx > 0 and mw:
            dur = max(0.0, (mw[1] - mw[0]) / 60.0)
            base_r += min(110.0, mv_vx * dur * 0.70)
        return base_r

    def _available_buttons(self, me):
        moves = getattr(me.data, "moves", {}) or {}
        avail = []
        for b in ("lp", "lk", "hv", "sp", "sk", "ult"):
            mv = moves.get(b) or moves.get("f_" + b) or moves.get("cr_" + b) or moves.get("air_" + b)
            if mv is not None and mv.cost <= me.energy + 0.01:
                avail.append(b)
        return avail

    def _pick_varied(self, pool, weights=None):
        if not pool:
            return None
        if len(pool) == 1:
            choice = pool[0]
            if choice == self.last_selected_btn:
                self.same_move_streak += 1
            else:
                self.same_move_streak = 1
                self.last_selected_btn = choice
            self.recent_moves.append(choice)
            if len(self.recent_moves) > 8:
                self.recent_moves.pop(0)
            return choice
        adj_weights = list(weights) if weights and len(weights) == len(pool) else [1.0] * len(pool)
        last_btn = self.recent_moves[-1] if self.recent_moves else None
        prev_btn = self.recent_moves[-2] if len(self.recent_moves) >= 2 else None
        third_btn = self.recent_moves[-3] if len(self.recent_moves) >= 3 else None
        repeat_count = 0
        for mv in reversed(self.recent_moves):
            if mv == last_btn:
                repeat_count += 1
            else:
                break
        for idx, btn in enumerate(pool):
            if btn == last_btn:
                adj_weights[idx] *= 0.03 if repeat_count >= 2 else 0.08
            elif btn == prev_btn:
                adj_weights[idx] *= 0.22
            elif btn == third_btn:
                adj_weights[idx] *= 0.55
            if btn in ('ult', 'sp', 'sk') and btn == self.last_selected_btn and self.same_move_streak >= 2:
                adj_weights[idx] *= 0.05
            if btn in ('sp', 'sk', 'ult') and any(m == btn for m in self.recent_moves[-4:]):
                adj_weights[idx] *= 0.60
        if sum(adj_weights) <= 0:
            adj_weights = [1.0] * len(pool)
        choice = self.rng.choices(pool, weights=adj_weights, k=1)[0]
        if choice == self.last_selected_btn:
            self.same_move_streak += 1
        else:
            self.same_move_streak = 1
            self.last_selected_btn = choice
        self.recent_moves.append(choice)
        if len(self.recent_moves) > 8:
            self.recent_moves.pop(0)
        return choice

    def _note_pressed(self, pressed):
        if not pressed:
            return
        mapped = []
        for btn in pressed:
            if btn in ('lp', 'lk', 'hv', 'sp', 'sk', 'ult'):
                mapped.append(btn)
        if not mapped:
            return
        last = mapped[-1]
        if last in ('sp', 'sk'):
            self.last_special_t = self.t
        if 'ult' in mapped:
            self.last_ult_t = self.t
            self.last_special_t = self.t
        if last == self.last_selected_btn:
            self.same_move_streak += 1
        else:
            self.last_selected_btn = last
            self.same_move_streak = 1

    def _is_opp_whiff_or_recovery(self, opp):
        if opp.state == "attack" and opp.move:
            mv = opp.move
            f = getattr(opp, "move_f", getattr(opp, "move_t", 0))
            if f >= mv.startup + mv.active and not getattr(opp, "contact", False):
                return True
        if getattr(opp, "lag", 0) > 0:
            return True
        return False

    def _update_meter_plan(self, me):
        """Observe actual move starts; a rejected input never counts as spending."""
        move = me.move if me.state == "attack" else None
        frame = getattr(me, "move_f", -1)
        started = move is not None and (move is not self.observed_move or frame < self.observed_frame)
        self.observed_move, self.observed_frame = move, frame
        if started:
            self.slot_history = (self.slot_history + [move.slot])[-12:]
            if move.cost > 0:
                self.last_special_t = self.t
        if started and move.cost >= 3 * KI_PER_BAR:
            self.spend_until = self.t + self.rng.randint(960, 1440)
            self.ready_since = None
        if self.spend_until and self.t >= self.spend_until:
            self.spend_until = 0
            self.reserve_until = self.t + self.rng.randint(1500, 2400)
            self.ready_since = None
        if self.spend_until:
            return
        if me.energy >= 3 * KI_PER_BAR:
            if self.ready_since is None:
                self.ready_since = self.t
            # Do not hoard a full meter indefinitely if no super can reach.
            if self.t - self.ready_since >= 600:
                self.spend_until = self.t + 480
        else:
            self.ready_since = None
            if self.t >= self.reserve_until:
                self.spend_until = self.t + 480

    def _reserving(self):
        return not self.spend_until or self.t >= self.spend_until

    def _can_spend(self, me, opp, mv, dist):
        if mv is None or mv.cost > me.energy + 1e-7:
            return False
        if mv.cost <= 0 or mv.cost >= 3 * KI_PER_BAR or not self._reserving():
            return True
        if me.energy - mv.cost >= 3 * KI_PER_BAR - 1e-7:
            return True
        # Make an exception for a plausible finishing blow, not every hit.
        damage = max(mv.damage, getattr(getattr(mv, "projectile", None), "damage", 0))
        return (0 < opp.health <= damage and dist <= self._effective_range(me, mv)
                and opp.state in ("hit", "airhit", "attack", "ground", "jump"))

    def _resolve_direction(self, me, btn, direction):
        orig = me.fwd, me.down, me.up
        try:
            me.fwd = direction in ("fwd", "jump_fwd")
            me.down = direction in ("down", "down_back")
            me.up = direction in ("jump_fwd", "jump_up", "jump_back")
            return me._resolve_move(btn)
        finally:
            me.fwd, me.down, me.up = orig

    def _combined_control(self, me, opp, dist, dp):
        """Check the real combined slot, not the range of ordinary L."""
        if me.energy < 3 * KI_PER_BAR or self.t - self.last_ult_t < 18:
            return None
        if me.state not in ("ground", "jump", "dash") or me.hitstop > 0 or me.lag > 0:
            return None
        if me.state == "dash" and me.state_t < 8:
            return None
        if me.state == "jump" and me.air_actions <= 0:
            return None
        if opp.state in ("ko", "knockdown", "getup", "thrown"):
            return None
        options = []
        for btn, key in (("sp_ult", "sp"), ("sk_ult", "sk"), ("hv_ult", "hv")):
            mv = self._resolve_direction(me, btn, None)
            if mv is None or mv.cost < 3 * KI_PER_BAR or mv.cost > me.energy:
                continue
            if self._effective_range(me, mv) + 5 < dist:
                continue
            if abs(me.alt - opp.alt) > 55 and mv.projectile is None and not getattr(mv, "teleport", None):
                continue
            options.append((key, mv))
        if not options:
            return None
        # Priority rises while saving, but a normal round still has variety.
        if self.rng.random() >= (0.92 if self._reserving() else dp["ult_prob"] * .70):
            return None
        key = self._pick_varied([key for key, _ in options])
        pressed = [key, "ult"]
        self._note_pressed(pressed)
        self.decision_cd = dp["interval"]
        return Controls(pressed=pressed)

    def _punish_charge(self, me, opp, dist):
        """Act on a visible charge: use a reachable attack or close distance.
        No reading future inputs, no extra movement speed or free Ki."""
        ground = me.alt <= 0 and me.state in ("ground", "idle", "crouch") and getattr(me, "lag", 0) <= 0
        air = me.state == "jump" and getattr(me, "air_actions", 1) > 0
        dash = me.state == "dash" and getattr(me, "state_t", 0) >= 8
        if not (ground or air or dash):
            return None
        self.neutral_pause_ticks = 0
        self.active_dir = "fwd"
        self.dir_timer = 0
        # Evaluate the move that will actually resolve for the chosen direction.
        # Temporarily set directional flags only for the pure move lookup.
        candidates = []
        orig = me.fwd, me.down, me.up
        try:
            for direction in (None, "fwd", "down"):
                me.fwd, me.down, me.up = direction == "fwd", direction == "down", False
                for btn in ("lp", "lk", "hv", "sp", "sk", "ult"):
                    mv = me._resolve_move(btn)
                    if not self._can_spend(me, opp, mv, dist) or mv.damage <= 0:
                        continue
                    if mv.hitbox is None and mv.projectile is None and getattr(mv, "teleport", None) is None:
                        continue
                    reach = self._effective_range(me, mv)
                    if dist > reach + 8:
                        continue
                    if air and me.alt > 70 and mv.projectile is None:
                        continue
                    travel = 0
                    if mv.projectile is not None:
                        pr = mv.projectile
                        speed = abs(float(getattr(pr, "speed", 0)))
                        travel = max(0, dist - abs(pr.spawn[0]) - pr.size[0]*.5) * 60 / max(1, speed)
                        if getattr(pr, "extend_speed", 0) > 0:
                            travel = min(travel, 12)
                    score = mv.startup + travel + (3 if btn == "ult" else 0)
                    if btn in ("sp", "sk"):
                        score -= 3
                    if self.recent_moves and self.recent_moves[-1] == btn:
                        score += 4
                    candidates.append((score, btn, direction))
        finally:
            me.fwd, me.down, me.up = orig
        if candidates:
            _, btn, direction = min(candidates, key=lambda item:item[0])
            self.recent_moves = (self.recent_moves + [btn])[-8:]
            self._note_pressed([btn])
            self.decision_cd = 2
            left, right, up, down = self._dir_flags(me, direction)
            return Controls(left=left, right=right, up=up, down=down, pressed=[btn])
        left, right, _, _ = self._dir_flags(me, "fwd")
        dash_now = ground and dist > 125 and self.t - self.last_dash_t > 18
        if dash_now:
            self.last_dash_t = self.t
        return Controls(left=left, right=right, dash=dash_now)

    def controls(self, me, opp, match=None):
        self.t += 1
        self._sync_round(match)

        if match is not None and getattr(match, "phase", "fight") != "fight":
            self.active_dir = None
            self.dir_timer = 0
            self.charge_hold_ticks = 0
            return NEUTRAL
        if getattr(me, "state", "") in ("intro", "ko", "win", "thrown"):
            self.charge_hold_ticks = 0
            return NEUTRAL

        is_cpu_match = match is not None and getattr(match, "mode", "") in ("cpu_vs_cpu", "teams_cpu_vs_cpu")
        cid = getattr(me.data, "id", "")
        if cid=="eren" and me.data.rig.get("eren_form",0)==2:
            return NEUTRAL if me.eren_rumbling else Controls(pressed=("ult",))
        prof = CHAR_AI_PROFILES.get("luffy" if me.data.rig.get("luffy_base_rework") else "obito" if cid == "tobi_guerra" else cid, dict(
            preferred_range=110.0, block_rate=0.85,
            jump_rate=0.46, zoning_bias=0.52, combo_bias=0.95, ult_bias=0.95, dash_rate=0.76
        ))
        dp = self._diff_params()
        self._update_meter_plan(me)

        dx = opp.x - me.x
        dist = abs(dx)
        opp_attacking = opp.state == "attack"
        if getattr(opp, "crouching", False):
            self.opp_crouch_streak += 1
        else:
            self.opp_crouch_streak = max(0, self.opp_crouch_streak - 1)

        # Visible threats only; no access to the opponent's future inputs.
        threat = None
        mv = getattr(opp, "move", None)
        if opp_attacking and mv is not None:
            frame = getattr(opp, "move_f", getattr(opp, "move_t", 0))
            if frame < mv.startup + mv.active and dist <= max(100, self._effective_range(opp, mv) + 40):
                threat = (("move", id(mv)), mv.level)
        # Projectile distance includes its actual size and time to approach.
        if match is not None:
            nearest = float("inf")
            for p in getattr(match, "projectiles", ()):
                if p.owner is me or getattr(p, "dead", False) or (hasattr(match, "allied") and match.allied(me, p.owner)):
                    continue
                pdx = p.x - me.x
                size = getattr(p.data, "size", (24,24))
                radius = max(12, size[0] * .5)
                gap = max(0, abs(pdx)-radius-20)
                incoming = pdx * getattr(p, "vx", 0) < 0 or getattr(p.data, "homing", 0)>0
                stationary = abs(getattr(p,"vx",0)) < 1
                if (gap < 65 or (incoming and gap < 100 + abs(getattr(p,"vx",0))*.24) or (stationary and gap < 95)) and gap < nearest:
                    # Ignore shots clearly above/below the standing hurtbox unless homing.
                    if abs(p.y - (GROUND_Y-me.alt-45)) > 55 + size[1]*.5 and not getattr(p.data,"homing",0):
                        continue
                    nearest = gap
                    threat = (("projectile", id(p)), getattr(p.data,"level","mid"))
        opp_proj_near = threat is not None and threat[0][0] == "projectile"
        if (me.data.rig.get("luffy_pts") and not me.data.rig.get("pts_form") and me.energy >= 3 * KI_PER_BAR and me.state == "ground" and me.alt <= 0 and me.lag <= 0 and me.hitstop <= 0 and threat is None and dist >= 120):
            self._note_pressed(["hv", "ult"])
            return Controls(pressed=["hv", "ult"])
        if (cid == "zeus" and not me.data.rig.get("zeus_form") and me.energy >= 3 * KI_PER_BAR and me.state == "ground" and me.alt <= 0 and me.lag <= 0 and me.hitstop <= 0 and threat is None and dist >= 120):
            self._note_pressed(["hv", "ult"])
            return Controls(pressed=["hv", "ult"])
        if (cid == "escanor" and not me.data.rig.get("escanor_form") and me.energy >= 3 * KI_PER_BAR and me.state == "ground" and me.alt <= 0 and me.lag <= 0 and me.hitstop <= 0 and threat is None and dist >= 120):
            self._note_pressed(["hv", "ult"])
            return Controls(pressed=["hv", "ult"])
        if (cid == "meliodas" and not me.data.rig.get("meliodas_form") and me.energy >= 3 * KI_PER_BAR and me.state == "ground" and me.alt <= 0 and me.lag <= 0 and me.hitstop <= 0 and threat is None and dist >= 120):
            self._note_pressed(["hv", "ult"])
            return Controls(pressed=["hv", "ult"])
        if (cid == "eren" and me.data.rig.get("eren_form",0)<2 and me.energy >= 3 * KI_PER_BAR and me.state == "ground" and me.alt <= 0 and me.lag <= 0 and me.hitstop <= 0 and threat is None and dist >= 120):
            self._note_pressed(["hv", "ult"])
            return Controls(pressed=["hv", "ult"])
        if (cid == "hitsugaya" and me.data.rig.get("hitsugaya_stage",0) < 3
                and me.energy >= 3 * KI_PER_BAR and me.state == "ground" and me.alt <= 0
                and me.lag <= 0 and me.hitstop <= 0 and threat is None and dist >= 120):
            self.charge_hold_ticks = self.retreat_ticks = 0
            self._note_pressed(["hv", "ult"])
            return Controls(pressed=["hv", "ult"])
        # Muzan can transform without hitting the opponent. Prefer a safe opening,
        # but still obey the normal meter requirement and input system.
        if (cid in ("muzan","giorno") and not me.data.rig.get(cid+"_form",0)
                and me.energy >= 3 * KI_PER_BAR and me.state == "ground"
                and me.alt <= 0 and me.lag <= 0 and me.hitstop <= 0
                and threat is None and dist >= 210 and self.t-self.last_ult_t >= 18):
            self.charge_hold_ticks = self.retreat_ticks = 0
            self._note_pressed(["hv", "ult"])
            self.decision_cd = dp["interval"]
            return Controls(pressed=["hv", "ult"])
        pressed = []
        taps = []
        dir_name = "fwd" if dist > 82 else None
        ground = me.alt <= 0 and me.state in ("ground", "idle", "crouch") and getattr(me,"lag",0) <= 0
        guardable = me.alt <= 0 and me.state in ("ground", "block", "crouch", "idle")
        # React once to a threat, then hold the correct guard, rather than rerolling every tick.
        if threat is not None:
            key, level = threat
            new_swing = key[0] == "move" and frame < self.last_threat_frame
            if key != self.threat_key or new_swing:
                self.threat_key = key
                self.threat_seen = self.t
                self.guard_commit = self.rng.random() < min(.98, dp["block_prob"] * (.9 + .15 * prof["block_rate"]) * (1.0 if key[0] == "projectile" else .78 if is_cpu_match else .91))
            if key[0] == "move":
                self.last_threat_frame = frame
            if self.t-self.threat_seen >= dp["reaction"] and self.guard_commit:
                self.guard_until = self.t + dp["guard_hold"]
                self.guard_low = level == "low" or (level != "overhead" and self.opp_crouch_streak >= 3)
        else:
            self.threat_key = None
            self.guard_commit = False
        if threat is not None:
            if self.charge_hold_ticks:
                self.last_charge_t = self.t
            self.charge_hold_ticks = self.retreat_ticks = 0
            self.foot_until = 0
        # Charging is a visible opening, not a safe neutral state. A real
        # incoming projectile or strike still takes precedence over the punish.
        opp_charging = bool(getattr(opp, "ki_charging", False)) and opp.state in ("ground", "idle", "crouch")
        if opp_charging:
            if self.charge_seen is None:
                self.charge_seen = self.t
        else:
            self.charge_seen = None
        if opp_charging and threat is None and self.t - self.charge_seen >= dp["reaction"]:
            if self.charge_hold_ticks:
                self.last_charge_t = self.t
            self.charge_hold_ticks = self.retreat_ticks = 0
            self.guard_until = 0
            self.foot_until = 0
            punish = self._combined_control(me, opp, dist, dp)
            if punish is None:
                punish = self._punish_charge(me, opp, dist)
            if punish is not None:
                return punish
        if guardable and self.t < self.guard_until:
            self.last_block_t = self.t
            self.active_dir = None
            self.dir_timer = 0
            return Controls(guard=True, down=self.guard_low)
        if threat is None and (self.decision_cd <= 0 or self._is_opp_whiff_or_recovery(opp)):
            super_ctrl = self._combined_control(me, opp, dist, dp)
            if super_ctrl is not None:
                self.charge_hold_ticks = self.retreat_ticks = 0
                return super_ctrl
        # Build a little space, then charge to a target. Stop as the opponent closes in.
        opp_down = opp.state == "knockdown"
        safe = (ground and threat is None and not opp_attacking and not opp_charging
                and (dist >= 200 or (opp_down and dist >= 85))
                and not (dist < 240 and opp.alt > 0))
        if self.charge_hold_ticks > 0:
            if safe and me.energy < self.charge_goal - 1e-6:
                self.charge_hold_ticks -= 1
                return Controls(charge=True)
            self.charge_hold_ticks = 0
            self.last_charge_t = self.t
        if not ground and me.state != "backdash":
            self.retreat_ticks = 0
        if self.retreat_ticks > 0:
            self.retreat_ticks -= 1
            if me.state == "backdash":
                return NEUTRAL
            if threat is None and not opp_attacking and dist < 205:
                left,right,_,_ = self._dir_flags(me,"back")
                return Controls(left=left,right=right,guard=True)
            self.retreat_ticks = 0

        # 2. Continuação de combo inteligente (incluindo combos com especiais e supremos combinados)
        if me.state == "attack" and me.move and me.contact and self.t - self.last_cancel_t >= 8:
            self.last_cancel_t = self.t
            if self.rng.random() < min(0.95, dp["combo_prob"] * prof["combo_bias"]):
                chain = [b for b in me.move.cancels if b in ("lp", "lk", "hv", "sp", "sk", "ult")]
                valid_chain = [
                    b for b in chain
                    if self._move_for_btn(me, b) is not None
                    and self._move_for_btn(me, b).cost <= me.energy + 0.01
                    and self._effective_range(me, self._move_for_btn(me, b)) >= dist * 0.68
                ]
                if valid_chain:
                    # Choose the actual directional move before authorizing cost.
                    # At three bars, finish the current move and look for a real
                    # combined-super opening instead of buffering a plain L cancel.
                    if self._reserving() and me.energy >= 3 * KI_PER_BAR:
                        return NEUTRAL
                    choices = []
                    for btn in valid_chain:
                        direction = "down" if (btn == "hv" and dist > 110 and me.alt <= 0) else ("fwd" if dist < 170 else None)
                        mv = self._resolve_direction(me, btn, direction)
                        if self._can_spend(me, opp, mv, dist) and self._effective_range(me, mv) >= dist * .68:
                            choices.append((btn, direction))
                    pick = self._pick_varied([btn for btn, _ in choices])
                    if pick:
                        move_dir = next(d for btn, d in choices if btn == pick)
                        left, right, up, down = self._dir_flags(me, move_dir)
                        self._note_pressed([pick])
                        return Controls(left=left, right=right, up=up, down=down, pressed=[pick], taps=taps)

        if me.state in ("hit", "airhit", "knockdown", "getup", "block", "attack", "backdash") or me.hitstop > 0 or me.lag > 0:
            self.foot_until = 0
            return NEUTRAL
        if me.state == "dash" and me.state_t < 8:
            return NEUTRAL
        if me.state == "jump" and me.air_actions <= 0:
            return NEUTRAL
        if self.foot_until > self.t and ground and not opp_attacking and not opp_charging and not self._is_opp_whiff_or_recovery(opp):
            if (self.foot_dir == "fwd" and dist > 52) or (self.foot_dir == "back" and dist < 230):
                left, right, _, _ = self._dir_flags(me, self.foot_dir)
                return Controls(left=left, right=right)
        self.foot_until = 0

        if self.decision_cd > 0:
            self.decision_cd -= 1
            if self.neutral_pause_ticks > 0:
                self.neutral_pause_ticks -= 1
                if dist < 96 and (self.t - self.last_backstep_t) > 14 and self.rng.random() < 0.35:
                    self.last_backstep_t = self.t
                    bd = 'back'
                    left, right, up, down = self._dir_flags(me, bd)
                    return Controls(left=left, right=right, up=up, down=down, taps=["left" if me.facing > 0 else "right"])
                return NEUTRAL
            if self.dir_timer > 0:
                self.dir_timer -= 1
                left, right, up, down = self._dir_flags(me, self.active_dir)
                return Controls(left=left, right=right, up=up, down=down, pressed=pressed, taps=taps)
            fwd_left, fwd_right, _, _ = self._dir_flags(me, "fwd")
            return Controls(left=fwd_left if dist > 72 else False, right=fwd_right if dist > 72 else False)

        self.decision_cd = max(2, dp["interval"] + (0 if self.difficulty == "dificil" else self.rng.randint(-1, 1)))
        avail = self._available_buttons(me)

        pref = prof["preferred_range"]
        opp_high = getattr(opp, "alt", 0.0) > 26.0
        opp_whiffing = self._is_opp_whiff_or_recovery(opp)
        recent_jump = (self.t - self.last_jump_t) < 28
        recent_special = (self.t - self.last_special_t) < 20
        recent_ult = (self.t - self.last_ult_t) < 120

        # Charge toward the current plan, but only in safe windows.
        # A cooldown after a charge forces engagement instead of camping forever.
        if ground and threat is None and not opp_attacking and not opp_whiffing and not opp_charging and (self.t-self.last_charge_t)>90:
            target = 3 * KI_PER_BAR if self._reserving() else (50 if self.difficulty == "dificil" else 37.5)
            if safe and me.energy < target and self.rng.random() < dp["charge_prob"]:
                self.charge_goal = target if self._reserving() else min(MAX_ENERGY, max(25.0, (int(me.energy/KI_PER_BAR)+1)*KI_PER_BAR))
                self.charge_hold_ticks = 240 if self._reserving() else 135
                return Controls(charge=True)
            if me.energy < (50 if self._reserving() else 25) and 55 < dist < 205 and self.rng.random() < dp["charge_prob"]*.55:
                lo,hi = match.limits() if match is not None else (WALL_MARGIN,1280-WALL_MARGIN)
                room = me.x-lo if me.facing>0 else hi-me.x
                if room > 85 and self.t-self.last_backstep_t > 105:
                    self.last_backstep_t = self.t
                    self.retreat_ticks = 38
                    left,right,_,_ = self._dir_flags(me,"back")
                    return Controls(left=left,right=right,dash=True)

        # Anticipate pressure at close range: a human often guards before seeing
        # a specific move, particularly after an exchange. Keep windows finite.
        if (ground and not opp_attacking and threat is None and not opp_whiffing
                and dist < pref + 35 and dist > 36
                and self.t-self.last_observe_t > 75 and self.rng.random() < dp["block_prob"]*.20):
            self.last_observe_t = self.t
            self.guard_until = self.t + self.rng.randint(8,15)
            self.guard_low = bool(self.opp_crouch_streak >= 3 or self.rng.random()<.30)
            return Controls(guard=True, down=self.guard_low)

        # Commit to short movement windows, rather than changing direction every tick.
        # Dash is an explicit input, so a single artificial tap cannot be lost.
        if ground and threat is None:
            lo, hi = match.limits() if match is not None else (WALL_MARGIN, 1280-WALL_MARGIN)
            room = me.x-lo if me.facing>0 else hi-me.x
            r = self.rng.random()
            if dist > pref+35 and self.t-self.last_dash_t > 35 and r < dp["dash_prob"]*.65:
                self.last_dash_t = self.t
                self.decision_cd = 0
                left,right,_,_ = self._dir_flags(me,"fwd")
                return Controls(left=left,right=right,dash=True)
            if not opp_attacking and not opp_whiffing and self.t-self.last_foot_t > 55:
                if dist < pref+32 and room > 55 and r < .22:
                    self.last_foot_t = self.t
                    self.foot_dir = self.active_dir = "back"
                    self.foot_until = self.t + self.rng.randint(8,17)
                    if dist < pref and self.t-self.last_backstep_t > 50 and self.rng.random()<.42:
                        self.last_backstep_t = self.t
                        self.foot_until = 0
                        left,right,_,_ = self._dir_flags(me,"back")
                        return Controls(left=left,right=right,dash=True)
                    left,right,_,_ = self._dir_flags(me,"back")
                    return Controls(left=left,right=right)
                if dist > 55 and dist < pref+90 and r < .34:
                    self.last_foot_t = self.t
                    self.foot_dir = self.active_dir = "fwd"
                    self.foot_until = self.t+self.rng.randint(6,12)
                    left,right,_,_ = self._dir_flags(me,"fwd")
                    return Controls(left=left,right=right)
            if dist > 48 and dist < 290 and self.t-self.last_jump_t > 65 and self.rng.random() < dp["jump_prob"]*.38:
                self.last_jump_t = self.t
                direction = "jump_fwd" if dist > pref*.7 or room < 65 else self.rng.choice(("jump_up","jump_back","jump_fwd"))
                left,right,up,down = self._dir_flags(me,direction)
                self.active_dir = None
                self.decision_cd = 0
                return Controls(left=left,right=right,up=up,down=down)

        # Keep the existing grab input available, especially against guarding rivals.
        if ground and dist <= 48 and opp.alt <= 0 and opp.state in ("ground", "block"):
            grab = self._resolve_direction(me,"throw",None)
            if (grab is not None and self._can_spend(me,opp,grab,dist)
                    and "throw" not in self.slot_history[-3:]
                    and self.rng.random() < (.20 if getattr(opp,"holding_back",False) or opp.state=="block" else .06)):
                self.recent_moves = (self.recent_moves + ["throw"])[-8:]
                self.active_dir = None
                return Controls(pressed=["lp","lk"])

        # Evaluate each actual directional slot independently. This makes neutral,
        # forward, crouching and aerial commands compete on their own merits.
        options = {}
        directions = (None,"down") if me.alt > 0 or me.state == "jump" else (None,"fwd","down")
        for direction in directions:
            for btn in ("lp","lk","hv","sp","sk","ult"):
                mv = self._resolve_direction(me,btn,direction)
                if mv is None or not self._can_spend(me,opp,mv,dist):
                    continue
                if mv.damage <= 0 or (mv.hitbox is None and mv.projectile is None and not getattr(mv,"teleport",None)):
                    continue
                reach = self._effective_range(me,mv)
                if dist > reach+8:
                    continue
                if abs(me.alt-opp.alt)>65 and mv.projectile is None and not getattr(mv,"teleport",None):
                    continue
                if btn == "ult" and recent_ult:
                    continue
                score = 1.0 if btn in ("lp","lk","hv") else 2.4 if btn in ("sp","sk") else 1.7
                if mv.cost and recent_special: score *= .65
                if mv.cost and self._reserving() and me.energy >= 3*KI_PER_BAR: score *= .55
                if mv.projectile is not None and dist > pref: score *= 1+prof["zoning_bias"]
                if dist < 80 and mv.startup < 12: score *= 1.25
                if opp_whiffing: score *= 1.4 if mv.startup < 15 else .8
                if direction == "down" and getattr(opp,"crouching",False): score *= .75
                if opp_high and direction == "down" and btn == "hv": score *= 1.35
                history = self.slot_history[-8:]
                score *= .52 ** history.count(mv.slot)
                if history and history[-1]==mv.slot: score *= .18
                if self.recent_moves and self.recent_moves[-1]==btn: score *= .68
                if mv.slot not in options or score>options[mv.slot][0]:
                    options[mv.slot]=(score,btn,direction)
        if options and (opp_whiffing or self.rng.random()<min(.98,dp["press_prob"]+.08)):
            score,btn,direction=self.rng.choices(list(options.values()),weights=[v[0] for v in options.values()],k=1)[0]
            self.recent_moves=(self.recent_moves+[btn])[-8:]
            self._note_pressed([btn])
            self.active_dir=None
            self.dir_timer=0
            left,right,up,down=self._dir_flags(me,direction)
            return Controls(left=left,right=right,down=down,pressed=[btn])

        # No useful attack: move into range instead of throwing random attacks.
        direction="fwd" if dist>max(45,pref*.60) else None
        self.active_dir=direction
        self.dir_timer=self.decision_cd
        left,right,_,_=self._dir_flags(me,direction)
        return Controls(left=left,right=right)

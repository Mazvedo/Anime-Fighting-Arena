"""Simultaneous team battles. Fighter.side remains a unique render/event index."""
from itertools import combinations
from match import Match
from characters import load_character
from player import Fighter, S_GROUND, S_HIT, S_AIRHIT, S_THROWN
from inputs import NEUTRAL
from settings import (INTERNAL_W, INTRO_FRAMES, KO_SLOWMO_FRAMES, ROUND_END_FRAMES,
                      ENERGY_REGEN, MAX_ENERGY, SIM_DT, KI_PER_BAR)
from geometry import clamp

class TeamMatch(Match):
    def __init__(self, teams, stage, mode, round_time, rounds_to_win):
        self.teams=tuple(tuple(t) for t in teams)
        if len(self.teams)!=2 or any(not 1<=len(t)<=2 or len(set(t))!=len(t) for t in self.teams):
            raise ValueError('Each team needs one or two distinct fighters')
        self.team_data={c:load_character(c) for t in self.teams for c in t}
        self.team_total_hp=[sum(self.team_data[c].max_health for c in t) for t in self.teams]
        # Keep primary fighters at indices 0 and 1; each additional fighter has a unique index.
        self.members= [(0,self.teams[0][0]),(1,self.teams[1][0])]+[(i,t[1]) for i,t in enumerate(self.teams) if len(t)>1]
        self.extra_controls=tuple(NEUTRAL for _ in self.members[2:])
        super().__init__(self.team_data[self.teams[0][0]],self.team_data[self.teams[1][0]],stage,mode,round_time,rounds_to_win)

    def team_of(self,f):
        owner=getattr(f,"edo_owner",None)
        return self.team_of(owner) if owner is not None else self.members[f.side][0]
    def allied(self,a,b):return self.team_of(a)==self.team_of(b)
    def members_of(self,side):return [f for f in self.main_fighters if self.team_of(f)==side]
    def human_fighter(self,side):
        return next((f for f in self.members_of(side) if f.health>0),None)
    def opponents(self,fighter):
        enemies=[f for f in self.fighters if not self.allied(f,fighter)]
        return [f for f in enemies if f.health>0] or [f for f in enemies if not getattr(f,"edo_owner",None)]
    def opponent(self,fighter,box=None):
        enemies=self.opponents(fighter)
        grabbed=getattr(fighter,'grabbing',None) or getattr(fighter,'grabbed_by',None)
        if grabbed in enemies:return grabbed
        if box is not None:
            overlaps=[f for f in enemies if not f.invulnerable and any(box.overlaps(h) for h in f.hurtboxes())]
            if overlaps:enemies=overlaps
        return min(enemies,key=lambda f:abs(f.x-fighter.x)+abs(f.alt-fighter.alt)*.5)
    def projectile_target(self,p):
        enemies=self.opponents(p.owner)
        # Prefer the enemy intersecting the projectile; otherwise track the closest one.
        box=p.box()
        overlaps=[f for f in enemies if not f.invulnerable and any(box.overlaps(h) for h in f.hurtboxes())]
        return min(overlaps or enemies,key=lambda f:abs(f.x-p.x)+abs(f.alt-p.owner.alt)*.3)

    def start_round(self):
        stats=[dict(f.stats) for f in self.fighters]
        self.fighters=tuple(Fighter(load_character(cid),i) for i,(_,cid) in enumerate(self.members))
        for f,old in zip(self.fighters,stats):f.stats=old
        super().start_round()
        cx=self.stage.width/2
        for f in self.fighters:
            side=self.team_of(f); distance=75 if f.side<2 else 150
            f.reset_round(cx+(-distance if side==0 else distance),1 if side==0 else -1)
        self.fighter_names=tuple(f.data.name for f in self.fighters)
        self.combo_display=[None]*len(self.fighters)
        for key in ('_megumi_toads','_pending_clone_hits','_active_clone_boxes'):
            setattr(self,key,[])

    def step(self,c1,c2,*extra):
        if extra:self.extra_controls=extra
        self.tick+=1;self.phase_t+=1
        if self.phase=='fight':self._fight_tick(c1,c2)
        elif self.phase=='ko':
            if self.phase_t%3==0:self._fight_tick(NEUTRAL,NEUTRAL,ko=True)
            if self.phase_t>=KO_SLOWMO_FRAMES:self._after_ko()
        else:
            for f in self.main_fighters:f.update(NEUTRAL,self.opponent(f),self)
            self._camera()
            if self.phase=='intro' and self.phase_t>=getattr(self,'intro_duration',INTRO_FRAMES):self._begin_fight()
            elif self.phase=='round_end' and self.phase_t>=ROUND_END_FRAMES:self._finish_round()

    def _separate(self):
        alive=[f for f in self.fighters if f.health>0]
        for a,b in combinations(alive,2):self._separate_pair(a,b)
        lo,hi=self.limits()
        for f in alive:f.x=clamp(f.x,lo,hi)
    def _camera(self):
        xs=[f.x for f in self.fighters if f.health>0] or [f.x for f in self.fighters]
        target=clamp((min(xs)+max(xs))/2-INTERNAL_W/2,0,self.stage.width-INTERNAL_W)
        self.camera_x=clamp(self.camera_x+(target-self.camera_x)*.18,0,self.stage.width-INTERNAL_W)
    def _bookkeeping(self,ko):
        for f in self.fighters:
            if getattr(f, "subaru_revive_flash", 0) > 0:
                f.subaru_revive_flash -= 1
            if f.combo_hits>0 and f.state not in (S_HIT,S_AIRHIT,S_THROWN):
                if f.combo_hits>=2 and f.combo_by is not None:self.combo_display[f.combo_by.side]=(f.combo_hits,f.combo_damage,100)
                f.combo_hits=f.combo_damage=0
            if not ko and f.health>0 and f.state in (S_GROUND,'jump') and f.hitstop<=0 and not f.ki_charging:
                f.energy=min(MAX_ENERGY,f.energy+ENERGY_REGEN*SIM_DT)
                nearest=round(f.energy/KI_PER_BAR)*KI_PER_BAR
                if abs(f.energy-nearest)<1e-7:f.energy=nearest
        for i,cd in enumerate(self.combo_display):
            if cd:self.combo_display[i]=(cd[0],cd[1],cd[2]-1) if cd[2]>1 else None
        if ko:return
        import random
        for f in self.fighters:
            if f.data.id=='ichigo' and f.health<=0 and not getattr(f,'vl_revive_checked',False):
                f.vl_revive_checked=True
                if not getattr(f,'vl_active',False) and random.random()<.5:f.activate_vasto_lorde(self)
        if any(all(f.health<=0 for f in self.members_of(i)) for i in (0,1)):
            self._end_round('ko')
        elif not self.infinite_time:
            self.time_left=max(0,self.time_left-1)
            if self.time_left==0:self._end_round('time')
    def _end_round(self,kind):
        if kind=='ko':
            alive=[any(f.health>0 for f in self.members_of(i)) for i in (0,1)]
            if all(alive):return
            winner=None if alive[0]==alive[1] else int(alive[1])
        else:
            hp=[sum(max(0,f.health) for f in self.members_of(i))/self.team_total_hp[i] for i in (0,1)]
            winner=None if abs(hp[0]-hp[1])<1e-9 else int(hp[1]>hp[0])
        from eren_rumbling import stop
        stop(self)
        self._retire_all_edo()
        self.round_result=(kind,winner)
        for i in (0,1):
            if winner is None or i==winner:self.wins[i]+=1
        self.phase,self.phase_t='ko',0
        self.events.append({'type':'ko' if kind=='ko' else 'timeup'})
    def _after_ko(self):
        _,winner=self.round_result
        for f in self.main_fighters:
            if f.health>0 and (winner is None or self.team_of(f)==winner):f.set_win()
        self.phase,self.phase_t='round_end',0

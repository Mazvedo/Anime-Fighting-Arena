"""Re:Zero assist choreography, independent of collision projectiles."""
from dataclasses import dataclass
import math
from attacks import Projectile
from settings import GROUND_Y, INTERNAL_W

ENTRY=18
LAND=5
CAST=ENTRY+LAND
EXIT=19

ACTORS={'rem':('rem',),'ram':('ram',),'emilia':('emilia',),'beatrice':('beatrice',),'echidna':('echidna',),'reinhard':('reinhard',),'duo':('rem','ram'),'emilia_big':('emilia',),'beatrice_big':('beatrice',),'echidna_big':('echidna',),'reinhard_big':('reinhard',),'return':('echidna','beatrice')}

def ease(u):
    u=max(0,min(1,u));return u*u*(3-2*u)

@dataclass
class Assist:
    owner: object
    data: object
    kind: str
    facing: int
    land_x: float
    impact_x: float
    age: int=0
    cast: bool=False
    @property
    def hold(self):
        return self.data.lifetime if not self.data.speed else min(28,self.data.lifetime)
    @property
    def leave(self):return CAST+self.hold
    @property
    def total(self):return self.leave+EXIT
    def position(self,cam,width,index=0):
        # Camera-relative entrance/exit edge; grounded position remains in world space.
        d=self.facing;edge=-32 if d>0 else width+32
        target=self.land_x-cam+index*(-d*30)
        if self.age<ENTRY:
            q=self.age/ENTRY
            return edge+(target-edge)*ease(q), GROUND_Y-64*math.sin(math.pi*q),d,'jump',q
        if self.age<CAST:
            q=(self.age-ENTRY)/LAND
            return target,GROUND_Y,d,'land',q
        if self.age<self.leave:
            return target,GROUND_Y,d,'attack',self.age-CAST
        q=min(1,(self.age-self.leave)/EXIT)
        return target+(edge-target)*ease(q),GROUND_Y-70*math.sin(math.pi*q),-d,'jump',q

def summon(match,owner,data):
    kind=data.name.split(':',2)[1];d=owner.facing
    opp=match.opponent(owner)
    if kind in ('rem','duo'):
        land=owner.x+d*min(220,max(25,(opp.x-owner.x)*d-40))
    else:land=owner.x+d*30
    land=max(12,min(match.stage.width-12,land))
    impact=(land+d*38 if kind in ('rem','duo') or data.speed else owner.x+d*min(370,max(30,(opp.x-owner.x)*d)))
    impact=max(12,min(match.stage.width-12,impact))
    match.subaru_assists.append(Assist(owner,data,kind,d,land,impact))

def advance(match,ko=False):
    for cue in match.subaru_assists:
        if getattr(cue.owner,'time_stop_frozen_opp',False) and getattr(cue.owner,'time_stop_timer',0)>0:continue
        cue.age+=1
        if cue.age>=CAST and not cue.cast:
            cue.cast=True
            if not ko and cue.owner.health>0:
                y=GROUND_Y-(cue.data.size[1]/2 if cue.kind.startswith('emilia') else 44)
                p=Projectile(cue.owner,cue.data,cue.impact_x,y,cue.facing)
                p.subaru_cast_x=cue.land_x
                match.projectiles.append(p)
                match.events.append({'type':'projectile','x':p.x,'y':p.y,'dir':p.facing,'kind':cue.data.kind,'colors':cue.data.colors,'sfx_name':cue.data.name,'sfx_cid':'subaru','sfx_flags':()})
        if ko and cue.age<cue.leave:cue.age=cue.leave
    match.subaru_assists[:]=[c for c in match.subaru_assists if c.age<c.total]

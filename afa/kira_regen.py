"""Fictional arcade KO countdown and passive recovery. All time is simulation time."""
KIRA_TICKS=600

def mark(match,a,d):
 if d.health<=0 or a.health<=0 or getattr(d,'kira_ticks',0)>0:return False
 d.kira_ticks=KIRA_TICKS;d.kira_source=a;d.kira_started=match.tick
 return True

def advance(match,ko=False):
 if ko or match.phase!='fight':return
 for f in match.fighters:
  if f.health<=0: f.kira_ticks=0;continue
  if f.data.id=='ban':
   f.ban_heal_ticks=getattr(f,'ban_heal_ticks',0)+1
   if f.ban_heal_ticks>=60:
    f.ban_heal_ticks=0;f.health=min(f.data.max_health,f.health+5)
  if getattr(f,'kira_ticks',0)<=0:continue
  a=getattr(f,'kira_source',None)
  if a is None or a.health<=0 or a not in match.fighters:f.kira_ticks=0;continue
  if getattr(f,'kira_started',-1)==match.tick:continue
  f.kira_ticks-=1
  if f.kira_ticks==0:
   dmg=f.health;f.health=0;f.vl_revive_checked=True;f.kyoka_revive_charges=0
   f.launch(0,0,dead=True);a.stats['damage']+=dmg
   from ki import combat_gain
   combat_gain(a,match.tick,dmg)
   match.events.append(dict(type='hit',x=f.x,y=__import__('settings').GROUND_Y-f.alt-42,dir=a.facing,strength='ultimate',shake=.6,flash=True,dead=True))

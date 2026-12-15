"""Short arcade-only Zero Gravity sequence; affects only a confirmed, unblocked hit."""
from player import S_AIRHIT
from settings import GROUND_Y

def mark(a,d,info):
 if a.data.id!='uraraka' or not a.move or info is not a.move or d.state!=S_AIRHIT or d.health<=0:return
 from characters.uraraka import spec
 _,k,_=spec(a.move.slot)
 if k not in ('touch','dash_touch','lift','final','quake'):return
 duration={'touch':23,'dash_touch':28,'lift':57,'final':84,'quake':37}[k]
 d.uraraka_gravity=(duration,duration,k)
 d.vx=0;d.push=0

def advance(match):
 for d in match.fighters:
  state=getattr(d,'uraraka_gravity',None)
  if not state:continue
  if d.state!=S_AIRHIT or d.health<=0:
   d.uraraka_gravity=None;continue
  if d.hitstop>0:continue
  left,total,k=state;elapsed=total-left
  peak={'touch':74,'dash_touch':95,'lift':235,'final':395,'quake':135}[k]
  rise=max(8,int(total*.55));d.vx=d.push=0
  if elapsed<rise:
   q=(elapsed+1)/rise;d.alt=max(d.alt,peak*(1-(1-q)**2));d.vy=0
  else:
   d.alt=max(d.alt,peak);d.vy=0
  if left<=1:
   d.uraraka_gravity=None;d.uraraka_fall=35;d.vy=-620 if k in ('lift','final','quake') else -260
  else:d.uraraka_gravity=(left-1,total,k)
 for d in match.fighters:
  t=getattr(d,'uraraka_fall',0)
  if not t:continue
  if d.alt<=0:
   match.events.append(dict(type='hit',x=d.x,y=GROUND_Y-4,dir=1,strength='heavy',shake=.85,flash=False,dead=False));d.uraraka_landing=20;d.uraraka_fall=0
  else:d.uraraka_fall=t-1
 for d in match.fighters:
  if getattr(d,'uraraka_landing',0)>0:d.uraraka_landing-=1

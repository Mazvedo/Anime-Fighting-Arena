"""Persistent arcade summon stream. World-space projectiles use normal combat rules."""
from settings import GROUND_Y
from attacks import Projectile, ProjectileData
PREFIX='eren_video:colossal:'
INTERVAL=78
GROUP_SIZE=3
GROUP_SPACING=132
COLOSSAL_SCALE=1.30
COLOSSAL_SIZE=(102,307)

def is_founder(f):
 return f.data.id=='eren' and f.data.rig.get('eren_form',0)==2

def reset(f):
 f.eren_rumbling=False;f.eren_wave_tick=0;f.eren_anchor=None;f.eren_direction=1

def locked_update(f,ctrl,match):
 # The stationary form can be damaged, but cannot move or use other actions.
 if f.eren_anchor is None:f.eren_anchor=f.x;f.eren_direction=f.facing
 f.x=f.eren_anchor;f.alt=f.vx=f.vy=f.push=0.;f.facing=f.eren_direction
 f.t+=1;f.ki_charging=False;f.crouching=False;f.holding_back=False;f.buffer.clear();f.dash_req=None
 f.hitstop=max(0,f.hitstop-1);f.lag=max(0,f.lag-1)
 if f.health>0 and match.phase=='fight':
  f.state='ground';f.move=None;f.move_f=-1;f.move_t=0
  if 'ult' in ctrl.pressed and not f.eren_rumbling:
   f.eren_rumbling=True;f.eren_wave_tick=0

def advance(match,ko=False):
 for f in match.fighters:
  if not is_founder(f):continue
  active=not ko and match.phase=='fight' and f.health>0 and any(o.health>0 for o in match.opponents(f)) and f.eren_rumbling
  if not active:
   f.eren_rumbling=False
   for p in match.projectiles:
    if p.owner is f and p.data.name.startswith(PREFIX):p.dead=True
   continue
  if f.eren_wave_tick%INTERVAL==0:
   # Three per flank. Each group marches through the arena in its own direction.
   for d in (1,-1):
    for j in range(GROUP_SIZE):
     offset=-55+j*GROUP_SPACING
     x=offset if d>0 else match.stage.width-offset
     pd=ProjectileData(PREFIX+'marcha',damage=135,speed=210,size=COLOSSAL_SIZE,spawn=(0,0),lifetime=int((match.stage.width+200)/4)+60,power=6,colors=((238,212,168),(174,73,56)),hitstun=16,blockstun=12,knockback=45,block_knockback=15,hitstop=0,rehit=900,spark='heavy',scaling_floor=.7)
     match.projectiles.append(Projectile(f,pd,x,GROUND_Y-COLOSSAL_SIZE[1]/2,d))
  f.eren_wave_tick+=1

def restore_anchors(match):
 for f in match.fighters:
  if is_founder(f) and f.eren_anchor is not None:
   f.x=f.eren_anchor;f.alt=f.vx=f.vy=f.push=0.;f.facing=f.eren_direction

def stop(match):
 for f in match.fighters:
  if is_founder(f):f.eren_rumbling=False
 match.projectiles=[p for p in match.projectiles if not p.data.name.startswith(PREFIX)]

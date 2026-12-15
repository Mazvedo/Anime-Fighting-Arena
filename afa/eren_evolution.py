"""Switch between Eren's human and Attack Titan kits without changing health."""
from settings import KI_PER_BAR
COST=3*KI_PER_BAR
DURATION=144

def begin(f):
 source=int(f.data.rig.get('eren_form',0));target=min(2,source+1);f.energy-=COST
 f.eren_source=source
 f.eren_target=target;f.eren_transform_t=0;f.state='eren_transform';f.state_t=0
 f.vx=f.vy=f.push=0.;f.move=None;f.move_f=-1;f.move_t=0;f.crouching=False;f.ki_charging=False;f.buffer.clear();f.dash_req=None

def advance(f):
 f.eren_transform_t+=1;f.state_t+=1
 if f.eren_transform_t>=DURATION:
  from characters import load_character
  f.data=load_character('eren',form=f.eren_target);f.state='ground';
  if f.eren_target==2:
   from eren_rumbling import reset
   reset(f);f.eren_anchor=f.x;f.eren_direction=f.facing
  f.state_t=0;f.buffer.clear();f.dash_req=None;f.vx=f.vy=f.push=0.

def pose(f):
 from characters.eren import BASE
 from sprites import full,lerp_pose
 u=f.eren_transform_t/DURATION;target=f.eren_target;a=full(BASE);b=full(dict(BASE,lean=19,hip=(0,7),arm_f=(48,155),arm_b=(35,140)));c=full(dict(BASE,lean=-9,arm_f=(57,94),arm_b=(-62,62)))
 if u<.38:p=lerp_pose(a,b,min(1,u/.22))
 else:p=lerp_pose(c,a,max(0,min(1,(u-.65)/.35)))
 p['eren_form']=target if u>=.43 else f.eren_source;p['coat_wind']=17*(1-u);return p

def fighter_frame(f):
 import sprites,pygame
 from characters.eren import pose_at
 rig=f.data.rig;cw=sprites.clip_canvas_width(rig);name,t,u=f.anim_info() if f.state!='eren_transform' else ('idle',0,0)
 if f.state=='eren_transform':p=pose(f)
 elif f.state=='attack' and f.move:p=pose_at(f.move.slot,u,f.move,rig['eren_form'])
 elif name=='idle':p=sprites.character_idle_poses(f.data,12)[(t//5)%12]
 elif name in ('walk_f','walk_b'):p=sprites.sample(sprites._walk_poses(),max(0,min(1,u)))
 elif name=='getup':p=sprites.sample(sprites.GETUP,max(0,min(1,u)))
 elif name=='win':p=sprites.sample(f.data.poses['win'],min(1,t/32))
 elif name=='intro':p=sprites.sample(f.data.poses['intro'],min(1,max(0,u)))
 else:p=sprites.full(sprites.STATIC.get(name,{}))
 if p.get("eren_form",rig.get("eren_form",0))==2:
  cw=1000
  return sprites.render_pose(rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
 im=sprites.render_pose(rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY));return pygame.transform.flip(im,True,False) if f.facing<0 else im

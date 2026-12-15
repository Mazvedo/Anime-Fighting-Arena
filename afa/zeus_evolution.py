"""Round-local Adamas transformation, using the shared cinematic freeze."""
import math
from settings import KI_PER_BAR
COST=3*KI_PER_BAR
DURATION=108

def begin(f):
 f.energy-=COST;f.zeus_transform_t=0;f.state='zeus_transform';f.state_t=0;f.vx=f.vy=f.push=0.;f.move=None;f.move_f=-1;f.move_t=0;f.crouching=False;f.ki_charging=False;f.buffer.clear();f.dash_req=None

def advance(f):
 f.zeus_transform_t+=1;f.state_t+=1
 if f.zeus_transform_t>=DURATION:
  from characters import load_character
  f.data=load_character('zeus',1);f.state='ground';f.state_t=0;f.buffer.clear();f.dash_req=None;f.vx=f.vy=f.push=0.

def fighter_frame(f):
 import sprites,pygame
 from characters.zeus import BASE,pose_at
 rig=f.data.rig;form=rig['zeus_form'];cw=sprites.clip_canvas_width(rig)
 if f.state=='zeus_transform':
  u=f.zeus_transform_t/DURATION;q=math.sin(math.pi*u);p=sprites.full(dict(BASE,lean=14*q,head=(0,4*q),arm_f=(28+48*q,130),arm_b=(-35-25*q,85),zeus_form=float(u>=.56),zeus_phase=u*math.tau*4))
 else:
  name,t,u=f.anim_info()
  if f.state=='attack' and f.move:
   m=f.move;tt=max(0,f.move_f)
   if m.projectile:u=tt/max(1,m.startup)/3 if tt<m.startup else 1/3+2/3*min(1,(tt-m.startup)/max(1,m.total-m.startup))
   p=pose_at(m.slot,u,m,form)
  elif name=='idle':p=sprites.character_idle_poses(f.data,12)[(t//5)%12]
  elif name in ('walk_f','walk_b'):p=sprites.sample(sprites._walk_poses(),max(0,min(1,u)))
  elif name=='getup':p=sprites.sample(sprites.GETUP,u)
  elif name in ('intro','win'):p=sprites.sample(f.data.poses[name],u if name=='intro' else min(1,t/40))
  else:p=sprites.full(sprites.STATIC.get(name,{}))
  p['zeus_phase']=t*.16
 im=sprites.render_pose(rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY));return pygame.transform.flip(im,True,False) if f.facing<0 else im

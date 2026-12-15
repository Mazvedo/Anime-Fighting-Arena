"""One Escanor slot; day form and a timed The One mode."""
from settings import KI_PER_BAR
COST=3*KI_PER_BAR
DURATION=144
ONE_TICKS=900

def begin(f):
 f.energy-=COST;f.escanor_transform_t=0;f.state='escanor_transform';f.state_t=0;f.vx=f.vy=f.push=0.;f.move=None;f.move_f=-1;f.move_t=0;f.crouching=False;f.ki_charging=False;f.buffer.clear();f.dash_req=None

def advance(f):
 f.escanor_transform_t+=1;f.state_t+=1
 if f.escanor_transform_t>=DURATION:
  from characters import load_character
  f.data=load_character('escanor',1);f.escanor_one_ticks=ONE_TICKS;f.state='ground';f.state_t=0;f.buffer.clear();f.dash_req=None;f.vx=f.vy=f.push=0.

def tick(f):
 if not f.data.rig.get('escanor_form'):return
 f.escanor_one_ticks=max(0,getattr(f,'escanor_one_ticks',ONE_TICKS)-1)
 if f.escanor_one_ticks==0 and f.state=='ground' and f.alt<=0:
  from characters import load_character
  f.data=load_character('escanor');f.buffer.clear();f.dash_req=None

def fighter_frame(f):
 import sprites,pygame,math
 from characters.escanor import BASE,pose_at,intro_pose
 rig=f.data.rig;cw=sprites.clip_canvas_width(rig);form=rig['escanor_form']
 if f.state=='escanor_transform':
  u=max(0,min(1,f.escanor_transform_t/DURATION));p=sprites.full(dict(BASE,lean=-8*math.sin(math.pi*u),arm_f=(35+60*math.sin(math.pi*u),155),arm_b=(-25-25*math.sin(math.pi*u),125),escanor_form=int(u>=.49)))
 else:
  name,t,u=f.anim_info()
  if f.state=='attack' and f.move:p=pose_at(f.move.slot,u,f.move,form)
  elif name=='idle':p=sprites.character_idle_poses(f.data,12)[(t//5)%12]
  elif name in ('walk_f','walk_b'):p=sprites.sample(sprites._walk_poses(),max(0,min(1,u)))
  elif name=='getup':p=sprites.sample(sprites.GETUP,u)
  elif name=='intro':p=sprites.full(BASE) # cinematic Director handles weak entrance
  elif name=='win':p=sprites.sample(f.data.poses[name],min(1,t/40))
  else:p=sprites.full(sprites.STATIC.get(name,{}))
  p['escanor_form']=form
 im=sprites.render_pose(rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY));return pygame.transform.flip(im,True,False) if f.facing<0 else im

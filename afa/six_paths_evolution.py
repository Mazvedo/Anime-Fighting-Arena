from settings import KI_PER_BAR
COST=3*KI_PER_BAR
DURATION=90

def begin(f):
 f.energy-=COST;f.six_transform_t=0;f.state='six_transform';f.state_t=0;f.vx=f.vy=f.push=0.;f.move=None;f.move_f=-1;f.move_t=0;f.crouching=False;f.ki_charging=False;f.buffer.clear();f.dash_req=None

def advance(f):
 f.six_transform_t+=1;f.state_t+=1
 if f.six_transform_t>=DURATION:
  from characters import load_character
  f.data=load_character('naruto_six_paths',1);f.state='ground';f.state_t=0;f.buffer.clear();f.dash_req=None;f.vx=f.vy=f.push=0.

def fighter_frame(f):
 import sprites,pygame,math
 from characters.naruto_six_paths import BASE,pose_at
 rig=f.data.rig;cw=sprites.clip_canvas_width(rig)
 if f.state=='six_transform':
  u=f.six_transform_t/DURATION;p=dict(BASE,arm_f=(60,145),arm_b=(45,145),six_phase=f.six_transform_t);rig=dict(rig,six_form=int(u>=.5))
 else:
  name,t,u=f.anim_info()
  if f.state=='attack' and f.move:p=pose_at(f.move.slot,u,f.move,rig['six_form'])
  elif name=='idle':p=sprites.character_idle_poses(f.data,8)[(t//5)%8]
  elif name in ('walk_f','walk_b'):p=sprites.sample(sprites._walk_poses(),max(0,min(1,u)))
  elif name=='getup':p=sprites.sample(sprites.GETUP,u)
  elif name in ('win','intro'):p=sprites.sample(f.data.poses[name],min(1,t/40))
  else:p=sprites.full(sprites.STATIC.get(name,{}))
  p=dict(p,six_phase=f.t if f.state!='attack' else f.move_f)
  if f.state!='attack':p['six_kind']=name
 im=sprites.render_pose(rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY));return pygame.transform.flip(im,True,False) if f.facing<0 else im

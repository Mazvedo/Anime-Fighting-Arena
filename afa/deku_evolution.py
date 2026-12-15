from settings import KI_PER_BAR
COST=3*KI_PER_BAR
DURATION=90

def begin(f):
 f.energy-=COST;f.deku_transform_t=0;f.state='deku_transform';f.state_t=0;f.vx=f.vy=f.push=0.;f.move=None;f.move_f=-1;f.move_t=0;f.crouching=False;f.ki_charging=False;f.buffer.clear();f.dash_req=None

def advance(f):
 f.deku_transform_t+=1;f.state_t+=1
 if f.deku_transform_t>=DURATION:
  from characters import load_character
  f.data=load_character('deku',min(1,f.data.rig['deku_form']+1));f.state='ground';f.state_t=0;f.buffer.clear();f.dash_req=None;f.vx=f.vy=f.push=0.

def fighter_frame(f):
 import sprites,pygame,math
 from characters.deku import BASE,pose_at
 from player import phase_u
 rig=f.data.rig;form=rig['deku_form'];cw=sprites.clip_canvas_width(rig)
 if f.state=='deku_transform':
  u=f.deku_transform_t/DURATION;p=dict(BASE,lean=-8*math.sin(math.pi*u),arm_f=(38,155),arm_b=(-31,120),deku_phase=u*math.tau*3,deku_form=1 if u>=.5 else form)
 else:
  name,t,u=f.anim_info()
  if f.state=='attack' and f.move:
   m=f.move;tt=max(0,f.move_f);u=phase_u(m,tt)
   if m.projectile and tt>=m.startup:
    hold=max(1,min(m.projectile.lifetime,m.total-m.startup-8));a=tt-m.startup
    u=1/3+a/hold/3 if a<hold else 2/3+min(1,(a-hold)/max(1,m.total-m.startup-hold))/3
   p=pose_at(m.slot,u,m,form)
  elif name=='idle':p=sprites.character_idle_poses(f.data,12)[(t//5)%12]
  elif name in ('walk_f','walk_b'):
   p=sprites.sample(sprites._walk_poses(),max(0,min(1,u)));p['lean']=22 if name=='walk_f' else -5
   if name=='walk_f':
    w=math.sin(u*math.tau);p.update(arm_f=(25+35*w,116),arm_b=(25-35*w,116))
  elif name=='getup':p=sprites.sample(sprites.GETUP,u)
  elif name in ('win','intro'):p=sprites.sample(f.data.poses[name],min(1,t/40))
  else:p=sprites.full(sprites.STATIC.get(name,{}))
  if f.state!='attack':p=dict(p,deku_phase=f.t*.13)
 im=sprites.render_pose(rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY));return pygame.transform.flip(im,True,False) if f.facing<0 else im

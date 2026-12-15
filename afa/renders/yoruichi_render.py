"""Golden lightning, speed trails and Shunko cinematic effects."""
import math,random,pygame
from characters.yoruichi import spec,pose_at,PROJ
from renders.sakura_render import line,poly,circle,ellipse,dust
from settings import GROUND_Y
GOLD=(255,208,29);AMBER=(238,140,14);WHITE=(255,255,224)
def bolt(s,points,t,width=3,seed=0):
 rng=random.Random(int(t//3)*101+seed);pts=[points[0]]
 for a,b in zip(points,points[1:]):
  dx=b[0]-a[0];dy=b[1]-a[1];L=max(1,math.hypot(dx,dy));nx,ny=-dy/L,dx/L
  for j in range(1,7):
   q=j/7;v=rng.uniform(-1,1)*min(13,L*.13)*math.sin(math.pi*q);pts.append((a[0]+dx*q+nx*v,a[1]+dy*q+ny*v))
  pts.append(b)
 for a,b in zip(pts,pts[1:]):line(s,(255,168,13,110),a,b,width*3);line(s,GOLD,a,b,width+2);line(s,WHITE,a,b,max(1,width*.45))
def ring(s,x,y,r,t,tilt=.40):
 pts=[(x+math.cos(i*math.tau/60)*r,y+math.sin(i*math.tau/60)*r*tilt) for i in range(61)]
 for a,b in zip(pts,pts[1:]):line(s,(255,151,10,145),a,b,7);line(s,GOLD,a,b,4);line(s,WHITE,a,b,1)
 for i in range(5):
  a=t*.12+i*math.tau/5;px=x+math.cos(a)*r;py=y+math.sin(a)*r*tilt;circle(s,WHITE,px,py,3)
def aura(s,x,y,r,t):
 for j in range(7):
  a=j*math.tau/7+t*.09;dx,dy=math.cos(a),math.sin(a);nx,ny=-dy,dx
  bolt(s,[(x+dx*r*.4,y+dy*r*.5),(x+dx*r*.82+nx*9,y+dy*r*1.02+ny*9),(x+dx*r*1.23,y+dy*r*1.25)],t,2,j)
 for j in range(20):
  a=j*2.39;v=(j*13+t*3)%100/100;circle(s,(255,225,91,210),x+math.cos(a)*r*(.45+v*.8),y+math.sin(a)*r*(.45+v*.8),1+j%3)
def wave(s,x,y,r,t):
 for j in range(6):
  a=j*math.tau/6+t*.13;pts=[]
  for i in range(17):
   b=a+i*.095;rr=r*(.85+i*.014);pts.append((x+math.cos(b)*rr,y+math.sin(b)*rr*.66))
  for p,q in zip(pts,pts[1:]):line(s,AMBER,p,q,5);line(s,GOLD,p,q,3);line(s,WHITE,p,q,1)
def trails(s,x,y,t,d=1):
 for j in range(15):
  yy=y+(j-7)*4;L=30+(j*17+t*8)%75;line(s,(255,186,26,155),(x-d*L,yy),(x+d*12,yy),3);line(s,WHITE,(x-d*L*.7,yy),(x,yy),1)
def effect(s,k,x,y,w,h,t,d=1):
 r=min(w,h)*.47
 if k=='orb':
  for f,c in ((1.0,(255,155,16,95)),(.78,GOLD),(.56,(255,239,91)),(.40,WHITE)):circle(s,c,x,y,r*f)
  aura(s,x,y,r,t);trails(s,x-d*r*.4,y,t,d)
 elif k in ('pillar','catpillar'):
  top=max(0,y-h*1.35);bottom=y+h*.25
  for j in range(3 if k=='pillar' else 5):
   px=x+(j-(1 if k=='pillar' else 2))*r*.24;bolt(s,[(px+math.sin(j)*18,top),(px+math.cos(j)*17,y-h*.3),(px,bottom)],t,5 if j==1 else 3,j)
  ring(s,x,bottom,r*1.2,t,.23);dust(s,x,bottom,r*.8,t);circle(s,WHITE,x,y,r*.20)
 elif k=='ring':
  ring(s,x,y,r,t,.86);ring(s,x,y,r*.78,t+6,.7);aura(s,x,y,r*.8,t)
 elif k in ('storm','cinema','cat'):
  aura(s,x,y,r,t);wave(s,x,y,r,t);ring(s,x,y+r*.4,r*1.1,t,.3)
  for j in range(6 if k!='cat' else 10):
   a=j*math.tau/(6 if k!='cat' else 10)+t*.12;bolt(s,[(x+math.cos(a)*r*.22,y+math.sin(a)*r*.22),(x+math.cos(a+.3)*r*.65,y+math.sin(a+.3)*r*.65),(x+math.cos(a)*r*1.3,y+math.sin(a)*r*1.2)],t,3,j)
  if k in ('cinema','cat'):circle(s,(255,239,129,180),x,y,r*.38);circle(s,WHITE,x,y,r*.18)
 else:wave(s,x,y,r,t);trails(s,x,y,t,d)
def frame(data,slot,u):
 import sprites
 m=data.moves[slot];k=spec(slot)[1];p=pose_at(slot,u,m);cw=sprites.clip_canvas_width(data.rig);g=sprites.GY;c=cw//2;t=u*m.total
 body=sprites.render_pose(data.rig,p,canvas=(cw,sprites.CH),anchor=(c,g));out=pygame.Surface(body.get_size(),pygame.SRCALPHA)
 if k in ('rush','dash','cat','cinema') and .12<u<.92:
  for j in range(4,0,-1):ghost=body.copy();ghost.set_alpha(20+(4-j)*18);out.blit(ghost,(-j*16,0))
  trails(out,c,g-44,t)
 if k in PROJ or k in ('rush','dash'):
  if .08<u<.95:aura(out,c,g-47,44+8*math.sin(u*math.pi),t)
  if k in ('cat','catpillar'):ring(out,c,g-4,44,t,.22)
 out.blit(body,(0,0))
 if .27<u<.88:
  if k=='orb':effect(out,'orb',c+38,g-52,35,35,t)
  elif k in ('rush','dash','kick','spin','rise','drop','cross','punch','sweep'):wave(out,c+24,g-43,34,t)
  elif k in ('cat','cinema','catpillar'):bolt(out,[(c-30,g-85),(c+10,g-45),(c+62,g-30)],t,3,3)
 return out
def dash_frame(data,t,back=False):
 import sprites
 cw=sprites.clip_canvas_width(data.rig);g=sprites.GY;p=dict(data.poses['idle'][0],lean=-18 if back else 48,arm_f=(-40,35),arm_b=(-52,40),leg_f=(50,-28),leg_b=(-48,-22),hair_wind=22)
 body=sprites.render_pose(data.rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,g));out=pygame.Surface(body.get_size(),pygame.SRCALPHA)
 for j in range(4,0,-1):ghost=body.copy();ghost.set_alpha(20+(4-j)*18);out.blit(ghost,(j*14 if back else -j*14,0))
 trails(out,cw//2,g-40,t,-1 if back else 1);out.blit(body,(0,0));return out
def projectile(s,p,cam,t):
 if not p.data.name.startswith('yoruichi_video:'):return False
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(l,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(l,(0,0));return True
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='yoruichi' or f.state!='attack' or not f.move:continue
  k=spec(f.move.slot)[1]
  if k not in ('cinema','cat','catpillar'):continue
  w,h=s.get_size();t=f.move_f;l=pygame.Surface((w,h),pygame.SRCALPHA)
  if t<f.move.startup:
   l.fill((17,8,28,225))
   for j in range(34):
    yy=(j*13)%h;xx=(j*71+t*21)%w;length=60+(j*37)%240;line(l,(160+j%3*34,74+j%4*27,15,160),(xx-length,yy),(xx,yy),2+j%3);line(l,(255,220,105,200),(xx-length*.72,yy),(xx,yy),1)
  else:
   l.fill((27,19,9,70))
   for j in range(20):
    xx=(j*71+t*2)%w;yy=(j*39-t*3)%h;circle(l,(255,216,70,160),xx,yy,1+j%2)
  s.blit(l,(0,0));break

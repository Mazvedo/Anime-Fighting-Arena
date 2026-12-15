"""Procedural Shun Shun Rikka: luminous triangles, cyan containment and dual cinematic."""
import math,pygame
from characters.orihime import spec,pose_at,PROJ
from renders.sakura_render import line,poly,circle,ellipse
GOLD=(255,173,31);AMBER=(255,221,95);WHITE=(255,255,232);BLUE=(95,212,255);CYAN=(208,248,255);GREEN=(65,255,143);PINK=(255,96,194)
def arc(s,x,y,rx,ry,a,b,col,w=2):
 pts=[(x+rx*math.cos(a+(b-a)*i/32),y+ry*math.sin(a+(b-a)*i/32)) for i in range(33)]
 for p,q in zip(pts,pts[1:]):line(s,col,p,q,w)
def spark(s,x,y,r,t,col=GOLD,n=20):
 for j in range(n):
  a=j*2.399+t*.025;f=((j*37+t*3)%100)/100;px=x+math.cos(a)*r*f;py=y+math.sin(a)*r*f
  line(s,col,(px,py),(px+math.cos(a)*(3+f*9),py+math.sin(a)*(3+f*9)),2);circle(s,WHITE,px,py,1)
def triangle(s,x,y,w,h,t,d=1):
 pts=[(x-d*w*.1,y-h*.5),(x+d*w*.48,y+h*.38),(x-d*w*.48,y+h*.38)]
 poly(s,(255,196,51,65),pts)
 for a,b in zip(pts,pts[1:]+pts[:1]):
  line(s,(255,156,25,170),a,b,10);line(s,AMBER,a,b,5);line(s,WHITE,a,b,1)
 for j in range(3):
  a=pts[j];circle(s,GOLD,*a,4);circle(s,WHITE,*a,2)
 for j in range(6):
  f=(j+1)/7;xx=x+math.sin(t*.12+j*2)*w*.25;yy=y-h*.37+f*h*.68;line(s,(255,239,150,145),(xx-5,yy),(xx+5,yy),1)
def burst(s,x,y,r,t,col=GOLD):
 for j in range(16):
  a=j*math.tau/16;v=r*(.55+.45*abs(math.sin(j*3+t*.2)))
  poly(s,col,[(x+math.cos(a-.14)*r*.25,y+math.sin(a-.14)*r*.25),(x+math.cos(a)*v,y+math.sin(a)*v),(x+math.cos(a+.14)*r*.25,y+math.sin(a+.14)*r*.25)])
 circle(s,AMBER,x,y,r*.30);circle(s,WHITE,x,y,r*.16);spark(s,x,y,r,t,col)
def effect(s,k,x,y,w,h,t,d=1):
 f=max(.14,min(1,(t+3)/10));r=min(w,h)*.5*f
 if k=='blade':
  for j in range(4):
   xx=x-d*j*8;poly(s,(255,170+j*18,35+j*32,150+j*25),[(xx-d*9,y-h*.46*f),(xx+d*8,y),(xx-d*9,y+h*.46*f),(xx-d*3,y)])
  line(s,WHITE,(x,y-h*.42*f),(x+d*5,y+h*.36*f),2);spark(s,x,y,r,t)
 elif k in ('shield','reflect'):
  triangle(s,x,y,w*f,h*f,t,d);spark(s,x,y,h*.52,t,AMBER)
  if k=='reflect':
   for j in range(3):arc(s,x+d*10,y,w*.55+j*11,h*.46,-1.3,1.3,GOLD if j%2==0 else AMBER,4)
   if t>9:burst(s,x+d*w*.36,y,r*.8,t)
 elif k=='bubble':
  circle(s,(100,192,240,65),x,y,r);circle(s,(183,241,255,180),x,y,r,5);circle(s,CYAN,x,y,r-4,2)
  for j in range(4):arc(s,x,y,r*(.72+j*.05),r*(.42+j*.12),t*.1+j*1.6,t*.1+j*1.6+3,BLUE if j%2 else CYAN,2)
  spark(s,x,y,r,t,CYAN,18)
 elif k=='spiral':
  for j in range(6):
   a=t*.15+j*math.tau/6;arc(s,x,y,r*(.55+j*.08),h*.46*f,a,a+2.4,GREEN if j%2==0 else PINK,7);arc(s,x,y,r*(.55+j*.08),h*.46*f,a+.15,a+2.1,WHITE,1)
  spark(s,x,y,r,t,GREEN);spark(s,x,y,r,t+21,PINK);circle(s,WHITE,x,y,5+3*math.sin(t*.2))
 elif k in ('beam','pillar','duo'):
  if k=='beam':
   for j in range(4):
    hh=h*(.48-j*.095)*f;poly(s,(GOLD,AMBER,(255,244,161),WHITE)[j],[(x-w*.50,y+hh*.4),(x-w*.4,y-hh),(x+w*.5,y-hh*.65),(x+w*.5,y+hh*.7)])
   spark(s,x,y,w*.45,t,GOLD,32)
  elif k=='pillar':
   for j in range(5):
    xx=x+(j-2)*w*.18;top=y+h*.38-h*f*(.7+.3*abs(math.sin(t*.16+j)));ww=8+j%2*5;poly(s,GOLD,[(xx-ww*2,y+h*.38),(xx-ww,top+20),(xx,top),(xx+ww,top+15),(xx+ww*2,y+h*.38)]);line(s,WHITE,(xx,y+h*.38),(xx,top+5),4)
   ellipse(s,AMBER,x,y+h*.38,w*.47,10,2);spark(s,x,y,r,t)
  else:
   triangle(s,x-d*w*.20,y,w*.55,h*.8,t,d)
   a=(x-w*.5,y+h*.5);b=(x+w*.26,y-h*.55)
   for col,ww in ((GOLD,48),(AMBER,29),((255,248,187),17),(WHITE,8)):line(s,col,a,b,ww*f)
   burst(s,x,y,r*.95,t);spark(s,x,y,w*.62,t,GOLD,40)
 else:burst(s,x,y,r,t)
def frame(data,slot,u):
 import sprites
 m=data.moves[slot];k=spec(slot)[1];p=pose_at(slot,u,m);cw=sprites.clip_canvas_width(data.rig);g=sprites.GY;c=cw//2;t=u*m.total
 body=sprites.render_pose(data.rig,p,canvas=(cw,sprites.CH),anchor=(c,g));out=pygame.Surface(body.get_size(),pygame.SRCALPHA)
 if k in ('dash','rush') and .12<u<.84:
  for j in range(3,0,-1):ghost=body.copy();ghost.set_alpha(25+(3-j)*25);out.blit(ghost,(-j*15,0))
 if k in PROJ and .10<u<.8:
  for j in range(3):arc(out,c,g-7,35+j*5,7+j*2,0,math.tau,(GOLD,AMBER,WHITE)[j],2)
  spark(out,c,g-40,40,t,AMBER)
 if k=='duo' and .18<u<.75:
  from characters import load_character
  ichigo=load_character('ichigo_tybw');ally=sprites.render_pose(ichigo.rig,sprites.full(ichigo.poses['idle'][0]),canvas=(cw,sprites.CH),anchor=(c-55,g));out.blit(ally,(0,0))
 out.blit(body,(0,0))
 if .28<u<.83:
  if k in PROJ:
   # Local summon animation only; the separate projectile is drawn at its real collision position.
   if k in ('shield','reflect','duo'):triangle(out,c+35,g-44,34,85,t);spark(out,c+35,g-44,38,t)
   else:spark(out,c+28,g-45,22,t,GREEN if k=='spiral' else AMBER,12)
  else:burst(out,c+25,g-40,22 if k in ('rush','rise') else 12,t)
 return out
def dash_frame(data,t,back=False):
 import sprites
 cw=sprites.clip_canvas_width(data.rig);g=sprites.GY;p=dict(data.poses['idle'][0],lean=-14 if back else 35,arm_f=(-35,35),arm_b=(-25,32),leg_f=(46,-26),leg_b=(-40,-20),hair_wind=18)
 body=sprites.render_pose(data.rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,g));out=pygame.Surface(body.get_size(),pygame.SRCALPHA)
 for j in range(3,0,-1):ghost=body.copy();ghost.set_alpha(25+(3-j)*22);out.blit(ghost,(j*16 if back else -j*16,0))
 out.blit(body,(0,0));return out
def projectile(s,p,cam,t):
 if not p.data.name.startswith('orihime_video:'):return False
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(l,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(l,(0,0));return True
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='orihime' or f.state!='attack' or not f.move or spec(f.move.slot)[1]!='duo':continue
  w,h=s.get_size();t=f.move_f;l=pygame.Surface((w,h),pygame.SRCALPHA)
  if t<f.move.startup:
   l.fill((5,3,6,245))
   for j in range(24):
    yy=(j*23)%h;xx=(j*137+t*21)%w;length=85+(j*47)%330;line(l,(215,98,12,150),(xx-length,yy),(xx,yy),3+j%3);line(l,(255,190,63,190),(xx-length*.8,yy),(xx,yy),1)
   if t>f.move.startup*.45:triangle(l,w*.60,h*.53,w*.19,h*.70,t)
  else:
   l.fill((95,43,4,100));spark(l,w*.5,h*.5,min(w,h)*.65,t,AMBER,46)
  s.blit(l,(0,0));break

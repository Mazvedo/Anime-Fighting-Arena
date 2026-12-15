"""Stylized hot flame jets, orange flood and blue-white Plus Ultra finale."""
import math,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _line,_poly,_ring,_pt
HOT=((170,38,12),(255,76,7),(255,151,19),(255,223,72),(255,255,202))
BLUE=((43,62,191),(40,125,255),(62,213,255),(172,246,255),(252,255,255))
def tongue(s,x,y,dx,dy,length,width,t,seed=0,pal=HOT):
 n=max(.01,math.hypot(dx,dy));ux,uy=dx/n,dy/n;nx,ny=-uy,ux
 for j,col in enumerate(pal):
  top=[];bottom=[];m=(1-j*.18);l=length*(1-j*.075)
  for i in range(24):
   q=i/23;env=(.24+.90*math.sin(math.pi*q)**.63)*(1-q**5);off=width*.28*math.sin(q*17-t*.26+seed)*math.sin(math.pi*q);w=width*m*env*(.73+.27*math.sin(q*45-t*.5+seed)**2)
   top.append((x+ux*q*l+nx*(off+w),y+uy*q*l+ny*(off+w)));bottom.append((x+ux*q*l+nx*(off-w),y+uy*q*l+ny*(off-w)))
  _poly(s,col,top+bottom[::-1])
def burst(s,x,y,r,t,pal=HOT,seed=0):
 for j in range(9):
  a=j*math.tau/9+math.sin(t*.11+j)*.35;rad=r*(.7+.25*math.sin(t*.19+j)**2);tongue(s,x,y,math.cos(a),math.sin(a),rad,r*.16,t,j+seed,pal)
 pygame.draw.circle(s,pal[-1],_pt((x,y)),max(1,round(r*.22)))
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);grow=max(.13,min(1,(t+1)/7));fade=max(0,min(1,(t+1)/4,(life-t+1)/9));pal=BLUE if k=='bluefinal' else HOT;start=x-d*w/2;floor=y+h*.43
 if k=='spider':
  for j in range(5):
   dy=(j-2)*.14;yy=y+(j-2)*5;tongue(l,start,yy,d,dy,w*grow,h*.046,t,j,pal)
   for q in range(3):_line(l,(*pal[-1],190),(start+d*w*(.18+q*.25),yy+dy*w*(.18+q*.25)),(start+d*w*(.28+q*.25),yy+dy*w*(.28+q*.25)),2)
 elif k in ('jet','jetdash','lance'):
  for j in range(4):tongue(l,start,y+(j-1.5)*h*.09,d,(j-1.5)*.11,w*grow*(.9+j%2*.10),h*(.18 if k=='lance' else .25),t,j,pal)
  if k=='jetdash':burst(l,start+d*w*.62,y,35*grow,t,pal)
 elif k in ('prominence','bluefinal'):
  # Broad central stream and separate expanding tongues. Blue finale tilts upward.
  angle=-.30 if k=='bluefinal' else 0
  for j in range(9):
   off=(j-4)*h*.075;tongue(l,start,y+off,d,angle+(j-4)*.045,w*grow*(.92+j%3*.04),h*(.13+j%3*.035),t,j,pal)
  tongue(l,start,y,d,angle,w*grow,h*.25,t,10,pal)
  for j in range(3):
   xx=start+d*w*(.18+j*.24);yy=y+angle*w*(.18+j*.24);_ring(l,(*pal[-1],120),xx,yy,12+j*6,h*.18+j*5,t*.12,2)
  burst(l,start+d*w*.05,y,25+12*grow,t,pal)
 elif k in ('pillar','wall','inferno','groundfire'):
  n=7 if k in ('wall','inferno','groundfire') else 4
  for j in range(n):
   xx=x+(j-(n-1)/2)*w/(n+1);hh=(h*.75 if k=='groundfire' else h*(.70+.30*math.sin(j*2+t*.17)**2))*grow
   tongue(l,xx,floor,math.sin(j*2+t*.09)*.18,-1,hh,max(8,w/n*.48),t,j,pal)
  for j in range(3):_ring(l,(*pal[3],145),x,floor,w*(.22+j*.09),5+j*4,t*.1,2)
 elif k=='wave':
  for j in range(6):
   xx=start+d*(j+.25)*w/6;tongue(l,xx,floor,d*.55,-1,h*(.78+.2*math.sin(t*.2+j))*grow,w/11,t,j,pal)
  tongue(l,start,y,d,-.08,w*grow,h*.18,t,9,pal)
 # Independent embers and white-hot sparks, not uniform rings.
 for j in range(34):
  q=((j*37+t*3)%103)/103;xx=start+d*w*q;yy=y+math.sin(j*2.4+t*.13)*h*.46;dy=3+j%9
  _line(l,(*pal[2+j%3],190),(xx,yy),(xx-d*(2+j%5),yy-dy),1+j%2)
 l.set_alpha(round(255*fade));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('endeavor:'):return False
 _,k,slot=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='endeavor':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=getattr(f,'state_t',0);m=f.move if f.state=='attack' else None
 charging=getattr(f,'ki_charging',False);dash=f.state=='dash';active=m is not None
 if not (charging or dash or active):return
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if charging:
  for j in range(6):tongue(l,x+(j-2.5)*10,y-4,math.sin(j+t*.1)*.3,-1,52+j%3*18,9,t,j)
  for j in range(3):_ring(l,(255,229,135,170),x,y-3,20+j*10,5+j*3,t*.11,2)
 if dash:tongue(l,x-d*10,y-10,-d,-.17,80,12,t)
 if active:
  from characters.endeavor import spec
  _,k,_=spec(m.slot);tt=f.move_f;pal=BLUE if k=='bluefinal' else HOT
  if m.projectile and tt<m.projectile_frame:
   u=tt/max(1,m.projectile_frame);burst(l,x+d*25,y-54,8+19*u,tt,pal);tongue(l,x-d*8,y-11,-d,-.4,30+42*u,9,tt)
   if k=='jetdash':tongue(l,x-d*12,y-15,-d,-.15,100,13,tt)
  elif not m.projectile and m.startup<=tt<m.startup+m.active:
   if k in ('kick','spin','sweep'):tongue(l,x+d*25,y-31 if k!='sweep' else y-9,d,-.08,54,10,tt)
   elif k=='rise':tongue(l,x+d*20,y-43,d*.3,-1,75,13,tt)
   elif k=='drop':tongue(l,x+d*22,y-53,d,.5,58,12,tt)
   else:tongue(l,x+d*20,y-53,d,0,50,9,tt)
 s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='endeavor' or f.state!='attack' or not f.move or 'ult' not in f.move.slot:continue
  from characters.endeavor import spec
  _,k,_=spec(f.move.slot);t=f.move_f;a=round(150*max(0,min(1,t/12,(f.move.total-t)/17)));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((7,12,35,a) if k=='bluefinal' else (42,13,4,a));s.blit(l,(0,0));break

"""Layered stylized sword trails and red-black Haki, for fictional arcade combat."""
import math,random,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _pt,_poly,_line,_ring
RED=(245,26,43); HOT=(255,100,104); WHITE=(255,248,230); BLACK=(28,5,14)
def bolt(s,a,b,seed,width=3):
 r=random.Random(seed);dx=b[0]-a[0];dy=b[1]-a[1];n=max(1,math.hypot(dx,dy));pts=[a]+[(a[0]+dx*i/7-dy/n*r.uniform(-15,15),a[1]+dy*i/7+dx/n*r.uniform(-15,15)) for i in range(1,7)]+[b]
 for col,w in [((255,8,30,85),width*3),((*BLACK,245),width+2),((*RED,245),width),((*HOT,255),1)]:pygame.draw.lines(s,col,False,[_pt(p) for p in pts],max(1,w))
def crescent(s,x,y,rx,ry,a,d,red=False):
 outer=[];inner=[]
 for i in range(32):
  q=i/31;ang=a+q*2.8;rr=1-.23*math.sin(math.pi*q);outer.append((x+d*rx*math.cos(ang),y+ry*math.sin(ang)));inner.append((x+d*rx*rr*math.cos(ang),y+ry*rr*math.sin(ang)))
 _poly(s,(40,5,20,245) if red else (202,217,236,105),outer+inner[::-1]);_poly(s,(*HOT,240) if red else (*WHITE,245),outer+[ (x+(p[0]-x)*.95,y+(p[1]-y)*.95) for p in outer[::-1]])
 pygame.draw.lines(s,(*WHITE,220),False,[_pt(p) for p in outer],1)
def star(s,x,y,r,t):
 pts=[]
 for i in range(16):
  a=i*math.tau/16+t*.04;q=r*(1 if i%2==0 else .16);pts.append((x+math.cos(a)*q,y+math.sin(a)*q))
 _poly(s,(255,193,65,225),pts);pygame.draw.circle(s,WHITE,_pt((x,y)),max(1,round(r*.17)))
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);u=t/max(1,life);fade=max(0,min(1,(t+1)/3,(life-t+1)/8));r=min(w,h)*.48
 if k in ('wave','divine','finale'):
  for i in range(3):crescent(l,x-d*i*9,y,w*(.5-i*.07),h*(.48-i*.06),-1.45+i*.23,d,True)
  if k!='wave':
   for i in range(8):
    a=i*math.tau/8+t*.025;bolt(l,(x-d*w*.25,y),(x+math.cos(a)*w*.53,y+math.sin(a)*h*.64),i+int(t)//3*9,3+i%2)
   star(l,x+d*w*.2,y,35+18*math.sin(t*.2)**2,t);_ring(l,(255,204,92,230),x+d*w*.2,y,44,28,t*.1,3)
 elif k in ('vortex','cyclone','cross','charge'):
  n=7 if k=='cyclone' else 3
  for i in range(n):
   yy=y+(i-(n-1)/2)*h/(n+1);crescent(l,x+math.sin(t*.19+i)*w*.10,yy,w*.49,h*.24,t*.25+i*1.6,d,True)
   _ring(l,(231,239,255,160),x,yy,w*.44,h*.085,t*.1+i,2)
  star(l,x+d*10,y,25,t);_ring(l,(255,208,80,220),x,y,24,17,t*.15,3)
  if k=='cyclone':
   for i in range(4):bolt(l,(x,y),(x+math.cos(i*1.57)*w*.47,y+math.sin(i*1.57)*h*.48),i+int(t)//4,2)
 elif k=='storm':
  for i in range(12):
   a=i*math.tau/12+t*.019;rr=.6+.4*math.sin(t*.17+i)**2;bolt(l,(x,y),(x+math.cos(a)*w*.51*rr,y+math.sin(a)*h*.57*rr),i+int(t)//3*15,3)
  for i in range(3):_ring(l,(255,35,61,180),x,y,r*(.6+i*.36),r*(.36+i*.20),t*.09,2)
  star(l,x,y,30,t)
 for i in range(26):
  a=i*2.399+t*.03;q=((i*31+t*3)%100)/100;xx=x+math.cos(a)*w*.55*q;yy=y+math.sin(a)*h*.53*q;_line(l,(*HOT,190) if k in ('storm','divine','finale') else (*WHITE,160),(xx,yy),(xx-d*(4+i%9),yy+2),1)
 l.set_alpha(round(255*fade));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('shanks:'):return False
 _,k,slot=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def aura(l,x,y,t,p):
 for i in range(8):
  a=i*math.tau/8+t*.03;bolt(l,(x,y-48),(x+math.cos(a)*55*p,y-48+math.sin(a)*78*p),i+int(t)//4*11,2)
 for i in range(3):_ring(l,(255,43,56,160),x,y,22+i*12,5+i*3,t*.1,2)
def fighter_fx(s,f,cam):
 if f.data.id!='shanks':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=getattr(f,'state_t',0);l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if f.state=='intro' or getattr(f,'ki_charging',False):aura(l,x,y,t,1)
 if f.state=='attack' and f.move:
  from characters.shanks import spec
  _,k,_=spec(f.move.slot);m=f.move;tt=f.move_f
  if m.projectile and tt<m.projectile_frame and k in ('storm','divine','finale'):aura(l,x,y,tt,min(1,tt/12))
  elif not m.projectile and m.startup<=tt<m.startup+m.active:
   if k in ('kick','spin','sweep'):star(l,x+d*38,y-32,14,tt)
   else:crescent(l,x+d*24,y-55,56,49,-1.5+tt*.26,d,True)
 s.blit(l,(0,0))
def intro_fx(s,x,y,u):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);p=math.sin(math.pi*u);aura(l,x,y,u*100,p);l.set_alpha(round(255*p));s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='shanks' or f.state!='attack' or not f.move:continue
  from characters.shanks import spec
  _,k,_=spec(f.move.slot)
  if k not in ('storm','finale','cyclone') or 'ult' not in f.move.slot:continue
  u=f.move_f/max(1,f.move.total);p=min(1,u*8,(1-u)*8);l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((22,1,12,round(125*max(0,p))));s.blit(l,(0,0))

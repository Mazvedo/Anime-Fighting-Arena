"""Crimson supernatural arcade effects: luminous abstract constructs, no gore."""
import math,random,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _poly,_line,_ring

def arc(l,x,y,rx,ry,a,d):
 for j in range(3):
  pts=[];inner=[]
  for i in range(33):
   q=i/32;v=a+q*2.75;th=(.28-.07*j)*math.sin(q*math.pi)**.8
   pts.append((x+d*rx*math.cos(v),y+ry*math.sin(v)));inner.append((x+d*rx*(1-th)*math.cos(v),y+ry*(1-th)*math.sin(v)))
  _poly(l,[(120,9,32,230),(241,23,48,255),(255,151,123,245)][j],pts+inner[::-1])
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);fade=max(0,min(1,(t+1)/3,(life-t+1)/8));r=random.Random(221);a=t*.22
 if k in ('pillar','finale','storm'):
  bottom=y+h*.46;top=bottom-h;rx=w*.43
  for j in range(12):
   f=j/11;rr=rx*(1-f*.78);col=(255,round(20+180*f),round(40+160*f),round(35+175*f))
   _poly(l,col,[(x-rr,bottom),(x-rr*.85+math.sin(a+j)*8,top),(x+rr*.85+math.sin(a+j)*8,top),(x+rr,bottom)])
  for j in range(25):
   xx=x+r.uniform(-rx,rx);yy=top+(r.random()*h-t*5)%h;_line(l,(255,120,111,170),(xx,yy),(xx+r.uniform(-3,3),yy-r.uniform(12,65)),r.choice((1,2,3)))
  for j in range(3):_ring(l,(255,125+30*j,115+30*j,220),x,bottom,rx*(.8+j*.17),5+j*4,a+j,2)
  if k=='storm':
   for j in range(3):arc(l,x,y+(j-1)*h*.22,w*.42,h*.23,a+j*1.7,d)
 elif k=='hammer':
  # stylized crimson energy silhouette and impact ring
  angle=-1.4+2.2*min(1,(t%12)/8);vx=math.cos(angle)*d;vy=math.sin(angle);nx=-vy;ny=vx
  def B(q,n):return (x+vx*q+nx*n,y+vy*q+ny*n)
  _poly(l,(179,13,42,230),[B(-w*.36,-3),B(w*.24,-3),B(w*.24,3),B(-w*.36,3)])
  _poly(l,(245,36,59,240),[B(w*.12,-h*.22),B(w*.34,-h*.22),B(w*.39,-h*.14),B(w*.39,h*.14),B(w*.34,h*.22),B(w*.12,h*.22)])
  _line(l,(255,185,156,230),B(w*.14,-h*.2),B(w*.33,-h*.2),3);arc(l,x,y,w*.44,h*.38,a,d)
 elif k in ('bolt','wave'):
  for j in range(5):
   q=j/4;rx=w*(.45-q*.15);ry=h*(.4-q*.26);_poly(l,(255,round(28+200*q),round(49+165*q),160+15*j),[(x-d*rx,y),(x+d*rx*.35,y-ry),(x+d*rx,y),(x+d*rx*.35,y+ry)])
 else:
  for j in range(3):arc(l,x,y,w*(.36+j*.055),h*(.35+j*.04),a+j*.45,d)
 for i in range(40 if k!='finale' else 85):
  q=r.random();ang=r.random()*math.tau+a;xx=x+math.cos(ang)*w*.5*q;yy=y+math.sin(ang)*h*.47*q;ln=r.uniform(2,13);_line(l,r.choice([(255,213,119,235),(255,89,72,210),(255,237,208,235)]),(xx,yy),(xx-d*ln,yy-2),1 if i%5 else 2)
 l.set_alpha(round(fade*255));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('power:'):return False
 _,k,slot=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def aura(l,x,y,t,p):
 r=random.Random(91)
 for j in range(19):
  xx=x+r.uniform(-29,29);hh=r.uniform(22,90)*(0.75+.25*math.sin(t*.2+j));_poly(l,(239,24,46,100+j%4*25),[(xx-6,y),(xx-3,y-hh*.5),(xx+math.sin(j+t*.2)*6,y-hh),(xx+5,y-hh*.3),(xx+6,y)])
 for j in range(3):_ring(l,(255,79+j*43,73+j*50,210),x,y,24+j*9,5+j*3,t*.1+j,2)
def fighter_fx(s,f,cam):
 if f.data.id!='power':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=getattr(f,'state_t',0);l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if f.state=='intro' or getattr(f,'ki_charging',False):aura(l,x,y,t,1)
 if f.state=='attack' and f.move:
  from characters.power import spec
  _,k,_=spec(f.move.slot);m=f.move;tt=f.move_f
  if m.projectile and tt<m.projectile_frame and 'ult' in m.slot:aura(l,x,y,tt,1)
  elif not m.projectile and m.startup<=tt<m.startup+m.active:arc(l,x+d*24,y-48,42,35,-1.4+tt*.26,d)
 s.blit(l,(0,0))
def intro_fx(s,x,y,u):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);aura(l,x,y,u*100,1);l.set_alpha(round(255*math.sin(math.pi*u)));s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='power' or f.state!='attack' or not f.move or 'ult' not in f.move.slot:continue
  u=f.move_f/max(1,f.move.total);p=max(0,min(1,u*8,(1-u)*8));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((35,6,19,round(125*p)));s.blit(l,(0,0))

"""Light-only fictional arcade VFX. Independent layers of gold and white."""
import math,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _line,_poly,_ring,_pt
GOLD=(255,190,20); YELLOW=(255,236,92); WHITE=(255,255,235)
def ray(s,a,b,r):
 for fac,col in [(3.8,(255,150,12,45)),(2.2,(255,192,22,100)),(1.3,(*GOLD,230)),(.72,(*YELLOW,255)),(.31,(*WHITE,255))]:_line(s,col,a,b,max(1,round(r*fac)))
def star(s,x,y,r,t=0):
 if r<=0:return
 for q,col in [(1.8,(255,163,8,38)),(1.25,(255,204,34,85)),(.72,(*GOLD,230)),(.42,(*WHITE,255))]:pygame.draw.circle(s,col,_pt((x,y)),max(1,round(r*q)))
 for i in range(4):
  a=i*math.pi/2+t*.018;dx,dy=math.cos(a),math.sin(a);_poly(s,(*YELLOW,235),[(x+dx*r*2.4,y+dy*r*2.4),(x-dy*r*.25,y+dx*r*.25),(x-dx*r*.23,y-dy*r*.23),(x+dy*r*.25,y-dx*r*.25)])
def aura(s,x,y,t,p):
 for j in range(9):
  h=(42+j%4*19)*p;xx=x+(j-4)*5;u=math.sin(t*.13+j*2)*8
  _poly(s,(255,177,15,70),[(xx-8,y),(xx-5,y-h*.48),(xx+u,y-h),(xx+9,y-h*.45),(xx+7,y)])
  _poly(s,(255,233,63,160),[(xx-3,y),(xx+u*.5,y-h*.75),(xx+4,y-h*.34),(xx+3,y)])
 for j in range(3):_ring(s,(255,219,80,155),x,y,26+j*8,4+j*2,t*.08,1+j%2)
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);u=max(0,min(1,t/max(1,life)));fade=min(1,(t+1)/3,(life-t+1)/7);grow=min(1,(t+1)/5)
 if k=='laser':
  ray(l,(x-d*w*.55,y),(x+d*w*.55,y),4);star(l,x+d*w*.49,y,8,t)
 elif k=='beam':
  a=(x-d*w*.49,y);b=(x+d*w*.49,y);ray(l,a,b,h*.18*grow);star(l,*b,h*.36*grow,t)
  for i in range(18):
   q=(i*37%101)/101;yy=y+math.sin(i*2+t*.14)*h*.34;_line(l,(255,213,77,190),(a[0]+d*w*q,yy),(a[0]+d*w*q+d*(25+i%4*14),yy),1+i%2)
  for i in range(3):_ring(l,(255,225,104,200),b[0],y,22+i*19,44+i*17,t*.1,2)
 elif k=='sword':
  a=-1.3+u*2.6
  for j,col in enumerate([(255,168,15,70),(255,210,48,170),(255,255,220,245)]):
   pts=[(x+d*math.cos(a+q*.16)*w*.57,y+math.sin(a+q*.16)*h*.55) for q in range(-6,7)]
   pygame.draw.lines(l,col,False,[_pt(p) for p in pts],(9,5,2)[j])
  star(l,x,y,13,t)
 elif k=='mirror':
  pts=[(x-d*w*.5,y+12),(x-d*w*.25,y-23),(x,y+17),(x+d*w*.24,y-15),(x+d*w*.5,y+4)]
  for a,b in zip(pts,pts[1:]):ray(l,a,b,3);star(l,*b,7,t)
 elif k=='rain':
  for i in range(36):
   q=((i*29+t*2.8)%100)/100;xx=x+(i*41%101-50)*w/105+d*q*24;yy=y-h*.55+q*h*.98
   ray(l,(xx-d*18,yy-34),(xx,yy),2+i%3);star(l,xx,yy,3+i%4,t)
   if q>.8:star(l,xx,y+h*.43,9+i%5,t)
  star(l,x-d*40,y-h*.43,20,t)
 elif k=='pillar':
  ray(l,(x,y+h*.48),(x,y-h*.54),h*.07*grow);star(l,x,y+h*.42,22,t)
 else:
  r=min(w,h)*(.24+.16*math.sin(math.pi*u));star(l,x,y,r*grow,t)
  for i in range(16):
   a=i*math.tau/16+t*.02;q=.55+.45*math.sin(i*7+t*.09)**2;ray(l,(x+math.cos(a)*r*.5,y+math.sin(a)*r*.5),(x+math.cos(a)*r*2*q,y+math.sin(a)*r*2*q),2)
  for i in range(3):_ring(l,(255,222,86,190),x,y,r*(1+i*.4),r*(.38+i*.22),t*.1,2)
 for i in range(24):
  q=((i*37+t*3)%103)/103;xx=x+(q-.5)*w;yy=y+math.sin(i*2.7+t*.07)*h*.48;_line(l,(255,240,154,150),(xx,yy),(xx-d*(4+i%7),yy+1),1)
 l.set_alpha(max(0,round(255*fade)));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('kizaru:'):return False
 _,k,slot=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='kizaru':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=getattr(f,'state_t',0);l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if f.state=='intro' or getattr(f,'ki_charging',False):aura(l,x,y,t,1)
 if f.state=='attack' and f.move:
  from characters.kizaru import spec
  _,k,_=spec(f.move.slot);tt=f.move_f;m=f.move
  if m.projectile and tt<m.projectile_frame:star(l,x+d*24,y-63,5+17*tt/max(1,m.projectile_frame),tt)
  elif not m.projectile and m.startup<=tt<m.startup+m.active:
   yy=y-(35 if k in ('kick','sweep','spin','rush') else 60);ray(l,(x+d*12,yy),(x+d*68,yy-5),3);star(l,x+d*55,yy,10,tt)
 s.blit(l,(0,0))
def intro_fx(s,x,y,u):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);p=math.sin(math.pi*u);aura(l,x,y,u*100,p);star(l,x,y-65,14*p,u*100);l.set_alpha(round(255*p));s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='kizaru' or f.state!='attack' or not f.move:continue
  from characters.kizaru import spec
  if 'ult' not in f.move.slot or spec(f.move.slot)[1] not in ('rain','beam','burst'):continue
  t=f.move_f;a=round(110*max(0,min(1,t/14,(f.move.total-t)/16)));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((28,19,22,a));s.blit(l,(0,0));break

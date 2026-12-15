"""Original non-graphic anime energy effects: violet arcs, emerald columns, Adamas aura."""
import math, random, pygame
from settings import GROUND_Y
WHITE=(255,250,239)
def pt(x,y):return round(x),round(y)
def poly(s,c,p):pygame.draw.polygon(s,c,[pt(*v) for v in p])
def lines(s,c,p,w=1):pygame.draw.lines(s,c,False,[pt(*v) for v in p],w)
def ray(s,pts,c):
 for col,w in [((*c,45),13),((*c,105),8),((*c,225),4),((*WHITE,250),1)]:lines(s,col,pts,w)
def star(s,x,y,r,c,t):
 for q,a in ((1.6,28),(1.1,75),(.65,185)):
  pygame.draw.circle(s,(*c,a),pt(x,y),max(1,round(r*q)))
 poly(s,(*WHITE,240),[(x+math.cos(t+i*math.pi/4)*r*(1.7 if i%2==0 else .16),y+math.sin(t+i*math.pi/4)*r*(1.7 if i%2==0 else .16)) for i in range(8)])
def ellipse_ring(s,x,y,rx,ry,c):
 for w,a in ((5,55),(2,210),(1,245)):
  pygame.draw.ellipse(s,(*c,a),(round(x-rx),round(y-ry),max(2,round(rx*2)),max(2,round(ry*2))),w)
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);u=t/max(1,life);q=max(0,min(1,(t+1)/3,(life-t+1)/8));rng=random.Random(int(t)//2+42)
 c={'pillar':(112,255,32),'lightning':(186,55,255),'blue':(55,194,255),'redrush':(255,52,95),'rush':(255,181,95),'wave':(222,128,255),'time':(225,210,255),'burst':(250,67,111)}.get(k,(202,105,255))
 if k=='pillar':
  for j in range(7):
   xx=x+(j-3)*w*.06;rr=w*(.12+.05*math.sin(t*.3+j));top=y-h*.54;bot=y+h*.44
   poly(l,(*c,45+j*18),[(xx-rr*1.9,bot),(xx-rr,top+h*.08*math.sin(j+t*.1)),(xx+rr*.8,top),(xx+rr*1.8,bot)])
  poly(l,(235,255,181,240),[(x-w*.06,y+h*.44),(x-w*.035,y-h*.53),(x+w*.035,y-h*.53),(x+w*.06,y+h*.44)])
  ellipse_ring(l,x,y+h*.43,w*.45,12,c)
 elif k=='lightning':
  for j in range(5):
   a=x-d*w*.45;yy=y-h*.5+j*h*.18;pts=[(a,yy)]
   for i in range(1,9):pts.append((a+d*w*i/9,y+math.sin(i*.9+t*.16+j)*h*.30+rng.uniform(-12,12)))
   ray(l,pts,c)
 elif k in ('rush','redrush','time'):
  for j in range(13 if k=='redrush' else 8):
   yy=y+math.sin(t*.32+j*2.39)*h*.44;xx=x+rng.uniform(-w*.22,w*.32);sz=rng.uniform(w*.25,w*.63)
   poly(l,(*c,95),[(xx-d*sz,yy),(xx,yy-6),(xx+d*14,yy),(xx,yy+6)])
   lines(l,(255,233,180,200),[(xx-d*sz*.72,yy),(xx+d*8,yy)],2)
   if j%3==0:star(l,xx+d*10,yy,9+rng.random()*12,c,t*.2+j)
  if k=='time':ellipse_ring(l,x,y,w*(.22+.2*math.sin(t*.12)**2),h*.42,c)
 else:
  for j in range(5):
   a=(t*.075+j*.21)%1;rx=w*(.12+.4*a);ry=h*(.08+.4*a);ellipse_ring(l,x,y,rx,ry,c)
   if k=='blue':ray(l,[(x-d*w*.5,y+h*.24),(x-d*w*.2,y),(x+d*w*.12,y-h*.12),(x+d*w*.48,y-h*.35)],c)
  star(l,x,y,min(w,h)*.28,c,t*.07)
 for j in range(25):
  a=j*2.399+t*.04;r=((j*.173+u*2)%1);xx=x+math.cos(a)*w*.57*r;yy=y+math.sin(a)*h*.55*r
  lines(l,(*c,195),[(xx,yy),(xx+math.cos(a)*9,yy+math.sin(a)*9)],1)
 l.set_alpha(round(255*q));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('zeus:'):return False
 effect(s,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='zeus':return
 x=f.x-cam;y=GROUND_Y-f.alt;form=f.data.rig.get('zeus_form',0);t=f.t;d=f.facing;l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if f.state=='zeus_transform':
  from zeus_evolution import DURATION
  u=f.zeus_transform_t/DURATION;t=f.zeus_transform_t;q=math.sin(math.pi*u);c=(255,45,79)
  for j in range(14):
   a=j*math.tau/14+t*.03;xx=x+math.cos(a)*30*q;yy=y-48+math.sin(a)*49*q;ray(l,[(xx,yy),(xx+math.cos(a)*14,yy+math.sin(a)*20),(xx+math.cos(a)*26,yy+math.sin(a)*48)],c)
  for j in range(3):ellipse_ring(l,x,y-48,18+j*13+q*12,35+j*12,c)
  if .48<u<.62:star(l,x,y-50,48*q,WHITE,u*math.tau)
  l.set_alpha(round(255*q));s.blit(l,(0,0));return
 if form or f.ki_charging:
  c=(255,48,86) if form else (186,60,255)
  for j in range(5):
   a=t*.16+j*1.8;xx=x+math.sin(a)*26;yy=y-15-(j*19+t*2)%95;lines(l,(*c,150),[(xx,yy),(xx+5*math.cos(a),yy-12),(xx-3,yy-22)],2)
 if f.state=='attack' and f.move:
  m=f.move;tt=f.move_f
  if not m.projectile and m.startup<=tt<m.startup+m.active:star(l,x+d*39,y-53,14,(255,110,92) if form else (197,96,255),tt*.14)
  elif m.projectile and tt<m.projectile_frame:star(l,x+d*24,y-55,4+14*tt/max(1,m.projectile_frame),(255,70,100) if form else (187,90,255),tt*.08)
 s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='zeus':continue
  if f.state=='zeus_transform':
   from zeus_evolution import DURATION
   u=f.zeus_transform_t/DURATION;a=round(150*math.sin(math.pi*u));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((20,3,20,a));s.blit(l,(0,0))
   if .53<u<.57:l.fill((255,245,242,180));s.blit(l,(0,0))
  elif f.state=='attack' and f.move and f.move.projectile and ':time:' in f.move.projectile.name:
   u=f.move_f/max(1,f.move.total);a=round(135*math.sin(math.pi*u));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((20,11,39,a));s.blit(l,(0,0))

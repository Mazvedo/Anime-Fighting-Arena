"""Cyan Gematria lattice, yellow-white plasma arcs and vapor rings."""
import math,random,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _pt,_line,_poly,_ring
CYAN=(83,239,255);GOLD=(255,217,45);WHITE=(255,255,225)
def bolt(s,a,b,t,seed=0,width=2):
 rng=random.Random(int(t)*71+seed*831);dx=b[0]-a[0];dy=b[1]-a[1];ln=max(1,math.hypot(dx,dy));nx=-dy/ln;ny=dx/ln;pts=[a]
 for i in range(1,9):
  u=i/9;j=rng.uniform(-1,1)*min(20,ln*.18);pts.append((a[0]+dx*u+nx*j,a[1]+dy*u+ny*j))
 pts.append(b);pts=[_pt(p) for p in pts]
 for col,w in [((36,195,237,55),width+6),((248,196,25,125),width+3),((*GOLD,240),width),((*WHITE,255),1)]:pygame.draw.lines(s,col,False,pts,w)
def glow(s,x,y,r,t):
 for q,c in [(1.9,(0,204,232,22)),(1.5,(87,247,255,55)),(1.1,(247,217,48,90)),(.8,(255,228,83,165)),(.47,(255,255,229,250))]:pygame.draw.circle(s,c,_pt((x,y)),max(1,round(r*q)))
 pts=[]
 for i in range(24):
  a=i*math.tau/24+t*.032;rr=r*(1.9 if i%2==0 else .37);pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
 _poly(s,(255,245,153,235),pts);pygame.draw.circle(s,(255,255,244),_pt((x,y)),max(1,round(r*.38)))
def vapor(s,x,y,t,size):
 for i in range(13):
  q=(i*19%31)/31;xx=x+(i*41%103-51)*size/56;yy=y-4-math.sin(q*math.pi)*size*.13;rr=size*(.05+.07*q)
  pygame.draw.ellipse(s,(192,246,255,65),(*_pt((xx-rr,yy-rr)),*_pt((rr*2,rr*1.35))))
 for j in range(3):_ring(s,(208,255,255,180-j*40),x,y,size*(.48+j*.15),4+j*3,t*.14,2)
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);fade=max(0,min(1,(t+1)/3,(life-t+1)/7));r=min(w,h)*.31;u=t/max(1,life)
 if k in ('pulse','charge','step','warp','grid'):
  # Alternating clusters and crossing plasma streaks echo the video.
  q=(t%12)/12;xx=x+d*(math.sin(t*.47)*w*.23 if k in ('warp','grid','step') else 0);yy=y+math.cos(t*.39)*h*.17
  glow(l,xx,yy,r*(.46+.44*math.sin(math.pi*q)),t)
  for i in range(7 if k=='grid' else 5):
   a=i*math.tau/7+t*.09;end=(xx+math.cos(a)*w*.48,yy+math.sin(a)*h*.43);bolt(l,(xx,yy),end,t,i,2)
  for i in range(3):
   a=(xx-d*w*(.4+i*.14),yy+(i-1)*14);b=(xx+d*w*.22,yy+(i-1)*5);_line(l,(45,230,255,110),a,b,5-i);_line(l,(232,255,240,230),a,b,1)
  if k in ('charge','step','warp'):vapor(l,x,y+h*.42,t,w*.65)
 elif k=='pillar':
  for i in range(6):bolt(l,(x+(i-2.5)*w*.11,y+h*.48),(x+math.sin(i+t*.2)*w*.25,y-h*.51),t,i,3)
  glow(l,x,y+h*.34,r,t);vapor(l,x,y+h*.45,t,w)
 else:
  q=.55+.45*math.sin(t*.25)**2;glow(l,x,y,r*q,t)
  for i in range(12):
   a=i*math.tau/12+t*.025;bolt(l,(x+math.cos(a)*r*.2,y+math.sin(a)*r*.2),(x+math.cos(a)*w*.55*q,y+math.sin(a)*h*.48*q),t,i,2)
  for j in range(3):_ring(l,(115,248,255,165-j*35),x,y,r*(1+j*.36),r*(.64+j*.19),t*.12,2)
  vapor(l,x,y+h*.38,t,w*.72)
 for i in range(25):
  a=i*2.399+t*.1;q=(i*17+t*3)%71/71;px=x+math.cos(a)*w*.55*q;py=y+math.sin(a)*h*.48*q;_line(l,(255,239,120,190),(px,py),(px+math.cos(a)*7,py+math.sin(a)*7),1)
 l.set_alpha(round(255*fade));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('tesla:'):return False
 effect(s,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='nikola_tesla':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=getattr(f,'state_t',0);l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if f.state in ('dash','backdash') or getattr(f,'ki_charging',False):
  for i in range(4):bolt(l,(x-d*45,y-15-i*15),(x+d*18,y-22-i*13),t,i)
  vapor(l,x,y,t,65)
 if f.state=='attack' and f.move:
  from characters.nikola_tesla import spec
  _,k,_=spec(f.move.slot);tt=f.move_f;m=f.move
  if m.projectile and tt<m.projectile_frame:
   q=tt/max(1,m.projectile_frame);glow(l,x+d*22,y-53,4+q*14,tt)
   for i in range(4):bolt(l,(x+d*22,y-53),(x+math.cos(i*1.57+tt*.1)*38,y-52+math.sin(i*1.57+tt*.1)*37),tt,i)
  elif not m.projectile and m.startup<=tt<m.startup+m.active:
   yy=y-(32 if k in ('kick','sweep','spin') else 55);glow(l,x+d*46,yy,10,tt);bolt(l,(x,yy),(x+d*65,yy-4),tt,2)
 s.blit(l,(0,0))
def grid(s,alpha,t,cam=0):
 w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA);l.fill((5,24,49,round(alpha*.37)))
 # Continuous square grid behind the fighters, with a second perspective plane.
 step=22;offset=int(cam*.30)%step
 for x in range(-offset,w+step,step):_line(l,(16,141,195,round(alpha*.48)),(x,0),(x,h),4);_line(l,(74,245,255,alpha),(x,0),(x,h),1)
 for y in range(0,h,step):_line(l,(16,141,195,round(alpha*.48)),(0,y),(w,y),4);_line(l,(113,255,255,alpha),(0,y),(w,y),1)
 yy=int((t*2)%h);_line(l,(195,255,255,round(alpha*.6)),(0,yy),(w,yy),2)
 s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='nikola_tesla' or f.state!='attack' or not f.move:continue
  from characters.nikola_tesla import spec
  if spec(f.move.slot)[1] not in ('grid','warp'):continue
  t=f.move_f;alpha=round(190*max(0,min(1,t/15,(f.move.total-t)/18)));grid(s,alpha,t,cam);break
def intro_fx(s,x,y,u):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);q=math.sin(math.pi*u);glow(l,x,y-46,20*q+1,u*60)
 for i in range(7):
  a=i*math.tau/7;bolt(l,(x,y-46),(x+math.cos(a)*60*q,y-46+math.sin(a)*60*q),u*60,i)
 vapor(l,x,y,u*60,95*q+1);l.set_alpha(round(q*255));s.blit(l,(0,0))

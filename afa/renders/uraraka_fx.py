"""Pink contact glows, suspended rubble, blue guard rings and golden release flashes."""
import math,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _line,_poly,_ring,_pt
PINK=(255,105,180);HOT=(255,204,229);WHITE=(255,250,236);GOLD=(255,216,126)
def star(s,x,y,r,t,col=HOT):
 pts=[]
 for j in range(16):
  a=j*math.pi/8+t*.045;rr=r if j%2==0 else r*.20;pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
 _poly(s,(*col,185),pts);pygame.draw.circle(s,WHITE,_pt((x,y)),max(1,round(r*.15)))
def stone(s,x,y,r,t,seed):
 pts=[(x+math.cos(t*.06+j*math.tau/6)*r*(.72+.25*math.sin(j*5+seed)**2),y+math.sin(t*.06+j*math.tau/6)*r*(.75+.20*math.cos(j*3+seed)**2)) for j in range(6)]
 _poly(s,(78,58,66),pts);_poly(s,(164,132,112),[(x+(a-x)*.83,y+(b-y)*.83) for a,b in pts]);_poly(s,(211,178,146),[pts[0],pts[1],(x,y),pts[5]])
 _ring(s,(*PINK,180),x,y,r+2,r+2,t*.08,1)
def dust(s,x,y,t,r=40):
 for j in range(11):
  q=(t*2+j*17)%40/40;xx=x+(j-5)*r/6*(.6+q);yy=y-q*19*(1+j%3*.24);rad=2+j%4+q*4
  pygame.draw.circle(s,(255,239,202,round(160*(1-q))),_pt((xx,yy)),max(1,round(rad)))
def cracks(s,x,y,t):
 for j in range(10):
  ang=j*math.tau/10;xx=x;yy=y
  for n in range(4):
   nx=xx+math.cos(ang+math.sin(n*3+j)*.35)*(12+n*3);ny=yy+math.sin(ang+n*.12)*4
   _line(s,(113,78,69,180),(xx,yy),(nx,ny),1);xx,yy=nx,ny
 dust(s,x,y,t,72);_ring(s,(*GOLD,170),x,y,25+t*2,5+t*.35,0,2)
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);q=t/max(1,life);fade=max(0,min(1,(t+1)/3,(life-t+1)/5))
 for j in range(9):
  a=j*2.399+t*.09;xx=x+math.cos(a)*w*(.15+.28*(j%3)/2);yy=y+math.sin(a)*h*.32
  if k=='rain':yy=y-h*.48+((q*1.6+j*.19)%1)*h;xx=x+(j-4)*w/10
  stone(l,xx,yy,4+j%4,t,j)
  _line(l,(*HOT,165),(xx,yy),(xx-d*(8+j%3*3),yy-9 if k=='rain' else yy+2),2)
  if (t+j*2)%9<4:star(l,xx,yy,6+j%4,t)
 for j in range(3):_ring(l,(*PINK,120),x,y,w*(.22+j*.08),h*(.20+j*.09),t*.06,1)
 l.set_alpha(round(255*fade));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 _,k,_=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=getattr(f,'state_t',0);l=None
 gravity=getattr(f,'uraraka_gravity',None);landing=getattr(f,'uraraka_landing',0);fall=getattr(f,'uraraka_fall',0)
 if gravity or landing or fall:
  l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
  if gravity:
   left,total,k=gravity;u=total-left
   for j in range(3):_ring(l,(*HOT,180),x,y-44+math.sin(u*.15+j)*12,22+j*7,8+j*4,u*.11,2)
   for j in range(6):star(l,x+math.cos(j*1.05+u*.13)*33,y-42+math.sin(j*1.05+u*.13)*37,4+j%3,u)
  if fall:
   for j in range(7):_line(l,(*GOLD,165),(x+(j-3)*8,y-14),(x+(j-3)*8,y-80-j%3*14),2)
  if landing:cracks(l,x,GROUND_Y-2,20-landing)
  s.blit(l,(0,0))
 if f.data.id!='uraraka':return
 m=f.move if f.state=='attack' else None;charging=getattr(f,'ki_charging',False)
 if not (m or charging or f.state in ('dash','block')):return
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if charging:
  dust(l,x,y-2,t,32)
  for j in range(7):stone(l,x+math.cos(j*1.7+t*.06)*(18+j%3*7),y-30-((t+j*13)%65),3+j%3,t,j)
  star(l,x+d*15,y-49,10+math.sin(t*.25)*3,t)
 if f.state=='dash':dust(l,x-d*14,y-3,t,45)
 if f.state=='block':
  for j in range(3):_ring(l,(190+j*22,220+j*10,255,150),x+d*9,y-43,28+j*3,40+j*3,t*.08,2)
 if m:
  from characters.uraraka import spec
  _,k,_=spec(m.slot);tt=f.move_f
  if k in ('dash','slide','rush','dash_touch'):dust(l,x-d*10,y-2,tt,42)
  if k in ('touch','dash_touch','lift','final','quake','rocks','rain'):
   if tt<m.startup+8:
    q=min(1,(tt+1)/max(1,m.startup));r=5+q*13
    star(l,x+d*23,y-49,r,tt);_ring(l,(*PINK,160),x+d*23,y-49,r+3,r+3,tt*.12,2)
   if k in ('lift','final','quake') and m.startup<=tt<m.startup+24:
    u=tt-m.startup;r=16+u*5
    for j in range(3):_ring(l,(*GOLD,max(0,220-u*8)),x+d*22,y-4,r+j*8,5+j*3,tt*.07,2)
    star(l,x+d*25,y-43,44+u*2,tt,GOLD);cracks(l,x+d*22,y-2,u)
  elif m.startup<=tt<m.startup+m.active:star(l,x+d*26,y-(20 if k in ('slide','sweep') else 48),14,tt)
 s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='uraraka' or f.state!='attack' or not f.move or 'ult' not in f.move.slot:continue
  t=f.move_f;start=f.move.startup
  if t>=start:continue
  l=pygame.Surface(s.get_size(),pygame.SRCALPHA);alpha=round(210*min(1,(t+1)/6,(start-t)/5));l.fill((7,4,12,alpha))
  if 'sk_ult' in f.move.slot:
   for j in range(6):
    yy=(j*67+t*3)%s.get_height();_line(l,(220,220,235,90),(0,yy),(s.get_width(),yy),1+j%2)
  s.blit(l,(0,0));break

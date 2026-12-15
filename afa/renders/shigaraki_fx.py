"""Arcade Decay effects: black-purple wisps, rock wedges, and cinematic bands."""
import math,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _pt,_line,_poly,_ring
PURPLE=(154,43,220);HOT=(226,132,255);WHITE=(250,244,255);BLACK=(18,7,30)
def spark(s,x,y,r,t,col=WHITE):
 pts=[]
 for i in range(16):
  a=i*math.tau/16+t*.07;rr=r if i%2==0 else r*.19;pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
 _poly(s,(*col,220),pts)
def rubble(s,x,y,t,r):
 for j in range(20):
  q=((t+j*7)%26)/26;xx=x+(j-9)*r/10*(.4+q);yy=y-math.sin(q*math.pi)*(9+j%5*8);a=2+j%5
  _poly(s,(113,81,62,round(220*(1-q))),[(xx-a,yy),(xx,yy-a*1.5),(xx+a,yy-a),(xx+a*.4,yy+a)])
  if j%3==0:pygame.draw.circle(s,(230,211,187,round(150*(1-q))),_pt((xx,yy)),max(1,round(a+q*7)))
def fissure(s,x,y,w,t,d):
 for j in range(7):
  xx=x-w*.48+j*w/7;yy=y+math.sin(j*4)*5
  for i in range(5):
   nx=xx+d*(8+i*3);ny=yy+math.sin(j*6+i*3)*5;_line(s,(30,14,36,220),(xx,yy),(nx,ny),3);_line(s,(*PURPLE,180),(xx,yy-1),(nx,ny-1),1);xx,yy=nx,ny
 rubble(s,x,y,t,w*.5)
def rock(s,x,y,w,h,t,d):
 q=min(1,(t+1)/5);w*=q;h*=q
 def p(a,b):return (x+d*a*w,y+b*h)
 shape=[p(-.48,0),p(-.28,-.21),p(-.08,-.55),p(.45,-.99),p(.49,-.62),p(.25,-.15),p(.11,0)]
 _poly(s,(49,30,27),shape);_poly(s,(116,75,48),[p(-.43,-.02),p(-.18,-.34),p(.42,-.94),p(.31,-.52),p(.04,-.04)])
 _poly(s,(191,139,90),[p(-.36,-.05),p(-.06,-.45),p(.39,-.9),p(.09,-.51),p(-.09,-.1)])
 _poly(s,(81,48,35),[p(.4,-.85),p(.46,-.59),p(.24,-.14),p(.04,-.02),p(.25,-.5)])
 for j in range(5):_line(s,(224,175,118),p(-.37+j*.10,-.04-j*.09),p(.02+j*.10,-.39-j*.10),1+j%2)
 rubble(s,x,y,t,w*.65)
def aura(s,x,y,r,t):
 for j in range(12):
  a=j*math.tau/12+t*.09;rr=r*(.76+.25*math.sin(j*4+t*.23));px=x+math.cos(a)*rr;py=y+math.sin(a)*rr*1.18
  _poly(s,(24,7,32,180),[(x,y),(px-6,py),(px+math.sin(t*.3+j)*10,py-17-j%3*5),(px+7,py+4)])
  _line(s,(*PURPLE,170),(px,py),(px+3,py-8-j%4*3),2)
 for j in range(8):
  a=j*2.4+t*.08;px=x+math.cos(a)*r;py=y+math.sin(a)*r;pygame.draw.circle(s,(*HOT,190),_pt((px,py)),1+j%2)
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);fade=max(0,min(1,(t+1)/3,(life-t+1)/6));base=y+h*.43
 if k in ('rock','quake','cataclysm','ground'):
  fissure(l,x,base,w,t,d)
  if k!='ground':
   for j in range(1 if k=='rock' else 3 if k=='quake' else 5):
    count=1 if k=='rock' else 3 if k=='quake' else 5;delay=j*3
    if t>=delay:rock(l,x+d*(j-(count-1)/2)*w/count,base,w/count*(1.05 if count>1 else .94),h*(.95+j%2*.18),t-delay,d)
  if k in ('ground','cataclysm','quake'):
   for j in range(3):_ring(l,(*PURPLE,155),x,base,w*(.25+j*.09),5+j*4,t*.1,2)
   for j in range(8):
    xx=x+(j-3.5)*w/8;yy=base-((t*4+j*19)%max(12,round(h*.5)));_line(l,(*HOT,190),(xx,yy),(xx+d*5,yy-8),2)
 elif k in ('wave','void'):
  # black moving shockwave with bright violet crescent rim
  for j in range(4):
   pts=[]
   for i in range(19):
    u=i/18;xx=x+d*((u-.5)*w);yy=y+math.sin(u*math.pi*2+t*.13+j)*h*.24+(j-1.5)*h*.09;pts.append((xx,yy))
   _poly(l,(15+j*7,5,27+j*8,215),[(a,b-h*.24) for a,b in pts]+[(a,b+h*.24) for a,b in pts[::-1]])
   for i in range(len(pts)-1):_line(l,(*PURPLE,150),pts[i],pts[i+1],2)
  front=x+d*w*.43
  for j in range(3):_ring(l,(*HOT,220-j*50),front-d*j*7,y,12+j*4,h*.46+j*3,t*.04,2)
  for j in range(22):
   xx=x+d*(w*.5-((t*9+j*27)%max(1,int(w))));yy=y+math.sin(j*3+t*.12)*h*.47;_line(l,(*PURPLE,180),(xx,yy),(xx-d*(7+j%7*3),yy+2),2)
 else:
  aura(l,x,y,min(w,h)*.4,t);spark(l,x,y,12+t%9,t)
 l.set_alpha(round(255*fade));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 _,k,_=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='shigaraki':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=getattr(f,'state_t',0);m=f.move if f.state=='attack' else None
 if not (m or getattr(f,'ki_charging',False) or f.state in ('dash','block')):return
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if getattr(f,'ki_charging',False):aura(l,x,y-45,31,t);rubble(l,x,y,t,38)
 if f.state=='dash':rubble(l,x-d*12,y,t,30)
 if f.state=='block':
  for j in range(3):_ring(l,(90+j*45,135+j*35,255,180),x+d*8,y-42,23+j*4,36+j*4,t*.12,2)
 if m:
  from characters.shigaraki import spec
  _,k,n=spec(m.slot);tt=f.move_f
  if k in ('dash','dash_decay','rush','cinema'):rubble(l,x-d*15,y,tt,38)
  if k in ('decay','dash_decay','cinema','decay_end'):
   aura(l,x+d*25,y-49,25+tt%6,tt)
   if m.startup<=tt<m.startup+m.active and (tt-m.startup)%max(1,m.rehit or 5)<2:spark(l,x+d*39,y-49,23,tt)
  elif m.projectile and tt<m.startup:
   q=tt/max(1,m.startup);aura(l,x+d*20,y-38,9+q*18,tt)
   if 'ult' in m.slot:
    for j in range(3):_ring(l,(*PURPLE,180),x,y-45,16+q*20+j*7,23+q*14+j*5,tt*.12,2)
  elif not m.projectile and m.startup<=tt<m.startup+m.active:spark(l,x+d*26,y-(22 if k=='sweep' else 45),17,tt,(255,231,173))
 s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='shigaraki' or f.state!='attack' or not f.move or 'ult' not in f.move.slot:continue
  from characters.shigaraki import spec
  _,k,_=spec(f.move.slot);t=f.move_f;start=f.move.startup
  if t>=start and k!='cinema':continue
  if k=='cinema' and t>start+20:continue
  l=pygame.Surface(s.get_size(),pygame.SRCALPHA);alpha=round(205*min(1,(t+1)/5));l.fill((9,3,20,alpha))
  if k in ('cinema','void'):
   for j in range(19):
    yy=(j*31+t*3)%s.get_height();x=(j*91+t*17)%max(1,s.get_width());_line(l,(155,42,230,175),(0,yy),(s.get_width(),yy),1+j%3);_line(l,(241,197,255,200),(x,yy),(min(s.get_width(),x+100+j%4*30),yy),2)
  s.blit(l,(0,0));break

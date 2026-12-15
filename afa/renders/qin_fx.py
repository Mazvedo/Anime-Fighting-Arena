"""Imperial gold rings, luminous columns and stylized earth bursts."""
import math,random,pygame
from settings import GROUND_Y
GOLD=(255,192,48);WHITE=(255,250,211);VIOLET=(169,96,238)
def pt(x,y):return round(x),round(y)
def line(s,c,a,b,w=1):pygame.draw.line(s,c,pt(*a),pt(*b),max(1,round(w)))
def poly(s,c,p):pygame.draw.polygon(s,c,[pt(*v) for v in p])
def ring(s,x,y,rx,ry,t,c=GOLD):
 pts=[(x+math.cos(i*math.tau/48+t)*rx,y+math.sin(i*math.tau/48+t)*ry) for i in range(48)]
 for col,w in [((*c,48),7),((*c,185),3),((*WHITE,245),1)]:pygame.draw.lines(s,col,True,[pt(*v) for v in pts],w)
def star(s,x,y,r,t):
 for q,a in [(1.6,25),(1.15,60),(.8,140),(.42,250)]:pygame.draw.circle(s,(*GOLD,a),pt(x,y),max(1,round(r*q)))
 poly(s,(*WHITE,250),[(x+math.cos(i*math.tau/8+t)*r*(1.6 if i%2==0 else .15),y+math.sin(i*math.tau/8+t)*r*(1.6 if i%2==0 else .15)) for i in range(8)])
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);u=t/max(1,life);q=max(0,min(1,(t+1)/3,(life-t+1)/7));r=min(w,h)*.34
 if k in ('ring','guard','orb'):
  for j in range(3):
   a=(t*.075+j*.3)%1;rr=r*(.35+.9*a);ring(l,x,y,rr,rr*(1 if k=='orb' else .82),t*.12+j, GOLD if j!=2 else (255,229,118))
  star(l,x,y,r*(.30 if k=='orb' else .50),t*.03)
  if k=='guard':ring(l,x-d*12,y,w*.39,h*.49,t*.06,VIOLET)
 elif k in ('arc','wave','sword','finale'):
  for j in range(5 if k in ('sword','finale') else 3):
   a=t*.16+j*.75;rx=w*(.35+j*.035);ry=h*(.29+j*.03);cx=x+math.sin(a)*w*.17;cy=y+math.cos(a)*h*.15
   pts=[]
   for i in range(24):
    th=a+i/23*math.pi*1.36;pts.append((cx+d*math.cos(th)*rx,cy+math.sin(th)*ry))
   for col,ww in [((*GOLD,52),10),((248,161,28,180),5),((*WHITE,245),2)]:pygame.draw.lines(l,col,False,[pt(*v) for v in pts],ww)
  star(l,x+math.sin(t*.4)*w*.22,y+math.cos(t*.32)*h*.2,r*.7,t*.08)
  if k=='finale':
   for j in range(4):ring(l,x,y,w*(.25+j*.085),h*(.17+j*.065),t*.1+j)
 elif k=='pillar':
  for j in range(5):
   xx=x+(j-2)*w*.15;ww=6+9*math.sin(t*.22+j)**2;top=y-h*.52;bottom=y+h*.46
   poly(l,(255,160,24,42),[(xx-ww*2,bottom),(xx-ww,top),(xx+ww,top),(xx+ww*2,bottom)])
   poly(l,(255,201,53,180),[(xx-ww,bottom),(xx-ww*.35,top),(xx+ww*.35,top),(xx+ww,bottom)]);line(l,(*WHITE,255),(xx,bottom),(xx,top),2)
  star(l,x,y+h*.35,r*.7,t*.03)
 elif k=='earth':
  rng=random.Random(93);ground=y+h*.39
  for i in range(11):
   xx=x+(i-5)*w*.085;rr=rng.uniform(8,23);height=math.sin(math.pi*min(1,u*1.5))*rng.uniform(12,65);yy=ground-height
   poly(l,(92,67,54,230),[(xx-rr*.6,yy+rr),(xx-rr,yy-rr*.1),(xx,yy-rr),(xx+rr*.8,yy-rr*.35),(xx+rr*.5,yy+rr)])
   poly(l,(204,159,92,240),[(xx-rr,yy-rr*.1),(xx,yy-rr),(xx+rr*.8,yy-rr*.35),(xx,yy+rr*.2)])
  for j in range(3):ring(l,x,ground,w*(.3+j*.12),5+j*4,t*.2)
  star(l,x,ground-12,r*.7,t*.05)
 for i in range(32):
  a=i*2.399+t*.035;z=(i*.137+u*2)%1;xx=x+math.cos(a)*w*.58*z;yy=y+math.sin(a)*h*.5*z;line(l,(*GOLD,180),(xx,yy),(xx+math.cos(a)*8,yy+math.sin(a)*8),1)
 l.set_alpha(round(255*q));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('qin:'):return False
 effect(s,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='qin_shi_huang':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=getattr(f,'state_t',0);l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if getattr(f,'ki_charging',False):
  for i in range(4):ring(l,x,y-18-i*15,20+i*2,7,t*.06+i,GOLD)
  star(l,x,y-55,15,t*.03)
 if f.state=='attack' and f.move:
  from characters.qin_shi_huang import spec
  _,k,_=spec(f.move.slot);tt=f.move_f;m=f.move
  if m.projectile and tt<m.projectile_frame:
   q=tt/max(1,m.projectile_frame);ring(l,x+d*22,y-54,12+q*22,15+q*25,tt*.12);star(l,x+d*22,y-54,4+q*12,tt*.04)
  elif not m.projectile and m.startup<=tt<m.startup+m.active:
   yy=y-(28 if k in ('kick','sweep','spin') else 54);star(l,x+d*42,yy,14,tt*.1);ring(l,x+d*33,yy,21,12,tt*.15)
 s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='qin_shi_huang' or f.state!='attack' or not f.move:continue
  from characters.qin_shi_huang import spec
  if spec(f.move.slot)[1] not in ('sword','finale'):continue
  t=f.move_f;a=round(170*max(0,min(1,t/12,(f.move.total-t)/12)));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((13,8,27,a));w,h=s.get_size()
  for j in range(4):pygame.draw.rect(l,(255,188,52,max(0,a-j*30)),(j*3,j*3,w-j*6,h-j*6),2)
  if t<12:poly(l,(255,218,101,120),[(0,h*.35),(w,h*.22),(w,h*.29),(0,h*.43)])
  s.blit(l,(0,0));break
def intro_fx(s,x,y,u):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);q=math.sin(math.pi*u)
 for i in range(3):ring(l,x,y-30-i*14,18+q*15,8+q*8,u*math.tau+i)
 l.set_alpha(round(255*q));s.blit(l,(0,0))

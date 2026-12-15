"""Mirio: dust, white acceleration arcs and short luminous impact bursts."""
import math,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _line,_poly,_ring,_pt
from renders.deku_new_fx import star
WHITE=(255,255,248);CREAM=(255,232,183);BLUE=(137,224,255)
def dust(s,x,y,t,d,n=15):
 for j in range(n):
  u=((t+j*3)%24)/24;xx=x-d*(8+j*4)*u;yy=y-abs(math.sin(u*math.pi))*(7+j%4*5);r=2+(j%4)*2+u*4
  pygame.draw.circle(s,(226,218,199,round(170*(1-u))),_pt((xx,yy)),round(r));pygame.draw.circle(s,(255,251,232,round(210*(1-u))),_pt((xx-d*2,yy-2)),max(1,round(r*.6)))
def arcs(s,x,y,t,d,r):
 for j in range(4):
  xx=x-d*j*18;rr=r*(1-j*.13);theta=-1.9+j*.12+math.sin(t*.2)*.1
  pts=[(xx+d*math.cos(theta+i*2.7/28)*rr*.65,y+math.sin(theta+i*2.7/28)*rr) for i in range(29)]
  pygame.draw.lines(s,(179,211,228,130),False,[_pt(p) for p in pts],6);pygame.draw.lines(s,WHITE,False,[_pt(p) for p in pts],2)
def impact(s,x,y,t,r):
 star(s,x,y,r,t,CREAM);star(s,x,y,r*.52,t+1,BLUE)
 for j in range(10):
  a=j*2.399+t*.13;rr=r*(.7+((j*19+t*4)%70)/100);_line(s,WHITE,(x+math.cos(a)*rr*.45,y+math.sin(a)*rr*.45),(x+math.cos(a)*rr,y+math.sin(a)*rr),1+j%2)
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=min(w,h)*.42;fade=max(0,min(1,(t+1)/2,(life-t+1)/5));g=GROUND_Y
 if k=='burst':
  for j in range(12):
   a=j*math.pi/11;rr=15+(t%8)*8;xx=x+math.cos(a)*rr;yy=g-abs(math.sin(a))*rr*.5;_poly(l,CREAM,[(xx-4,g),(xx-3,yy),(xx+2,yy-9),(xx+5,g)])
  for j in range(3):_ring(l,WHITE,x,g-3,18+j*20+(t%8)*3,4+j*3,t*.14,2)
 else:
  arcs(l,x,y,t,d,r*.86)
  for j in range(9):
   yy=y+(j-4)*h*.09;xx=x-d*(15+j%3*16);_line(l,(225,238,247,180),(xx-d*w*.65,yy),(xx+d*w*.22,yy),1+j%2)
  if k in ('phantom','finale'):
   for j in range(3):
    xx=x+math.sin(t*.32+j*2.1)*w*.28;yy=y+math.cos(t*.27+j*2.1)*h*.22;impact(l,xx,yy,t+j,r*.46)
 impact(l,x,y,t,r*.85 if k=='finale' else r*.65);dust(l,x,g,t,d,22)
 l.set_alpha(round(fade*255));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('mirio:'):return False
 _,k,slot=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='mirio':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=f.state_t;l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if getattr(f,'ki_charging',False):
  for j in range(3):_ring(l,(209,242,255),x,y-2,14+j*10,4+j*3,t*.12,2)
  for j in range(8):
   a=j*2.4;xx=x+math.cos(a)*22;yy=y-((t*2+j*11)%65);_line(l,WHITE,(xx,yy),(xx+2,yy-6),1)
 if f.state=='dash':dust(l,x-d*12,y,t,d);arcs(l,x-d*10,y-36,t,d,28)
 if f.state=='attack' and f.move:
  from characters.mirio import spec
  _,k,_=spec(f.move.slot);m=f.move;tt=f.move_f
  if k in ('phase','phantom','finale') and tt<m.startup:
   dust(l,x,y,tt,d);_ring(l,CREAM,x,y-2,15+tt%12*2,4+tt%5,tt*.1,2)
   if tt>m.startup*.8:arcs(l,x,y-25,tt,d,32)
  if not m.projectile and m.startup<=tt<m.startup+m.active:impact(l,x+d*31,y-42,tt,23)
 s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='mirio' or f.state!='attack' or not f.move or 'ult' not in f.move.slot:continue
  t=f.move_f;a=round(175*max(0,min(1,t/9,(f.move.total-t)/13)));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((6,12,22,a))
  if 5<t<f.move.startup:
   x=f.x-cam;y=GROUND_Y-f.alt-42
   _ring(l,BLUE,x,y,25+t*.5,25+t*.5,t*.15,2)
  s.blit(l,(0,0));break

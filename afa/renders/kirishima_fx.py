"""Arcade impact effects inspired by the reference: gold rush, blue guard, red cut-in."""
import math,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _line,_poly,_ring,_pt
from renders.deku_new_fx import star
GOLD=(255,187,63);WHITE=(255,252,227);ORANGE=(255,105,29);RED=(216,31,37)
def rocks(s,x,y,t,n=13):
 for j in range(n):
  d=1 if j%2 else -1;u=((t+j*3)%35)/35;xx=x+d*(12+j*6)*u;yy=y-4-(22+j%5*13)*math.sin(math.pi*u);r=3+j%4*2
  q=[(xx-r,yy+r),(xx-r*.8,yy-r*.3),(xx+1,yy-r*1.4),(xx+r,yy-r*.2),(xx+r*.6,yy+r)]
  _poly(s,(45,39,40),q);_poly(s,(146,123,97),[q[0],q[1],q[2],(xx+1,yy+r)])
def guard(s,x,y,t,r):
 for j in range(4):_ring(s,(48+j*48,116+j*32,255),x,y,r+j*3,r+j*3,t*.1,2)
 for j in range(8):
  a=t*.15+j*math.tau/8;_line(s,WHITE,(x+math.cos(a)*r*.7,y+math.sin(a)*r*.7),(x+math.cos(a)*r,y+math.sin(a)*r),2)
def impact(s,x,y,t,d,r):
 star(s,x,y,r*(.8+.2*math.sin(t*.7)**2),t,ORANGE);star(s,x,y,r*.53,t+.9,GOLD)
 for j in range(4):_ring(s,(*GOLD,190-j*30),x,y,r*(.6+j*.27),r*(.5+j*.22),t*.14+j,2)
 for j in range(12):
  a=j*2.399+t*.12;rr=r*(.6+((j*19+t*4)%100)/100);xx=x+math.cos(a)*rr;yy=y+math.sin(a)*rr;_line(s,GOLD,(xx,yy),(xx-d*(12+j%5*8),yy+3),1+j%2)
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=min(w,h)*.44;fade=max(0,min(1,(t+1)/3,(life-t+1)/7))
 if k=='counter':guard(l,x-d*28,y,t,r*.65);impact(l,x+d*16,y,t,d,r*.53)
 elif k=='quake':
  g=GROUND_Y;rocks(l,x,g,t,24)
  for j in range(9):
   xx=x+(j-4)*w*.105;hh=(22+(j*13)%37)*min(1,(t+1)/6);_poly(l,(33,30,29),[(xx-13,g),(xx-8,g-hh*.6),(xx+3,g-hh),(xx+11,g)]);_poly(l,(154,137,110),[(xx-12,g),(xx+3,g-hh),(xx+1,g)])
  for j in range(4):_ring(l,WHITE,x,g-4,22+j*26+(t%8)*4,5+j*3,t*.12,2)
  impact(l,x,y,t,d,r*.75)
 else:
  # speed arcs converge into the central impact rather than floating energy balls
  for j in range(9):
   yy=y+(j-4)*h*.085;xx=x-d*(20+j%3*12);length=w*(.48+j%3*.18)
   _poly(l,(*ORANGE,155),[(xx-d*length,yy+5),(xx,yy-8),(xx+d*length*.22,yy),(xx,yy+8)]);_line(l,GOLD,(xx-d*length*.86,yy),(xx+d*length*.18,yy),3);_line(l,WHITE,(xx-d*length*.72,yy),(xx+d*length*.12,yy),1)
  impact(l,x,y,t,d,r*(1.4 if k=='finale' else 1.0));rocks(l,x,GROUND_Y,t,18)
  if k=='finale':
   for j in range(5):_ring(l,(*WHITE,180),x,y,r*(.75+j*.26),r*(.65+j*.17),t*.1+j,2)
 l.set_alpha(round(255*fade));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('kirishima:'):return False
 _,k,slot=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='kirishima':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=f.state_t;l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if getattr(f,'ki_charging',False):
  for j in range(10):
   a=j*2.4+t*.18;xx=x+math.cos(a)*(12+j*3);yy=y-8-((t*3+j*13)%35);_poly(l,(*GOLD,170),[(xx-5,yy),(xx+math.sin(a)*8,yy-17),(xx+5,yy)]);_line(l,WHITE,(xx,yy),(xx+math.sin(a)*5,yy-10),2)
  for j in range(3):_ring(l,WHITE,x,y-3,18+j*12,5+j*3,t*.13,2)
 if f.state in ('block','blockstun'):guard(l,x+d*13,y-44,t,29)
 if f.state=='dash' or (f.state=='attack' and abs(getattr(f,'vx',0))>250):
  for j in range(6):_line(l,GOLD,(x-d*(20+j*9),y-10-j*6),(x+d*8,y-12-j*6),2)
 if f.state=='attack' and f.move:
  from characters.kirishima import spec
  _,k,_=spec(f.move.slot);m=f.move;tt=f.move_f
  if k=='counter' and tt<m.startup:guard(l,x+d*12,y-42,tt,32)
  if k=='finale' and tt<m.startup:
   r=16+tt*.8;_ring(l,RED,x,y-38,r,r,tt*.15,3);_ring(l,WHITE,x,y-38,r*.8,r*.8,tt*.12,2)
  if not m.projectile and m.startup<=tt<m.startup+m.active:impact(l,x+d*33,y-42,tt,d,22)
 s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='kirishima' or f.state!='attack' or not f.move or 'ult' not in f.move.slot:continue
  from characters.kirishima import spec
  _,k,_=spec(f.move.slot);t=f.move_f;a=round(165*max(0,min(1,t/12,(f.move.total-t)/16)));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((22,5,8,a))
  if k=='finale' and 8<=t<f.move.startup:
   W,H=s.get_size();l.fill((65,4,10,220))
   for j in range(22):
    yy=(j*19+t*11)%H;_line(l,(216,27,34,220),(0,yy),(W,yy),3+j%4);_line(l,(255,224,208,230),(0,yy+1),(W,yy+1),1)
   import sprites
   from characters.kirishima import BASE
   cw=sprites.clip_canvas_width(f.data.rig);fr=sprites.render_pose(f.data.rig,dict(BASE,harden=2,arm_f=(85,135),arm_b=(54,154)),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY));bb=fr.get_bounding_rect();xx,yy,ww,hh=tuple(bb)
   if ww and hh:
    pic=pygame.transform.scale(fr.subsurface(bb),(round(ww*2.5),round(hh*2.5)));pic.set_alpha(220);l.blit(pic,(W//2-pic.get_width()//2,H//2-pic.get_height()//2))
  s.blit(l,(0,0));break

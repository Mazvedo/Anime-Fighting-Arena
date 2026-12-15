"""Chad's spiritual pressure: cyan shock front, amber rubble and impact sparks."""
import math,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _line,_poly,_ring,_pt
BLUE=(46,164,248);CYAN=(111,232,255);WHITE=(243,255,255);GOLD=(255,186,64);ORANGE=(255,89,23)
def burst(s,x,y,r,t,pal=(ORANGE,GOLD,WHITE)):
 for i,col in enumerate(pal):
  pts=[]
  for j in range(24):
   a=j*math.tau/24+t*.16;rr=r*(1-i*.27)*(1 if j%2==0 else .22+.10*math.sin(j+t))
   pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
  _poly(s,col,pts)
def aura(s,x,y,r,t):
 for j in range(9):
  xx=x+(j-4)*r*.16;h=r*(.65+.45*math.sin(j*3+t*.2)**2)
  pts=[(xx-r*.13,y),(xx-r*.20,y-h*.35),(xx-r*.07,y-h*.7),(xx+math.sin(j+t*.2)*r*.16,y-h),(xx+r*.15,y-h*.58),(xx+r*.12,y-h*.3),(xx+r*.19,y)]
  _poly(s,(*BLUE,165),pts);_poly(s,(*CYAN,200),[(xx+(px-xx)*.55,y+(py-y)*.83) for px,py in pts]);_poly(s,(*WHITE,210),[(xx+(px-xx)*.24,y+(py-y)*.59) for px,py in pts])
def rubble(s,x,y,w,h,t):
 for j in range(9):
  xx=x+(j-4)*w/9;rr=5+j%4*3;z=(t+j*2)%24/24;yy=y-math.sin(z*math.pi)*h*.55*(.7+j%3*.15)
  _poly(s,(67,49,36),[(xx-rr,yy),(xx-rr*.6,yy-rr),(xx+rr*.4,yy-rr*1.4),(xx+rr,yy-rr*.2),(xx+rr*.4,yy+rr*.4)])
  _poly(s,(145,108,67),[(xx-rr*.6,yy-rr),(xx+rr*.4,yy-rr*1.4),(xx+rr*.4,yy-rr*.3),(xx-rr*.6,yy)])
  _line(s,(79,54,33),(xx-rr*1.5,y+2),(xx+rr,y+4),2)
 for j in range(2):_ring(s,(*GOLD,155),x,y,w*(.23+j*.14),6+j*4,t*.1,2)
def blast(s,x,y,w,h,t,d):
 # Broad white-blue pressure cone, tapered to the point of origin.
 start=x-d*w*.46;length=w*min(1,(t+1)/5)
 for k,c in enumerate(((*BLUE,180),(*CYAN,220),(*WHITE,240))):
  top=[];bot=[]
  for j in range(25):
   q=j/24;xx=start+d*length*q;rr=h*(.14+.55*math.sin(math.pi*q*.85))*(1-k*.27)*(.82+.18*math.sin(q*32-t*.37)**2);yy=y+math.sin(q*13-t*.32)*h*.05
   top.append((xx,yy-rr));bot.append((xx,yy+rr))
  _poly(s,c,top+bot[::-1])
 for j in range(3):
  q=(t*.10+j/3)%1;xx=start+d*length*q;_ring(s,(*CYAN,180),xx,y,5+q*13,h*(.3+q*.36),t*.1,2)
 for j in range(15):
  q=(j*.137+t*.045)%1;xx=start+d*length*q;yy=y+math.sin(j*3.3+t*.13)*h*.46;_line(s,(*WHITE,190),(xx,yy),(xx-d*(10+j%4*7),yy),1+j%2)
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);fade=max(0,min(1,(t+1)/3,(life-t+1)/6));floor=y+h*.43
 if k in ('ground','rock','cataclysm'):
  rubble(l,x,floor,w,h,t);burst(l,x-d*w*.20,floor-10,min(38,h*.38),t)
  if k=='cataclysm':
   for j in range(4):aura(l,x+(j-1.5)*w/5,floor,h*.7,t+j*7)
 elif k in ('wave','quake','void'):
  blast(l,x,y,w,h,t,d)
  if t%6<3:burst(l,x+d*w*.24,y, min(42,h*.39),t)
 else:burst(l,x,y,30,t)
 l.set_alpha(round(255*fade));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('chad:'):return False
 _,k,slot=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='chad':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=getattr(f,'state_t',0);m=f.move if f.state=='attack' else None;l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if getattr(f,'ki_charging',False):
  aura(l,x,y-3,105,t);_ring(l,(*CYAN,180),x,y-3,31,7,t*.13,2)
 if f.state=='dash':
  for j in range(5):_line(l,(*CYAN,120-j*15),(x-d*16,y-12-j*7),(x-d*(62+j*7),y-12-j*7),2)
 if m:
  from characters.chad import spec
  _,k,n=spec(m.slot);tt=f.move_f
  if tt<m.startup and (m.projectile or k=='cinema'):
   q=tt/max(1,m.startup);aura(l,x+d*15,y-38,25+q*48,tt);_ring(l,(*CYAN,170),x+d*22,y-50,7+q*14,10+q*14,tt*.2,2)
  elif not m.projectile and m.startup<=tt<m.startup+m.active:
   r=tt-m.startup
   if k in ('cinema','rush','dash_decay'):
    if r%max(1,m.rehit)<3:burst(l,x+d*44,y-46,32 if k=='cinema' else 24,tt)
    for j in range(4):_line(l,(*CYAN,155),(x+d*10,y-35-j*6),(x+d*(50+j*8),y-38-j*6),2)
   elif k in ('drop','sweep'):rubble(l,x+d*23,y-3,75,46,tt)
   else:burst(l,x+d*32,y-(30 if k=='kick' else 52),18,tt)
 s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='chad' or f.state!='attack' or not f.move or 'ult' not in f.move.slot:continue
  t=f.move_f;end=f.move.total-12
  if t>end:continue
  l=pygame.Surface(s.get_size(),pygame.SRCALPHA);q=max(0,min(1,t/8,(end-t)/8));l.fill((5,19,38,round(140*q)))
  for j in range(3):
   yy=s.get_height()*(.80+j*.033);_line(l,(*BLUE,round(185*q)),(0,yy),(s.get_width(),yy),3);_line(l,(*CYAN,round(220*q)),(0,yy),(s.get_width(),yy),1)
  s.blit(l,(0,0));break

"""Non-graphic crimson/purple arcade effects, timed to the attack phases."""
import math,pygame
from settings import GROUND_Y
def _pt(p):return tuple(round(v) for v in p)
def _line(s,c,a,b,w=1):pygame.draw.line(s,c,_pt(a),_pt(b),max(1,round(w)))
def _poly(s,c,pts):pygame.draw.polygon(s,c,[_pt(p) for p in pts])
def _ring(s,c,x,y,rx,ry,t,w=2):
 pts=[_pt((x+rx*math.cos(t+i*math.tau/40),y+ry*math.sin(t+i*math.tau/40))) for i in range(41)]
 pygame.draw.lines(s,c,False,pts,max(1,round(w)))

def effect(s,k,x,y,w,h,t,d,form,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);q=min(1,max(0,t/max(1,life)));fade=max(0,min(1,(t+1)/4,(life-t+1)/6));red=(194,32,82) if form<2 else (149,48,180);hot=(255,82,108) if form<2 else (225,111,246);white=(255,235,240)
 r=min(w,h)*.45
 if k in ('thrust','whip','cross','lunge','vortex','barrage','spiral','finale'):
  num=4 if k in ('barrage','finale') else 3
  for j in range(num):
   pts=[];outer=[];inner=[];angle=t*.23+j*math.tau/num
   for i in range(25):
    u=i/24;xx=x+d*(u-.5)*w;yy=y+math.sin(u*math.pi*1.7+angle)*h*.31;ww=(2+7*math.sin(math.pi*u))*fade;pts.append((xx,yy));outer.append((xx,yy-ww));inner.append((xx,yy+ww))
   _poly(l,(*red,200),outer+inner[::-1]);_poly(l,(*hot,235),outer+pts[::-1]);_line(l,white,outer[10],outer[14],2)
 if k in ('spiral','vortex','barrage','burst','finale'):
  for j in range(4):_ring(l,(*hot,170),x,y,r*(.7+j*.24),r*(.38+j*.19),t*.15+j,2+j%2)
 if k=='pillar':
  for j in range(5):
   ww=w*(.42-j*.065);top=y-h*.72;_poly(l,(*red,95+j*25),[(x-ww,y+40),(x-ww*.55,top+math.sin(t*.3+j)*13),(x+ww*.5,top),(x+ww,y+40)])
  _line(l,white,(x,y+38),(x,y-h*.67),3)
 if k in ('burst','pillar','barrage','finale','spiral'):
  for j in range(3):_ring(l,(238,239,249,180),x,y+h*.27,r*(.9+j*.34),5+j*4,t*.08,2)
 # white starburst over the curved red effects
 a=t*.34;rr=r*(.28+.16*math.sin(t*.39)**2);pts=[]
 for j in range(20):
  theta=j*math.tau/20+a;rad=rr*(1 if j%2==0 else .24);pts.append((x+math.cos(theta)*rad,y+math.sin(theta)*rad))
 _poly(l,(*white,220),pts)
 for j in range(15):
  a=j*2.4+t*.1;rad=r*(.45+((j*23+t*5)%65)/65);px=x+math.cos(a)*rad;py=y+math.sin(a)*rad;_line(l,(*hot,195),(px,py),(px-d*(5+j%6),py+3),1)
 l.set_alpha(round(255*fade));s.blit(l,(0,0))

def projectile(s,p,cam,t):
 if not p.data.name.startswith('kaneki:'):return False
 _,k,form,slot=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,int(form),p.data.lifetime);return True

def fighter_fx(s,f,cam):
 if f.data.id!='kaneki':return
 x=f.x-cam;y=GROUND_Y-f.alt;form=f.data.rig['kaneki_form']
 if f.state=='kaneki_transform':
  from kaneki_evolution import DURATION
  t=f.kaneki_transform_t;u=t/DURATION;l=pygame.Surface(s.get_size(),pygame.SRCALPHA);p=math.sin(math.pi*u);color=(224,46,76) if form==0 else (177,63,219)
  for i in range(5):_ring(l,(*color,round(190*p)),x,y-40,16+i*12+p*30,12+i*7+p*28,t*.18+i,3)
  for i in range(3):_ring(l,(240,244,255,round(210*p)),x,y-2,20+i*16+p*32,5+i*4,t*.11,2)
  for i in range(23):
   a=i*2.4;px=x+math.sin(a+t*.07)*(25+i%6*6);py=y-((t*3+i*11)%100);_line(l,(*color,round(200*p)),(px,py),(px+3,py-9),2)
  if abs(u-.5)<.09:l.fill((255,235,244,round(150*max(0,1-abs(u-.5)/.09))))
  s.blit(l,(0,0));return
 if f.state=='attack' and f.move:
  from characters.kaneki import spec
  _,k,_=spec(f.move.slot,form);t=f.move_f
  if not f.move.projectile and f.move.startup<=t<f.move.startup+f.move.active:
   effect(s,k,x+f.facing*35,y-43,95,75,t-f.move.startup,f.facing,form,f.move.active)
  elif f.move.projectile and t<f.move.startup:
   l=pygame.Surface(s.get_size(),pygame.SRCALPHA);q=t/max(1,f.move.startup);_ring(l,(240,47,85,190),x,y-43,12+q*24,8+q*20,t*.17,2);s.blit(l,(0,0))

def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='kaneki':continue
  a=0
  if f.state=='kaneki_transform':a=round(155*math.sin(math.pi*min(1,f.kaneki_transform_t/90)))
  elif f.state=='attack' and f.move and 'ult' in f.move.slot:a=round(140*max(0,min(1,f.move_f/9,(f.move.total-f.move_f)/12)))
  if a>0:
   l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((15,5,19,a));s.blit(l,(0,0));break

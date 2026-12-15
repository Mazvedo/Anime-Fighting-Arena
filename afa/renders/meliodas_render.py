"""Procedural non-graphic fantasy VFX, sampled from the game's animation timeline."""
import math,pygame
from renders.sakura_render import line,poly,circle,ellipse
from characters.meliodas import spec
from settings import GROUND_Y
DARK=(28,11,54);VIOLET=(147,40,226);PINK=(251,89,223);WHITE=(255,250,255)
COL={'gold':(255,193,42),'blue':(35,184,255),'green':(81,236,87),'crescent':(223,208,255),'beam':(70,167,255),'pillar':(180,85,246),'burst':(255,152,49),'dark':(94,41,159),'red':(245,42,65),'vortex':(152,40,231),'storm':(134,32,224),'finale':(246,40,67)}
def arc(s,x,y,rx,ry,a,b,c,w):
 pts=[(round(x+rx*math.cos(a+(b-a)*i/32)),round(y+ry*math.sin(a+(b-a)*i/32))) for i in range(33)];pygame.draw.lines(s,c,False,pts,max(1,round(w)))
def spark(s,x,y,r,t,c,n=18):
 for j in range(n):
  a=j*2.399+t*.13;rr=r*(.2+((j*31+t*3)%100)/100);px=x+math.cos(a)*rr;py=y+math.sin(a)*rr;line(s,c if j%3 else WHITE,(px,py),(px+math.cos(a)*8,py+math.sin(a)*8),1+j%2)
def lightning(s,x,y,dx,dy,t,c):
 pts=[(round(x+dx*i/10+math.sin(i*3.4+t*.6)*8*(0<i<10)),round(y+dy*i/10+math.cos(i*2+t*.3)*5*(0<i<10))) for i in range(11)]
 for cc,w in ((c,8),(c,4),(WHITE,1)):pygame.draw.lines(s,cc,False,pts,w)
def effect(s,k,x,y,w,h,t,d=1):
 c=COL.get(k,(202,200,248));f=min(1,(t+3)/9);r=max(3,min(w,h)*.46*f)
 if k in ('beam','blue'):
  for hh,cc in ((h*.40,c),(h*.22,(166,237,255)),(h*.09,WHITE)):
   poly(s,cc,[(x-d*w*.5,y-hh),(x+d*w*.48,y-hh*.55),(x+d*w*.5,y+hh*.55),(x-d*w*.5,y+hh)])
  for j in range(4):arc(s,x-d*w*.35+j*13*d,y,8+j*6,h*.45,0,math.tau,WHITE,2)
  spark(s,x,y,r,t,c)
 elif k in ('pillar','green'):
  for j,cc in enumerate((c,(202,255,208) if k=='green' else (234,170,255),WHITE)):
   ww=w*(.42-j*.13)*f;poly(s,cc,[(x-ww,y+h*.45),(x-ww*.6,y-h*.49),(x+ww*.8,y-h*.49),(x+ww,y+h*.45)])
  for j in range(4):arc(s,x,y+h*.37-j*h*.2,w*.46*f,h*.12,t*.12+j,t*.12+j+5,c if j%2 else WHITE,3)
  spark(s,x,y,r,t,c,30)
 elif k in ('gold','burst'):
  for rr,cc in ((r,c),(r*.75,(255,221,102)),(r*.34,WHITE)):circle(s,cc,x,y,rr)
  for j in range(3):arc(s,x,y,r*(1+j*.12),r*(.6+j*.15),t*.11+j,t*.11+j+4,WHITE,2)
  spark(s,x,y,r*1.2,t,c)
 elif k in ('crescent','dark'):
  for j,cc in enumerate((DARK if k=='dark' else c,c,WHITE)):
   arc(s,x-d*w*.12,y,w*.43*f-j*3,h*.46*f-j*3,-1.6 if d==1 else 1.5,1.6 if d==1 else 4.7,cc,13-j*5)
  spark(s,x,y,r,t,c)
 elif k=='red':
  for j in range(4):lightning(s,x+(j-1.5)*w*.21,y-h*.47,(j-1.5)*12,h*.94,t+j,c)
  spark(s,x,y,r,t,c,24)
 else:
  for j in range(5):
   a=t*.09+j*1.26;arc(s,x,y,w*.44*f,h*.38*f,a,a+2.8,DARK,18);arc(s,x,y,w*.44*f,h*.38*f,a,a+2.6,c,5)
  if k in ('storm','finale'):
   for j in range(6):lightning(s,x-w*.42,y+(j-2.5)*h*.13,w*.84,math.sin(t*.2+j)*h*.32,t+j,c if k=='finale' else VIOLET)
  else:circle(s,DARK,x,y,r*.48);arc(s,x,y,r*.49,r*.49,0,math.tau,PINK,2)
  spark(s,x,y,r,t,c,28)
def projectile(s,p,cam,t):
 if not p.data.name.startswith('meliodas_video:'):return False
 effect(s,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);return True

def fighter_fx(s,f,cam):
 if not f.data.rig.get('meliodas_sprite'):return
 x=f.x-cam;y=GROUND_Y-f.alt;form=f.data.rig['meliodas_form'];t=f.t
 if f.state=='meliodas_transform':
  u=f.meliodas_transform_t/120;rr=20+42*math.sin(math.pi*u);effect(s,'vortex',x,y-42,rr*2,rr*2,f.meliodas_transform_t);lightning(s,x-30,y-100,45,85,t,(240,37,70));return
 if f.state=='attack' and f.move:
  k,_,n=spec(f.move.slot,form);t=f.move_f
  if f.move.startup<=t<f.move.startup+f.move.active and not f.move.projectile:
   c=(215,210,248) if not form else VIOLET;arc(s,x+f.facing*23,y-42,36,39,-1.6+t*.1,1.5+t*.1,c,5);spark(s,x+f.facing*35,y-42,25,t,c,8)
  if f.move.projectile and t<f.move.startup and t>3:
   c=COL.get(k,VIOLET);r=4+12*t/max(1,f.move.startup);circle(s,c,x+f.facing*22,y-53,r);circle(s,WHITE,x+f.facing*22,y-53,r*.42)
def backdrop(s,fighters,cam):
 for f in fighters:
  if not f.data.rig.get('meliodas_sprite'):continue
  if f.state=='meliodas_transform':alpha=round(180*max(0,math.sin(math.pi*f.meliodas_transform_t/120)));col=(35,0,54)
  elif f.state=='attack' and f.move and 'ult' in f.move.slot:
   alpha=round(155*max(0,min(1,f.move_f/10,(f.move.total-f.move_f)/12)));col=(24,4,45) if f.data.rig['meliodas_form'] else (12,21,38)
  else:continue
  l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((*col,alpha));s.blit(l,(0,0))

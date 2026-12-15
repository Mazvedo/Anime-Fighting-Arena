"""Red chakra, white impact bursts and stylized cinematic energy trails."""
import math,pygame
from settings import GROUND_Y
from renders.sakura_render import line,poly,circle,ellipse
from renders.ninja_rework_render import orb
RED=(255,49,45);HOT=(255,151,105);WHITE=(255,249,229)
def ring(s,x,y,rx,ry,t,col,width=2):
 pts=[(x+math.cos(t+i*math.tau/48)*rx,y+math.sin(t+i*math.tau/48)*ry) for i in range(49)]
 for a,b in zip(pts,pts[1:]):line(s,col,a,b,width)
def flare(s,x,y,r,t):
 circle(s,(255,55,41,95),x,y,r*1.25);circle(s,(255,132,88,170),x,y,r*.75)
 pts=[]
 for j in range(24):
  a=j*math.tau/24+t*.09;rr=r*(.24 if j%2 else 1.0+.32*math.sin(j*2.1+t*.3));pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
 poly(s,WHITE,pts);circle(s,(255,255,255),x,y,r*.24)
def effect(s,k,x,y,w,h,t,d=1,life=90):
 q=max(0,min(1,t/max(1,life)));en=max(0,min(1,(t+1)/4,(life-t+1)/5));r=max(4,min(w,h)*.4);l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if k=='rasengan':
  circle(l,(255,49,62,115),x,y,r*1.38);orb(l,x,y,r*.65,t)
  for j in range(3):ring(l,x,y,r*(.82+j*.14),r*(.40+j*.1),t*.15+j,(*HOT,180),2)
 elif k=='tails':
  for j in range(4):
   pts=[];a=[];b=[]
   for i in range(21):
    u=i/20;xx=x+d*w*(u-.52);yy=y+(j-1.5)*13+math.sin(u*4+t*.18+j)*h*.22;ww=9*math.sin(math.pi*u);a.append((xx,yy-ww));b.append((xx,yy+ww));pts.append((xx,yy))
   poly(l,(*RED,190),a+b[::-1]);poly(l,(*HOT,225),a+pts[::-1]);line(l,WHITE,a[-4],a[-1],2)
  flare(l,x+d*w*.25,y,r*.45,t)
 elif k=='wave':
  for j in range(6):
   xx=x-d*j*12;yy=y+math.sin(j*1.8+t*.2)*12;poly(l,(*RED,145),[(xx-d*65,yy+12),(xx,yy-21),(xx+d*34,yy),(xx,yy+16)]);line(l,(*HOT,220),(xx-d*42,yy),(xx+d*24,yy),3)
  flare(l,x+d*17,y,r*.5,t)
 elif k=='pillar':
  for j in range(6):
   ww=w*(.46-j*.06);top=y-h*.72;poly(l,(255,45+j*30,35+j*38,140+j*17),[(x-ww,y+45),(x-ww*.5,top+math.sin(t*.2+j)*15),(x+ww*.5,top),(x+ww,y+45)])
  for j in range(4):ring(l,x,y+35,w*(.22+j*.1),5+j*4,t*.1,(*WHITE,180),2)
 elif k in ('cinema','finale'):
  if t<12:
   for j,c in enumerate(((255,65,44),(255,159,47),(214,80,255))):ring(l,x,y,r*(.9+j*.16),r*(1+j*.1),t*.25,(*c,210),4)
  else:
   for j in range(6):
    xx=x+d*math.sin(t*.6+j*2)*w*.36;yy=y+math.cos(t*.43+j*2.2)*h*.30;line(l,(*RED,130),(xx-d*62,yy+3),(xx+d*36,yy),8);line(l,(*WHITE,220),(xx-d*40,yy),(xx+d*29,yy),2)
   flare(l,x+math.sin(t*.7)*w*.24,y+math.cos(t*.4)*h*.23,r*.55,t)
   if k=='finale' and q>.88:
    flare(l,x,y+30,r*(1+q),t);ring(l,x,y+45,w*.54,12,t,(*HOT,220),4)
 else:
  flare(l,x,y,r*(.7+.28*math.sin(t*.32)**2),t)
  for j in range(4):ring(l,x,y,r*(.6+j*.24),r*(.4+j*.16),t*.2+j,(*RED,160),3)
 for j in range(22):
  a=j*2.4+t*.13;rr=r*(.65+((j*19+t*3)%60)/60);px=x+math.cos(a)*rr;py=y+math.sin(a)*rr;line(l,(*HOT,185),(px,py),(px-d*(4+j%8),py+2),1+j%2)
 l.set_alpha(round(255*en));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('baryon:'):return False
 effect(s,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='naruto_baryon':return
 x=f.x-cam;y=GROUND_Y-f.alt;phase=f.t;l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 for j in range(13):
  u=(phase*.027+j/13)%1;px=x+math.sin(j*2.4+u*5)*37;py=y-u*110;circle(l,(255,67,42,round(140*(1-u))),px,py,2+j%3);line(l,(255,200,135,round(185*(1-u))),(px,py),(px+2,py-5),1)
 if f.state=='attack' and f.move:
  from characters.naruto_baryon import spec
  _,k,_=spec(f.move.slot);t=f.move_f
  if not f.move.projectile and f.move.startup<=t<f.move.startup+f.move.active:
   flare(l,x+f.facing*32,y-45,24,t)
   if k in ('rush','dashrush','dash','spin'): 
    for j in range(5):line(l,(*RED,170),(x-f.facing*(26+j*11),y-30-j*9),(x+f.facing*34,y-30-j*9),3)
  elif f.move.projectile and t<f.move.startup:
   q=t/max(1,f.move.startup);ring(l,x,y-45,15+q*37,8+q*29,t*.2,(*HOT,200),2)
 s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id=='naruto_baryon' and f.state=='attack' and f.move and f.move.projectile and f.move.projectile.name.split(':')[1] in ('cinema','finale'):
   a=round(150*max(0,min(1,f.move_f/10,(f.move.total-f.move_f)/12)));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((20,8,23,a));s.blit(l,(0,0));break

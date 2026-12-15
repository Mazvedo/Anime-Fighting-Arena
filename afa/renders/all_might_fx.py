"""Arcade wind pressure, golden aura, impact flashes and cinematic finish."""
import math,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _line,_poly,_ring,_pt
GOLD=(255,203,57);WHITE=(255,255,243);RED=(232,60,31);BLUE=(113,205,255)
def star(s,x,y,r,t,col=GOLD):
 pts=[]
 for i in range(24):
  a=i*math.tau/24+t*.08;rr=r*(.17 if i%2 else .7+.3*math.sin(i*2.3+t*.2)**2);pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
 for c,m in ((RED,1.14),(col,1),(WHITE,.48)):_poly(s,c,[(x+(xx-x)*m,y+(yy-y)*m) for xx,yy in pts])
def gust(s,x,y,r,t,d,vertical=False):
 for i in range(6):
  a=t*.12+i*.83;rx=r*(.32+i*.14);ry=rx*(1.35 if vertical else .62);pts=[(x+d*math.cos(a+j*.15)*rx,y+math.sin(a+j*.15)*ry) for j in range(29)]
  pygame.draw.lines(s,(126,184,221,145),False,[_pt(p) for p in pts],max(2,5-i//2));pygame.draw.lines(s,WHITE,False,[_pt(p) for p in pts],max(1,3-i//3))
 for i in range(13):
  yy=y+(i-6)*r*.13;xx=x+math.sin(i*2+t*.3)*r*.3
  _line(s,(231,249,255,200),(xx-d*r*.78,yy),(xx+d*r*.65,yy-5),1+i%2)
def aura(s,x,y,t,r=38):
 for j in range(12):
  xx=x+(j-5.5)*r*.15;hh=(.66+.34*math.sin(t*.19+j*2.1)**2)*r*2.5;ww=r*.22
  _poly(s,(255,141,21,130),[(xx-ww,y),(xx-ww*.8,y-hh*.4),(xx+math.sin(t*.18+j)*ww,y-hh),(xx+ww,y-hh*.42),(xx+ww,y)])
  _poly(s,(255,230,72,160),[(xx-ww*.5,y),(xx,y-hh*.8),(xx+ww*.7,y-hh*.25),(xx+ww*.5,y)])
 for j in range(3):_ring(s,(255,231,122,190),x,y-2,19+j*12,5+j*3,t*.12,2)
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);q=max(0,min(1,t/max(1,life)));r=min(w,h)*.48;grow=min(1,(t+1)/5);fade=max(0,min(1,(t+1)/2,(life-t+1)/4))
 if k in ('wind','windlow','crosswind','propel'):
  gust(l,x,y,r*1.3*grow,t,d);star(l,x+d*r*.25,y,r*.52*grow,t,(236,252,255))
 elif k=='tornado':
  for i in range(9):
   yy=y+(i-4)*h*.10;rr=r*(.45+.075*i);_ring(l,(192,230,255,200),x,yy,rr,rr*.22,t*.22+i,4);_ring(l,WHITE,x,yy-2,rr*.9,rr*.17,-t*.19+i,2)
  gust(l,x,y,r,t,d,True);star(l,x,y,r*.55,t)
 elif k=='quake':
  for i in range(10):
   xx=x+(i-4.5)*w*.09;hh=(14+(i*23)%50)*grow;ww=8+i%4*3;g=GROUND_Y
   _poly(l,(73,72,78),[(xx-ww,g),(xx-ww*.7,g-hh*.6),(xx+4,g-hh),(xx+ww,g)]);_poly(l,(155,147,130),[(xx-ww,g),(xx+4,g-hh),(xx+ww*.3,g)])
  for i in range(4):_ring(l,WHITE,x,GROUND_Y-4,r*(.55+i*.35)*grow,5+i*4,t*.1,2)
  gust(l,x,y,r,t,d);star(l,x,y,r*.75,t)
 elif k=='finale':
  # Full-screen warm radial streaks, white impact and rainbow pressure rings.
  for i in range(18):
   a=i*math.tau/18+t*.025;rr=max(s.get_size())*1.3;near=r*(.15+.15*math.sin(i*3+t*.2)**2);spread=.025+.025*(i%3)
   _poly(l,(255,181,43,175) if i%3 else (232,57,22,200),[(x+math.cos(a)*near,y+math.sin(a)*near),(x+math.cos(a-spread)*rr,y+math.sin(a-spread)*rr),(x+math.cos(a+spread)*rr,y+math.sin(a+spread)*rr)])
  for i,col in enumerate(((255,68,51),(255,210,60),(98,238,143),(76,201,255),(184,110,255))):_ring(l,(*col,220),x,y,r*(.50+i*.12),r*(.38+i*.08),t*.14+i,3)
  star(l,x,y,r*(.7+.3*math.sin(t*.18)**2)*grow,t);gust(l,x,y,r*.9,t,d)
  if q>.83:star(l,x,y,r*(1.1+q*.7),t,GOLD)
 else:
  for i in range(11):
   yy=y+(i-5)*h*.08;xx=x+math.sin(i*2.1+t*.31)*w*.24;_line(l,(255,196,45,200),(xx-d*w*.55,yy),(xx+d*w*.30,yy),3+i%3);_line(l,WHITE,(xx-d*w*.32,yy),(xx+d*w*.24,yy),1)
  gust(l,x,y,r,t,d);star(l,x+math.sin(t*.35)*w*.13,y+math.cos(t*.4)*h*.12,r*.75,t)
 for i in range(14):
  a=i*2.399+t*.1;rr=r*(.35+((i*19+t*4)%80)/65);xx=x+math.cos(a)*rr;yy=y+math.sin(a)*rr;_line(l,(255,226,129,190),(xx,yy),(xx+math.cos(a)*(7+i%8),yy+math.sin(a)*(7+i%8)),1+i%2)
 l.set_alpha(round(255*fade));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('all_might:'):return False
 _,k,slot=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='all_might':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=getattr(f,'state_t',0);l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if getattr(f,'ki_charging',False):aura(l,x,y,t,40)
 if f.state=='dash':
  gust(l,x-d*22,y-48,35,t,d)
  for i in range(6):_line(l,(255,221,105,160-i*18),(x-d*(26+i*18),y-20-i*12),(x+d*12,y-22-i*12),2)
 if f.state=='attack' and f.move:
  from characters.all_might import spec
  _,k,_=spec(f.move.slot);tt=f.move_f;m=f.move
  if m.projectile and tt<m.projectile_frame:
   if 'ult' in m.slot:aura(l,x,y,tt,26+min(16,tt*.35))
   if k=='finale':
    for i in range(5):_ring(l,(*GOLD,180),x+d*21,y-65,16+i*9,9+i*6,tt*.15,2)
  elif not m.projectile and m.startup<=tt<m.startup+m.active and k not in ('kick','sweep','throw'):
   star(l,x+d*39,y-58,18 if k in ('rush','rise','drop') else 12,tt)
 s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='all_might' or f.state!='attack' or not f.move or 'ult' not in f.move.slot:continue
  t=f.move_f;a=round(165*max(0,min(1,t/12,(f.move.total-t)/15)));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((34,19,7,a))
  for i in range(9):
   yy=(i*31+t*4)%s.get_height();xx=(i*97+t*13)%s.get_width();_line(l,(255,212,90,65),(xx-100,yy),(xx+110,yy),1+i%2)
  s.blit(l,(0,0));break

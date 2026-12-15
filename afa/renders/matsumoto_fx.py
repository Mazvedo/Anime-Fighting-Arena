"""Haineko: stylized drifting ash, silver slash trails and a rotating dark funnel."""
import math, random, pygame
from settings import GROUND_Y
from renders.kaneki_fx import _pt,_poly,_line,_ring
from renders.shanks_fx import crescent

def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);u=t/max(1,life);fade=max(0,min(1,(t+1)/4,(life-t+1)/9));r=random.Random(512)
 tornado=k=='finale';wide=k in ('storm','divine','cyclone');floor=k in ('wave','charge')
 # Different ash patterns: horizontal rolling mist or tapered rotating columns.
 n=22 if tornado else 12 if wide else 7
 for j in range(n):
  q=j/max(1,n-1);yy=y+(q-.5)*h*.85;rx=w*(.21+.22*q) if tornado else w*(.42-.10*q);ry=max(4,h*(.035 if tornado else .09));phase=t*.18+j*.73
  if floor:yy=y+h*.26+math.sin(j)*h*.1;rx=w*(.20+.16*q);ry=h*.08
  cx=x+math.sin(phase*.5)*w*.08+(q-.5)*w*.32*(1 if floor else .1)
  for i in range(4):
   a=phase+i*math.tau/4;pts=[];inner=[]
   for v in range(25):
    f=v/24;ang=a+f*2.5;rr=1-.18*math.sin(math.pi*f);px=cx+math.cos(ang)*rx;py=yy+math.sin(ang)*ry;pts.append((px,py));inner.append((cx+math.cos(ang)*rx*rr,yy+math.sin(ang)*ry*rr+2))
   col=[(40,39,43,170),(90,85,87,180),(152,145,140,165),(201,195,184,135)][i];_poly(l,col,pts+inner[::-1]);
 for i in range(180 if tornado else 96):
  q=r.random();a=r.random()*math.tau+t*.12;yy=y+(q-.5)*h*.94;rad=w*(.16+.25*q) if tornado else w*.48
  if floor:yy=y+h*.26+r.uniform(-h*.12,h*.12)
  xx=x+math.cos(a)*rad*r.uniform(.2,1);yy+=math.sin(a)*h*.04;col=r.choice([(62,59,64,210),(155,149,145,185),(220,215,204,185),(102,96,97,210)]);ln=r.uniform(1,9);_line(l,col,(xx,yy),(xx-d*ln,yy+math.sin(a)*2),1 if i%4 else 2)
 if k in ('cross','vortex','cyclone','divine'):
  for j in range(3):crescent(l,x,y+(j-1)*h*.2,w*.46,h*.24,t*.17+j*2,d,False)
 if k=='finale':
  for j in range(3):_ring(l,(225,224,230,145),x,y+h*.42,w*(.25+j*.11),5+j*3,t*.12,2)
 l.set_alpha(round(255*fade));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('matsumoto:'):return False
 _,k,slot=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def aura(l,x,y,t,p):
 for j in range(3):
  crescent(l,x,y-42,30+j*8,14+j*7,t*.10+j*2,1,False)
  _ring(l,(162,185,246,120),x,y-45,18+j*7,33+j*7,t*.04,1)
def fighter_fx(s,f,cam):
 if f.data.id!='matsumoto':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=getattr(f,'state_t',0);l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if f.state=='intro' or getattr(f,'ki_charging',False):aura(l,x,y,t,1)
 if f.state=='attack' and f.move:
  from characters.matsumoto import spec
  _,k,_=spec(f.move.slot);m=f.move;tt=f.move_f
  if m.projectile and tt<m.projectile_frame and k in ('storm','divine','finale','cyclone'):aura(l,x,y,tt,1)
  elif not m.projectile and m.startup<=tt<m.startup+m.active:
   if k not in ('kick','spin','sweep'):crescent(l,x+d*24,y-50,53,43,-1.5+tt*.26,d,False)
 s.blit(l,(0,0))
def intro_fx(s,x,y,u):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);aura(l,x,y,u*100,1);l.set_alpha(round(255*math.sin(math.pi*u)));s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='matsumoto' or f.state!='attack' or not f.move:continue
  from characters.matsumoto import spec
  _,k,_=spec(f.move.slot)
  if k not in ('storm','finale','cyclone') or 'ult' not in f.move.slot:continue
  u=f.move_f/max(1,f.move.total);p=max(0,min(1,u*8,(1-u)*8));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((12,17,38,round(135*p)));s.blit(l,(0,0))

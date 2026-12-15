"""Dark Shadow: animated raven silhouette, coiling tether, ink wisps and violet crescents."""
import math,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _pt,_line,_poly,_ring
INK=(12,9,24);BODY=(30,27,52);EDGE=(63,49,94);GLOW=(151,98,249);WHITE=(244,233,255);EYE=(255,226,97)
def ribbon(s,pts,width,col,inner=None):
 for j in range(len(pts)-1):
  a,b=pts[j:j+2];w=max(2,round(width*(.65+.35*j/max(1,len(pts)-2))));_line(s,col,a,b,w);pygame.draw.circle(s,col,_pt(b),max(1,w//2))
 if inner:
  for j in range(len(pts)-1):_line(s,inner,pts[j],pts[j+1],max(1,round(width*.18)))
def raven(s,x,y,r,d,t,claws=True):
 def p(a,b):return x+d*a*r,y+b*r
 def poly(pts,c):_poly(s,c,[p(a,b) for a,b in pts])
 wave=math.sin(t*.22)*.10
 poly([(-.5,.9),(-.9,.3),(-.7,-.15),(-1.15,-.8),(-.55,-.5),(-.72,-1.22),(-.13,-.78),(.02,-1.4),(.35,-.77),(.85,-1.05),(.65,-.45),(1.12,-.18),(.72,.07),(.62,.42),(.2,.8)],INK)
 poly([(-.48,.72),(-.7,.23),(-.49,-.18),(-.77,-.68),(-.26,-.45),(-.38,-.93),(.03,-.61),(.08,-1.08),(.37,-.54),(.61,-.72),(.49,-.28),(.87,-.15),(.48,.06),(.42,.35),(.07,.6)],BODY)
 poly([(-.49,.17),(-.35,-.26),(-.09,-.43),(.03,-.13),(-.12,.21),(-.3,.44)],EDGE)
 poly([(.15,-.34),(.64,-.43),(.48,-.12),(.27,-.09)],EYE)
 poly([(.30,-.32),(.43,-.35),(.37,-.16),(.30,-.17)],WHITE)
 poly([(.48,.01),(1.04,-.12),(.81,.13),(.49,.3)],(18,15,32))
 if claws:
  for side in (-1,1):
   yy=.43+side*.24+wave
   poly([(-.43,yy),(-.84,yy+.31),(-1.23,yy+.19),(-1.42,yy-.12),(-1.09,yy+.03),(-1.26,yy-.32),(-.85,yy-.10),(-.54,yy-.24)],INK)
   poly([(-.49,yy),(-.85,yy+.19),(-1.15,yy+.09),(-.89,yy-.01),(-.63,yy-.13)],EDGE)
def smoke(s,x,y,r,t):
 for j in range(16):
  a=j*math.tau/16+t*.023;rr=r*(.65+.35*math.sin(j*4+t*.17));px=x+math.cos(a)*rr;py=y+math.sin(a)*rr*.65
  _poly(s,(9,7,20,125),[(px-8,py+13),(px-13,py-4),(px+math.sin(j+t*.12)*13,py-24-j%4*8),(px+6,py-7),(px+9,py+8)])
  if j%3==0:pygame.draw.circle(s,(*GLOW,100),_pt((px,py)),2+j%2)
def arcs(s,x,y,rx,ry,t):
 for j in range(3):
  pts=[]
  for i in range(20):
   a=t*.12+j*math.tau/3+i*.085;pts.append((x+math.cos(a)*rx,y+math.sin(a)*ry))
  for i in range(len(pts)-1):
   w=1+round(5*math.sin(i*math.pi/19));_line(s,(*GLOW,180),pts[i],pts[i+1],w+5);_line(s,(*WHITE,240),pts[i],pts[i+1],w)
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);fade=max(0,min(1,(t+1)/4,(life-t+1)/7));q=min(1,(t+1)/8);base=y+h*.42
 if k in ('wave','ground'):
  end=x+d*w*.31*q;start=x-d*w*.46;pts=[(start+(end-start)*i/24,y+math.sin(i*math.pi/12+t*.16)*h*.17*(1-i/30)) for i in range(25)]
  ribbon(l,pts,max(8,h*.25),INK,EDGE);raven(l,end,y-8,max(12,h*.39)*q,d,t);smoke(l,x,y,w*.35,t)
 elif k=='rock':
  # Dark Shadow curls around the contact point.
  pts=[(x+math.cos(i*.23+t*.07)*w*.27,y+h*.35-i*h/110+math.sin(i*.23)*h*.10) for i in range(63)]
  ribbon(l,pts,max(6,h*.14),INK,EDGE);raven(l,pts[-1][0],pts[-1][1]-10,h*.35*q,d,t);_ring(l,(48,28,80,210),x,base,w*.42,8,t*.06,4)
 else:
  _ring(l,(8,7,17,220),x,base,w*.46,12,t*.1,5);smoke(l,x,y,w*.46,t)
  rr=min(w*.29,h*.48)*q;yy=y-h*.22*q;pts=[(x-d*w*.4*(1-i/20)+math.sin(i*.4+t*.1)*w*.10,base-(base-yy)*i/20) for i in range(21)]
  ribbon(l,pts,max(10,rr*.52),INK,EDGE);raven(l,x+d*w*.08,yy,rr,d,t)
  if k in ('cinema','cataclysm','void'):arcs(l,x,y,w*.40,h*.43,t)
  if k=='cinema':
   for j in range(3):
    z=(t+j*7)%21/21;xx=x+d*(z-.5)*w*.8;yy2=y+math.sin(z*math.tau+j)*h*.28
    raven(l,xx,yy2,rr*.42,d if j!=1 else -d,t+j*6,False)
    _line(l,(*WHITE,180),(xx-d*30,yy2+10),(xx+d*24,yy2-14),2)
  if k=='void':
   for j in range(7):
    z=(t*.045+j/7)%1;px=x+(j-3)*w*.13;py=base-z*h*.8
    _poly(l,(12,9,24,160),[(px-12,base),(px-8,py),(px+4,py-30),(px+12,base)])
  if t%9<3:
   for j in range(9):
    a=j*math.tau/9;_line(l,(*WHITE,220),(x+math.cos(a)*15,y+math.sin(a)*15),(x+math.cos(a)*45,y+math.sin(a)*45),2)
 l.set_alpha(round(fade*255));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 _,k,_=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='tokoyami':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=getattr(f,'state_t',0);m=f.move if f.state=='attack' else None
 if not(m or getattr(f,'ki_charging',False) or f.state in ('dash','block')):return
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if getattr(f,'ki_charging',False):
  _ring(l,(10,8,20,220),x,y,34,7,t*.12,4);smoke(l,x,y-52,40,t);raven(l,x-d*25,y-98,28,d,t,False)
 if f.state=='block':raven(l,x+d*15,y-48,32,d,t,False);_ring(l,(*GLOW,155),x+d*9,y-43,26,43,t*.1,2)
 if f.state=='dash':smoke(l,x-d*20,y-15,21,t)
 if m:
  from characters.tokoyami import spec
  _,k,n=spec(m.slot);tt=f.move_f
  if not m.projectile and k in ('rush','dash_decay','decay_end','rise','jab','cross','dash','spin','sweep','drop'):
   q=max(0,min(1,(tt+1)/5,(m.startup+m.active+8-tt)/7));end=x+d*(24+35*q);yy=y-(23 if k=='sweep' else 69 if k=='rise' else 48)
   if q>0:
    pts=[(x+d*(end-x)*d*i/16,y-38+(yy-y+38)*i/16+math.sin(i*.4+tt*.2)*8) for i in range(17)];ribbon(l,pts,12,INK,EDGE);raven(l,end,yy,18*q,d,tt)
  elif m.projectile and tt<m.startup:
   q=tt/max(1,m.startup);smoke(l,x,y-46,12+q*30,tt);raven(l,x-d*15,y-55-q*23,10+q*19,d,tt,False)
 s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='tokoyami' or f.state!='attack' or not f.move or 'ult' not in f.move.slot:continue
  t=f.move_f;end=f.move.startup+min(36,f.move.projectile.lifetime if f.move.projectile else f.move.active)+8
  if t>end:continue
  l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((5,4,14,round(190*min(1,(t+1)/8,(end-t+1)/8))))
  for j in range(12):
   yy=(j*43+t*4)%s.get_height();_line(l,(75,63,121,130),(0,yy),(s.get_width(),yy),1+j%3)
  s.blit(l,(0,0));break

"""Non-graphic anime explosion effects for Bakugo's arcade attacks."""
import math,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _line,_poly,_ring,_pt
from renders.bakugo_sprite import sprite
RED=(191,41,14); ORANGE=(255,113,19); GOLD=(255,193,54); WHITE=(255,249,211)
def burst(s,x,y,r,t,seed=0):
 r=max(3,r); a=t*.07+seed; pts=[]
 for i in range(28):
  z=i*math.tau/28+a;rr=r*(.67+.31*math.sin(i*2.7+seed+t*.17)**2 if i%2==0 else .39+.13*math.sin(i*1.9+t*.12)**2);pts.append((x+math.cos(z)*rr,y+math.sin(z)*rr))
 for col,m in ((RED,1.16),(ORANGE,1),(GOLD,.73),(WHITE,.39)):
  _poly(s,col,[(x+(xx-x)*m,y+(yy-y)*m) for xx,yy in pts])
 for i in range(9):
  z=i*2.399+a;rr=r*(.68+(i*13%9)/15);xx=x+math.cos(z)*rr;yy=y+math.sin(z)*rr
  _line(s,(255,214,111),(xx,yy),(xx+math.cos(z)*r*.27,yy+math.sin(z)*r*.27),1+i%3)
def smoke(s,x,y,r,t,seed=0):
 for i in range(6):
  z=i*2.399+seed;rr=r*(.22+.07*(i%3));xx=x+math.cos(z)*r*.48;yy=y+math.sin(z)*r*.43-t*.35
  pygame.draw.circle(s,(37+i%3*13,34+i%3*12,40+i%3*12,175),_pt((xx,yy)),max(1,round(rr)))
  pygame.draw.circle(s,(86,77,75,140),_pt((xx-rr*.15,yy-rr*.25)),max(1,round(rr*.55)))
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=min(w,h)*.48;fade=max(0,min(1,(t+1)/3,(life-t+1)/9));grow=min(1,(t+2)/7)
 if k=='ap':
  # Long narrow yellow-white projectile with orange exhaust and dark smoke.
  for i in range(5):
   xx=x-d*(i*13+8);smoke(l,xx,y,12+i*2,t%8,i)
  for c,hh in ((RED,12),(ORANGE,8),(GOLD,5),(WHITE,2.5)):
   _poly(l,c,[(x-d*w*.65,y),(x-d*w*.25,y-hh),(x+d*w*.38,y-hh*.44),(x+d*w*.55,y),(x+d*w*.38,y+hh*.44),(x-d*w*.25,y+hh)])
  burst(l,x+d*w*.4,y,max(6,r*.62),t,1)
 elif k in ('howitzer','cluster','mine','grenade'):
  count=9 if k=='howitzer' else 7 if k=='cluster' else 4
  for i in range(count):
   a=i*2.399;xx=x+math.cos(a)*(w*.29)*grow;yy=y+math.sin(a)*(h*.28)*grow
   pulse=((t+i*4)%19)/19;rr=r*(.52+.43*math.sin(math.pi*pulse))*grow
   smoke(l,xx,yy,rr*1.18,t%15,i);burst(l,xx,yy,rr,t,i)
  if k=='howitzer':
   for i in range(4):
    a=t*.21+i*math.tau/4
    pts=[(x+math.cos(a+j*.13)*(r*.50+j*r*.035),y+math.sin(a+j*.13)*(r*.38+j*r*.025)) for j in range(24)]
    pygame.draw.lines(l,RED,False,[_pt(p) for p in pts],9);pygame.draw.lines(l,GOLD,False,[_pt(p) for p in pts],3)
   burst(l,x,y,r*1.03*grow,t,7)
  if k in ('mine','grenade','howitzer'):
   for i in range(3):_ring(l,(255,226,154,180),x,min(GROUND_Y-3,y+h*.38),r*(.55+i*.38)*grow,5+i*5,t*.06,2)
 else:burst(l,x,y,r*grow,t)
 for i in range(21):
  a=i*2.399;dist=r*(.4+((i*17+t*4)%95)/70);xx=x+math.cos(a)*dist;yy=y+math.sin(a)*dist
  _line(l,(255,219,121,210),(xx,yy),(xx+math.cos(a)*(4+i%8),yy+math.sin(a)*(4+i%8)),1+i%2)
 l.set_alpha(round(255*fade));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('bakugo:'):return False
 _,k,slot=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='bakugo':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=getattr(f,'state_t',0);l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if getattr(f,'ki_charging',False):
  for j in range(5):burst(l,x+(j-2)*11,y-16-((t*2+j*13)%38),7+j%3*3,t,j)
  for j in range(3):_ring(l,(255,163,57,160),x,y-3,17+j*13,5+j*3,t*.1,2)
 if f.state=='dash':
  smoke(l,x-d*27,y-19,20,t,2);burst(l,x-d*22,y-32,15,t)
 if f.state=='attack' and f.move:
  from characters.bakugo import spec
  _,k,_=spec(f.move.slot);tt=f.move_f;m=f.move
  if m.projectile and tt<m.projectile_frame:
   u=tt/max(1,m.projectile_frame)
   burst(l,x+d*22,y-46,5+11*u,tt,2)
   if k=='howitzer':
    for j in range(3):_ring(l,(255,187,67,180),x,y-40,12+j*12+u*20,8+j*8+u*12,tt*.12,2)
  elif not m.projectile and m.startup<=tt<m.startup+m.active and k not in ('kick','sweep','throw'):
   burst(l,x+d*34,y-43,16 if k in ('rush','rise','slam') else 10,tt,3)
 s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='bakugo' or f.state!='attack' or not f.move or 'ult' not in f.move.slot:continue
  t=f.move_f;a=round(158*max(0,min(1,t/12,(f.move.total-t)/15)));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((36,9,7,a))
  for i in range(10):
   yy=(i*31+t*4)%s.get_height();xx=(i*97+t*13)%s.get_width();_line(l,(255,115,33,55),(xx-90,yy),(xx+100,yy),1+i%2)
  s.blit(l,(0,0));break

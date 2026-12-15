"""Shinjuku Sukuna effects aligned with the original Sukuna domain visuals."""
import math,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _line,_poly,_ring
from renders.chad_fx import burst,rubble
RED=(234,24,51);PINK=(255,114,150);WHITE=(255,249,248);DARK=(28,6,19)

def cut(s,x,y,length,angle,t,white=False):
 dx,dy=math.cos(angle),math.sin(angle);nx,ny=-dy,dx;r=length/2;w=3+5*math.sin(math.pi*max(0,min(1,t)))
 for i,c in enumerate(((RED if not white else (128,98,120)),PINK if not white else (205,195,215),WHITE)):
  z=w*(1-i*.28);_poly(s,c,[(x-dx*r,y-dy*r),(x-dx*r*.18+nx*z,y-dy*r*.18+ny*z),(x+dx*r,y+dy*r),(x+dx*r*.18-nx*z,y+dy*r*.18-ny*z)])

def flame(s,x,y,w,h,t):
 for j in range(12):
  xx=x+(j-5.5)*w/16;hh=h*(.55+.45*math.sin(j*2.1+t*.25)**2)
  for i,c in enumerate(((202,25,12),(255,92,15),(255,197,53),WHITE)):
   r=w*.13*(1-i*.20);ht=hh*(1-i*.13);_poly(s,c,[(xx-r,y),(xx-r*1.3,y-ht*.32),(xx-r*.35,y-ht*.63),(xx+math.sin(j+t*.15)*r,y-ht),(xx+r*.5,y-ht*.60),(xx+r*1.25,y-ht*.3),(xx+r,y)])
 for j in range(18):
  q=(j*.17+t*.045)%1;xx=x+math.sin(j*8.7)*w*.54;yy=y-q*h;_line(s,(255,195,80),(xx,yy),(xx+math.sin(j)*10,yy-8-j%5),2)

def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);fade=max(0,min(1,(t+1)/3,(life-t+1)/7))
 if k=='flame':
  flame(l,x,y+h*.43,w*.72,h*1.65,t);_ring(l,(255,90,24,210),x,y+h*.43,w*.45,12,t*.1,3)
 elif k=='beam':
  cut(l,x,y,w,0,.8,True);_line(l,(255,255,255),(x-w*.48,y),(x+w*.48,y),4)
 elif k in ('storm','shrine'):
  if k=='shrine':rubble(l,x,y+h*.36,w*.8,h*.45,t)
  for j in range(11):
   a=j*2.399+t*.23;xx=x+math.sin(j*5.31+t*.10)*w*.34;yy=y+math.cos(j*7.13+t*.15)*h*.38;cut(l,xx,yy,w*(.6+.32*math.sin(j+t)**2),a,(t%4)/4,True)
   if j%3==0:_line(l,(21,12,22),(xx-math.cos(a)*w*.39,yy-math.sin(a)*w*.39),(xx+math.cos(a)*w*.39,yy+math.sin(a)*w*.39),2)
  if t%4<2:burst(l,x+d*w*.15,y-h*.14,32,t,pal=(RED,(255,174,93),WHITE))
 elif k=='ground':
  rubble(l,x,y+h*.40,w,h,t)
  for j in range(4):cut(l,x+(j-1.5)*w/5,y+h*.15,w*.65,-.55+j*.3,(t%8)/8)
 else:
  for j in range(1 if k=='slash' else 3):
   a=(-.10 if k=='slash' else -.9+j*.85)+math.sin(t*.2+j)*.13;cut(l,x+d*math.sin(t*.13)*w*.09,y+j*8-7,w*.95,a*d,(t%8)/8)
 l.set_alpha(round(fade*255));s.blit(l,(0,0))

def projectile(s,p,cam,t):
 _,k,slot=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True

def fighter_fx(s,f,cam):
 if f.data.id!='sukuna_shinjuku':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=getattr(f,'state_t',0);m=f.move if f.state=='attack' else None;l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if getattr(f,'ki_charging',False):
  for j in range(12):
   q=(t*.04+j/12)%1;xx=x+math.sin(j*2.4)*25*(1-q);yy=y-q*105;_line(l,(*RED,180), (xx,yy),(xx+math.sin(j)*5,yy-10),2)
  _ring(l,(*RED,190),x,y-2,30,7,t*.12,2)
 if f.state=='dash':
  for j in range(5):_line(l,(20,16,31,170-j*20),(x-d*12,y-20-j*12),(x-d*(70+j*6),y-20-j*12),2)
 if m:
  from characters.sukuna_shinjuku import spec,is_shadow_slot
  if is_shadow_slot(m.slot):
   s.blit(l,(0,0));return
  _,k,n=spec(m.slot);tt=f.move_f
  if tt<m.startup and m.projectile:
   q=tt/max(1,m.startup);_ring(l,(*RED,190),x+d*18,y-51,7+q*19,8+q*20,tt*.2,2)
   if k=='flame':flame(l,x+d*23,y-38,28,30+q*18,tt)
  elif not m.projectile and m.startup<=tt<m.startup+m.active:
   if k=='dash_decay':
    for j in range(5):_line(l,(16,10,21,200-j*25),(x-d*5,y-25-j*12),(x-d*(80+j*8),y-25-j*12),4)
    cut(l,x+d*45,y-51,95,math.sin(tt*.6),.6,True)
   elif k in ('rush','decay_end'):cut(l,x+d*45,y-51,95,math.sin(tt*.6),.6)
   else:burst(l,x+d*32,y-(30 if k=='kick' else 52),18,tt,pal=(RED,PINK,WHITE))
 s.blit(l,(0,0))

def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='sukuna_shinjuku' or f.state!='attack' or not f.move or 'ult' not in f.move.slot:continue
  from characters.sukuna_shinjuku import spec,is_shadow_slot
  if is_shadow_slot(f.move.slot):continue
  _,k,_=spec(f.move.slot);t=f.move_f;end=f.move.total-12
  if t>end or k=='shrine':continue
  l=pygame.Surface(s.get_size(),pygame.SRCALPHA);q=max(0,min(1,t/8,(end-t)/12));l.fill((7,5,15,210 if k=='storm' else 125))
  if k=='storm' and t>f.move.startup:
   for j in range(8):cut(l,s.get_width()*(.15+.7*((j*.618+t*.015)%1)),s.get_height()*(.15+.65*((j*.414+t*.021)%1)),s.get_width()*.85,j*2.399+t*.04,.7,True)
  for j in range(6):
   yy=s.get_height()*(.15+j*.13);_line(l,(*RED,80),(0,yy),(s.get_width(),yy+math.sin(j+t*.03)*24),1)
  l.set_alpha(round(q*255));s.blit(l,(0,0));break

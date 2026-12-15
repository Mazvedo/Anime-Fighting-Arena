"""Blue flame ribbons, rotating vortex and towering arcade fire effects."""
import math,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _line,_poly,_ring,_pt
BLUE=(24,59,223);MID=(30,118,255);CYAN=(67,222,255);ICE=(187,255,255);WHITE=(245,255,255)
def ribbon(s,x,y,dx,dy,length,width,t,seed=0):
 n=max(1,math.hypot(dx,dy));ux,uy=dx/n,dy/n;nx,ny=-uy,ux
 def point(q,v):return (x+ux*q*length+nx*v,y+uy*q*length+ny*v)
 # Wavy tapered tongues, with a blue shell and white-hot core.
 for color,m,shift in ((BLUE,1.2,0),(MID,1,0),(CYAN,.72,.06),(ICE,.43,.10),(WHITE,.23,.12)):
  top=[];bottom=[]
  for i in range(19):
   q=i/18;en=(math.sin(math.pi*q)**.66)*(.86+.14*math.sin(q*28-t*.37+seed));off=width*.30*math.sin(q*13-t*.25+seed)*math.sin(math.pi*q);z=width*m*en*(.74+.26*math.sin(q*41+t*.26+seed)**2)
   top.append(point(q*(1-shift),off+z));bottom.append(point(q*(1-shift),off-z))
  _poly(s,color,top+bottom[::-1])
def vortex(s,x,y,r,t):
 for j in range(5):
  a=t*.19+j*math.tau/5;pts=[]
  for i in range(32):
   q=i/31;z=a+q*2.65;rr=r*(.42+.65*q);pts.append((x+rr*math.cos(z),y+rr*math.sin(z)))
  for color,w in ((BLUE,13),(MID,9),(CYAN,6),(WHITE,2)):
   pygame.draw.lines(s,color,False,[_pt(p) for p in pts],max(1,round(w*r/65)))
  x1,y1=pts[-1];ribbon(s,x1,y1,math.cos(a+2.65),math.sin(a+2.65),r*.52,r*.12,t,j)
 _ring(s,(116,244,255),x,y,r*.56,r*.56,t*.09,2)
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);grow=min(1,(t+2)/7);fade=max(0,min(1,(t+1)/3,(life-t+1)/8));g=GROUND_Y
 if k=='beam':
  sx=x-d*w*.5
  for j in range(7):
   yy=y+(j-3)*h*.09;ribbon(l,sx,yy,d,math.sin(j*2+t*.13)*.10,w*(.87+j%3*.07)*grow,h*(.10+j%3*.035),t,j)
  ribbon(l,sx,y,d,0,w*grow,h*.23,t,9)
  vortex(l,sx+d*w*.95,y,26+7*math.sin(t*.2),t)
 elif k=='orb':vortex(l,x,y,min(w,h)*.39*grow,t)
 elif k in ('pillar','wall','groundfire','finale'):
  n=9 if k=='finale' else 7 if k in ('wall','groundfire') else 4
  for j in range(n):
   xx=x+(j-(n-1)/2)*w/(n+1);height=(h*.25 if k=='groundfire' else h*(.6+.38*math.sin(j*2.9+t*.14)**2))*grow
   ribbon(l,xx,g+3,math.sin(j*2.4+t*.09)*.30,-1,height,max(9,w/n*.42),t,j)
  for j in range(5):ribbon(l,x+(j-2)*w*.10,g-5,d*(1 if j%2 else -1),-.55,w*.36*grow,11+j%3*3,t,j+10)
  if k=='finale':vortex(l,x,y,65*grow,t)
 elif k=='wave':
  for j in range(7):
   xx=x+d*(j-3)*w*.10;rr=h*(.65+j*.05)*grow;pts=[]
   for i in range(30):
    q=i/29;a=-1.4+q*2.5;pts.append((xx+d*(math.cos(a)-.5)*w*.27,y+math.sin(a)*rr*.50))
   for col,ww in ((BLUE,17),(MID,12),(CYAN,7),(WHITE,3)):pygame.draw.lines(l,col,False,[_pt(p) for p in pts],ww)
   ribbon(l,xx,g,d*.48,-1,h*.65*grow,14+j%3*4,t,j)
 for j in range(28):
  a=j*2.399+t*.11;rr=(.25+((j*19+t*3)%100)/100)*min(w,h)*.5;xx=x+math.cos(a)*rr;yy=y+math.sin(a)*rr
  _line(l,(*CYAN,180),(xx,yy),(xx+d*(4+j%9),yy-7-j%6),1+j%2)
 l.set_alpha(round(255*fade));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('dabi:'):return False
 _,k,slot=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='dabi':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=getattr(f,'state_t',0);l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if getattr(f,'ki_charging',False):
  for j in range(6):ribbon(l,x+(j-2.5)*9,y-3,math.sin(j+t*.1)*.3,-1,30+j%3*12,6,t,j)
  for j in range(3):_ring(l,(89,225,255,170),x,y-3,15+j*12,4+j*3,t*.12,2)
 if f.state=='dash':ribbon(l,x-d*10,y-8,-d,-.25,54,8,t)
 if f.state=='attack' and f.move:
  from characters.dabi import spec
  _,k,_=spec(f.move.slot);m=f.move;tt=f.move_f
  if m.projectile and tt<m.projectile_frame:
   u=tt/max(1,m.projectile_frame);ribbon(l,x+d*21,y-43,d*.4,-1,18+24*u,7+5*u,tt)
   if k in ('orb','finale'):vortex(l,x+d*22,y-43,12+18*u,tt)
  elif not m.projectile and m.startup<=tt<m.startup+m.active and k in ('rush','rise','drop'):
   ribbon(l,x+d*24,y-40,d,-.3,45,12,tt)
 s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='dabi' or f.state!='attack' or not f.move or 'ult' not in f.move.slot:continue
  t=f.move_f;a=round(168*max(0,min(1,t/12,(f.move.total-t)/16)));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((4,8,38,a));s.blit(l,(0,0));break

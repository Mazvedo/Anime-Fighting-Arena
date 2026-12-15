"""Original procedural ice effects based on the supplied montage."""
import math,pygame
from characters.hitsugaya import spec
from renders.sakura_render import line,poly,circle,ellipse
from settings import GROUND_Y
BLUE=(52,151,226);CYAN=(125,228,255);WHITE=(245,255,255);DEEP=(34,89,171)
def shard(s,x,y,w,h,tilt=0):
 tip=(x+tilt,y-h);base=(x,y);l=(x-w*.45,y-h*.34);r=(x+w*.45,y-h*.36)
 poly(s,BLUE,[base,l,tip,r]);poly(s,CYAN,[base,l,tip,(x,y-h*.3)]);poly(s,WHITE,[tip,(x,y-h*.3),r]);line(s,WHITE,tip,base,1)
def snow(s,x,y,w,h,t,n=24):
 for i in range(n):
  q=((i*37+t*3)%100)/100;xx=x+math.sin(i*3.8+q*4)*w*.55;yy=y-h*q
  if i%5==0:
   for j in range(3):
    a=j*math.pi/3+t*.025;dx=math.cos(a)*4;dy=math.sin(a)*4;line(s,WHITE,(xx-dx,yy-dy),(xx+dx,yy+dy))
  else:circle(s,CYAN,xx,yy,1+i%2)
def star(s,x,y,r,t):
 for c,f in ((BLUE,1.15),(CYAN,.85),(WHITE,.5)):
  pts=[]
  for j in range(16):
   a=j*math.tau/16+t*.025;rr=r*f*(1 if j%2==0 else .20);pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
  poly(s,c,pts)
def effect(s,k,x,y,w,h,t,d=1):
 if k in ('spikes','storm','pillar'):
  base=y+min(55,h*.28)
  if k=='pillar':
   for c,f in ((BLUE,1),(CYAN,.75),(WHITE,.40)):
    ww=w*f*(.85+.12*math.sin(t*.2));poly(s,c,[(x-ww*.5,base),(x-ww*.4,base-h),(x+ww*.4,base-h),(x+ww*.5,base)])
   for j in range(5):shard(s,x+(j-2)*w*.18,base,w*.27,h*.45,math.sin(j)*18)
  else:
   n=13 if k=='storm' else 7
   for j in range(n):
    xx=x+(j-(n-1)/2)*w/n;hh=h*(.42+.58*abs(math.sin(j*2.1+t*.05)));shard(s,xx,base,w/n*1.7,hh,math.sin(j*2)*19)
  ellipse(s,CYAN,x,base,w*.52,9,3);snow(s,x,base,w,h,t,44)
 elif k=='dragon':
  pts=[(x+d*(i/20-.5)*w,y+math.sin(i*.42-t*.11)*h*.24) for i in range(21)]
  for c,f in ((DEEP,1.0),(BLUE,.75),(CYAN,.5),(WHITE,.22)):pygame.draw.lines(s,c,False,[(round(a),round(b)) for a,b in pts],max(1,round(h*.40*f)))
  for i in range(2,19,3):a,b=pts[i];shard(s,a,b,18,22,-d*12)
  a,b=pts[-1];poly(s,CYAN,[(a-d*15,b-18),(a+d*25,b-8),(a+d*35,b),(a+d*17,b+10),(a-d*15,b+10)]);poly(s,WHITE,[(a-d*10,b-15),(a+d*25,b-8),(a+d*10,b-3)]);circle(s,DEEP,a+d*12,b-4,2);snow(s,x,y+h*.4,w,h,t,22)
 elif k=='star':
  star(s,x,y,min(w,h)*.46,t);snow(s,x,y+h*.5,w,h,t,22)
 elif k in ('wave','charge'):
  for j in range(5):
   xx=x+d*(j-2)*w*.15;shard(s,xx,y+h*.25,w*.30,h*(.55+.25*math.sin(j+t*.1)),d*30)
  for c,f in ((BLUE,1),(CYAN,.7),(WHITE,.3)):poly(s,c,[(x-d*w*.5*f,y),(x+d*w*.22*f,y-h*.25*f),(x+d*w*.5*f,y),(x+d*w*.22*f,y+h*.2*f)])
  snow(s,x,y+h*.4,w,h,t,24)
 else:
  start=t*.11-1.7;pts=[]
  for j in range(26):
   a=start+j*.12;pts.append((x+d*math.cos(a)*w*.50,y+math.sin(a)*h*.50))
  for c,v in ((BLUE,10),(CYAN,6),(WHITE,2)):pygame.draw.lines(s,c,False,[(round(a),round(b)) for a,b in pts],v)
  snow(s,x,y+h*.35,w,h,t,14)
def projectile(s,p,cam,t):
 if not p.data.name.startswith('hitsugaya_video:'):return False
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(l,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(l,(0,0));return True
def backdrop(s,fighters,cam):
 from hitsugaya_evolution import backdrop as evolve_backdrop
 for f in fighters:
  if f.state=='hitsugaya_transform':evolve_backdrop(s,f,cam)
 for f in fighters:
  if not f.data.id.startswith('hitsugaya') or f.state!='attack' or not f.move or 'ult' not in f.move.slot:continue
  t=f.move_f;w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA);l.fill((5,28,56,100));s.blit(l,(0,0));l=pygame.Surface((w,h),pygame.SRCALPHA);snow(l,f.x-cam,GROUND_Y,w*.8,h,t,32);s.blit(l,(0,0))
def fighter_fx(s,f,cam):
 if f.state=='hitsugaya_transform':
  from hitsugaya_evolution import foreground
  foreground(s,f,cam);return
 if not f.data.id.startswith('hitsugaya') or f.state!='attack' or not f.move:return
 k=spec(f.move.slot,f.data.rig["hitsugaya_form"])[1];t=f.move_f;l=pygame.Surface(s.get_size(),pygame.SRCALPHA);x=f.x-cam;y=GROUND_Y-f.alt
 if f.move.projectile:
  if t<f.move.startup:ellipse(l,CYAN,x,y,35+6*math.sin(t*.2),9,2);snow(l,x,y,60,110,t,20)
 elif k not in ('kick','punch') and f.move.startup<=t<f.move.startup+f.move.active+4:effect(l,k,x+f.facing*40,y-45,112,85,t,f.facing)
 s.blit(l,(0,0))
def intro_fx(s,x,y,u,d):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);t=round(u*168);q=math.sin(math.pi*u);ellipse(l,CYAN,x,y-2,36+30*q,7,2);snow(l,x,y,120,140,t,24);s.blit(l,(0,0))

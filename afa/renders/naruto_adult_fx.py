"""Adult Naruto's game-rendered chakra effects and animated shadow clones."""
import math
from functools import lru_cache
import pygame
from settings import GROUND_Y
from renders.sakura_render import circle,line,poly,ellipse

def orb(s,x,y,r,t):
 r=max(2,r)
 # Multiple rounded light layers and rotating curved strands, with a white core.
 for q,c in ((1.23,(41,123,220,48)),(1.12,(63,175,255,112)),(1.0,(38,140,244)),(.91,(111,219,255)),(.68,(166,241,255)),(.39,(248,255,255))):circle(s,c,x,y,r*q)
 for j in range(9):
  a=j*math.tau/9+t*.25;pts=[]
  for i in range(18):
   v=i/17;rr=r*(.18+.8*v);ang=a+v*3.6;pts.append((x+rr*math.cos(ang),y+rr*math.sin(ang)*.94))
  for i in range(1,len(pts)):line(s,(225,253,255),pts[i-1],pts[i],max(1,r*.055))
 for j in range(12):
  a=j*math.tau/12-t*.12;rr=r*(1.13+.09*math.sin(t*.2+j));circle(s,(197,241,255,200),x+rr*math.cos(a),y+rr*math.sin(a),max(1,r*.04))

def projectile(s,p,cam,t):
 if getattr(p.owner.data,'id','')!='naruto_adulto' or 'rasen' not in p.data.name.casefold().replace(' ',''):return False
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);x=p.x-cam;y=p.y;r=min(p.data.size)*.45;age=p.age
 orb(l,x,y,r,age)
 if p.data.shuriken or getattr(p.data,'supreme_rasenshuriken',False) or getattr(p.data,'giant_shuriken',False):
  for i in range(4):
   a=age*.24+i*math.pi/2
   def pt(q,dr):return x+math.cos(a+q)*r*dr,y+math.sin(a+q)*r*dr
   poly(l,(176,232,255,225),[pt(-.34,.65),pt(-.10,1.56),pt(.12,1.8),pt(.42,.9),pt(.3,.65)])
   line(l,(248,255,255),pt(-.24,.77),pt(.12,1.8),2)
 s.blit(l,(0,0));return True

@lru_cache(maxsize=80)
def clone_frame(slot,i,face):
 import sprites
 from characters import load_character
 d=load_character('naruto_adulto');m=d.moves[slot];keys=d.poses.get(slot) or sprites.ATTACKS.get(sprites.pose_key_for(m)) or sprites.ATTACKS['punch_light'];p=sprites.sample(keys,i/7);p.pop('hand_rasengan',None);cw=sprites.clip_canvas_width(d.rig);im=sprites.render_pose(d.rig,p,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY));return pygame.transform.flip(im,True,False) if face<0 else im

def draw_clones(s,match,cam):
 import sprites
 slots=('lp','lk','f_lp','f_lk','hv','cr_lk')
 def draw(x,y,face,slot,u):
  im=clone_frame(slot,max(0,min(7,round(u*7))),face).copy();im.set_alpha(round(255*max(.2,min(1,u*5,(1-u)*5))));s.blit(im,(round(x-cam-im.get_width()/2),round(y-sprites.GY)))
 for ttl,f,m,x,alt,face,used in getattr(match,'_active_clone_boxes',[]):
  if f.data.id!='naruto_adulto':continue
  u=1-max(0,min(1,ttl/16));draw(x,GROUND_Y-alt,face,slots[int(abs(x)//28)%len(slots)],u)
 for f in match.fighters:
  m=f.move
  if f.data.id!='naruto_adulto' or not m or not m.naruto_taju_barrage or f.state!='attack':continue
  if not m.startup<=f.move_t<m.startup+m.active:continue
  target=match.opponent(f);q=f.move_t-m.startup
  for j in range(9):
   side=1 if j%2 else -1;dist=28+18*(j//2);phase=((q+j*2)%12)/12
   draw(target.x+side*dist,GROUND_Y-target.alt-abs(math.sin(phase*math.pi))*8,-side,slots[j%len(slots)],phase)

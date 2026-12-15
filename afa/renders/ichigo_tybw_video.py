"""Procedural red-black crescents, spiral, cross and cinematic pressure."""
import math,random,pygame
from characters.ichigo_tybw import spec,pose_at
from renders.sakura_render import line,poly,circle,ellipse,dust
from settings import GROUND_Y
TAU=math.tau
RED=(255,158,12);DARK=(117,55,3);WHITE=(255,255,222)
def crescent(s,x,y,rx,ry,t,d=1,a0=-1.35,span=2.7):
 # Closed tapered crescent with a dark interior and bright curved edge.
 pts=[];inside=[]
 for j in range(41):
  q=j/40;a=a0+q*span;th=math.sin(q*math.pi)**.8
  pts.append((x+d*rx*math.cos(a),y+ry*math.sin(a)))
  inside.append((x+d*(rx-rx*.38*th)*math.cos(a),y+(ry-ry*.24*th)*math.sin(a)))
 poly(s,(240,105,8,110),[(x+(px-x)*1.14,y+(py-y)*1.10) for px,py in pts]+list(reversed(inside)))
 poly(s,(216,98,6,250),pts+list(reversed(inside)))
 for j,(p,q) in enumerate(zip(pts,pts[1:])):
  width=max(1,5*math.sin((j+.5)*math.pi/40));line(s,(255,168,12),p,q,width+3);line(s,WHITE,p,q,width*.43)
 for j in range(11):
  a=a0+(j+.5)*span/11;px=x+d*rx*math.cos(a);py=y+ry*math.sin(a);line(s,(255,125,12,210),(px,py),(px-d*(12+(j*9+int(t)*3)%33),py+(j%3-1)*6),2)
def pressure(s,x,y,r,t,n=14):
 for j in range(n):
  a=j*TAU/n+.14*math.sin(t*.15+j);r0=r*.13;rr=r*(.60+.40*math.sin(j*2.4+t*.18)**2);dx,dy=math.cos(a),math.sin(a);p=(x+dx*rr,y+dy*rr);poly(s,(148,65,3,245),[(x-dy*r0,y+dx*r0),p,(x+dy*r0,y-dx*r0)]);line(s,(255,164,8), (x,y),p,2)
 circle(s,(255,189,31),x,y,r*.15);circle(s,WHITE,x,y,r*.055)
def tornado(s,x,y,r,t):
 for j in range(6):
  yy=y+r*.75-j*r*.30;rx=r*(.68+.20*math.sin(j+t*.11));pts=[(x+rx*math.cos(i*TAU/60+t*.19+j),yy+r*.22*math.sin(i*TAU/60+t*.19+j)) for i in range(50)]
  for a,b in zip(pts,pts[1:]):line(s,(170,72,8,240),a,b,12);line(s,RED,a,b,7);line(s,WHITE,a,b,2)
 for j in range(13):
  a=j*2.4+t*.09;circle(s,(255,218,102,200),x+math.cos(a)*r*.9,y+math.sin(a)*r,2+j%3)
def pillar(s,x,y,r,t):
 for j in range(19):
  p=(j-9)*r/12;hh=r*(1.15+.9*math.sin(j*2+t*.14)**2);poly(s,(164,67,5,245),[(x+p-r*.10,y+r*.8),(x+p+r*.13,y+r*.8),(x+p*.4,y-hh)]);poly(s,(255,170,17,245),[(x+p-r*.055,y+r*.7),(x+p+r*.06,y+r*.7),(x+p*.4,y-hh*.90)])
 for j in range(6):line(s,WHITE,(x+(j-2.5)*r*.15,y+r*.60),(x+(j-2.5)*r*.07,y-r*(1.1+j%2*.5)),3)
 ellipse(s,RED,x,y+r*.73,r,.23*r,4)
def effect(s,k,x,y,w,h,t,d=1):
 r=min(w,h)*.46
 if k=='wave':crescent(s,x-d*w*.2,y,w*.70,h*.52,t,d)
 elif k=='spiral':tornado(s,x,y,r,t)
 elif k=='pillar':pillar(s,x,y,r,t)
 elif k=='burst':pressure(s,x,y,r*1.45,t,18)
 elif k in ('cross','cinema','final'):
  if k=='final':
   for j in range(15):
    off=(j-7)*r*.10;ht=r*(1.1+.9*math.sin(j*2.3+t*.18)**2)
    poly(s,(98,6,188,220),[(x+off-r*.10,y+r*.85),(x+off+r*.12,y+r*.85),(x+off*.45,y-ht)])
    poly(s,(224,34,255,245),[(x+off-r*.045,y+r*.8),(x+off+r*.05,y+r*.8),(x+off*.45,y-ht*.93)])
   for j in range(5):line(s,(255,222,255),(x+(j-2)*r*.09,y+r*.72),(x+(j-2)*r*.045,y-r*1.4),4+j%2)
   ellipse(s,(221,54,255),x,y+r*.72,r*1.1,r*.25,5)
   circle(s,(255,246,255),x,y,r*.26)
  else:
   pressure(s,x,y,r*1.2,t,11)
   for a in (.65,-.92):
    dx=math.cos(a)*r*1.5;dy=math.sin(a)*r*1.5;line(s,(200,90,6),(x-dx,y-dy),(x+dx,y+dy),23);line(s,RED,(x-dx,y-dy),(x+dx,y+dy),12);line(s,WHITE,(x-dx,y-dy),(x+dx,y+dy),3)
  if int(t)%15<4:circle(s,(255,250,213,210),x,y,r*.37)
 else:crescent(s,x,y,r,r,t,d)
def frame(data,slot,u):
 import sprites
 m=data.moves[slot];k=spec(slot)[1];p=pose_at(slot,u,m);cw=sprites.clip_canvas_width(data.rig);g=sprites.GY;t=u*m.total;c=cw//2
 body=sprites.render_pose(data.rig,p,canvas=(cw,sprites.CH),anchor=(c,g));out=pygame.Surface(body.get_size(),pygame.SRCALPHA)
 if k in ('rush','dash','cinema') and .12<u<.77:
  for j in range(4,0,-1):ghost=body.copy();ghost.set_alpha(22+j*12);out.blit(ghost,(-j*13,0))
  for j in range(12):line(out,(210+j%3*18,116+j%3*23,20,170),(c-100+j*4,g-20-j*5),(c+24,g-20-j*5),1+j%3)
 if k in ('final','pillar','spiral') and .12<u<.83:
  r=48*min(1,u*6,(1-u)*6);effect(out,'final',c,g-40,r*2,r*2,t) if k=='final' else pillar(out,c,g-40,r,t) if k!='spiral' else tornado(out,c,g-40,r,t)
 out.blit(body,(0,0))
 if k in ('slash','reverse','rise','drop','low','rush','dash','wave','cross','cinema') and .22<u<.69:
  ang=math.radians(p.get('sword_angle',0));j=sprites.skeleton(p);dy=g-sprites._extent(j)*data.rig.get('scale',1) if p['ground'] else g-36;hf=j['hf'];x=c+hf[0];y=dy+hf[1];crescent(out,x,y,47,45,t,1,ang-1.35,2.7); hb=j['hb'];crescent(out,c+hb[0],dy+hb[1],34,32,t+6,1,math.radians(p.get('sword_b_angle',-50))-1.35,2.7)
 return out
def projectile(s,p,cam,t):
 if not p.data.name.startswith('ichigo_tybw_video:'):return False
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(l,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(l,(0,0));return True
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='ichigo_tybw' or not f.data.rig.get('ichigo_rework') or f.state!='attack' or not f.move:continue
  k=spec(f.move.slot)[1]
  if k not in ('cinema','cross','final'):continue
  w,h=s.get_size();t=f.move_f;u=t/max(1,f.move.total);l=pygame.Surface((w,h),pygame.SRCALPHA);l.fill((24,0,49,210) if k=='final' else (24,13,3,150))
  for j in range(25):
   y=(j*29+int(t*4))%h;x=(j*139-int(t*13))%w;line(l,(171,32,250,125) if k=='final' else (245,141,16,125),(x-180,y),(x+100,y),2+j%4)
  if k=='final' and u<.52:
   for j in range(19):
    x=(j+.5)*w/19;line(l,(196,55,255,160),(x,h),(w*.5+(x-w*.5)*.43,0),3+j%5)
  if .08<u<.10 or .82<u<.84:l.fill((255,250,218,215))
  s.blit(l,(0,0));break

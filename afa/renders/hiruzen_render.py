"""Animated original effects for the Third Hokage."""
import math,pygame
from characters.hiruzen import style, TECH, ALIASES
from stand_motion import smooth
from renders.sakura_render import line, circle, ellipse, poly, shock, dust
from renders.tobirama_render import water, burst

def staff(s,x,y,length,angle):
 dx=math.cos(angle)*length/2;dy=math.sin(angle)*length/2;a=(x-dx,y-dy);b=(x+dx,y+dy)
 line(s,(20,20,26),a,b,9);line(s,(72,73,77),a,b,6);line(s,(139,141,147),(a[0],a[1]-2),(b[0],b[1]-2),2)
 for sign in (-1,1):
  q=(x+sign*dx,y+sign*dy);r=(q[0]-sign*math.cos(angle)*10,q[1]-sign*math.sin(angle)*10)
  line(s,(211,171,52),q,r,8);line(s,(255,232,113),q,r,3)

def effect(s,k,x,y,w,h,t,face=1):
 q=smooth(min(1,(t+2)/8));w*=q;h*=q
 if k=='elements':
  kinds=['fire','water','wind','earth','lightning'];i=int(t//12)%5
  effect(s,kinds[i],x,y,w*.8,h*.8,t,face)
  for j in range(5):
   a=j*math.tau/5+t*.13;circle(s,[(255,126,33,190),(70,193,255,190),(247,249,255,180),(177,132,79,190),(95,130,255,190)][j],x+math.cos(a)*w*.38,y+math.sin(a)*h*.35,4)
  burst(s,x,y,22,t);return
 if k=='water':water(s,'wave',x,y,w,h,t,face);return
 if k=='staff':
  a=math.sin(t*.24)*.8;staff(s,x,y,w*.9,a);burst(s,x+face*w*.25,y,16+8*abs(math.sin(t*.4)),t)
  for j in range(3):ellipse(s,(245,247,242,140-j*30),x,y,w*.4,h*.13+j*3,2)
 elif k=='wind':
  for j in range(10):
   yy=y+h*.39-j*h*.078;rx=w*(.21+j*.024);pts=[]
   for i in range(35):
    a=i*math.tau/34+t*.18+j*.7;pts.append((round(x+math.cos(a)*rx),round(yy+math.sin(a)*h*.045)))
   pygame.draw.lines(s,(143,179,202,145),False,pts,6);pygame.draw.lines(s,(250,253,255,225),False,pts,2)
  dust(s,x,y+h*.4,w*.42,t)
 elif k=='lightning':
  for j in range(7):
   a=t*.11+j*math.tau/7;pts=[(x,y)]
   for i in range(1,8):
    r=i/7;pts.append((x+math.cos(a)*w*.49*r+math.sin(i*3+j+t*.2)*8,y+math.sin(a)*h*.47*r+math.cos(i*4+j)*7))
   pts=[(round(a),round(b)) for a,b in pts];pygame.draw.lines(s,(53,113,255,130),False,pts,7);pygame.draw.lines(s,(132,221,255,220),False,pts,3);pygame.draw.lines(s,(255,255,255,255),False,pts,1)
  burst(s,x,y,18,t)
 elif k=='earth':
  for j in range(7):
   xx=x+(j-3)*w/8;ht=h*(.43+.35*abs(math.sin(j*1.4+t*.08)));yy=y+h*.31;ww=w*.11
   pts=[(xx-ww,yy),(xx-ww*.8,yy-ht*.7),(xx-ww*.1,yy-ht),(xx+ww*.8,yy-ht*.84),(xx+ww,yy)]
   poly(s,(103,75,52,240),pts);poly(s,(172,132,87,240),[pts[0],pts[1],pts[2],(xx,yy-ht*.25)]);line(s,(67,49,40,255),pts[2],(xx,yy-ht*.25),2)
  dust(s,x,y+h*.31,w*.46,t)
 elif k=='fire':
  for j in range(13):
   a=j*math.tau/13;rr=(.28+.10*math.sin(j*3+t*.2))*h;xx=x+math.cos(a)*w*.26;yy=y+math.sin(a)*h*.24
   circle(s,(221,48,16,150),xx,yy,rr);circle(s,(255,130,20,210),xx,yy,rr*.72);circle(s,(255,229,97,240),xx,yy,rr*.42)
  circle(s,(255,250,212,245),x,y,h*.17)
  for j in range(12):
   a=j*2.4+t*.1;line(s,(255,187,63,190),(x+math.cos(a)*w*.25,y+math.sin(a)*h*.3),(x+math.cos(a)*w*.48,y+math.sin(a)*h*.5),2)
 elif k=='specter':
  # Ethereal robed silhouette and luminous chakra ribbons, no graphic imagery.
  cy=y-h*.35;hh=h*.21;ww=w*.23
  poly(s,(152,164,193,105),[(x-ww*.4,cy),(x-ww*1.1,y),(x-ww,y+h*.45),(x+ww,y+h*.45),(x+ww*1.1,y),(x+ww*.4,cy)])
  poly(s,(238,240,246,205),[(x-ww*.38,cy),(x-ww*.95,y),(x-ww*.62,y+h*.42),(x+ww*.62,y+h*.42),(x+ww*.95,y),(x+ww*.38,cy)])
  poly(s,(192,190,214,235),[(x-ww*.38,cy),(x-ww*.3,cy-hh*.55),(x,cy-hh*.8),(x+ww*.32,cy-hh*.52),(x+ww*.38,cy),(x,cy+hh*.43)])
  for sign in (-1,1):
   poly(s,(222,221,236,230),[(x+sign*ww*.1,cy-hh*.3),(x+sign*ww*.5,cy-hh),(x+sign*ww*.36,cy-hh*.15)])
   line(s,(147,126,185,245),(x+sign*ww*.11,cy-hh*.1),(x+sign*ww*.26,cy-hh*.12),3)
   pts=[(round(x+sign*(ww*.5+math.sin(i*.4+t*.16)*ww*.38)),round(cy+i*h*.028)) for i in range(30)];pygame.draw.lines(s,(173,225,255,200),False,pts,5);pygame.draw.lines(s,(255,255,255,240),False,pts,2)
  for j in range(4):ellipse(s,(235,247,255,150),x,y+h*.38,w*(.25+j*.05),6+j*3,2)

def projectile(s,p,cam,t):
 if not p.data.name.startswith('hiruzen:'):return False
 k=p.data.name.split(':')[1];q=pygame.Surface(s.get_size(),pygame.SRCALPHA);w,h=p.data.size;effect(q,k,p.x-cam,p.y,w,h,p.age,p.facing)
 if p.life<7:q.set_alpha(max(0,round(255*p.life/7)))
 s.blit(q,(0,0));return True

def background(s,fighters,projectiles,cam):
 if not any(p.data.name.startswith(('hiruzen:elements:','hiruzen:specter:')) for p in projectiles):return
 w,h=s.get_size();q=pygame.Surface((w,h),pygame.SRCALPHA);q.fill((7,5,13,215))
 for y in (h*.10,h*.89):line(q,(177,190,221,170),(0,y),(w,y),5);line(q,(250,250,255,210),(0,y),(w,y),1)
 s.blit(q,(0,0))

def frame(data,slot,u):
 import sprites
 m=data.moves[slot];k=style(slot);keys=data.poses.get(slot) or data.poses['idle'];u=max(0,min(1,u))
 if k!='melee':
  if u<1/3:p=sprites.lerp_pose(sprites.full(keys[0]),sprites.full(keys[2]),smooth(u*3))
  elif u<2/3:p=sprites.sample(keys[2:-1],u*3-1) if k=='staff' else sprites.full(keys[3])
  else:p=sprites.lerp_pose(sprites.full(keys[-2]),sprites.full(keys[-1]),smooth(u*3-2))
 else:p=sprites.sample(keys,u)
 cw=sprites.clip_canvas_width(data.rig);C=cw//2;G=sprites.GY;H=sprites.CH;out=sprites.render_pose(data.rig,p,canvas=(cw,H),anchor=(C,G));j=sprites.skeleton(p);b=data.rig['scale'];dy=G-sprites._extent(j)*b if p['ground'] else G-36;x=C+j['hf'][0]*b;y=dy+j['hf'][1]*b
 q=pygame.Surface(out.get_size(),pygame.SRCALPHA)
 if k=='staff' and .13<u<.85:staff(q,x,y,55+48*abs(math.sin(u*math.pi)),math.sin(u*8)*1.1)
 elif k!='melee' and .10<u<.35:
  r=5+6*math.sin((u-.1)/.25*math.pi);circle(q,(65,158,250,100),x,y,r*1.8);circle(q,(143,228,255,220),x,y,r);circle(q,(255,255,255,245),x,y,r*.4)
 elif k=='melee' and 1/3<=u<2/3:shock(q,x+4,y,10,u*30)
 out.blit(q,(0,0));return out

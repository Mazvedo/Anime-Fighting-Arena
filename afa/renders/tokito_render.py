"""Muichiro's three-quarter pixel sprite and stylized Mist Breathing VFX."""
import math, random
from pathlib import Path
import pygame
OUT=(18,17,26); HAIR=(24,28,39); HH=(47,60,70); HD=(13,20,29)
TEAL=(89,175,178); TIP=(159,229,218); TS=(51,111,126)
SKIN=(235,204,180); LIGHT=(255,231,209); SHADE=(190,150,138)
UNI=(25,38,46); DARK=(14,23,30); MID=(40,56,64); UH=(61,77,83)
GOLD=(205,163,75); WHITE=(240,250,247); CYAN=(175,235,233); MIST=(112,176,189)
def off(p,x,y):return p[0]+x,p[1]+y
def mix(a,b,t):return a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
def unit(a,b):
 x,y=b[0]-a[0],b[1]-a[1];l=max(.1,math.hypot(x,y));return x/l,y/l
def blade(p,J):
 h=off(J['hf'],3,1);a=math.radians(p.get('sword_angle',-48));v=(math.cos(a),math.sin(a));return off(h,v[0]*5,v[1]*5),off(h,v[0]*52,v[1]*52)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 b=rig.get('scale',1.);S=scale;dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 s=pygame.Surface((round(canvas[0]*S),round(canvas[1]*S)),pygame.SRCALPHA)
 def T(p):return round((dx+p[0]*b)*S),round((dy+p[1]*b)*S)
 def poly(pts,c,edge=True):
  ps=[T(p) for p in pts];pygame.draw.polygon(s,c,ps)
  if edge:pygame.draw.lines(s,OUT,True,ps,max(1,round(S)))
 def P(p,pts,c,e=True):poly([off(p,*q) for q in pts],c,e)
 def line(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(S*w)))
 def quad(a,z,w1,w2):
  ux,uy=unit(a,z);nx,ny=-uy,ux
  return [off(a,nx*w1,ny*w1),off(a,-nx*w1,-ny*w1),off(z,-nx*w2,-ny*w2),off(z,nx*w2,ny*w2)]
 def limb(a,z,w1,w2,c,hi):
  q=quad(a,z,w1,w2);poly(q,c);poly([q[0],mix(q[0],q[1],.36),mix(q[3],q[2],.38),q[3]],hi,False)
 h,sh,hip=J['head'],J['sh'],J['hip'];u=pose.get('mist_u',0);power=pose.get('mist_power',0);flow=max(0,pose['lean'])*.23+power*3*math.sin(u*23)
 # Long hair behind the body, locks with individually coloured tips and tapered highlights.
 for x,w,l in [(-9,7,43),(-5,7,46),(1,6,42),(6,5,38)]:
  a=x-flow*.30;end=x-7-flow
  P(h,[(x-w*.55,-5),(x+w*.55,-4),(a+w*.6,14),(end+w*.6,l-9),(end+w*.35,l),(end-2,l-5),(end-w*.55,l-1),(a-w*.6,17)],HAIR)
  P(h,[(a-w*.3,3),(a-w*.15,17),(end+1,l-9),(end-w*.35,l-6),(a-w*.45,16)],HH,False)
  P(h,[(end+3,l-18),(end+w*.6,l-9),(end+w*.35,l),(end-2,l-5),(end-w*.55,l-1),(end-4,l-12)],TS,False)
  P(h,[(end+2,l-14),(end+w*.3,l-7),(end+w*.35,l-1),(end-2,l-6)],TIP,False)
 # Loose hakama: broad angular folds follow each leg rather than a solid skirt.
 for k in ('b','f'):
  hj,kn,an,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k]
  calf=mix(kn,an,.84);limb(hj,kn,6.5,8,DARK if k=='b' else UNI,UNI if k=='b' else MID);limb(kn,calf,8,9,UNI if k=='f' else DARK,MID if k=='f' else UNI)
  q=quad(kn,calf,8,9);poly([mix(q[0],q[1],.48),mix(q[3],q[2],.48),q[2],mix(q[0],q[1],.78)],DARK,False)
  limb(calf,an,4,3.5,DARK,MID)
  P(an,[(-5,-2),(3,-2),(8,1),(8,4),(-5,4)],(32,43,54));line(off(an,-4,3),off(an,7,3),(199,205,202));line(off(an,-1,-1),off(an,4,1),(85,99,110),2)
 # Sheath is visible behind the hip, under the sleeve.
 a=off(hip,-5,-3);z=off(hip,-30-flow*.3,24);limb(a,z,2.2,2.1,(24,28,38),(71,80,90));line(off(z,-1,-1),off(z,1,1),(201,206,206),2)
 def arm(k):
  sx=3 if k=='f' else -5;root=off(sh,sx,0);e=off(J['e'+k],sx,1);hand=off(J['h'+k],sx,1);cuff=mix(e,hand,.78)
  limb(root,e,5.5,6,UNI if k=='f' else DARK,MID);limb(e,cuff,6,8.0,UNI if k=='f' else DARK,MID)
  q=quad(e,cuff,6,8);poly([q[0],mix(q[0],q[1],.56),mix(q[3],q[2],.38),q[3]],UH if k=='f' else MID,False)
  line(q[3],q[2],(60,74,80),1);P(hand,[(-3,-3),(2,-3),(4,-1),(3,3),(-2,3)],SKIN);line(off(hand,0,-2),off(hand,2,-1),LIGHT)
 arm('b')
 # Fitted torso and white belt below the oversized sleeves.
 poly([off(sh,-8,-4),off(sh,8,-3),off(hip,8,2),off(hip,-8,2)],UNI)
 poly([off(sh,-5,-3),off(sh,1,-3),off(hip,0,1),off(hip,-6,0)],MID,False)
 P(sh,[(-4,-5),(4,-5),(4,1),(-4,1)],DARK);line(off(sh,-4,-5),off(sh,4,-5),(207,215,218));line(off(sh,0,-4),off(sh,0,0),(207,215,218))
 for j in range(3):
  p=mix(sh,hip,(j+1)/5);P(p,[(0,-1),(1,-1),(1,0),(0,0)],GOLD,False)
 line(off(sh,2,4),off(sh,6,4),(219,226,224),2)
 P(hip,[(-8,-3),(8,-3),(8,1),(-8,1)],(222,225,228));P(hip,[(0,-3),(5,-3),(5,1),(0,1)],(140,153,163));line(off(hip,1,-2),off(hip,4,-2),WHITE)
 arm('f')
 # Hair cap behind skin; skin is never covered by a full hair polygon.
 P(h,[(-10,-5),(-9,-11),(-5,-14),(2,-15),(7,-12),(10,-8),(10,2),(7,8),(-7,7),(-10,1)],HAIR)
 P(h,[(-6,-8),(0,-10),(6,-7),(9,-3),(9,3),(7,7),(4,10),(0,9),(-5,6),(-7,2)],SKIN)
 P(h,[(-2,-7),(5,-6),(8,-2),(8,3),(6,7),(3,9),(0,7),(-2,2)],LIGHT,False)
 # Eye shapes deliberately large, with flat upper lids and a subdued gaze.
 P(h,[(-4,-1),(0,-1),(1,0),(1,3),(-3,3),(-4,2)],WHITE,False)
 P(h,[(3,-1),(8,-1),(8,3),(3,3)],WHITE,False)
 P(h,[(-2,0),(0,0),(0,3),(-2,3)],(77,167,170),False);P(h,[(5,0),(7,0),(7,3),(5,3)],(92,187,186),False)
 line(off(h,-1,1),off(h,-1,2),(41,95,112));line(off(h,6,1),off(h,6,2),(41,95,112));line(off(h,-5,-1),off(h,1,-1),OUT);line(off(h,3,-1),off(h,9,-1),OUT)
 line(off(h,-4,-2),off(h,0,-2),OUT);line(off(h,4,-2),off(h,8,-2),OUT);line(off(h,2,6),off(h,5,6),(129,83,81))
 # Segmented fringe and two long side locks. Keep both eyes exposed.
 P(h,[(-10,-7),(-8,-12),(-4,-14),(2,-14),(7,-11),(9,-7),(8,-3),(5,-5),(4,-7),(2,-3),(0,-5),(-1,-2),(-3,-5),(-5,-3),(-6,2),(-9,4)],HAIR)
 P(h,[(-8,-7),(-6,-11),(-3,-13),(-5,-8),(-7,-3)],HH,False);P(h,[(0,-13),(4,-12),(6,-8),(4,-10),(2,-6),(2,-10)],HH,False)
 for side in (-1,1):
  x=-9 if side<0 else 11;shift=flow*.24
  P(h,[(x-2,-5),(x+2,-6),(x+3,8),(x+1-shift,25),(x-3-shift,32),(x-4-shift,23),(x-2,9)],HAIR)
  P(h,[(x,5),(x+1,13),(x-1-shift,24),(x-3-shift,28),(x-2,14)],HH,False)
  P(h,[(x-1,19),(x+1-shift,25),(x-3-shift,32),(x-4-shift,25)],TEAL,False);line(off(h,x-1,22),off(h,x-3-shift,30),TIP)
 # Katana, gold squared guard, dark teal grip. Same blade geometry as the VFX.
 a,z=blade(pose,J);ux,uy=unit(a,z);nx,ny=-uy,ux;hand=off(J['hf'],3,1)
 line(off(hand,-ux*9,-uy*9),a,(34,81,83),4)
 for j in range(3):
  q=off(hand,-ux*(j*3+1),-uy*(j*3+1));line(off(q,nx,ny),off(q,-nx,-ny),(134,186,178))
 line(off(a,nx*4,ny*4),off(a,-nx*4,-ny*4),GOLD,3)
 poly([off(a,nx*1.9,ny*1.9),off(a,-nx*1.9,-ny*1.9),off(z,-ux*1,-uy*1),z],(117,145,161));line(off(a,nx,ny),z,WHITE)
 return s

def rgba(c,a):return (*c,max(0,min(255,int(a))))
def pts(seq):return [(round(x),round(y)) for x,y in seq]
def stroke(s,points,k,w=3):
 if len(points)<2:return
 p=pts(points);pygame.draw.lines(s,rgba(MIST,70*k),False,p,w+5);pygame.draw.lines(s,rgba(CYAN,160*k),False,p,w+2);pygame.draw.lines(s,rgba(WHITE,235*k),False,p,max(1,w))
_cloud_cache={}
def cloud(s,x,y,r,k,phase):
 if k<=0:return
 idx=int(phase)%4;w=max(8,round(r*3.9));h=max(4,round(r*1.32));key=(idx,w,h)
 if key not in _cloud_cache:
  src=pygame.image.load(str(Path(__file__).resolve().parent.parent/'assets'/'characters'/'tokito_fx'/f'mist_{idx}.png'))
  if len(_cloud_cache)>160:_cloud_cache.clear()
  _cloud_cache[key]=pygame.transform.scale(src,(w,h))
 im=_cloud_cache[key].copy();im.set_alpha(round(255*min(1.,k)));s.blit(im,(round(x-w/2),round(y-h/2)))
def arc(s,x,y,d,rx,ry,a0,length,k,width=5):
 outer=[];inner=[];center=[]
 for i in range(37):
  q=i/36;a=a0+q*length;w=width*(.15+.85*math.sin(math.pi*q))*k;cx=x+d*rx*math.cos(a);cy=y+ry*math.sin(a)
  outer.append((cx+d*w*math.cos(a),cy+w*math.sin(a)));inner.append((cx-d*w*math.cos(a)*.6,cy-w*math.sin(a)*.6));center.append((cx,cy))
 pygame.draw.polygon(s,rgba(CYAN,155*k),pts(outer+inner[::-1]));stroke(s,center,k,2)
def endpoints(f,m,u,x,y):
 from characters.tokito import animation
 from sprites import skeleton,full,_extent
 p=full(animation(m.slot,u,m));J=skeleton(p);b=f.data.rig.get('scale',1.);dy=-_extent(J)*b if p['ground'] else -36
 return tuple((x+q[0]*b*f.facing,y+dy+q[1]*b) for q in blade(p,J))
def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='tokito':return False
 from settings import GROUND_Y
 from characters.tokito import animation,spec
 from player import phase_u
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;m=f.move if f.state=='attack' else None
 pos=(round(x-frame.get_width()/2),round(y-gy))
 if not m or not spec(m.slot):s.blit(frame,pos);return True
 u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);k=p['mist_power'];phase=p['mist_phase'];style=p['mist_style'];layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 root,tip=endpoints(f,m,u,x,y)
 if k>.02:
  if style in ('veil','final'):
   # Screen-wide fog builds and recedes, leaving the HUD unaffected.
   fade=min(1.,max(0.,(u-.05)*6),max(0.,(1-u)*6));w,h=s.get_size()
   for j in range(12):cloud(layer,(j*83+phase*9)% (w+160)-80,65+(j%4)*57,65,fade*.95,phase*.22+j)
  for j in range(4 if style in ('cut','rise') else 8):
   cloud(layer,x+d*(j-3)*16,y-9-(j%3)*13,14+(j%3)*5,k,phase*.6+j)
  s.blit(layer,(0,0))
  if style in ('mist_dash','veil','storm','final'):
   for j in range(3,0,-1):
    ghost=frame.copy();ghost.set_alpha(round(k*(95-j*20)));s.blit(ghost,(pos[0]-d*j*15,pos[1]+j))
 s.blit(frame,pos)
 if k<=.02:return True
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 # Real blade trail: interpolate historical points of the drawn sword, not arbitrary circles.
 if .29<u<.85:
  step=min(.023,.5/max(1,m.active));samples=[endpoints(f,m,max(.29,u-step*j),x,y) for j in range(7,-1,-1)]
  for i,((a,b),(c,z)) in enumerate(zip(samples,samples[1:])):
   if 0.3<math.dist(b,z)<44:
    fade=k*(i+1)/7;pygame.draw.polygon(l,rgba(CYAN,145*fade),pts([mix(a,b,.53),b,z,mix(c,z,.53)]));stroke(l,[b,z],fade,1)
 if style=='mist_dash':
  for j in range(5):
   yy=root[1]-16+j*8;stroke(l,[(x-d*(55+j*7),yy+3),(x+d*30,yy),(x+d*(85+j*3),yy-1)],k*(.45+j*.08),1)
 elif style=='ring':
  for j in range(3):arc(l,x+d*8,y-38-j*10,d,53+j*6,17+j*7,phase*.5+j*1.6,4.9,k,5)
 elif style in ('dance','storm','final','veil'):
  for j in range(3 if style=='dance' else 5):
   a=-2.1+phase*.55+j*1.23;arc(l,x+d*23,y-40,d,39+j*7,28+j*6,a,2.7,k*(1-j*.09),5)
  if style=='final':
   stroke(l,[(x-d*60,y-95),(x+d*95,y-8)],k,4);stroke(l,[(x-d*40,y-8),(x+d*90,y-95)],k,3)
 elif style=='rise':arc(l,x+d*12,y-42,d,43,48,-2.5+phase*.2,3.1,k,5)
 else:arc(l,root[0]-d*9,root[1],d,39,27,-1.7+phase*.6,2.35,k*.85,4)
 for j in range(10):
  a=j*2.399+phase*.3;r=8+j*4;px=tip[0]+math.cos(a)*r;py=tip[1]+math.sin(a)*r*.6;pygame.draw.line(l,rgba(WHITE,190*k),(round(px),round(py)),(round(px-d*(3+j%4)),round(py+2)),1)
 s.blit(l,(0,0));return True

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
 k=max(0.,1-age/max(.01,life))
 if k<=0:return
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=(30 if heavy else 16)*(1.4-.4*k)
 for j in range(8 if heavy else 5):
  a=j*2.399+seed*.7;cx=x+math.cos(a)*r;cy=y+math.sin(a)*r;stroke(l,[(x,y),(cx,cy)],k,1)
 cloud(l,x,y,r*.75,k,age*15);stroke(l,[(x-r,y+r*.55),(x+r,y-r*.55)],k,3 if heavy else 2);s.blit(l,(0,0))

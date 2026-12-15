"""Original pixel-art rig and stylized carmesim energy effects for Muzan."""
import math
import pygame
from renders.tokito_render import off,mix,unit,pts,rgba
from renders.gyutaro_render import arc,sparks
OUT=(25,20,30); SK=(237,219,205); SH=(255,237,219); SD=(177,151,153); HAIR=(44,36,44); HH=(81,67,78); WHITE=(222,219,231); WS=(155,147,170); WH=(245,240,246); BLACK=(43,35,43); BS=(74,61,72); RED=(117,21,47); RH=(192,40,68); GLOW=(255,72,97); CORE=(255,230,224)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
 form=rig.get('muzan_form',0);b=rig.get('scale',1.);S=scale;dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 s=pygame.Surface((round(canvas[0]*S),round(canvas[1]*S)),pygame.SRCALPHA)
 def T(p):return round((dx+p[0]*b)*S),round((dy+p[1]*b)*S)
 def poly(q,c,e=True):
  ps=[T(p) for p in q];pygame.draw.polygon(s,c,ps)
  if e:pygame.draw.lines(s,OUT,True,ps,max(1,round(S)))
 def P(p,q,c,e=True):poly([off(p,*a) for a in q],c,e)
 def line(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*S)))
 def circle(p,r,c):pygame.draw.circle(s,c,T(p),max(1,round(r*b*S)))
 def quad(a,z,w1,w2):
  ux,uy=unit(a,z);nx,ny=-uy,ux;return [off(a,nx*w1,ny*w1),off(a,-nx*w1,-ny*w1),off(z,-nx*w2,-ny*w2),off(z,nx*w2,ny*w2)]
 def limb(a,z,w1,w2,c,hi):
  q=quad(a,z,w1,w2);poly(q,c);poly([q[0],mix(q[0],q[1],.38),mix(q[3],q[2],.38),q[3]],hi,False);return q
 h,sh,hip=J['head'],J['sh'],J['hip'];h=off(h,1,-1);power=pose.get('muzan_power',0);phase=pose.get('muzan_phase',0)
 # Wind-swept cape behind the articulated body.
 if not form:
  flutter=3*math.sin(pose.get('muzan_phase',0)*1.1)+abs(pose.get('lean',0))*.22
  poly([off(sh,-10,-7),off(sh,12,-5),off(hip,15,8),off(hip,9,30),off(hip,-12-flutter,39),off(hip,-31-flutter,31),off(sh,-18,13)],BLACK)
  poly([off(sh,-10,-4),off(sh,-2,9),off(hip,-9,12),off(hip,-22-flutter,33),off(hip,-30-flutter,29),off(sh,-17,13)],BS,False)
  line(off(sh,8,-4),off(hip,12,17),BS,2)
 # Long, tailored legs; final form uses stylized abstract dark red markings.
 for side,sg in [('b',-1),('f',1)]:
  a,k,z=J['hj'+side],J['k'+side],J['a'+side];a=off(a,sg*3,0);k=off(k,sg*2,0);z=off(z,sg*2,0)
  c,hi=(RED,RH) if form else (WHITE,WH);q=limb(a,k,6.5,5.6,c,hi if side=='f' else (RED if form else WS));q=limb(k,z,5.8,3.8,c,hi if side=='f' else (RED if form else WS))
  if form:
   poly([q[1],mix(q[1],q[2],.42),mix(q[0],q[3],.65),q[3],q[2]],BLACK,False);line(off(k,-3,1),off(k,3,4),SK,2)
   P(z,[(-4,-2),(4,-2),(8,1),(9,3),(3,4),(-5,3)],BLACK);line(off(z,2,2),off(z,7,2),RH)
  else:
   line(off(k,-3,1),off(k,3,3),WS);P(z,[(-4,-2),(4,-2),(10,1),(10,4),(-5,4)],(99,65,48));P(z,[(-4,2),(10,2),(10,4),(-5,4)],(48,33,36),False);line(off(z,1,0),off(z,7,1),(152,101,69))
 def arm(side):
  sg=1 if side=='f' else -1;a=off(sh,sg*7,-1);e=off(J['e'+side],sg*4,0);z=off(J['h'+side],sg*3,0)
  q=limb(a,e,6,4.4,RED if form else WHITE,RH if form else WH);q2=limb(e,z,4.7,3.4,RED if form else WHITE,RH if form else WH)
  if form:
   for t in (.24,.72):
    v=mix(a,e,t);P(v,[(-2,-3),(2,-3),(3,0),(0,3),(-2,1)],SK,False)
   for t in (.25,.65):
    v=mix(e,z,t);P(v,[(-2,-3),(2,-2),(2,2),(-2,2)],SK,False)
  else:line(mix(e,z,.82),z,WS,4)
  P(z,[(-3,-3),(2,-3),(4,-1),(3,3),(-2,3)],SK);line(off(z,1,-2),off(z,3,-1),(89,63,92));line(off(z,0,1),off(z,3,1),SD)
 arm('b')
 poly([off(sh,-10,-6),off(sh,10,-6),off(sh,12,4),off(hip,7,-1),off(hip,9,3),off(hip,-9,3),off(hip,-8,-3),off(sh,-12,4)],SK if form else WHITE)
 if form:
  poly([off(sh,-10,-4),off(sh,-5,-2),off(hip,-2,-5),off(hip,-7,2),off(hip,-9,-2),off(sh,-11,4)],SD,False)
  poly([off(sh,-10,-5),off(sh,-6,-3),off(sh,-4,4),off(hip,-4,-9),off(hip,-7,3),off(hip,-9,3),off(sh,-12,3)],RED,False)
  poly([off(sh,7,-5),off(sh,11,-4),off(sh,11,5),off(hip,6,-7),off(hip,8,2),off(hip,3,3),off(hip,2,-8)],RED,False)
  line(off(sh,-6,4),off(sh,0,6),SD);line(off(sh,0,6),off(sh,7,3),SD);line(off(sh,0,7),off(hip,0,-3),SD)
  for t in (.48,.69,.86):
   v=mix(sh,hip,t);line(off(v,-4,0),off(v,-1,1),SD);line(off(v,1,1),off(v,4,0),SD)
  P(hip,[(-9,-2),(-5,-6),(0,-4),(4,-6),(9,-2),(8,3),(-8,3)],RED)
 else:
  poly([off(sh,-6,-4),off(sh,7,-4),off(hip,4,-1),off(hip,-4,2)],BLACK)
  for t in (.38,.57,.76):
   v=mix(sh,hip,t);circle(off(v,1,0),1.25,(197,146,62));line(off(v,-3,-1),off(v,-1,1),BS)
  poly([off(sh,-10,-6),off(sh,-4,-4),off(sh,-1,5),off(hip,-5,0),off(hip,-9,4),off(hip,-9,-3),off(sh,-12,3)],WH)
  poly([off(sh,6,-5),off(sh,10,-6),off(sh,12,4),off(hip,8,4),off(hip,3,0),off(sh,2,6)],WHITE)
  poly([off(sh,-4,-5),off(sh,4,-5),off(sh,2,1),off(sh,0,7),off(sh,-2,1)],WH,False)
  poly([off(sh,0,-3),off(sh,2,-1),off(sh,1,2),off(sh,3,10),off(sh,0,13),off(sh,-2,10),off(sh,0,2)],BLACK)
  # Broad black mantle wraps the shoulders but leaves jacket and arms visible.
  poly([off(sh,-12,-7),off(sh,-4,-9),off(sh,4,-8),off(sh,12,-6),off(sh,14,1),off(sh,7,4),off(sh,-3,1),off(sh,-12,5)],BLACK)
  line(off(sh,-10,-4),off(sh,0,-2),BS,2);line(off(sh,2,-4),off(sh,11,0),BS,2)
 arm('f')
 # Neck and slim three-quarter face.
 poly([off(h,-5,6),off(h,5,6),off(sh,4,-4),off(sh,-4,-4)],SD)
 if not form:P(sh,[(-6,-6),(-3,-4),(0,-1),(4,-5),(6,-7),(6,-3),(0,1),(-6,-3)],WH)
 hair=HAIR if not form else (218,225,231);hh=HH if not form else (249,248,248);hd=(35,26,37) if not form else (151,163,181)
 if form:
  P(h,[(-10,-7),(-12,-16),(-5,-18),(3,-18),(11,-13),(13,-4),(10,12),(7,22),(3,15),(-4,21),(-10,12),(-12,1)],hair)
  line(off(h,-9,-7),off(h,-8,15),hd,2);line(off(h,9,-5),off(h,7,17),hh,2)
 else:P(h,[(-10,2),(-12,-5),(-11,-12),(-6,-17),(1,-18),(8,-15),(12,-10),(13,-3),(10,4),(7,9),(-6,10),(-11,6)],hair)
 P(h,[(-7,-8),(0,-11),(7,-8),(9,-4),(10,0),(8,2),(8,6),(4,10),(0,11),(-5,8),(-8,3)],SK)
 P(h,[(-7,-7),(-5,-6),(-4,5),(0,10),(-4,8),(-7,4)],SD,False)
 if form:
  P(h,[(-6,-7),(-2,-8),(0,-6),(3,-8),(5,-6),(3,-3),(1,-4),(-1,-1),(-2,-5),(-5,-3)],RED,False)
  line(off(h,7,1),off(h,5,5),RED)
 # Red irises with unequal widths for 3/4 perspective; calm closed smile.
 P(h,[(-5,-2),(-1,-2),(0,0),(-4,1)],OUT,False);P(h,[(3,-2),(8,-3),(8,-1),(4,1),(2,0)],OUT,False)
 line(off(h,-4,0),off(h,-1,0),WH);line(off(h,3,0),off(h,7,-1),WH);circle(off(h,-2.4,0),.8,(215,40,69));circle(off(h,5.5,-.5),.9,(226,42,75))
 line(off(h,-5,-4),off(h,-1,-3),hd);line(off(h,3,-3),off(h,7,-5),hd);line(off(h,2,2),off(h,3,3),SD);line(off(h,1,6),off(h,5,5),OUT);line(off(h,5,5),off(h,6,4),OUT)
 # Separate curved locks, drawn last so they never cover the eyes.
 if form:
  P(h,[(-11,-3),(-12,-10),(-8,-16),(-2,-19),(3,-18),(8,-15),(11,-10),(12,-5),(9,-5),(7,-9),(4,-12),(1,-14),(-3,-13),(-5,-8),(-7,-4),(-8,2),(-10,8),(-9,-2)],hair)
  P(h,[(2,-15),(6,-13),(8,-8),(7,-4),(8,2),(10,6),(9,12),(7,7),(6,2),(6,-6)],hh,False);line(off(h,-6,-14),off(h,-9,-5),hh,2);line(off(h,-1,-16),off(h,-4,-9),hd)
 else:
  P(h,[(-11,-1),(-13,-8),(-10,-14),(-5,-18),(1,-19),(7,-16),(11,-11),(12,-5),(10,-1),(8,-5),(8,-9),(5,-12),(2,-11),(0,-7),(-2,-10),(-5,-12),(-7,-7),(-6,-3),(-9,3),(-10,7),(-12,4)],HAIR)
  for a,z in [((-9,-13),(-11,-5)),((-4,-15),(-7,-9)),((1,-16),(1,-11)),((5,-14),(9,-7))]:line(off(h,*a),off(h,*z),HH,2)
 return s

def tendril(s,x,y,d,k,phase,n=4,reach=140):
 for i in range(n):
  a=-1.15+2.3*i/max(1,n-1);r=reach*(.80+.20*math.sin(phase*.7+i));q=[]
  for j in range(19):
   t=j/18;xx=x+d*(r*t*math.cos(a*.65));yy=y+r*.72*t*math.sin(a)+math.sin(t*5+phase*.9+i*1.6)*17*t;q.append((xx,yy))
  for j in range(len(q)-1):
   w=max(1,round((7-5*j/18)*k));pygame.draw.line(s,rgba((72,11,32),235*k),pts([q[j]])[0],pts([q[j+1]])[0],w+3);pygame.draw.line(s,rgba((188,29,58),245*k),pts([q[j]])[0],pts([q[j+1]])[0],w);pygame.draw.line(s,rgba((255,88,108),210*k),pts([q[j]])[0],pts([q[j+1]])[0],1)

def fx(s,x,y,d,style,k,phase,u,cost=0,form=0):
 if k<.015:return
 cy=y-53;px=x+d*40
 if style=='transform':
  for i in range(4):arc(s,x,cy,22+i*10,35+i*14,phase+i*1.9,4.8,k*(1-i*.13),i==1,d)
  sparks(s,x,cy,k,phase,24,80);return
 if style=='storm':style=('net','wave','pillar','burst')[int(phase//5)%4]
 if form and style in ('whip','net','dash','pillar'):
  tendril(s,x,cy,d,k,phase,6 if style=='net' else 3,158 if cost else 105)
 if style=='pillar':
  for i in range(4):
   xx=x+d*(28+i*35);height=45+35*abs(math.sin(phase*.9+i));pygame.draw.polygon(s,rgba(RED,190*k),pts([(xx-13,y),(xx-8,y-height*.65),(xx+3,y-height),(xx+12,y-height*.35),(xx+20,y)]));pygame.draw.lines(s,rgba(GLOW,235*k),False,pts([(xx-8,y),(xx+3,y-height),(xx+12,y)]),3)
 elif style in ('wave','burst','net'):
  for i in range(3):arc(s,x+d*(18+i*23),cy,23+i*14,28+i*10,-1.9+phase*.2,3.8 if style=='wave' else 5.5,k*(1-i*.14),i==0,d)
 elif style in ('dash','whip'):
  for i in range(2):arc(s,px+d*i*35,cy+i*8,27+i*9,38+i*6,-1.7+phase*.3,2.9,k*(1-i*.2),i==0,d)
  for i in range(6):pygame.draw.line(s,rgba(GLOW,120*k),pts([(x-d*(28+i*8),cy-22+i*9)])[0],pts([(px,cy-22+i*9)])[0],1)
 else:arc(s,px,cy,30,43,-1.4+phase*.4,3.1,k,True,d);arc(s,px,cy,36,49,-1.5+phase*.4,3.3,k*.8,False,d)
 sparks(s,px,cy,k,phase,18 if cost else 8,58 if cost else 28)

def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='muzan':return False
 from settings import GROUND_Y
 from characters.muzan import animation
 from player import phase_u
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;pos=(round(x-frame.get_width()/2),round(y-gy));m=f.move if f.state=='attack' else None;form=f.data.rig.get('muzan_form',0)
 if not m:s.blit(frame,pos);return True
 u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m,form);k=p['muzan_power'];style=p['muzan_style'];phase=p['muzan_phase'];l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if style in ('storm','transform'):
  l.fill((28,3,15,round(120*max(0,min(1,u*7,(1-u)*7)))));s.blit(l,(0,0));l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if style in ('dash','storm') and k>.02:
  for i in (3,2,1):
   ghost=frame.copy();ghost.set_alpha(round(k*(90-i*18)));s.blit(ghost,(pos[0]-d*i*13,pos[1]))
 s.blit(frame,pos);fx(l,x,y,d,style,k,phase,u,m.cost,form);s.blit(l,(0,0));return True

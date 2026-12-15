"""Gyutaro: articulated arcade sprite and non-graphic crescent energy effects."""
import math
import pygame
from renders.tokito_render import off,mix,unit,pts,rgba
OUT=(20,23,25); SK=(195,195,177); SH=(231,230,208); SD=(137,144,134)
HAIR=(38,46,34); GREEN=(125,150,75); GH=(174,185,100); BLACK=(46,44,46)
PANTS=(38,51,68); PL=(72,95,116); PD=(27,35,49); RED=(112,48,50); RH=(173,72,77)
CRIMSON=(224,29,48); PINK=(255,94,101); WHITE=(255,245,237)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
 b=rig.get('scale',1.);S=scale;dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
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
  q=quad(a,z,w1,w2);poly(q,c);poly([q[0],mix(q[0],q[1],.35),mix(q[3],q[2],.35),q[3]],hi,False);return q
 h,sh,hip=J['head'],J['sh'],J['hip'];h=off(h,1,2)
 # Loose folded blue-black trousers and pale bare feet.
 for side,sg in [('b',-1),('f',1)]:
  hj,kn,an=J['hj'+side],J['k'+side],J['a'+side];hj=off(hj,sg*4,0);kn=off(kn,sg*3,0);an=off(an,sg*2,0)
  cuff=mix(kn,an,.82);q=limb(hj,kn,9,10,PANTS,PL if side=='f' else PANTS)
  poly([q[0],mix(q[0],q[3],.5),mix(q[1],q[2],.78),q[1]],PD,False)
  q=limb(kn,cuff,10,5.5,PANTS,PL);poly([q[0],mix(q[0],q[3],.48),mix(q[1],q[2],.67),q[1]],PD,False)
  for t in (.32,.72):
   v=mix(kn,cuff,t);line(off(v,-5,0),off(v,5,-2),PD,2)
  limb(cuff,an,4,3.4,SD,SK);P(an,[(-4,-2),(4,-2),(8,0),(9,3),(4,4),(-5,3)],SK);line(off(an,2,2),off(an,6,2),SD)
 def blade(hand,angle):
  a=math.radians(angle);vx,vy=math.cos(a),math.sin(a);nx,ny=-vy,vx
  def q(x,y):return off(hand,x*vx+y*nx,x*vy+y*ny)
  line(q(-6,0),q(7,0),(69,38,43),4);line(q(-5,-1),q(6,-1),(177,87,92),1)
  poly([q(5,-4),q(13,-6),q(21,-4),q(29,2),q(37,14),q(29,8),q(20,3),q(12,3),q(6,5)],RED)
  poly([q(6,-3),q(13,-5),q(20,-3),q(30,5),q(37,14),q(28,5),q(18,0),q(10,1)],RH,False)
  for i in range(3):circle(q(11+i*6,-1+i),1.15,(65,34,41))
 def arm(side):
  sg=1 if side=='f' else -1;root=off(sh,sg*7,-1);e=off(J['e'+side],sg*5,1);hand=off(J['h'+side],sg*4,0)
  circle(root,6.9,OUT);circle(root,5.9,SK);q=limb(root,e,5.5,4.6,SD,SH if side=='f' else SK)
  for t in (.31,.66):
   a=min(.98,t+.17);poly([mix(q[0],q[3],t),mix(q[1],q[2],t),mix(q[1],q[2],a),mix(q[0],q[3],a)],RED,False)
  q=limb(e,hand,4.8,3.4,SK,SH);poly([q[0],mix(q[0],q[3],.36),mix(q[1],q[2],.55),q[1]],BLACK,False)
  angle=pose.get('sword_angle',32) if side=='f' else 180-pose.get('sword_angle',32)*.7
  blade(hand,angle);P(hand,[(-3,-3),(2,-3),(4,-1),(3,3),(-2,3)],SK);line(off(hand,-2,-1),off(hand,1,-1),SD)
 arm('b')
 # Hunched narrow waist, shoulder silhouette, abstract dark markings.
 poly([off(sh,-11,-5),off(sh,10,-5),off(sh,12,3),off(hip,4,-6),off(hip,7,2),off(hip,-7,3),off(hip,-5,-7),off(sh,-12,4)],SK)
 poly([off(sh,-11,-4),off(sh,-3,-1),off(hip,-1,-7),off(hip,-6,2),off(hip,-5,-6),off(sh,-12,3)],SD,False)
 poly([off(sh,-7,-4),off(sh,-1,-2),off(sh,4,-5),off(sh,6,3),off(sh,1,8),off(hip,4,-9),off(hip,1,-6),off(sh,-3,6)],BLACK,False)
 P(hip,[(-7,-6),(-4,-4),(-5,0),(-8,2),(7,2),(8,-2),(4,-5),(4,-2),(0,-2),(-1,-6)],BLACK,False)
 P(hip,[(-10,-1),(10,-2),(12,5),(-10,6)],PANTS);line(off(hip,-9,1),off(hip,10,0),PL,2);line(off(hip,-8,4),off(hip,10,3),PD)
 arm('f')
 # Neck tucked into the shoulders; angled face, dark patches, amber eyes.
 poly([off(h,-6,7),off(h,5,7),off(sh,5,-2),off(sh,-5,-2)],SD)
 P(h,[(-10,-4),(-10,-10),(-6,-14),(3,-14),(9,-10),(12,-3),(9,6),(4,11),(-3,9),(-8,5)],HAIR)
 P(h,[(-7,-7),(0,-10),(7,-7),(9,-3),(10,0),(8,2),(8,5),(4,9),(0,10),(-5,7),(-8,2)],SK)
 P(h,[(-7,-4),(-4,-4),(-2,1),(-4,4),(-7,3),(-8,0)],BLACK,False)
 P(h,[(6,-5),(9,-3),(9,0),(7,2),(5,1),(4,-1)],BLACK,False)
 P(h,[(-5,4),(-3,4),(-2,6),(-4,7)],BLACK,False);P(h,[(6,5),(8,4),(7,7),(5,8)],BLACK,False)
 P(h,[(-5,-3),(-1,-2),(0,0),(-4,0)],OUT,False);P(h,[(3,-2),(7,-3),(8,-2),(6,0),(3,0)],OUT,False)
 line(off(h,-3,-1),off(h,-1,-1),(233,190,64));line(off(h,4,-1),off(h,6,-1),(248,209,80));line(off(h,5,-1),off(h,5,-1),(172,100,41))
 line(off(h,2,3),off(h,3,3),SD);line(off(h,0,5),off(h,5,4),OUT);line(off(h,2,5),off(h,4,5),SH)
 # Black topknot, layered olive tips, asymmetrical hanging bangs.
 P(h,[(-4,-16),(-5,-21),(-2,-25),(1,-24),(4,-27),(6,-24),(5,-21),(3,-17)],HAIR)
 line(off(h,-1,-24),off(h,3,-23),(67,77,49))
 P(h,[(-10,-4),(-13,-8),(-9,-13),(-10,-17),(-5,-16),(-3,-20),(-1,-18),(1,-24),(4,-21),(6,-17),(9,-17),(10,-12),(13,-10),(11,-5),(8,-8),(6,-5),(3,-9),(1,-4),(-1,-8),(-4,-4),(-6,-8),(-8,-3)],HAIR)
 P(h,[(-11,-7),(-8,-11),(-6,-8),(-5,-12),(-3,-10),(-1,-6),(1,-9),(3,-5),(5,-10),(7,-7),(9,-9),(11,-6),(9,-3),(7,-4),(5,-2),(3,-5),(0,-3),(-2,-6),(-4,-3),(-6,-6),(-8,-3)],GREEN,False)
 line(off(h,-8,-9),off(h,-6,-6),GH);line(off(h,1,-8),off(h,3,-5),GH);line(off(h,7,-8),off(h,8,-5),GH)
 return s

def arc(s,x,y,rx,ry,a,span,k,white=False,d=1):
 if k<=.015:return
 outer=[];inner=[];center=[]
 for i in range(41):
  t=i/40;ang=a+span*t;w=(1+9*math.sin(math.pi*t)**.85)*k;cx=math.cos(ang);cy=math.sin(ang)
  outer.append((x+d*(rx+w)*cx,y+(ry+w)*cy));inner.append((x+d*(rx-w*.7)*cx,y+(ry-w*.7)*cy));center.append((x+d*rx*cx,y+ry*cy))
 pygame.draw.polygon(s,rgba((245,238,238) if white else (142,10,28),210*k),pts(outer+inner[::-1]));pygame.draw.lines(s,rgba(WHITE if white else CRIMSON,250*k),False,pts(center),max(1,round(3*k)));pygame.draw.lines(s,rgba(WHITE if white else PINK,220*k),False,pts(center[10:30]),1)

def sparks(s,x,y,k,phase,n=15,r=48):
 for i in range(n):
  a=i*2.399+phase*.23;q=.28+.72*((i*.618+phase*.13)%1);px=x+math.cos(a)*r*q;py=y+math.sin(a)*r*q
  pygame.draw.line(s,rgba((255,174,82) if i%3 else WHITE,220*k),pts([(px,py)])[0],pts([(px+8*math.cos(a),py+8*math.sin(a))])[0],1+(i%4==0))

def fx(s,x,y,d,style,k,phase,u,cost=0):
 if k<=.015:return
 cy=y-47;px=x+d*42
 if style=='final':style=('dash','ring','wall','dance')[min(3,int(phase//7))]
 if style in ('dash','claws'):
  for i in range(3 if cost else 2):
   q=(phase*.22+i/3)%1;xx=px+d*(q*137);arc(s,xx,cy+(i-1)*15,17+q*13,27+q*17,-1.4,2.8,k*(1-q*.4),False,d)
  for i in range(6):pygame.draw.line(s,rgba(CRIMSON,100*k),pts([(x-d*(30+i*8),cy-20+i*8)])[0],pts([(x+d*16,cy-20+i*8)])[0],1)
 elif style in ('ring','dance'):
  for i in range(3 if style=='ring' else 2):arc(s,x+d*16,cy+i*8,52+i*18,28+i*11,phase*.8+i*1.9,4.5,k*(1-i*.15),i%2==0,d)
 elif style=='wall':
  for i in range(4):
   xx=x+d*(32+i*35);arc(s,xx,cy,26+i*3,44+i*7,-1.7+phase*.2,3.7,k*(1-i*.1),i%2==1,d)
   for j in range(4):
    p=xx+d*j*6;pygame.draw.polygon(s,rgba((251,127,49),130*k),pts([(p-8,y),(p+4,y-14-(j*7+i*5)%20),(p+10,y)]))
 elif style=='rise':arc(s,px,cy,42,65,-2.1,3.6,k,True,d);arc(s,px,cy,48,71,-1.8,2.8,k*.8,False,d)
 else:arc(s,px,cy,37,44,-1.45+phase*.4,3.1,k,False,d);arc(s,px-8*d,cy,34,38,-1.6+phase*.4,2.8,k*.9,True,d)
 sparks(s,px,cy,k,phase,18 if cost else 8,68 if cost else 30)

def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='gyutaro':return False
 from settings import GROUND_Y
 from characters.gyutaro import animation,spec
 from player import phase_u
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;pos=(round(x-frame.get_width()/2),round(y-gy));m=f.move if f.state=='attack' else None
 if not m or not spec(m.slot):s.blit(frame,pos);return True
 u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);k=p['gyt_power'];style=p['gyt_style'];phase=p['gyt_phase'];l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if style=='final':
  l.fill((22,5,13,round(130*max(0,min(1,u*8,(1-u)*8)))));s.blit(l,(0,0));l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if style in ('dash','dance','final') and k>.02:
  for i in (3,2,1):
   ghost=frame.copy();ghost.set_alpha(round(k*(88-i*17)));s.blit(ghost,(pos[0]-d*i*13,pos[1]))
 s.blit(frame,pos);fx(l,x,y,d,style,k,phase,u,m.cost);s.blit(l,(0,0));return True

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
 k=max(0,1-age/max(.01,life));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=(29 if heavy else 14)*(1.1+(1-k)*.6);sparks(l,x,y,k,seed+age,18 if heavy else 8,r);arc(l,x,y,r,r,-1.5,3.8,k,True,direction);s.blit(l,(0,0))

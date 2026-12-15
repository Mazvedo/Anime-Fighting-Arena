"""Articulated six-path cloak and nine individually animated fox tails."""
import math,pygame
INK=(42,33,36); GOLD=(255,206,64); HI=(255,249,166); AMBER=(219,113,19); DARK=(48,44,37)
def fox(s,x,y,phase=0,scale=1,power=0,k=''):
 def T(p):return (round(x+p[0]*scale),round(y+p[1]*scale))
 def P(p,c,edge=True):
  q=[T(a) for a in p];pygame.draw.polygon(s,c,q)
  if edge:pygame.draw.lines(s,AMBER,True,q,max(1,round(1.6*scale)))
 def L(a,b,c,w=1):pygame.draw.line(s,c,T(a),T(b),max(1,round(w*scale)))
 def C(a,r,c,w=0):pygame.draw.circle(s,c,T(a),max(1,round(r*scale)),max(1,round(w*scale)) if w else 0)
 # Nine separate ribbons, widest at the base, tapering toward independent tips.
 for j in range(9):
  a=[];b=[];mid=[]
  for i in range(25):
   u=i/24; px=-17-(102+(j%3)*19+8*math.cos(j*1.7))*u+15*math.sin(u*math.pi*2+j*.7+phase*.055)*u;py=-57+(j-4)*16*u-25*math.sin(u*math.pi)+12*math.sin(phase*.06+j*.8+u*6)*u
   width=(12+2*math.sin(j))*math.sin(math.pi*(.18+.82*u));a.append((px,py-width));b.append((px,py+width));mid.append((px,py))
  P(a+b[::-1],GOLD);P([(p[0],p[1]+3) for p in a[2:-1]]+mid[-2:1:-1],HI,False)
  pygame.draw.lines(s,(144,81,21),False,[T(p) for p in mid[3:]],max(1,round(scale)))
 # hind legs and haunch, torso and front arm, a long angular fox muzzle
 bob=math.sin(phase*.11)*2;step=math.sin(phase*.29)*12 if k in ('walk_f','walk_b','dash','backdash') else 0;reach=power*(25 if k in ('claw','rush','arm','tails','jab','cross') else 8)
 P([(-38,-63),(-50,-37),(-47+step,-12),(-64+step,-4),(-63+step,0),(-28+step,0),(-19,-20),(-4,-31),(-10,-64)],(237,159,37))
 P([(-36,-78),(-23,-103),(-1,-110),(22,-94),(28,-60),(16,-35),(8,-16),(-9,-9),(-23,-22),(-42,-47)],GOLD)
 P([(-24,-76),(-10,-93),(5,-96),(18,-76),(10,-46),(-9,-32),(-25,-48)],HI,False)
 P([(-25,-38),(-36,-22),(-36-step,-7),(-49-step,-4),(-45-step,0),(-14-step,0),(-10,-14),(4,-35)],GOLD)
 P([(8,-79),(22,-75),(28+reach*.5,-55),(32+reach,-23),(47+reach,-12),(45+reach,-5),(19+reach,-5),(13,-24),(3,-51)],GOLD)
 P([(13,-75),(20,-70),(20+reach*.5,-52),(25+reach,-20),(36+reach,-11),(23+reach,-10),(14,-28),(8,-49)],HI,False)
 for q in (0,8,16):L((24+reach+q,-9),(23+reach+q,-5),AMBER)
 # head, ears, cheek tufts and markings
 P([(-18,-105+bob),(-19,-139+bob),(-7,-125+bob),(0,-133+bob),(10,-119+bob),(23,-145+bob),(26,-111+bob),(35,-98+bob),(54,-88+bob),(48,-78+bob),(26,-74+bob),(17,-63+bob),(2,-71+bob),(-14,-88+bob),(-26,-83+bob)],GOLD)
 P([(-15,-133+bob),(-7,-121+bob),(-15,-114+bob)],AMBER,False);P([(21,-136+bob),(23,-115+bob),(13,-119+bob)],AMBER,False)
 P([(4,-117+bob),(17,-111+bob),(30,-98+bob),(49,-87+bob),(44,-82+bob),(26,-84+bob),(15,-74+bob),(4,-83+bob)],HI,False)
 L((-12,-77+bob),(-6,-69+bob),(151,81,15),1.7);L((5,-116+bob),(13,-111+bob),AMBER,1.4)
 P([(17,-106+bob),(31,-100+bob),(23,-94+bob),(17,-98+bob)],DARK);P([(21,-103+bob),(28,-100+bob),(23,-97+bob)],(255,241,131),False);L((24,-102+bob),(24,-98+bob),DARK,1.5)
 P([(48,-88+bob),(54,-88+bob),(50,-83+bob)],DARK,False);L((30,-80+bob),(47,-82+bob),DARK,1.5)
 for q in range(3):L((0,-99+q*5+bob),(12,-92+q*3+bob),DARK,2)
 C((-9,-65),9,DARK,2);C((-9,-65),3,DARK);L((-12,-54),(-17,-34),DARK,2);L((8,-67),(11,-47),DARK,2)
 # rising sparks stay in the avatar's silhouette
 for j in range(12):
  u=(phase*.018+j/12)%1;px=-55+j*9;py=-8-u*145;P([(px-2,py+3),(px+2,py+3),(px+math.sin(j+phase*.1)*3,py-7)],HI,False)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA);phase=pose.get('six_phase',0);power=pose.get('six_power',0);k=pose.get('six_kind','');cx,gy=anchor
 if rig.get('six_form'):
  fox(s,cx*scale,gy*scale,phase,1.23*scale,power,k);return s
 b=rig.get('scale',1.06);dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 def T(p):return round((cx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def o(p,x,y):return p[0]+x,p[1]+y
 def P(pts,c,edge=True):
  q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
  if edge:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
 def Q(p,pts,c,edge=True):P([o(p,*q) for q in pts],c,edge)
 def L(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*b*scale)))
 def C(p,r,c,w=0):pygame.draw.circle(s,c,T(p),max(1,round(r*b*scale)),max(1,round(w*b*scale)) if w else 0)
 def limb(a,z,w1,w2,c,sh,hi):
  dx,dy=z[0]-a[0],z[1]-a[1];l=max(.01,math.hypot(dx,dy));nx,ny=-dy/l,dx/l;q=[o(a,nx*w1,ny*w1),o(z,nx*w2,ny*w2),o(z,-nx*w2,-ny*w2),o(a,-nx*w1,-ny*w1)];P(q,c);P([q[0],q[1],z,a],sh,False);L(o(a,-nx*w1*.7,-ny*w1*.7),o(z,-nx*w2*.7,-ny*w2*.7),hi)
 skin=(244,196,156);shadow=(173,107,71);hip=J['hip'];sh=J['sh'];h=J['head'];wave=math.sin(phase*.17)
 # Six paths halo is separate from the cloak: nine black spheres with violet glints.
 for i in range(9):
  a=math.pi*.52+i*math.pi*1.35/8;pt=o(sh,-17+math.cos(a)*22,-7+math.sin(a)*28+math.sin(phase*.08+i)*1.5);C(pt,4.4,(72,46,112));C(pt,3.6,(27,25,32));C(o(pt,-.8,-1),1,(94,79,115))
 Q(sh,[(-8,-4),(-13,1),(-14,18),(-17-wave*3,35),(-7,30),(-3,15)],AMBER);Q(sh,[(-8,-3),(-11,7),(-11,23),(-15-wave*3,32),(-7,28),(-4,12)],HI,False)
 def leg(key):
  a,kn,z=J['hj'+key],J['k'+key],J['a'+key];limb(a,kn,5.6,4.5,DARK,(28,26,27),(81,70,53));limb(kn,z,4.5,3.4,DARK,(28,26,27),(81,70,53));Q(z,[(-4,-8),(4,-8),(4,-3),(8,0),(9,3),(-5,3)],GOLD);Q(z,[(-3,-7),(2,-7),(2,0),(7,1),(6,2),(-4,2)],HI,False);L(o(z,-4,-4),o(z,4,-4),AMBER);L(o(z,-4,-1),o(z,4,-1),AMBER);Q(z,[(5,0),(8,0),(9,2),(5,2)],skin,False)
 def arm(key):
  a=o(sh,4 if key=='f' else -4,0);e,z=J['e'+key],J['h'+key];limb(a,e,5.5,4.7,HI,AMBER,GOLD);limb(e,z,4.7,3.6,HI,GOLD,(255,255,207));C(z,3.5,DARK);Q(z,[(-1,-3),(3,-3),(4,0),(2,3),(-1,2)],skin,False)
 leg('b');arm('b');leg('f')
 Q(sh,[(-9,-5),(8,-5),(10,7),(8,24),(-8,24),(-10,8)],DARK);Q(sh,[(-10,-6),(-5,-2),(-4,15),(-7,29),(-12,35+wave*2),(-12,12)],HI);Q(sh,[(5,-5),(10,-7),(12,6),(12,27),(15,35-wave*2),(5,32),(3,16)],GOLD);Q(sh,[(6,-3),(9,-4),(10,6),(10,28),(12,32),(6,30)],HI,False)
 Q(sh,[(-10,-5),(-8,-12),(-4,-8),(-2,-4)],DARK);Q(sh,[(3,-4),(9,-12),(12,-11),(10,-2)],HI)
 for i in range(3):C(o(sh,-2+i*2.6,2),1.2,GOLD);L(o(sh,-1.7+i*2.6,2),o(sh,-2.5+i*2.6,4),GOLD)
 C(o(hip,1,-1),4,GOLD,1.4);arm('f');C(o(sh,7,3),3,DARK,1.2)
 # Black staff follows the hand during movement.
 z=J['hf'];a=-1.05+power*math.sin(phase*.21)*1.5 if k in ('staff','rush','spin','rise') else -1.05;vx,vy=math.cos(a),math.sin(a);p=o(z,-vx*24,-vy*24);q=o(z,vx*33,vy*33);L(p,q,INK,3);L(p,q,(77,72,56),1.4);C(z,2.5,skin)
 # Reuse the existing Naruto hair silhouette, with bright edge facets.
 from sprites import HAIR
 Q(h,[(-4,5),(4,5),(4,10),(-4,10)],skin);Q(h,[(-8,-8),(-4,-12),(5,-11),(9,-6),(9,0),(10,1),(7,3),(5,8),(-2,9),(-7,5),(-9,-1)],skin);Q(h,[(-8,-6),(-6,-4),(-6,4),(-1,8),(-5,7),(-8,2)],shadow,False)
 Q(h,HAIR['naruto'],AMBER);Q(h,[(x*.9,y*.91-1) for x,y in HAIR['naruto']],HI,False);Q(h,[(-5,-14),(-1,-19),(2,-10),(8,-13),(5,-5),(-2,-6)],GOLD,False)
 Q(h,[(-9,-5),(8,-5),(9,-1),(-8,-1)],GOLD);Q(h,[(1,-5),(8,-5),(8,-1),(1,-1)],HI,False);C(o(h,4,-3),1.1,AMBER,1)
 for i in range(2):Q(h,[(-8,-4+i*2),(-18,-7+i*5+wave*2),(-25,-6+i*5-wave*2),(-20,-3+i*5),(-8,-1+i*2)],GOLD)
 Q(h,[(3,.3),(8,-.5),(7.6,2),(4,2)],(255,247,192),False);L(o(h,3,-.5),o(h,8,-1),INK);C(o(h,6,1),1.2,(231,142,24));L(o(h,5,1),o(h,7,1),DARK);L(o(h,6,0),o(h,6,2),DARK)
 for j in range(3):L(o(h,-.3,2+j*1.7),o(h,2.1,2+j*1.7),DARK,1)
 L(o(h,4,6),o(h,7,5),shadow)
 return s

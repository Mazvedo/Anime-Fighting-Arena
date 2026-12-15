"""Articulated golden Super Automaton armor, rendered at the game's pixel scale."""
import math,pygame
INK=(39,27,39);SH=(120,61,30);GOLD=(220,147,42);HI=(255,219,120);ORANGE=(214,111,32);DEEP=(153,78,29);BLUE=(37,54,109);BL=(64,89,157);BD=(22,32,70);COP=(172,77,36);SKIN=(230,188,150);SKD=(169,111,87);HAIR=(105,65,51);CY=(119,255,237)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA);b=pose.get('body_scale',rig.get('scale',1));cx,gy=anchor;phase=pose.get('tesla_phase',0);power=pose.get('tesla_power',0);dy=gy-extent(J)*b-2*b if pose.get('ground',True) else gy-36*b
 hip,sh,h=J['hip'],J['sh'],J['head'];tx,ty=J['tdir']
 def T(p):return round((cx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def P(pts,c,e=True):
  q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
  if e:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
 def Q(o,pts,c,e=True):P([(o[0]+x,o[1]+y) for x,y in pts],c,e)
 def L(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*b*scale)))
 def E(o,x,y,w,hh,c,stroke=0):
  a=T((o[0]+x,o[1]+y));pygame.draw.ellipse(s,c,(*a,max(1,round(w*b*scale)),max(1,round(hh*b*scale))),max(0,round(stroke*scale)))
 def B(x,y):return hip[0]-ty*x-tx*y,hip[1]+tx*x-ty*y
 def body(pts,c,e=True):P([B(*p) for p in pts],c,e)
 def F(a,z):
  dx,yy=z[0]-a[0],z[1]-a[1];n=max(.01,math.hypot(dx,yy));return lambda t,w:(a[0]+dx*t-yy/n*w,a[1]+yy*t+dx/n*w)
 def patch(f,pts,c,e=True):P([f(*p) for p in pts],c,e)
 # Cyan toroidal generator visible behind the back, not a weapon prop.
 o=B(-2,-22)
 E(o,-27,-27,54,57,(27,128,132),4);E(o,-26,-26,52,55,(68,228,214),3);E(o,-25,-25,50,53,(181,255,231),1)
 for i in range(5):
  a=i*math.tau/5+phase*.10;v=(o[0]+26*math.cos(a),o[1]+27*math.sin(a));E(v,-1,-1,3,3,(245,255,211))
 def leg(k):
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];f=F(a,n);g=F(n,z);gold=GOLD if k=='f' else DEEP
  patch(f,[(-.07,-8),(.18,-9),(.77,-6),(1.05,-5),(1.05,5),(.6,7),(.05,8)],BLUE)
  patch(f,[(-.08,-7),(.15,-10),(.72,-6),(1.02,-3),(.87,2),(.35,2),(.02,4)],gold)
  patch(f,[(.04,-7),(.19,-9),(.83,-3),(.45,-4)],HI,False);L(f(.16,5),f(.78,5),BL)
  patch(g,[(-.12,-7),(.18,-7),(.48,-6),(1.04,-5),(1.08,5),(.7,7),(.12,7)],BLUE)
  for j in range(3):patch(g,[(.15+j*.23,-5),(.29+j*.23,-4),(.25+j*.23,5),(.10+j*.23,5)],BL,False);L(g(.28+j*.23,-5),g(.23+j*.23,5),HI)
  patch(g,[(-.10,-7),(.15,-8),(.54,-3),(.36,0),(.06,3),(-.12,5)],gold)
  E(n,-5,-6,10,12,SH);E(n,-4,-5,8,10,HI);E(n,-2,-3,5,6,BLUE);E(n,0,-1,2,3,GOLD)
  Q(z,[(-6,-5),(3,-7),(7,-3),(12,1),(14,5),(9,8),(-7,7),(-9,3)],GOLD)
  Q(z,[(-5,-4),(3,-5),(7,-1),(10,2),(2,3),(-5,1)],BLUE);Q(z,[(-7,4),(12,4),(10,7),(-6,7)],HI,False)
 def arm(k):
  side=1 if k=='f' else -1;a=(sh[0]+side*9,sh[1]);e,z=J['e'+k],J['h'+k];e=(e[0]+side*5,e[1]);z=(z[0]+side*5,z[1]);f=F(a,e);g=F(e,z);gold=GOLD if k=='f' else DEEP
  patch(f,[(-.14,-7),(.24,-8),(.86,-5),(1.1,-4),(1.07,5),(.5,6),(.06,7)],gold)
  patch(f,[(.05,-6),(.22,-7),(.83,-3),(.78,0),(.3,-2)],HI,False);patch(f,[(.29,2),(.89,2),(1.02,4),(.61,5)],ORANGE,False)
  E(e,-5,-5,10,10,BLUE);E(e,-3,-3,6,6,BL)
  patch(g,[(-.13,-6),(.09,-10),(.53,-12),(.99,-10),(1.13,-6),(1.1,8),(.65,10),(.18,8)],gold)
  patch(g,[(.05,-6),(.25,-9),(.60,-10),(.9,-7),(.62,-4),(.2,-3)],HI,False)
  patch(g,[(.15,2),(.65,3),(.99,0),(1.04,6),(.62,9),(.22,6)],SH,False)
  for t in (.30,.56,.78):
   o=g(t,4);E(o,-2,-2,4,4,INK);E(o,-1,-1,2,2,CY)
  patch(g,[(.83,-11),(1.04,-10),(1.11,10),(.89,11)],HI)
  Q(z,[(-5,-5),(3,-6),(7,-2),(7,4),(3,7),(-4,6),(-7,2)],BLUE)
  Q(z,[(-4,-4),(1,-5),(5,-1),(3,2),(-3,1)],BL,False)
  for i in range(3):L((z[0]+2+i,z[1]+1),(z[0]+2+i,z[1]+4),BD)
  # Copper ring enclosing each gauntlet.
  E(z,-9,-9,18,18,INK,3);E(z,-9,-9,18,18,COP,2);E(z,-8,-8,16,16,(249,159,86),1)
 leg('b');arm('b');leg('f')
 body([(-13,-30),(-8,-34),(8,-34),(15,-27),(13,-12),(9,0),(13,12),(6,19),(0,7),(-6,19),(-14,12),(-10,-2),(-15,-16)],BLUE)
 body([(-13,-28),(-5,-31),(6,-31),(14,-26),(12,-12),(7,-5),(9,3),(3,11),(-2,10),(-8,3),(-12,-12)],ORANGE)
 body([(-12,-26),(-6,-31),(-1,-27),(-3,-20),(-10,-18),(-14,-21)],HI)
 body([(6,-31),(14,-26),(14,-20),(6,-17),(2,-23)],GOLD)
 for i in range(5):
  y=-13+i*4;w=9-i*.9;body([(-w,y),(-w+1,y+3),(0,y+5),(w-1,y+3),(w,y),(0,y+2)],GOLD);L(B(-w+1,y),B(0,y+2),HI);L(B(0,y+2),B(w-1,y),HI)
 for side in (-1,1):
  body([(side*8,-4),(side*13,-1),(side*15,8),(side*13,18),(side*7,12),(side*6,3)],GOLD)
  body([(side*10,-2),(side*12,1),(side*12,12),(side*9,8)],HI,False)
  body([(side*14,-29),(side*22,-34),(side*21,-26),(side*17,-16),(side*12,-17),(side*9,-22)],GOLD)
  body([(side*14,-29),(side*22,-34),(side*18,-25),(side*13,-21)],HI,False)
 # One angular finned shoulder; lattice in the reference.
 for i in range(3):
  body([(-12,-28+i*3),(-29,-37+i*4),(-33,-35+i*4),(-16,-24+i*3)],GOLD)
  L(B(-30,-35+i*4),B(-15,-26+i*3),HI)
 arm('f')
 # Circular chest reactor, layered copper and brass.
 r=B(0,-22);E(r,-9,-9,18,18,INK);E(r,-8,-8,16,16,COP);E(r,-6,-6,12,12,GOLD);E(r,-4,-4,8,8,SH);E(r,-3,-3,6,6,(191,225,190));E(r,-1,-1,3,3,(255,255,203))
 for i in range(8):
  a=i*math.tau/8;L((r[0]+6*math.cos(a),r[1]+6*math.sin(a)),(r[0]+8*math.cos(a),r[1]+8*math.sin(a)),HI)
 # Front epaulette on top of the arm, face in lateral three-quarter view.
 body([(9,-29),(19,-34),(22,-37),(20,-28),(16,-20),(10,-19),(7,-24)],GOLD);body([(12,-28),(20,-34),(17,-25),(12,-23)],HI,False);E(B(14,-23),-3,-3,6,6,SH);E(B(14,-23),-2,-2,4,4,HI)
 Q(h,[(-5,3),(6,3),(7,11),(1,13),(-6,10)],BLUE)
 Q(h,[(-7,-10),(1,-13),(8,-9),(8,-3),(8,0),(9,2),(7,3),(7,5),(4,9),(-1,11),(-5,7),(-8,1)],SKIN)
 Q(h,[(-7,-8),(-9,-1),(-7,4),(-4,5),(-4,0),(-1,-6),(3,-7),(6,-4),(8,-6),(9,-11),(5,-15),(-1,-16),(-7,-13)],HAIR)
 Q(h,[(-8,-11),(-3,-15),(2,-15),(-1,-11),(-4,-9),(-5,-3)],(158,102,75),False);Q(h,[(1,-14),(5,-14),(8,-10),(7,-6),(4,-9)],(157,106,83),False)
 # Fine, angular brow and compact eye, facing right; no vertical stripe.
 def facial_line(a,z,c):L((h[0]+a[0],h[1]+a[1]),(h[0]+z[0],h[1]+z[1]),c)
 facial_line((0,-4),(2,-3),(92,58,48));facial_line((2,-3),(6,-4),(92,58,48))
 Q(h,[(0,-1),(2,-2),(6,-2),(5,0),(2,1)],(242,229,211),False)
 facial_line((1,-2),(5,-2),INK);facial_line((4,-1),(4,0),(49,66,86))
 # Small profile nose: one soft contour and a single nostril pixel.
 facial_line((7,1),(8,2),(179,124,98));facial_line((7,3),(7,3),(113,76,65))
 facial_line((2,6),(5,6),(108,72,62));facial_line((-4,3),(-2,7),SKD)

 return s

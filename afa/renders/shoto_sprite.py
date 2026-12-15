"""Articulated side-facing Shoto with two-tone hair, segmented armor and boots."""
import math,pygame
INK=(17,20,36);SKIN=(239,201,173);SHADE=(182,135,115);NAVY=(35,45,91);DARK=(20,27,58);LIGHT=(57,70,126);WHITE=(228,231,226);GRAY=(147,158,164);BELT=(183,172,132)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA);b=pose.get('body_scale',rig.get('scale',1.04));cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 hip,sh,h=J['hip'],J['sh'],J['head'];td=J['tdir']
 def T(p):return round((cx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def o(p,x,y):return p[0]+x,p[1]+y
 def P(pts,c,e=True):
  q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
  if e:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
 def Q(p,pts,c,e=True):P([o(p,*v) for v in pts],c,e)
 def L(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*b*scale)))
 def F(a,z):
  dx,yy=z[0]-a[0],z[1]-a[1];d=max(.01,math.hypot(dx,yy));return lambda t,w:(a[0]+dx*t-yy/d*w,a[1]+yy*t+dx/d*w)
 def patch(f,pts,c,e=True):P([f(*p) for p in pts],c,e)
 def B(x,y):return hip[0]-td[1]*x-td[0]*y,hip[1]+td[0]*x-td[1]*y
 def body(pts,c,e=True):P([B(*p) for p in pts],c,e)
 def leg(k):
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];f=F(a,n);g=F(n,z);base=NAVY if k=='f' else DARK
  patch(f,[(-.12,-6.5),(.2,-7.3),(.75,-5.6),(1.08,-5),(1.08,5),(.45,6.2),(-.12,6)],base);patch(f,[(.07,-6),(.4,-5),(.86,-3),(.52,-1.8)],LIGHT,False);patch(f,[(.15,4),(.65,2),(1.05,4.3),(.5,6)],DARK,False)
  patch(g,[(-.13,-5.8),(.24,-6.2),(.54,-5.3),(1.04,-4.1),(1.04,4.6),(.55,5.9),(-.1,5.8)],WHITE);patch(g,[(.36,-5.2),(.77,-3.8),(1.02,-3.7),(1.02,-1.3),(.4,-2)],GRAY,False)
  patch(g,[(-.12,-5.8),(.24,-6.3),(.36,-5.7),(.36,5.4),(.06,6),(-.13,5.7)],NAVY);patch(g,[(-.05,-4.2),(.12,-4.7),(.28,-2),(.15,3.2),(-.08,3.4)],LIGHT);L(g(.08,-3),g(.27,2.6),DARK,.8)
  patch(g,[(.31,-5.8),(.44,-5.5),(.44,5.4),(.31,5.9)],WHITE);L(g(.5,-1),g(.94,-1),GRAY,1)
  Q(z,[(-5,-4),(4,-4),(6,-1),(11,1),(12,5),(8,7),(-6,7),(-7,3)],WHITE);Q(z,[(-5,1),(1,2),(8,4),(11,4),(10,6),(-5,6)],GRAY,False)
  for j in range(2):L(o(z,1+j*3,-1+j),o(z,6+j*2,1+j),DARK,.9)
  L(o(z,-5,6),o(z,10,6),INK,1.1)
 def arm(k):
  off=3 if k=='f' else -3;a=o(sh,off,0);e=o(J['e'+k],off,0);z=o(J['h'+k],off,0);f=F(a,e);g=F(e,z)
  patch(f,[(-.14,-5.5),(.05,-6.4),(.75,-5),(1.03,-4.3),(1.03,4.5),(.63,5.8),(-.16,5)],NAVY if k=='f' else DARK);patch(f,[(.06,-5),(.5,-3.7),(.82,-3.6),(.5,-1.4)],LIGHT,False)
  patch(f,[(.72,-4.8),(1.05,-4.1),(1.05,4.3),(.72,4.8)],SKIN)
  patch(g,[(-.12,-4.3),(.48,-3.9),(1.05,-3.1),(1.05,3.2),(.48,4),(-.12,4.3)],SKIN);patch(g,[(.05,2),(.62,1.4),(1.05,2),(1.05,3.2),(.48,4),(-.12,4.3)],SHADE,False)
  patch(g,[(.06,-4.5),(.3,-4.1),(.31,4.2),(.06,4.6)],WHITE);L(g(.13,-3.2),g(.26,-3),GRAY,.8)
  if k=='b':patch(g,[(.67,-4.3),(.97,-4),(1.04,3.7),(.67,4.3)],(95,61,65));patch(g,[(.72,-3.3),(.93,-3.1),(.93,1),(.72,1)],GRAY)
  patch(g,[(.95,-3.3),(1.2,-3.5),(1.34,-1.3),(1.34,1.9),(1.17,3.6),(.95,3.2)],SKIN);L(g(1.09,-2),g(1.24,1.9),SHADE,.7)
 leg('b');arm('b');leg('f')
 body([(-9,-25),(-6,-30),(5,-29),(10,-24),(9,-12),(8,3),(-8,3),(-10,-9)],NAVY);body([(-9,-24),(-5,-20),(-6,-4),(-8,2),(-10,-9)],DARK,False);body([(1,-23),(7,-21),(6,-13),(2,-10),(-1,-17)],LIGHT,False)
 for x in (-7,6):
  for j in range(3):
   yy=-27+j*7;body([(x-2.6,yy),(x+2.6,yy),(x+2.5,yy+5.6),(x-2.5,yy+5.6)],WHITE);body([(x+1.4,yy+.4),(x+2.2,yy+.4),(x+2.1,yy+5),(x+1.3,yy+5)],GRAY,False)
 L(B(0,-25),B(0,1),DARK,1);L(B(-6,-8),B(-1,-5),DARK,.8);L(B(2,-4),B(7,-6),DARK,.8)
 body([(-9,-2),(9,-2),(9,3),(-9,3)],BELT)
 for x in (-7,-2,3,7):body([(x-1.8,-2),(x+1.8,-2),(x+1.8,3),(x-1.8,3)],(211,201,158));L(B(x,-1),B(x,2),(115,106,85),.7)
 for x in (-5,6):body([(x-1,3),(x+1,3),(x+1,9),(x-1,9)],GRAY)
 Q(h,[(-4,4),(4,4),(4,10),(-4,10)],SKIN);Q(h,[(-5,6),(-4,12),(5,12),(5,6)],NAVY);L(o(h,-3,9),o(h,4,9),GRAY,.8);arm('f')
 Q(h,[(-8,-6),(-5,-11),(4,-11),(8,-7),(8,-2),(9,0),(7,3),(5,7),(1,9),(-4,7),(-7,4),(-9,0)],SKIN);Q(h,[(-8,-6),(-5,-4),(-5,3),(0,8),(-4,7),(-7,4),(-9,0)],SHADE,False)
 # Red side and its characteristic birthmark-like scar; eyes deliberately small.
 Q(h,[(1,-6),(7,-6),(8,-2),(7,2),(4,2.7),(1,.5)],(160,74,67),False)
 Q(h,[(1,-3),(7,-3.8),(7.5,-2),(4,-.8),(1,-1.5)],(247,245,234),False);L(o(h,1,-4.3),o(h,7,-4.5),INK,.9);L(o(h,5,-3.2),o(h,5,-1.3),(57,144,163),1.1);L(o(h,4,5),o(h,7,4.8),(119,76,68),.7)
 # Overlapping locks, swept towards the right; each side has separate shading.
 Q(h,[(-10,3),(-12,-3),(-13,-9),(-10,-15),(-5,-19),(0,-20),(5,-19),(10,-16),(13,-11),(12,-4),(9,-2),(7,-5),(5,-7),(2,-5),(0,-7),(-3,-3),(-5,-6),(-7,2)],(100,111,123));Q(h,[(-11,-8),(-9,-14),(-4,-18),(1,-19),(3,-16),(0,-10),(-2,-5),(-4,-8),(-7,-2),(-7,-8),(-10,-3)],(232,236,239),False)
 Q(h,[(0,-20),(6,-19),(11,-16),(13,-11),(12,-4),(9,-2),(7,-5),(5,-7),(2,-5),(1,-8),(-1,-5),(0,-12)],(112,29,39));Q(h,[(3,-18),(8,-16),(11,-11),(10,-5),(8,-8),(7,-12),(5,-5),(4,-10),(2,-7)],(165,45,54),False)
 for a,z in [((-9,-13),(-7,-8)),((-5,-16),(-3,-9)),((-1,-16),(-2,-8))]:L(o(h,*a),o(h,*z),(255,255,252),.8)
 for a,z in [((4,-17),(5,-10)),((8,-15),(10,-8))]:L(o(h,*a),o(h,*z),(205,73,73),.8)
 return s

"""Sukuna Shinjuku: articulated pixel art, white robe and black markings."""
import math,pygame
INK=(23,21,28);SKIN=(235,187,153);SHADE=(177,123,98);LIT=(255,216,178);WHITE=(230,234,234);WS=(157,167,173);WL=(250,251,246);HAIR=(25,24,34);HL=(50,48,61);MARK=(43,34,40)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA);b=pose.get('body_scale',rig.get('scale',1.1));cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 hip,sh,h=J['hip'],J['sh'],J['head'];tx,ty=J['tdir'];phase=pose.get('sukuna_shinjuku_phase',0)
 def T(p):return round((cx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def P(pts,c,e=True):
  q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
  if e:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
 def L(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*b*scale)))
 def Q(p,pts,c,e=True):P([(p[0]+x,p[1]+y) for x,y in pts],c,e)
 def B(x,y):return hip[0]-ty*x-tx*y,hip[1]+tx*x-ty*y
 def body(pts,c,e=True):P([B(*p) for p in pts],c,e)
 def F(a,z):
  dx,yy=z[0]-a[0],z[1]-a[1];n=max(.01,math.hypot(dx,yy));return lambda t,w:(a[0]+dx*t-yy/n*w,a[1]+yy*t+dx/n*w)
 def patch(f,pts,c,e=True):P([f(*p) for p in pts],c,e)
 # Wide white trousers, layered folds and tabi sandals.
 for k in ('b','f'):
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];f=F(a,n);g=F(n,z);col=WHITE if k=='f' else (190,198,202)
  patch(f,[(-.16,-7),(.08,-10),(.53,-11),(1.12,-9),(1.18,9),(.46,11),(-.16,8)],col)
  patch(f,[(.06,-7),(.42,-8),(.9,-5),(1.1,-2),(.5,-3),(.2,-4)],WS,False)
  patch(f,[(.15,3),(.6,6),(1,5),(.78,1)],WL,False)
  patch(g,[(-.17,-9),(.25,-11),(.67,-8),(.88,-4),(1.02,-3),(1.06,3),(.77,5),(.5,9),(.12,10),(-.15,8)],col)
  patch(g,[(.01,-7),(.30,-8),(.66,-5),(.85,-3),(.65,0),(.3,-4)],WS,False)
  patch(g,[(.12,4),(.48,6),(.68,3),(.39,1)],WL,False)
  Q(z,[(-4,-6),(4,-6),(5,0),(10,2),(11,5),(8,7),(-5,6),(-6,3)],WHITE)
  Q(z,[(-4,-3),(4,-3),(4,-1),(-4,-1)],INK,False);L((z[0]-5,z[1]+5),(z[0]+10,z[1]+5),INK,2);L((z[0]+6,z[1]+1),(z[0]+5,z[1]+5),INK)
 def arm(k):
  off=-6 if k=='f' else 6;a=(sh[0]+off,sh[1]-1);e=(J['e'+k][0]+off,J['e'+k][1]);z=(J['h'+k][0]+off,J['h'+k][1]);f=F(a,e);g=F(e,z)
  patch(f,[(-.12,-5),(.18,-6),(.58,-6),(1.1,-4),(1.1,4),(.48,5),(-.1,4)],SKIN)
  patch(f,[(.05,-4),(.4,-5),(.76,-3),(.52,-1),(.2,-1)],LIT,False)
  patch(f,[(.2,3),(.65,3.5),(1,2.5),(.7,0)],SHADE,False)
  for t in (.37,.55):patch(f,[(t,-5.8),(t+.08,-5.8),(t+.08,5),(t,5)],MARK,False)
  patch(g,[(-.15,-4),(.15,-5),(.74,-4),(1.1,-3),(1.1,3),(.45,4),(-.13,3)],SKIN)
  patch(g,[(.03,-3),(.35,-4),(.85,-2),(.72,0),(.26,-1)],LIT,False)
  for t in (.69,.85):patch(g,[(t,-4),(t+.07,-4),(t+.07,3.5),(t,3.5)],MARK,False)
  Q(z,[(-4,-3),(2,-4),(5,-2),(5,2),(2,4),(-3,4),(-5,1)],SKIN)
  L((z[0]+1,z[1]-1),(z[0]+3,z[1]+1),MARK)
 arm('b')
 # Sleeveless white wrap, high black collar and tied sash.
 body([(-11,-29),(-5,-33),(4,-33),(11,-29),(13,-20),(9,-14),(8,-6),(11,5),(4,8),(-9,7),(-11,3),(-9,-9),(-13,-20)],WHITE)
 body([(-10,-25),(-6,-22),(-7,-14),(-5,-9),(-7,-4),(-8,5),(-10,2),(-9,-10)],WS,False)
 body([(-5,-33),(4,-33),(5,-25),(1,-17),(-3,-24)],INK)
 body([(-5,-32),(-1,-31),(1,-24),(-3,-26)],HL,False)
 body([(-9,-3),(8,-3),(9,0),(1,1),(-10,0)],INK)
 body([(-2,-2),(1,-1),(-1,2),(1,8),(-2,10),(-4,6),(-3,1)],INK)
 body([(6,-15),(9,-18),(7,-6),(5,-4),(5,-9)],WL,False)
 arm('f')
 # Face and distinctive black spikes, narrow red eye and markings.
 Q(h,[(-8,-11),(-4,-15),(5,-14),(9,-9),(9,-4),(10,0),(8,2),(8,4),(4,9),(-2,8),(-7,3),(-9,-3)],SKIN)
 Q(h,[(-7,-7),(-5,-3),(-4,2),(0,6),(4,8),(-2,8),(-7,3)],SHADE,False)
 Q(h,[(0,-5),(7,-6),(8,-4),(5,-2),(1,-3)],INK,False)
 Q(h,[(1,-4),(6,-5),(7,-4),(5,-3),(2,-3)],WL,False);L((h[0]+5,h[1]-4),(h[0]+5,h[1]-3),(186,32,48))
 L((h[0]+1,h[1]-7),(h[0]+7,h[1]-8),INK)
 L((h[0]+3,h[1]+4),(h[0]+7,h[1]+3),INK)
 L((h[0]+1,h[1]-9),(h[0]+1,h[1]-8),MARK);L((h[0]+3,h[1]-10),(h[0]+3,h[1]-8),MARK);L((h[0]+5,h[1]-8),(h[0]+5,h[1]-8),MARK)
 L((h[0]-5,h[1]-3),(h[0]-2,h[1]+1),MARK);L((h[0]-2,h[1]+1),(h[0]-3,h[1]+3),MARK);L((h[0]+6,h[1]+1),(h[0]+8,h[1]+1),MARK);L((h[0]+1,h[1]+7),(h[0]+3,h[1]+6),MARK)
 Q(h,[(-9,1),(-11,-4),(-13,-8),(-10,-9),(-14,-15),(-9,-14),(-11,-20),(-6,-17),(-6,-23),(-2,-19),(0,-24),(3,-19),(6,-23),(7,-18),(11,-21),(10,-16),(14,-17),(11,-12),(12,-10),(8,-8),(7,-10),(5,-9),(4,-12),(2,-10),(0,-12),(-2,-9),(-4,-11),(-6,-8),(-7,-3)],HAIR)
 Q(h,[(-10,-12),(-6,-17),(-4,-15),(-2,-19),(0,-16),(3,-20),(4,-16),(7,-18),(8,-14),(11,-15),(8,-11),(4,-14),(1,-12),(-1,-15),(-5,-12)],HL,False)
 return s

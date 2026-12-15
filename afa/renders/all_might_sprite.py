"""Articulated All Might; hero suit, two swept hair tufts and graphic cel shading."""
import math,pygame
INK=(13,17,28);BLUE=(38,51,124);DARK=(20,26,65);MID=(54,72,157);HI=(85,103,183);RED=(201,36,39);RED_D=(116,23,32);WHITE=(240,242,241);GRAY=(155,172,185);GOLD=(249,211,54);GOLD_D=(162,123,31);GOLD_H=(255,239,132);SKIN=(235,172,121);SK_D=(143,88,67);SK_H=(255,204,151)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA);b=float(pose.get('body_scale',rig.get('scale',1.28)));cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 hip,sh,h=J['hip'],J['sh'],J['head'];tx,ty=J['tdir']
 def T(p):return round((cx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def P(pts,c,e=True):
  q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
  if e:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
 def L(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*b*scale)))
 def Q(p,pts,c,e=True):P([(p[0]+x,p[1]+y) for x,y in pts],c,e)
 def B(x,y):return hip[0]-ty*x-tx*y,hip[1]+tx*x-ty*y
 def body(pts,c,e=True):P([B(*p) for p in pts],c,e)
 def F(a,z):
  dx,dy=z[0]-a[0],z[1]-a[1];n=max(.01,math.hypot(dx,dy));return lambda t,w:(a[0]+dx*t-dy/n*w,a[1]+dy*t+dx/n*w)
 def patch(f,pts,c,e=True):P([f(*p) for p in pts],c,e)
 def leg(k):
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];f=F(a,n);g=F(n,z);col=BLUE if k=='f' else DARK
  patch(f,[(-.17,-8),(.17,-9.1),(.52,-8.6),(.88,-6.1),(1.12,-5.6),(1.06,5.6),(.55,8.2),(.12,8.4),(-.18,6.2)],col)
  patch(f,[(.04,-7.6),(.30,-8),(.78,-4.5),(.92,-2),(.50,1.3),(.13,2.5)],MID if k=='f' else BLUE,False)
  patch(f,[(-.05,-8),(.2,-8.7),(.52,-8),(.8,-6.5),(.55,-4.5),(.24,-4.9),(-.1,-5.4)],WHITE)
  patch(f,[(.20,-5.4),(.53,-4.7),(.84,-6.2),(.93,-5.2),(.61,-3),(.22,-3.7)],RED,False)
  patch(f,[(.14,4.2),(.54,7.1),(.93,5.2),(1.06,1.1),(.61,3.2)],DARK,False)
  patch(g,[(-.14,-5.7),(.23,-7.1),(.52,-6.8),(1.08,-4.6),(1.07,5),(.46,6.1),(-.14,5.5)],col)
  patch(g,[(.12,-4.8),(.38,-5.8),(.82,-3.8),(.91,0),(.3,1.2)],MID,False)
  # chevron boot collar then yellow calf and boot
  patch(g,[(.31,-6.8),(.42,0),(.28,6.4),(.59,6.2),(.73,.1),(.56,-6.4)],RED)
  patch(g,[(.40,-6.7),(.51,0),(.39,6.3),(.50,6.3),(.63,0),(.48,-6.6)],WHITE,False)
  patch(g,[(.56,-6.4),(.73,.1),(.59,6.2),(1.10,5.5),(1.12,-4.8)],GOLD)
  patch(g,[(.65,-4.3),(.77,.1),(1.07,-1.1),(1.08,-4.3)],GOLD_H,False)
  patch(g,[(.73,.1),(.62,5.4),(1.09,4.7),(1.1,1.6)],GOLD_D,False)
  Q(z,[(-5,-6),(4,-6),(6,-2),(11,0),(14,3),(13,6),(9,8),(-6,8),(-7,3)],GOLD)
  Q(z,[(3,-3),(6,0),(11,1),(12,4),(5,4),(1,1)],GOLD_H,False)
  Q(z,[(-6,6),(13,6),(12,8),(-5,8)],WHITE)
 def arm(k):
  off=-5 if k=='f' else 5;a=(sh[0]+off,sh[1]);e=(J['e'+k][0]+off,J['e'+k][1]);z=(J['h'+k][0]+off,J['h'+k][1]);f=F(a,e);g=F(e,z);col=BLUE if k=='f' else DARK
  patch(f,[(-.24,-7.1),(-.04,-9.7),(.27,-10),(.59,-8.8),(.91,-6.3),(1.12,-5.1),(1.09,5.3),(.64,7.9),(.21,9.1),(-.18,7)],col)
  patch(f,[(-.03,-8.1),(.24,-9.1),(.52,-6.8),(.66,-3.4),(.37,.5),(.02,-1.7)],MID if k=='f' else BLUE,False)
  patch(f,[(.36,1.2),(.6,7.6),(1.03,5.1),(1.05,1.2),(.76,-.4)],DARK,False)
  patch(f,[(-.1,-8.4),(.05,-9.3),(.17,-8.4),(.23,7.9),(.05,8.5)],RED)
  patch(f,[(.05,-9),(.12,-8.6),(.16,8.2),(.09,8.4)],WHITE,False)
  patch(g,[(-.15,-5.7),(.15,-7.7),(.47,-8.5),(.81,-6),(1.02,-4.8),(1.06,5.3),(.51,7.8),(.08,6.4)],col)
  # gauntlet with pointed fins and white-blue cuff
  patch(g,[(.14,-7.1),(-.27,-10.8),(.35,-10.4),(.77,-7.5),(1.04,-5.8),(1.04,5.8),(.62,8.8),(-.18,9.7),(.15,5.8),(.33,0)],GOLD)
  patch(g,[(.12,-8.8),(.42,-8.1),(.79,-5.1),(.65,-1.5),(.39,-3)],GOLD_H,False)
  patch(g,[(.23,5.7),(.62,7.8),(.98,5.1),(.91,1.2),(.51,3.3)],GOLD_D,False)
  patch(g,[(.77,-6),(.94,-5.5),(.95,5.6),(.78,6.5)],BLUE)
  patch(g,[(.81,-5.8),(.88,-5.6),(.88,5.8),(.82,6)],WHITE,False)
  patch(g,[(.94,-4.8),(1.22,-4.5),(1.42,-1.5),(1.4,3.5),(1.22,5),(.96,4.5)],SKIN)
  patch(g,[(1.08,-4),(1.28,-3.7),(1.35,-1),(1.12,.2)],SK_H,False)
  patch(g,[(1.17,.5),(1.4,1),(1.38,3.5),(1.2,4.5),(1.02,3.8)],SK_D,False)
  for w in (-2,0,2):L(g(1.24,w),g(1.40,w+.3),INK,.55)
 leg('b');arm('b');leg('f')
 # Side-facing torso: back on the left, chest projecting to the right.
 # The near shoulder covers the rear half of the chest; only one pectoral
 # and one flank are exposed, rather than a symmetrical frontal V.
 body([(-9,2),(-12,-9),(-15,-20),(-13,-29),(-8,-34),(4,-34),(10,-30),(15,-24),(15,-20),(10,-14),(8,-5),(8,2),(0,5)],BLUE)
 body([(-13,-28),(-8,-31),(-3,-28),(-4,-19),(-10,-16),(-14,-20)],MID)
 body([(-2,-30),(5,-31),(11,-26),(14,-22),(10,-17),(3,-16),(-2,-20)],MID)
 body([(-11,-18),(-6,-15),(-3,-16),(-4,-8),(-7,-2),(-11,-8)],DARK,False)
 body([(2,-15),(10,-17),(9,-10),(6,-6),(2,-6)],DARK,False)
 # Asymmetric red abdominal stripe and cel-shaded side facets.
 body([(0,-16),(9,-17),(8,-9),(6,-2),(2,2),(-2,-1),(-3,-8)],RED_D)
 for yy in (-13,-8,-3):
  body([(0,yy),(7,yy-1),(6,yy+2),(2,yy+3),(-1,yy+1)],RED,False)
 body([(-11,-30),(-7,-30),(0,-25),(7,-22),(12,-25),(15,-23),(11,-19),(6,-17),(1,-19),(-6,-23),(-12,-25)],RED)
 body([(-10,-29),(-7,-28),(1,-24),(7,-21),(12,-24),(13,-23),(8,-19),(2,-21),(-7,-25)],WHITE,False)
 body([(5,-18),(8,-19),(7,-12),(5,-9),(3,-10)],RED,False)
 body([(-11,-10),(-7,-7),(-4,-2),(-8,0),(-12,-5)],WHITE)
 body([(-10,-9),(-7,-7),(-4,-3),(-5,-2),(-9,-5)],RED,False)
 # Belt wraps around the flank; buckle is near the forward edge.
 body([(-10,-2),(-4,-1),(3,0),(8,-2),(9,3),(5,6),(3,8),(-2,5),(-10,3)],GOLD)
 body([(-8,-1),(-2,0),(-2,3),(-8,2)],GOLD_D,False)
 for yy in (0,1.7):body([(-8,yy),(-3,yy+.4),(-3,yy+1),(-8,yy+.6)],INK,False)
 body([(3,0),(8,-1),(8,3),(3,7),(1,3)],WHITE)
 body([(3,1),(7,0),(6,3),(3,5),(2,3)],RED,False)
 body([(2,0),(4,2),(7,-1),(8,0),(4,5),(3,7)],GOLD,False)
 arm('f')
 # Profile neck and jaw. One eye only, completely black; nose and chin
 # form the actual right-facing silhouette, not a frontal mask.
 Q(h,[(-8,1),(3,3),(5,11),(-3,13),(-9,8)],SK_D)
 Q(h,[(-6,4),(-2,5),(0,11),(-4,11)],SKIN,False)
 Q(h,[(-8,-8),(-4,-13),(3,-13),(8,-10),(10,-6),(10,-3),(13,0),(11,2),(10,3),(11,5),(9,9),(5,11),(-1,10),(-5,7),(-9,1)],SKIN)
 Q(h,[(-8,-7),(-4,-8),(-4,-1),(-1,3),(0,8),(5,10),(-1,10),(-5,7),(-9,1)],SK_D,False)
 Q(h,[(1,-11),(5,-11),(8,-8),(9,-6),(5,-6),(1,-8)],SK_H,False)
 # Ear behind the eye; dark temple and a single black eye socket.
 Q(h,[(-8,-3),(-5,-4),(-3,-1),(-4,3),(-7,4),(-9,1)],SKIN)
 Q(h,[(-7,-1),(-5,-2),(-5,1),(-7,2)],SK_D,False)
 Q(h,[(0,-5),(3,-6),(7,-5),(10,-4),(10,-1),(7,0),(3,-1),(1,-3)],(0,0,0),False)
 Q(h,[(0,-6),(3,-8),(7,-7),(10,-5),(9,-4),(5,-5),(2,-5)],GOLD_D)
 Q(h,[(2,-7),(5,-7),(9,-5),(8,-5),(4,-6)],GOLD_H,False)
 Q(h,[(8,-1),(10,-2),(13,0),(10,1),(8,1)],SK_H,False)
 L((h[0]+10,h[1]+2),(h[0]+12,h[1]+1.5),SK_D,.7)
 L((h[0]-1,h[1]+1),(h[0]+1,h[1]+5),SK_D,1)
 # Wide grin following the side of the jaw, with teeth and shadow.
 Q(h,[(0,2),(4,3),(10,2.5),(10,5),(8,8),(4,8),(1,5)],INK)
 Q(h,[(1,3),(4,4),(9,3),(9,5.1),(7,6.7),(4,6.6)],WHITE,False)
 L((h[0]+3,h[1]+5.5),(h[0]+8,h[1]+5),GRAY,.55)
 # Swept golden mane and two upward tufts, layered as in the reference.
 Q(h,[(-9,4),(-14,6),(-11,1),(-16,1),(-11,-3),(-15,-6),(-10,-9),(-12,-12),(-6,-15),(-2,-17),(4,-16),(8,-14),(10,-10),(7,-9),(4,-10),(0,-9),(-3,-6),(-5,-4),(-7,0)],GOLD_D)
 Q(h,[(-13,-6),(-8,-10),(-10,-12),(-4,-14),(0,-15),(5,-14),(8,-11),(4,-12),(0,-11),(-4,-8),(-7,-6),(-9,-3),(-12,-1),(-9,-5)],GOLD,False)
 Q(h,[(-13,4),(-9,0),(-7,-3),(-6,0),(-10,3)],GOLD,False)
 for a,z in [((-10,-8),(-3,-12)),((-11,-4),(-5,-8)),((-11,1),(-7,-3)),((-2,-14),(5,-13))]:L((h[0]+a[0],h[1]+a[1]),(h[0]+z[0],h[1]+z[1]),GOLD_H,.8)
 Q(h,[(3,-14),(-5,-18),(-12,-26),(-17,-39),(-8,-31),(-2,-24),(4,-18),(6,-14)],GOLD)
 Q(h,[(3,-15),(-5,-21),(-12,-32),(-15,-36),(-7,-24),(-1,-18)],GOLD_H,False)
 Q(h,[(4,-15),(7,-23),(8,-33),(7,-40),(12,-30),(13,-24),(10,-17),(7,-13)],GOLD)
 Q(h,[(6,-15),(9,-23),(9,-31),(8,-37),(11,-30),(11,-23),(8,-17)],GOLD_H,False)
 return s

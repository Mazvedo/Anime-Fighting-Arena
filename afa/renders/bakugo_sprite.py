"""Bakugo's articulated arcade costume; all shapes follow the game skeleton."""
import math, pygame
INK=(15,17,22); BLACK=(36,40,47); DARK=(22,25,31); MID=(55,60,70); LIGHT=(91,98,108)
RED=(181,63,23); ORANGE=(243,114,41); GOLD=(255,177,88); SKIN=(239,200,169); SHADOW=(180,135,113)
HAIR=(239,222,183); HAIR_LIGHT=(255,245,217); HAIR_SHADOW=(161,143,108)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA)
 b=float(pose.get('body_scale',rig.get('scale',1.08))); cx,gy=anchor
 dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 hip,sh,h=J['hip'],J['sh'],J['head']; tx,ty=J['tdir']
 def T(p):return round((cx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def P(pts,c,edge=True):
  q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
  if edge:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
 def L(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*b*scale)))
 def C(p,r,c):pygame.draw.circle(s,c,T(p),max(1,round(r*b*scale)))
 def B(x,y):return hip[0]-ty*x-tx*y,hip[1]+tx*x-ty*y
 def body(pts,c,e=True):P([B(*p) for p in pts],c,e)
 def Q(p,pts,c,e=True):P([(p[0]+x,p[1]+y) for x,y in pts],c,e)
 def F(a,z):
  dx,dy=z[0]-a[0],z[1]-a[1];n=max(.01,math.hypot(dx,dy))
  return lambda t,w:(a[0]+dx*t-dy/n*w,a[1]+dy*t+dx/n*w)
 def patch(f,pts,c,e=True):P([f(*p) for p in pts],c,e)
 def leg(k):
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];f=F(a,n);g=F(n,z);col=BLACK if k=='f' else DARK
  patch(f,[(-.14,-7.2),(.35,-7.5),(.88,-5.8),(1.12,-5.1),(1.1,5.4),(.48,6.8),(-.12,6.5)],col)
  patch(f,[(.05,-6),(.35,-6.4),(.66,-3.5),(.19,1.6)],MID,False)
  patch(f,[(.43,-7),(.60,-6.8),(.65,6.1),(.48,6.4)],DARK)
  patch(f,[(.73,-6.4),(.86,-5.8),(.9,5.6),(.75,6)],DARK)
  patch(f,[(.46,-4),(.59,-4),(.61,-.9),(.47,-1)],MID)
  patch(g,[(-.12,-5.8),(.3,-6.8),(.83,-4.9),(1.08,-4.8),(1.06,5.2),(.5,6),(-.12,5.8)],DARK)
  patch(g,[(.12,-5.4),(.44,-4.9),(.84,-3.5),(.95,1),(.26,1.4)],MID,False)
  # knee armour, orange eye-shaped inlays, shin guard and ankle buckle
  patch(g,[(-.24,-5.1),(-.02,-7),(.31,-5.8),(.40,0),(.22,6.1),(-.04,6.6),(-.26,2)],MID)
  patch(g,[(-.17,-4.2),(.06,-5),(.21,-2),(.04,0)],LIGHT,False)
  for w in (-3.2,3):patch(g,[(.02,w-1.1),(.12,w),(.02,w+1.1),(-.05,w)],ORANGE)
  patch(g,[(.38,-5.4),(.53,-5.7),(.58,5.5),(.42,5.3)],BLACK)
  patch(g,[(.59,-4.3),(.87,-3.7),(.88,.7),(.59,.9)],MID)
  Q(z,[(-5,-6),(4,-6),(6,-2),(11,0),(13,3),(12,7),(-6,7),(-7,3)],BLACK)
  Q(z,[(-6,3),(-1,4),(3,2),(7,0),(12,3),(12,7),(-6,7)],RED)
  Q(z,[(3,1),(8,0),(11,2),(7,3)],ORANGE,False)
  Q(z,[(-6,6),(12,6),(11,8),(8,8),(7,7),(4,8),(1,8),(0,7),(-5,8)],INK)
  L((z[0]-2,z[1]-4),(z[0]+4,z[1]-1),LIGHT,.7)
 def arm(k):
  off=3 if k=='f' else -3; a=(sh[0]+off,sh[1]);e=(J['e'+k][0]+off,J['e'+k][1]);z=(J['h'+k][0]+off,J['h'+k][1]);f=F(a,e);g=F(e,z)
  patch(f,[(-.12,-5.4),(.2,-6.1),(.94,-4.4),(1.06,4.5),(.3,5.4),(-.12,5)],BLACK if k=='f' else DARK)
  patch(f,[(.06,-4.7),(.31,-5),(.42,-2.8),(.12,-1.2)],MID,False)
  patch(f,[(.31,-5.8),(.45,-5.5),(.48,5.3),(.34,5.5)],ORANGE)
  patch(f,[(.04,-5),(.16,-4.6),(.29,-3.5),(.17,-1.7),(.03,-2.5)],LIGHT)
  # huge grenade-shaped gauntlet, attached to the forearm rather than the hand
  patch(g,[(-.28,-5),(-.16,-9.2),(.13,-11),(.66,-10.6),(.96,-8.2),(1.08,-5.5),(1.06,5.5),(.87,8.6),(.24,11),(-.12,9.4),(-.28,5)],DARK)
  patch(g,[(-.13,-8.5),(.17,-10),(.59,-9.5),(.84,-7.5),(.87,0),(.48,1.7),(.04,-.4)],MID,False)
  patch(g,[(.05,-9.8),(.23,-10.4),(.27,9.8),(.09,10.1)],BLACK)
  patch(g,[(.67,-9.5),(.88,-8),(.96,8),(.72,9.6)],BLACK)
  for t in (.37,.58):
   for w in (-5.5,.2,5.3):
    patch(g,[(t-.065,w-2),(t+.06,w-2.3),(t+.095,w+.3),(t+.025,w+2),(t-.065,w+1.1)],INK,False)
  # angular outer fins and segmented glove
  patch(g,[(-.25,-7.5),(-.58,-13),(.38,-13.1),(.94,-9.4),(1.08,-6.8),(.64,-8.4)],MID)
  patch(g,[(.05,9.5),(.7,12),(.97,8.4),(.8,7)],BLACK)
  patch(g,[(.97,-5.1),(1.25,-4.1),(1.40,-1.2),(1.37,3.5),(1.17,5.4),(.97,4.6)],RED)
  patch(g,[(1.04,-4.7),(1.27,-3.8),(1.3,-1.5),(1.09,-1)],ORANGE,False)
  for w in (-2,0,2.2):L(g(1.15,w),g(1.35,w+.4),INK,.65)
 leg('b');arm('b');leg('f')
 body([(-9,-27),(-5,-30),(6,-29),(11,-24),(9,-10),(8,2),(-8,3),(-11,-8)],BLACK)
 body([(-9,-23),(-5,-26),(-2,-18),(-3,-7),(-8,-3)],MID,False)
 body([(2,-25),(9,-23),(8,-13),(5,-8),(2,-13)],DARK,False)
 # harness X, broad orange straps with dark edges
 body([(-9,-25),(-5,-27),(9,-5),(8,-2),(4,-3),(-9,-20)],RED)
 body([(8,-26),(11,-22),(-7,-3),(-10,-5),(-9,-10),(4,-24)],RED)
 body([(-8,-24),(-6,-24),(7,-5),(5,-5)],ORANGE,False)
 body([(8,-25),(9,-23),(-8,-5),(-8,-8)],ORANGE,False)
 for x in (-8,7):
  body([(x-2,-28),(x+2,-28),(x+2,-19),(x-2,-19)],(185,193,199))
  for y in (-26,-21):C(B(x,y),.85,INK)
 for x,y in ((5,-19),(3,-15)):C(B(x,y),1.4,ORANGE)
 body([(-10,-3),(9,-3),(10,2),(-10,2)],DARK)
 for x in (-7,-2,3,7):body([(x-1.5,-2),(x+1.5,-2),(x+1.5,1.5),(x-1.5,1.5)],MID)
 for x in (-9,8):
  body([(x-2,-2),(x+2,-2),(x+2,8),(x-2,8)],RED);body([(x-2,-2),(x+2,-2),(x+2,0),(x-2,0)],LIGHT);body([(x-2,6),(x+2,6),(x+2,8),(x-2,8)],MID)
 arm('f')
 # high collar sits below the face
 Q(h,[(-9,1),(-4,3),(6,2),(9,4),(8,12),(-5,13),(-10,8)],DARK)
 for x,y in ((2,5),(6,5),(2,9),(6,9)):C((h[0]+x,h[1]+y),1.2,RED);C((h[0]+x,h[1]+y),.58,INK)
 Q(h,[(-7,-8),(-3,-12),(5,-10),(9,-5),(9,-1),(11,1),(8,3),(5,6),(0,7),(-5,4),(-8,-1)],SKIN)
 Q(h,[(-7,-7),(-4,-4),(-4,3),(0,6),(-5,4),(-8,-1)],SHADOW,False)
 Q(h,[(-8,-5),(-4,-6),(1,-4),(7,-6),(11,-7),(9,-1),(5,1),(1,-1),(-2,0),(-5,-2)],INK)
 Q(h,[(2,-3),(8,-4),(7,-1),(4,-1)],(252,248,236),False);L((h[0]+6,h[1]-3),(h[0]+6,h[1]-1),(169,55,39),1)
 L((h[0]+5,h[1]+4),(h[0]+8,h[1]+3.5),(105,63,55),.8)
 hair=[(-10,1),(-13,-3),(-12,-7),(-17,-8),(-12,-12),(-18,-15),(-9,-15),(-12,-21),(-5,-19),(-5,-25),(1,-20),(4,-28),(7,-21),(12,-24),(11,-17),(17,-19),(15,-12),(19,-10),(13,-7),(16,-3),(10,-2),(7,-5),(3,-1),(1,-6),(-2,-2),(-4,-7),(-7,-3)]
 Q(h,hair,HAIR_SHADOW)
 Q(h,[(-12,-8),(-9,-13),(-14,-15),(-6,-15),(-9,-20),(-3,-17),(-3,-23),(2,-18),(4,-25),(7,-19),(10,-21),(10,-15),(15,-16),(13,-10),(16,-9),(11,-6),(8,-7),(4,-4),(1,-9),(-2,-5),(-5,-10),(-8,-6)],HAIR,False)
 for a,z in [((-10,-13),(-4,-10)),((-4,-19),(-1,-13)),((4,-23),(5,-13)),((10,-17),(8,-10)),((14,-10),(10,-8))]:L((h[0]+a[0],h[1]+a[1]),(h[0]+z[0],h[1]+z[1]),HAIR_LIGHT,.8)
 return s

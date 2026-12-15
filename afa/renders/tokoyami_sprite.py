"""Original articulated side profile, raven head and flowing cloak."""
import math,pygame
INK=(11,12,18);CLOAK=(20,21,33);DARK=(13,14,24);FOLD=(43,43,65);LIGHT=(61,60,82);BEAK=(235,190,108);BEAKD=(171,113,62);RED=(118,46,35)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA);b=pose.get('body_scale',rig.get('scale',1));cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 hip,sh,h=J['hip'],J['sh'],J['head'];tx,ty=J['tdir'];phase=pose.get('tokoyami_phase',0);w=math.sin(phase)*2.7
 def T(p):return round((cx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def P(pts,c,e=True):
  q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
  if e:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
 def Q(p,pts,c,e=True):P([(p[0]+x,p[1]+y) for x,y in pts],c,e)
 def B(x,y):return hip[0]-ty*x-tx*y,hip[1]+tx*x-ty*y
 def body(pts,c,e=True):P([B(x,y-max(0,y-20)*.34) for x,y in pts],c,e)
 def F(a,z):
  dx,yy=z[0]-a[0],z[1]-a[1];n=max(.01,math.hypot(dx,yy));return lambda t,v:(a[0]+dx*t-yy/n*v,a[1]+yy*t+dx/n*v)
 def patch(a,z,width,col):
  f=F(a,z);P([f(-.1,-width),f(.8,-width),f(1.12,-width*.75),f(1.12,width*.8),f(.3,width),f(-.1,width)],col)
  P([f(0,-width+1),f(.8,-width+1),f(.94,-width*.35),f(.2,-width*.35)],FOLD,False)
 # Full length cloak behind articulated legs.
 body([(-7,-33),(-15,-28),(-18,-11),(-19-w,8),(-25-w,28),(-28-w,39),(-22-w,35),(-18-w,42),(-13-w,37),(-6,40),(0,34),(9,39),(15,32),(11,5),(8,-25),(5,-33)],DARK)
 body([(-13,-27),(-18,-7),(-20-w,15),(-25-w,36),(-20-w,33),(-14-w,17),(-8,-10)],FOLD,False)
 for k in ('b','f'):
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];patch(a,n,5.6,DARK);patch(n,z,4.9,CLOAK)
  Q(z,[(-5,-5),(3,-5),(5,0),(10,2),(11,5),(7,7),(-6,6),(-7,3)],(20,23,28));Q(z,[(-5,2),(4,3),(8,4),(6,5),(-5,5)],(42,44,50),False)
 # front mantle flares in the opposite direction of lean; crouches with the rig
 body([(-12,-29),(-7,-35),(3,-35),(11,-29),(12,-14),(11,2),(17+w,25),(21+w,36),(13+w,33),(10+w,40),(4,36),(-1,42),(-8,37),(-14-w,39),(-11-w,22),(-9,-2),(-12,-18)],CLOAK)
 body([(-9,-28),(-4,-22),(7,-26),(3,-17),(-4,-10),(-9,4),(-7,-8),(-5,-18)],FOLD,False)
 body([(8,-20),(5,-4),(-2,12),(-4,28),(-8,17),(-6,3),(1,-7)],FOLD,False)
 body([(10,-8),(12,10),(19+w,34),(13+w,29),(7,15),(8,5)],FOLD,False)
 body([(-10,5),(-13-w,25),(-12-w,35),(-8,22),(-5,9)],DARK,False)
 body([(-6,-34),(-3,-38),(6,-37),(8,-33),(5,-30),(-1,-30)],RED)
 body([(-5,-35),(4,-34),(6,-33),(3,-32),(-2,-32)],(174,73,49),False)
 if pose.get('shadow_action') or abs(pose.get('lean',0))>15:
  a=sh;e=J['ef'];z=J['hf'];patch(a,e,4.4,CLOAK);patch(e,z,3.7,DARK);Q(z,[(-3,-4),(2,-4),(5,-1),(5,3),(1,5),(-4,3)],(36,37,48))
 # Sharp feathers: large backwards spikes, tall central crest and tapered cheek.
 Q(h,[(-8,6),(-12,0),(-16,-8),(-10,-5),(-19,-20),(-10,-16),(-13,-29),(-4,-22),(-1,-34),(4,-23),(10,-28),(8,-19),(16,-23),(11,-12),(14,-14),(11,-5),(8,1),(5,7),(-1,10)],(19,20,29))
 Q(h,[(-16,-19),(-8,-13),(-10,-24),(-3,-18),(0,-30),(3,-20),(8,-23),(5,-15),(10,-17),(7,-10),(-2,-9),(-8,-5)],(37,38,51),False)
 Q(h,[(-11,-6),(-7,-9),(-5,-3),(-2,1),(-5,5),(-9,2)],(27,29,41),False)
 Q(h,[(-5,7),(-1,10),(5,8),(6,12),(2,15),(-4,13),(-7,10)],RED)
 Q(h,[(-4,10),(1,12),(5,10),(3,13),(-3,12)],(174,73,49),False)
 # white slanted eye and small red iris; beak projects beyond profile
 Q(h,[(0,-8),(9,-11),(7,-5),(4,-2),(1,-3)],INK)
 Q(h,[(1,-7),(8,-9),(6,-5),(4,-3),(2,-4)],(242,240,238),False)
 Q(h,[(5,-6),(7,-7),(6,-4),(5,-4)],(181,58,50),False)
 Q(h,[(3,-1),(8,-3),(15,0),(18,3),(13,6),(7,10),(3,6),(1,3)],BEAK)
 Q(h,[(5,0),(10,-1),(15,2),(10,3),(5,4)],(255,218,143),False)
 Q(h,[(4,5),(10,4),(15,3),(11,6),(7,9)],BEAKD,False)
 return s

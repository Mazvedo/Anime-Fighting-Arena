"""Chad — original articulated game sprite."""
import math,pygame
INK=(18,17,23);SKIN=(185,135,94);SHADE=(126,83,56);LIT=(224,174,122);PANTS=(27,36,45);PD=(17,23,30);PL=(57,66,65);WHITE=(210,222,235);WS=(139,156,166);WL=(240,242,245);RED=(111,43,61);RL=(160,66,86);ARM=(26,32,41);AL=(59,68,75);HAIR=(59,37,34);HD=(25,25,30);HL=(106,65,49)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA);b=pose.get('body_scale',rig.get('scale',1.1));cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 hip,sh,h=J['hip'],J['sh'],J['head'];tx,ty=J['tdir'];phase=pose.get('chad_phase',0)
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
 # legs, tapered dark trousers and pale shoes
 for k in ('b','f'):
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];f=F(a,n);g=F(n,z);col=PANTS if k=='f' else PD
  patch(f,[(-.15,-6),(.10,-8),(.58,-7),(1.12,-5),(1.13,6),(.35,7),(-.15,6)],col)
  patch(f,[(.03,-6),(.35,-6),(.68,-4),(1,-3),(.62,-1),(.20,-3)],PL,False)
  patch(g,[(-.15,-5),(.14,-6),(.57,-5),(1.04,-4),(1.1,4),(.40,5),(-.15,5)],col)
  patch(g,[(0,-4),(.30,-3),(.70,-3),(1,-1),(.65,0),(.23,-1)],PL,False)
  Q(z,[(-5,-4),(2,-4),(5,0),(10,2),(11,5),(7,7),(-6,6),(-7,3)],(220,200,155))
  Q(z,[(-4,1),(3,0),(8,3),(9,5),(-4,5)],(244,230,190),False)
 def arm(k,armor):
  off=-8 if k=='f' else 8;a=(sh[0]+off,sh[1]-1);e=(J['e'+k][0]+off,J['e'+k][1]);z=(J['h'+k][0]+off,J['h'+k][1]);f=F(a,e);g=F(e,z)
  if armor:
   # Forked black shoulder plate, articulated crimson inlay and heavy fist.
   patch(f,[(-1.00,-7),(-1.10,-10),(.17,-10),(.48,-7),(1.1,-6),(1.12,6),(.55,8),(-.88,8),(-.97,4),(-.30,4),(-.25,-2),(-1.04,-2)],ARM)
   patch(f,[(-.94,-7),(.15,-7),(.53,-5),(1.03,-4),(1.03,0),(.56,-1),(.12,-3),(-.96,-3)],RED,False)
   patch(f,[(.12,6),(.60,6),(1.04,3),(.60,2),(.12,3)],AL,False)
   patch(g,[(-.18,-6),(.15,-8),(.68,-7),(1.14,-5),(1.16,5),(.57,7),(-.12,6)],ARM)
   patch(g,[(0,-4),(.28,-6),(.65,-5),(1.09,-3),(1.09,-1),(.62,-3),(.28,-3),(0,-1)],RED,False)
   patch(g,[(.05,-4),(.32,-5),(.70,-4),(1,-2)],RL,False)
   patch(g,[(.13,4),(.45,5),(.83,3),(.65,1)],AL,False)
   Q(z,[(-5,-5),(2,-6),(6,-3),(7,2),(3,6),(-3,5),(-6,1)],ARM)
   Q(z,[(-3,-4),(2,-4),(5,-2),(4,0),(-1,-1)],AL,False);L((z[0]+1,z[1]+1),(z[0]+4,z[1]+3),RED)
  else:
   patch(f,[(-.12,-5),(.18,-6),(.58,-6),(1.1,-4),(1.1,4),(.48,5),(-.1,4)],SKIN)
   patch(f,[(.05,-4),(.4,-5),(.76,-3),(.52,-1),(.2,-1)],LIT,False)
   patch(f,[(.2,3),(.65,3.5),(1,2.5),(.7,0)],SHADE,False)
   patch(g,[(-.15,-4),(.15,-5),(.74,-4),(1.1,-3),(1.1,3),(.45,4),(-.13,3)],SKIN)
   patch(g,[(.03,-3),(.35,-4),(.85,-2),(.72,0),(.26,-1)],LIT,False)
   Q(z,[(-4,-3),(2,-4),(5,-2),(5,2),(2,4),(-3,4),(-5,1)],SKIN)
   L((z[0]+1,z[1]-1),(z[0]+3,z[1]+1),SHADE)
 arm('b',False)
 # sleeveless pale shirt with burgundy vertical stripe, folds and ragged sleeves
 body([(-11,-28),(-6,-32),(-1,-30),(4,-33),(11,-28),(13,-21),(8,-15),(8,-5),(9,1),(-9,2),(-10,-8),(-12,-17)],WHITE)
 body([(-10,-25),(-6,-21),(-7,-15),(-4,-12),(-7,-8),(-8,1),(-9,-8),(-11,-17)],WS,False)
 body([(-4,-30),(0,-25),(4,-30),(7,-27),(4,-22),(1,-20),(-2,-24)],SKIN)
 body([(5,-30),(8,-30),(10,-26),(8,-20),(7,-13),(8,0),(4,1),(3,-8),(4,-19)],RED,False)
 body([(6,-24),(8,-25),(7,-14),(6,-8),(7,0),(5,0)],RL,False)
 body([(-7,-17),(-2,-15),(0,-12),(-4,-12),(-8,-14)],WS,False)
 for aa,bb in [((-7,-8),(1,-6)),((-6,-4),(3,-2)),((-8,-1),(-2,0)),((1,-15),(4,-15))]:L(B(*aa),B(*bb),WS)
 body([(-9,0),(8,-1),(9,3),(3,6),(-6,5),(-10,3)],PD)
 arm('f',True)
 # angular face, narrow visible eye and sweeping dark brown fringe
 Q(h,[(-8,-11),(-4,-15),(5,-14),(9,-9),(9,-4),(11,-1),(8,1),(8,4),(4,9),(-2,8),(-7,3),(-9,-3)],SKIN)
 Q(h,[(-7,-7),(-5,-3),(-4,2),(0,6),(4,8),(-2,8),(-7,3)],SHADE,False)
 Q(h,[(1,-5),(7,-6),(8,-4),(5,-2),(1,-3)],INK,False)
 Q(h,[(2,-4),(6,-5),(7,-4),(5,-3),(2,-3)],WL,False);L((h[0]+6,h[1]-4),(h[0]+6,h[1]-3),INK)
 L((h[0]+1,h[1]-6),(h[0]+7,h[1]-7),HD)
 L((h[0]+3,h[1]+4),(h[0]+7,h[1]+3),INK)
 Q(h,[(-10,2),(-13,-4),(-12,-10),(-14,-12),(-9,-15),(-7,-18),(-2,-17),(1,-19),(5,-17),(9,-16),(12,-12),(10,-9),(9,-6),(7,-9),(5,-7),(3,-12),(1,-4),(-1,-1),(-1,-7),(-5,2),(-5,-2),(-9,5)],HAIR)
 Q(h,[(-12,-7),(-8,-10),(-4,-14),(-5,-8),(-1,-11),(-2,-6),(-5,1),(-5,-3),(-9,4)],HD,False)
 Q(h,[(-10,-12),(-6,-15),(-3,-14),(0,-17),(3,-15),(6,-15),(9,-12),(6,-13),(5,-11),(2,-14),(-1,-10),(-3,-13),(-7,-9)],HL,False)
 Q(h,[(1,-13),(3,-11),(2,-5),(0,-3),(-1,-7)],HD,False)
 return s

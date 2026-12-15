"""Original lateral Qin armor, gold filigree and alternating blindfold."""
import math,pygame
INK=(25,20,38); GOLD=(219,181,100); HI=(255,229,156); GD=(133,100,51); BLACK=(32,27,48); PUR=(66,45,107); SKIN=(224,185,170); SD=(164,113,122); HAIR=(40,25,72); STEEL=(46,32,79); STEEL_HI=(112,78,166); GOLD_SHADE=(155,111,58)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA);b=pose.get('body_scale',rig.get('scale',1));cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 hip,sh,h=J['hip'],J['sh'],J['head'];tx,ty=J['tdir'];sw=math.sin(pose.get('qin_phase',0))*2
 def T(p):return round((cx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def P(pts,c,e=True):
  q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
  if e:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
 def Q(o,pts,c,e=True):P([(o[0]+x,o[1]+y) for x,y in pts],c,e)
 def L(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*b*scale)))
 def E(o,x,y,w,hh,c):
  a=T((o[0]+x,o[1]+y));pygame.draw.ellipse(s,c,(*a,max(1,round(w*b*scale)),max(1,round(hh*b*scale))))
 def B(x,y):return hip[0]-ty*x-tx*y,hip[1]+tx*x-ty*y
 def body(pts,c,e=True):P([B(*p) for p in pts],c,e)
 def F(a,z):
  dx,yy=z[0]-a[0],z[1]-a[1];n=max(.01,math.hypot(dx,yy));return lambda t,w:(a[0]+dx*t-yy/n*w,a[1]+yy*t+dx/n*w)
 def patch(f,pts,c,e=True):P([f(*p) for p in pts],c,e)
 def leg(k):
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];f=F(a,n);g=F(n,z);c=GD if k=='b' else GOLD
  patch(f,[(-.1,-8),(.25,-10),(.85,-6),(1.1,-5),(1.1,6),(.3,8),(-.1,8)],BLACK)
  patch(f,[(-.05,-9),(.3,-10),(.8,-6),(.55,-1),(.1,3)],c);L(f(.05,-8),f(.72,-5),HI)
  patch(g,[(-.12,-6),(.35,-7),(1.04,-5),(1.05,5),(.45,7),(-.1,6)],BLACK);patch(g,[(.07,-6),(.35,-7),(.91,-4),(.6,-1),(.13,1)],PUR,False)
  E(n,-5,-6,10,12,GD);E(n,-3,-4,6,8,GOLD);E(n,-1,-2,3,5,BLACK)
  L(g(.18,-5),g(.8,-4),GOLD);L(g(.25,4),g(.85,3),GD)
  L(g(.78,-5),g(.78,5),GOLD);L(g(.87,-5),g(.87,5),HI)
  Q(z,[(-6,-5),(4,-5),(7,0),(13,4),(11,7),(-6,7),(-8,3)],BLACK);L((z[0]-5,z[1]+5),(z[0]+11,z[1]+5),GOLD,2)
 def arm(k):
  a,e,z=sh,J['e'+k],J['h'+k];f=F(a,e);g=F(e,z);c=GD if k=='b' else GOLD
  patch(f,[(-.08,-6),(.3,-7),(1.05,-5),(1.04,5),(.3,7),(-.1,6)],BLACK)
  patch(f,[(.13,-5),(.75,-4),(.95,0),(.28,1)],PUR,False)
  patch(g,[(-.1,-6),(.24,-8),(.84,-7),(1.08,-5),(1.08,5),(.6,7),(.1,6)],BLACK)
  # Ornate solid vambrace, with a raised central plate and gold edging.
  patch(g,[(.08,-6),(.24,-8),(.83,-7),(1.02,-4),(.94,5),(.25,6),(.05,3)],GD)
  patch(g,[(.19,-5),(.32,-6),(.8,-5),(.91,-2),(.82,3),(.27,4),(.18,1)],STEEL)
  L(g(.15,-6),g(.86,-6),HI);L(g(.22,5),g(.86,4),GOLD)
  for t in (.32,.55,.77):
   L(g(t-.1,-4),g(t+.12,2),c);L(g(t-.1,2),g(t+.12,-4),c)
  for t in (.13,.9):
   L(g(t,-6),g(t,5),GOLD,2);L(g(t+.04,-6),g(t+.04,3),HI)
  Q(z,[(-5,-4),(1,-5),(6,-3),(7,1),(3,5),(-4,4),(-6,0)],SKIN)
  for j in range(3):L((z[0]+j,z[1]-2),(z[0]+j+1,z[1]+2),SD)
 leg('b');arm('b');leg('f')
 # Layered ivory waist cloth over black trousers, diagonal folds and long trailing panel.
 body([(-11,-4),(9,-4),(13,10),(5,16),(-10,12),(-18,18),(-17,5)],GOLD)
 body([(-12,1),(8,-2),(11,3),(-10,10),(-17,13)],(238,215,165));body([(-10,5),(10,1),(12,6),(3,11),(-8,13)],GD)
 body([(-8,8),(1,9),(-2,27),(-10-sw,32),(-15-sw,27)],(181,145,89));L(B(-7,12),B(-11-sw,28),HI)
 body([(-7,12),(-1,11),(-4,25),(-10-sw,29),(-12-sw,26)],(103,72,58))
 L(B(-7,13),B(-10-sw,27),GOLD);L(B(-5,17),B(-9-sw,21),HI);L(B(-9-sw,21),B(-5,22),GOLD)
 body([(3,6),(10,4),(10,14),(6,19),(2,15)],(106,44,69));L(B(3,6),B(6,19),GOLD)
 for k in (8,11,14):L(B(4,k),B(8,k-2),GD)
 L(B(-12,0),B(-4,5),(255,237,190));L(B(-14,6),B(-9,8),HI)
 body([(-10,-29),(-5,-33),(5,-32),(12,-25),(11,-12),(8,-2),(-9,-1),(-12,-13)],BLACK)
 body([(-9,-26),(-5,-28),(0,-21),(-5,-9),(-8,-5),(-11,-14)],PUR,False)
 # Gold-edged lapels, ribbed cuirass and ornamental chest fittings.
 L(B(5,-31),B(-2,-20),GOLD,2);L(B(-2,-20),B(8,-5),GOLD,2)
 L(B(-8,-27),B(-11,-17),STEEL_HI);L(B(-11,-17),B(-7,-8),GD)
 for y in (-17,-12,-7):
  body([(-10,y),(0,y+2),(8,y-1),(8,y+2),(0,y+5),(-9,y+3)],(42,33,61),False)
  L(B(-9,y),B(-3,y+2),GOLD);L(B(-3,y+2),B(1,y+2),GD)
 L(B(-11,-3),B(9,-3),GD,3);L(B(-10,-4),B(9,-4),HI)
 for x,y in ((-5,-22),(5,-17),(3,-9)):
  E(B(x,y),-3,-3,6,6,INK);E(B(x,y),-2,-2,5,5,GOLD);E(B(x,y),-1,-1,2,2,HI)
 L(B(-5,-22),B(5,-17),GOLD);L(B(5,-17),B(3,-9),GOLD)
 E(B(6,-3),-3,-3,7,7,GOLD);E(B(6,-3),-1,-1,3,3,BLACK)
 # Rear pauldron and its raised spike, behind the foreground arm.
 body([(5,-30),(12,-29),(15,-39),(16,-26),(10,-21),(4,-23)],STEEL)
 L(B(12,-29),B(15,-39),STEEL_HI);L(B(9,-25),B(14,-25),GOLD,2)
 arm('f')
 # Near shoulder: wide rounded shell with three distinct swept spikes.
 for root,tip,other in [((-19,-26),(-29,-36),(-14,-30)),((-16,-32),(-23,-49),(-9,-33)),((-8,-33),(-11,-45),(-3,-31))]:
  body([root,tip,other],STEEL)
  L(B(*root),B(*tip),(151,110,208));L(B(*tip),B(*other),(87,56,135))
 body([(-20,-25),(-19,-30),(-15,-34),(-8,-35),(-2,-31),(2,-26),(0,-20),(-8,-16),(-16,-18),(-21,-21)],STEEL)
 body([(-18,-28),(-15,-32),(-9,-33),(-6,-30),(-12,-28),(-17,-25)],STEEL_HI,False)
 L(B(-18,-29),B(-14,-32),(201,165,243))
 # Layered scalloped golden shoulder plates, each with a dark recess and raised rim.
 for i in range(3):
  y=-26+i*4
  body([(-20+i,y),(-16+i,y-2),(-12+i,y-1),(-9+i,y-3),(-5+i,y-1),(-1+i,y-2),(1+i,y+1),(-4+i,y+3),(-9+i,y+1),(-13+i,y+3),(-17+i,y+2),(-20+i,y+4)],GOLD_SHADE)
  L(B(-19+i,y),B(-16+i,y-2),HI);L(B(-16+i,y-2),B(-12+i,y-1),GOLD,2);L(B(-12+i,y-1),B(-9+i,y-3),HI);L(B(-9+i,y-3),B(-5+i,y-1),GOLD,2);L(B(-5+i,y-1),B(-1+i,y-2),HI)
 E(B(-3,-29),-3,-3,7,7,GD);E(B(-3,-29),-2,-2,5,5,GOLD);E(B(-3,-29),-1,-1,2,2,HI)
 # Right-facing head: a single visible eye or the embroidered blindfold.
 Q(h,[(-5,4),(5,5),(6,12),(-5,12)],SKIN)
 Q(h,[(-7,-10),(1,-13),(8,-9),(9,-3),(9,0),(11,3),(8,4),(8,7),(4,11),(-2,11),(-6,6),(-8,0)],SKIN)
 Q(h,[(-7,-8),(-12,-10),(-10,-14),(-4,-14),(-7,-19),(0,-16),(4,-20),(7,-15),(12,-16),(10,-12),(15,-9),(10,-8),(12,-4),(7,-6),(5,-1),(2,-6),(-1,-2),(-4,4),(-8,5),(-10,-2)],HAIR)
 Q(h,[(-9,-13),(-3,-13),(-5,-9),(-1,-11),(-3,-5),(-7,-2)],PUR,False);Q(h,[(0,-16),(5,-16),(10,-12),(6,-12),(2,-7),(3,-12)],(92,60,143),False)
 if pose.get('qin_unmask',0)<.5:
  Q(h,[(-6,-4),(9,-5),(10,0),(9,3),(-6,3)],(225,220,225));L((h[0]-6,h[1]-3),(h[0]+8,h[1]-4),HI)
  for j in (0,3,6):L((h[0]+j,h[1]-4),(h[0]+j-1,h[1]+3),(115,42,82));L((h[0]+j-1,h[1]),(h[0]+j+2,h[1]-2),(115,42,82))
  Q(h,[(-6,0),(-13,7+sw),(-10,12+sw),(-4,3)],(190,186,205))
 else:
  Q(h,[(4,-2),(8,-2),(7,0),(5,0)],(240,225,235),False);L((h[0]+3,h[1]-3),(h[0]+8,h[1]-3),INK);E(h,6,-2,1.4,2,(86,57,122));L((h[0]+7,h[1]+1),(h[0]+6,h[1]+4),(134,39,89))
 L((h[0]+3,h[1]+7),(h[0]+7,h[1]+7),(105,65,79))
 if pose.get('qin_sword',0)>.5:
  a=J['hf'];ang=math.radians(pose.get('qin_angle',-75));dx,dyb=math.cos(ang),math.sin(ang)
  def V(t,w):return(a[0]+dx*t-dyb*w,a[1]+dyb*t+dx*w)
  P([V(5,-3),V(38,-4),V(51,0),V(38,4),V(5,3)],(227,223,240));L(V(6,0),V(48,0),HI,2);L(V(3,-7),V(3,7),GOLD,3);L(V(-7,0),V(4,0),GD,3)
 return s

"""Articulated Roger: red captain coat, open pink shirt, Ace and signature moustache."""
import math,pygame
INK=(34,23,29); RED=(159,30,52); RED_D=(91,20,38); RED_L=(211,55,69); LIN=(56,49,62); GOLD=(237,190,67); GOLD_D=(153,99,32); PINK=(200,91,117); PINK_D=(125,50,81); SKIN=(227,174,121); SD=(163,111,76); SL=(248,200,144); HAIR=(23,19,23); PANTS=(224,153,40); PD=(150,91,24); BOOT=(75,40,30)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA);b=pose.get('body_scale',rig.get('scale',1));cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 hip,sh,h=J['hip'],J['sh'],J['head'];tx,ty=J['tdir'];sw=math.sin(pose.get('roger_phase',0))*2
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
 # Side-on coat: the collar and the cape trail behind the back, never frame the chest symmetrically.
 body([(-8,-32),(-20,-31),(-25,-22),(-26,0),(-32-sw,27),(-36-sw,36),(-23-sw,40),(-9,36),(0,31),(-4,10),(-5,-21)],RED)
 body([(-10,-25),(-18,-17),(-20,8),(-26-sw,31),(-23-sw,36),(-10,34),(-3,29),(-8,5)],LIN)
 body([(-20,-27),(-24,-7),(-27,14),(-36-sw,36),(-29-sw,38),(-24,18),(-19,-12)],RED_D,False)
 L(B(-20,-28),B(-35-sw,36),GOLD,2);L(B(-35-sw,36),B(-23-sw,40),GOLD,2)
 for j in range(5):L(B(-23-j*1.3,-5+j*9),B(-19-j*1.3,-4+j*9),GOLD,1)
 def leg(k):
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];f=F(a,n);g=F(n,z);col=PANTS if k=='f' else PD
  patch(f,[(-.12,-8),( .3,-9),(1.08,-6),(1.08,6),(.4,8),(-.1,7)],col)
  patch(f,[(.06,-7),(.65,-5),(1.,-3),(.45,-1)],GOLD,False)
  patch(g,[(-.12,-6),(.58,-7),(.77,-5),(.78,6),(.25,7),(-.1,6)],col)
  patch(g,[(.5,-6),(.78,-6),(.9,-8),(.98,0),(.87,8),(.64,6)],(218,221,212))
  for off in (-4,0,4):L(g(.66,off),g(.87,off*1.25),(154,155,156))
  Q(z,[(-6,-6),(5,-6),(6,0),(12,3),(13,6),(7,7),(-6,6),(-7,2)],BOOT);Q(z,[(-5,-5),(0,-5),(1,3),(-5,4)],(110,65,42),False)
 def arm(k):
  a,e,z=sh,J['e'+k],J['h'+k];f=F(a,e);g=F(e,z);col=PINK if k=='f' else PINK_D
  patch(f,[(-.08,-7),(.6,-7.5),(1.05,-5.5),(1.05,6),(.4,7),(-.05,6)],col)
  patch(f,[(.12,-6),(.7,-5),(.95,-2),(.46,0)],(230,127,146),False)
  patch(g,[(-.18,-6),(.27,-6),(.38,-4),(.38,4),(.18,6),(-.18,5)],col)
  patch(g,[(.28,-4),(1.,-3.6),(1.02,4),(.3,4.5)],SKIN);L(g(.4,-2),g(.88,-2),SL)
  Q(z,[(-4,-4),(2,-5),(6,-2),(6,3),(2,5),(-4,3),(-5,0)],SKIN)
  L((z[0]+1,z[1]-2),(z[0]+4,z[1]+1),SD)
 leg('b');arm('b');leg('f')
 # Profile torso: back at negative x, chest and abdomen facing right.
 body([(-10,-28),(-5,-32),(4,-31),(11,-25),(13,-17),(10,-10),(8,1),(-8,3),(-10,-10)],SKIN)
 body([(-1,-29),(5,-29),(10,-24),(11,-17),(5,-16),(0,-20)],SL,False)
 body([(4,-16),(11,-17),(9,-10),(4,-9)],SD,False)
 for yy in (-10,-4):L(B(3,yy),B(9,yy+1),SD)
 # One visible open shirt panel over the near flank, narrow far lapel.
 body([(-10,-32),(-5,-34),(1,-29),(-1,-21),(2,-15),(-2,-10),(0,7),(-11,8),(-13,-12)],PINK)
 body([(-10,-29),(-5,-32),(-1,-28),(-6,-22),(-3,-16),(-9,-18)],PINK_D,False)
 body([(7,-29),(10,-27),(13,-23),(12,-15),(10,-19)],PINK_D)
 body([(-11,-3),(10,-2),(11,5),(-10,8)],GOLD_D)
 body([(-11,-3),(10,2),(9,6),(-11,1)],GOLD);body([(-10,4),(9,-2),(11,1),(-8,8)],(245,205,96))
 body([(4,3),(10,4),(13,20),(8,17),(5,9)],GOLD_D)
 for i in range(4):E(B(1+i*2,-25+i*.8),-1,-1,2,2,GOLD)
 # Ace's curved steel blade and basket hilt, attached to hand.
 a=J['hf'];ang=math.radians(pose.get('roger_blade',-95));dx,dyb=math.cos(ang),math.sin(ang);nx,ny=-dyb,dx
 def S(t,w):return a[0]+dx*t+nx*w,a[1]+dyb*t+ny*w
 P([S(4,-2),S(24,-2.7),S(42,-4),S(52,-6),S(48,0),S(26,2.4),S(4,2)],(203,214,224));P([S(5,-1),S(25,-1),S(48,-4),S(42,-1),S(24,1.7),S(5,1.6)],(92,108,128),False)
 L(S(-8,0),S(5,0),GOLD_D,4);L(S(5,-8),S(5,8),GOLD,3);pygame.draw.lines(s,GOLD,False,[T(S(-7,-1)),T(S(-8,5)),T(S(-2,9)),T(S(5,8))],max(1,round(2*scale)))
 arm('f')
 # One near shoulder epaulette, with the high collar visible behind the neck.
 body([(-14,-31),(-10,-36),(-3,-34),(-1,-27),(-8,-26)],RED_D);L(B(-13,-31),B(-9,-35),GOLD,2)
 body([(-12,-28),(-5,-31),(3,-29),(6,-25),(2,-22),(-8,-22),(-13,-25)],GOLD_D)
 body([(-12,-28),(-5,-31),(3,-29),(5,-26),(0,-25),(-9,-25)],GOLD)
 for i in range(5):L(B(-10+i*2.6,-25),B(-9+i*2.6,-19+(i%2)),GOLD,1)
 # Fully lateral head silhouette, one eye, projected nose and moustache.
 Q(h,[(-12,7),(-15,1),(-12,-5),(-15,-10),(-9,-11),(-7,-16),(-2,-14),(2,-18),(5,-15),(10,-16),(8,-11),(13,-10),(10,-6),(12,-3),(8,4),(5,9),(-5,10)],HAIR)
 Q(h,[(-4,-9),(3,-11),(8,-8),(9,-4),(9,-1),(13,3),(10,4),(10,7),(7,11),(1,13),(-4,10),(-6,5),(-7,0)],SKIN)
 Q(h,[(-5,-9),(0,-12),(5,-10),(8,-7),(5,-7),(2,-5),(0,-7),(-3,-2),(-5,5),(-9,7),(-8,-4)],HAIR,False)
 E(h,-5,0,4,6,SD);E(h,-4,1,2,3,SKIN)
 Q(h,[(3,-3),(8,-4),(9,-1),(4,0)],(255,248,229),False)
 L((h[0]+3,h[1]-4),(h[0]+9,h[1]-5),INK)
 E(h,7,-3,1.5,3,INK)
 L((h[0]+10,h[1]+4),(h[0]+12,h[1]+3),SD)
 Q(h,[(-1,4),(4,3),(8,3),(12,4),(16,1),(15,5),(11,7),(6,6),(1,7),(-3,6)],HAIR,False)
 Q(h,[(2,7),(7,8),(10,6),(8,10),(5,11),(2,10)],(250,239,219));L((h[0]+3,h[1]+9),(h[0]+8,h[1]+9),SD)
 for i in (1,3,5):L((h[0]+i,h[1]+11),(h[0]+i,h[1]+12),SD)
 return s

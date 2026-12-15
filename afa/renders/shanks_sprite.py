"""Articulated Shanks: red captain coat, open pink shirt, Gryphon and signature moustache."""
import math,pygame
INK=(28,22,31); RED=(28,27,43); RED_D=(16,15,27); RED_L=(56,50,65); LIN=(56,49,62); GOLD=(214,183,100); GOLD_D=(128,103,56); PINK=(235,232,218); PINK_D=(150,147,154); SKIN=(222,171,128); SD=(151,104,79); SL=(248,200,151); HAIR=(114,33,42); PANTS=(113,94,88); PD=(73,61,64); BOOT=(75,40,30)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA);b=pose.get('body_scale',rig.get('scale',1));cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 hip,sh,h=J['hip'],J['sh'],J['head'];tx,ty=J['tdir'];sw=math.sin(pose.get('shanks_phase',0))*2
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
 L(B(-20,-28),B(-35-sw,36),RED_L,1);L(B(-35-sw,36),B(-23-sw,40),RED_D,1)
 for j in range(3):L(B(-23-j*2,-5+j*13),B(-19-j*2,3+j*13),RED_L,1)
 def leg(k):
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];f=F(a,n);g=F(n,z);col=PANTS if k=='f' else PD
  patch(f,[(-.12,-8),( .3,-9),(1.08,-6),(1.08,6),(.4,8),(-.1,7)],col)
  patch(f,[(.06,-7),(.65,-5),(1.,-3),(.45,-1)],(139,120,107),False)
  patch(g,[(-.12,-6),(.40,-7),(.62,-5),(.64,6),(.25,7),(-.1,6)],col)
  # Floral print on the cropped trousers.
  for f0,t,w0 in [(f,.22,-3),(f,.55,3),(f,.86,-2),(g,.25,0)]:
   center=f0(t,w0)
   for ang in range(0,360,60):
    rad=math.radians(ang);L(center,(center[0]+math.cos(rad)*3,center[1]+math.sin(rad)*3),(179,166,109))
  patch(g,[(.61,-4),(.95,-3),(1.02,3),(.61,4)],SKIN)
  Q(z,[(-4,-4),(3,-4),(6,0),(12,3),(12,5),(-5,5),(-6,2)],SKIN)
  L((z[0]-5,z[1]+5),(z[0]+12,z[1]+5),BOOT,2);L((z[0]+2,z[1]-2),(z[0]+8,z[1]+4),BOOT,2);L((z[0]+7,z[1]+1),(z[0]+3,z[1]+4),BOOT,1)
 def arm(k):
  a,e,z=sh,J['e'+k],J['h'+k];f=F(a,e);g=F(e,z);col=PINK if k=='f' else PINK_D
  patch(f,[(-.08,-7),(.6,-7.5),(1.05,-5.5),(1.05,6),(.4,7),(-.05,6)],col)
  patch(f,[(.12,-6),(.7,-5),(.95,-2),(.46,0)],(251,246,230),False)
  patch(g,[(-.18,-6),(.27,-6),(.38,-4),(.38,4),(.18,6),(-.18,5)],col)
  patch(g,[(.28,-4),(1.,-3.6),(1.02,4),(.3,4.5)],SKIN);L(g(.4,-2),g(.88,-2),SL)
  Q(z,[(-4,-4),(2,-5),(6,-2),(6,3),(2,5),(-4,3),(-5,0)],SKIN)
  L((z[0]+1,z[1]-2),(z[0]+4,z[1]+1),SD)
 leg('b');leg('f') # absent left arm, hidden beneath cloak
 # Profile torso: back at negative x, chest and abdomen facing right.
 body([(-10,-28),(-5,-32),(4,-31),(11,-25),(13,-17),(10,-10),(8,1),(-8,3),(-10,-10)],SKIN)
 body([(-1,-29),(5,-29),(10,-24),(11,-17),(5,-16),(0,-20)],SL,False)
 body([(4,-16),(11,-17),(9,-10),(4,-9)],SD,False)
 for yy in (-10,-4):L(B(3,yy),B(9,yy+1),SD)
 # One visible open shirt panel over the near flank, narrow far lapel.
 body([(-10,-32),(-5,-34),(1,-29),(-1,-21),(2,-15),(-2,-10),(0,7),(-11,8),(-13,-12)],PINK)
 body([(-10,-29),(-5,-32),(-1,-28),(-6,-22),(-3,-16),(-9,-18)],PINK_D,False)
 body([(7,-29),(10,-27),(13,-23),(12,-15),(10,-19)],PINK_D)
 body([(-11,-3),(10,-2),(11,5),(-10,8)],(119,36,50))
 body([(-11,-3),(10,2),(9,6),(-11,1)],(161,45,57));body([(-10,4),(9,-2),(11,1),(-8,8)],(191,57,65))
 body([(4,3),(10,4),(13,20),(8,17),(5,9)],(119,36,50))
 for i in range(4):E(B(0,-15+i*5),-1,-1,2,2,INK)
 # Gryphon's curved steel blade and basket hilt, attached to hand.
 a=J['hf'];ang=math.radians(pose.get('shanks_blade',-95));dx,dyb=math.cos(ang),math.sin(ang);nx,ny=-dyb,dx
 def S(t,w):return a[0]+dx*t+nx*w,a[1]+dyb*t+ny*w
 P([S(4,-2),S(24,-2.7),S(42,-4),S(52,-6),S(48,0),S(26,2.4),S(4,2)],(203,214,224));P([S(5,-1),S(25,-1),S(48,-4),S(42,-1),S(24,1.7),S(5,1.6)],(92,108,128),False)
 L(S(-8,0),S(5,0),GOLD_D,4);L(S(5,-8),S(5,8),GOLD,3);pygame.draw.lines(s,GOLD,False,[T(S(-7,-1)),T(S(-8,5)),T(S(-2,9)),T(S(5,8))],max(1,round(2*scale)))
 arm('f')
 # High black cloak collar, no epaulettes.
 body([(-15,-29),(-13,-39),(-3,-34),(1,-27),(-8,-24)],RED_D);L(B(-13,-38),B(-3,-32),RED_L,1)
 # Fully lateral head silhouette, one eye, projected nose and moustache.
 Q(h,[(-11,8),(-15,2),(-12,-6),(-11,-12),(-5,-15),(2,-16),(9,-13),(12,-9),(11,-2),(6,7),(-5,11)],HAIR)
 Q(h,[(-4,-9),(3,-11),(8,-8),(9,-4),(9,-1),(12,3),(10,4),(10,7),(7,11),(1,13),(-4,10),(-6,5),(-7,0)],SKIN)
 Q(h,[(-10,-10),(-4,-14),(3,-14),(9,-10),(11,-5),(8,-2),(6,-8),(2,-11),(0,-7),(-4,-3),(-7,4),(-11,6)],HAIR,False)
 L((h[0]-8,h[1]-9),(h[0]-3,h[1]-12),(166,55,57));L((h[0]+1,h[1]-13),(h[0]+7,h[1]-9),(181,61,61))
 E(h,-5,0,4,6,SD);E(h,-4,1,2,3,SKIN)
 Q(h,[(3,-3),(8,-4),(9,-1),(4,0)],(255,248,229),False);L((h[0]+3,h[1]-4),(h[0]+9,h[1]-5),INK);E(h,7,-3,1.5,3,INK)
 # Three fine scars near the visible eye; short beard and moustache.
 for i in range(3):L((h[0]+2+i*2,h[1]-6),(h[0]+1+i*2,h[1]+1),(141,62,57))
 L((h[0]+4,h[1]+5),(h[0]+9,h[1]+5),(79,48,44));L((h[0]+4,h[1]+8),(h[0]+8,h[1]+8),INK)
 for i in range(5):L((h[0]-1+i*2,h[1]+10),(h[0]+i*2,h[1]+11),(99,67,54))
 return s

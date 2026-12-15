"""Saber articulated silver armor with layered fabric and metallic shading."""
import math,pygame
INK=(34,23,29); RED=(159,30,52); RED_D=(91,20,38); RED_L=(211,55,69); LIN=(56,49,62); GOLD=(237,190,67); GOLD_D=(153,99,32); PINK=(200,91,117); PINK_D=(125,50,81); SKIN=(242,202,172); SD=(186,135,117); SL=(255,226,199); HAIR=(23,19,23); PANTS=(224,153,40); PD=(150,91,24); BOOT=(75,40,30)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA);b=pose.get('body_scale',rig.get('scale',1));cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 hip,sh,h=J['hip'],J['sh'],J['head'];tx,ty=J['tdir'];sw=math.sin(pose.get('saber_phase',0))*2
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

 navy=(22,31,69); blue=(39,65,132); bright=(79,113,181); silver=(181,190,209); white=(248,246,248); shadow=(83,94,123); gold=(238,199,104)
 def limb(a,z,w,c):
  f=F(a,z);patch(f,[(0,-w),(1,-w),(1,w),(0,w)],c);return f
 def leg(k):
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];limb(a,n,5,navy);f=limb(n,z,5,shadow);patch(f,[(0,-4),(1,-4),(1,0),(0,1)],silver,False);Q(z,[(-5,-5),(4,-5),(12,4),(10,7),(-6,7)],navy);L((z[0]-3,z[1]),(z[0]+7,z[1]+4),silver)
 def arm(k):
  a,e,z=sh,J['e'+k],J['h'+k];limb(a,e,5,blue);f=limb(e,z,5,shadow);patch(f,[(0,-5),(1,-4),(1,1),(0,2)],silver,False);L(f(.1,-3),f(.9,-3),white);L(f(.45,-5),f(.45,4),shadow);Q(z,[(-4,-4),(4,-3),(5,3),(-3,4)],silver)
 leg('b');arm('b');leg('f')
 body([(-10,-3),(10,-3),(20+sw,39),(8,44),(0,40),(-12,45),(-25-sw,38)],navy)
 body([(-8,0),(7,0),(14,37),(5,42),(-3,38),(-13,43),(-21,36)],blue)
 body([(-5,1),(-1,3),(-7,38),(-14,40)],bright,False)
 body([(0,1),(5,3),(8,42),(0,40),(-5,42)],white)
 for x in (-1,1):
  body([(x*5,1),(x*10,0),(x*17,24),(x*9,28),(x*5,17)],shadow)
  body([(x*6,2),(x*10,1),(x*15,23),(x*9,25),(x*6,16)],silver,False)
  L(B(x*7,3),B(x*13,22),white);L(B(x*10,28),B(x*17,38),gold,2)
 body([(-11,-31),(9,-32),(12,-22),(7,-9),(9,0),(-9,0),(-8,-10),(-12,-23)],navy)
 body([(-9,-30),(5,-32),(10,-24),(6,-13),(0,-8),(-7,-13)],shadow)
 body([(-8,-29),(4,-30),(8,-24),(4,-15),(0,-12),(-6,-15)],silver,False)
 body([(-7,-28),(-2,-29),(0,-23),(-5,-17),(-7,-20)],white,False)
 L(B(-7,-24),B(0,-21),white);L(B(0,-21),B(7,-25),white);L(B(0,-21),B(0,-13),shadow)
 body([(-9,-9),(8,-9),(9,-3),(-9,-3)],shadow);L(B(-7,-7),B(7,-7),silver)
 # layered cloth, piping and overlapping waist plates
 for pts,c in [([(-19,34),(-13,14),(-14,35),(-10,40)],(28,44,94)),([(-10,38),(-5,11),(-6,39)],(98,119,181)),([(5,14),(12,36),(8,40)],(28,44,94)),([(-4,30),(0,40),(3,29),(5,40),(0,43),(-5,41)],(187,180,198))]:body(pts,c,False)
 for x in (-1,1):
  L(B(x*9,29),B(x*16,38),gold);L(B(x*16,38),B(x*9,42),gold)
  body([(x*8,4),(x*12,5),(x*15,13),(x*8,15)],silver)
  L(B(x*9,5),B(x*12,6),white)
 body([(-7,-19),(0,-16),(7,-20),(5,-13),(0,-10),(-5,-13)],(133,147,176),False)
 L(B(-6,-18),B(0,-15),white);L(B(0,-15),B(6,-19),white)
 for x in (-6,0,6):E(B(x,-7),-1,-1,2,2,gold)
 arm('f');body([(-12,-31),(-8,-37),(2,-36),(8,-30),(4,-24),(-8,-25)],blue);L(B(-10,-31),B(-7,-35),gold)
 Q(h,[(-10,-10),(4,-12),(9,-7),(9,-2),(12,2),(9,4),(8,9),(2,12),(-6,8)],SKIN)
 Q(h,[(-10,-8),(-6,-5),(-5,5),(2,10),(-1,11),(-6,8)],SD,False)
 Q(h,[(0,-9),(6,-8),(8,-2),(10,2),(7,3),(7,7),(3,8),(1,3)],SL,False)
 L((h[0]+5,h[1]+6),(h[0]+8,h[1]+6),(151,94,91))
 E(h,-17,-17,13,14,(156,112,56));E(h,-16,-16,11,11,(226,191,112));Q(h,[(-13,-9),(-18,-5),(-14,1),(-8,-6)],blue)
 Q(h,[(-11,5),(-14,-7),(-12,-17),(-5,-23),(5,-23),(12,-16),(13,-6),(9,-1),(6,-10),(3,-3),(0,-12),(-3,-3),(-6,-10),(-9,5)],(160,115,65))
 Q(h,[(-12,-7),(-10,-17),(-4,-21),(5,-21),(10,-15),(11,-7),(7,-13),(5,-5),(1,-16),(-2,-6),(-5,-15),(-9,1)],(237,201,133),False)
 for pts,c in [([(-11,-15),(-5,-21),(-8,-12),(-10,-4)],(255,226,165)),([(-5,-20),(-1,-21),(-4,-10),(-6,-5)],(249,219,154)),([(0,-21),(4,-20),(1,-13),(-2,-6)],(255,231,177)),([(5,-20),(9,-16),(7,-10),(5,-5)],(209,164,94)),([(-15,-15),(-12,-16),(-10,-12),(-14,-10)],(250,218,153))]:Q(h,pts,c,False)
 L((h[0]-3,h[1]-21),(h[0]+2,h[1]-26),(231,199,121),2)
 Q(h,[(3,-3),(9,-4),(8,0),(4,0)],white,False);E(h,7,-3,2,3,(45,130,96));L((h[0]+3,h[1]-4),(h[0]+9,h[1]-5),INK)
 E(h,7,-3,1,2,(23,79,64));E(h,7,-3,1,1,white)
 z=J['hf'];a=math.radians(pose.get('saber_blade',-55));bx,by=math.cos(a),math.sin(a);f=lambda t,w:(z[0]+bx*t-by*w,z[1]+by*t+bx*w)
 patch(f,[(-8,-2),(5,-2),(5,2),(-8,2)],blue);patch(f,[(3,-7),(7,-7),(8,7),(3,7)],gold);patch(f,[(7,-4),(49,-3),(57,0),(49,3),(7,4)],silver);patch(f,[(8,-3),(49,-2),(57,0),(8,0)],white,False);L(f(9,0),f(49,0),gold)
 # Fitas de cetim e reflexos na armadura.
 Q(h,[(-14,-9),(-22-sw,-8),(-26-sw,-3),(-20-sw,-5),(-18-sw,-2)],blue)
 Q(h,[(-14,-8),(-18,-1),(-19+sw,7),(-15+sw,4),(-13+sw,8)],blue)
 L((h[0]-15,h[1]-7),(h[0]-21-sw,h[1]-6),(120,177,255))
 E(h,-17,-10,4,4,gold)
 L(B(-5,-11),B(-2,-10),white);L(B(2,-10),B(5,-11),white)
 Q(h,[(-8,-17),(-4,-19),(0,-18),(-5,-16)],(255,242,187),False)
 return s

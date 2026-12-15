"""Articulated pixel sprite: silver pauldrons, navy suit, segmented gauntlets and animated flame crest."""
import math,pygame
INK=(16,15,26);NAVY=(25,30,53);DARK=(16,20,39);HIL=(43,54,87);RED=(172,47,28);ORANGE=(251,90,11);GOLD=(255,180,31);YELLOW=(255,222,79);HOT=(255,247,171);SKIN=(236,178,131);SHADE=(181,111,78);STEEL=(190,194,198);SILVER=(229,232,231);GREY=(116,125,140)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA);b=pose.get('body_scale',rig.get('scale',1.19));cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 hip,sh,h=J['hip'],J['sh'],J['head'];tx,ty=J['tdir'];phase=pose.get('endeavor_phase',0);heat=pose.get('endeavor_heat',0)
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
 def flame(x,y,w,ht,seed):
  v=math.sin(phase+seed)*2.0;ht*=1+heat*.25
  for col,m,l in ((RED,1,1),(ORANGE,.84,.94),(GOLD,.61,.77),(YELLOW,.39,.58),(HOT,.20,.36)):
   ww=w*m;hh=ht*l;Q((x,y),[(-ww,1),(-ww*1.1,-hh*.28),(-ww*.65+v*.3,-hh*.63),(-ww*.6+v,-hh*.96),(-ww*.11+v,-hh*.75),(ww*.25+v,-hh),(ww*.55,-hh*.54),(ww*.95,-hh*.66),(ww*.8,-hh*.27),(ww,1)],col,False)
 def leg(k):
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];f=F(a,n);g=F(n,z);col=NAVY if k=='f' else DARK
  patch(f,[(-.16,-7),(.15,-8.4),(.66,-6.8),(1.12,-5.5),(1.10,5.8),(.38,7.5),(-.11,6.4)],col)
  patch(f,[(.04,-6),(.31,-7),(.8,-4),(.52,-1),(.18,1)],HIL,False)
  L(f(.1,-7),f(.95,-5.4),RED,1.4)
  patch(g,[(-.13,-5.3),(.26,-6.2),(1.12,-5.8),(1.1,5.8),(.26,6),(-.12,5.1)],col)
  L(g(.0,-4.9),g(.46,-5.5),RED,1.4)
  patch(g,[(.34,-6.6),(.43,-7.1),(1.14,-6.4),(1.13,6.4),(.39,6.8),(.27,4.5)],RED)
  patch(g,[(.43,-5.7),(.50,-6),(1.04,-5.4),(1.05,5.4),(.46,5.6)],ORANGE,False)
  patch(g,[(.52,-4.8),(.7,-5),(1.01,-2.7),(.85,1),(.52,2)],GOLD,False)
  Q(z,[(-7,-5),(5,-5),(8,-1),(13,2),(13,5),(8,7),(-7,7),(-8,4)],RED)
  Q(z,[(-6,-4),(4,-4),(7,0),(11,2),(11,4),(6,5),(-6,4)],ORANGE,False);Q(z,[(-4,-4),(1,-3),(5,2),(9,3),(5,4),(-4,2)],GOLD,False);L((z[0]-6,z[1]+6),(z[0]+11,z[1]+6),SILVER,1)
 def arm(k):
  off=-4 if k=='f' else 5;a=(sh[0]+off,sh[1]-2);e=(J['e'+k][0]+off,J['e'+k][1]);z=(J['h'+k][0]+off,J['h'+k][1]);f=F(a,e);g=F(e,z)
  patch(f,[(-.18,-6.3),(.15,-7.4),(.76,-6.3),(1.08,-5.2),(1.1,5.7),(.28,7),(-.12,5.8)],NAVY if k=='f' else DARK)
  patch(f,[(.12,-5.5),(.45,-6),(.82,-3),(.47,-.4)],HIL,False)
  patch(g,[(-.13,-5.9),(.15,-7),(1.06,-6.2),(1.11,6),(.20,7),(-.12,5.6)],GREY)
  patch(g,[(.0,-5.5),(.15,-6.0),(1.01,-5.1),(1.01,2.6),(.12,3.5)],SILVER,False)
  for i in (.2,.48,.78):L(g(i,-6),g(i,5.6),GREY,1)
  L(g(.08,0),g(.98,0),STEEL,.8)
  Q(z,[(-5,-4),(3,-5),(7,-2),(7,4),(3,6),(-4,5),(-6,2)],STEEL);Q(z,[(-4,-3),(3,-4),(6,-1),(5,1),(-3,1)],SILVER,False);L((z[0]+2,z[1]-3),(z[0]+2,z[1]+4),GREY,.8)
 def pauldron(k):
  off=-5 if k=='f' else 6;a=(sh[0]+off,sh[1]-3)
  Q(a,[(-12,4),(-12,-4),(-8,-11),(-3,-15),(4,-14),(9,-9),(13,-3),(13,4),(9,8),(1,6),(-5,6)],GREY)
  Q(a,[(-11,2),(-9,-5),(-5,-11),(0,-13),(5,-12),(10,-6),(11,1),(7,4),(1,3),(-6,4)],SILVER,False)
  Q(a,[(-10,3),(-6,-3),(0,-6),(7,-4),(11,1),(9,5),(5,2),(0,1),(-5,4),(-8,7)],RED)
  Q(a,[(-9,3),(-5,-2),(0,-4),(6,-3),(9,1),(7,3),(4,0),(0,-1),(-5,3),(-7,5)],ORANGE,False)
  L((a[0]-7,a[1]-6),(a[0]-1,a[1]-12),(255,255,252),1)
 leg('b');arm('b');pauldron('b');leg('f')
 body([(-12,-27),(-7,-33),(7,-33),(13,-26),(11,-13),(8,0),(6,6),(-7,6),(-10,0),(-13,-14)],NAVY)
 body([(-10,-25),(-5,-29),(2,-26),(9,-29),(11,-23),(6,-17),(0,-18),(-6,-16)],HIL,False)
 body([(-12,-28),(-7,-31),(-2,-27),(3,-25),(9,-31),(12,-28),(10,-22),(6,-20),(3,-23),(-2,-23),(-6,-26),(-10,-22)],RED)
 body([(-10,-28),(-7,-29),(-2,-25),(3,-24),(9,-29),(10,-27),(7,-23),(3,-24),(-2,-24),(-7,-27)],ORANGE,False)
 body([(-7,-14),(-1,-12),(7,-15),(6,-10),(0,-8),(-6,-10)],DARK,False);body([(-6,-6),(0,-4),(6,-7),(5,-2),(0,0),(-5,-2)],HIL,False)
 # Flame orange side panels at the waist and thighs.
 body([(-10,-1),(-6,0),(-5,11),(-10,19),(-15,20),(-14,9)],RED);body([(-10,2),(-8,2),(-7,11),(-12,17),(-13,17),(-12,9)],ORANGE,False);body([(-10,4),(-9,5),(-9,10),(-12,14)],GOLD,False)
 body([(6,0),(10,-1),(13,7),(15,18),(11,20),(5,12),(4,4)],RED);body([(7,2),(10,2),(12,9),(13,17),(10,16),(7,10)],ORANGE,False)
 body([(-10,-2),(9,-2),(11,3),(-9,4)],RED);body([(-3,-2),(5,-2),(6,4),(-3,5),(-5,2)],(214,180,80));L(B(1,-1),B(1,4),DARK,1.5);L(B(-3,1),B(5,1),DARK,1.3)
 pauldron('f');arm('f')
 # Flame crest behind the head and a separate beard/mask in front.
 flame(h[0]-7,h[1]-3,7,19,1.8);flame(h[0]-2,h[1]-8,6,25,3.4);flame(h[0]+4,h[1]-7,6,20,5.1)
 Q(h,[(-7,-8),(-3,-12),(4,-12),(8,-8),(9,-3),(11,0),(8,2),(8,5),(4,9),(-2,9),(-7,4),(-8,-3)],SKIN)
 Q(h,[(-7,-3),(-4,-2),(-2,4),(1,7),(-2,9),(-7,4)],SHADE,False)
 Q(h,[(-8,-7),(-9,-14),(-5,-12),(-5,-19),(-1,-14),(1,-20),(4,-14),(7,-17),(8,-9),(5,-7),(1,-9),(-2,-6)],(103,27,25));Q(h,[(-6,-11),(-4,-15),(-1,-11),(1,-16),(3,-11),(6,-13),(6,-9),(2,-10),(-1,-8)],(151,45,28),False)
 # Face remains readable, orange eyebrows and a distinct turquoise eye.
 Q(h,[(-6,-4),(-3,-8),(1,-6),(4,-7),(9,-5),(8,-2),(3,-3),(0,-1),(-4,-2)],ORANGE,False)
 Q(h,[(2,-4),(7,-5),(8,-3),(4,-2)],(248,247,224),False);L((h[0]+6,h[1]-4),(h[0]+6,h[1]-2),(36,130,145),1);L((h[0]+2,h[1]-5),(h[0]+8,h[1]-6),RED,1)
 L((h[0]+3,h[1]+4),(h[0]+8,h[1]+3),(94,48,37),1)
 Q(h,[(-8,-1),(-10,2),(-8,5),(-10,10),(-5,13),(-2,10),(2,13),(5,9),(9,7),(8,5),(3,7),(-1,6),(-4,3)],RED,False)
 Q(h,[(-8,0),(-6,3),(-8,8),(-5,11),(-3,8),(1,11),(5,8),(7,6),(3,8),(-1,7),(-4,4)],ORANGE,False)
 Q(h,[(-7,3),(-5,5),(-5,8),(-3,7),(0,10),(3,8),(0,8),(-3,5)],YELLOW,False)
 return s

"""Jogo: sprite procedural articulado, olho único, cratera e capa manchada."""
import math,pygame
INK=(24,23,29);BLACK=(35,36,48);CLOTH=(49,51,65);FOLD=(73,75,88);SKIN=(206,221,224);SHADE=(147,166,177);WHITE=(248,246,225);FUR=(209,207,190);MOSS=(201,202,100);LIME=(229,228,133);OLIVE=(150,153,68);BROWN=(77,52,39);WOOD=(160,114,78)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA);b=pose.get('body_scale',rig.get('scale',1));cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 hip,sh,h=J['hip'],J['sh'],J['head'];tx,ty=J['tdir'];phase=pose.get('jogo_phase',0);sway=math.sin(phase)*1.4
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
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];f=F(a,n);g=F(n,z)
  patch(f,[(-.2,-8),(.16,-11),(.78,-11),(1.12,-7),(1.15,8),(.74,11),(.1,10),(-.16,7)],CLOTH if k=='f' else BLACK)
  patch(f,[(.05,-8),(.48,-10),(.9,-5),(.66,1),(.28,-2)],FOLD,False)
  patch(g,[(-.23,-8),(.19,-9),(.53,-6),(.64,-4),(.62,5),(.24,8),(-.13,8)],CLOTH)
  patch(g,[(.39,-4.8),(1.13,-4.1),(1.13,4.4),(.42,5)],BROWN)
  patch(g,[(.49,-4),(1.0,-3),(.77,0),(.51,1)],(112,77,52),False)
  Q(z,[(-5,-5),(4,-5),(7,0),(12,3),(12,6),(5,7),(-6,6),(-7,3)],BROWN);Q(z,[(-5,5),(11,5),(10,7),(-6,7)],(153,59,43),False)
 def arm(k):
  a=sh;e=J['e'+k];z=J['h'+k];f=F(a,e);g=F(e,z)
  patch(f,[(-.1,-4.9),(.35,-5.6),(1.12,-4.5),(1.1,4.5),(.25,5.8)],BLACK)
  patch(g,[(-.16,-4.3),(.1,-4.8),(1.06,-3.2),(1.08,3.4),(.24,4.5)],SKIN if k=='f' else SHADE)
  patch(g,[(.05,-3.7),(.88,-2.5),(.8,0),(.18,1.8)],WHITE,False)
  Q(z,[(-4,-4),(2,-4),(5,-2),(6,1),(4,4),(-1,5),(-5,2)],SKIN);L((z[0]+2,z[1]-2),(z[0]+4,z[1]+1),SHADE)
 leg('b');arm('b');leg('f')
 body([(-12,-27),(-5,-31),(7,-31),(13,-24),(11,-5),(9,5),(-10,7),(-13,-3)],BLACK)
 body([(-10,-13),(0,-9),(11,-14),(9,-8),(1,-4),(-9,-7)],FOLD,False);body([(-9,-3),(0,1),(9,-3),(6,3),(-1,5)],CLOTH,False)
 # A draped yellow-green cloak; irregular spots and separated front panels.
 body([(-10,-31),(-18,-25),(-21,-14),(-23-sway,-5),(-14,-1),(-3,-2),(1,-17),(4,-30)],MOSS)
 body([(1,-30),(10,-31),(17,-24),(22+sway,-8),(15,-3),(4,0),(0,-17)],LIME)
 body([(-18,-24),(-15,-12),(-10,-4),(-15,-3),(-20,-7)],OLIVE,False)
 body([(7,-25),(5,-10),(8,-2),(12,-4),(11,-15)],OLIVE,False)
 for xx,yy,ww,hh in [(-15,-21,3,4),(-9,-12,4,3),(-18,-8,2.5,3),(-6,-4,2,3),(8,-23,3,4),(15,-15,4,3),(11,-7,3,4),(20,-9,2,2),(-5,-24,2,2),(4,-15,2,2)]:
  body([(xx-ww,yy),(xx-ww*.6,yy-hh),(xx+ww*.3,yy-hh*.8),(xx+ww,yy-1),(xx+ww*.6,yy+hh),(xx-ww*.45,yy+hh*.8)],BLACK,False)
 arm('f')
 # Huge pale fluffy collar behind the head, layered ragged wool locks.
 Q(h,[(-8,-17),(-14,-12),(-17,-3),(-17,7),(-12,15),(-4,19),(3,17),(11,14),(15,7),(16,-3),(12,-13),(6,-18)],FUR)
 Q(h,[(-10,-14),(-13,-7),(-14,2),(-11,10),(-4,15),(0,16),(-3,19),(-10,17),(-15,12),(-17,5),(-16,-6)],WHITE,False)
 Q(h,[(4,-17),(11,-12),(14,-3),(13,6),(8,12),(1,17),(5,18),(12,14),(16,7),(16,-4),(12,-13)],WHITE,False)
 for x,y in [(-13,-6),(-14,2),(-11,9),(-7,13),(11,-7),(13,0),(10,8),(6,13)]:L((h[0]+x,h[1]+y),(h[0]+x-2,h[1]+y+4),(174,174,163))
 # Profile turned three-quarters: cyclopean face and volcanic cap.
 Q(h,[(-9,-11),(-5,-15),(7,-14),(12,-7),(12,2),(10,9),(5,13),(-2,12),(-8,6),(-10,-2)],SKIN)
 Q(h,[(-9,-5),(-6,0),(-5,7),(1,12),(-3,11),(-9,6)],SHADE,False)
 Q(h,[(-10,-5),(-13,-6),(-14,-1),(-11,3),(-8,2)],WOOD);Q(h,[(10,-8),(14,-6),(14,1),(11,3),(9,-1)],BROWN)
 Q(h,[(-11,-10),(-10,-15),(-6,-20),(-6,-25),(5,-26),(10,-21),(11,-16),(14,-10),(11,-7),(9,-9),(7,-6),(5,-9),(3,-6),(0,-8),(-3,-6),(-5,-9),(-8,-7)],BROWN)
 Q(h,[(-7,-20),(-6,-26),(7,-26),(10,-21),(8,-17),(6,-18),(4,-22),(1,-22),(0,-15),(-2,-15),(-3,-22),(-5,-22),(-6,-16)],WOOD,False)
 E(h,-7,-28,15,6,WOOD);E(h,-5,-27,11,3,(60,39,29));L((h[0]-6,h[1]-25),(h[0]+6,h[1]-26),(196,148,101))
 Q(h,[(-4,-3),(0,-7),(5,-8),(10,-5),(11,-2),(7,2),(1,3),(-3,0)],INK)
 Q(h,[(-3,-3),(1,-6),(5,-7),(9,-4),(10,-2),(6,1),(1,2),(-2,0)],(250,250,243),False)
 E(h,4,-5,4,5,(151,48,55));E(h,5,-4,2,3,(43,24,29));E(h,5,-5,1,1,(255,235,227))
 Q(h,[(-3,5),(2,7),(6,6),(11,3),(9,9),(6,11),(1,10)],INK)
 Q(h,[(0,6),(5,7),(9,5),(7,8),(3,8)],WHITE,False);Q(h,[(2,9),(6,9),(7,8),(5,10)],(123,78,137),False)
 L((h[0]-3,h[1]+3),(h[0]+1,h[1]+4),SHADE)
 return s

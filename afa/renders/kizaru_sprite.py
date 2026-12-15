"""Kizaru: original articulated pinstripe suit and Marine coat."""
import math,pygame
INK=(31,27,29);GOLD=(197,145,28);DARK=(131,89,20);LIGHT=(252,221,103);WHITE=(242,244,238);GRAY=(164,172,181);LINING=(43,48,65);SKIN=(218,172,124);SKIN_D=(156,111,78);TEAL=(27,78,81);HAIR=(29,25,25)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA);b=pose.get('body_scale',rig.get('scale',1));cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 hip,sh,h=J['hip'],J['sh'],J['head'];tx,ty=J['tdir'];phase=pose.get('kizaru_phase',0);sway=math.sin(phase)*1.4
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
 pocket=max(0.,min(1.,float(pose.get('kizaru_pockets',0.))))
 def blend(a,z,t):return tuple(x+(y-x)*t for x,y in zip(a,z))
 def F(a,z):
  dx,yy=z[0]-a[0],z[1]-a[1];n=max(.01,math.hypot(dx,yy));return lambda t,w:(a[0]+dx*t-yy/n*w,a[1]+yy*t+dx/n*w)
 def patch(f,pts,c,e=True):P([f(*p) for p in pts],c,e)
 # Coat hangs behind the torso and follows the lean, with moving split tails.
 body([(-14,-29),(-18,-13),(-21,17),(-23-sway*2,43),(-11-sway,44),(0,33),(12,45),(22-sway,43),(17,11),(15,-28)],LINING)
 body([(-15,-26),(-20,-12),(-22,15),(-25-sway*2,43),(-16-sway,44),(-12,14),(-10,-18)],WHITE)
 body([(13,-27),(19,-13),(20,15),(23-sway,44),(15-sway,44),(11,14),(9,-20)],GRAY)
 body([(16,-15),(18,7),(20,40),(17,42),(13,11)],WHITE,False)
 def stripe(f,t0,t1,width,col=GOLD):
  patch(f,[(t0,-width),(t1,-width*.88),(t1,width*.88),(t0,width)],col)
  for off in (-width*.58,0,width*.58):L(f(t0+.02,off),f(t1-.015,off*.88),LIGHT)
 def leg(k):
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];f=F(a,n);g=F(n,z)
  stripe(f,-.08,1.08,5.8,GOLD if k=='f' else DARK);stripe(g,-.08,1.1,5.2,GOLD if k=='f' else DARK)
  patch(g,[(.70,-4.1),(1.03,-4.1),(1.03,4),(.86,2)],DARK,False)
  Q(z,[(-5,-4),(5,-4),(8,0),(12,2),(12,5),(7,7),(-5,6),(-7,3)],WHITE)
  Q(z,[(-5,4),(11,4),(11,6),(-5,7)],GRAY,False);L((z[0]+1,z[1]-2),(z[0]+6,z[1]+1),(141,136,69))
 def arm(k):
  a,e,z=sh,J['e'+k],J['h'+k]
  side=1 if k=='f' else -1
  # Rest pose: sleeves bend outward, wrists tuck into slanted trouser pockets.
  if pocket:
   a=blend(a,B(side*10,-25),pocket);e=blend(e,B(side*17,-8),pocket);z=blend(z,B(side*9,4),pocket)
  f=F(a,e);g=F(e,z)
  stripe(f,-.02,1.06,4.8,GOLD if k=='f' else DARK);stripe(g,-.08,1.05,4.0,GOLD if k=='f' else DARK)
  patch(g,[(.88,-4.2),(1.08,-3.9),(1.08,4),(.88,4.1)],TEAL)
  if pocket>.76:
   # Only the thumb is visible above the pocket opening. The trousers
   # occlude the rest of the hand, rather than drawing an exposed fist.
   body([(side*5,5),(side*10,0),(side*12,6),(side*9,12),(side*5,10)],GOLD if k=='f' else DARK,False)
   L(B(side*6,5),B(side*11,0),INK);L(B(side*7,7),B(side*11,3),LIGHT)
   body([(side*7,1),(side*9,-1),(side*11,0),(side*9,3)],SKIN,False)
  else:
   Q(z,[(-3,-4),(2,-4),(5,-2),(5,2),(2,4),(-3,4),(-5,1)],SKIN)
   L((z[0]+1,z[1]-2),(z[0]+3,z[1]+1),SKIN_D)
 leg('b');arm('b');leg('f')
 body([(-11,-27),(-5,-31),(7,-31),(13,-25),(11,-8),(13,2),(5,6),(-10,4),(-12,-8)],GOLD)
 for xx in (-8,-3,3,8):L(B(xx,-25),B(xx,3),LIGHT,1.5)
 body([(-6,-31),(6,-31),(7,-20),(0,-12),(-7,-23)],TEAL)
 body([(-1,-28),(3,-28),(4,-25),(1,-23),(3,-14),(0,-10),(-3,-15),(-1,-23),(-3,-25)],(160,105,170))
 body([(-11,-26),(-7,-29),(-4,-20),(5,-13),(-8,-8),(-4,-18)],(228,181,47))
 body([(7,-29),(13,-25),(7,-18),(0,-11),(-4,-13),(5,-23)],(240,193,59))
 for yy in (-12,-3):
  for xx in (-4,6):E(B(xx,yy),-1,-1,2.5,2.5,INK)
 arm('f')
 # Marine coat lapels and fringed shoulder epaulettes, over the sleeves.
 for side in (-1,1):
  body([(side*7,-32),(side*13,-31),(side*19,-22),(side*16,-14),(side*12,-20),(side*9,-8),(side*8,-21)],WHITE)
  body([(side*12,-29),(side*15,-28),(side*16,-23),(side*12,-20),(side*9,-28)],GRAY,False)
  body([(side*12,-27),(side*18,-24),(side*19,-20),(side*17,-15),(side*10,-17),(side*9,-23)],DARK)
  body([(side*10,-26),(side*16,-26),(side*19,-23),(side*16,-20),(side*10,-21)],LIGHT)
  for i in range(4):L(B(side*(10+i*2),-21),B(side*(10+i*2),-16),LIGHT)
 # Face angled to the right, short dark hair, tinted spectacles and beard lines.
 Q(h,[(-6,-10),(-8,-5),(-7,3),(-4,9),(1,12),(7,9),(10,3),(9,-7),(5,-11)],SKIN)
 Q(h,[(-6,-9),(-9,-6),(-8,0),(-5,0),(-5,-6),(0,-8),(6,-7),(9,-4),(9,-9),(5,-13),(-2,-14),(-7,-12)],HAIR)
 Q(h,[(-8,-1),(-10,-2),(-10,2),(-7,4),(-5,3)],SKIN_D)
 Q(h,[(-5,3),(-3,8),(1,10),(6,8),(8,4),(5,10),(0,12),(-4,9)],(166,124,92),False)
 # Fine stubble along the jaw and chin, not a solid heavy beard.
 for xx,yy in [(-5,4),(-4,6),(-3,8),(-1,9),(1,10),(3,9),(5,8),(6,6),(7,4),(0,8)]:
  px,py=T((h[0]+xx,h[1]+yy))
  if 0<=px<s.get_width() and 0<=py<s.get_height():pygame.draw.rect(s,(99,77,65),(px,py,max(1,round(scale)),max(1,round(scale))))
 for x,y in [(-4,-6),(2,-7)]:L((h[0]+x,h[1]+y),(h[0]+x+4,h[1]+y+1),SKIN_D)
 E(h,-4,-4,6,5,INK);E(h,3,-5,6,5,INK);E(h,-3,-3,4,3,(164,111,50));E(h,4,-4,4,3,(183,127,59));L((h[0]+1,h[1]-2),(h[0]+3,h[1]-2),INK);L((h[0]-7,h[1]-3),(h[0]-4,h[1]-2),INK)
 # Short, sparse moustache just above the relaxed mouth.
 L((h[0]+1,h[1]+3),(h[0]+3,h[1]+3),(116,85,67));L((h[0]+5,h[1]+3),(h[0]+7,h[1]+3),(116,85,67))
 L((h[0]+1,h[1]+5),(h[0]+7,h[1]+4),INK);L((h[0]+2,h[1]+7),(h[0]+5,h[1]+7),SKIN_D)
 if pose.get('kizaru_sword'):
  a=J['hf'];z=(a[0]+36,a[1]-31);L(a,z,(255,180,18),6);L(a,z,(255,239,110),4);L(a,z,(255,255,230),1)
 return s

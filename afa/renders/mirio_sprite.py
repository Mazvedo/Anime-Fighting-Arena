"""Lateral articulated Lemillion; white armor, blue trousers, red cape."""
import math,pygame
INK=(25,23,36);W=(239,241,243);WS=(159,182,212);WH=(255,255,250);BLUE=(33,75,158);BS=(22,41,92);BH=(56,105,190);RED=(151,39,42);RS=(77,23,33);RH=(210,71,58);G=(238,192,54);GD=(151,111,28);GREEN=(30,158,117);SK=(239,195,157);SD=(183,132,101);HAIR=(231,193,80)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA);b=pose.get('body_scale',rig.get('scale',1.1));cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 hip,sh,h=J['hip'],J['sh'],J['head'];tx,ty=J['tdir'];phase=pose.get('mirio_phase',0);relaxed=pose.get('ground',True) and abs(pose.get('lean',0))<5 and max(abs(v) for k in ('arm_f','arm_b') for v in pose[k])<25;sway=math.sin(phase)*(1.2 if relaxed else 4)-max(0,pose.get('lean',0))*.55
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
 # long cape with three independently shaded folds
 body([(-8,-30),(-14,-23),(-13,-3),(-20+sway,17),(-25+sway,34),(-23+sway,38),(-15+sway,40),(-8+sway,37),(2+sway,40),(7+sway,38),(5,12),(-1,-19)],RS)
 body([(-11,-24),(-9,-6),(-19+sway,18),(-22+sway,35),(-17+sway,38),(-11+sway,26),(-6,0)],RED,False)
 body([(-7,-23),(-4,-6),(-5+sway,20),(-2+sway,38),(-8+sway,36),(-10+sway,25)],RH,False)
 def leg(k):
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];f=F(a,n);g=F(n,z);col=BLUE if k=='f' else BS
  patch(f,[(-.13,-6.3),(.22,-7),(.62,-6.5),(1.1,-4.6),(1.08,5),(.5,6.8),(-.12,6)],col)
  patch(f,[(.02,-5.3),(.32,-5.9),(.82,-3.8),(.54,.3),(.18,1)],BH,False)
  patch(f,[(.10,5),(.58,5.8),(.94,3.8),(.65,2)],BS,False)
  patch(g,[(-.17,-5.6),(.14,-6),(.53,-5.1),(1.11,-3.8),(1.1,4.2),(.5,5.3),(-.15,5)],WS if k=='b' else W)
  patch(g,[(.02,-4.3),(.27,-4.8),(.67,-3.7),(.8,-.6),(.30,.5)],WH,False)
  patch(g,[(.12,3),(.60,4.5),(1.06,3.8),(1,.6),(.62,1.4)],WS,False)
  patch(g,[(-.11,-5.4),(.07,-5.7),(.07,5),(-.13,4.9)],WH)
  L(g(.18,-3.8),g(.85,-2.8),WS,.8)
  direction=-1 if relaxed and k=='b' else 1
  def foot(pts,col,edge=True):Q(z,[(direction*x,y) for x,y in pts],col,edge)
  foot([(-6,-5),(3,-5),(6,-2),(12,1),(14,4),(10,7),(-6,7),(-7,3)],W)
  foot([(-5,-4),(0,-3),(4,1),(1,4),(-6,3)],WS,False);foot([(-7,5),(13,5),(12,7),(-6,7)],G)
 def arm(k):
  off=(-9 if k=='f' else 8) if relaxed else (-2 if k=='f' else 3);a=(sh[0]+off,sh[1]);e=(J['e'+k][0]+off,J['e'+k][1]);z=(J['h'+k][0]+off,J['h'+k][1]);f=F(a,e);g=F(e,z)
  patch(f,[(-.15,-5.5),(.18,-6.6),(.74,-5.4),(1.07,-4.2),(1.05,4.3),(.32,6),(-.12,5)],W if k=='f' else WS)
  patch(f,[(-.12,-5.6),(.15,-6.6),(.46,-6),(.46,5.7),(.1,6),(-.1,4.9)],G)
  for t in (.18,.36):patch(f,[(t,-6),(t+.065,-6),(t+.065,5.8),(t,5.8)],GREEN,False)
  patch(f,[(.53,-4.5),(.9,-3.8),(.77,1),(.55,2)],WH,False)
  patch(g,[(-.13,-4.1),(.27,-4.6),(.80,-3.8),(1.07,-3.3),(1.06,3.8),(.32,4.4),(-.12,4)],W)
  patch(g,[(.1,-3.1),(.55,-3.5),(.84,-2.2),(.58,1)],WS,False)
  cuff=.32 if relaxed else .67
  patch(g,[(cuff,-4.2),(1.06,-3.8),(1.09,4),(cuff,4.4)],RED)
  patch(g,[(cuff+.03,-3.7),(cuff+.14,-3.7),(cuff+.17,4),(cuff+.05,4)],RH,False)
  if relaxed:
   Q(z,[(-4,-3),(3,-3),(4,1),(3,6),(0,8),(-3,6),(-5,2)],RED);Q(z,[(-3,-2),(-1,-2),(-1,5),(-3,4)],RH,False)
   L((z[0]+1,z[1]+1),(z[0]+1,z[1]+6),RS,.7)
  else:
   Q(z,[(-4,-4),(2,-5),(6,-3),(7,1),(4,5),(-1,6),(-5,3)],RED);Q(z,[(-3,-3),(2,-4),(5,-2),(5,0),(-2,0)],RH,False)
   for i in range(3):L((z[0]+2+i,z[1]-2),(z[0]+3+i,z[1]+1),RS,.6)
 leg('b');arm('b');leg('f')
 body([(-10,-24),(-6,-31),(6,-31),(11,-25),(10,-15),(7,-3),(8,1),(-8,2),(-10,-9)],W)
 body([(-9,-24),(-6,-20),(-6,-11),(-4,-3),(-7,0),(-10,-9)],WS,False)
 body([(6,-25),(10,-23),(9,-15),(6,-7),(6,-1),(3,-2),(5,-13)],WS,False)
 body([(-6,-30),(-2,-27),(4,-27),(8,-30),(10,-26),(8,-23),(-7,-23),(-10,-27)],G)
 # Compact gold lettering: 7 digits, narrow interior highlights at game scale.
 body([(-8,-24),(9.6,-24),(9.6,-17),(-8,-17)],WH)
 for i in range(7):
  xx=-7+i*2.36;yy=-22.8
  if i==0:L(B(xx+.6,yy),B(xx+.6,yy+4),GD,.7)
  else:
   body([(xx,yy),(xx+1.55,yy),(xx+1.55,yy+4),(xx,yy+4)],G,False)
   L(B(xx+.76,yy+1.05),B(xx+.76,yy+2.95),WH,.6)
 for yy in (-15,-11,-7):L(B(-2,yy),B(3,yy+.7),WS,.7)
 body([(-8,-3),(-2,-3),(3,0),(8,-3),(9,1),(3,4),(-3,1),(-8,1)],GREEN)
 body([(-7,-2),(-2,-2),(3,1),(8,-2),(8,-1),(3,2),(-2,0)],(67,211,163),False)
 # cape collar
 body([(-12,-27),(-11,-32),(-6,-35),(-2,-31),(3,-28),(9,-33),(12,-29),(10,-24),(4,-25),(-2,-25)],RED)
 body([(-10,-31),(-6,-33),(-2,-29),(-5,-28)],RH,False)
 arm('f')
 # Compact head proportions; keep the lower jaw aligned with the collar.
 world_T=T
 def T(p):return world_T((h[0]+(p[0]-h[0])*.87,h[1]+1.2+(p[1]-h[1])*.87))
 Q(h,[(-7,-7),(-4,-13),(4,-13),(8,-9),(8,-4),(11,-1),(8,1),(9,4),(6,8),(1,10),(-5,7),(-8,2)],SK)
 Q(h,[(-7,-4),(-4,-2),(-3,4),(2,8),(6,8),(1,10),(-5,7),(-8,2)],SD,False)
 # Mirio's signature solid blue dot, directly on the skin (no sclera or rim).
 ex,ey=T((h[0]+4.6,h[1]-3.4));diam=max(3,round(2.4*b*scale))
 pygame.draw.ellipse(s,(22,77,161),(ex-diam//2,ey-diam//2,diam,diam))
 L((h[0]+1,h[1]-7),(h[0]+7.5,h[1]-5.8),GD,1.0)
 # Closed, neutral mouth; no grin or exposed teeth.
 L((h[0]+3,h[1]+4),(h[0]+7.4,h[1]+3.6),(92,50,42),.95)
 L((h[0]+4,h[1]+5.5),(h[0]+6,h[1]+5.5),SD,.6)
 Q(h,[(-7,-3),(-9,-4),(-10,-1),(-8,2),(-6,0)],SK);L((h[0]-8,h[1]-2),(h[0]-7,h[1]),SD,.7)
 # Swept-back blond crest: distinct locks, dark roots and warm gold facets.
 # The forehead and ear stay in the same place as the serious profile.
 hair=[(-6,-1),(-12,5),(-11,0),(-16,1),(-13,-4),(-18,-6),(-11,-8),(-17,-12),(-11,-12),(-15,-18),(-8,-16),(-11,-24),(-4,-19),(-4,-27), (0,-21),(2,-25),(5,-19),(7,-23),(8,-17),(11,-15),(9,-12),(11,-10),(7,-9),(4,-12),(1,-10),(-2,-12),(-4,-8),(-6,-5)]
 Q(h,hair,(119,80,32))
 Q(h,[(-14,-11),(-9,-12),(-13,-17),(-7,-15),(-9,-22),(-3,-18),(-3,-25),(1,-20),(2,-23),(5,-17),(7,-21),(8,-16),(10,-14),(8,-11),(4,-14),(1,-12),(-2,-14),(-5,-10),(-7,-8)],(216,163,65),False)
 # Individual locks converge toward the hairline instead of a round crown.
 Q(h,[(-13,-11),(-7,-10),(-4,-8),(-8,-5),(-11,-6),(-8,-8)],(169,113,38),False)
 Q(h,[(-12,-17),(-6,-14),(-2,-11),(-5,-10),(-9,-13)],HAIR,False)
 Q(h,[(-9,-22),(-4,-17),(0,-13),(-3,-12),(-6,-16)],(245,207,111),False)
 Q(h,[(-3,-25),(1,-19),(4,-14),(1,-12),(-2,-17)],(255,229,155),False)
 Q(h,[(2,-23),(5,-17),(6,-13),(4,-12),(2,-16)],(243,200,93),False)
 Q(h,[(7,-21),(8,-16),(10,-14),(8,-11),(6,-14)],(255,231,166),False)
 Q(h,[(-16,-6),(-9,-7),(-6,-5),(-10,-1),(-12,3),(-11,-1),(-14,0),(-12,-4)],HAIR,False)
 for a,z in [((-10,-15),(-5,-11)),((-6,-19),(-2,-14)),((-2,-22),(2,-15)),((6,-18),(7,-15))]:
  L((h[0]+a[0],h[1]+a[1]),(h[0]+z[0],h[1]+z[1]),(255,239,183),.66)
 sink=pose.get('sink',0)
 if sink>0:
  # shift below foot line and clip there; no floating sprite underground
  shifted=pygame.Surface(s.get_size(),pygame.SRCALPHA);yy=round(gy*scale);offset=round(105*b*scale*sink);shifted.blit(s,(0,offset));pygame.draw.rect(shifted,(0,0,0,0),(0,yy,s.get_width(),s.get_height()-yy));s=shifted
 return s

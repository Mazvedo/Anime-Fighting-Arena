"""Articulated Zeus: bald profile, angular eyebrows and separate Adamas anatomy."""
import math, pygame
INK=(40,28,32); WHITE=(231,239,239); CLOTH=(167,190,200); DARK=(98,124,141)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA)
 form=pose.get('zeus_form',rig.get('zeus_form',0));ad=form>=.5
 b=1.3 if ad else 1.15;cx,gy=anchor;dy=gy-(extent(J) if pose.get('ground',True) else 36)*b
 def T(p):return round((cx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def P(pts,c,e=True):
  q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
  if e:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
 def L(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*scale)))
 def Q(o,pts,c,e=True):P([(o[0]+x,o[1]+y) for x,y in pts],c,e)
 skin=(151,99,68) if ad else (219,195,167)
 shade=(80,47,37) if ad else (171,145,120)
 hi=(226,180,129) if ad else (248,226,198)
 deep=(47,28,30) if ad else (112,87,76)
 mid=(184,130,89) if ad else (232,210,181)
 def limb(a,z,w1,w2):
  dx,yy=z[0]-a[0],z[1]-a[1];n=max(.01,math.hypot(dx,yy));f=lambda t,w:(a[0]+dx*t-yy/n*w,a[1]+yy*t+dx/n*w)
  P([f(0,-w1*.6),f(.15,-w1*.94),f(.35,-w1),f(.65,-w1*.76),f(1,-w2),f(1,w2),f(.65,w1*.7),f(.37,w1),f(.12,w1*.86)],shade if ad else skin)
  P([f(.06,-w1*.4),f(.25,-w1*.87),f(.48,-w1*.8),f(.68,-w2*.6),f(.48,-w1*.12),f(.22,w1*.10)],hi,False)
  P([f(.12,w1*.55),f(.38,w1*.86),f(.69,w1*.45),f(.52,0),f(.27,w1*.12)],mid,False)
  P([f(.68,-w2*.60),f(.98,-w2*.8),f(.94,-w2*.15),f(.78,0)],hi,False)
  L(f(.24,-w1*.08),f(.66,-w2*.12),deep)
  if not ad:L(f(.30,w1*.61),f(.54,w1*.4),shade)
  if ad:L(f(.60,w1*.30),f(.90,w2*.65),mid)
 hip,sh,h=J['hip'],J['sh'],J['head'];tx,ty=J['tdir'];width=.98 if ad else 1.42;sw=math.sin(pose.get('zeus_phase',0))*1.7
 def B(x,y):return hip[0]-ty*x*width-tx*y,hip[1]+tx*x*width-ty*y
 def BP(pts,c,e=True):P([B(*p) for p in pts],c,e)
 def leg(k):
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];limb(a,n,5.2 if ad else 10,3.8 if ad else 7);limb(n,z,4.3 if ad else 7,2.3 if ad else 4)
  Q(z,[(-3,-4),(3,-3),(4,0),(9 if ad else 11,3),(8 if ad else 10,5),(-4,5),(-5,2)],skin)
  L((z[0]+3,z[1]+3),(z[0]+7,z[1]+4),deep)
 def arm(k):
  a=(sh[0]+(-5 if k=='b' else 0),sh[1]);e,z=J['e'+k],J['h'+k]
  limb(a,e,6.4 if ad else 13,4.7 if ad else 9);limb(e,z,5.1 if ad else 10,3.2 if ad else 6)
  r=.75 if ad else 1.12;Q(z,[(x*r,y*r) for x,y in [(-6,-5),(-1,-7),(4,-6),(8,-3),(8,2),(5,6),(-4,5),(-7,1)]],skin)
  Q(z,[(x*r,y*r) for x,y in [(-4,-4),(0,-5),(5,-4),(6,-2),(0,0),(-4,-1)]],mid,False)
  for i in (0,3,6):L((z[0]+i*r,z[1]-2*r),(z[0]+i*r,z[1]+1*r),deep)
 leg('b');arm('b');leg('f')
 # Normal form: high, rounded trapezius and powerful shoulders. Adamas: compressed dark musculature.
 if not ad:
  BP([(-10,0),(-17,-11),(-21,-23),(-20,-30),(-16,-35),(-9,-38),(1,-37),(11,-34),(17,-29),(19,-22),(15,-13),(8,-5),(7,1)],skin)
  BP([(-19,-29),(-15,-35),(-9,-36),(-5,-31),(-7,-23),(-15,-20),(-20,-24)],hi,False)
  BP([(-3,-32),(6,-34),(13,-30),(16,-24),(11,-20),(2,-21),(-3,-25)],mid,False)
  BP([(-18,-21),(-10,-22),(-5,-17),(-7,-9),(-13,-6),(-17,-12)],shade,False)
  BP([(5,-20),(13,-19),(10,-12),(5,-5),(0,-8)],shade,False)
  for yy in (-18,-12,-6):
   BP([(-5,yy),(-1,yy-2),(4,yy),(5,yy+3),(-1,yy+4),(-5,yy+2)],mid,False);L(B(-5,yy+3),B(4,yy+3),deep)
 else:
  BP([(-6,0),(-9,-7),(-11,-15),(-16,-23),(-17,-29),(-12,-33),(-5,-35),(0,-34),(7,-35),(13,-32),(17,-27),(14,-21),(10,-15),(7,-6),(5,1)],deep)
  BP([(-15,-27),(-12,-32),(-7,-33),(-3,-29),(-4,-24),(-10,-23),(-14,-25)],skin,False)
  BP([(-14,-28),(-8,-31),(-4,-29),(-6,-26),(-12,-25)],hi,False)
  BP([(1,-29),(7,-33),(13,-30),(14,-26),(9,-23),(2,-24)],skin,False)
  BP([(3,-29),(8,-31),(13,-28),(9,-26),(3,-26)],hi,False)
  # Separate abdominal and oblique highlights against the dark silhouette.
  for yy in (-21,-15,-9):
   BP([(-5,yy-1),(-1,yy),(0,yy+4),(-4,yy+3)],hi,False)
   BP([(2,yy),(6,yy-2),(6,yy+2),(2,yy+4)],mid,False)
  BP([(-12,-21),(-8,-17),(-7,-11),(-5,-5),(-9,-8),(-11,-15)],skin,False)
  BP([(12,-21),(8,-17),(7,-10),(4,-3),(9,-7)],skin,False)
  L(B(-10,-22),B(-6,-16),hi);L(B(10,-21),B(8,-16),hi)
  BP([(-4,-5),(-1,-4),(1,0),(-3,-1)],hi,False)
 if not ad:
  BP([(9,-34),(13,-31),(4,-12),(-7,1),(-11,-3),(0,-17)],WHITE)
  BP([(9,-31),(11,-29),(2,-12),(-8,-1),(-5,-6)],CLOTH,False)
  L(B(11,-30),B(-8,-2),DARK)
 # Flowing white waist fabric, wider and more ragged on Adamas.
 length=29 if ad else 23;w=21 if ad else 16
 BP([(-10,-3),(9,-3),(12,5),(w+sw,length-5),(w-2,length-1),(w-6,length-3),(w-8,length+1),(5,length-1),(1,length+2),(-3,length-1),(-7,length+1),(-12,length-2),(-w,length),(-w-sw,length-4),(-12,5)],WHITE)
 BP([(-10,0),(-3,2),(-7,10),(-11,18),(-w+2,length-2),(-w-sw,length-4)],CLOTH,False)
 BP([(-2,1),(3,3),(0,11),(-5,20),(-8,length-1),(-3,length-3),(4,20),(7,13)],CLOTH,False)
 BP([(7,1),(10,3),(14,13),(w+sw,length-5),(w-3,length-3),(10,20),(6,10)],DARK,False)
 BP([(0,2),(4,5),(3,10),(-2,18),(-4,length-3),(1,length-2),(7,16)],WHITE,False)
 L(B(-9,0),B(-3,3),DARK);L(B(-3,3),B(9,0),DARK);L(B(-9,-2),B(9,-2),DARK,2)
 arm('f')
 # Bald domed skull, with only a few short wisps at the crown and temples.
 Q(h,[(-5,3),(5,3),(5,11),(-5,10)],shade)
 Q(h,[(-7,-7),(-5,-11),(-1,-13),(3,-13),(6,-10),(8,-6),(8,-2),(10,1),(7,3),(8,6),(4,10),(-2,9),(-6,5),(-8,0)],skin)
 Q(h,[(-6,-7),(-3,-11),(2,-11),(5,-8),(4,-5),(-2,-6)],hi,False)
 Q(h,[(-7,-2),(-4,-3),(-3,0),(-5,2),(-7,1)],mid,False)
 L((h[0]-3,h[1]-7),(h[0]+3,h[1]-8),shade)
 L((h[0]+1,h[1]-6),(h[0]+5,h[1]-6),deep)
 # A tiny crown tuft and swept side wisps, not a full head of hair.
 Q(h,[(-3,-12),(-4,-14),(-1,-13),(0,-15),(2,-13),(4,-13),(2,-12)],WHITE,False)
 Q(h,[(-7,-5),(-11,-7),(-9,-3),(-13,-2),(-8,0),(-10,4),(-5,2),(-5,-3)],CLOTH)
 L((h[0]-9,h[1]-4),(h[0]-5,h[1]-2),WHITE)
 # Black sclera, small pale pupil, long upward white eyebrow from the temple.
 Q(h,[(-9,-7),(-5,-5),(0,-6),(5,-6),(10,-9),(8,-6),(5,-4),(0,-4),(-4,-5),(-9,-5)],WHITE,False)
 Q(h,[(1,-3),(7,-4),(8,-2),(6,0),(2,0)],(7,5,12),False)
 L((h[0]+5,h[1]-2),(h[0]+5,h[1]-1),(231,225,203))
 # Swept moustache and a narrow divided beard.
 Q(h,[(-3,2),(1,1),(4,3),(7,2),(11,3),(7,5),(3,4),(-2,5),(-6,4)],WHITE)
 Q(h,[(-5,4),(-2,6),(2,6),(4,5),(6,7),(3,9),(4,12),(1,11),(-1,15),(-3,11),(-6,9)],CLOTH)
 Q(h,[(-4,5),(-1,7),(1,7),(-1,11),(-3,9)],WHITE,False)
 L((h[0]+2,h[1]+6),(h[0]+6,h[1]+5),deep)
 return s

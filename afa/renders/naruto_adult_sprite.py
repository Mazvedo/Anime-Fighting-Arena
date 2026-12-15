"""Adult Naruto: original articulated side-view sprite for the Seventh Hokage."""
import math,pygame
INK=(35,23,31)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA);cx,gy=anchor
 b=rig.get('scale',1.06);dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 def T(p):return round((cx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def o(p,x,y):return p[0]+x,p[1]+y
 def P(pts,c,edge=True):
  q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
  if edge:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
 def Q(p,pts,c,edge=True):P([o(p,*q) for q in pts],c,edge)
 def L(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*b*scale)))
 def C(p,r,c,w=0):pygame.draw.circle(s,c,T(p),max(1,round(r*b*scale)),max(1,round(w*b*scale)) if w else 0)
 def limb(a,z,w1,w2,c,sh,hi):
  dx,dy=z[0]-a[0],z[1]-a[1];l=max(.01,math.hypot(dx,dy));nx,ny=-dy/l,dx/l;q=[o(a,nx*w1,ny*w1),o(z,nx*w2,ny*w2),o(z,-nx*w2,-ny*w2),o(a,-nx*w1,-ny*w1)];P(q,c);P([q[0],q[1],z,a],sh,False);L(o(a,-nx*w1*.7,-ny*w1*.7),o(z,-nx*w2*.7,-ny*w2*.7),hi)
 skin=(244,198,157);shadow=(179,111,79);hip=J['hip'];sh=J['sh'];h=J['head'];orange=(213,124,65);light=(247,166,100);pants=(49,48,52);gray=(80,77,81)
 # legs and high sandals
 def leg(key):
  a,kn,z=J['hj'+key],J['k'+key],J['a'+key];limb(a,kn,5.8,4.6,pants,(29,27,32),gray);limb(kn,z,4.6,3.6,pants,(29,27,32),gray)
  Q(z,[(-4,-8),(4,-8),(4,-3),(9,0),(10,3),(-5,3)],(39,37,43));Q(z,[(-3,-7),(2,-7),(2,0),(7,1),(6,2),(-4,2)],gray,False);L(o(z,-4,-5),o(z,4,-5),INK);Q(z,[(6,0),(9,0),(10,2),(6,2)],skin,False)
 def arm(key):
  a=o(sh,4 if key=='f' else -4,0);e,z=J['e'+key],J['h'+key];limb(a,e,5.2,4.4,orange,(140,66,40),light)
  limb(e,z,4.3,3.2,orange,(144,70,42),light)
  dx=z[0]-e[0];dy=z[1]-e[1];d=max(.1,math.hypot(dx,dy))
  for t in (.62,.80,.95):
   p=o(e,dx*t,dy*t);L(o(p,-dy/d*3.3,dx/d*3.3),o(p,dy/d*3.3,-dx/d*3.3),pants,1.5)
  Q(z,[(-3,-3),(2,-4),(4,-2),(4,2),(1,4),(-3,2)],(236,226,215) if key=='f' else skin)
  if key=='f':
   for t in (-1,1):L(o(z,-2,t),o(z,3,t),(143,140,144),.65)
  else:L(o(z,1,-1),o(z,3,1),shadow,.7)
 leg('b');arm('b');leg('f')
 # Orange zip jacket with dark bands and folded collar.
 Q(sh,[(-9,-5),(8,-5),(11,7),(9,26),(-9,26),(-11,7)],orange);Q(sh,[(-9,0),(-5,5),(-6,24),(-9,24)],(148,69,45),False);Q(sh,[(4,2),(8,0),(8,23),(4,21)],light,False)
 for off in (19,23):L(o(sh,-9,off),o(sh,9,off),pants,2.5)
 L(o(sh,3,7),o(sh,3,25),(235,209,179),.8)
 # High zipped collar, with dark interior and layered folded fabric.
 Q(sh,[(-9,-4),(-8,-11),(-3,-12),(-1,-6),(6,-10),(9,-10),(11,-3),(6,0),(-4,1)],orange)
 Q(sh,[(-8,-10),(-4,-10),(-3,-5),(-7,-3)],(142,67,40),False)
 L(o(sh,4,-8),o(sh,4,5),(247,177,123),1.2)
 L(o(sh,3,-4),o(sh,3,25),(229,218,197),.8)
 L(o(sh,3,1),o(sh,4,4),(78,69,59),1.2)
 L(o(sh,-7,12),o(sh,-4,9),(146,77,46),1)
 L(o(sh,8,13),o(sh,6,10),(146,77,46),1)
 arm('f')
 # Face in the same lateral anime style as existing Naruto.
 Q(h,[(-4,5),(4,5),(4,10),(-4,10)],skin);Q(h,[(-8,-8),(-4,-12),(5,-11),(9,-6),(9,0),(10,1),(7,3),(5,8),(-2,9),(-7,5),(-9,-1)],skin);Q(h,[(-8,-6),(-6,-4),(-6,4),(-1,8),(-5,7),(-8,2)],shadow,False)
 # Adult short blond hair, rounded crown and small distinct tufts.
 Q(h,[(-9,2),(-11,-5),(-10,-11),(-8,-15),(-5,-14),(-3,-17),(0,-15),(3,-17),(5,-15),(8,-15),(11,-11),(10,-6),(7,-4),(5,-6),(3,-4),(0,-7),(-3,-4),(-5,-6),(-7,1)],(185,133,42))
 Q(h,[(-9,-5),(-8,-12),(-4,-13),(-3,-15),(0,-13),(3,-15),(5,-13),(8,-13),(10,-10),(8,-6),(5,-8),(2,-6),(-1,-9),(-4,-6),(-6,-7),(-7,-3)],(250,216,77),False)
 for i in range(5):L(o(h,-7+i*3,-12+(i%2)),o(h,-5+i*3,-8),(255,239,149),.8)
 # Narrow blue eye, adult brow and three cheek marks.
 Q(h,[(2,-3),(8,-3.6),(7.5,-1.3),(4,-.8)],(252,249,231),False)
 L(o(h,2,-4),o(h,8,-4.4),INK,.9);L(o(h,6,-2.8),o(h,6,-1.5),(59,122,182),.7);L(o(h,3,6),o(h,7,5),shadow,.8)
 for j in range(3):L(o(h,-3,1+j*2),o(h,.7,1.7+j*2),(126,73,56),.85)
 # One bandaged hand, as on the adult character.
 if pose.get('hand_rasengan',0)>0:
  from renders.naruto_adult_fx import orb
  r=pose['hand_rasengan']*b*scale; x,y=T(o(J['hf'],2,-pose['hand_rasengan']*.78));orb(s,x,y,r,pose.get('adult_phase',0))
  if pose.get('adult_dual',False):
   x,y=T(o(J['hb'],1,-pose['hand_rasengan']*.8));orb(s,x,y,r*.85,pose.get('adult_phase',0)+11)
 return s

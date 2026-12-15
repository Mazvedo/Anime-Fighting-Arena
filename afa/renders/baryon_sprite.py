"""Articulated red chakra cloak, based on the existing Naruto rig."""
import math,pygame
INK=(35,23,31)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA);phase=pose.get('baryon_phase',0);power=pose.get('baryon_power',0);k=pose.get('baryon_kind','');cx,gy=anchor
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
 skin=(244,198,157);shadow=(179,111,79);hip=J['hip'];sh=J['sh'];h=J['head'];red=(239,59,43);darkred=(151,29,32);orange=(205,112,55);light=(255,171,111);pants=(49,48,52);gray=(80,77,81)
 # Broad pointed chakra tails, arranged in an asymmetric fan behind the body.
 # Each ribbon is a sampled curved taper, with a hot edge and an inner facet.
 tips=[(-62,-58),(-43,-76),(-18,-89),(12,-82),(38,-65),(-77,-18),(-68,20),(-39,40),(-5,45)]
 for j,(tx,ty) in enumerate(tips):
  tx+=math.sin(phase*.13+j*.77)*6;ty+=math.cos(phase*.10+j)*5
  if k in ('tails','dashrush','dash','finale','cinema'):tx+=power*(-20 if j%2 else 17);ty+=power*math.sin(phase*.22+j)*13
  root=o(sh,-8,13);a=[];z=[];mid=[]
  for i in range(25):
   u=i/24;v=1-u;xx=root[0]+tx*u+math.sin(math.pi*u)*(-16 if j<5 else -8);yy=root[1]+ty*u+math.sin(math.pi*u)*(15 if j<5 else -9)
   # tangent-normal width, not a rectangular spike
   txd=tx+math.pi*math.cos(math.pi*u)*(-16 if j<5 else -8);tyd=ty+math.pi*math.cos(math.pi*u)*(15 if j<5 else -9);r=max(1,math.hypot(txd,tyd));w=(7+2*(j%3))*math.sin(math.pi*(.16+.84*u))
   a.append((xx-tyd/r*w,yy+txd/r*w));z.append((xx+tyd/r*w,yy-txd/r*w));mid.append((xx,yy))
  P(a+z[::-1],(255,121,103),False);P([(m[0]+(p[0]-m[0])*.80,m[1]+(p[1]-m[1])*.80) for m,p in zip(mid,a)]+[(m[0]+(p[0]-m[0])*.76,m[1]+(p[1]-m[1])*.76) for m,p in zip(mid,z)][::-1],red,False)
  P([(m[0]+(p[0]-m[0])*.53,m[1]+(p[1]-m[1])*.53) for m,p in zip(mid,a)][2:-3]+mid[-4:1:-1],(186,39,39),False)
  L(a[-5],a[-1],(255,238,202),1.5)
 # legs and high sandals
 def leg(key):
  a,kn,z=J['hj'+key],J['k'+key],J['a'+key];limb(a,kn,5.8,4.6,pants,(29,27,32),gray);limb(kn,z,4.6,3.6,pants,(29,27,32),gray)
  Q(z,[(-4,-8),(4,-8),(4,-3),(9,0),(10,3),(-5,3)],(39,37,43));Q(z,[(-3,-7),(2,-7),(2,0),(7,1),(6,2),(-4,2)],gray,False);L(o(z,-4,-5),o(z,4,-5),INK);Q(z,[(6,0),(9,0),(10,2),(6,2)],skin,False)
 def arm(key):
  a=o(sh,4 if key=='f' else -4,0);e,z=J['e'+key],J['h'+key];limb(a,e,5.2,4.4,orange,(140,66,40),light);limb(e,z,4.3,3.2,(219,211,203) if key=='f' else orange,(139,134,136) if key=='f' else (144,70,42),(255,248,229) if key=='f' else light)
  if key=='f':
   for i in range(4):
    t=.22+i*.18;p=(e[0]+(z[0]-e[0])*t,e[1]+(z[1]-e[1])*t);dx=z[0]-e[0];dy=z[1]-e[1];l=max(.1,math.hypot(dx,dy));L(o(p,-dy/l*3,dx/l*3),o(p,dy/l*3,-dx/l*3),(112,110,119),.65)
  Q(z,[(-3,-3),(2,-4),(4,-2),(4,2),(1,4),(-3,2)],(236,226,215) if key=='f' else skin)
 leg('b');arm('b');leg('f')
 # Orange zip jacket with dark bands and folded collar.
 Q(sh,[(-9,-5),(8,-5),(11,7),(9,26),(-9,26),(-11,7)],orange);Q(sh,[(-9,0),(-5,5),(-6,24),(-9,24)],(148,69,45),False);Q(sh,[(4,2),(8,0),(8,23),(4,21)],light,False)
 for off in (19,23):L(o(sh,-9,off),o(sh,9,off),pants,2.5)
 L(o(sh,3,7),o(sh,3,25),(235,209,179),.8)
 # Red cape and black spiral crest follow the torso; no staff or truth balls.
 Q(sh,[(-11,-6),(-8,-12),(-3,-6),(5,-7),(11,-12),(14,-5),(15,7),(10,16),(3,8),(-3,12),(-14,20),(-12,6)],red)
 Q(sh,[(-11,-6),(-8,-10),(-4,-5),(-7,2),(-12,12)],(255,145,105),False);Q(sh,[(7,-5),(11,-10),(13,-6),(13,7),(10,12),(8,4)],(255,171,124),False)
 for q in range(3):L(o(sh,-10,1+q*4),o(sh,1,5+q*.7),darkred,1.8);L(o(sh,2,5+q*.8),o(sh,12,1+q*4),INK,1.2)
 C(o(sh,3,6),3.4,INK,1.4);C(o(sh,3,6),1.1,darkred);arm('f')
 # Face in the same lateral anime style as existing Naruto.
 Q(h,[(-4,5),(4,5),(4,10),(-4,10)],skin);Q(h,[(-8,-8),(-4,-12),(5,-11),(9,-6),(9,0),(10,1),(7,3),(5,8),(-2,9),(-7,5),(-9,-1)],skin);Q(h,[(-8,-6),(-6,-4),(-6,4),(-1,8),(-5,7),(-8,2)],shadow,False)
 # Baryon ears formed by swept blonde hair; brighter center and individual tufts.
 hair=[(-9,-1),(-12,-10),(-12,-23),(-7,-17),(-3,-12),(-1,-16),(2,-13),(4,-16),(7,-13),(12,-21),(12,-9),(9,-4),(6,-7),(3,-4),(0,-8),(-4,-5),(-6,-8)]
 Q(h,hair,(199,128,36));Q(h,[(x*.91,y*.91-1) for x,y in hair],(255,231,96),False);Q(h,[(-10,-19),(-8,-11),(-5,-8),(-7,-15)],(255,251,182),False);Q(h,[(10,-18),(7,-10),(5,-7),(8,-14)],(255,250,181),False)
 # Characteristic angular eye mask, narrow amber/red eye and cheek stripes.
 Q(h,[(0,-5),(4,-4),(8,-8),(8,-4),(9,-1),(7,3),(3,2),(1,0)],INK,False);Q(h,[(3,-1.9),(8,-2.8),(7.6,-.2),(4,.3)],(255,245,216),False);C(o(h,6,-1),1.05,(222,73,35));L(o(h,6,-2),o(h,6,0),INK,.7)
 for j in range(3):L(o(h,-2,1+j*2),o(h,1.2,1.8+j*2),INK,1.2)
 L(o(h,3,6),o(h,7,5),shadow,.8)
 return s

"""Articulated pixel-art Escanor costumes, drawn in game coordinates."""
import math,pygame
INK=(37,25,23)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
 form=int(pose.get('escanor_form',rig['escanor_form']));weak=form<0;one=form==1
 b=.93 if weak else 1.28 if one else 1.15;cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 def T(p):return round((cx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def o(p,x,y):return p[0]+x,p[1]+y
 def P(pts,col,edge=True):
  q=[T(p) for p in pts];pygame.draw.polygon(s,col,q)
  if edge:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
 def Q(p,pts,col,edge=True):P([o(p,*q) for q in pts],col,edge)
 def L(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*b*scale)))
 def C(p,r,c):pygame.draw.circle(s,c,T(p),max(1,round(r*b*scale)))
 def mix(a,z,t):return a[0]+(z[0]-a[0])*t,a[1]+(z[1]-a[1])*t
 skin=(239,188,144) if not one else (240,170,115);shade=(171,112,81) if not one else (180,87,51);hi=(255,222,177);green=(67,88,43);gs=(39,55,29);gh=(96,117,58);gold=(220,158,39);gd=(140,82,26);gl=(255,218,104);cream=(236,232,220);hair=(172,97,44);hs=(107,54,29);hh=(222,151,72)
 hip,sh,h=J['hip'],J['sh'],J['head'];td=J['tdir'];perp=(-td[1],td[0]);width=.69 if weak else 1.22 if one else 1.
 def body(t,x):return (hip[0]+td[0]*t+perp[0]*x*width,hip[1]+td[1]*t+perp[1]*x*width)
 def BP(coords,col,edge=True):P([body(t,x) for t,x in coords],col,edge)
 def BL(a,z,col,w=1):L(body(*a),body(*z),col,w)
 def limb(a,z,w1,w2,col,sc,hc):
  dx,dy=z[0]-a[0],z[1]-a[1];d=max(.01,math.hypot(dx,dy));nx,ny=-dy/d,dx/d
  def q(p,w):return o(p,nx*w,ny*w)
  P([q(a,w1),q(z,w2),q(z,-w2),q(a,-w1)],col)
  P([q(a,w1),q(z,w2),mix(q(z,w2),z,.65),mix(q(a,w1),a,.6)],sc,False)
  L(q(mix(a,z,.15),-w1*.53),q(mix(a,z,.72),-w2*.45),hc,.85)
 def leg(k):
  a,kn,z=J['hj'+k],J['k'+k],J['a'+k];a=o(a,(2 if k=='f' else -2)*width,0)
  col=(110,72,45) if one else green;sc=(70,44,34) if one else gs;hc=(153,99,60) if one else gh
  limb(a,kn,6.5*width,5.0*width,col,sc,hc);limb(kn,z,5.0*width,3.5*width,col,sc,hc)
  L(o(kn,-3,-2),o(kn,2,2),sc,1.2)
  if one:
   Q(kn,[(-6,-4),(3,-6),(7,0),(3,5),(-5,3)],gold);Q(kn,[(-3,-3),(3,-3),(5,0),(1,2)],gl,False)
   limb(mix(kn,z,.26),z,4.7,3.8,gold,gd,gl)
  Q(z,[(-4,-4),(4,-4),(5,-1),(10,0),(11,3),(8,5),(-5,5),(-6,2)],gold if one else (128,94,50));L(o(z,-4,3),o(z,9,3),gd if one else (78,55,34),1.2);L(o(z,1,-2),o(z,7,1),gl if one else (181,135,77),1)
 def arm(k):
  a=o(sh,(4 if k=='f' else -4)*width,0);e,z=J['e'+k],J['h'+k];w=(3.5 if weak else 6.5 if one else 5.5)
  limb(a,e,w,w*.76,cream if weak else skin,(166,163,150) if weak else shade,(255,250,239) if weak else hi);limb(e,z,w*.77,w*.52,cream if weak else skin,(166,163,150) if weak else shade,(255,250,239) if weak else hi)
  if not weak:L(o(mix(a,e,.45),-1,0),o(e,1,-1),shade,.9)
  if one:limb(mix(e,z,.24),z,w*.82,w*.56,gold,gd,gl)
  Q(z,[(-3,-3),(2,-4),(5,-1),(4,3),(-2,4),(-4,0)],gold if one else skin)
  if pose.get('point') and k=='f':L(z,o(z,8,-1),gold if one else skin,2.7);L(o(z,3,-2),o(z,8,-2),gl if one else hi,.8)
  else:L(o(z,1,-2),o(z,2,2),gd if one else shade,.8)
 def axe(hand,ang,small=False):
  a=math.radians(ang);d=(math.cos(a),math.sin(a));v=(-d[1],d[0]);m=.80 if small else 1.
  def q(t,w):return hand[0]+(t*d[0]+w*v[0])*m,hand[1]+(t*d[1]+w*v[1])*m
  L(q(-9,0),q(38,0),INK,4);L(q(-9,0),q(38,0),gold,2.7);L(q(-9,0),q(4,0),(37,61,99),3)
  for i in range(4):L(q(-8+i*3,-1),q(-6+i*3,1),(77,108,148),.9)
  # Rhitta's gold crescent, silver cutting edge and sun ornament.
  P([q(24,-3),q(24,-13),q(34,-21),q(47,-21),q(58,-14),q(61,-3),q(51,-10),q(42,-10),q(36,-4),q(33,8),q(37,15),q(29,12)],gold)
  P([q(24,-13),q(34,-21),q(47,-21),q(58,-14),q(61,-3),q(56,-9),q(46,-15),q(34,-15)],(229,235,234));P([q(29,-13),q(35,-18),q(43,-18),q(39,-14)],(255,255,249),False)
  P([q(29,-5),q(35,-10),q(41,-9),q(34,-2),q(33,8)],gd,False);L(q(31,-3),q(36,-12),gl,1.3);C(q(32,1),4,gd);C(q(32,1),2.8,gl)
  P([q(36,1),q(45,6),q(36,9)],(212,221,224));C(q(-9,0),2.4,gl)
 # Rear limbs, costume, then front limbs and head.
 leg('b');arm('b');leg('f')
 BP([(-2,-7),(6,-9),(18,-13),(24,-10),(27,-5),(27,5),(23,13),(16,12),(5,8),(-2,7)],cream if weak else skin)
 if weak:
  BP([(24,-10),(16,-4),(5,0),(-4,-8),(-2,-10)],green);BP([(24,10),(16,4),(5,0),(-4,8),(-2,10)],green);BP([(26,-4),(20,0),(26,4),(28,0)],cream)
  BP([(24,-4),(25,0),(24,4),(21,3),(22,0),(21,-3)],(151,39,40));BL((20,0),(5,0),(112,108,98),.8)
  for t in (17,12,7):C(body(t,0),.8,(70,61,51))
 else:
  BP([(23,-11),(18,-12),(11,-7),(12,-2),(16,-1),(21,-5)],shade,False);BP([(23,11),(18,12),(11,7),(12,1),(16,1),(21,5)],shade,False)
  BL((21,-9),(23,-3),hi,1.25);BL((23,3),(20,10),hi,1.25);BL((15,0),(5,0),shade,1)
  for t in (12,8,4):BL((t,-5),(t-1,0),shade,.85);BL((t,0),(t+1,5),shade,.85)
 BP([(0,-8),(2,-8),(2,8),(0,8),(-2,7),(-2,-7)],(67,43,31));BL((1,-7),(1,7),gold if one else (147,99,57),1.6)
 C(body(0,3),2.9,gd);C(body(0,3),1.8,gl)
 arm('f')
 # Profile face, short swept auburn hair and characteristic moustache.
 Q(h,[(-5,4),(4,5),(6,11),(-5,10)],skin)
 Q(h,[(-8,-8),(-3,-12),(5,-11),(9,-7),(9,-2),(10,1),(9,3),(7,7),(1,10),(-5,7),(-9,1)],skin)
 Q(h,[(-8,-6),(-5,-5),(-4,2),(0,9),(-5,7),(-9,1)],shade,False)
 Q(h,[(-9,-4),(-10,-10),(-5,-15),(3,-16),(8,-13),(10,-8),(7,-7),(6,-10),(2,-8),(-1,-11),(-5,-7),(-6,-3)],hair)
 Q(h,[(-8,-10),(-5,-13),(3,-14),(7,-12),(1,-12),(-4,-9)],hh,False);L(o(h,-5,-8),o(h,0,-13),hs,.8)
 Q(h,[(3,-3),(8,-4),(8,-2),(5,-1)],(250,246,230),False);L(o(h,2,-5),o(h,8,-5),hs,1.25);L(o(h,6,-3),o(h,6,-2),(54,107,138),1.0)
 Q(h,[(1,3),(4,1),(6,2),(9,2),(10,4),(6,5),(3,4),(0,5),(-1,4)],hair);L(o(h,1,3),o(h,5,2),hh,.8);L(o(h,4,6),o(h,7,6),shade,.8)
 if weak:
  L(o(h,1,-1),o(h,9,-1),(117,96,66),.8)
 if not one:axe(J['hf'],pose.get('axe_angle',188.),weak)
 return s

"""Hand-authored articulated pixel sprite, profile, three fantasy costumes."""
import pygame,math
INK=(28,24,30)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA);form=int(pose.get('meliodas_form',rig['meliodas_form']));b=rig['scale'];cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 def T(p):return round((cx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def o(p,x,y):return p[0]+x,p[1]+y
 def P(pts,col,edge=True):
  q=[T(p) for p in pts];pygame.draw.polygon(s,col,q)
  if edge:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
 def Q(p,pts,col,edge=True):P([o(p,*q) for q in pts],col,edge)
 def L(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*b*scale)))
 def C(p,r,c):pygame.draw.circle(s,c,T(p),max(1,round(r*b*scale)))
 def mix(a,z,t):return a[0]+(z[0]-a[0])*t,a[1]+(z[1]-a[1])*t
 def limb(a,z,w1,w2,col,sh,hi):
  vx,vy=z[0]-a[0],z[1]-a[1];d=max(.01,math.hypot(vx,vy));nx,ny=-vy/d,vx/d
  p,q,r,t=o(a,nx*w1,ny*w1),o(z,nx*w2,ny*w2),o(z,-nx*w2,-ny*w2),o(a,-nx*w1,-ny*w1)
  P([p,q,r,t],col);P([p,q,z,a],sh,False);L(mix(t,a,.4),mix(r,z,.5),hi,.8)
 skin=(240,195,155);ss=(177,125,101);sl=(255,222,182);cream=(238,237,218);cs=(164,169,164);cl=(255,255,242);vest=(40,53,54);vs=(24,30,37);vl=(75,91,89);gold=(229,182,51);hair=(243,210,64);hs=(171,122,28);hl=(255,241,124);demon=(25,23,39);ds=(13,12,24);dl=(58,48,80)
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];dark=form==2
 if dark:
  a=pose.get('wing_phase',0);w=math.sin(a)*4
  # Curved, tapered shadow ribbons instead of solid bat-like panels.
  Q(sh,[(-2,4),(-14,-5),(-28,-8),(-41,-18+w),(-48,-33+w),(-43,-24+w),(-33,-19+w),(-20,-17),(-9,-9),(1,-2)],demon)
  Q(sh,[(-11,-5),(-24,-13),(-35,-15),(-43,-24+w),(-34,-19+w),(-21,-15)],dl,False)
  Q(sh,[(0,2),(13,-10),(27,-11),(43,-25-w),(37,-11-w),(28,-3),(16,-2),(8,9)],demon)
  Q(sh,[(9,2),(23,-7),(34,-12-w),(27,-5),(17,0)],dl,False)
  Q(hip,[(-2,-5),(-18,0),(-35,14+w),(-42,24+w),(-36,21+w),(-28,23+w),(-31,18+w),(-14,12),(2,3)],demon)
  Q(hip,[(1,-5),(18,-2),(33,9-w),(39,23-w),(52,28-w),(42,30-w),(31,23-w),(22,12),(10,8)],demon)
 def leg(k):
  a,kn,z=J['hj'+k],J['k'+k],J['a'+k]
  limb(a,kn,5.8,4.8,demon if dark else cream,ds if dark else cs,dl if dark else cl)
  mid=mix(kn,z,.43);limb(kn,mid,4.9,3.4,demon if dark else cream,ds if dark else cs,dl if dark else cl)
  limb(mid,z,3.1,2.5,demon if dark else skin,ds if dark else ss,dl if dark else sl)
  if not dark:Q(mid,[(-4,-2),(4,-2),(3,2),(-3,2)],cream);L(o(mid,-3,1),o(mid,3,1),cs,.8)
  Q(z,[(-4,-7),(0,-4),(4,-7),(4,-2),(9,0),(9,3),(-5,3)],demon if dark else vest);Q(z,[(0,-3),(3,-4),(5,1),(1,2)],dl if dark else (116,142,68),False)
 def arm(k):
  a=o(sh,3 if k=='f' else -3,0);e,z=J['e'+k],J['h'+k];u=mix(e,z,.57)
  limb(a,e,4.9,4.1,skin if dark else cream,ss if dark else cs,sl if dark else cl);limb(e,u,4,3.4,demon if dark else cream,ds if dark else cs,dl if dark else cl);limb(u,z,2.9,2.6,demon if dark else skin,ds if dark else ss,dl if dark else sl)
  Q(z,[(-3,-3),(2,-4),(5,-1),(4,3),(-2,4),(-4,0)],skin);L(o(z,2,-2),o(z,3,1),ss,.7)
 def blade(hand,ang,back=False):
  a=math.radians(ang);d=(math.cos(a),math.sin(a));v=(-d[1],d[0]);length=25 if dark else 22
  def q(t,w):return hand[0]+t*d[0]+w*v[0],hand[1]+t*d[1]+w*v[1]
  if back:
   P([q(-5,-2),q(14,-3),q(19,0),q(14,3),q(-5,2)],(102,74,45));L(q(-3,1),q(14,1),(163,118,58),1)
  else:
   P([q(3,-3),q(length-3,-5),q(length+4,-1),q(length,3),q(4,4)],(68,154,133));P([q(4,2),q(length-3,1),q(length+4,-1),q(length,3),q(4,4)],(217,246,226),False)
   for i in range(3):C(q(8+i*4,-1),1.1,INK)
  P([q(1,-5),q(4,-4),q(5,4),q(1,5)],gold);L(q(-7,0),q(1,0),(41,86,75),3)
  for i in range(3):L(q(-6+i*2,-1),q(-5+i*2,1),gold,.9)
 if not pose.get('draw_sword') and not dark:blade(o(sh,-8,7),-62,True)
 leg('b');arm('b');leg('f')
 Q(sh,[(-7,-4),(8,-4),(9,7),(6,15),(4,24),(-7,24),(-8,9)],skin if dark else cream)
 if not dark:
  Q(sh,[(-7,-4),(-3,-2),(-1,8),(-2,20),(-9,30),(-10,15),(-8,6)],vest)
  Q(sh,[(5,-3),(9,-4),(10,8),(8,17),(10,29),(4,24),(1,16),(2,6)],vest)
 if dark:
  Q(sh,[(-5,-3),(-2,1),(-4,5),(-1,9),(-4,13),(-2,17),(-5,21),(-7,19),(-8,8)],demon,False);Q(sh,[(5,-3),(8,2),(5,7),(7,10),(4,13),(6,17),(4,23),(1,20),(3,15),(1,11),(4,7)],demon,False);L(o(sh,-2,5),o(sh,3,6),ss,.8);L(o(sh,-2,10),o(sh,2,11),ss,.8);L(o(sh,-1,15),o(sh,2,16),ss,.8)
 else:
  Q(sh,[(-3,-3),(1,-1),(5,-4),(2,4),(-1,5)],cl);Q(sh,[(1,1),(3,3),(1,15),(-1,17),(-2,12)],(166,43,48));L(o(sh,-5,5),o(hip,-3,-1),vl,1);L(o(sh,7,6),o(hip,6,1),vl,1)
  L(o(sh,6,-3),o(hip,-6,1),(81,49,30),4.2);L(o(sh,6,-3),o(hip,-6,1),(142,96,48),2.9);Q(ch,[(-1,1),(3,0),(5,4),(1,5)],gold)
 arm('f')
 Q(h,[(-4,4),(3,4),(4,10),(-4,10)],skin);Q(h,[(-9,-9),(-3,-13),(6,-12),(10,-7),(10,-2),(12,0),(9,2),(7,7),(1,9),(-5,6),(-9,0)],skin);Q(h,[(-9,-7),(-5,-6),(-4,2),(1,9),(-5,6),(-9,0)],ss,False)
 # Layered, irregular blond hair and characteristic ahoge.
 Q(h,[(-10,3),(-13,-2),(-10,-6),(-16,-8),(-11,-10),(-14,-14),(-7,-15),(-3,-19),(4,-18),(10,-15),(13,-11),(16,-8),(10,-7),(13,-3),(7,-4),(5,2),(1,-5),(-2,3),(-5,-5),(-8,4)],hair)
 Q(h,[(-11,-9),(-7,-14),(-2,-16),(-5,-8),(-8,-4)],hs,False);Q(h,[(-2,-16),(4,-17),(8,-13),(4,-11),(0,-8)],hl,False);L(o(h,5,-15),o(h,12,-9),hs,.8);L(o(h,-5,-15),o(h,-1,-8),hl,.8)
 P([o(h,0,-17),o(h,-2,-24),o(h,-8,-28),o(h,-12,-25),o(h,-6,-26),o(h,2,-22),o(h,3,-17)],hair);L(o(h,2,-18),o(h,6,-23),hair,1.5)
 Q(h,[(3,-3),(8,-4),(8,-2),(6,-1),(4,-1)],(250,249,234),False);L(o(h,3,-4),o(h,8,-4),INK,.8);L(o(h,6,-3),o(h,6,-1),(113,33,55) if form else (43,143,91),1.0);L(o(h,4,5),o(h,8,4),ss,.8)
 if form:Q(h,[(-1,-8),(3,-9),(5,-6),(3,-4),(0,-4),(-2,-6)],ds,False);L(o(h,1,-8),o(h,0,-4),dl,.8)
 if pose.get('draw_sword') or dark:blade(J['hf'],pose.get('sword_angle',-58.))
 return s

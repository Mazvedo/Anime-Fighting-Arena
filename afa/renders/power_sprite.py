"""Articulated lateral sprite, original pixel artwork."""
import math,pygame
INK=(28,24,32)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
 b=float(pose.get('body_scale',rig.get('scale',1.0)));dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 def T(p):return round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def o(p,x,y):return p[0]+x,p[1]+y
 def poly(pts,c,edge=True):
  pts=[T(p) for p in pts];pygame.draw.polygon(s,c,pts)
  if edge:pygame.draw.lines(s,INK,True,pts,max(1,round(scale)))
 def local(p,pts,c,e=True):poly([o(p,*q) for q in pts],c,e)
 def ln(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*scale)))
 def mix(a,z,t):return (a[0]+(z[0]-a[0])*t,a[1]+(z[1]-a[1])*t)
 def limb(a,z,w1,w2,c,shade):
  vx,vy=z[0]-a[0],z[1]-a[1];L=max(.1,math.hypot(vx,vy));nx,ny=-vy/L,vx/L
  p,q,r,u=o(a,nx*w1,ny*w1),o(z,nx*w2,ny*w2),o(z,-nx*w2,-ny*w2),o(a,-nx*w1,-ny*w1)
  poly([p,q,r,u],c);poly([p,q,z,a],shade,False)
 skin=(245,207,181);ss=(193,145,130);hair=(209,169,128);hs=(141,101,88);hh=(250,210,163);blue=(70,92,116);bs=(39,53,72);bh=(104,129,151);white=(239,232,211);gray=(163,157,147);pants=(42,43,46);ps=(23,26,31);ph=(72,73,76)
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];sw=math.sin(pose.get('power_phase',0))*2.5+pose.get('lean',0)*.17
 # hair behind body, narrow side-profile silhouette, layered tapered tips
 local(h,[(-8,-11),(-13,-5),(-13,9),(-15+sw,21),(-19+sw,35),(-14+sw,41),(-8+sw,36),(-5+sw,42),(-1+sw,36),(2+sw,20),(4,5),(7,-9)],hair)
 local(h,[(-10,-4),(-10,10),(-12+sw,22),(-15+sw,34),(-12+sw,38),(-7+sw,31),(-5+sw,14),(-3,-4)],hs,False)
 for i in range(3):ln(o(h,-10+i*3,5),o(h,-14+i*4+sw,33),hh,.85)
 for k in ('b','f'):
  a,kn,ank,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k];hem=mix(kn,ank,.24)
  limb(a,kn,6.2,5.3,pants,ps);limb(kn,hem,5.3,5.5,pants,ph);limb(hem,ank,3.5,2.8,skin,ss)
  limb(mix(kn,hem,.55),hem,5.8,5.8,ph,pants)
  local(ank,[(-4,-5),(3,-5),(5,-1),(9,1),(10,4),(6,5),(-5,5),(-6,2)],(230,222,213));local(ank,[(-5,2),(9,2),(10,4),(6,5),(-5,5)],(169,76,72));ln(o(ank,0,-2),o(ank,5,0),(166,108,83));ln(o(ank,0,0),o(ank,6,1),(166,108,83))
 def arm(k):
  a=o(sh,2 if k=='f' else -3,1);e,hand=J['e'+k],J['h'+k];wrist=mix(e,hand,.84)
  limb(a,e,5.1,5.6,blue,bs);limb(e,wrist,5.6,4.4,blue,bs);ln(mix(a,e,.15),mix(a,e,.8),bh,1);ln(o(wrist,-3,0),o(wrist,3,0),bh,1)
  local(hand,[(-3,-3),(2,-3),(4,-1),(3,3),(-1,4),(-4,1)],skin);ln(o(hand,-1,0),o(hand,2,1),ss)
 arm('b')
 poly([o(h,-4,6),o(h,3,6),o(sh,3,1),o(sh,-3,1)],skin,False)
 poly([o(sh,-8,-2),o(sh,7,-1),o(ch,8,7),o(hip,6,5),o(hip,-8,4),o(ch,-9,7)],white)
 poly([o(sh,-7,0),o(ch,-4,5),o(hip,-5,4),o(hip,-8,4),o(ch,-9,7)],gray,False)
 # loose jacket open in front
 poly([o(sh,-8,-3),o(sh,-3,0),o(ch,-3,4),o(hip,-3,7),o(hip,-9,11),o(ch,-11,5)],blue)
 poly([o(sh,-8,-3),o(sh,-6,5),o(ch,-3,4),o(ch,-7,0)],bh,False)
 poly([o(sh,5,-1),o(sh,9,2),o(ch,10,6),o(hip,8,9),o(hip,5,6),o(ch,6,4)],blue)
 poly([o(sh,3,0),o(sh,6,1),o(ch,3,3),o(ch,0,0)],white)
 poly([o(sh,2,2),o(sh,4,3),o(ch,3,5),o(hip,3,0),o(hip,1,2),o(ch,1,5)],(35,36,40))
 ln(o(hip,-5,2),o(hip,4,2),gray)
 arm('f')
 # Profile head, red horns, distinctive golden eye and layered bangs
 local(h,[(-8,-8),(-3,-11),(5,-10),(8,-5),(8,-1),(10,1),(8,3),(8,5),(5,8),(0,10),(-5,7),(-8,2)],skin)
 local(h,[(-7,-4),(-4,1),(-3,7),(0,10),(-5,7),(-8,2)],ss,False)
 local(h,[(-13,0),(-12,-8),(-8,-13),(-2,-15),(4,-14),(8,-11),(10,-7),(7,-4),(4,-7),(2,-9),(2,-2),(5,4),(2,3),(-3,-4),(-5,6),(-7,14),(-11,10)],hair)
 local(h,[(-10,-7),(-6,-12),(0,-13),(4,-11),(0,-11),(-4,-8),(-7,2),(-10,7)],hh,False)
 ln(o(h,-5,-11),o(h,-7,7),hs);ln(o(h,2,-12),o(h,7,-7),hh)
 local(h,[(-7,-13),(-5,-23),(-2,-15)],(150,34,43));local(h,[(2,-14),(4,-25),(7,-13)],(196,44,51));ln(o(h,4,-23),o(h,4,-16),(244,91,72))
 local(h,[(4,-3),(8,-3),(8,0),(5,1)],(244,220,140),False);ln(o(h,4,-3),o(h,8,-3),INK);ln(o(h,7,-2),o(h,7,0),(137,43,39));ln(o(h,5,-1),o(h,8,-1),(137,43,39));ln(o(h,5,5),o(h,8,5),(123,62,62))
 if pose.get('power_weapon',0)>.5:
  a=J['hf'];ang=math.radians(float(pose.get('power_blade',-45)));vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
  def B(d,n=0):return o(a,vx*d+nx*n,vy*d+ny*n)
  poly([B(-5,-1.5),B(35,-1.5),B(35,1.5),B(-5,1.5)],(170,25,43));poly([B(29,-13),B(42,-13),B(44,-9),B(44,9),B(41,13),B(29,13)],(215,37,53));ln(B(31,-11),B(40,-11),(255,140,130),1.5)
  local(a,[(-3,-3),(2,-3),(4,-1),(3,3),(-1,4),(-4,1)],skin)
 return s

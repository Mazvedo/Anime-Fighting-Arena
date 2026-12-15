"""Shisui lateral sprite: layered hair, forehead protector, crossed chest strap and short sword."""
import pygame,math
INK=(23,24,24)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
 b=rig.get('scale',1);dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 def T(p):return (round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale))
 def off(p,x,y):return (p[0]+x,p[1]+y)
 def poly(pts,c,edge=True):
  pts=[T(p) for p in pts];pygame.draw.polygon(s,c,pts)
  if edge:pygame.draw.lines(s,INK,True,pts,max(1,round(scale)))
 def ln(a,b,c,w=1):pygame.draw.line(s,c,T(a),T(b),max(1,round(w*scale)))
 def local(p,pts,c,e=True):poly([off(p,x,y) for x,y in pts],c,e)
 def mix(a,b,t):return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
 def limb(a,z,w1,w2,c,shade):
  vx,vy=z[0]-a[0],z[1]-a[1];L=max(.1,math.hypot(vx,vy));nx,ny=-vy/L,vx/L
  def q(t,k):p=mix(a,z,t);w=w1+(w2-w1)*t;return off(p,nx*w*k,ny*w*k)
  poly([q(0,-1),q(0,1),q(1,1),q(1,-1)],c);poly([q(0,-1),q(1,-1),q(1,-.1),q(0,-.25)],shade,False)
 skin=(232,190,155);ss=(181,133,111);light=(249,210,178);cloth=(57,58,72);cs=(35,37,49);hi=(82,84,96);pants=(43,48,61);ps=(28,32,43);hair=(30,35,46);hs=(61,69,85);strap=(107,83,69);sd=(63,50,46)
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head']
 def leg(k):
  a,m,z,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k];mid=mix(m,z,.65)
  limb(a,m,6.2,5.5,pants,ps);limb(m,mid,5.3,4.0,pants,ps);limb(mid,z,3.4,2.9,(223,223,216),(157,164,167))
  for i in range(5):p=mix(mid,z,i/5);ln(off(p,-3,0),off(p,3,-1),(137,146,152),.65)
  poly([off(z,-4,-3),off(z,3,-3),off(toe,4,-1),off(toe,4,2),off(z,-4,3)],(32,47,73));poly([off(toe,-1,-1),off(toe,4,-1),off(toe,4,1),off(toe,-1,1)],skin,False)
  ln(off(z,-3,2),off(toe,3,2),(18,24,36),1)
 def arm(k):
  e,hand=J['e'+k],J['h'+k];a=off(sh,3 if k=='f' else -4,1);mid=mix(a,e,.45)
  limb(a,mid,5.7,5.0,cloth,cs);limb(mid,e,3.9,3.4,skin,ss);limb(e,hand,3.5,2.6,skin,ss)
  local(hand,[(-3,-3),(2,-3),(4,-1),(3,3),(-1,4),(-4,1)],skin);ln(off(hand,0,-1),off(hand,2,0),ss,.65)
 leg('b');arm('b');leg('f')
 # Sword sheath and visible wrapped handle behind the shoulder.
 if not pose.get('shisui_draw'):
  a=off(sh,-9,-8);z=off(hip,-13,8);ln(a,z,INK,5);ln(a,z,(66,60,54),3);grip=off(a,-9,-14);ln(grip,a,INK,5);ln(grip,a,(181,167,141),3)
  for j in range(5):q=mix(grip,a,j/5);ln(off(q,-1,1),off(q,2,-1),(75,61,55),.7)
 # angular shirt, high collar, asymmetrical brown chest harness
 poly([off(sh,-9,0),off(sh,9,0),off(ch,10,3),off(hip,10,3),off(hip,-9,3),off(ch,-9,4)],cloth)
 poly([off(sh,-9,0),off(ch,-4,6),off(hip,-2,2),off(hip,-9,3),off(ch,-9,4)],cs,False)
 poly([off(ch,3,6),off(hip,8,0),off(hip,9,3),off(hip,4,3)],hi,False)
 poly([off(sh,-6,-3),off(sh,6,-4),off(ch,8,0),off(ch,1,4),off(ch,-6,1)],cs)
 poly([off(sh,-8,2),off(sh,3,1),off(ch,8,1),off(ch,4,6),off(ch,-5,12),off(ch,-8,7)],strap)
 poly([off(sh,-8,2),off(ch,-4,8),off(ch,4,6),off(ch,-5,12),off(ch,-8,7)],sd,False)
 for j in range(5):ln(off(ch,-5+j*2,10-j*1.2),off(ch,-4+j*2,11-j*1.2),(168,139,107),.65)
 local(sh,[(-4,2),(-1,2),(-1,5),(-4,5)],(151,132,108))
 arm('f')
 if pose.get('shisui_draw'):
  a=J['hf'];ang=math.radians(pose.get('shisui_blade',0));v=(math.cos(ang),math.sin(ang));z=off(a,23*v[0],23*v[1]);ln(a,z,INK,4);ln(a,z,(180,190,202),2);ln(off(a,-3*v[1],3*v[0]),off(a,3*v[1],-3*v[0]),(112,94,67),2)
 H=lambda pts,c,e=True:local(h,pts,c,e)
 H([(-9,-1),(-12,-6),(-10,-9),(-14,-12),(-9,-12),(-10,-17),(-5,-14),(-3,-19),(0,-15),(4,-19),(6,-15),(11,-17),(10,-12),(14,-11),(11,-7),(9,-2),(6,3),(-7,5)],hair)
 H([(-10,-9),(-7,-13),(-5,-11),(-3,-16),(0,-13),(4,-16),(5,-12),(-2,-8)],hs,False)
 H([(-6,-8),(3,-9),(7,-6),(8,-1),(9,1),(7,3),(6,6),(2,9),(-4,7),(-7,3)],skin)
 H([(-6,-3),(-3,-1),(-2,4),(2,8),(-4,7),(-7,3)],ss,False)
 H([(1,-4),(6,-4),(7,-1),(6,4),(3,7),(2,3)],light,False)
 H([(-10,-8),(-4,-10),(5,-9),(8,-7),(7,-4),(0,-5),(-8,-4)],(35,45,63))
 H([(-2,-9),(5,-8),(7,-7),(6,-5),(-2,-6)],(164,176,190));ln(off(h,-1,-8),off(h,5,-7),(225,232,236),.75)
 ln(off(h,2,-7),off(h,4,-8),(56,65,78),.75);ln(off(h,4,-8),off(h,5,-6),(56,65,78),.75);ln(off(h,5,-6),off(h,2,-6),(56,65,78),.75)
 H([(-9,-10),(-6,-13),(-3,-10),(-4,-5),(-6,-1),(-8,2),(-8,-4)],hair)
 H([(5,-12),(10,-11),(11,-7),(8,-3),(7,-8)],hair)
 H([(1,-1),(5,-2),(7,-1),(6,1),(3,1)],(31,27,35),False);ln(off(h,3,0),off(h,6,-.7),(205,43,53),1)
 ln(off(h,1,-3),off(h,6,-3.5),(47,40,42),.8);ln(off(h,3,5.5),off(h,6,5),(107,71,65),.7)
 return s

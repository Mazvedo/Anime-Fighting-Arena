"""Profile sprite with animated long hair, tunic and woven purple rope."""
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
 skin=(231,224,204);shade=(177,170,153);cloth=(205,200,161);cs=(144,143,112);hi=(231,226,185);dark=(45,47,37);dd=(28,31,28);hair=(35,36,35);hs=(60,62,54);rope=(143,116,167);rd=(82,64,103);rh=(184,154,204)
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];sway=pose.get('lean',0)*.16
 # hair behind body, moves with head and lean
 local(h,[(-10,-10),(-6,-15),(4,-15),(9,-10),(9,2),(6,15),(3,28),(-1,33),(-4,24),(-8+sway,30),(-13+sway,25),(-12,12),(-13,1)],hair)
 local(h,[(-10,-7),(-7,-12),(-5,-10),(-9,7),(-9+sway,24),(-12+sway,22)],hs,False)
 def leg(k):
  a,m,z,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k];mid=mix(m,z,.5)
  limb(a,m,6,5.3,(67,70,60),(43,46,39));limb(m,mid,5,4,(67,70,60),(43,46,39));limb(mid,z,3.5,3,(225,225,208),(158,161,146))
  for i in range(4):p=mix(mid,z,i/4);ln(off(p,-3,0),off(p,3,-1),(146,148,136),.7)
  poly([off(z,-4,-2),off(z,3,-2),off(toe,3,-1),off(toe,4,2),off(z,-4,3)],dark);poly([off(toe,-2,-1),off(toe,3,-1),off(toe,3,1),off(toe,-2,1)],skin,False)
 def arm(k):
  e,hand=J['e'+k],J['h'+k];a=off(sh,3 if k=='f' else -4,1);mid=mix(a,e,.52)
  limb(a,mid,5.2,5,cloth,cs);limb(mid,e,4.3,3.8,dark,dd);limb(e,hand,3.8,3,dark,dd)
  local(hand,[(-3,-3),(2,-3),(4,-1),(3,3),(-1,4),(-4,1)],skin);ln(off(hand,0,-1),off(hand,2,0),shade,.7)
 leg('b');arm('b');leg('f')
 # split tunic extends down to knees, follows hip and leg placement
 for k in ('b','f'):
  knee=J['k'+k];a=off(hip,-8 if k=='b' else 0,-2);z=off(knee,-2 if k=='b' else 3,5)
  poly([a,off(a,10,0),off(z,7,2),off(z,-7,2)],cs if k=='b' else cloth)
  poly([off(a,2,1),off(z,-2,-1),off(z,3,1),off(a,5,0)],hi if k=='f' else (170,168,135),False)
 poly([off(sh,-9,1),off(sh,8,0),off(ch,10,2),off(hip,8,0),off(hip,-8,2),off(ch,-10,4)],cloth)
 poly([off(sh,-9,1),off(ch,-5,6),off(hip,-3,0),off(hip,-8,2),off(ch,-10,4)],cs,False)
 poly([off(sh,-5,-1),off(sh,4,-3),off(ch,6,-1),off(ch,1,3),off(ch,-4,1)],dark)
 # twisted purple rope with two loops behind the waist
 for side in (-1,1):
  pts=[off(hip,-6,0),off(hip,-16,-2+side*4),off(hip,-23,-12+side*5+sway),off(hip,-25,-17+side*6+sway),off(hip,-18,-14+side*4),off(hip,-7,-2)]
  for i in range(len(pts)-1):ln(pts[i],pts[i+1],INK,6);ln(pts[i],pts[i+1],rope,4);ln(off(pts[i],0,-1),off(pts[i+1],0,-1),rh,1)
 ln(off(hip,-9,0),off(hip,9,-1),INK,9);ln(off(hip,-9,0),off(hip,9,-1),rope,7)
 for i in range(-8,10,4):ln(off(hip,i,-4),off(hip,i+3,2),rd,1.5);ln(off(hip,i+1,-3),off(hip,i+3,-1),rh,.9)
 arm('f')
 H=lambda pts,c,e=True:local(h,pts,c,e)
 H([(-8,-7),(3,-10),(7,-6),(8,-1),(9,2),(7,3),(6,6),(2,10),(-4,7),(-7,3)],skin)
 H([(-6,-4),(-3,-1),(-2,5),(2,9),(-4,7),(-7,3)],shade,False)
 H([(-11,1),(-12,-7),(-9,-13),(-4,-16),(2,-16),(8,-12),(10,-6),(9,4),(7,14),(5,23),(3,20),(5,5),(5,-5),(2,-10),(-1,-6),(-5,0),(-7,12),(-8,22),(-11,18)],hair)
 H([(-10,-8),(-6,-13),(-2,-14),(-4,-9),(-8,0),(-9,13),(-10,17)],hs,False)
 H([(3,-14),(7,-11),(8,-5),(8,6),(6,14),(7,-4)],hs,False)
 H([(0,-1),(4,-2),(7,-2),(6,0),(2,1)],(69,43,74),False)
 ln(off(h,2,0),off(h,6,-.7),(221,195,67),1);ln(off(h,5,-1),off(h,5,.6),(24,22,22),.75)
 ln(off(h,1,-2),off(h,6,-3),(50,37,48),.8);ln(off(h,2,1),off(h,1,5),(116,75,132),.9);ln(off(h,3,6),off(h,6,5.6),(107,87,88),.7)
 return s

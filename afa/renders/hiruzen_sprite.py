"""Lateral procedural Hiruzen: olive helmet, mesh, guards and animated ties."""
import math,pygame
OUT=(24,25,21)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
 b=rig.get('scale',1);dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 def T(p):return (round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale))
 def off(p,x,y):return (p[0]+x,p[1]+y)
 def poly(pts,c,edge=True):
  pts=[T(p) for p in pts];pygame.draw.polygon(s,c,pts)
  if edge:pygame.draw.lines(s,OUT,True,pts,max(1,round(scale)))
 def ln(a,b,c,w=1):pygame.draw.line(s,c,T(a),T(b),max(1,round(w*scale)))
 def local(p,pts,c,e=True):poly([off(p,x,y) for x,y in pts],c,e)
 def mix(a,b,t):return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
 def limb(a,z,w1,w2,c,shade,mesh=False):
  vx,vy=z[0]-a[0],z[1]-a[1];L=max(.1,math.hypot(vx,vy));nx,ny=-vy/L,vx/L
  def q(t,k):p=mix(a,z,t);w=w1+(w2-w1)*t;return off(p,nx*w*k,ny*w*k)
  poly([q(0,-1),q(0,1),q(1,1),q(1,-1)],c);poly([q(0,-1),q(1,-1),q(1,-.1),q(0,-.25)],shade,False)
  if mesh:
   for i in range(6):
    t=i/6;ln(q(t,-.9),q(min(1,t+.32),.9),(74,73,66),.7);ln(q(t,.9),q(min(1,t+.32),-.9),(74,73,66),.7)
  else:ln(q(.08,.65),q(.7,.65),tuple(min(255,v+20) for v in c),.8)
 skin=rig['skin'];olive=(60,64,44);dark=(34,38,27);light=(87,92,65);guard=(143,151,104);gshade=(96,105,69);metal=(204,205,195);mesh=(196,194,177)
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head']
 # Long cloth ties stay behind the helmet, changing shape with the torso lean.
 sway=pose.get('lean',0)*.12+pose.get('hip',(0,0))[1]*.32
 for k in (0,1):
  pts=[off(h,-7,-9+k*2),off(h,-15,-14+k*4),off(h,-27,-13+k*9+sway),off(h,-35,-19+k*13+sway),off(h,-25,-16+k*12+sway),off(h,-16,-10+k*6),off(h,-8,-6+k*2)]
  poly(pts,olive);ln(pts[1],pts[2],light,.8)
 def leg(key):
  a,k,z,toe=(J['hj'+key],J['k'+key],J['a'+key],J['toe'+key]);mid=mix(k,z,.47)
  limb(a,k,6.1,5.5,olive,dark);limb(k,mid,5.4,4.8,olive,dark);limb(mid,z,3.7,3.1,mesh,(151,151,136),True)
  local(k,[(-5,-3),(-1,0),(4,-2),(2,3),(-3,4)],light,False)
  poly([off(z,-4,-1),off(z,3,-2),off(toe,3,-1),off(toe,4,2),off(z,-4,3)],(37,40,29));poly([off(z,0,-2),off(toe,3,-1),off(toe,3,1),off(z,-1,1)],skin,False);ln(off(z,0,-2),off(z,0,2),OUT,2)
 def arm(key):
  e=J['e'+key];hand=J['h'+key];a=off(sh,3 if key=='f' else -4,1);mid=mix(e,hand,.45)
  limb(a,e,4.7,4.3,olive,dark);limb(e,mid,4.0,3.6,mesh,(144,145,133),True);limb(mid,hand,3.7,3.2,guard,gshade)
  ln(off(mid,-2,0),off(mid,2,0),light);local(hand,[(-3,-3),(2,-3),(4,-1),(3,3),(-1,4),(-4,1)],skin)
  ln(off(hand,0,-1),off(hand,2,0),(147,103,74))
 leg('b');arm('b');leg('f')
 poly([off(sh,-9,1),off(ch,8,-2),off(sh,10,5),off(hip,8,-2),off(hip,6,4),off(hip,-8,3),off(sh,-10,5)],olive)
 poly([off(sh,-9,2),off(ch,-3,3),off(hip,-2,0),off(hip,-8,3)],dark,False);poly([off(ch,0,7),off(ch,7,8),off(hip,5,-4),off(hip,-1,-1)],light,False)
 for k in (-1,1):
  local(sh,[(k*3,-4),(k*10,-3),(k*13,1),(k*11,6),(k*7,5),(k*4,1)],metal);ln(off(sh,k*8,3),off(sh,k*10,4),(120,122,113))
 ln(off(hip,-7,-2),off(hip,6,-1),dark,2)
 arm('f')
 # Profile face with age lines, narrow eye, angular jaw and white goatee.
 H=lambda pts,c,e=True:local(h,pts,c,e)
 H([(-8,-8),(3,-10),(7,-6),(8,-1),(10,2),(7,3),(7,6),(3,9),(-3,8),(-7,4)],skin)
 H([(-7,-4),(-3,-2),(-2,4),(3,8),(-3,8),(-7,4)],(172,132,95),False)
 H([(-10,-5),(-11,-10),(-8,-15),(-3,-17),(3,-16),(8,-12),(9,-7),(6,-4),(-2,-4),(-7,-2)],olive)
 H([(-9,-10),(-7,-14),(-2,-16),(3,-15),(6,-12),(2,-12),(-4,-11)],light,False)
 # Layered olive side guards and silver forehead plate.
 H([(-10,-7),(-5,-6),(-4,-1),(-5,6),(-8,11),(-12,6),(-13,0)],guard)
 H([(-11,-3),(-8,-2),(-8,5),(-10,8),(-12,5)],gshade,False)
 for yy in (-4,0,4):ln(off(h,-11,yy),off(h,-9,yy+1),dark,.8)
 H([(-5,-8),(6,-9),(8,-6),(6,-4),(-5,-4)],metal)
 ln(off(h,-4,-7),off(h,5,-8),(244,244,235));ln(off(h,0,-6),off(h,3,-6),OUT);ln(off(h,3,-6),off(h,2,-5),OUT);ln(off(h,2,-5),off(h,1,-6),OUT)
 H([(1,-1),(7,-2),(6,1),(2,1)],(245,244,228),False);ln(off(h,1,-2),off(h,7,-2),OUT,1);ln(off(h,5,-1),off(h,5,0),(77,84,70),1.2)
 ln(off(h,1,2),off(h,2,4),(136,100,77));ln(off(h,4,3),off(h,5,5),(136,100,77));ln(off(h,3,6),off(h,6,5.8),(100,71,53));ln(off(h,0,0),off(h,0,2),(135,103,82))
 H([(0,6),(4,8),(2,12),(-1,9)],(226,225,209));ln(off(h,1,8),off(h,1,10),(151,152,137))
 return s

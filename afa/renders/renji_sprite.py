"""Articulated Renji: red ponytail, shihakusho, Sōō Zabimaru armor and segmented spirit blade."""
import math,pygame
INK=(16,15,20)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
 b=rig.get('scale',1);dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 def T(p):return round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def o(p,x,y):return p[0]+x,p[1]+y
 def poly(pts,c,edge=True):
  pts=[T(q) for q in pts];pygame.draw.polygon(s,c,pts)
  if edge:pygame.draw.lines(s,INK,True,pts,max(1,round(scale)))
 def loc(p,pts,c,e=True):poly([o(p,*q) for q in pts],c,e)
 def ln(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*scale)))
 def mix(a,z,t):return a[0]+(z[0]-a[0])*t,a[1]+(z[1]-a[1])*t
 def limb(a,z,w1,w2,c,shade):
  vx,vy=z[0]-a[0],z[1]-a[1];L=max(.1,math.hypot(vx,vy));nx,ny=-vy/L,vx/L
  p,q,r,u=o(a,nx*w1,ny*w1),o(z,nx*w2,ny*w2),o(z,-nx*w2,-ny*w2),o(a,-nx*w1,-ny*w1)
  poly([p,q,r,u],c);poly([p,q,z,a],shade,False)
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];base=pose.get('renji_base',False);wind=pose.get('coat_wind',0)*.65+pose.get('lean',0)*.18
 black=(28,29,29);shadow=(17,18,19);fold=(58,60,56);white=(238,237,219);grey=(154,160,150);skin=(222,177,140);ss=(156,111,89);light=(249,211,172);red=(156,36,48);rd=(91,23,39);rh=(218,66,75);gold=(208,189,126);gd=(132,114,72);green=(143,163,111);gs=(83,105,71);gh=(181,194,142)
 # Tied crimson hair, flowing backwards from the crown; normal form has long locks.
 if base:
  tail=o(h,-13-wind*.65,16)
  poly([o(h,-7,-16),o(h,-15,-20),o(h,-23,-18),o(h,-17,-13),o(h,-29,-8),o(h,-19,-8),o(h,-26,1),o(h,-17,-1),o(tail,-11,13),o(tail,-4,8),o(tail,-3,18),o(tail,3,7),o(tail,7,-1),o(h,-5,-5)],(124,42,57))
  poly([o(h,-10,-15),o(h,-17,-12),o(tail,-6,9),o(tail,-2,14),o(tail,-4,0),o(h,-8,-8)],rd,False)
  ln(o(h,-12,-15),o(tail,0,10),(192,78,93));ln(o(h,-16,-12),o(tail,-5,6),(172,58,75))
 else:
  tail=o(h,-14-wind*.64,15);loc(h,[(-10,-12),(-15,-17),(-26,-21),(-19,-12),(-29,-13),(-19,-4),(-29,3),(-17,2),(-24,13),(-13,9)],red)
  poly([o(h,-10,-8),o(h,-17,-3),o(tail,-9,10),o(tail,-6,0),o(tail,-2,7),o(tail,1,-4),o(h,-7,7)],rd)
  ln(o(h,-14,-11),o(tail,-2,1),rh)
 def leg(k):
  a,kn,ank=J['hj'+k],J['k'+k],J['a'+k];hem=mix(kn,ank,.90)
  limb(a,kn,8,10,black,shadow);limb(kn,hem,10,9,black,shadow);ln(o(a,2,2),o(kn,3,0),fold,1.2);ln(o(kn,3,1),o(hem,5,-1),fold,1)
  limb(hem,ank,3.7,3.2,white,grey);loc(ank,[(-5,-3),(3,-3),(6,0),(9,2),(9,4),(-5,4)],white);ln(o(ank,-4,3),o(ank,9,3),gd,2);ln(o(ank,0,-2),o(ank,5,2),INK,1)
 def arm(k):
  a=o(sh,5 if k=='f' else -5,0);e,z=J['e'+k],J['h'+k]
  if base:
   cuff=mix(e,z,.52);wrist=mix(e,z,.87)
   limb(a,e,7,9.7,black,shadow);limb(e,cuff,9.7,8,black,shadow)
   limb(mix(e,z,.40),cuff,8.7,8,white,grey);limb(cuff,wrist,4.3,3.6,black,shadow);limb(wrist,z,3.5,3.2,skin,ss)
   ln(o(a,-2,1),o(e,-3,1),fold,1);ln(o(e,3,-1),o(cuff,4,-2),fold,1)
  else:
   limb(a,e,7.5,9,black,shadow);limb(e,mix(e,z,.65),9,7,black,shadow);limb(mix(e,z,.65),z,4,3.4,skin,ss);ln(o(e,-3,2),o(mix(e,z,.65),-3,2),fold)
  loc(z,[(-3,-3),(2,-3),(4,-1),(3,3),(-2,3),(-4,0)],skin)
 leg('b');arm('b');leg('f')
 poly([o(sh,-10,-2),o(sh,9,-2),o(ch,10,5),o(hip,9,5),o(hip,-10,5),o(ch,-10,5)],black)
 poly([o(sh,-10,-2),o(ch,-5,3),o(hip,-5,5),o(hip,-10,5),o(ch,-10,5)],shadow,False)
 poly([o(h,-4,5),o(h,4,5),o(sh,5,0),o(ch,2,10),o(sh,-5,0)],skin)
 poly([o(sh,-7,-1),o(sh,-4,0),o(ch,2,10),o(hip,-1,-1),o(ch,-2,5)],white);poly([o(sh,6,-1),o(sh,4,0),o(ch,2,10),o(ch,5,4)],white)
 ln(o(sh,-3,2),o(ch,-1,3),INK,2);ln(o(sh,3,2),o(ch,3,4),INK,2)
 loc(hip,[(-10,-2),(10,-2),(10,2),(-10,3)],white);loc(hip,[(-2,1),(2,1),(4,5),(0,6),(-4,4)],white);loc(hip,[(-2,4),(-5,13),(-1,15),(1,6),(4,13),(6,11),(2,4)],white)
 if not base:
  # Thick segmented waist cords and black/gold shoulder plates.
  for side in (-1,1):
   for j in range(6):
    x=side*(6+j*.9);y=3+j*3;loc(hip,[(x-2.4,y-1),(x+2.4,y-1),(x+3,y+1),(x+1.5,y+3),(x-2,y+3),(x-3,y+1)],gold);ln(o(hip,x-1,y),o(hip,x+1,y),white)
   loc(sh,[(side*5,-5),(side*13,-5),(side*16,0),(side*13,6),(side*5,3)],gold);loc(sh,[(side*7,-3),(side*12,-3),(side*13,1),(side*11,4),(side*7,1)],black)
  # Giant olive fur arm follows back shoulder/elbow. Bone finger segments emerge at its tip.
  e=J['eb'];z=J['hb'];boost=pose.get('renji_claw',0);a=o(sh,-9,0);z=o(z,22*boost,3*boost);mid=mix(e,z,.55)
  vx,vy=z[0]-a[0],z[1]-a[1];L=max(1,math.hypot(vx,vy));nx,ny=-vy/L,vx/L
  def W(p,w):return o(p,nx*w,ny*w)
  poly([W(a,10),W(e,13),W(mid,12),W(z,8),o(z,1,5),W(z,-8),W(mid,-10),W(e,-12),W(a,-9)],green)
  poly([W(a,8),W(e,11),W(mid,9),W(z,7),z,mid,e,a],gs,False)
  for j in range(4):
   q=mix(a,z,.2+j*.17);loc(q,[(-5,-2),(-9,5),(-3,3),(-4,7),(2,1)],gh,False)
  for j in range(3):
   q=o(z,-4+j*4,0);loc(q,[(-2,-2),(2,-1),(3,4),(1,8),(-1,7),(-2,3)],gold)
 arm('f')
 if base:
  # Visible side opening of the wrapped shihakusho, with white lapel and black tattoo.
  poly([o(sh,4,-4),o(sh,9,-3),o(ch,11,0),o(ch,6,10),o(sh,2,1)],skin)
  poly([o(sh,2,-3),o(sh,4,-3),o(ch,7,7),o(ch,11,0),o(sh,9,-3),o(sh,11,-3),o(ch,12,2),o(ch,6,11)],white,False)
  ln(o(sh,6,0),o(ch,8,1),INK,2)
  ln(o(hip,-8,-1),o(hip,8,-1),grey,1)
 a=J['hf'];ang=math.radians(pose.get('sword_angle',165));L=pose.get('sword_len',52);vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
 def B(d,n=0):return o(a,vx*d+nx*n,vy*d+ny*n)
 if not base:
  # Hihiō's red fur and bone serpent skull, with the blade emerging from its jaw.
  loc(a,[(-9,-7),(-13,-2),(-8,1),(-12,6),(-6,4),(-7,9),(1,6),(6,3),(6,-4),(1,-8)],red);ln(o(a,-9,-3),o(a,-2,-5),rh,2)
  poly([B(-2,-5),B(7,-6),B(15,-3),B(17,0),B(13,4),B(5,5),B(-2,3)],white);poly([B(5,1),B(14,2),B(12,4),B(5,4)],gold,False);poly([B(6,-4),B(10,-3),B(8,-1)],INK);ln(B(7,-3),B(8,-3),gold)
 else:
  ln(B(-7),B(5),gd,4);ln(B(-6),B(4),gold,2);ln(B(5,-5),B(5,5),gold,3)
 start=15 if not base else 6;ext=pose.get('renji_extend',0)
 if ext>.05:
  # The fictional segmented blade extends along a curved arc; each piece retains a silver edge.
  last=B(start);n=9
  for i in range(n):
   d=start+(i+1)*(4+8*ext);q=B(d,math.sin((i+1)*.62)*ext*19);limb(last,q,2.7,3.4,fold,grey);loc(q,[(-1,-2),(3,-4),(2,0)],white,False);last=q
 else:
  poly([B(start,-3),B(L-9,-4),B(L+4,0),B(L-9,3),B(start,3)],(82,89,77));poly([B(start,-1),B(L-8,-2),B(L+4,0),B(L-9,3),B(start,3)],grey,False);ln(B(start,3),B(L+3,0),white,1)
  for j in range(3):
   d=start+7+j*7;poly([B(d,-3),B(d+4,-3),B(d+1,-1),B(d-1,-1)],white,False)
 if base:loc(a,[(-3,-3),(2,-3),(4,-1),(3,3),(-2,3),(-4,0)],skin)
 # True right-facing profile: one visible eye, angular forehead/nose silhouette.
 # Crown is compact and swept back into a tied, layered ponytail rather than a radial crown.
 loc(h,[(-12,-5),(-13,-12),(-8,-17),(-2,-19),(5,-17),(9,-13),(9,-6),(5,2),(-6,7),(-11,3)],red if not base else (142,46,62))
 loc(h,[(-6,-8),(1,-12),(6,-10),(8,-6),(8,-2),(9,1),(8,2),(8,4),(6,6),(3,10),(-2,8),(-5,4),(-8,0)],skin)
 loc(h,[(-7,-6),(-4,-3),(-3,3),(0,7),(3,10),(-2,8),(-5,4),(-8,0)],ss,False)
 loc(h,[(3,-7),(6,-6),(7,-2),(8,1),(7,2),(6,5),(3,7)],light,False)
 if base:
  loc(h,[(-12,-10),(-17,-15),(-23,-19),(-14,-18),(-15,-26),(-8,-21),(-7,-31),(-2,-23),(2,-27),(3,-21),(9,-23),(7,-17),(9,-12),(3,-14),(-5,-12)],(148,47,64))
  loc(h,[(-12,-13),(-16,-17),(-10,-17),(-11,-23),(-6,-19),(-5,-26),(-2,-20),(4,-20),(2,-17),(-5,-15)],(196,78,92),False)
  # Small tie and long face-framing lock joined to crown.
  loc(h,[(-12,-16),(-9,-18),(-7,-16),(-8,-13),(-11,-13)],(55,32,39))
  loc(h,[(-10,-8),(-7,-7),(-6,1),(-8,9),(-10,16),(-11,10),(-12,15),(-11,2)],(139,42,58))
  ln(o(h,-9,-5),o(h,-10,11),(195,72,87))
 else:
  loc(h,[(-10,-11),(-14,-16),(-10,-15),(-19,-23),(-7,-20),(-8,-30),(-1,-22),(4,-31),(5,-21),(12,-25),(9,-18),(16,-19),(9,-13),(10,-9)],red)
  ln(o(h,-8,-19),o(h,-4,-17),rh,1);ln(o(h,0,-23),o(h,0,-17),rh,1);ln(o(h,5,-25),o(h,4,-17),rd,1)
 loc(h,[(-11,-13),(-6,-15),(4,-14),(9,-11),(9,-6),(4,-7),(-7,-7),(-11,-8)],(34,34,39) if base else gold)
 if base:ln(o(h,-9,-12),o(h,5,-12),(62,62,70))
 else:
  for x in (-7,-2,3,7):ln(o(h,x,-13),o(h,x+1,-7),black,2)
  ln(o(h,-9,-10),o(h,8,-9),gd)
 # Only the near eye is drawn, angled in the direction of movement.
 ln(o(h,2,-4),o(h,7,-5),INK);ln(o(h,3,-2),o(h,7,-2),white);ln(o(h,6,-3),o(h,6,-1),INK)
 ln(o(h,5,4),o(h,8,4),(105,67,55));ln(o(h,-4,-2),o(h,-3,1),ss)
 return s

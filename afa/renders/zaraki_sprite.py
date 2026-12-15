"""Articulated Kenpachi sprite."""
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
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];wind=pose.get('coat_wind',0)*.65+pose.get('lean',0)*.18
 black=(28,29,29);shadow=(17,18,19);fold=(58,60,56);white=(238,237,219);grey=(154,160,150);skin=(222,177,140);ss=(156,111,89);light=(249,211,172);red=(156,36,48);rd=(91,23,39);rh=(218,66,75);gold=(208,189,126);gd=(132,114,72);green=(143,163,111);gs=(83,105,71);gh=(181,194,142)
 # Long uneven black spikes sweep behind the face.
 hair=(23,25,35);hh=(48,51,64);white=(236,235,221);grey=(151,156,153);skin=(218,170,132);ss=(153,103,81);light=(247,207,164)
 loc(h,[(-6,-17),(-15,-23),(-12,-15),(-25,-20),(-20,-11),(-34,-12),(-24,-5),(-32,2),(-23,2),(-30,13),(-18,9),(-25,23),(-13,15),(-14,28),(-6,19),(4,3),(7,-13)],hair)
 for a,z in [((-15,-18),(-10,-5)),((-27,-10),(-13,-3)),((-23,5),(-10,4)),((-18,15),(-8,8)),((-14,20),(-9,13))]:ln(o(h,*a),o(h,*z),hh)
 def leg(k):
  a,kn,ank=J['hj'+k],J['k'+k],J['a'+k];hem=mix(kn,ank,.91)
  limb(a,kn,10,13,black,shadow);limb(kn,hem,13,10,black,shadow);ln(o(a,3,3),o(kn,3,0),fold);ln(o(kn,3,1),o(hem,5,-1),fold)
  limb(hem,ank,4,3,white,grey);loc(ank,[(-5,-3),(3,-3),(7,0),(10,2),(10,4),(-5,4)],white);ln(o(ank,-4,3),o(ank,10,3),gd,2);ln(o(ank,0,-2),o(ank,5,2),INK)
 def arm(k):
  a=o(sh,6 if k=='f' else -6,0);e,z=J['e'+k],J['h'+k];cuff=mix(e,z,.57)
  limb(a,e,8,11,black,shadow);limb(e,cuff,11,9,black,shadow);limb(cuff,z,4,3.5,skin,ss);ln(o(e,-4,1),o(cuff,-3,1),fold)
  loc(z,[(-4,-3),(2,-4),(5,-1),(4,3),(-2,4),(-5,0)],skin)
 leg('b');arm('b');leg('f')
 # Open black shihakusho, exposed chest and white obi.
 poly([o(sh,-12,-3),o(sh,12,-3),o(ch,12,8),o(hip,11,5),o(hip,-11,5),o(ch,-12,8)],black)
 poly([o(sh,-4,-4),o(sh,7,-4),o(ch,8,6),o(hip,4,-8),o(ch,-3,9)],skin)
 for j in range(3):ln(o(ch,0,8+j*4),o(ch,5,10+j*4),ss)
 ln(o(ch,2,5),o(hip,3,-8),ss)
 loc(hip,[(-11,-3),(12,-3),(12,2),(-11,3)],white);loc(hip,[(-2,0),(4,0),(5,5),(0,7),(-4,4)],white)
 loc(hip,[(-2,4),(-5,12),(-2,14),(1,7),(4,13),(6,10),(3,4)],white)
 # Torn sleeveless captain haori follows the hips and flows behind the body.
 for side in (-1,1):
  top=o(sh,side*12,-4);waist=o(hip,side*12,0);hem=o(hip,side*21-wind,31)
  poly([top,o(sh,side*7,-3),o(hip,side*7,0),o(hem,-side*5,-3),o(hem,-side*2,3),o(hem,0,-2),o(hem,side*4,4),o(hem,side*8,-1),o(waist,side*4,1)],white)
  ln(top,waist,grey,2);ln(waist,o(hem,side*2,-5),grey,2)
  for j in range(3):loc(hem,[(side*j*3,-5),(side*j*3+1,-9),(side*j*3+2,-5)],INK,False)
 arm('f')
 # Long, weathered blade and cloth-wrapped handle.
 a=J['hf'];ang=math.radians(pose.get('sword_angle',-16));L=pose.get('sword_len',68);vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
 def B(d,n=0):return o(a,vx*d+nx*n,vy*d+ny*n)
 ln(B(-9),B(6),gd,5);ln(B(-9),B(6),white,3)
 for j in range(-8,6,3):ln(B(j,-1.5),B(j+2,1.5),grey)
 ln(B(6,-5),B(6,5),gold,3)
 poly([B(7,-2.5),B(26,-3),B(29,-1.5),B(31,-3),B(46,-3),B(49,-1.8),B(51,-3),B(L-6,-3),B(L+5,0),B(L-6,2),B(7,2)],(104,111,125));poly([B(7,0),B(L-6,-.4),B(L+5,0),B(L-6,2),B(7,2)],white,False)
 loc(a,[(-3,-3),(2,-3),(4,-1),(3,3),(-2,3),(-4,0)],skin)
 # Profile with narrow eye, angular face, scar and eye patch.
 loc(h,[(-9,-12),(-4,-15),(4,-14),(9,-10),(9,-4),(11,0),(9,2),(9,6),(4,11),(-3,9),(-7,5),(-9,-1)],skin)
 loc(h,[(-9,-8),(-5,-6),(-4,3),(0,8),(4,11),(-3,9),(-7,5),(-9,-1)],ss,False)
 loc(h,[(-10,-10),(-13,-17),(-18,-25),(-9,-20),(-10,-29),(-4,-21),(0,-30),(3,-21),(9,-27),(7,-18),(14,-21),(10,-14),(11,-8),(5,-11),(0,-8),(-4,-11),(-7,3)],hair)
 for a,z in [((-8,-20),(-3,-14)),((0,-22),(1,-13)),((7,-19),(5,-12))]:ln(o(h,*a),o(h,*z),hh)
 ln(o(h,-6,-5),o(h,8,-4),INK,2);loc(h,[(4,-6),(9,-6),(9,-2),(5,-1),(3,-3)],(24,24,30));ln(o(h,4,4),o(h,8,3),(89,51,43));ln(o(h,1,-1),o(h,0,6),ss)
 return s

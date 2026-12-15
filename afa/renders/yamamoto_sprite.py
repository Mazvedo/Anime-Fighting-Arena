"""Articulated Yamamoto sprite, with alternate Bankai clothing."""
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
 bankai=pose.get('yamamoto_bankai',False)
 greybeard=(233,232,222);beardshadow=(152,153,153);purple=(79,47,104)
 def leg(k):
  a,kn,ank=J['hj'+k],J['k'+k],J['a'+k];hem=mix(kn,ank,.91)
  limb(a,kn,10,13,black,shadow);limb(kn,hem,13,10,black,shadow);ln(o(a,3,3),o(kn,3,0),fold);ln(o(kn,3,1),o(hem,5,-1),fold)
  limb(hem,ank,4,3,white,grey);loc(ank,[(-5,-3),(3,-3),(7,0),(10,2),(10,4),(-5,4)],white);ln(o(ank,-4,3),o(ank,10,3),gd,2);ln(o(ank,0,-2),o(ank,5,2),INK)
 def arm(k):
  a=o(sh,6 if k=='f' else -6,0);e,z=J['e'+k],J['h'+k];cuff=mix(e,z,.57)
  limb(a,e,7 if bankai else 8,5.5 if bankai else 11,skin if bankai else black,ss if bankai else shadow);limb(e,cuff,5 if bankai else 11,4 if bankai else 9,skin if bankai else black,ss if bankai else shadow);limb(cuff,z,4,3.5,skin,ss);ln(o(e,-4,1),o(cuff,-3,1),ss if bankai else fold)
  if bankai:
   q=mix(a,e,.48);ln(o(q,2,-1),o(e,1,-2),ss);ln(o(cuff,1,0),o(z,0,-2),light)
  loc(z,[(-4,-3),(2,-4),(5,-1),(4,3),(-2,4),(-5,0)],skin)
 if bankai:
  # Loose white waist fabric trails behind, never covering the shoulders.
  loc(hip,[(-7,-3),(-23,-6-wind*.25),(-38,-15-wind*.5),(-32,0),(-45,8-wind*.3),(-24,12),(-10,5)],white)
  loc(hip,[(-8,0),(-22,-2),(-35,-9-wind*.35),(-25,4),(-42,8-wind*.3),(-24,9)],grey,False)
 leg('b');arm('b');leg('f')
 # Broad hakama silhouette, with folds that follow the leg joints.
 for side,k in ((-1,'b'),(1,'f')):
  kn=J['k'+k];an=J['a'+k];poly([o(hip,side*9,1),o(kn,side*12,0),o(an,side*11,-4),o(an,-side*5,-4),o(kn,-side*7,0),o(hip,-side*3,0)],black);ln(o(hip,side*5,3),o(kn,side*5,1),fold);ln(o(kn,side*5,1),o(an,side*5,-6),fold)
 # Open black shihakusho, exposed chest and white obi.
 if bankai:
  # Bare, broad torso; anatomical shading follows the animated shoulder/hip.
  poly([o(sh,-15,-4),o(sh,-9,-7),o(sh,9,-7),o(sh,15,-3),o(ch,14,8),o(hip,10,-3),o(hip,9,4),o(hip,-10,4),o(ch,-14,8)],skin)
  poly([o(sh,-15,-4),o(sh,-8,-4),o(ch,-6,8),o(hip,-5,-4),o(hip,-10,4),o(ch,-14,8)],ss,False)
  poly([o(sh,1,-4),o(sh,10,-4),o(ch,11,5),o(ch,4,8),o(ch,1,5)],light,False)
  # Pectorals, central abdomen and subtle definition; no shirt or lapels.
  ln(o(ch,-8,5),o(ch,0,8),ss);ln(o(ch,0,8),o(ch,11,5),ss)
  ln(o(ch,2,1),o(hip,3,-5),ss)
  for t in (.42,.63,.82):
   q=mix(ch,hip,t);ln(o(q,-6,0),o(q,1,1),ss);ln(o(q,4,1),o(q,9,-1),ss)
  ln(o(sh,11,-4),o(ch,12,3),light)
 else:
  poly([o(sh,-12,-3),o(sh,12,-3),o(ch,12,8),o(hip,11,5),o(hip,-11,5),o(ch,-12,8)],black)
  poly([o(sh,-4,-4),o(sh,7,-4),o(ch,8,6),o(hip,4,-8),o(ch,-3,9)],skin)
  ln(o(sh,-6,-3),o(hip,2,-6),grey,2);ln(o(sh,8,-3),o(hip,2,-6),white,1)
  ln(o(ch,2,5),o(hip,3,-8),ss)
 loc(hip,[(-11,-3),(12,-3),(12,2),(-11,3)],white);loc(hip,[(-2,0),(4,0),(5,5),(0,7),(-4,4)],white)
 loc(hip,[(-2,4),(-5,12),(-2,14),(1,7),(4,13),(6,10),(3,4)],white)
 # White captain haori with purple lining, removed during Bankai.
 for side in (() if bankai else (-1,1)):
  top=o(sh,side*15,-4);waist=o(hip,side*12,0);hem=o(hip,side*25-wind,37)
  poly([top,o(sh,side*7,-3),o(hip,side*7,0),o(hem,-side*5,-3),o(hem,-side*2,3),o(hem,0,-2),o(hem,side*4,4),o(hem,side*8,-1),o(waist,side*4,1)],white)
  poly([o(sh,side*15,-3),o(sh,side*21,3),o(hip,side*19-wind,8),o(hip,side*10,4)],purple);poly([o(sh,side*15,-4),o(sh,side*22,3),o(hip,side*22-wind,9),o(hip,side*15,1),o(sh,side*6,-5)],white)
  ln(top,waist,grey,2);ln(waist,o(hem,side*2,-5),grey,2)
  for j in range(3):loc(hem,[(side*j*3,-5),(side*j*3+1,-9),(side*j*3+2,-5)],INK,False)
 arm('f')
 # Long, weathered blade and cloth-wrapped handle.
 a=J['hf'];ang=math.radians(pose.get('sword_angle',-16));L=pose.get('sword_len',68);vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
 def B(d,n=0):return o(a,vx*d+nx*n,vy*d+ny*n)
 ln(B(-9),B(6),gd,5);ln(B(-9),B(6),white,3)
 for j in range(-8,6,3):ln(B(j,-1.5),B(j+2,1.5),grey)
 ln(B(6,-5),B(6,5),gold,3)
 poly([B(7,-2.5),B(26,-3),B(29,-1.5),B(31,-3),B(46,-3),B(49,-1.8),B(51,-3),B(L-6,-3),B(L+5,0),B(L-6,2),B(7,2)],(45,40,39) if bankai else (119,126,138));poly([B(7,0),B(L-6,-.4),B(L+5,0),B(L-6,2),B(7,2)],(74,61,49) if bankai else white,False)
 loc(a,[(-3,-3),(2,-3),(4,-1),(3,3),(-2,3),(-4,0)],skin)
 # Bald head, aged brow and long tied white beard.
 loc(h,[(-9,-10),(-8,-16),(-3,-20),(4,-20),(9,-15),(10,-8),(9,-3),(12,0),(9,3),(8,7),(2,10),(-5,6),(-9,0)],skin)
 loc(h,[(-9,-10),(-6,-13),(-5,2),(2,10),(-5,6),(-9,0)],ss,False)
 for yy in (-13,-10,-7):ln(o(h,-3,yy),o(h,7,yy+1),ss)
 ln(o(h,0,-19),o(h,7,-10),ss);ln(o(h,7,-18),o(h,1,-11),ss)
 loc(h,[(0,-5),(8,-6),(9,-3),(2,-2)],greybeard);ln(o(h,4,-2),o(h,9,-2),INK)
 if bankai:
  # Beard flows behind the chest like the reference; ties follow its curve.
  sweep=19+max(-3,min(9,wind*.35))
  def beardpt(x,y):return o(h,x*.82-sweep*min(1.7,max(0,y-5)/27),y*.74)
  def beardpoly(pts,c,e=True):poly([beardpt(*q) for q in pts],c,e)
  beardpoly([(-2,3),(-8,5),(-12,17),(-10,30),(-8,45),(-3,57),(2,61),(8,49),(11,31),(11,12),(8,4),(5,1),(2,7)],greybeard)
  beardpoly([(-8,6),(-11,18),(-8,38),(-3,55),(-4,28),(1,8)],beardshadow,False)
  beardpoly([(4,4),(10,11),(9,30),(5,49),(2,59),(4,24)],(183,185,182),False)
  for yy in (20,32,44):
   ln(beardpt(-7,yy),beardpt(8,yy+9),purple,2);ln(beardpt(9,yy),beardpt(-6,yy+9),purple,2)
 else:
  loc(h,[(-2,3),(-8,5),(-12,17),(-9,36),(-3,52-wind*.14),(3,61-wind*.2),(9,49),(13,27),(11,11),(8,4),(5,1),(2,7)],greybeard)
  loc(h,[(-8,6),(-10,20),(-5,40),(-1,50),(-2,16),(2,7)],beardshadow,False)
  loc(h,[(4,4),(10,11),(11,29),(6,48),(3,59),(6,25)],(183,185,182),False)
  for yy in (22,34,46):
   ln(o(h,-6,yy),o(h,9,yy+9),purple,2);ln(o(h,9,yy),o(h,-5,yy+9),purple,2)
 loc(h,[(3,0),(-4,3),(-7,12),(-3,10),(3,5),(7,9),(12,13),(10,5),(7,1)],greybeard)
 # Animated orange flame at the sword tip, kept separate from the blade.
 power=pose.get('yamamoto_flame',.25)
 if power>0 and not bankai:
  tip=B(L,0);r=5+power*9;phase=pose.get('coat_wind',0)*.32
  for c,f in (((226,71,7),1),((255,151,10),.78),((255,235,105),.48),((255,255,223),.25)):
   pts=[o(tip,-r*f,1),o(tip,-r*.7*f,-r*.8*f),o(tip,-r*.2*f,-r*f*(1.5+.15*math.sin(phase))),o(tip,r*.2*f,-r*.7*f),o(tip,r*.55*f,-r*1.9*f),o(tip,r*f,-r*.4*f),o(tip,r*.7*f,3)]
   poly(pts,c,False)
 return s

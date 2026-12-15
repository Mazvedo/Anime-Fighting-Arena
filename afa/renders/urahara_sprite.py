"""Original articulated pixel-scale Urahara rig: striped bucket hat, loose green kimono, black haori and Benihime."""
import math,pygame
INK=(19,24,23)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
 b=rig.get('scale',1.0);dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 def T(p):return round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def o(p,x,y):return p[0]+x,p[1]+y
 def poly(pts,c,e=True):
  pts=[T(p) for p in pts];pygame.draw.polygon(s,c,pts)
  if e:pygame.draw.lines(s,INK,True,pts,max(1,round(scale)))
 def loc(p,pts,c,e=True):poly([o(p,*q) for q in pts],c,e)
 def ln(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*scale)))
 def mix(a,z,t):return a[0]+(z[0]-a[0])*t,a[1]+(z[1]-a[1])*t
 def limb(a,z,w1,w2,c,shade):
  vx,vy=z[0]-a[0],z[1]-a[1];L=max(.1,math.hypot(vx,vy));nx,ny=-vy/L,vx/L
  p,q,r,u=o(a,nx*w1,ny*w1),o(z,nx*w2,ny*w2),o(z,-nx*w2,-ny*w2),o(a,-nx*w1,-ny*w1)
  poly([p,q,r,u],c);poly([p,q,z,a],shade,False)
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];wind=pose.get('coat_wind',0)+max(0,pose['lean'])*.3
 green=(78,103,85); gs=(44,65,54);gh=(117,142,118);coat=(42,44,40);cs=(24,27,25);cl=(68,70,61);skin=(238,199,169);ss=(178,126,101);hl=(255,224,193);hair=(211,195,148);hs=(151,136,98);white=(239,241,221)
 # Rear haori panels ripple behind the legs and sleeve.
 for side in (-1,1):
  a=o(sh,side*9,1);m=o(hip,side*12-wind*.35,4);z=o(hip,side*19-wind*.95,31+side*3)
  poly([a,o(a,side*4,6),o(m,side*6,4),o(z,side*8,-2),o(z,side*3,5),o(z,-side*5,4),o(m,-side*5,1)],coat)
  poly([a,m,o(z,-side*5,4),o(z,side*2,1),o(m,side*2,3)],cs,False)
  ln(o(m,side*4,1),o(z,side*3,1),cl,1)
  loc(z,[(-5,0),(-2,-7),(1,1),(4,-5),(6,1),(2,4),(-3,4)],white)
 def leg(k):
  a,kn,ank,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k];hem=mix(kn,ank,.72)
  limb(a,kn,7,6.3,green,gs);limb(kn,hem,6.5,5.4,green,gs);limb(hem,ank,3.5,2.6,skin,ss)
  ln(o(a,3,2),o(kn,3,-1),gh,1.4);ln(o(kn,-1,0),o(hem,3,0),gh,1)
  loc(ank,[(-4,-2),(3,-3),(5,0),(9,2),(9,3),(-4,3)],skin);loc(ank,[(-5,3),(10,3),(10,5),(7,6),(-5,5)],(170,139,97));ln(o(ank,-2,-1),o(ank,4,3),(43,42,37),1.6);ln(o(ank,4,3),o(ank,7,0),(43,42,37),1.4)
 def arm(k):
  a=o(sh,4 if k=='f' else -5,0);e,z=J['e'+k],J['h'+k];cuff=mix(e,z,.43)
  limb(a,e,7.1,8.1,coat,cs);limb(e,cuff,8.1,7.1,coat,cs);limb(cuff,z,3.2,2.6,skin,ss)
  ln(o(e,-3,-2),o(cuff,-4,0),cl,1.3);ln(o(cuff,-4,-1),o(cuff,4,1),green,2)
  loc(z,[(-3,-2),(1,-3),(4,-1),(3,3),(-2,3),(-4,0)],skin)
 leg('b');arm('b');leg('f')
 poly([o(sh,-8,-2),o(sh,8,-2),o(ch,9,6),o(hip,9,4),o(hip,-10,4),o(ch,-9,5)],green)
 poly([o(sh,-7,0),o(ch,-4,5),o(hip,-3,4),o(hip,-10,4),o(ch,-8,5)],gs,False)
 poly([o(h,-3,5),o(h,4,5),o(sh,5,1),o(ch,3,9),o(ch,-2,4),o(sh,-4,0)],skin)
 poly([o(sh,-8,-1),o(sh,-4,0),o(ch,3,9),o(hip,2,0),o(ch,-1,1)],gh)
 poly([o(sh,8,-1),o(sh,5,0),o(ch,2,8),o(hip,-1,0),o(ch,6,1)],gs)
 for side in (-1,1):
  poly([o(sh,side*9,-2),o(sh,side*5,0),o(ch,side*7,7),o(hip,side*11,10),o(hip,side*14,5),o(ch,side*10,4)],coat)
  ln(o(sh,side*6,1),o(ch,side*7,6),cl,1)
 loc(hip,[(-9,-2),(8,-2),(9,2),(-9,3)],gs);loc(hip,[(-3,0),(2,-1),(4,2),(0,4),(-4,3)],green)
 ln(o(hip,1,2),o(hip,4,10),gs,2);ln(o(hip,-1,2),o(hip,-4,9),gs,2)
 arm('f')
 # Benihime cane in idle; a silver blade and crimson tassel during attacks.
 a=J['hf'];ang=math.radians(pose.get('sword_angle',78));L=pose.get('sword_len',49);vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
 def B(d,n=0):return o(a,vx*d+nx*n,vy*d+ny*n)
 ln(B(-9),B(5),INK,4);ln(B(-8),B(3),(94,84,62),2.6)
 if pose.get('ura_draw',False):
  poly([B(3,-4),B(6,-4),B(7,3),B(3,4)],(116,49,44));poly([B(7,-1.8),B(L-6,-1.8),B(L,0),B(L-4,1.4),B(7,1.4)],(170,192,187));ln(B(8,-1),B(L-4,-1),white,1)
  poly([B(-8),B(-15,3),B(-18,8),B(-12,9),B(-7,3)],(153,26,47));ln(B(-14,4),B(-16,8),(226,76,83),1)
 else:ln(B(2),B(min(L,38)),(49,50,45),3);ln(B(3,-.7),B(min(L,38),-.7),(116,113,91),1)
 loc(a,[(-3,-2),(1,-3),(4,-1),(3,3),(-2,3),(-4,0)],skin)
 # Three-quarter profile, tousled blond side locks and deep shadow from hat.
 loc(h,[(-10,-7),(-13,1),(-15,5),(-10,4),(-12,9),(-5,7),(0,8),(8,5),(12,4),(9,-9)],hair)
 loc(h,[(-8,-6),(-3,-9),(5,-8),(8,-4),(9,0),(7,4),(3,8),(0,9),(-5,6),(-8,2)],skin)
 loc(h,[(-8,-3),(-4,0),(-2,5),(0,9),(-5,6),(-8,2)],ss,False);loc(h,[(0,-3),(5,-3),(7,2),(4,6),(1,7)],hl,False)
 loc(h,[(-11,-7),(-6,-10),(0,-8),(-2,-1),(-7,2),(-9,7),(-12,4)],hair);loc(h,[(7,-9),(11,-7),(12,0),(9,3),(7,-2)],hair)
 ln(o(h,-9,-4),o(h,-11,3),hs,1);ln(o(h,1,5),o(h,6,5),(98,68,52),1);ln(o(h,2,3),o(h,6,4),(139,105,78),1)
 loc(h,[(-8,-3),(9,-3),(8,3),(2,4),(-5,2)],(104,97,78),False);ln(o(h,2,2),o(h,7,2),INK,1)
 if not pose.get('ura_bankai',False):
  # Green-and-cream bucket hat: alternating tapered panels and floppy brim.
  loc(h,[(-9,-5),(-7,-17),(-3,-20),(5,-20),(9,-17),(11,-5)],(53,83,72))
  for q in [((-6,-17),(-3,-19),(-2,-5),(-5,-5)),((1,-20),(4,-20),(6,-5),(3,-5)),((7,-18),(9,-16),(10,-5),(8,-5))]:loc(h,q,white,False)
  loc(h,[(-10,-7),(-15,-1),(-9,0),(1,-3),(10,0),(16,-1),(11,-7)],(62,93,80));loc(h,[(-12,-3),(-8,-4),(-6,-1),(-10,-1)],white,False);loc(h,[(1,-6),(4,-6),(9,-1),(5,-2)],white,False);ln(o(h,-14,-1),o(h,-5,-2),white,1);ln(o(h,7,-2),o(h,15,-1),white,1)
 else:loc(h,[(-11,-6),(-10,-14),(-5,-16),(0,-14),(4,-16),(9,-12),(11,-6),(7,-7),(5,-3),(2,-8),(-3,-5),(-6,0),(-7,-6)],hair)
 return s

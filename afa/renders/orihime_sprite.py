"""Original game rig: long copper hair, white uniform, mint trim, floral clips."""
import math,pygame
INK=(52,43,41)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
 b=rig.get('scale',1.);dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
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
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];w=pose.get('hair_wind',max(0,pose['lean'])*.5)
 hair=(188,94,48);hs=(128,60,36);hm=(218,126,65);hh=(242,163,91);skin=(246,205,176);ss=(199,145,120);hl=(255,230,208);white=(247,248,245);gray=(174,185,190);mid=(216,223,224);mint=(130,190,167);ms=(70,128,112)
 # Continuous hair silhouette from crown to the moving ends. Internal locks have no dividing outline at the roots.
 root=o(h,-9,-8);tail=o(sh,-22-w*.85,32);tip=o(sh,-30-w*.95,28)
 poly([o(h,2,-13),o(h,-8,-14),o(h,-13,-7),o(h,-13,3),o(sh,-15-w*.3,8),o(sh,-20-w*.55,19),o(tip,-6,2),o(tip,-4,8),o(tail,-3,8),o(tail,5,3),o(sh,-8-w*.3,13),o(sh,-6,3),o(h,3,1)],hair)
 poly([o(h,-10,-5),o(h,-11,3),o(sh,-17-w*.4,11),o(sh,-23-w*.65,23),o(tip,-2,6),o(tail,0,6),o(sh,-12-w*.4,17),o(sh,-8,5)],hs,False)
 poly([o(h,-9,-9),o(h,-12,-4),o(h,-10,4),o(sh,-12-w*.3,10),o(sh,-17-w*.55,21),o(tip,-1,5),o(tail,-3,1),o(sh,-12-w*.4,15),o(h,-5,2)],hm,False)
 ln(o(h,-10,-4),o(sh,-12-w*.3,10),hh,1);ln(o(sh,-12-w*.3,10),o(sh,-18-w*.55,23),hm,1)
 ln(o(sh,-18-w*.55,23),o(tip,-1,5),hh,1)
 def leg(k):
  a,kn,ank=J['hj'+k],J['k'+k],J['a'+k];limb(a,kn,7,8,white,mid);limb(kn,ank,8,9,white,gray)
  ln(o(kn,2,-3),o(ank,4,-2),mid,2);loc(ank,[(-7,-3),(6,-3),(10,1),(10,4),(-7,4)],(62,66,70));loc(ank,[(-7,-4),(7,-4),(10,0),(10,2),(-7,2)],white)
 def arm(k):
  a=o(sh,5 if k=='f' else -5,0);e,z=J['e'+k],J['h'+k];cuff=mix(e,z,.64)
  limb(a,e,6.8,4.8,white,mid);limb(e,cuff,4.9,4.6,white,gray);limb(cuff,z,3.1,2.8,skin,ss)
  q=mix(e,z,.50);limb(q,cuff,5.3,5.3,mint,ms)
  loc(z,[(-3,-3),(1,-4),(4,-2),(5,0),(3,3),(-2,3),(-4,1)],skin);ln(o(z,2,-2),o(z,3,1),ss,1)
 leg('b');arm('b');leg('f')
 # White uniform, high collar and broad pointed shoulder panels.
 poly([o(sh,-9,-4),o(sh,9,-4),o(ch,8,7),o(hip,11,3),o(hip,6,8),o(hip,-10,4),o(ch,-9,7)],white)
 poly([o(sh,-9,-3),o(ch,-6,5),o(hip,-3,3),o(hip,-10,4),o(ch,-9,7)],mid,False)
 poly([o(sh,-9,-4),o(sh,-14,-8),o(sh,-13,1),o(ch,-10,5),o(sh,-6,0)],white)
 poly([o(sh,7,-3),o(sh,12,-8),o(sh,13,1),o(ch,9,4),o(sh,5,0)],white)
 poly([o(h,-4,5),o(h,4,5),o(sh,5,-1),o(sh,1,3),o(sh,-5,0)],mint)
 ln(o(sh,2,2),o(hip,3,2),gray,1);ln(o(ch,-5,2),o(hip,-5,1),gray,1);ln(o(ch,6,1),o(hip,6,2),mid,1)
 loc(hip,[(-10,-1),(-2,2),(4,4),(10,0),(11,5),(4,9),(-3,6),(-10,4)],(34,36,39));arm('f')
 # Side-parted hair, softly rounded jaw, defined eyes and lashes.
 loc(h,[(-11,-9),(-7,-14),(1,-15),(8,-11),(11,-5),(10,4),(7,9),(-4,9),(-11,5),(-13,1)],hair,False)
 loc(h,[(-6,-6),(0,-11),(6,-9),(9,-5),(10,0),(8,5),(4,9),(0,9),(-5,5),(-7,1)],skin)
 loc(h,[(-6,-3),(-3,0),(-2,6),(0,9),(-5,5),(-7,1)],ss,False)
 loc(h,[(1,-6),(6,-7),(8,-2),(7,2),(3,5),(1,3)],hl,False)
 loc(h,[(-12,-9),(-8,-14),(0,-15),(6,-12),(2,-9),(-1,-5),(-5,1),(-8,6),(-11,9),(-11,3)],hm,False);ln(o(h,-8,-14),o(h,0,-15),INK,1);ln(o(h,0,-15),o(h,6,-12),INK,1);ln(o(h,6,-12),o(h,2,-9),hs,1);ln(o(h,2,-9),o(h,-5,1),hs,1)
 loc(h,[(5,-12),(9,-9),(11,-4),(10,3),(7,8),(8,-2),(6,-6)],hair)
 ln(o(h,-8,-9),o(h,-4,-12),hh,1);ln(o(h,-7,-7),o(h,-3,-10),hh,1)
 # Smaller rounded eyes, relaxed brows, and a slight upward smile.
 loc(h,[(0,-2),(3,-3),(5,-2),(5,0),(2,1),(0,0)],white,False)
 loc(h,[(2,-2),(4,-2),(4,0),(2,0)],(101,79,57),False)
 ln(o(h,0,-2),o(h,3,-3),INK,1);ln(o(h,3,-3),o(h,5,-2),INK,1)
 ln(o(h,0,-5),o(h,2,-5),hs,1);ln(o(h,2,-5),o(h,4,-5),hs,1)
 loc(h,[(7,-2),(9,-2),(9,0),(7,0)],white,False);ln(o(h,8,-2),o(h,8,-1),(101,79,57),1)
 ln(o(h,7,-2),o(h,9,-2),INK,1)
 ln(o(h,4,5),o(h,6,5),(145,84,70),1);ln(o(h,6,5),o(h,7,4),(145,84,70),1)
 # Six-petal turquoise hairpin.
 for i in range(6):
  a=i*math.tau/6;ln(o(h,-6,-6),o(h,-6+math.cos(a)*2.6,-6+math.sin(a)*2.6),mint,1)
 ln(o(h,-6,-6),o(h,-6,-6),white,1)
 return s

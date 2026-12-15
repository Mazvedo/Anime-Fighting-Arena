"""Ichigo Fullbring Bankai: layered robe, angular hair, animated sword and coat."""
import pygame,math
INK=(24,16,30)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 # Match Aizen: draw crisp outlined color planes directly at native game resolution.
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
 skin=(244,198,162);ss=(184,129,102);light=(255,221,187);cloth=(37,40,50);cs=(17,19,28);hi=(69,75,88);white=(242,245,250);gray=(166,177,192);hair=(244,143,34);hs=(178,80,21);hl=(255,190,76)
 tybw=rig.get('ichigo_tybw_rework',False)
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];wind=pose.get('coat_wind',0);wind+=abs(pose.get('lean',0))*.18
 # Long split robe panels, with a clearly readable burgundy lining and pale piping.
 for j in range(0 if tybw else 2):
  a=off(hip,-6+j*4,1);end=off(hip,-24-wind*(.9+j*.2)+j*6,32+j*6)
  pts=[a,off(hip,-10-wind*.45,13),off(end,-9,-4),off(end,-6,3),off(end,-2,-1),off(end,2,5),off(end,6,-3),off(hip,5+j*2,14)]
  poly(pts,cloth);poly([off(hip,-6+j*4,8),off(end,-5,0),off(end,-2,-1),off(end,2,4),off(end,6,-3),off(hip,1+j*2,18)],(119,33,40),False)
  poly([a,off(hip,-4,10),off(end,-5,-2),off(end,-9,-4),off(hip,-10-wind*.45,13)],hi,False)
  ln(off(hip,-7+j*3,3),off(end,-8,-3),gray,1)
 def leg(k):
  a,m,z,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k];mid=mix(m,z,.84)
  limb(a,m,8.1,9.5,cloth,cs);limb(m,mid,9.5,11.0,cloth,cs);poly([off(a,2,2),off(m,4,0),off(mid,5,-1),off(mid,1,0),off(m,0,2)],hi,False);ln(off(m,-4,1),off(mid,-4,0),hi,1.3)
  limb(mid,z,4,3.4,white,gray);poly([off(z,-4,-3),off(z,3,-3),off(toe,5,-1),off(toe,5,2),off(z,-4,3)],white);ln(off(z,-4,3),off(toe,5,2),cs,1.4);ln(off(z,1,-1),off(toe,1,1),gray,1)
 def arm(k):
  e,hand=J['e'+k],J['h'+k];a=off(sh,3 if k=='f' else -4,1)
  if tybw:
   limb(a,e,7.2,8.0,cloth,cs);limb(e,mix(e,hand,.53),8.0,5.4,cloth,cs);limb(mix(e,hand,.53),hand,3.3,2.6,skin,ss);ln(mix(e,hand,.84),mix(e,hand,.96),cs,4);ln(mix(a,e,.18),mix(a,e,.60),hi,1.4)
   local(hand,[(-3,-3),(2,-3),(4,-1),(3,3),(-1,4),(-4,1)],skin);return
  limb(a,e,5.8,4.4,cloth,cs);limb(e,hand,4.5,3.3,cloth,cs);ln(mix(a,e,.16),mix(a,e,.62),hi,1.4)
  for t0,t1 in ((.25,.66),(.66,.25)):
   p,q=mix(e,hand,t0),mix(e,hand,t1);ln(off(p,-2.8,0),off(q,2.8,0),white,1.7)
  local(hand,[(-3,-3),(2,-3),(4,-1),(3,3),(-1,4),(-4,1)],cs)
 leg('b');arm('b')
 if tybw:
  # Far shoulder: a compact glimpse beyond the collar, behind the torso.
  local(sh,[(-8,-5),(-13,-4),(-17,0),(-16,5),(-12,8),(-7,4)],gray)
  for j in range(2):
   local(sh,[(-10,-4+j*5),(-14,-3+j*5),(-15,0+j*5),(-12,1+j*5),(-9,-1+j*5)],(124,31,49))
   ln(off(sh,-14,-3+j*5),off(sh,-10,-4+j*5),white,1.5)
 if tybw:
  a=J['hb'];ang=math.radians(pose.get('sword_b_angle',-50.));v=(math.cos(ang),math.sin(ang));n=(-v[1],v[0])
  def B(d,k=0):return off(a,v[0]*d+n[0]*k,v[1]*d+n[1]*k)
  ln(B(-11),B(4),INK,4);ln(B(-10),B(2),white,2.5)
  for j in range(4):ln(B(-10+j*3,-1),B(-8+j*3,1),cs,1)
  poly([B(3,-3),B(9,-4.2),B(29,-3.5),B(35,-.3),B(29,3),B(4,2.5)],cs)
  poly([B(5,-2.5),B(28,-2.6),B(34,-.3),B(27,-.5),B(5,.1)],hi,False);ln(B(6,-2.8),B(28,-2.8),gray,1)
 leg('f')
 # Hakama and long coat front panels, following the knee and ankle positions.
 for k in ('b','f'):
  kn,ank=J['k'+k],J['a'+k];side=1 if k=='f' else -1
  hem=mix(kn,ank,.79);wa=off(hip,side*5,0)
  poly([off(wa,-5,-1),off(wa,5,0),off(kn,10,0),off(hem,11,0),off(hem,5,2),off(hem,-1,1),off(hem,-9,0),off(kn,-9,0)],cloth)
  poly([off(wa,-4,0),off(kn,-4,0),off(hem,-5,1),off(hem,-9,0),off(kn,-9,0)],cs,False)
  poly([off(wa,2,1),off(kn,5,1),off(hem,7,0),off(hem,3,1),off(kn,2,2)],hi,False)
  if k=='f' and not tybw:ln(off(wa,5,2),off(kn,9,2),gray,1);ln(off(kn,9,2),off(hem,10,0),white,1)

 # Fitted upper robe with the same dark outline and clean cel-shading as Aizen.
 poly([off(h,-4,5),off(h,3,6),off(sh,4,2),off(sh,-4,2)],skin,False)
 poly([off(sh,-10,-3),off(sh,10,-2),off(ch,11,5),off(hip,9,3),off(hip,-9,3),off(ch,-11,5)],cloth)
 poly([off(sh,-10,-2),off(ch,-5,5),off(hip,-4,3),off(hip,-9,3),off(ch,-11,5)],cs,False)
 poly([off(sh,8,-1),off(ch,10,5),off(hip,8,1),off(ch,6,4)],hi,False)
 if tybw:
  # Large white X harness, open V neckline and red segmented shoulder plate.
  poly([off(sh,-3,-4),off(sh,5,-4),off(ch,2,9)],skin,False)
  for side in (-1,1):
   a=off(sh,side*8,-4);m=off(ch,side*2,6);z=off(hip,-side*9,0)
   poly([off(a,-2.5,0),off(a,2.5,0),off(m,3,1),off(z,2,2),off(z,-2,0),off(m,-3,1)],white)
   ln(off(a,1,1),off(m,1,5),gray,1)
  local(hip,[(-10,-2),(10,-2),(10,3),(-10,3)],white)
  for side in (-1,1):
   kn,ank=J['k'+('f' if side==1 else 'b')],J['a'+('f' if side==1 else 'b')];end=mix(kn,ank,.68);end=off(end,side*10-wind*.25,0)
   poly([off(hip,side*2,1),off(hip,side*10,2),off(kn,side*11,-2),off(end,side*3,3),off(end,-side*2,-1),off(kn,side*4,1)],white)
   poly([off(hip,side*7,3),off(kn,side*8,0),off(end,side*3,3),off(end,0,0),off(kn,side*4,1)],gray,False)
  local(hip,[(-3,-1),(3,-1),(4,4),(0,6),(-3,3)],white)
 else:
  # V opening and a visible white inset, broken up by dark X straps.
  poly([off(sh,-3,-2),off(sh,5,-1),off(ch,2,8)],skin,False)
  a=off(ch,1,3);z=off(hip,1,-1)
  poly([off(a,-4,0),off(a,4,0),off(z,4,0),off(z,-4,0)],white,False)
  for i in range(3):
   v0=mix(a,z,i/3);v1=mix(a,z,(i+1)/3)
   ln(off(v0,-4,0),off(v1,4,0),cs,2.1);ln(off(v0,4,0),off(v1,-4,0),cs,2.1)
  ln(off(sh,-8,-1),off(ch,-4,6),hi,1.3);ln(off(ch,-6,8),off(hip,-5,-1),hi,1.1)
  local(hip,[(-10,-1),(9,-1),(9,3),(-10,3)],white);ln(off(hip,-8,1),off(hip,8,1),gray,1)
  local(hip,[(-2,0),(3,0),(4,4),(1,6),(-3,3)],gray)
  local(hip,[(-1,3),(2,4),(-2,14),(-6,12)],white);local(hip,[(2,4),(5,3),(9,12),(5,14)],white)
 arm('f')
 if tybw:
  # Near shoulder: draw AFTER the sleeve so the segmented plate stays visible.
  # Ivory rim, three dark crimson plates, and clean curved white separators.
  local(sh,[(4,-5),(9,-6),(14,-4),(17,0),(18,5),(15,10),(10,11),(5,7),(3,1)],white)
  local(sh,[(5,-3.8),(9,-4.6),(13,-3),(15,-.5),(12,1),(8,0),(4,-1)],(117,26,43))
  local(sh,[(5,.7),(9,2),(13,2.5),(16,1),(17,4.4),(14,6.5),(9,5.7),(5,4)],(144,35,53))
  local(sh,[(6,5.7),(10,7.1),(14,7.6),(16,6.7),(14,9.1),(10,9.5),(7,8)],(111,24,39))
  for j in range(3):
   y=-3+j*4.7
   ln(off(sh,7,y),off(sh,10,y+1.8),(194,76,87),1.2)
   ln(off(sh,11,y+.5),off(sh,13,y+1.7),(76,16,30),1)
  ln(off(sh,4,-4),off(sh,8,-5),gray,1)
 # Tensa Zangetsu: long, almost straight black blade, subtle tip bevel,
 # compact angular guard and a visible handle seated inside the hand.
 a=J['hf'];ang=math.radians(pose.get('sword_angle',12.));vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
 L=pose.get('sword_len',55.) or 55.
 def along(d,k=0):return off(a,vx*d+nx*k,vy*d+ny*k)
 # Tang and grip behind the fingers. Guard is deliberately narrow.
 ln(along(-9),along(4),INK,4.2);ln(along(-8),along(3),white if tybw else hi,2.4)
 for j in range(3):ln(along(-8+j*2,-1.2),along(-7+j*2,1.2),cs,.7)
 poly([along(2,-5),along(5,-4),along(6,0),along(5,4),along(2,5),along(3,0)],(18,19,25))
 if tybw:
  poly([along(4,-3),along(14,-6),along(L-13,-6),along(L-6,-4.2),along(L,0),along(L-8,3.4),along(12,3.4),along(4,1)],(17,18,23))
  poly([along(12,-5),along(L-13,-5),along(L-6,-3.6),along(L-1,0),along(L-11,-.8),along(12,-.8)],hi,False)
  ln(along(14,-5.5),along(L-13,-5.5),gray,1);ln(along(8,2.8),along(L-8,2.8),cs,1)
 else:
  # Mostly parallel sides, with a short clipped bevel at the point.
  poly([along(5,-2.7),along(L-11,-2.7),along(L-6,-3.1),along(L,0.1),along(L-5,2.3),along(5,2.3)],(17,18,23))
  poly([along(6,-2.15),along(L-11,-2.15),along(L-6,-2.55),along(L-1,.1),along(L-8,-.3),along(6,-.35)],(64,68,77),False)
  ln(along(6,1.8),along(L-6,1.8),(7,8,12),.85)
  ln(along(7,-2.0),along(L-8,-2.0),(117,127,143),1)
 # Redraw the hand on the grip so the sword no longer floats above it.
 local(a,[(-3,-3),(2,-3),(3.6,-1),(3,3),(-1,3.5),(-3.7,1)],skin if tybw else cs)
 ln(off(a,-1.8,-1.1),off(a,1.8,-.6),hi,.65)
 H=lambda pts,c,e=True:local(h,pts,c,e)
 # Angular face, clean profile, narrow eye and three large coherent hair color planes.
 H([(-8,-7),(-2,-11),(6,-8),(9,-4),(9,1),(8,4),(5,8),(1,10),(-5,7),(-8,3)],skin)
 H([(-8,-5),(-4,-3),(-3,4),(1,9),(-5,7),(-8,3)],ss,False)
 H([(1,-6),(6,-5),(7,0),(6,5),(3,8),(1,4)],light,False)
 H([(-8,-3),(-6,-4),(-4,-2),(-4,1),(-7,2),(-9,0)],skin)
 ln(off(h,-7,-1),off(h,-5,0),ss,1)
 H([(-9,3),(-12,-3),(-10,-6),(-14,-9),(-9,-10),(-12,-15),(-6,-14),(-7,-19),(-2,-17),(0,-22),(4,-18),(8,-20),(9,-15),(14,-16),(12,-11),(15,-8),(11,-6),(12,-2),(9,-1),(8,2),(6,-4),(3,-1),(2,-5),(-1,-2),(-3,-6),(-5,-1),(-6,3),(-7,0)],hair)
 H([(-10,-7),(-7,-12),(-5,-10),(-6,-16),(-2,-14),(0,-19),(4,-15),(7,-17),(8,-12),(12,-13),(10,-9),(6,-8),(2,-9),(-2,-8),(-6,-6)],hl,False)
 H([(-10,-5),(-6,-8),(-4,-5),(-5,-1),(-6,3),(-7,0),(-9,3)],hs,False)
 H([(1,-7),(5,-9),(10,-7),(9,-2),(8,2),(7,-4),(4,-1),(3,-5)],hs,False)
 # eye and eyebrow use single dark edges rather than a large white patch
 H([(1,.1),(6,-1),(7,0),(6,1.8),(3,1.8)],(242,233,222),False)
 ln(off(h,1,-.1),off(h,7,-1),INK,1);ln(off(h,5,0),off(h,5,1.4),(98,58,34),1)
 ln(off(h,1,-2.5),off(h,6,-3.6),(100,49,24),1);ln(off(h,3,6),off(h,6,5.5),(113,74,64),1)
 # Raised collar sits in FRONT of the base of the neck, below the jaw.
 # Its top edge follows the neck even when the head leans during an attack.
 p0=off(h,-5,7.3);p1=off(h,3.5,9.4);p2=off(sh,5.5,.8);p3=off(sh,-7,1.4)
 if not tybw:
  poly([p0,p1,p2,p3],cloth)
  poly([p0,p1,off(p1,0,1.7),off(p0,0,1.7)],white,False)
  ln(off(p0,0,3.1),off(p1,0,3.1),gray,.85)
 return s

"""Articulated Yoruichi: cel shading, flowing ponytail and temporary lightning form."""
import math,pygame
INK=(22,19,37)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
 b=rig.get('scale',1);dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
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
 skin=(177,112,79);ss=(125,73,55);hl=(214,148,103);cloth=(34,39,62);cs=(20,23,40);cl=(59,65,91);hair=(67,33,92);hs=(37,19,58);hh=(119,72,152);gold=(255,205,46);light=(255,252,184)
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];form=pose.get('yoruichi_form',False);w=pose.get('hair_wind',max(0,pose['lean'])*.4)
 # Lower ponytail and fringe in both forms; retain the moving hair silhouette.
 hair_anchor=o(h,0,5)
 for i in (1,0):
  off=i*3;loc(hair_anchor,[(-6,-13),(-12,-23),(-22-w*.25,-24+off),(-34-w*.7,-19+off),(-45-w,-20+off),(-53-w,-26+off),(-48-w,-14+off),(-36-w*.7,-10+off),(-22-w*.25,-13+off),(-12,-9)],hs if i else hair)
 loc(hair_anchor,[(-11,-19),(-20-w*.25,-21),(-34-w*.7,-17),(-44-w,-19),(-34-w*.7,-14),(-22-w*.25,-17),(-12,-15)],hh,False)
 if form:
  # Warm bronze fabric, opaque and distinct from skin. Gold is confined to trim.
  cloth=(105,61,55);cs=(60,35,44);cl=(153,94,69)
  # electric tail is a stylized energy ribbon, not a costume replacement
  pts=[o(hip,-7,1)]+[o(hip,-7-i*3,4+math.sin(i*.35+w*.1)*14-i*.9) for i in range(1,15)]
  for a,z in zip(pts,pts[1:]):ln(a,z,(159,88,18),4);ln(a,z,gold,2);ln(a,z,light,1)
 def leg(k):
  a,kn,ank,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k]
  limb(a,kn,5.8,4.6,cloth,cs);limb(kn,ank,4.6,3,cloth if form else cs,(67,40,42) if form else (13,17,30));ln(o(kn,2,-1),o(ank,1,-2),cl,1)
  loc(ank,[(-4,-4),(3,-4),(4,0),(9,2),(9,4),(-4,4)],cloth if form else cs);ln(o(ank,-2,3),o(ank,8,3),cl,1)
  if form:
   ln(o(kn,-3,1),o(ank,-2,0),gold,3);ln(o(ank,-3,1),o(ank,7,2),light,1);ln(o(kn,-3,1),o(ank,-2,0),light,1);loc(kn,[(-3,-3),(-6,-9),(1,-4),(5,-6),(4,2),(0,5)],gold)
 def arm(k):
  a=o(sh,3 if k=='f' else -3,0);e,z=J['e'+k],J['h'+k];mid=mix(e,z,.45)
  limb(a,e,4.8,3.4,skin,ss);limb(e,mid,3.3,3,skin,ss);limb(mid,z,3.2,2.5,cloth,cs)
  loc(z,[(-3,-2),(1,-3),(4,-1),(3,3),(-2,3),(-4,0)],gold if form else skin)
  if form:
   limb(mid,z,3.5,3.0,cloth,cs);ln(o(mid,-2,0),o(z,-1,0),gold,2);ln(o(mid,-2,0),o(z,-1,0),light,1);ln(o(a,-2,0),o(e,-2,0),gold,1)
 leg('b');arm('b');leg('f')
 poly([o(h,-3,4),o(h,3,4),o(sh,4,0),o(sh,-4,0)],skin,False)
 poly([o(sh,-7,-1),o(sh,8,-1),o(ch,7,5),o(hip,7,2),o(hip,-7,2),o(ch,-7,5)],cloth)
 poly([o(sh,-7,1),o(ch,-3,5),o(hip,-3,2),o(hip,-7,2),o(ch,-7,5)],cs,False)
 poly([o(sh,4,1),o(ch,4,6),o(hip,5,0),o(ch,7,5)],cl,False)
 loc(sh,[(-5,-4),(5,-4),(6,0),(-5,0)],cs)
 if form:ln(o(sh,-5,-2),o(sh,5,-2),gold,1)
 if form:
  # Structured bronze armor panels and contrasting seams; no solid yellow fill.
  poly([o(sh,-6,0),o(sh,6,0),o(ch,6,6),o(hip,6,1),o(hip,-6,1),o(ch,-6,6)],(118,69,54))
  poly([o(sh,-6,0),o(ch,-3,6),o(hip,-5,1),o(hip,-6,1),o(ch,-6,6)],(75,42,40),False)
  poly([o(sh,2,0),o(sh,6,0),o(ch,6,5),o(ch,1,7)],(153,95,70),False)
  loc(hip,[(-7,-2),(7,-2),(7,3),(-7,3)],(62,39,42))
  ln(o(hip,-6,0),o(hip,6,0),gold,2)
  for side in (-1,1):ln(o(sh,side*6,0),o(ch,side*5,6),gold,1.5);ln(o(ch,side*5,6),o(hip,side*6,0),gold,1.5)
  ln(o(sh,-2,2),o(ch,-2,6),cs,1);ln(o(ch,-2,6),o(hip,-1,-2),cs,1)
  loc(ch,[(-4,-3),(0,-6),(4,-3),(0,0)],gold);loc(ch,[(-1,-3),(0,-5),(1,-3),(0,-1)],light,False)
 arm('f')
 loc(h,[(-8,-7),(-3,-10),(5,-9),(8,-5),(8,0),(9,2),(7,4),(5,7),(2,9),(-2,7),(-7,4),(-9,0)],skin)
 loc(h,[(-8,-5),(-4,-1),(-3,5),(1,8),(-3,8),(-7,5),(-9,0)],ss,False)
 loc(h,[(1,-6),(5,-6),(7,-1),(6,3),(4,6),(1,7),(2,3)],hl,False)
 loc(h,[(-10,1),(-13,-5),(-11,-9),(-8,-13),(-2,-15),(6,-13),(11,-9),(13,-5),(10,1),(8,-3),(6,-4),(3,-9),(0,-6),(-3,-1),(-5,-4),(-8,3),(-9,8),(-12,5)],hair)
 loc(h,[(-11,-7),(-7,-11),(-1,-13),(5,-11),(9,-8),(3,-9),(-3,-7),(-6,-3)],hh,False)
 loc(hair_anchor,[(-11,-17),(-8,-19),(-5,-16),(-7,-13),(-11,-14)],(176,157,158))
 # Almond-shaped gold eye, separate brow and subtle confident smile.
 loc(h,[(0,-1),(3,-3),(7,-3),(8,-1),(6,1),(3,2)],(255,239,214),False)
 loc(h,[(4,-2),(6,-2),(6,1),(4,1)],(244,185,43),False)
 ln(o(h,5,-2),o(h,5,1),INK,1)
 ln(o(h,0,-1),o(h,3,-3),INK,1);ln(o(h,3,-3),o(h,8,-2),INK,1)
 ln(o(h,7,-2),o(h,9,-3),INK,1);ln(o(h,1,-5),o(h,6,-5),hs,1)
 ln(o(h,3,5),o(h,6,5),(82,44,40),1);ln(o(h,6,5),o(h,7,4),(82,44,40),1)
 if form:
  for side in (-1,1):
   loc(h,[(side*8,-6),(side*13,-20),(side*10,-12),(side*16,-16),(side*11,-3)],gold);ln(o(h,side*9,-7),o(h,side*12,-16),light,1.5)
 return s

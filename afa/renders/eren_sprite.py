"""Articulated side-view Eren and stylized, armored Titan silhouette."""
import math,pygame
INK=(24,22,24)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
 stage=pose.get('eren_form',rig.get('eren_form',0))
 if stage==2:
  from renders.eren_render import founder
  founder(s,anchor[0]*scale,anchor[1]*scale,0,span=380*scale,h=360*scale)
  return s
 form=bool(stage);b=2.38 if form else 1.02;dx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 def T(p):return tuple(round(v*scale) for v in (dx+p[0]*b,dy+p[1]*b))
 def o(p,x,y):return p[0]+x,p[1]+y
 def P(q,c,edge=True):
  q=[T(z) for z in q];pygame.draw.polygon(s,c,q)
  if edge:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
 def L(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*scale*b)))
 def Q(p,q,c,e=True):P([o(p,*z) for z in q],c,e)
 def mix(a,z,t):return a[0]+(z[0]-a[0])*t,a[1]+(z[1]-a[1])*t
 skin=(207,167,132);shade=(145,107,88);hi=(236,198,157);hair=(47,40,37);hairhi=(91,76,62);black=(28,33,35);coat=(52,54,58);cs=(34,36,41);cl=(78,80,84);shirt=(180,181,175);ss=(116,121,121);ice=(146,191,203);iceD=(67,106,125);iceL=(219,239,241)
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];wind=pose.get('coat_wind',0)*.6+pose.get('lean',0)*.15
 def limb(a,z,w1,w2,c,d,light=None):
  vx,vy=z[0]-a[0],z[1]-a[1];v=max(.1,math.hypot(vx,vy));nx,ny=-vy/v,vx/v
  p,q,r,t=o(a,nx*w1,ny*w1),o(z,nx*w2,ny*w2),o(z,-nx*w2,-ny*w2),o(a,-nx*w1,-ny*w1);P([p,q,r,t],c);P([p,q,z,a],d,False)
  if light:L(mix(t,a,.5),mix(r,z,.5),light,.7)
 def leg(k):
  a,kn,z=J['hj'+k],J['k'+k],J['a'+k];side=1 if k=='f' else -1
  if form:
   limb(a,kn,6.3,4.7,skin,shade,hi);limb(kn,z,5,3,skin,shade,hi);Q(kn,[(-3,-2),(1,-4),(4,0),(1,4),(-2,3)],shade,False);Q(z,[(-4,-3),(3,-3),(8,0),(9,3),(-5,3)],shade)
  else:
   limb(a,kn,5.7,4.2,black,(17,21,23),(59,64,65));limb(kn,z,4.2,3.1,black,(17,21,23),(56,60,62));Q(z,[(-4,-3),(3,-3),(7,0),(9,2),(8,4),(-5,4)],(24,26,29));L(o(z,-4,3),o(z,8,3),(83,85,83),.6)
 def arm(k):
  a=o(sh,3 if k=='f' else -3,0);e,z=J['e'+k],J['h'+k];cr=pose.get('eren_hardening',False)
  if form:
   limb(a,e,6.8,4.8,skin,shade,hi);limb(e,z,5.1,3.9,ice if cr else (151,174,179),iceD if cr else (83,112,122),iceL if cr else (201,218,220))
   if cr:
    Q(e,[(-4,-4),(-7,-9),(1,-6),(5,1),(3,5)],ice);L(o(e,-3,-5),o(z,1,-1),iceL,.8)
   Q(z,[(-4,-3),(3,-4),(5,-1),(4,4),(-3,4),(-5,0)],ice if cr else (151,174,179));L(o(z,2,-2),o(z,2,2),iceD,.7)
  else:
   limb(a,e,4.8,4.2,coat,cs,cl);limb(e,z,4.2,3.0,coat,cs,cl);q=mix(e,z,.85);L(o(q,-2,0),o(q,2,0),cl,1.1);Q(z,[(-3,-3),(2,-3),(4,-1),(3,3),(-2,3),(-4,0)],skin);L(o(z,1,-1),o(z,1,2),shade,.7)
 # Rear coat trails with every pose, then limbs and front panels.
 if not form:
  P([o(sh,-7,-2),o(hip,-9,0),o(hip,-15-wind,23),o(hip,-5-wind,24),o(hip,3,0),o(sh,3,-4)],cs);L(o(hip,-8,0),o(hip,-11-wind,19),cl,.8)
 leg('b');arm('b');leg('f')
 if form:
  P([o(sh,-11,-3),o(sh,10,-3),o(ch,11,10),o(hip,7,4),o(hip,-7,4),o(ch,-9,10)],skin)
  P([o(sh,-11,-3),o(ch,-9,10),o(hip,-7,4),o(hip,-2,4),o(ch,-4,3),o(sh,-4,-3)],shade,False)
  for i in range(3):
   q=mix(ch,hip,.42+i*.2);Q(q,[(-3,-2),(4,-2),(5,1),(2,3),(-2,2)],hi,False);L(o(q,-3,2),o(q,4,2),shade,.65)
  Q(ch,[(-6,1),(-1,-2),(7,-2),(10,2),(7,5),(0,5)],hi,False);L(o(ch,-2,5),o(ch,8,5),shade,.9)
  L(o(ch,1,7),o(hip,2,-4),shade,.65)
  L(o(sh,0,-1),o(ch,4,7),shade,1);L(o(ch,-8,5),o(ch,8,5),shade,.9)
  # Opaque, stylized armor at the waist, no anatomical detail.
  Q(hip,[(-8,-3),(8,-3),(7,6),(3,9),(-4,9),(-8,4)],(102,83,70));Q(hip,[(-7,-3),(6,-3),(3,2),(-5,4)],(151,127,106),False)
 else:
  P([o(sh,-9,-4),o(sh,9,-4),o(ch,9,7),o(hip,6,2),o(hip,-7,2),o(ch,-8,6)],shirt)
  P([o(sh,-9,-4),o(sh,-3,-3),o(ch,-3,6),o(hip,-3,0),o(hip,-7,20),o(hip,-15-wind,22),o(hip,-10,0)],coat);P([o(sh,5,-3),o(sh,10,-3),o(ch,10,8),o(hip,10,2),o(hip,9+wind*.2,22),o(hip,4,22),o(hip,4,0),o(ch,3,4)],coat)
  L(o(sh,-4,-3),o(ch,-1,8),cl,1);L(o(sh,5,-2),o(ch,3,7),cl,1);L(o(hip,6,1),o(hip,7,19),cs,1);L(o(hip,-7,2),o(hip,-10-wind,19),cl,.7);L(o(hip,-2,-4),o(hip,4,-2),ss,.8)
  Q(sh,[(-10,-4),(-7,-10),(2,-10),(8,-5),(3,0),(-3,-3)],cs);L(o(sh,-7,-8),o(sh,2,-8),cl,1)
  for j in range(3):L(o(sh,-1,-3+j*2),o(sh,2,-1+j*2),cs,.7)
 arm('f')
 # Neck, hair and face in profile, including the tied bun or long Titan hair.
 Q(h,[(-5,4),(3,4),(4,11),(-4,11)],skin);Q(h,[(-5,4),(-2,4),(0,11),(-4,11)],shade,False)
 if form:
  Q(h,[(-11,-10),(-8,-16),(1,-17),(10,-10),(9,5),(5,13),(-1,10),(-7,15),(-12,9),(-14,-3)],hair)
  Q(h,[(-6,-11),(4,-12),(9,-6),(10,-2),(12,1),(8,3),(9,7),(3,10),(-4,6),(-6,0)],skin);Q(h,[(-6,-8),(-3,-6),(-2,3),(3,10),(-4,6),(-6,0)],shade,False)
  Q(h,[(-10,-10),(-5,-15),(2,-16),(10,-10),(6,-5),(3,-10),(1,-3),(-2,-9),(-5,1),(-6,9),(-9,11)],hair);L(o(h,-7,-12),o(h,-8,7),hairhi,.8);L(o(h,2,-14),o(h,5,-7),hairhi,.8)
  Q(h,[(1,-5),(8,-6),(8,-3),(3,-2)],(211,229,206),False);L(o(h,1,-6),o(h,9,-7),INK,1);L(o(h,6,-5),o(h,6,-2),(39,92,65),1.4)
  Q(h,[(1,4),(8,3),(8,6),(3,7)],(66,54,47),False);L(o(h,2,5),o(h,7,4),(238,230,211),1)
 else:
  Q(h,[(-8,-10),(-3,-13),(5,-12),(9,-7),(9,-3),(11,0),(8,2),(7,6),(2,9),(-4,6),(-8,0)],skin);Q(h,[(-8,-8),(-4,-8),(-4,2),(2,9),(-4,6),(-8,0)],shade,False)
  Q(h,[(-9,-8),(-12,-11),(-12,-15),(-8,-17),(-4,-15),(-6,-11)],hair);Q(h,[(-9,-5),(-10,-11),(-4,-15),(5,-15),(10,-11),(9,-6),(5,-10),(1,-8),(-1,-11),(-4,-5),(-5,0)],hair);L(o(h,-8,-11),o(h,3,-14),hairhi,.8);L(o(h,-4,-12),o(h,7,-11),hairhi,.8)
  Q(h,[(1,-5),(8,-6),(8,-3),(3,-2)],(242,239,225),False);L(o(h,1,-6),o(h,8,-6),INK,1);L(o(h,6,-5),o(h,6,-2),(67,117,98),1);L(o(h,4,5),o(h,8,4),shade,.8)
 return s

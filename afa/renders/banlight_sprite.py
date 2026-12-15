"""Articulated profile sprites and stylized spirit companion, drawn in game."""
import math,pygame
INK=(26,21,31)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA);b=rig['scale'];cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 light=rig['banlight_sprite']=='light_yagami';k=pose.get('bl_style','');u=pose.get('bl_phase',0);active=pose.get('bl_active',False)
 def T(p):return round((cx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def o(p,x,y):return p[0]+x,p[1]+y
 def P(pts,col,edge=True):
  q=[T(p) for p in pts];pygame.draw.polygon(s,col,q)
  if edge:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
 def Q(p,pts,col,edge=True):P([o(p,*q) for q in pts],col,edge)
 def L(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*b*scale)))
 def C(p,r,c):pygame.draw.circle(s,c,T(p),max(1,round(r*b*scale)))
 def mix(a,z,t):return a[0]+(z[0]-a[0])*t,a[1]+(z[1]-a[1])*t
 def limb(a,z,w1,w2,col,sh,hi):
  vx,vy=z[0]-a[0],z[1]-a[1];d=max(.01,math.hypot(vx,vy));nx,ny=-vy/d,vx/d
  p,q,r,t=o(a,nx*w1,ny*w1),o(z,nx*w2,ny*w2),o(z,-nx*w2,-ny*w2),o(a,-nx*w1,-ny*w1)
  P([p,q,r,t],col);P([p,q,z,a],sh,False);L(mix(t,a,.4),mix(r,z,.5),hi,.8)
 skin=(238,197,162);ss=(177,124,101);sl=(255,224,188);cloth=(181,162,132) if light else (169,38,64);shad=(111,94,76) if light else (89,21,42);hi=(224,208,178) if light else (233,84,104);boot=(55,52,51) if light else (115,29,47);metal=(196,209,215);hair=rig['hair'];hs=(62,41,31) if light else (78,150,174);hl=(174,122,82) if light else (232,251,250)
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head']
 if light:
  from renders.ryuk_sprite import draw_ryuk
  # Follow Light, with an advance during Ryuk's assist animation.
  reach=36*math.sin(math.pi*max(0,min(1,(u-.18)/.64))) if k in ('ryuk','crescent') and .18<u<.82 else 0
  x,y=T(o(h,-32+reach,-20+math.sin(u*math.tau)*2))
  draw_ryuk(s,x,y,b*scale,u*35,reach/36)
 def leg(key):
  a,kn,z=J['hj'+key],J['k'+key],J['a'+key];limb(a,kn,5.9,4.5,cloth,shad,hi);limb(kn,z,4.6,3.4,cloth,shad,hi)
  L(o(kn,-2,0),o(kn,2,2),shad,1);Q(z,[(-4,-4),(3,-4),(5,-1),(10,1),(9,4),(-5,4)],boot);L(o(z,-3,3),o(z,8,3),shad,1)
  if not light:
   for t in (.18,.48,.78):C(mix(a,kn,t),.9,metal)
 def arm(key):
  a=o(sh,4 if key=='f' else -4,0);e,z=J['e'+key],J['h'+key]
  writing=pose.get('bl_write',0) if light else 0
  if writing>.05:
   target=o(sh,15,12) if key=='b' else o(sh,18+pose.get('bl_pen',0)*2,5+pose.get('bl_pen',0)*1.5)
   z=mix(z,target,writing);e=mix(e,o(sh,8 if key=='f' else 3,14),writing)
  limb(a,e,5.5 if light else 6.2,4.2,cloth,shad,hi);limb(e,z,4.1,3.2,cloth,shad,hi);Q(z,[(-3,-3),(2,-4),(5,-1),(4,3),(-2,4),(-4,0)],skin);L(o(z,2,-2),o(z,3,1),ss,.7)
  if not light:
   for t in (.25,.65):C(mix(e,z,t),1,metal)
 leg('b');arm('b');leg('f')
 Q(sh,[(-8,-4),(9,-4),(11,8),(7,17),(7,25),(-8,25),(-10,8)],cloth)
 Q(sh,[(-8,-4),(-4,-3),(-4,17),(-7,24),(-9,9)],shad,False);Q(sh,[(5,-3),(9,0),(9,12),(6,17),(4,9)],hi,False)
 if light:
  Q(sh,[(-4,-4),(4,-4),(3,17),(0,21),(-2,11)],(241,238,226));Q(sh,[(-1,-3),(2,-3),(2,2),(1,14),(-1,17),(-2,13),(0,2)],(103,50,40));Q(sh,[(-6,-4),(-2,1),(-4,4),(-1,18),(-7,9)],hi);Q(sh,[(5,-4),(3,1),(6,4),(1,18),(8,9)],cloth);L(o(sh,4,17),o(sh,7,17),shad,1);C(o(sh,1,19),.9,shad);C(o(sh,1,24),.9,shad)
 else:
  Q(sh,[(-4,-5),(5,-4),(5,7),(2,13),(-2,17),(-4,10)],skin);L(o(sh,-2,5),o(sh,3,6),ss,.8);L(o(sh,-2,10),o(sh,2,11),ss,.8);Q(sh,[(-8,-5),(-5,-8),(-3,-3),(-5,2)],cloth);Q(sh,[(5,-7),(9,-5),(10,0),(5,2)],cloth);Q(sh,[(-6,16),(6,16),(6,20),(-6,20)],cloth);Q(sh,[(-5,20),(5,20),(6,25),(-6,25)],skin)
  for t in (0,5,10,15):C(o(sh,5,t),.85,metal);C(o(sh,-5,t),.85,metal)
 L(o(hip,-6,1),o(hip,6,1),(80,53,40) if light else shad,2.7)
 if light:Q(hip,[(0,-1),(3,-1),(3,2),(0,2)],metal,False)
 else:
  for i in range(4):C(o(hip,-5+i*3,1),.8,metal)
 arm('f')
 Q(h,[(-4,4),(3,4),(4,10),(-4,10)],skin);Q(h,[(-8,-9),(-3,-12),(6,-11),(9,-6),(9,-2),(11,0),(8,2),(6,7),(1,9),(-5,6),(-8,0)],skin);Q(h,[(-8,-7),(-5,-6),(-4,2),(1,9),(-5,6),(-8,0)],ss,False)
 if light:
  Q(h,[(-9,4),(-12,-3),(-10,-10),(-5,-15),(3,-16),(9,-12),(11,-6),(9,-1),(7,-5),(5,1),(3,-6),(0,0),(-2,-5),(-4,2),(-6,-2),(-7,5)],hair);Q(h,[(-9,-8),(-5,-13),(1,-14),(-2,-9),(-5,-2)],hl,False);L(o(h,2,-13),o(h,7,-5),hs,1);L(o(h,-4,-12),o(h,-1,-4),hs,.8)
 else:
  Q(h,[(-8,3),(-12,-2),(-11,-8),(-17,-13),(-9,-12),(-12,-20),(-5,-17),(-3,-25),(2,-18),(7,-24),(7,-17),(15,-20),(12,-13),(18,-14),(12,-8),(14,-6),(7,-4),(5,-6),(1,-3),(-2,-6),(-5,2)],hair);Q(h,[(-10,-11),(-5,-17),(-3,-22),(-2,-12),(1,-8)],hl,False);Q(h,[(2,-14),(7,-20),(7,-13),(13,-16),(8,-8)],hl,False);L(o(h,-9,-9),o(h,-4,-4),hs,1);L(o(h,6,-10),o(h,12,-12),hs,1)
 if light:
  Q(h,[(3,-2.8),(7,-3.4),(7,-1.8),(4,-1.4)],(249,246,235),False);L(o(h,3,-3.5),o(h,7.5,-4),INK,.8);L(o(h,6,-2.8),o(h,6,-1.8),rig['eye'],.7);L(o(h,3,5),o(h,7,4),ss,1)
 else:
  Q(h,[(2,-3),(8,-4),(8,-1),(5,0)],(249,246,235),False);L(o(h,2,-4),o(h,8,-4),INK,1);L(o(h,6,-3),o(h,6,-1),rig['eye'],1);L(o(h,3,5),o(h,7,4),ss,1)
 if light:
  writing=pose.get('bl_write',0)
  if writing>.05:
   # Open notebook with separate pages and an animated stylized pen.
   z=o(sh,15,10);Q(z,[(-7,-4),(0,-2),(8,-6),(9,3),(1,6),(-7,3)],(24,25,34));Q(z,[(-6,-3),(0,-1),(0,4),(-6,2)],(225,220,207),False);Q(z,[(1,-1),(7,-4),(8,2),(1,4)],(244,240,226),False)
   L(o(z,0,-1),o(z,1,4),(123,118,120),.8)
   for i in range(2):L(o(z,2,-.1+i*1.5),o(z,6,-1.5+i*1.5),(135,133,140),.55)
   q=o(sh,18+pose.get('bl_pen',0)*2,5+pose.get('bl_pen',0)*1.5);L(o(q,3,-5),o(q,-1,5),(36,35,42),1.2);L(o(q,-1,4),o(q,-1.5,5.5),(205,196,173),.7)
  else:
   z=J['hf'];Q(z,[(-4,-7),(5,-7),(5,5),(-4,5)],(25,26,34));L(o(z,-3,4),o(z,4,4),(222,220,209),1);L(o(z,-2,-5),o(z,3,-5),(151,151,158),.7)
 else:
  # Stylized articulated fantasy prop. Each animation has its own screen-space silhouette.
  z=J['hf']; qphase=max(0.,min(1.,u*3-1)); envelope=max(0.,min(1.,u*6,(1-u)*6))
  if pose.get('ban_prop'):
   speed=3 if k in ('whirl','finale','airrush') else 1
   a=-1.7+qphase*math.tau*speed; swing=math.sin(a); lift=math.cos(a)
   pts=[z,o(z,12+10*envelope,10*swing),o(z,25+15*envelope,20*lift),o(z,35+18*envelope,23*swing)]
   if k in ('rise','airrush'):pts=[z,o(z,12,-12),o(z,24*lift,-26),o(z,35*swing,-38)]
   elif k in ('lowarc','downarc'):pts=[z,o(z,14,8),o(z,24,18+7*swing),o(z,40,24+8*lift)]
   if active:
    for i in range(3):L(o(pts[-1],-6-i*6,3+i*3),o(pts[-1],-15-i*6,6+i*3),(178,72,225) if pose.get('ban_glow') else (235,224,235),1)
  else:
   pts=[z,o(z,-6,-15),o(z,-10,2),o(z,-15,16)]
  rest=[z,o(z,-6,-15),o(z,-10,2),o(z,-15,16)]
  if pose.get('ban_prop'):pts=[mix(a,b,envelope) for a,b in zip(rest,pts)]
  for i,(a,bp) in enumerate(zip(pts,pts[1:])):
   # Small silver links visually separate the three pieces.
   aa=mix(a,bp,.13) if i else a;bb=mix(a,bp,.86) if i<2 else bp
   if i:L(a,aa,(103,119,133),1.2)
   L(aa,bb,INK,5);L(aa,bb,(103,119,133),3.6);L(aa,bb,metal,2)
   if i<2:L(bb,bp,(103,119,133),1.2)
   C(a,1.4,(228,234,239))
  C(pts[-1],1.5,metal)
 return s

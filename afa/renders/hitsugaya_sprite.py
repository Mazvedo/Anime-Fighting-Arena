"""Original articulated Hitsugaya sprite, with faceted ice armor."""
import math,pygame
INK=(16,15,20)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
 form=int(round(pose.get('hitsugaya_form',rig['hitsugaya_form'])));b=rig.get('scale',1)*(1.18 if form==2 else .96);dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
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
 black=(28,33,43);shadow=(15,20,29);fold=(63,69,80);white=(238,245,247);grey=(151,174,186);skin=(230,192,155);ss=(161,120,99);light=(255,221,183);ice=(119,206,231);iceD=(41,122,166);iceL=(217,252,255);teal=(56,113,118);tealD=(32,73,80);gold=(183,162,94)
 def crystal(a,z,w):
  dx,dy=z[0]-a[0],z[1]-a[1];l=max(1,math.hypot(dx,dy));nx,ny=-dy/l,dx/l
  q=mix(a,z,.34);p=o(q,nx*w,ny*w);r=o(q,-nx*w,-ny*w)
  poly([a,p,z,r],ice);poly([a,p,z,q],iceD,False);poly([a,q,z,r],iceL,False);ln(a,z,white)
 if form==1:
  # Two wings: distinct blades with blue shadows and white ridges, articulated by coat wind.
  root=o(ch,-7,1);swing=math.sin(wind*.12)*7
  # Far wing rises nearly vertical; near wing spreads rearward and curves down.
  spread=max(0,min(1,pose.get('wing_spread',0)))
  for side in (-1,1):
   tips=[(-17,-80),(-39,-87),(-50,-65),(-55,-48),(-61,-27)] if side==1 else [(-68,-58),(-90,-37),(-94,-13),(-88,12),(-70,35),(-48,44)]
   if spread:
    wide=[(side*36,-23),(side*66,-43),(side*92,-37),(side*107,-18),(side*90,-5),(side*68,8)]
    tips=[(xx*(1-spread)+wide[i][0]*spread,yy*(1-spread)+wide[i][1]*spread) for i,(xx,yy) in enumerate(tips)]
   pts=[root]+[o(root,xx,yy+swing*(i/len(tips))) for i,(xx,yy) in enumerate(tips)]
   poly(pts,ice);poly([root,pts[1],pts[2],o(root,-21,-23)],iceD,False)
   for i,tip in enumerate(pts[1:]):
    a=o(root,-i*2,0);crystal(a,tip,12-i*.8);ln(a,mix(a,tip,.8),iceL,2)
  for j in range(4):
   a=o(hip,-7-j*12,8+j*4);z=o(hip,-30-j*12,11+j*5);crystal(a,z,8-j*.7)
 def leg(k):
  a,kn,ank=J['hj'+k],J['k'+k],J['a'+k];hem=mix(kn,ank,.9)
  if form==2:
   limb(a,kn,7,8,white,grey);limb(kn,ank,8,5,ice,iceD);crystal(kn,o(ank,2,4),7)
  else:
   limb(a,kn,9,12,black,shadow);limb(kn,hem,12,10,black,shadow);ln(o(a,3,2),o(kn,4,0),fold);ln(o(kn,4,0),o(hem,3,-2),fold);limb(hem,ank,4,3,white,grey)
  loc(ank,[(-4,-3),(3,-3),(7,0),(10,2),(9,4),(-5,4)],ice if form else white);ln(o(ank,-4,3),o(ank,9,3),iceD if form else gold,2)
  if form==1:crystal(o(ank,-4,-8),o(ank,11,5),5)
 def arm(k):
  a=o(sh,6 if k=='f' else -6,0);e,z=J['e'+k],J['h'+k];cuff=mix(e,z,.57)
  limb(a,e,7,9,white if form==2 else black,grey if form==2 else shadow);limb(e,cuff,9,7,white if form==2 else black,grey if form==2 else shadow)
  limb(cuff,z,4,3.5,ice if form else skin,iceD if form else ss);loc(z,[(-4,-3),(2,-4),(5,-1),(4,3),(-2,4),(-5,0)],iceL if form==1 else skin)
  if form:crystal(o(e,-2,-4),o(z,4,2),6);crystal(o(a,-7,-4),o(e,-1,-4),8 if form==2 else 4)
 leg('b');arm('b');leg('f')
 if form!=2:
  for side,k in ((-1,'b'),(1,'f')):
   kn=J['k'+k];an=J['a'+k];poly([o(hip,side*8,1),o(kn,side*12,0),o(an,side*11,-4),o(an,-side*5,-4),o(kn,-side*7,0),o(hip,-side*3,0)],black);ln(o(hip,side*4,3),o(kn,side*5,1),fold);ln(o(kn,side*5,1),o(an,side*5,-6),fold)
 poly([o(sh,-11,-3),o(sh,11,-3),o(ch,10,6),o(hip,9,3),o(hip,-9,3),o(ch,-10,6)],white if form==2 else black)
 if form==2:
  poly([o(sh,-5,-3),o(sh,6,-3),o(ch,6,6),o(hip,4,-3),o(hip,-3,-3),o(ch,-6,5)],skin);ln(o(ch,1,0),o(hip,1,-4),ss);ln(o(ch,-4,4),o(ch,5,4),ss)
  for side in (-1,1):crystal(o(sh,side*8,-7),o(ch,side*11,11),7)
  loc(hip,[(-10,-3),(10,-3),(9,3),(-9,3)],black);ln(o(hip,-8,-1),o(hip,8,-1),gold,2)
 else:
  for side in (-1,1):
   hem=o(hip,side*21-wind,37);poly([o(sh,side*11,-5),o(sh,side*5,-3),o(hip,side*6,0),o(hem,-side*4,-3),o(hem,side*4,2),o(hem,side*8,0),o(hip,side*12,1)],white);ln(o(sh,side*10,-3),o(hip,side*11,0),grey,2);ln(o(hip,side*11,0),o(hem,side*4,-4),grey,2)
   for j in range(2):loc(hem,[(side*j*3,-5),(side*j*3+1,-9),(side*j*3+2,-5)],INK,False)
  loc(hip,[(-9,-3),(10,-3),(10,2),(-9,3)],white);loc(hip,[(-2,1),(4,1),(2,5),(-3,4)],grey);loc(hip,[(-1,3),(-4,12),(1,9),(5,13),(4,4)],white)
  if form==0:
   loc(sh,[(-10,-7),(9,-8),(12,-3),(7,3),(-7,3),(-12,-1)],teal);ln(o(sh,-9,-3),o(sh,7,1),tealD,2)
   poly([o(sh,-8,1),o(sh,-3,2),o(hip,-10-wind,7),o(hip,-16-wind,3),o(ch,-8,8)],teal);ln(o(sh,-7,2),o(hip,-12-wind,4),tealD,2)
   for j in range(7):q=mix(o(sh,1,4),o(hip,8,-3),j/7);ln(q,o(q,2,2),gold)
 arm('f')
 a=J['hf'];ang=math.radians(pose.get('sword_angle',25.));L=pose.get('sword_len',65);vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
 def B(d,n=0):return o(a,vx*d+nx*n,vy*d+ny*n)
 ln(B(-10),B(5),tealD,5);ln(B(-9),B(5),teal,3)
 for j in range(-8,5,3):ln(B(j,-1),B(j+2,1),white)
 poly([B(4,0),B(7,-5),B(10,0),B(7,5)],gold);poly([B(8,-1.5),B(L-8,-2.2),B(L+4,0),B(L-6,1.6),B(8,2)],grey);ln(B(9,1),B(L+2,0),white)
 if form:crystal(B(3,-2),B(24,-4),6)
 if pose.get('shikai_active',rig.get('hitsugaya_stage',0)>=1) and form==0:
  # Hyorinmaru released: crescent and linked chain at the pommel.
  start=B(-10);prev=start
  for j in range(1,10):
   q=o(start,-j*2,math.sin(j*.43)*6+j*1.1);ln(prev,q,grey,2);ln(prev,q,white,1);prev=q
  loc(prev,[(-8,-3),(-2,-7),(4,-3),(0,-3),(-2,0),(1,3),(5,2),(0,6),(-6,5)],iceL)

 loc(a,[(-3,-3),(2,-3),(4,-1),(3,3),(-2,3),(-4,0)],iceL if form==1 else skin)
 # Profile face and layered silver spikes, narrow teal eye.
 loc(h,[(-9,-9),(-5,-15),(4,-15),(9,-10),(10,-4),(12,0),(9,2),(8,6),(3,10),(-4,6),(-9,0)],skin);loc(h,[(-9,-9),(-5,-10),(-4,4),(3,10),(-4,6),(-9,0)],ss,False)
 loc(h,[(-10,-2),(-14,-7),(-12,-11),(-18,-13),(-10,-16),(-15,-23),(-5,-20),(-4,-28),(1,-22),(8,-27),(7,-20),(17,-22),(13,-15),(19,-13),(13,-9),(15,-6),(10,-7),(8,1),(4,-10),(0,-5),(-3,-10),(-5,1)],white)
 loc(h,[(-13,-13),(-6,-17),(-4,-23),(-2,-17),(5,-20),(4,-15),(11,-18),(8,-11),(4,-10),(0,-5),(-3,-10),(-5,1),(-10,-2)],grey,False)
 loc(h,[(1,-5),(8,-6),(9,-3),(3,-2)],(250,252,247));ln(o(h,2,-5),o(h,9,-6),INK,1);ln(o(h,6,-5),o(h,6,-2),tealD,2);ln(o(h,6,4),o(h,9,4),ss)
 return s

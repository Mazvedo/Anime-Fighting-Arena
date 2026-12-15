"""Side-view procedural costume art and articulated, stylized kagune ribbons."""
import pygame,math
INK=(21,18,27);SKIN=(232,197,170);SH=(166,126,112)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA);b=pose.get('body_scale',rig.get('scale',1.04));cx,gy=anchor;dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
 form=pose.get('kaneki_form',rig['kaneki_form']);power=pose.get('kagune',.72 if form else 0);phase=pose.get('kaneki_phase',0);kind=pose.get('kaneki_kind','idle');u=pose.get('kaneki_u',0)
 def T(p):return round((cx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def o(p,x,y):return p[0]+x,p[1]+y
 def P(pts,c,edge=True):
  q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
  if edge:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
 def Q(p,pts,c,e=True):P([o(p,*v) for v in pts],c,e)
 def L(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*b*scale)))
 def F(a,z):
  dx,yy=z[0]-a[0],z[1]-a[1];d=max(.01,math.hypot(dx,yy));return lambda t,w:(a[0]+dx*t-yy/d*w,a[1]+yy*t+dx/d*w)
 def patch(f,pts,c,e=True):P([f(*p) for p in pts],c,e)
 hip,sh,h=J['hip'],J['sh'],J['head'];td=J['tdir']
 def B(x,y):return hip[0]-td[1]*x-td[0]*y,hip[1]+td[0]*x-td[1]*y
 def body(pts,c,e=True):P([B(*p) for p in pts],c,e)
 # Tapered four-ribbon silhouette, animated along independent cubic curves.
 if power>.015:
  start=B(-8,-9);extent_r=power*(1+.13*form);forward=kind in ('whip','cross','lunge','thrust','barrage','finale','vortex','spiral','dive') and .14<u<.84
  for i in (3,1,2,0):
   wave=math.sin(phase+i*1.65);v=math.cos(phase*.8+i*1.7)
   if forward:
    end=o(start,(69+i*11)*extent_r,(-50+i*27+wave*10)*extent_r);p1=o(start,-42*extent_r,(-32+i*18)*extent_r);p2=o(start,(30+i*9)*extent_r,(-75+i*41+v*13)*extent_r)
   else:
    end=o(start,(-45 if i%2 else -15)*extent_r,(-61+i*34+wave*10)*extent_r);p1=o(start,(-43-i*7)*extent_r,(-40+i*28)*extent_r);p2=o(start,(-93+i*11)*extent_r,(-90+i*54+v*14)*extent_r)
   pts=[];upper=[];lower=[];ridge=[]
   for j in range(29):
    t=j/28;z=1-t;xx=z**3*start[0]+3*z*z*t*p1[0]+3*z*t*t*p2[0]+t**3*end[0];yy=z**3*start[1]+3*z*z*t*p1[1]+3*z*t*t*p2[1]+t**3*end[1];vx=3*z*z*(p1[0]-start[0])+6*z*t*(p2[0]-p1[0])+3*t*t*(end[0]-p2[0]);vy=3*z*z*(p1[1]-start[1])+6*z*t*(p2[1]-p1[1])+3*t*t*(end[1]-p2[1]);d=max(.01,math.hypot(vx,vy));w=extent_r*(3*(1-t)+9*math.sin(math.pi*t)**.7)*(1+.1*i);nx,ny=-vy/d,vx/d;upper.append((xx+nx*w,yy+ny*w));lower.append((xx-nx*w,yy-ny*w));pts.append((xx,yy));ridge.append((xx+nx*w*.43,yy+ny*w*.43))
   dark=(62,14,43) if form==2 else (85,13,31);red=(153,35,101) if form==2 else (175,24,49);bright=(223,83,153) if form==2 else (241,63,85)
   P(upper+lower[::-1],dark);P(upper+pts[::-1],red,False);P(ridge+pts[::-1],bright,False)
   for j in range(4,26,4):L(pts[j],upper[j+1],(116,20,53),.65)
 # Articulated clothing: base torn black shirt and ivory trousers, then fitted black suit.
 def leg(k):
  a,n,z=J['hj'+k],J['k'+k],J['a'+k];f=F(a,n);g=F(n,z);c=(215,218,220) if not form else (37,40,50);d=(139,151,158) if not form else (19,22,31);hi=(245,246,244) if not form else (66,69,80)
  if k=='b':c=tuple(int(x*.83) for x in c)
  patch(f,[(-.1,-6.8),(.22,-7.3),(.72,-5.2),(1.08,-4.7),(1.08,5),(.55,6.7),(-.1,6)],c);patch(f,[(0,3),(.55,2),(.97,4),(1.08,5),(.55,6.7),(0,6)],d,False);patch(f,[(.15,-6),(.43,-5),(.78,-2),(.53,-2)],hi,False)
  if form:
   patch(g,[(-.1,-4.7),(.4,-5.2),(.96,-3.1),(1.05,3.1),(.4,4.8),(-.1,4.7)],(25,27,36));patch(g,[(.03,-3.5),(.46,-3.8),(.9,-2.1),(.35,-1.8)],(61,64,77),False);patch(g,[(.72,-3.6),(.79,-3.5),(.79,3.5),(.72,3.6)],(205,209,215),False);patch(g,[(.84,-3.4),(.90,-3.4),(.90,3.3),(.84,3.3)],(205,209,215),False)
  else:
   patch(g,[(-.09,-4.8),(.35,-5.7),(.8,-4.5),(1.06,-3.7),(1.06,3.8),(.62,5.1),(.15,5.6),(-.09,4.8)],c);patch(g,[(.1,3),(.35,0),(.67,3.6),(.97,1.9),(1.06,3.8),(.62,5.1),(.15,5.6)],d,False);L(g(.13,-4),g(.51,-3),hi,1)
  Q(z,[(-4,-4),(3,-4),(5,-1),(10,1),(10,4),(7,6),(-5,6),(-6,3)],(31,32,40));Q(z,[(-3,-3),(3,-3),(6,1),(8,2),(2,2),(-3,0)],(66,69,78),False);L(o(z,-5,4),o(z,8,4),(12,14,21),1)
 def arm(k):
  off=3 if k=='f' else -3;a=o(sh,off,0);e=o(J['e'+k],off,0);z=o(J['h'+k],off,0);f=F(a,e);g=F(e,z);c=(31,32,38) if k=='f' else (24,25,31)
  patch(f,[(-.2,-4.9),(.13,-6),(.78,-4.8),(1.05,-4.1),(1.04,4.3),(.72,5.3),(.04,5.9),(-.2,4)],c);patch(f,[(.05,-5),(.5,-4),(.83,-3),(.45,-2)],(56,57,66),False)
  patch(g,[(-.1,-4.1),(.43,-4.0),(.92,-2.5),(1.02,2.6),(.45,3.6),(-.1,4)],(28,30,39) if form else SKIN);patch(g,[(.06,2),(.41,2.4),(.92,1.5),(1.02,2.6),(.45,3.6),(-.1,4)],(51,53,64) if form else SH,False)
  patch(g,[(.73,-3.1),(.87,-3),(.87,3),(.73,3.1)],(210,214,219) if form else (41,39,48),False)
  if form:patch(g,[(.60,-3.4),(.66,-3.3),(.66,3.3),(.60,3.4)],(210,214,219),False)
  patch(g,[(.88,-2.8),(1.16,-3.1),(1.27,-.9),(1.23,2.3),(.88,2.8)],SKIN);L(g(1.02,-1),g(1.19,1),SH,.7)
  if not form:
   for j in range(3):Q(z,[(-2+j*.6,3+j*2),(0+j*.6,3+j*2),(0+j*.6,5+j*2),(-2+j*.6,5+j*2)],(43,42,48),False)
 leg('b');arm('b');leg('f')
 body([(-9,-23),(-6,-27),(6,-27),(10,-20),(8,-10),(8,3),(5,5),(2,3),(-1,5),(-4,3),(-8,4),(-10,-7)],(29,30,36));body([(-8,-21),(-4,-16),(-2,-4),(-6,2),(-9,-6)],(16,18,24),False);body([(6,-24),(9,-20),(6,-11),(2,-6),(4,-16)],(52,54,61),False)
 if form:
  body([(-7,-24),(1,-22),(7,-24),(4,-15),(1,-11),(-3,-17)],(56,59,70),False);L(B(1,-23),B(1,3),(14,15,23),.8)
  for xx in (-4,4):L(B(xx,-24),B(xx*.6,-17),(90,92,102),.8)
  for yy in (-22,-16):L(B(0,yy),B(2,yy),(145,149,158),1)
 else:
  L(B(-7,-5),B(4,-10),(48,50,57),.8)
 Q(h,[(-4,4),(4,4),(4,10),(-4,11)],SKIN);body([(-9,-23),(-9,-30),(-4,-32),(6,-31),(10,-28),(7,-23)],(20,21,27));arm('f')
 Q(h,[(-8,-6),(-5,-11),(4,-11),(8,-7),(8,-2),(9,0),(7,3),(5,7),(1,9),(-4,7),(-7,4),(-9,0)],SKIN);Q(h,[(-8,-6),(-5,-5),(-4,3),(1,8),(-4,7),(-7,4),(-9,0)],SH,False)
 # Distinct small eye, black mask and metallic tooth motif in evolved stage.
 if form:
  Q(h,[(-7,0),(-3,-1),(3,0),(8,-.5),(9,1),(7,5),(4,8),(-1,8),(-6,5)],(25,26,34));L(o(h,-4,2),o(h,7,3),(98,101,112),.8)
  Q(h,[(-1,3),(6,3),(5,5),(-.5,5)],(210,215,219),False)
  for j in range(4):L(o(h,j*1.6,3),o(h,j*1.6,5),(43,45,54),.6)
 else:L(o(h,3,5),o(h,6,5),(113,73,70),.75)
 Q(h,[(1,-3.8),(7,-4.4),(8,-2.4),(5,-1.7),(1,-2.4)],(35,25,32),False);L(o(h,4,-3.5),o(h,5,-2.3),(245,56,81),1);L(o(h,1,-4.9),o(h,7,-5.3),INK,.8)
 hair=(223,228,232) if form<2 else (36,35,44);shade=(147,163,174) if form<2 else (18,20,28);hi=(251,252,250) if form<2 else (72,71,83)
 Q(h,[(-9,3),(-12,-2),(-11,-9),(-8,-14),(-3,-17),(3,-17),(8,-14),(11,-9),(11,-4),(8,-1),(7,-6),(5,-3),(3,-8),(1,-3),(-1,-7),(-3,-2),(-5,-6),(-6,0)],shade)
 Q(h,[(-11,-6),(-8,-13),(-3,-16),(3,-16),(8,-13),(10,-9),(9,-4),(7,-8),(6,-4),(3,-9),(1,-4),(-1,-8),(-3,-4),(-4,-8),(-7,-4),(-6,-10)],hair,False)
 for a,z in [((-7,-12),(-4,-8)),((-3,-15),(-1,-9)),((2,-15),(5,-10)),((6,-12),(8,-8))]:L(o(h,*a),o(h,*z),hi,.85)
 return s

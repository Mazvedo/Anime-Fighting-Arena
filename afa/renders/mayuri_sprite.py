"""Articulated side-view Mayuri. All costumes share the actual game skeleton."""
import math, pygame
INK=(19,17,28); BLACK=(23,23,34); DARK=(12,13,22); FOLD=(54,55,70)
WHITE=(241,242,235); SHADE=(153,160,173); LIGHT=(255,255,250)
PUR=(87,36,99); PH=(142,67,153); PD=(49,24,65)
GOLD=(225,177,64); GH=(255,226,131); GD=(137,92,34)
BLUE=(30,49,114); BH=(55,85,166); BD=(15,27,70)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
 b=pose.get('body_scale',rig.get('scale',1.0));dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 skin=rig.get('mayuri_skin','base'); glow=skin=='golden'; wind=pose.get('coat_wind',0)*.58+max(0,pose['lean'])*.16
 white=(251,242,165) if glow else WHITE; shade=(203,182,90) if glow else SHADE; light=(255,255,217) if glow else LIGHT
 black=(219,197,99) if glow else BLACK; dark=(164,141,65) if glow else DARK; fold=(250,233,150) if glow else FOLD
 pur=(224,204,108) if glow else PUR; ph=(255,248,181) if glow else PH
 def o(p,x,y):return p[0]+x,p[1]+y
 def T(p):return round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
 def poly(q,c,e=True):
  pts=[T(v) for v in q];pygame.draw.polygon(s,c,pts)
  if e:pygame.draw.lines(s,INK if not glow else GD,True,pts,max(1,round(scale)))
 def loc(p,q,c,e=True):poly([o(p,*a) for a in q],c,e)
 def ln(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*scale)))
 def ell(p,x,y,rx,ry,c,edge=True):
  a=T(o(p,x-rx,y-ry));z=T(o(p,x+rx,y+ry));r=(*a,max(1,z[0]-a[0]),max(1,z[1]-a[1]));pygame.draw.ellipse(s,c,r)
  if edge:pygame.draw.ellipse(s,INK,r,max(1,round(scale)))
 def mix(a,z,t):return a[0]+(z[0]-a[0])*t,a[1]+(z[1]-a[1])*t
 def limb(a,z,w1,w2,c,sh):
  vx,vy=z[0]-a[0],z[1]-a[1];n=max(.1,math.hypot(vx,vy));nx,ny=-vy/n,vx/n
  p,q,r,t=o(a,nx*w1,ny*w1),o(z,nx*w2,ny*w2),o(z,-nx*w2,-ny*w2),o(a,-nx*w1,-ny*w1)
  poly([p,q,r,t],c);poly([p,q,z,a],sh,False)
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head']
 # Far haori flap follows torso and the far knee, not a symmetric front view.
 hem=o(mix(hip,J['ab'],.85),-16-wind,1)
 poly([o(sh,-9,-4),o(sh,-16,4),o(hip,-19-wind*.45,3),o(hem,-5,0),o(hem,8,7),o(hip,-5,5),o(sh,-2,0)],white)
 poly([o(sh,-12,3),o(hip,-14-wind*.5,4),o(hem,-2,2),o(hem,8,7),o(hip,-6,6)],shade,False)
 def leg(k):
  a,kn,ank=J['hj'+k],J['k'+k],J['a'+k];hem=mix(kn,ank,.86)
  limb(a,kn,8,11,black,dark);limb(kn,hem,11,8,black,dark)
  poly([o(a,3,1),o(kn,4,0),o(hem,3,1),o(kn,0,2)],fold,False)
  ln(o(kn,-5,3),o(hem,-4,0),fold)
  limb(hem,ank,3.4,2.6,white,shade)
  loc(ank,[(-4,-3),(2,-3),(6,0),(10,1),(10,4),(-5,4)],white)
  ln(o(ank,-5,4),o(ank,10,4),(112,81,49),2);ln(o(ank,-2,-2),o(ank,4,2),GD);ln(o(ank,4,2),o(ank,8,0),INK)
 def arm(k):
  a=o(sh,3 if k=='f' else -5,0);e,z=J['e'+k],J['h'+k];cuff=mix(e,z,.8)
  limb(a,e,7.5,10,white,shade);limb(e,cuff,10,11,white,shade)
  ln(o(e,2,-4),o(cuff,4,-5),light,2);ln(o(e,-3,5),o(cuff,-5,7),shade)
  vx,vy=z[0]-e[0],z[1]-e[1];n=max(.1,math.hypot(vx,vy));nx,ny=-vy/n,vx/n
  ln(o(cuff,nx*9,ny*9),o(cuff,-nx*9,-ny*9),black,2)
  limb(cuff,z,3.2,2.8,(228,228,224),(145,151,164))
  loc(z,[(-3,-3),(2,-3),(5,-1),(4,2),(1,4),(-3,2),(-4,0)],(232,233,228));ln(o(z,1,-1),o(z,3,1),SHADE);ln(o(z,0,1),o(z,2,3),SHADE)
 leg('b');arm('b');leg('f')
 # Black kimono remains visibly open between the captain-coat panels.
 poly([o(sh,-10,-3),o(sh,9,-2),o(ch,10,8),o(hip,10,4),o(hip,-10,4),o(ch,-11,8)],black)
 poly([o(sh,-8,-2),o(sh,-3,-2),o(ch,5,10),o(hip,-5,-5),o(hip,-10,1)],dark,False)
 poly([o(sh,8,-2),o(ch,2,10),o(hip,-7,-2),o(hip,-2,-5),o(ch,7,1)],fold,False)
 ln(o(sh,5,-1),o(ch,1,9),shade);ln(o(ch,1,9),o(hip,-5,-5),dark)
 # Sash and layered obi.
 sash=(51,71,129) if skin in ('horns','hood') else white;ss=(29,43,80) if skin in ('horns','hood') else shade
 loc(hip,[(-10,-5),(11,-4),(11,3),(-10,4)],sash);ln(o(hip,-9,-2),o(hip,10,-1),ss);ln(o(hip,-9,1),o(hip,10,2),ss)
 # Near long coat flap; folds track hip and front leg, leaving dark hakama visible.
 hem=o(mix(hip,J['af'],.82),-9-wind,1)
 poly([o(sh,-10,-3),o(sh,-3,-1),o(hip,-2,2),o(hem,5,5),o(hem,-8,8),o(hem,-14,2),o(hip,-17-wind*.4,1)],white)
 poly([o(sh,-8,0),o(hip,-13-wind*.4,2),o(hem,-13,2),o(hem,-8,6),o(hip,-5,0)],shade,False)
 ln(o(sh,-3,0),o(hip,-2,2),light,2);ln(o(hip,-2,2),o(hem,5,5),light,2)
 for j in range(3):loc(hem,[(-9+j*4,4),(-8+j*4,-3-j%2*2),(-6+j*4,5)],black,False)
 # Small far lapel visible in front of torso.
 poly([o(sh,9,-2),o(sh,13,1),o(ch,12,9),o(hip,13,3),o(hip,9,2)],white)
 # Red sheath hangs from the obi; drawn blade follows the hand during sword poses.
 base=o(hip,7,0);ang=math.radians(102+pose['lean']*.25);vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
 def B(d,n=0):return o(base,vx*d+nx*n,vy*d+ny*n)
 poly([B(0,-2.8),B(34,-2.2),B(39,0),B(34,2.2),B(0,2.8)],(129,45,60));ln(B(2,-1),B(34,-1),(207,92,106));ln(B(-10),B(-1),(105,60,131),4)
 for j in range(-9,0,2):ln(B(j,-1.5),B(j+1,1.5),GH)
 loc(base,[(-5,-3),(4,-4),(6,0),(1,5),(-4,3)],GOLD);ln(o(base,-3,-2),o(base,3,1),GH)
 arm('f')
 if pose.get('mayuri_draw',False):
  a=J['hf'];ang=math.radians(pose.get('sword_angle',0));vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
  def B(d,n=0):return o(a,vx*d+nx*n,vy*d+ny*n)
  ln(B(-8),B(5),(91,49,118),4)
  for j in range(-7,4,3):ln(B(j,-1.5),B(j+2,1.5),GH)
  poly([B(3,-5),B(8,-4),B(10,0),B(8,4),B(3,5)],GOLD)
  length=pose.get('sword_len',52);poly([B(9,-2),B(length-4,-2),B(length,0),B(length-5,2),B(9,2)],(163,180,197));ln(B(11,-1),B(length-4,-1),LIGHT)
  loc(a,[(-3,-3),(2,-3),(4,-1),(3,3),(-2,3)],(232,233,228))
 # Collar behind the mask, one large purple near-side lobe and a smaller far lobe.
 loc(sh,[(-16,-5),(-15,-13),(-8,-17),(2,-14),(11,-11),(14,-4),(7,3),(-4,4),(-13,1)],pur)
 loc(sh,[(-15,-11),(-10,-15),(-4,-12),(0,-5),(-5,1),(-12,-2)],ph,False)
 loc(sh,[(4,-12),(10,-10),(12,-4),(7,1),(2,-1)],ph,False)
 # Headgear silhouette, drawn BEFORE face so the eyes are never covered.
 if skin=='base':
  loc(h,[(-10,10),(-20,0),(-24,-13),(-22,-25),(-17,-32),(-10,-34),(-4,-31),(1,-26),(5,-31),(10,-31),(15,-25),(15,-17),(10,-8),(5,1),(-3,12),(-8,19),(-9,9)],BLUE)
  for q in [[(-21,-17),(-18,-27),(-12,-31),(-13,-20),(-7,-7),(-18,-10)],[(-18,-7),(-7,-2),(-5,7),(-10,15),(-12,3)],[(-10,-32),(-5,-29),(1,-22),(-2,-12),(-8,-17)],[(5,-30),(10,-28),(13,-23),(8,-15),(4,-13),(1,-21)]]:loc(h,q,BH,False)
  for a,z in [((-18,-24),(-11,-11)),((-20,-14),(-8,-5)),((-15,-4),(-8,9)),((-8,-28),(-2,-15)),((9,-26),(5,-16))]:ln(o(h,*a),o(h,*z),BD,1.5)
 elif skin=='hat':
  loc(h,[(-9,-10),(-34,-10),(-16,-22),(4,-29),(14,-24),(17,-17),(11,-10)],(133,43,57))
  loc(h,[(-36,-19),(-17,-27),(3,-34),(11,-32),(17,-24),(15,-16),(8,-20),(-7,-21)],white);ln(o(h,-34,-19),o(h,7,-29),light,2)
 elif skin=='horns':
  loc(h,[(-11,7),(-17,-6),(-17,-18),(-8,-24),(9,-23),(14,-15),(8,9)],GOLD)
  for i,(x,y,rx,ry) in enumerate([(-21,-22,10,7),(-15,-19,9,8),(-8,-16,8,9),(7,-19,7,7)]):
   ell(h,x,y,rx,ry,GOLD);ell(h,x-2,y-2,rx*.65,ry*.42,GH,False);ln(o(h,x+2,y-ry+2),o(h,x+4,y+ry-2),GD)
 elif skin=='hood':
  loc(h,[(-24,7),(-29,-7),(-27,-19),(-20,-29),(-8,-36),(3,-34),(13,-27),(17,-15),(13,-6),(7,10),(-4,12),(-13,3)],GOLD)
  loc(h,[(-26,-9),(-19,-27),(-7,-33),(2,-30),(-8,-20),(-17,-8)],GH,False)
  for a,z in [((-26,-5),(-9,-14)),((-25,-17),(-8,-20)),((-17,-28),(-5,-22)),((-5,-34),(1,-23)),((10,-27),(8,-19))]:ln(o(h,*a),o(h,*z),GD)
 elif skin=='masked':
  loc(h,[(-12,10),(-17,-2),(-16,-17),(-9,-25),(3,-26),(12,-19),(13,-6),(6,9)],BD)
  for i in range(3):loc(h,[(-14+i*6,-16),(-15+i*6,-29),(-10+i*6,-33),(-5+i*6,-28),(-6+i*6,-21),(-10+i*6,-18)],BLUE);ln(o(h,-12+i*6,-29),o(h,-8+i*6,-25),BH,2)
 elif glow:
  for i in range(8):
   a=math.pi+i*math.pi/7; x,y=math.cos(a)*22,math.sin(a)*23-6
   loc(h,[(x*.62,y*.62),(x*1.24,y*1.24),(x*.80-4,y*.85+5)],GH)
  ell(h,-3,-7,20,23,(255,245,160),False)
 # Single visible eye and a projecting jaw, facing right. No mirrored second eye.
 face=(35,47,81) if skin=='masked' else (23,24,31)
 loc(h,[(-10,-17),(-3,-22),(6,-21),(10,-16),(11,-8),(13,-3),(11,-1),(12,3),(8,8),(3,12),(-4,9),(-9,2),(-11,-6)],face)
 if skin in ('base','hat','horns'):
  loc(h,[(-7,-15),(-3,-16),(0,-8),(2,3),(5,9),(2,10),(-3,7),(-6,-2)],WHITE,False)
  loc(h,[(9,-14),(11,-8),(13,-3),(11,-1),(8,-4),(7,-9)],WHITE,False)
 else:
  ln(o(h,-2,-20),o(h,1,-10),WHITE);ln(o(h,1,-10),o(h,3,3),WHITE);ln(o(h,3,3),o(h,4,10),WHITE)
  loc(h,[(9,-9),(13,-3),(11,-1),(8,-3)],WHITE,False)
 # Gold ear plates and brow frame.
 if not glow:
  ell(h,-10,-5,4,7,GOLD);ln(o(h,-12,-10),o(h,-12,0),GH,2);ln(o(h,-8,-10),o(h,-8,0),GD)
 if skin=='base':
  ln(o(h,-7,-18),o(h,0,-21),GOLD,2);ln(o(h,0,-21),o(h,8,-17),GH,2);ln(o(h,1,-22),o(h,-1,-29),GOLD,2);ln(o(h,1,11),o(h,-2,16),GOLD,2)
 elif skin=='hood':
  ln(o(h,-7,-19),o(h,6,-22),GOLD,2);ln(o(h,-8,5),o(h,2,12),GOLD,2);ln(o(h,2,12),o(h,7,8),GH,2)
 # Visible eye and narrow golden grin.
 loc(h,[(2,-10),(9,-11),(10,-8),(5,-6),(2,-8)],LIGHT);ell(h,7,-8.5,1.5,1.7,(196,131,43),False);ell(h,7.5,-8.5,.55,.8,INK,False)
 loc(h,[(3,2),(11,1),(9,5),(5,6),(2,4)],GOLD,False)
 for j in range(4):ln(o(h,4+j*1.6,2),o(h,4+j*1.6,4.5),GD)
 ln(o(h,4,7),o(h,8,6),INK)
 if glow:
  for i in range(9):
   x=-24+(i*13)%47;y=-65+(i*17)%82;ell(hip,x,y,1,1,(255,255,210),False)
 return s

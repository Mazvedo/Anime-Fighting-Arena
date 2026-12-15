"""Kaigaku articulated sprite, sharing the thunder rig."""
import math,random
import pygame
OUT=(19,20,28); SKIN=(204,209,181); HI=(236,239,211)
GREEN=(37,39,42); GLO=(22,23,28); GHI=(68,72,74); DARK=(22,24,29)
BROWN=(32,35,41); BHI=(62,68,78); BLO=(20,23,30)

def off(p,x,y):return (p[0]+x,p[1]+y)
def lerp(a,b,u):return (a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u)
def norm(a,b):
 x,y=b[0]-a[0],b[1]-a[1]; l=max(.1,math.hypot(x,y));return (x/l,y/l)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 b=rig.get('scale',1.0); S=scale; dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 surf=pygame.Surface((round(canvas[0]*S),round(canvas[1]*S)),pygame.SRCALPHA)
 def T(p):return round((dx+p[0]*b)*S),round((dy+p[1]*b)*S)
 def poly(pts,c,edge=True):
  pts=[T(p) for p in pts];pygame.draw.polygon(surf,c,pts)
  if edge:pygame.draw.lines(surf,OUT,True,pts,max(1,round(S)))
 def P(p,pts,c,edge=True):poly([off(p,*q) for q in pts],c,edge)
 def line(a,z,c,w=1):pygame.draw.line(surf,c,T(a),T(z),max(1,round(w*S)))
 def quad(a,z,w1,w2):
  ux,uy=norm(a,z);nx,ny=-uy,ux
  return (off(a,nx*w1,ny*w1),off(a,-nx*w1,-ny*w1),off(z,-nx*w2,-ny*w2),off(z,nx*w2,ny*w2))
 def limb(a,z,w1,w2,c,hi=None):
  q=quad(a,z,w1,w2);poly(q,c)
  if hi:poly([q[0],a,z,q[3]],hi,False)
 def checker(q,cols,rows,shift=0,shadow=False):
  a,b,c,d=q
  poly(q,GLO if shadow else GREEN)
  # Broad dark fabric planes, without Zenitsu's triangular pattern.
  poly([a,lerp(a,b,.29),lerp(d,c,.45),d],(45,48,53) if shadow else (66,70,73),False)
  poly([lerp(a,b,.65),b,c,lerp(d,c,.72)],(18,20,26),False)
  pygame.draw.lines(surf,OUT,True,[T(p) for p in q],max(1,round(S)))
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];u=pose.get('tan_u',0);power=pose.get('tan_power',0)
 flow=max(0,pose.get('lean',0))*.38+power*math.sin(u*28)*3
 # Back hem of the haori, flowing opposite the movement, never obscures face.
 back=(off(sh,-10,-3),off(ch,-2,1),off(hip,-3,20),off(hip,-22-flow,15))
 checker(back,3,4,1,True)
 P(hip,[(-22-flow,15),(-3,20),(-6,15),(-20-flow,11)],(51,55,62),False)
 for k in ('b','f'):
  hj,kn,an,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k]
  limb(hj,kn,8.5 if k=='f' else 6.9,9.1 if k=='f' else 7.2,BROWN if k=='f' else BLO,BHI if k=='f' else BROWN)
  calf=lerp(kn,an,.55);limb(kn,calf,9.1 if k=='f' else 7.2,5.6 if k=='f' else 4.8,BROWN if k=='f' else BLO,BHI if k=='f' else BROWN)
  checker(quad(calf,an,4.8,3.9),1,3,0,k=='b')
  ux,uy=norm(calf,an);nx,ny=-uy,ux
  for j in range(1,5):
   q=lerp(calf,an,j/5);line(off(q,nx*4,ny*4),off(q,-nx*4+ux*1.5,-ny*4+uy*1.5),(94,101,117))
  P(an,[(-4,-1),(3,-2),(7,0),(9,3),(8,5),(-5,5)],(33,47,75));line(off(an,-3,3),off(toe,3,3),(72,105,160),2);line(off(an,-4,5),off(toe,3,5),OUT);line(off(an,0,0),off(toe,1,3),(102,134,182))
 def arm(k):
  e,hand=J['e'+k],J['h'+k];root=off(sh,3 if k=='f' else -4,0);q=lerp(e,hand,.75)
  checker(quad(root,e,6.5 if k=='f' else 4.9,6.2 if k=='f' else 4.7),2,2,0 if k=='f' else 1,k=='b')
  checker(quad(e,q,6.2 if k=='f' else 4.7,5.1 if k=='f' else 4.0),2,2,1 if k=='f' else 0,k=='b')
  limb(q,hand,4.1,3.6,(205,209,210),(244,244,234));P(hand,[(-3,-3),(2,-4),(5,-1),(5,3),(2,5),(-3,3)],SKIN)
  line(off(hand,-1,-2),off(hand,3,-1),HI)
 if pose.get('tan_twohand'):
  # Keep the second hand visually attached to the hilt on the two-handed animation.
  J=dict(J); ang=math.radians(pose.get('sword_angle',-52));hand=J['hf']
  J['hb']=off(hand,-math.cos(ang)*6,-math.sin(ang)*6)
  J['eb']=lerp(J['eb'],lerp(off(sh,-4,0),J['hb'],.5),.65)
 arm('b')
 # uniform and two independently patterned lapels
 poly([off(sh,-8,-4),off(sh,7,-4),off(sh,10,3),off(hip,8,3),off(hip,-8,3)],BROWN)
 poly([off(sh,0,-4),off(sh,7,-3),off(hip,7,1),off(hip,1,1)],BHI,False)
 checker((off(sh,-10,-4),off(sh,-3,-2),off(hip,-1,12),off(hip,-17-flow*.6,11)),2,4,0)
 checker((off(sh,5,-3),off(sh,9,-3),off(hip,12,10),off(hip,6,11)),1,4,1,True)
 # White long lapels curve down to the braided blue obi.
 poly([off(sh,-6,-4),off(sh,-3,-4),off(ch,-1,7),off(hip,2,0),off(hip,-3,2),off(ch,-6,7)],(234,235,224))
 poly([off(sh,4,-4),off(sh,7,-3),off(ch,5,8),off(hip,2,1),off(hip,0,-2),off(ch,2,7)],(205,211,212))
 for j in range(3):
  p=lerp(off(sh,0,-1),off(ch,3,3),j/3);line(off(p,-2,1),off(p,4,2),(72,137,147))
 poly([off(h,-3,6),off(h,4,6),off(sh,5,-1),off(sh,-3,0)],BROWN)
 line(off(sh,-1,-4),off(sh,5,-3),(222,223,213),2)
 for j in range(3):
  p=lerp(off(sh,4,0),off(hip,4,-1),(j+1)/5);line(p,off(p,1,0),(216,211,204))
 P(hip,[(-9,-4),(9,-4),(10,2),(7,5),(-9,3)],(50,78,145))
 for j in range(-8,9,3):
  line(off(hip,j,-3),off(hip,j+2,2),(82,119,187),1)
  line(off(hip,j,2),off(hip,j+2,-3),(33,54,108),1)
 for dx0,fl in [(2,0),(7,2)]:
  top=off(hip,dx0,1);end=off(hip,dx0+3-flow*.18,21+fl)
  limb(top,end,2.7,2.4,(47,73,141),(79,113,176))
  for j in range(1,7):
   q=lerp(top,end,j/7);line(off(q,-2,-1),off(q,2,1),(34,55,112))
 P(hip,[(3,-5),(8,-5),(11,0),(9,4),(4,4),(1,0)],(64,96,165))
 arm('f')
 # Kaigaku's angular 3/4 face, dark short hair and green demon eyes.
 P(h,[(-12,4),(-15,-2),(-12,-8),(-14,-12),(-8,-13),(-5,-17),(0,-15),(5,-18),(9,-14),(13,-12),(11,-8),(15,-5),(11,0),(12,5),(8,8),(6,12),(-2,10),(-8,12),(-9,6)],(27,27,32))
 P(h,[(-8,-5),(-4,-11),(3,-11),(9,-7),(11,-2),(10,4),(6,8),(3,10),(-2,8),(-7,5),(-9,0)],SKIN)
 P(h,[(-7,-4),(-4,-4),(-3,1),(0,6),(3,9),(-2,8),(-7,5)],(159,167,148),False)
 P(h,[(0,-8),(7,-7),(9,-3),(9,3),(5,7),(3,8),(1,6)],HI,False)
 P(h,[(-10,0),(-7,-1),(-5,2),(-7,5),(-10,3)],(177,181,157))
 # Facial markings are dark tapering strokes, clear of the pupils.
 P(h,[(-7,-5),(-5,-3),(-6,0),(-8,2),(-5,3),(-7,5),(-9,3),(-9,0)],(48,56,58),False)
 P(h,[(8,-7),(9,-3),(8,0),(10,1),(8,3),(9,5),(6,6),(7,3),(6,1)],(42,48,48),False)
 P(h,[(-1,-7),(1,-5),(0,-3),(-2,-4)],(52,57,54),False)
 # Jagged fringe and side locks, with clusters of slate highlights.
 P(h,[(-13,-3),(-13,-10),(-8,-14),(-3,-16),(3,-15),(7,-16),(12,-11),(13,-6),(11,-4),(8,-7),(7,-4),(4,-8),(2,-5),(-1,-9),(-3,-5),(-6,-9),(-8,-4),(-9,1),(-11,6),(-12,2)],(36,36,41))
 P(h,[(-11,-10),(-6,-14),(1,-14),(6,-12),(1,-12),(-4,-11),(-9,-7)],(67,68,73),False)
 P(h,[(5,-14),(10,-11),(11,-7),(8,-9),(5,-10)],(76,75,79),False)
 P(h,[(-11,-3),(-9,0),(-10,6),(-8,8),(-11,7)],(36,36,41))
 # The far eye is shorter, preserving the 3/4 perspective.
 for ex,ww in [(-4,5),(4,4)]:
  P(h,[(ex,-2),(ex+ww-1,-1),(ex+ww-1,2),(ex+1,2),(ex,0)],OUT,False)
  P(h,[(ex+1,-1),(ex+ww-1,0),(ex+ww-1,1),(ex+1,1)],(224,235,212),False)
  line(off(h,ex+ww-2,0),off(h,ex+ww-2,2),(42,123,82))
  line(off(h,ex+ww-2,1),off(h,ex+ww-2,1),(128,213,137))
  line(off(h,ex,-3),off(h,ex+ww-1,-2),OUT)
 line(off(h,3,3),off(h,4,4),(145,155,134))
 line(off(h,1,6),off(h,5,6),(58,64,58));line(off(h,5,6),off(h,7,5),(58,64,58))
 # Black Nichirin blade follows wrist and interpolated animation angles.
 hand=J['hf']; ang=math.radians(pose.get('sword_angle',-52));vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
 root=off(hand,vx*3,vy*3);tip=off(root,vx*41,vy*41);bend=off(root,vx*31-nx*1.5,vy*31-ny*1.5)
 line(off(hand,-vx*8,-vy*8),root,(50,40,32),4)
 for j in range(3):
  pp=off(hand,-vx*(2+j*2),-vy*(2+j*2));line(off(pp,nx*1.5,ny*1.5),off(pp,-nx*1.5,-ny*1.5),(205,167,71))
 poly([off(root,nx*5,ny*5),off(root,-nx*5,-ny*5),off(root,-nx*5+vx*2,-ny*5+vy*2),off(root,nx*5+vx*2,ny*5+vy*2)],(155,129,63))
 poly([off(root,nx*1.8,ny*1.8),off(root,-nx*1.8,-ny*1.8),bend,tip,off(bend,nx*2.3,ny*2.3)],(25,30,48));line(off(root,nx*1.7,ny*1.7),off(bend,nx*2.3,ny*2.3),(49,77,142));line(off(bend,nx*2.3,ny*2.3),tip,(91,111,163))
 return surf



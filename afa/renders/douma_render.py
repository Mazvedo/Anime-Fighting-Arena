"""Douma: articulated original pixel art, golden fans and ice effects."""
import math
import pygame
from renders.tokito_render import off,mix,unit,pts,rgba
from renders.kokushibo_render import arc as _arc
OUT=(24,19,31); SK=(240,225,211); SS=(185,157,153); SH=(255,242,221)
ICE=(165,230,255); WHITE=(244,254,255); BLUE=(66,147,221); GOLD=(231,182,66)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
 b=rig.get('scale',1.);S=scale;dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 s=pygame.Surface((round(canvas[0]*S),round(canvas[1]*S)),pygame.SRCALPHA)
 def T(p):return round((dx+p[0]*b)*S),round((dy+p[1]*b)*S)
 def poly(q,c,e=True):
  ps=[T(p) for p in q];pygame.draw.polygon(s,c,ps)
  if e:pygame.draw.lines(s,OUT,True,ps,max(1,round(S)))
 def P(p,q,c,e=True):poly([off(p,*a) for a in q],c,e)
 def line(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(S*w)))
 def quad(a,z,w1,w2):
  ux,uy=unit(a,z);nx,ny=-uy,ux;return [off(a,nx*w1,ny*w1),off(a,-nx*w1,-ny*w1),off(z,-nx*w2,-ny*w2),off(z,nx*w2,ny*w2)]
 def limb(a,z,w1,w2,c,hi):
  q=quad(a,z,w1,w2);poly(q,c);poly([q[0],mix(q[0],q[1],.34),mix(q[3],q[2],.34),q[3]],hi,False)
 h,sh,hip=J['head'],J['sh'],J['hip'];flow=max(0,pose['lean'])*.45+pose.get('ice_power',0)*5*math.sin(pose.get('ice_phase',0))
 # Long dark ceremonial cape with lilac lining, follows the torso and speed.
 poly([off(sh,-10,-3),off(sh,9,-4),off(hip,20,24),off(hip,5,17),off(hip,-13-flow,26),off(hip,-25-flow,17)],(39,28,48))
 poly([off(sh,-8,0),off(hip,-21-flow,17),off(hip,-13-flow,22),off(hip,-7,3)],(77,55,87),False)
 poly([off(sh,7,0),off(hip,16,18),off(hip,9,14),off(hip,4,0)],(66,47,74),False)
 # pale, voluminous pleated trousers and black shoes
 for k,sgn in [('b',-1),('f',1)]:
  hj,kn,an=J['hj'+k],J['k'+k],J['a'+k];hj=off(hj,sgn,0);kn=off(kn,sgn,0);an=off(an,sgn,0);cuff=mix(kn,an,.88)
  base=(150,145,148) if k=='b' else (199,191,180);hi=(190,184,174) if k=='b' else (231,223,210)
  limb(hj,kn,8.5,11.4,base,hi);limb(kn,cuff,11.4,10.4,base,hi)
  for v in (.17,.53,.80):
   q=quad(hj,cuff,8.5,10.3);line(mix(q[0],q[1],v),mix(q[3],q[2],v), (120,115,121))
  limb(cuff,an,4.4,3.7,(46,42,48),(67,62,66));P(an,[(-4,-2),(3,-2),(8,1),(8,4),(-5,4)],(35,32,38));line(off(an,-4,3),off(an,6,3),(76,68,77))
 # Two golden articulated folding fans. Alternating dark ribs and decorative petals.
 def fan(hand,ang,far):
  a=math.radians(ang);r=13.5 if far else 16; n=10
  def q(radius,t):return off(hand,math.cos(t)*radius,math.sin(t)*radius)
  points=[q(r,a-1.05+i*2.1/n) for i in range(n+1)]
  poly([hand]+points,(170,113,45) if far else (225,175,65))
  for i in range(n):
   t=a-1.05+i*2.1/n;t2=t+2.1/n
   poly([hand,q(r-1,t),q(r-1,t2)],(243,204,99) if i%2==0 else (199,144,49),False)
   line(hand,q(r-1,t),(112,67,39))
   if i%2==0:
    center=q(r*.72,(t+t2)/2);P(center,[(-1,-1),(1,-1),(2,0),(0,2),(-2,0)],(143,65,62),False)
  for i in range(n):line(points[i],points[i+1],(255,232,158))
  line(off(hand,-math.cos(a)*3,-math.sin(a)*3),hand,(105,65,36),3)
 def arm(k):
  sx=4 if k=='f' else -6;root=off(sh,sx,0);el=off(J['e'+k],sx,1);hand=off(J['h'+k],sx-1 if k=='f' else sx,1)
  limb(root,el,5.8,5.6,(145,31,51) if k=='b' else (171,42,60),(207,62,79));limb(el,mix(el,hand,.81),5.4,4.1,(166,39,58),(202,57,76));limb(mix(el,hand,.77),hand,4.3,3.4,(31,27,40),(63,51,67));P(hand,[(-3,-3),(2,-3),(3,-1),(2,3),(-2,3)],SK)
  fan(hand,pose.get('sword_angle',-55) if k=='f' else -pose.get('sword_angle',-55)-120,k=='b')
 arm('b')
 limb(off(sh,0,-3),off(hip,0,-1),10.5,8.5,(154,33,53),(193,50,67))
 P(sh,[(-8,-6),(8,-6),(10,-1),(5,6),(0,2),(-5,5),(-9,2)],(37,29,43))
 # stole with rectangular motifs
 for side in (-1,1):
  a=off(sh,side*8,-4);z=off(hip,side*(10 if side>0 else 13)-flow*.12,17);q=quad(a,z,2.7,3.3);poly(q,(185,145,190));
  for i in range(5):
   v=(i+.5)/5;pt=mix(a,z,v);q2=quad(off(pt,0,-2),off(pt,0,2),1.05,1.05);poly(q2,(76,49,87),False)
 P(hip,[(-8,-3),(8,-3),(8,1),(-8,1)],(221,215,202));P(hip,[(1,-3),(5,-3),(5,1),(1,1)],(238,231,218));line(off(hip,2,-2),off(hip,4,0),(158,150,149))
 arm('f')
 # Light platinum hair, long side locks, small black-and-gold ceremonial crown.
 P(h,[(-10,-11),(-13,-17),(-7,-16),(-3,-20),(3,-17),(9,-18),(13,-12),(12,-6),(15,-1),(10,0),(12,7),(8,8),(10,16),(5,14),(3,23),(-1,12),(-8,19),(-8-flow*.3,10),(-16-flow*.4,17),(-12,6),(-14,0)],(174,167,159))
 # High black collar covers the neck; face stays in front of the collar.
 poly([off(h,-5,8),off(h,7,7),off(sh,7,-3),off(sh,5,3),off(sh,-5,3),off(sh,-7,-2)],(37,29,43))
 poly([off(h,-4,9),off(h,-1,10),off(sh,-2,1),off(sh,-5,-1)],(63,51,67),False)
 P(h,[(-9,-9),(-5,-13),(5,-14),(11,-9),(12,-4),(10,4),(7,8),(3,11),(-2,9),(-7,5),(-9,0)],SK)
 P(h,[(-9,-8),(-5,-9),(-5,3),(-1,9),(-7,5),(-9,0)],SS,False)
 P(h,[(1,-12),(8,-10),(10,-5),(9,3),(6,7),(2,6)],SH,False)
 # Rainbow irises in separate narrow eyes, offset for 3/4 perspective.
 for xx,ww in [(-2.9,3.25),(7.0,2.25)]:
  yy=-2.1 if xx<0 else -2.5
  P(h,[(xx-ww-.3,yy-1),(xx+ww,yy-1.1),(xx+ww,yy+.6),(xx,yy+2),(xx-ww,yy+1)],OUT,False)
  P(h,[(xx-ww+.2,yy-.45),(xx+ww-.25,yy-.55),(xx+ww-.4,yy+.5),(xx,yy+1.3),(xx-ww+.4,yy+.6)],WHITE,False)
  line(off(h,xx+.2,yy-.6),off(h,xx+.2,yy+.15),(225,161,79),2);line(off(h,xx+.2,yy+.1),off(h,xx+.2,yy+1.1),(129,193,188),2);line(off(h,xx+.3,yy+.3),off(h,xx+.3,yy+.3),(174,112,199))
  line(off(h,xx-ww,yy-2),off(h,xx+ww,yy-2.4),(104,90,94))
 line(off(h,4.5,2),off(h,6,3),SS);line(off(h,1,5.5),off(h,5,6),(115,73,83));line(off(h,5,6),off(h,7,5),(115,73,83));line(off(h,2,6.5),off(h,5,6.5),SH);line(off(h,1,5.8),off(h,6,5.8),(253,246,231))
 # side-swept bangs leave both eyes visible
 P(h,[(-13,-7),(-15,-12),(-8,-13),(-12,-17),(-4,-17),(0,-19),(5,-15),(12,-17),(13,-11),(9,-7),(3,-8),(-1,-6),(-8,-5),(-6,-8),(-11,-4)],(225,220,201))
 P(h,[(-12,-11),(-6,-14),(4,-15),(0,-11),(-6,-8)],(250,244,226),False)
 P(h,[(10,-10),(13,-8),(11,-3),(12,5),(8,11),(7,6),(9,0)],(213,207,193));P(h,[(-10,-5),(-7,-2),(-8,9),(-13,13),(-11,5)],(203,195,180))
 P(h,[(-7,-15),(-9,-22),(-3,-21),(1,-25),(6,-21),(11,-22),(10,-15),(5,-16),(1,-18),(-3,-16)],(45,32,49));line(off(h,-9,-22),off(h,-3,-21),GOLD);line(off(h,-3,-21),off(h,1,-25),GOLD);line(off(h,1,-25),off(h,6,-21),GOLD);line(off(h,6,-21),off(h,11,-22),GOLD);line(off(h,1,-24),off(h,2,-19),(180,135,55))
 return s

def crystal(l,x,y,h,w,k,angle=0):
 if k<=.01:return
 ca,sa=math.cos(angle),math.sin(angle)
 def tr(u,v):return (x+u*ca-v*sa,y+u*sa+v*ca)
 q=[tr(-w*.5,0),tr(-w*.62,-h*.48),tr(-w*.18,-h),tr(w*.58,-h*.52),tr(w*.44,0)]
 pygame.draw.polygon(l,rgba(BLUE,205*k),pts(q));pygame.draw.polygon(l,rgba(ICE,238*k),pts([q[0],q[2],q[3],q[4]]));pygame.draw.polygon(l,rgba(WHITE,245*k),pts([q[2],q[3],tr(w*.02,-h*.16)]));pygame.draw.lines(l,rgba(WHITE,235*k),True,pts(q),1)

def icefield(l,x,y,d,k,phase,width=260):
 if k<=.01:return
 # irregular flat ice slab, bright white lip and turquoise interior
 for j,col in enumerate(((58,120,199),(116,210,252),(205,249,255),WHITE)):
  r=width*(1-.075*j);q=[]
  for i in range(42):
   a=i*math.tau/42;rr=1+.065*math.sin(i*2.8);q.append((x+d*r*.5*math.cos(a)*rr,y-2+12*(1-j*.12)*math.sin(a)*rr))
  pygame.draw.polygon(l,rgba(col,(155+29*j)*k),pts(q))
 for i in range(10):
  xx=x+d*(i-4.5)*width/11;yy=y-3+math.sin(i*2.7)*5;pygame.draw.line(l,rgba(BLUE,160*k),(round(xx),round(yy)),(round(xx+d*width*.09),round(yy-5)),1)

def snow(l,x,y,d,k,phase,n=22,span=180):
 for i in range(n):
  t=(i*.618+phase*.08)%1;xx=x+d*(8+span*t);yy=y-12-(i*17%85)+7*math.sin(i+phase*.45);r=1+i%3
  c=rgba(WHITE,(120+i%4*40)*k);pygame.draw.line(l,c,(round(xx-r),round(yy)),(round(xx+r),round(yy)),1);pygame.draw.line(l,c,(round(xx),round(yy-r)),(round(xx),round(yy+r)),1)

def frostcloud(l,x,y,d,k,phase):
 for i in range(16):
  t=(i*.127+phase*.055)%1;px=x+d*(16+240*t);py=y-40+math.sin(i*2.4+phase*.3)*18;r=6+int(10*t)
  pygame.draw.circle(l,rgba((94,191,247),65*k),(round(px),round(py)),r+4);pygame.draw.circle(l,rgba(ICE,100*k),(round(px),round(py)),r);pygame.draw.circle(l,rgba(WHITE,125*k),(round(px),round(py-3)),max(2,r//2))
 snow(l,x,y,d,k,phase,34,250)

def lotus(l,x,y,k,phase,r=33):
 for i in range(9):
  a=(i-4)*.32;crystal(l,x,y,r*(.85+.25*math.sin(i+phase)**2),r*.37,k,a)
 pygame.draw.circle(l,rgba(WHITE,235*k),(round(x),round(y-4)),max(2,round(r*.13)))

def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='douma':return False
 from settings import GROUND_Y
 from characters.douma import animation,spec
 from player import phase_u
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;m=f.move if f.state=='attack' else None;pos=(round(x-frame.get_width()/2),round(y-gy));w,h=s.get_size()
 if not m or not spec(m.slot):s.blit(frame,pos);return True
 u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);k=p['ice_power'];phase=p['ice_phase'];style=p['ice_style'];l=pygame.Surface((w,h),pygame.SRCALPHA)
 if style=='final':
  fade=max(0,min(1,u*7,(1-u)*7));l.fill((12,29,59,round(150*fade)));s.blit(l,(0,0));l=pygame.Surface((w,h),pygame.SRCALPHA)
  style=('mist','lotus','clone','rain','pillar')[min(4,int(phase*5/max(1,spec(m.slot)[2])))]
 if style in ('field','clone','pillar','rain','dash','lotus') and m.cost:
  icefield(l,x+d*(105 if style!='dash' else 48),y,d,k,phase,260 if m.cost>=50 else 180);s.blit(l,(0,0));l=pygame.Surface((w,h),pygame.SRCALPHA)
 if style in ('dash','clone') and k>.02:
  for i in (3,2,1):
   ghost=frame.copy();ghost.set_alpha(round(k*(115 if style=='clone' else 95-i*19)));s.blit(ghost,(pos[0]+d*i*(63 if style=='clone' else -17),pos[1]))
 s.blit(frame,pos)
 if k<=.01:return True
 if style in ('cut','rise','dash','dance'):
  _arc(l,x+d*20,y-49,d,49 if style=='cut' else 68,48 if style=='rise' else 25,-2.4+phase*.5,3.9,k,6,'cyan')
  snow(l,x,y,d,k,phase,12,92)
 elif style=='mist':frostcloud(l,x,y,d,k,phase)
 elif style=='lotus':
  for i in range(3):lotus(l,x+d*(36+i*48),y-7,k,phase+i,32+i*7)
  snow(l,x,y,d,k,phase,25,170)
 elif style in ('pillar','field','rain','clone'):
  for i in range(7 if m.cost>=50 else 5):
   t=(phase*.19+i*.23)%1;px=x+d*(38+i*31);r=30+(i*23%65)
   if style=='rain':crystal(l,px,y-120+110*t,r,13+i%3*3,k,math.pi+(.13 if i%2 else -.12))
   elif style=='field':crystal(l,px,y-4,10+26*math.sin(math.pi*t),13,k,(i-3)*.12)
   elif style=='clone':lotus(l,px,y-6,k,phase+i,20+i%3*6)
   else:crystal(l,px,y-3,r*(.7+.3*math.sin(math.pi*t)),18+i%3*4,k,(i-3)*.11)
  snow(l,x,y,d,k,phase,35,250)
 s.blit(l,(0,0));return True

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
 k=max(0,1-age/max(.01,life));l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 for i in range(9 if heavy else 5):
  a=i*math.tau/(9 if heavy else 5);r=(22 if heavy else 11)*(1+.6*(1-k));px=x+math.cos(a)*r;py=y+math.sin(a)*r;crystal(l,px,py,12 if heavy else 7,4,k,a+math.pi/2)
 pygame.draw.circle(l,rgba(WHITE,220*k),(round(x),round(y)),max(2,round(7*k)));s.blit(l,(0,0))

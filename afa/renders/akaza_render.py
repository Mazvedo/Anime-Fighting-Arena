"""Akaza: original articulated pixel sprite and abstract blue arcade effects."""
import math
import pygame
from renders.tokito_render import off,mix,unit,pts,rgba
OUT=(24,21,38); SK=(218,222,204); HI=(244,241,221); SHA=(152,163,153); NAVY=(36,60,106); NL=(65,91,145)
PINK=(194,55,100); PH=(240,100,145); PD=(109,32,65); WHITE=(240,242,247); BLUE=(52,145,255); CYAN=(125,224,255)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
 b=rig.get('scale',1.);S=scale;dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 s=pygame.Surface((round(canvas[0]*S),round(canvas[1]*S)),pygame.SRCALPHA)
 def T(p):return round((dx+p[0]*b)*S),round((dy+p[1]*b)*S)
 def poly(q,c,e=True):
  ps=[T(p) for p in q];pygame.draw.polygon(s,c,ps)
  if e:pygame.draw.lines(s,OUT,True,ps,max(1,round(S)))
 def P(p,q,c,e=True):poly([off(p,*a) for a in q],c,e)
 def line(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(S*w)))
 def circle(p,r,c):pygame.draw.circle(s,c,T(p),max(1,round(r*b*S)))
 def quad(a,z,w1,w2):
  ux,uy=unit(a,z);nx,ny=-uy,ux;return [off(a,nx*w1,ny*w1),off(a,-nx*w1,-ny*w1),off(z,-nx*w2,-ny*w2),off(z,nx*w2,ny*w2)]
 def limb(a,z,w1,w2,c,light):
  q=quad(a,z,w1,w2);poly(q,c);poly([q[0],mix(q[0],q[1],.36),mix(q[3],q[2],.4),q[3]],light,False);return q
 def bands(q,vs):
  for v in vs:
   t=min(.97,v+.12);poly([mix(q[0],q[3],v),mix(q[1],q[2],v),mix(q[1],q[2],t),mix(q[0],q[3],t)],NAVY,False)
 h,sh,hip=J['head'],J['sh'],J['hip']
 for side in ('b','f'):
  sg=1 if side=='f' else -1;hj,kn,an=J['hj'+side],J['k'+side],J['a'+side];hj=off(hj,sg*2,0);kn=off(kn,sg*1,0);an=off(an,sg,0);cuff=mix(kn,an,.56)
  base=(181,181,198) if side=='b' else (218,218,230);light=(220,221,233) if side=='b' else (248,246,250)
  q=limb(hj,kn,8,11,base,light);poly([q[1],mix(q[1],q[0],.36),mix(q[2],q[3],.22),q[2]],(146,148,174),False)
  circle(kn,10.5,base);q=limb(kn,cuff,11,8,base,light);poly([q[0],mix(q[0],q[1],.35),mix(q[2],q[3],.44),q[3]],(155,157,180),False)
  q=limb(cuff,an,4.5,3.5,SHA if side=='b' else SK,SK if side=='b' else HI);bands(q,[.1])
  P(an,[(-4,-2),(3,-2),(8,0),(9,3),(6,4),(-4,4)],SK);P(an,[(3,1),(8,0),(9,3),(6,4),(3,3)],NAVY,False)
  for i in range(4):
   pt=off(an,-5+i*3,-4+(.7 if i in (1,2) else 0));circle(pt,2.1,OUT);circle(pt,1.65,PINK);circle(off(pt,-.5,-.7),.7,PH)
 def arm(side):
  sg=1 if side=='f' else -1;sx=5 if sg>0 else -6;root=off(sh,sx,0);e=off(J['e'+side],sx,1);hand=off(J['h'+side],sx,1)
  q=limb(root,e,6.4,5.6,SK if sg>0 else SHA,HI if sg>0 else SK);bands(q,[.12,.60]);circle(e,5.1,SK);q=limb(e,hand,5.5,3.9,SK,HI);bands(q,[.22,.66]);
  P(hand,[(-4,-3),(1,-4),(4,-2),(5,1),(3,4),(-2,4),(-4,2)],NAVY);P(hand,[(-2,-2),(2,-3),(3,0),(0,2),(-3,1)],NL,False)
  for x in (-1,1,3):line(off(hand,x,-2),off(hand,x+1,-1),PINK)
 arm('b')
 # Torso and layered sleeveless magenta vest, offset to preserve three-quarter perspective.
 q=quad(off(sh,0,-3),off(hip,0,-1),11,8);poly(q,SK);poly([q[0],mix(q[0],q[1],.40),mix(q[3],q[2],.35),q[3]],SHA,False)
 for v in (.17,.38,.59,.79):
  for lo,hi in ((.06,.38),(.57,.95)):
   a=mix(q[0],q[3],v);z=mix(q[1],q[2],v);line(mix(a,z,lo),mix(a,z,hi),NAVY,2)
 line(mix(q[0],q[1],.48),mix(q[3],q[2],.48),NAVY,2)
 poly([off(sh,-12,-5),off(sh,-4,-5),off(sh,-5,6),off(hip,-4,-1),off(hip,-10,1),off(hip,-12,-8)],PD)
 poly([off(sh,-11,-4),off(sh,-6,-4),off(hip,-7,-1),off(hip,-10,-3)],PINK,False)
 poly([off(sh,4,-5),off(sh,12,-4),off(sh,9,7),off(hip,8,2),off(hip,4,-1),off(sh,4,4)],PINK)
 poly([off(sh,5,-4),off(sh,9,-3),off(hip,7,-2),off(hip,5,-2)],PH,False)
 P(hip,[(-9,-2),(10,-2),(10,2),(-9,2)],(31,112,111));line(off(hip,-8,-1),off(hip,9,-1),(87,178,155))
 for sx in (-5,5):
  P(hip,[(sx-2,1),(sx+2,1),(sx+3,9),(sx-3,9)],PD);line(off(hip,sx,3),off(hip,sx+1,8),PH);circle(off(hip,sx,0),2,(53,153,141))
 arm('f')
 poly([off(h,-5,7),off(h,6,7),off(sh,6,-3),off(sh,-5,-3)],SK);line(off(h,-5,9),off(h,6,9),NAVY,2)
 # Six directional face markings, narrow two-colour golden eyes and a pink hair silhouette.
 P(h,[(-10,-5),(-12,-10),(-8,-15),(-1,-16),(8,-13),(11,-5),(10,4),(7,8),(-7,6)],PD)
 P(h,[(-8,-8),(-2,-11),(6,-9),(10,-5),(11,-1),(9,1),(9,6),(5,10),(1,10),(-5,7),(-8,3)],SK)
 P(h,[(-2,-9),(6,-7),(9,-3),(9,2),(7,7),(4,9),(0,7),(-2,2)],HI,False)
 # Narrow parallel stripes, following forehead and cheek contours in 3/4.
 P(h,[(-8,-8),(-7,-9),(-6,-5),(-5,-3),(-6,-2),(-8,-5)],NAVY,False)
 line(off(h,-4,-10),off(h,-4,-6),NAVY);line(off(h,-4,-6),off(h,-3,-3),NAVY)
 P(h,[(0,-11),(1,-10),(1,-6),(2,-3),(1,0),(0,0),(-1,-6)],NAVY,False)
 line(off(h,5,-9),off(h,4,-5),NAVY);line(off(h,4,-5),off(h,3,-3),NAVY)
 line(off(h,8,-7),off(h,7,-5),NAVY);line(off(h,7,-5),off(h,6,-4),NAVY)
 # Separate curved cheek bands, following the jaw without covering the mouth.
 P(h,[(-8,0),(-7,1),(-5,3),(-3,4),(-3,5),(-6,4),(-8,2)],NAVY,False)
 line(off(h,-7,4),off(h,-5,6),NAVY);line(off(h,-5,6),off(h,-2,7),NAVY)
 line(off(h,9,1),off(h,7,3),NAVY);line(off(h,7,3),off(h,5,2),NAVY)
 line(off(h,9,4),off(h,7,5),NAVY);line(off(h,7,5),off(h,5,3),NAVY)
 line(off(h,7,7),off(h,5,5),NAVY)
 # Compact almond-shaped eyes. Far eye slightly narrower, matching the face angle.
 P(h,[(-6,-2),(-4,-2),(-1,-1),(-1,1),(-4,1),(-6,0)],OUT,False)
 P(h,[(-5,-1),(-4,-1),(-2,0),(-4,0)],WHITE,False)
 P(h,[(3,-1),(6,-2),(9,-3),(9,-1),(7,1),(3,1)],OUT,False)
 P(h,[(4,0),(6,-1),(8,-2),(8,-1),(7,0)],WHITE,False)
 line(off(h,-4,-1),off(h,-3,0),(225,151,39))
 line(off(h,-3,0),off(h,-3,0),(255,213,73))
 line(off(h,6,-1),off(h,6,0),(225,151,39))
 line(off(h,7,-1),off(h,7,0),(255,213,73))
 # Keep the magenta brows slim and independent from the blue markings.
 line(off(h,-6,-3),off(h,-2,-2),PINK);line(off(h,4,-2.8),off(h,8,-4),PINK)
 line(off(h,2,4),off(h,3,4),SHA);line(off(h,2,6),off(h,6,5),(103,58,77));line(off(h,3,6),off(h,5,6),WHITE)
 P(h,[(-10,-3),(-12,-6),(-15,-9),(-11,-10),(-14,-15),(-8,-14),(-10,-20),(-4,-17),(-1,-22),(2,-18),(7,-21),(8,-16),(13,-17),(12,-13),(16,-11),(12,-8),(14,-5),(9,-6),(7,-10),(3,-8),(1,-12),(-3,-8),(-5,-11),(-8,-6)],PINK)
 P(h,[(-11,-10),(-8,-14),(-9,-18),(-5,-15),(-1,-19),(2,-15),(6,-18),(8,-14),(12,-14),(9,-11),(4,-13),(0,-10),(-3,-13),(-7,-9)],PH,False)
 P(h,[(4,-13),(8,-12),(12,-9),(13,-6),(9,-7),(7,-10)],PD,False)
 return s

def path(s,points,k,width=2):
 if k<=0 or len(points)<2:return
 points=pts(points);pygame.draw.lines(s,rgba(BLUE,80*k),False,points,width+5);pygame.draw.lines(s,rgba(CYAN,180*k),False,points,width+2);pygame.draw.lines(s,rgba(WHITE,250*k),False,points,width)
def ellipse(s,x,y,rx,ry,k,phase=0,span=math.tau,width=2):
 if k<=.01:return
 points=[];outer=[];inner=[]
 for i in range(49):
  t=i/48;a=phase+span*t;v=math.sin(math.pi*t)**.75 if span<6 else 1.;w=(width*2.8+2)*v*k+.4
  px=x+rx*math.cos(a);py=y+ry*math.sin(a);points.append((px,py));outer.append((px+w*math.cos(a),py+w*math.sin(a)));inner.append((px-w*.55*math.cos(a),py-w*.55*math.sin(a)))
 pygame.draw.polygon(s,rgba(BLUE,115*k),pts(outer+inner[::-1]));path(s,points,k,width)

def compass(s,x,y,r,k,phase):
 for v in (1,.72,.23):ellipse(s,x,y,r*v,r*v*.30,k,0,width=1)
 for i in range(6):
  a=i*math.tau/6;cx=math.cos(a);cy=math.sin(a)*.30
  end=(x+r*.92*cx,y+r*.92*cy);path(s,[(x,y),end],k,1)
  for j in (.45,.72):
   base=(x+r*j*cx,y+r*j*cy)
   for sign in (-1,1):
    a2=a+sign*1.0;path(s,[base,(base[0]+r*.17*math.cos(a2),base[1]+r*.051*math.sin(a2))],k,1)
  ellipse(s,*end,7,3,k,0,width=1)
def sparks(s,x,y,k,phase,n=12,r=40):
 for i in range(n):
  a=i*2.399+phase*.12;v=.25+.75*((i*.618+phase*.11)%1);rr=r*v;px=x+rr*math.cos(a);py=y+rr*math.sin(a)
  path(s,[(px,py),(px+math.cos(a)*8,py+math.sin(a)*8)],k,1)
def fx(s,x,y,d,style,k,phase,u,cost=0):
 if k<=.01:return
 cy=y-54;px=x+d*40
 if style=='final':
  style=('field','barrage','wave','ring','burst')[min(4,int(phase/6))]
 if style=='field':
  compass(s,x,y-3,120 if cost>=75 else 83,k,phase);sparks(s,x,y-25,k,phase,20,85)
  for i in range(6):
   a=i*math.tau/6;xx=x+math.cos(a)*80;yy=y-3+math.sin(a)*24;path(s,[(xx,yy),(xx,yy-20-8*math.sin(phase+i))],k*.6,1)
 elif style in ('wave','barrage','dash'):
  count=5 if style=='barrage' else 3 if style=='wave' else 2
  for i in range(count):
   q=(phase*.36+i/count)%1;cx=px+d*(12+q*(180 if style=='wave' else 96));ry=15+q*33
   if style=='barrage':
    yy=cy+(i-2)*13;pygame.draw.polygon(s,rgba(BLUE,135*k),pts([(cx-d*53,yy),(cx-d*9,yy-6),(cx+9*d,yy),(cx-d*9,yy+6)]));path(s,[(cx-d*35,yy),(cx,yy)],k*(1-q*.5),2)
   else:ellipse(s,cx,cy,9+q*14,ry,k*(1-q*.55),-1.45 if d>0 else 1.69,2.9,2)
  sparks(s,px,cy,k,phase,10,32)
 elif style in ('ring','arc'):
  for i in range(3 if style=='ring' else 1):
   ellipse(s,x+d*22,cy+12,60+i*16,31+i*9,k*(1-i*.17),phase*.65+i*.55,math.tau if style=='ring' else 3.7,2)
  sparks(s,px,cy,k,phase,13,65)
 elif style=='burst':
  for i in range(3):ellipse(s,x+d*65,y-4,34+25*i+phase%3*9,10+5*i,k*(1-i*.23),0,width=2)
  for i in range(11):
   xx=x+d*(18+i*17);v=22+(i*19%61);pygame.draw.polygon(s,rgba(BLUE,110*k),pts([(xx-8,y-2),(xx+d*(i%3-1)*12,y-v),(xx+d*5,y-v-12),(xx+8,y-2)]));pygame.draw.polygon(s,rgba(CYAN,195*k),pts([(xx-3,y-3),(xx+d*5,y-v-8),(xx+4,y-3)]));path(s,[(xx,y-3),(xx+d*(i%3-1)*12,y-v),(xx+d*5,y-v-12)],k*.8,2)
  sparks(s,x+d*84,y-30,k,phase,22,100)
 else:
  sparks(s,px,cy,k,phase,8,18);ellipse(s,px,cy,12+phase%1*14,12+phase%1*14,k,0,width=1)

def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='akaza':return False
 from settings import GROUND_Y
 from characters.akaza import animation,spec
 from player import phase_u
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;pos=(round(x-frame.get_width()/2),round(y-gy));m=f.move if f.state=='attack' else None
 if not m or not spec(m.slot):s.blit(frame,pos);return True
 u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);k=p['ak_power'];style=p['ak_style'];phase=p['ak_phase'];l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if style=='final':
  l.fill((7,15,45,round(140*max(0,min(1,u*8,(1-u)*8)))));s.blit(l,(0,0));l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if style in ('dash','barrage','final') and k>.02:
  for i in (3,2,1):
   ghost=frame.copy();ghost.set_alpha(round(k*(82-i*14)));s.blit(ghost,(pos[0]-d*i*16,pos[1]))
 s.blit(frame,pos);fx(l,x,y,d,style,k,phase,u,m.cost);s.blit(l,(0,0));return True

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
 k=max(0,1-age/max(.01,life));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=(24 if heavy else 13)*(1.1+(1-k)*.6);sparks(l,x,y,k,seed+age,14 if heavy else 8,r);ellipse(l,x,y,r,r,k,0,width=2 if heavy else 1);s.blit(l,(0,0))

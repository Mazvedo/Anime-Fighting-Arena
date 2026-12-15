"""Tengen Uzui's articulated pixel art and non-graphic arcade sound VFX."""
import math,random
import pygame
OUT=(24,19,28);SK=(232,190,156);SH=(184,129,112);HI=(255,224,191)
UNI=(25,39,53);UD=(15,22,32);UH=(47,65,81);GOLD=(222,175,60);GL=(255,230,130);GD=(147,96,37)
SIL=(201,211,222);SL=(249,248,238);SD=(119,133,154);RED=(120,35,63);RH=(160,51,77)

def off(p,x,y):return p[0]+x,p[1]+y
def mix(a,b,t):return a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
def vec(a):a=math.radians(a);return math.cos(a),math.sin(a)
def layout(pose,J):
 J=dict(J);sh=J['sh']
 # The skeleton is drawn from a three-quarter view, with independent shoulder origins.
 for k,offset in [('f',(8,1)),('b',(-8,-1))]:
  J['r'+k]=off(sh,*offset)
  for key in ('e','h'):J[key+k]=off(J[key+k],*offset)
 return J,pose.get('uz_angles',(53.,127.))

def sprite(rig,pose,scale,canvas,anchor,J,extent):
 b=rig.get('scale',1.13);S=scale;dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 J,angles=layout(pose,J);surf=pygame.Surface((round(canvas[0]*S),round(canvas[1]*S)),pygame.SRCALPHA)
 def T(p):return round((dx+p[0]*b)*S),round((dy+p[1]*b)*S)
 def poly(pts,c,edge=True):
  ps=[T(p) for p in pts];pygame.draw.polygon(surf,c,ps)
  if edge:pygame.draw.lines(surf,OUT,True,ps,max(1,round(S)))
 def P(p,pts,c,edge=True):poly([off(p,*q) for q in pts],c,edge)
 def line(a,z,c,w=1):pygame.draw.line(surf,c,T(a),T(z),max(1,round(w*S)))
 def circle(p,r,c):pygame.draw.circle(surf,c,T(p),max(1,round(r*S*b)))
 def limb(a,z,w1,w2,c,hc):
  x,y=z[0]-a[0],z[1]-a[1];l=max(.1,math.hypot(x,y));nx,ny=-y/l,x/l
  q=[off(a,nx*w1,ny*w1),off(a,-nx*w1,-ny*w1),off(z,-nx*w2,-ny*w2),off(z,nx*w2,ny*w2)]
  poly(q,c);poly([q[0],mix(q[0],q[1],.42),mix(q[3],q[2],.37),q[3]],hc,False)
 def sword(k,angle):
  h=J['h'+k];vx,vy=vec(angle);nx,ny=-vy,vx
  def Q(a,c):return off(h,vx*a+nx*c,vy*a+ny*c)
  line(Q(-11,0),Q(4,0),OUT,5);line(Q(-10,0),Q(4,0),RED,3)
  for a in (-9,-5,-1):line(Q(a,-1),Q(a+2,1),(49,82,78))
  poly([Q(2,-5),Q(6,-4),Q(7,4),Q(2,5)],GOLD);line(Q(3,-4),Q(3,4),GL)
  # Distinct broad cleaver silhouette, notch and golden cutting edge.
  poly([Q(6,-4),Q(11,-7),Q(31,-7),Q(39,-5),Q(45,-1),Q(39,5),Q(25,6),Q(21,2),Q(17,6),Q(7,5)],(67,76,92))
  poly([Q(7,-3),Q(12,-6),Q(31,-6),Q(39,-4),Q(44,-1),Q(34,-2),Q(14,-2)],SD,False)
  line(Q(8,5),Q(17,5),GL,2);line(Q(17,5),Q(21,1),GOLD);line(Q(21,1),Q(25,5),GOLD);line(Q(25,5),Q(39,4),GL,2);line(Q(39,4),Q(44,-1),SL)
  return Q(-11,0)
 hip,sh,h=J['hip'],J['sh'],J['head']
 for k in ('b','f'):
  a,z,f=J['hj'+k],J['k'+k],J['a'+k];calf=mix(z,f,.48)
  limb(a,z,8.1,8.3,UD if k=='b' else UNI,UNI if k=='b' else UH)
  limb(z,calf,8.3,5.9,UD if k=='b' else UNI,UNI if k=='b' else UH)
  limb(calf,f,4.9,3.7,RED,RH)
  for i in range(1,5):q=mix(calf,f,i/5);line(off(q,-3,-1),off(q,3,1),(80,29,49))
  P(f,[(-4,-2),(3,-2),(8,1),(9,4),(8,5),(-5,5)],UNI);line(off(f,-4,3),off(f,8,4),SL,2);line(off(f,1,-1),off(f,5,2),SIL,2)
 def arm(k):
  r,e,f=J['r'+k],J['e'+k],J['h'+k];mid=mix(e,f,.71)
  limb(r,e,5.8,5.0,SH if k=='b' else SK,SK if k=='b' else HI)
  limb(e,mid,4.9,3.8,SK,HI)
  limb(mix(r,e,.42),mix(r,e,.76),6.0,5.6,GOLD,GL)
  limb(mid,f,4.0,3.5,(45,37,80),(76,60,109));limb(mix(mid,f,.27),mix(mid,f,.48),4.4,4.3,GOLD,GL)
  P(f,[(-3,-3),(2,-4),(4,-2),(4,3),(1,4),(-3,2)],SK)
 arm('b');end_b=sword('b',angles[1])
 # Dark sleeveless uniform; collar lies below the head and behind shoulders.
 P(sh,[(-9,-5),(-4,-8),(5,-7),(11,-3),(10,6),(7,13),(-8,13),(-12,4)],UNI)
 poly([off(sh,-9,0),off(sh,11,2),off(hip,8,3),off(hip,-8,3)],UNI)
 poly([off(sh,-5,-3),off(sh,6,-4),off(sh,7,6),off(hip,4,0),off(hip,-4,0)],UH,False)
 line(off(sh,-3,-7),off(sh,5,-6),SIL,2);line(off(sh,1,-5),off(hip,1,-3),UD)
 for i in range(3):q=mix(sh,hip,(i+1)/4);circle(off(q,1,0),1,GOLD)
 line(off(sh,5,0),off(sh,9,0),SL,2)
 P(hip,[(-9,-3),(9,-3),(9,2),(-9,2)],SIL);P(hip,[(0,-3),(5,-3),(5,2),(0,2)],SD);line(off(hip,1,-2),off(hip,4,-2),SL)
 arm('f');end_f=sword('f',angles[0])
 # Chain links follow both pommels; drawn in a shallow catenary.
 count=max(4,int(math.dist(end_b,end_f)/4));prev=end_b
 for i in range(1,count+1):
  t=i/count;q=off(mix(end_b,end_f,t),0,math.sin(t*math.pi)*8)
  line(prev,q,OUT,3);line(prev,q,SD,1);circle(q,.8,SL);prev=q
 # Hair behind face, then the visible skin, then headband and highlights.
 P(h,[(-11,-8),(-8,-15),(0,-16),(8,-14),(12,-8),(11,1),(7,7),(-8,7),(-12,1)],SD)
 P(h,[(-10,-9),(-6,-14),(1,-15),(8,-12),(10,-6),(4,-8),(-2,-7),(-8,-4)],SL,False)
 P(h,[(-7,-7),(3,-10),(9,-6),(10,1),(8,5),(5,8),(1,9),(-3,8),(-6,5),(-8,2)],SK)
 P(h,[(0,-8),(7,-6),(9,0),(7,4),(4,7),(1,8),(-2,5)],HI,False)
 P(h,[(-10,-8),(-7,-11),(2,-12),(10,-10),(11,-5),(7,-3),(-8,-4)],SIL)
 line(off(h,-8,-9),off(h,8,-10),SL,2)
 for x,y in [(-6,-7),(0,-8),(6,-7)]:
  P(h,[(x-2,y-1),(x,y-3),(x+2,y-1),(x+2,y+2),(x,y+3),(x-2,y+1)],(163,157,186));line(off(h,x,y-2),off(h,x-1,y+1),SL)
 # Two readable eyes, offset to the right for the 3/4 perspective.
 for x in (-3,4):
  # One pixel shorter at the top; horizontal eyebrow extends one pixel on each side.
  P(h,[(x,0),(x+3,0),(x+3,2),(x,2)],SL,False);line(off(h,x+2,0),off(h,x+2,2),(132,37,72))
  line(off(h,x-1,-1),off(h,x+4,-1),OUT)
 # Signature red eye decoration and closed smile; no nose mark.
 for x,y in [(3,-3),(7,-3),(8,0),(7,3),(4,3)]:line(off(h,x,y),off(h,x,y),(154,35,57))
 line(off(h,-1,5),off(h,2,6),(110,65,62));line(off(h,2,6),off(h,5,5),(110,65,62))
 for x in (-9,10):
  for i in range(5):q=off(h,x+(.5 if x>0 else -1)*i,-3+3*i);circle(q,1.35,OUT);circle(q,.8,SL)
 return surf

WHITE=(255,253,225);YELLOW=(255,222,81);ORANGE=(255,128,32);REDG=(184,59,28);BLUE=(154,222,255)
def arc(layer,x,y,d,rx,ry,start,length,power,width=8):
 o=[];inner=[];core=[];n=45
 for i in range(n+1):
  q=i/n;a=start+q*length;w=width*max(.12,math.sin(math.pi*q)**.7)*power
  c=(x+d*rx*math.cos(a),y+ry*math.sin(a));core.append(c)
  o.append((c[0]+d*w*math.cos(a),c[1]+w*math.sin(a)));inner.append((c[0]-d*w*.7*math.cos(a),c[1]-w*.7*math.sin(a)))
 P=lambda seq:[(round(a),round(b)) for a,b in seq]
 a=round(240*power);pygame.draw.polygon(layer,ORANGE+(a,),P(o+inner[::-1]));pygame.draw.lines(layer,YELLOW+(a,),False,P(core),max(1,round(width*.8*power)));pygame.draw.lines(layer,WHITE+(a,),False,P(core),max(1,round(width*.35*power)))

def burst(layer,x,y,r,power,seed):
 rng=random.Random(seed);a=round(235*power);r=max(3,r*power)
 for j in range(7):
  ang=j*math.tau/7;ox=x+math.cos(ang)*r*.57;oy=y+math.sin(ang)*r*.57;rr=r*rng.uniform(.33,.53)
  for f,col in ((1.13,REDG),(.9,ORANGE),(.63,YELLOW)):
   pygame.draw.circle(layer,col+(a,), (round(ox),round(oy)),max(1,round(rr*f)))
 for scale,c in ((.91,ORANGE),(.69,YELLOW),(.38,WHITE)):
  pts=[]
  for i in range(24):
   ang=i*math.tau/24;rad=r*scale*(1 if i%2==0 else .61)*rng.uniform(.86,1.14);pts.append((round(x+math.cos(ang)*rad),round(y+math.sin(ang)*rad)))
  pygame.draw.polygon(layer,c+(a,),pts)
 for i in range(12):
  ang=rng.uniform(0,math.tau);r1=r*rng.uniform(.75,1.7);px=x+math.cos(ang)*r1;py=y+math.sin(ang)*r1
  pygame.draw.line(layer,YELLOW+(a,), (round(px),round(py)),(round(px-math.cos(ang)*7),round(py-math.sin(ang)*7)),2)

def effects(s,x,y,d,style,phase,power):
 if power<=.02:return
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);a=phase*math.pi*.72
 if style=='flash':arc(l,x+15*d,y-46,d,44,34,-1.8+a*.35,2.1,power,4)
 elif style=='cross':
  arc(l,x+25*d,y-45,d,49,31,-2.2,2.9,power,9);arc(l,x+23*d,y-42,d,48,33,.5,-2.8,power,7)
 elif style=='rise':arc(l,x+20*d,y-56,d,33,63,.75,-3.2,power,9)
 elif style in ('orbit','symphony','score'):
  for j in range(3):arc(l,x+d*(8+16*j),y-46,d,44+j*8,38+j*5,a+j*2.1,4.5,power,8-j)
  if style!='orbit':
   for j in range(2):burst(l,x+d*(43+j*42),y-28-j*18,23+j*5,power,int(phase*13)+j)
  if style=='score':
   for j in range(3):arc(l,x+42*d,y-44,d,52+j*13,28+j*11,a+j*.7,math.tau-.4,power*.62,3)
 elif style in ('roar','cascade','final'):
  n=1 if style=='roar' else 3 if style=='cascade' else 5
  for j in range(n):
   q=(j+phase*.19)%n;burst(l,x+d*(35+q*(24 if n>1 else 1)),y-21-q*14,34+(j%3)*5,power,int(phase*9)+j*31)
  arc(l,x+26*d,y-40,d,55,38,-2.2+a*.25,3.6,power,9)
  if style=='final':
   arc(l,x+67*d,y-48,d,92,63,a,5.2,power,12)
   for j in range(7):
    yy=y-76+j*12;pygame.draw.line(l,WHITE+(round(135*power),),(round(x-45*d),round(yy)),(round(x+142*d),round(yy-12)),max(1,round(2*power)))
 # Cool white-blue glints around the edges, visible in the footage.
 rng=random.Random(421+int(phase*15));alpha=round(200*power)
 for j in range(11 if style=='flash' else 27):
  px=x+d*rng.uniform(-30,95);py=y-rng.uniform(6,88)
  pygame.draw.line(l,(BLUE if j%4==0 else YELLOW)+(alpha,),(round(px),round(py)),(round(px-d*rng.uniform(3,9)),round(py+2)),1)
 s.blit(l,(0,0))

def blade_trail(s,f,m,u,x,y):
 from characters.uzui import animation
 from sprites import skeleton,full,_extent
 if not .30<u<.86:return
 power=animation(m.slot,u,m)['uz_power'];b=f.data.rig['scale'];d=f.facing;l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 def endpoints(t,k):
  p=full(animation(m.slot,t,m));j=skeleton(p);dy=-_extent(j)*b if p['ground'] else -36;j,ang=layout(p,j);h=j['h'+k];vx,vy=vec(ang[0 if k=='f' else 1]);return [(round(x+(h[0]+vx*r)*b*d),round(y+dy+(h[1]+vy*r)*b)) for r in (7,44)]
 for k in ('b','f'):
  points=[endpoints(max(.3,u-.011*i),k) for i in range(8,-1,-1)]
  for j,((a,z),(c,w)) in enumerate(zip(points,points[1:])):
   if math.dist(z,w)>80:continue
   alpha=round(180*power*(j+1)/8);pygame.draw.polygon(l,YELLOW+(alpha,),[a,z,w,c]);pygame.draw.line(l,WHITE+(alpha,),z,w,2)
 s.blit(l,(0,0))

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
 t=max(0.,min(1.,age/max(.001,life)));p=1-t
 if p<=.01:return
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=(38 if heavy else 23)*(1+.5*t)
 burst(l,x,y,r,p,int(seed)+71);arc(l,x,y,direction,r*(1+t),r*.65*(1+t),t*2,math.tau-.3,p,4)
 if t<.45:
  for ang in (0,math.pi/2,math.pi/4,-math.pi/4):
   vx,vy=math.cos(ang)*r*1.5,math.sin(ang)*r*1.5;pygame.draw.line(l,WHITE+(round(230*p),),(round(x-vx),round(y-vy)),(round(x+vx),round(y+vy)),2)
 s.blit(l,(0,0))

def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='uzui':return False
 from settings import GROUND_Y
 from characters.uzui import animation,spec
 from player import phase_u
 x=f.x-cam;y=GROUND_Y-f.alt;m=f.move if f.state=='attack' else None
 if m and spec(m.slot):
  u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);effects(s,x,y,f.facing,p['uz_style'],p['uz_phase'],p['uz_power']);blade_trail(s,f,m,u,x,y)
 s.blit(frame,(round(x-frame.get_width()/2),round(y-gy)));return True

"""Side-view articulated Shinobu, with independently shaded butterfly haori and VFX."""
import math, random
import pygame
OUT=(23,17,35); SKIN=(238,211,190); HI=(255,233,211); SD=(189,145,145)
UNI=(30,28,53); UH=(60,54,88); UD=(17,17,35); HAIR=(29,25,39); HH=(66,54,83); TIP=(103,66,168)
WHITE=(247,246,236); MINT=(185,223,210); PINK=(226,140,174); BORDER=(38,30,48)
V=(116,28,224); VP=(210,99,255); VW=(255,224,255)
def off(p,x,y):return p[0]+x,p[1]+y
def lerp(a,b,t):return a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
def norm(a,b):
 x,y=b[0]-a[0],b[1]-a[1];l=max(.01,math.hypot(x,y));return x/l,y/l
def rgba(c,a):return (*c,max(0,min(255,round(a))))
def shade(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def blade(pose,J):
 a=math.radians(pose.get('sword_angle',24));v=(math.cos(a),math.sin(a));hand=J['hf'];return off(hand,v[0]*3,v[1]*3),off(hand,v[0]*43,v[1]*43)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
 b=rig.get('scale',1.0);S=scale;dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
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
 def limb(a,z,w1,w2,c,hi):
  q=quad(a,z,w1,w2);poly(q,c);poly([q[0],lerp(q[0],q[1],.38),lerp(q[3],q[2],.34),q[3]],hi,False);return q
 def wing(q,dark=False):
  a,c,e,g=q;colors=[(218,216,216),WHITE,(233,241,231),MINT,PINK,BORDER]
  cuts=[0,.18,.49,.67,.80,.9,1];
  for j,col in enumerate(colors):
   u,v=cuts[j:j+2]; col=shade(col,(67,58,77),.22) if dark else col
   poly([lerp(a,g,u),lerp(c,e,u),lerp(c,e,v),lerp(a,g,v)],col,False)
  pygame.draw.lines(surf,OUT,True,[T(z) for z in q],max(1,round(S)))
  # Butterfly-wing veins radiate down the actual sleeve, not horizontal stripes.
  for k in (.20,.50,.78):
   start=lerp(a,c,.44);end=lerp(g,e,k);mid=lerp(start,end,.52);bend=lerp(mid,lerp(c,e,.55),.12)
   line(lerp(start,end,.20),bend,(100,87,106));line(bend,lerp(start,end,.88),(100,87,106))
  for k in (.12,.34,.57,.80):
   end=lerp(g,e,k);z=lerp(lerp(a,c,k),end,.947);line(off(z,-.6,0),off(z,.6,0),WHITE,2)
 hip,sh,h=J['hip'],J['sh'],J['head'];flow=min(12,abs(pose.get('lean',0))*.16+pose.get('shin_power',0)*4)
 # Rear wing flares behind movement; separate overlapping panels.
 wing((off(sh,-7,-4),off(sh,0,-2),off(hip,-4,15),off(hip,-22-flow,13)),True)
 wing((off(sh,-5,-3),off(sh,5,-2),off(hip,7,17),off(hip,-13-flow,20)),True)
 # Wide uniform trousers, tucked into butterfly-pattern gaiters.
 for k in ('b','f'):
  hj,kn,an,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k];front=k=='f';calf=lerp(kn,an,.50)
  q=limb(hj,kn,6.0,6.9,UNI if front else UD,UH if front else UNI)
  limb(kn,calf,6.8,4.7,UNI if front else UD,UH if front else UNI)
  line(lerp(hj,kn,.25),lerp(kn,calf,.35),UD,1)
  wing(quad(calf,an,4.8,3.4),not front)
  P(an,[(-4,-2),(3,-2),(5,1),(9,3),(8,5),(-4,5),(-6,3)],(57,47,97) if front else (36,33,70));line(off(an,-1,1),off(an,6,4),(116,92,166),2);line(off(an,-4,5),off(an,8,5),(183,179,197))
 # Back arm in uniform with wing sleeve.
 def arm(k):
  e,hand=J['e'+k],J['h'+k];r=off(sh,1 if k=='f' else -2,0);wrist=lerp(e,hand,.69)
  # Tailored butterfly sleeve: narrow over the forearm, with a visible uniform cuff.
  ux,uy=norm(r,e);nx,ny=-uy,ux
  front=k=='f'; rootw,elboww,endw=(4.9,5.1,3.9) if front else (5.4,5.6,4.1)
  q0=quad(off(r,-ux*2,-uy*2),e,rootw,elboww)
  q1=quad(e,wrist,elboww,endw)
  wing(q0,not front);wing(q1,not front)
  P(e,[(-2.5,-2.5),(1.5,-3),(3,-1),(2.5,2),(-2,2)],shade(WHITE,MINT,.28) if front else shade(WHITE,(67,58,77),.22),False)
  limb(wrist,hand,2.9,2.5,UNI,UH)
  P(hand,[(-3,-2),(1,-3),(4,-1),(4,2),(1,4),(-3,2)],SKIN);line(off(hand,1,1),off(hand,2,2),SD)
 arm('b')
 # Narrow side-facing jacket, gold buttons on visible front seam.
 poly([off(sh,-6,-4),off(sh,7,-3),off(sh,9,4),off(hip,6,2),off(hip,-7,2)],UNI)
 poly([off(sh,1,-3),off(sh,7,-2),off(hip,6,0),off(hip,1,0)],UH,False)
 wing((off(sh,-7,-4),off(sh,-2,-2),off(hip,-2,13),off(hip,-14-flow,11)))
 line(off(sh,0,-4),off(sh,7,-3),WHITE,2);line(off(sh,4,0),off(sh,4,4),(142,137,160))
 for i in (.24,.51,.79):
  p=lerp(off(sh,6,0),off(hip,5,-2),i);line(p,off(p,1,0),(210,166,81),2)
 P(hip,[(-7,-3),(6,-3),(7,1),(-7,1)],(223,222,229));P(hip,[(2,-3),(6,-3),(6,1),(2,1)],(162,164,179));line(off(hip,3,-2),off(hip,5,-2),WHITE)
 # Neck first, rear hair and bun next, exposed skin after. Face oriented right.
 # High uniform collar fills the entire gap below the jaw, without exposed neck skin.
 poly([off(h,-3,6),off(h,4,6),off(h,6,10),off(sh,5,0),off(sh,-4,0),off(sh,-4,-4)],UNI)
 line(off(h,-2,9),off(h,3,9),(172,170,190))
 line(off(h,3,9),off(sh,4,-2),UH)
 # The near sleeve occludes the collar, never the other way around.
 arm('f')
 P(h,[(-12,-8),(-12,-14),(-9,-17),(-5,-16),(-3,-12),(-5,-7)],HAIR)
 P(h,[(-11,-13),(-8,-15),(-5,-12),(-8,-10)],HH,False)
 # Butterfly hairpin: four small violet-edged wings, mint center.
 for pts in [[(-10,-10),(-17,-18),(-18,-11),(-13,-7)],[(-11,-10),(-9,-20),(-6,-16),(-8,-8)],[(-12,-8),(-18,-7),(-15,-2),(-11,-5)],[(-10,-8),(-6,-8),(-6,-3),(-10,-5)]]:
  P(h,pts,(91,61,136));z=lerp(pts[0],pts[2],.53);P(h,[pts[0],lerp(pts[0],pts[1],.7),z],MINT,False)
 line(off(h,-12,-12),off(h,-10,-6),(205,218,225))
 P(h,[(-10,1),(-11,-8),(-6,-14),(2,-15),(9,-11),(11,-5),(8,4),(3,9),(-7,7)],HAIR)
 # Three-quarter face, broad enough for two eyes; no nose pixel or projecting profile.
 P(h,[(-7,-6),(-3,-11),(3,-11),(8,-8),(10,-3),(10,3),(7,7),(3,9),(-1,8),(-6,5),(-8,0)],SKIN)
 P(h,[(1,-8),(6,-8),(9,-3),(9,2),(6,6),(3,8),(0,6),(-1,0)],HI,False)
 P(h,[(-8,-1),(-5,-2),(-4,2),(-6,4),(-8,2)],SD);P(h,[(-7,-1),(-5,0),(-6,2)],SKIN,False)
 # Middle-parted fringe and two distinct purple-tipped side locks.
 P(h,[(-11,-8),(-7,-14),(0,-16),(6,-13),(10,-9),(11,-4),(10,1),(8,-2),(6,-7),(4,-10),(1,-11),(-2,-8),(-4,-3),(-5,3),(-7,8),(-10,7),(-11,2)],HAIR)
 P(h,[(-9,-9),(-5,-13),(0,-14),(-4,-9),(-7,-4)],HH,False)
 P(h,[(-10,0),(-7,2),(-5,5),(-7,10),(-10,7)],TIP,False);P(h,[(-8,4),(-6,6),(-7,10)],(160,108,219),False)
 P(h,[(5,-12),(9,-9),(10,-4),(8,-6),(6,-9)],HH,False)
 P(h,[(9,-2),(11,1),(10,6),(8,8),(8,3)],TIP)
 # Slightly foreshortened far eye, same baseline as near eye.
 for ex,ww in [(-3,5),(4,4)]:
  P(h,[(ex,-2),(ex+1,-3),(ex+ww-1,-3),(ex+ww,-1),(ex+ww-1,2),(ex+1,2)],WHITE)
  P(h,[(ex+1,-1),(ex+ww-1,-2),(ex+ww-1,1),(ex+1,1)],(83,47,139),False)
  line(off(h,ex+1,-2),off(h,ex+1,-2),(198,164,244))
  line(off(h,ex,-4),off(h,ex+ww-1,-5),HAIR)
 line(off(h,3,6),off(h,6,5),(164,100,120))
 # Insect blade: narrow dark spine, pale steel, hooked ornamental tip, flower guard.
 hand=J['hf'];root,tip=blade(pose,J);vx,vy=norm(root,tip);nx,ny=-vy,vx
 line(off(hand,-vx*9,-vy*9),root,(38,104,104),4)
 for j in (2,5,8):
  z=off(hand,-vx*j,-vy*j);line(off(z,nx,ny),off(z,-nx,-ny),(235,137,78))
 P(hand,[(-2,-2),(1,-2),(2,0),(1,2),(-2,2)],SKIN);line(off(hand,-1,0),off(hand,1,0),HI)
 for da in range(4):
  a=math.atan2(vy,vx)+da*math.pi/2;z=off(root,math.cos(a)*3.1,math.sin(a)*3.1);pygame.draw.circle(surf,(214,114,66),T(z),max(1,round(1.8*S)))
 pygame.draw.circle(surf,(249,190,109),T(root),max(1,round(1.8*S)))
 poly([off(root,nx*1.35,ny*1.35),off(root,-nx*1.35,-ny*1.35),off(tip,-vx*5-nx*1.4,-vy*5-ny*1.4),off(tip,nx*1.8,ny*1.8),off(tip,-vx*9+nx*2.5,-vy*9+ny*2.5)],(151,165,204))
 line(root,tip,(238,244,255));return surf

# VFX: hand/weapon-local sweeps, sharp purple light, fine particles and moths.
def butterfly(layer,x,y,scale,rot,alpha,phase=0):
 c,s=math.cos(rot),math.sin(rot);flap=.45+.55*abs(math.cos(phase));scale=max(.25,scale)
 def tr(p):return round(x+(p[0]*flap*c-p[1]*s)*scale),round(y+(p[0]*flap*s+p[1]*c)*scale)
 for k in (-1,1):
  for pts,col in [([(0,0),(k*7,-5),(k*9,-1),(k*4,2)],VP), ([(0,1),(k*5,1),(k*6,6),(k*1,4)],(145,78,218))]:
   pygame.draw.polygon(layer,rgba(col,alpha),[tr(p) for p in pts]);pygame.draw.line(layer,rgba(VW,alpha),tr(pts[0]),tr(pts[1]),1)
 pygame.draw.line(layer,rgba(VW,alpha),tr((0,-2)),tr((0,4)),1)
def stroke(layer,pts,power,width=4):
 pts=[(round(x),round(y)) for x,y in pts];width=max(1,round(width*power))
 for col,a,w in [(V,100,width+5),(VP,195,width+2),(VW,255,max(1,width//2))]:pygame.draw.lines(layer,rgba(col,a*power),False,pts,w)
def flare(layer,x,y,power,r=22,angle=0):
 if power<=0:return
 for k,col,alpha in [(1.2,V,115),(1,VP,200),(.49,VW,250)]:
  pts=[]
  for i in range(16):
   a=angle+i*math.pi/8;rad=r*k*(1 if i%4==0 else .45 if i%2==0 else .13)
   pts.append((round(x+math.cos(a)*rad),round(y+math.sin(a)*rad)))
  pygame.draw.polygon(layer,rgba(col,alpha*power),pts)
def effects(s,x,y,d,style,phase,power,tip=None,root=None):
 if power<=.01:return
 layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);style=str(style).replace('shin_','');rng=random.Random(37+int(phase*5));tip=tip or (x+d*45,y-45);root=root or (x+d*15,y-45);tx,ty=tip
 if style=='charge':
  for j in range(13):
   dx=rng.uniform(-24,24);h=rng.uniform(15,98);w=rng.uniform(3,9);z=x+dx;g=y-rng.uniform(0,12)
   pts=[(round(z-w),round(g)),(round(z-w*.6),round(g-h*.55)),(round(z+w*.2),round(g-h)),(round(z+w),round(g-h*.30)),(round(z+w),round(g))]
   pygame.draw.polygon(layer,rgba(V if j%2 else VP,110*power),pts)
  flare(layer,x,y-45,power,21,phase)
 elif style=='bloom':
  # Expanding violet blossom rather than another straight thrust.
  for j in range(8):
   a=j*math.tau/8+phase*.32;rr=18+28*power;pts=[(tx,ty),(tx+math.cos(a-.22)*rr*.72,ty+math.sin(a-.22)*rr*.72),(tx+math.cos(a)*rr,ty+math.sin(a)*rr),(tx+math.cos(a+.22)*rr*.72,ty+math.sin(a+.22)*rr*.72)]
   pygame.draw.polygon(layer,rgba(VP,155*power),pts);stroke(layer,[pts[0],pts[2]],power*.85,2)
  flare(layer,tx,ty,power,28,phase*.3)
 elif style in ('sting','poison','moon'):
  ux,uy=norm(root,tip);ln=38 if style=='sting' else 74 if style=='poison' else 100
  for j in range(3 if style=='sting' else 7):
   dy=(j-3)*3;z=off(tip,ux*ln*(.4+.6*rng.random()),uy*ln*(.4+.6*rng.random()));a=off(root,-ux*15-uy*dy,-uy*15+ux*dy);stroke(layer,[a,off(tip,-uy*dy,ux*dy),z],power*.78,2 if style=='sting' else 4)
  flare(layer,tx,ty,power,13 if style=='sting' else 25,phase*.4)
  if style=='moon':
   for j in range(2):
    pts=[(tx+math.cos(i*math.tau/40)*(27+j*12),ty+math.sin(i*math.tau/40)*(15+j*8)) for i in range(41)];stroke(layer,pts,power*.8,3)
 else:
  # Discrete crescent sweeps with tapered lines and a bright spine.
  for j in range(1 if style=='cut' else 3):
   a0=-2.0+phase*.60+j*.45;rr=36+j*9;cx=root[0]+d*5;cy=root[1];pts=[];upper=[];lower=[]
   for i in range(28):
    u=i/27;a=a0+u*(2.5 if style=='cut' else 3.8);w=(1+math.sin(math.pi*u)*6)*power;px=cx+d*rr*math.cos(a);py=cy+rr*.65*math.sin(a);pts.append((px,py));upper.append((round(px+d*w*math.cos(a)),round(py+w*math.sin(a))));lower.append((round(px-d*w*math.cos(a)),round(py-w*math.sin(a))))
   pygame.draw.polygon(layer,rgba(V,110*power),upper+lower[::-1]);stroke(layer,pts,power,3)
 n={'sting':2,'cut':2,'charge':5,'poison':8,'bloom':12,'storm':14,'moon':20,'dance':7,'flutter':9,'rise':5}.get(style,5)
 for j in range(n):
  a=j*2.399+phase*.28;rr=12+5*j;bx=tx+math.cos(a)*rr;by=ty+math.sin(a)*rr*.65
  butterfly(layer,bx,by,.45+(j%3)*.23,a*.3,210*power,phase*4+j)
  pygame.draw.circle(layer,rgba(VW,180*power),(round(bx+4),round(by-3)),1)
 s.blit(layer,(0,0))
def endpoints(f,m,u,x,y):
 from characters.shinobu import animation
 from sprites import skeleton,full,_extent
 pose=full(animation(m.slot,u,m));J=skeleton(pose);b=f.data.rig.get('scale',1.0);dy=-_extent(J)*b if pose['ground'] else -36
 return tuple((x+z[0]*b*f.facing,y+dy+z[1]*b) for z in blade(pose,J))
def blade_trail(s,f,m,u,x,y):
 from characters.shinobu import animation
 p=animation(m.slot,u,m);k=p['shin_power'];
 if not .27<u<.85 or k<.05 or p['shin_style']=='charge':return
 layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);step=.013 if m.active<20 else min(.012,.6/max(1,m.active));samples=[endpoints(f,m,max(.27,u-step*i),x,y) for i in range(9,-1,-1)]
 for i,((a,b),(c,d)) in enumerate(zip(samples,samples[1:])):
  if math.dist(b,d)>24 or math.dist(b,d)<.4:continue
  fade=(i+1)/9*k;inner=lerp(a,b,.68);inner2=lerp(c,d,.68)
  pygame.draw.polygon(layer,rgba(V,125*fade),[inner,b,d,inner2]);pygame.draw.polygon(layer,rgba(VP,190*fade),[lerp(a,b,.88),b,d,lerp(c,d,.88)]);pygame.draw.line(layer,rgba(VW,240*fade),b,d,1)
 s.blit(layer,(0,0))
def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
 k=max(0.,1-age/max(.01,life));
 if not k:return
 layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=(29 if heavy else 16)*(1.15-k*.15);flare(layer,x,y,k,r,seed*.77);rng=random.Random(int(seed)+12)
 for j in range(12 if heavy else 6):
  a=j*2.4+seed;dist=r*(1.2+(1-k)*2);px=x+math.cos(a)*dist;py=y+math.sin(a)*dist;stroke(layer,[(px,py),(px-math.cos(a)*9,py-math.sin(a)*9)],k,1)
 for j in range(7 if heavy else 3):
  a=j*2.4+seed;dist=r*(1.1+(1-k)*2);butterfly(layer,x+math.cos(a)*dist,y+math.sin(a)*dist,.6,a,190*k,age*18+j)
 s.blit(layer,(0,0))
def moon_scene(s,x,y,u,power):
 # Local cinematic vignette, with moon and drifting petals; no external image.
 w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA);k=min(1.,max(0.,(u-.08)*6),max(0.,(1-u)*5));cx=min(w-78,max(78,x+36));cy=max(58,y-138);r=37
 pygame.draw.circle(l,rgba((119,72,196),65*k),(round(cx),round(cy)),r+9);pygame.draw.circle(l,rgba((232,230,205),205*k),(round(cx),round(cy)),r)
 rng=random.Random(43)
 for i in range(14):
  a=rng.random()*math.tau;rr=rng.random()*r*.8;pygame.draw.circle(l,rgba((163,154,180),55*k),(round(cx+math.cos(a)*rr),round(cy+math.sin(a)*rr)),rng.randrange(2,6))
 for i in range(24):
  px=(rng.random()*w+u*100)%w;py=rng.random()*h;butterfly(l,px,py,.45+(i%4)*.2,i,135*k,u*20+i)
 s.blit(l,(0,0))
def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='shinobu':return False
 from settings import GROUND_Y
 from characters.shinobu import animation,spec
 from player import phase_u
 x=f.x-cam;y=GROUND_Y-f.alt;m=f.move if f.state=='attack' else None
 if m and spec(m.slot):
  u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);r,t=endpoints(f,m,u,x,y)
  if p['shin_style']=='moon':moon_scene(s,x,y,u,p['shin_power'])
  effects(s,x,y,f.facing,p['shin_style'],p['shin_phase'],p['shin_power'],t,r);blade_trail(s,f,m,u,x,y)
 s.blit(frame,(round(x-frame.get_width()/2),round(y-gy)));return True

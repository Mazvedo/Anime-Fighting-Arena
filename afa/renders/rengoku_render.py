"""Articulated pixel-art sprite and stylized flame effects for Rengoku."""
import math,random
import pygame
OUT=(25,18,29); SKIN=(236,190,151); HI=(255,220,179)
GREEN=(244,243,239); GLO=(224,222,214); GHI=(255,245,230); DARK=(236,234,228)
BROWN=(54,34,26); BHI=(78,48,35); BLO=(34,22,18)
HAIR=(248,194,62); HAIR2=(230,92,54); HAIR3=(255,230,114); EYE=(255,160,44)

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
  poly(q,(219,213,210) if shadow else (250,245,237))
  a,b,c,d=q
  poly([a,lerp(a,b,.25),lerp(d,c,.3),d],(192,180,183),False)
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];u=pose.get('tan_u',0);power=pose.get('tan_power',0)
 flow=max(0,pose.get('lean',0))*.38+power*math.sin(u*28)*3
 # White cape behind the body, with a red and gold flame-shaped hem.
 cape=[off(sh,-8,-6),off(sh,7,-5),off(hip,15,11),off(hip,10,32),off(hip,3,25),off(hip,-3,34),off(hip,-10-flow,27),off(hip,-18-flow,34),off(hip,-20-flow,25),off(hip,-29-flow,28),off(hip,-24-flow,14),off(ch,-15-flow,3)]
 poly(cape,(248,242,233))
 poly([cape[0],off(ch,-9,3),off(hip,-12-flow,15),cape[-3],cape[-2],cape[-1]],(198,186,184),False)
 poly([off(hip,15,11),off(hip,10,32),off(hip,3,25),off(hip,-3,34),off(hip,-10-flow,27),off(hip,-18-flow,34),off(hip,-20-flow,25),off(hip,-29-flow,28),off(hip,-24-flow,14),off(hip,-19-flow,11),off(hip,-16-flow,18),off(hip,-10-flow,9),off(hip,-7-flow,18),off(hip,0,11),off(hip,3,21),off(hip,8,10),off(hip,10,19)],(188,34,45),False)
 poly([off(hip,-24-flow,14),off(hip,-19-flow,11),off(hip,-16-flow,18),off(hip,-10-flow,9),off(hip,-7-flow,18),off(hip,0,11),off(hip,3,21),off(hip,8,10),off(hip,10,19),off(hip,8,23),off(hip,4,24),off(hip,-1,19),off(hip,-7-flow,24),off(hip,-11-flow,19),off(hip,-19-flow,24)],(255,194,52),False)
 for k in ('b','f'):
  hj,kn,an,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k]
  limb(hj,kn,5.7,5.9,BROWN if k=='f' else BLO,BHI if k=='f' else BROWN)
  calf=lerp(kn,an,.55);limb(kn,calf,5.8,4.7,BROWN if k=='f' else BLO,BHI if k=='f' else BROWN)
  limb(calf,an,4.0,3.3,(172,34,44),(213,55,42))
  ux,uy=norm(calf,an);nx,ny=-uy,ux
  for j in range(1,4):
   q=lerp(calf,an,j/5);line(off(q,nx*3,ny*3),off(q,-nx*2-ux*3,-ny*2-uy*3),(255,196,53),2)
  P(an,[(-4,-1),(3,-2),(7,0),(9,3),(8,5),(-5,5)],(138,54,36));line(off(an,-3,3),off(toe,3,3),(255,220,188),2);line(off(an,-4,5),off(toe,3,5),OUT)
 def arm(k):
  e,hand=J['e'+k],J['h'+k];root=off(sh,3 if k=='f' else -4,0);q=lerp(e,hand,.75)
  limb(root,e,4.9,4.8,BROWN,BHI)
  limb(e,q,4.8,4.0,BROWN,BHI)
  limb(q,hand,3.6,3.2,BROWN,BHI);P(hand,[(-3,-3),(2,-4),(5,-1),(5,3),(2,5),(-3,3)],SKIN)
  line(off(hand,-1,-2),off(hand,3,-1),HI)
 if pose.get('tan_twohand'):
  # Keep the second hand visually attached to the hilt on the two-handed animation.
  J=dict(J); ang=math.radians(pose.get('sword_angle',-52));hand=J['hf']
  J['hb']=off(hand,-math.cos(ang)*6,-math.sin(ang)*6)
  J['eb']=lerp(J['eb'],lerp(off(sh,-4,0),J['hb'],.5),.65)
 arm('b')
 # uniform and two independently patterned lapels
 poly([off(sh,-7,-4),off(sh,7,-4),off(hip,6,3),off(hip,-7,3)],BROWN)
 poly([off(sh,-2,-4),off(sh,4,-4),off(hip,4,1),off(hip,-2,1)],BHI,False)
 checker((off(sh,-10,-4),off(sh,-3,-3),off(hip,-1,12),off(hip,-11-flow*.6,11)),2,4,0)
 checker((off(sh,3,-3),off(sh,9,-4),off(hip,10,9),off(hip,4,10)),2,4,1)
 line(off(sh,-3,-4),off(sh,2,-3),(222,223,213),2)
 for j in range(3):
  p=lerp(sh,hip,(j+1)/5);line(off(p,0,-1),off(p,1,0),(216,211,204))
 P(hip,[(-7,-3),(7,-3),(7,1),(-7,1)],(225,221,213));P(hip,[(1,-3),(5,-3),(5,1),(1,1)],(172,172,169));line(off(hip,2,-2),off(hip,4,-2),(248,244,232))
 arm('f')
 # Rear flame locks, then skin, then the short fringe only.
 P(h,[(-8,-7),(-15,-11),(-12,-5),(-20,-4),(-16,1),(-23,5),(-16,6),(-21,12),(-12,10),(-16,19),(-8,15),(-9,23),(-3,17),(3,12),(8,15),(12,9),(9,3),(11,-8),(5,-14),(-4,-15)],(193,46,42))
 P(h,[(-8,-8),(-13,-7),(-10,-3),(-17,-2),(-12,2),(-19,6),(-12,5),(-16,11),(-8,9),(-12,16),(-6,12),(-5,18),(0,10),(7,12),(9,5),(7,-8),(2,-13)],HAIR)
 P(h,[(-7,-6),(0,-10),(6,-8),(9,-4),(9,4),(6,8),(2,10),(-3,8),(-7,3)],SKIN)
 P(h,[(-1,-7),(5,-7),(8,-3),(8,4),(5,7),(2,8),(-1,5)],HI,False)
 P(h,[(-11,1),(-12,-6),(-15,-10),(-9,-10),(-12,-16),(-5,-14),(-5,-20),(0,-16),(4,-21),(7,-16),(12,-18),(10,-12),(15,-12),(11,-6),(8,-5),(6,-8),(3,-10),(0,-8),(-4,-5),(-6,0),(-8,7)],(201,51,40))
 P(h,[(-10,-2),(-10,-8),(-7,-10),(-9,-14),(-4,-12),(-3,-17),(0,-13),(4,-18),(6,-13),(10,-15),(8,-10),(12,-10),(8,-6),(5,-9),(2,-11),(-2,-8),(-5,-4),(-6,1),(-8,4)],HAIR)
 for a,z in [((-8,-10),(-5,-7)),((-3,-14),(-1,-10)),((4,-15),(4,-11)),((8,-12),(6,-9))]:line(off(h,*a),off(h,*z),HAIR3)
 # Bold split eyebrows, both golden eyes; no nose stroke.
 for ex in (-3,4):
  P(h,[(ex-1,-3),(ex,-5),(ex+1,-3),(ex+4,-2),(ex+3,-1),(ex,-1)],OUT,False)
  P(h,[(ex,0),(ex+3,0),(ex+3,2),(ex,2)],(255,250,232),False)
  line(off(h,ex+2,0),off(h,ex+2,2),(202,67,31))
  line(off(h,ex+2,1),off(h,ex+2,1),(255,195,48))
 # Closed-mouth smile, with no teeth.
 line(off(h,0,5),off(h,2,6),(116,59,48))
 line(off(h,2,6),off(h,5,6),(116,59,48))
 line(off(h,5,6),off(h,7,4),(116,59,48))
 # Side locks frame jaw without covering eyes.
 P(h,[(-8,1),(-5,4),(-5,10),(-8,15),(-9,10),(-11,13),(-10,5)],(200,44,42))
 P(h,[(-8,2),(-6,5),(-7,10),(-9,8),(-9,4)],HAIR)
 # Black Nichirin blade follows wrist and interpolated animation angles.
 hand=J['hf']; ang=math.radians(pose.get('sword_angle',-52));vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
 root=off(hand,vx*3,vy*3);tip=off(root,vx*41,vy*41);bend=off(root,vx*31-nx*1.5,vy*31-ny*1.5)
 line(off(hand,-vx*8,-vy*8),root,(116,82,72),4)
 for j in range(3):
  pp=off(hand,-vx*(2+j*2),-vy*(2+j*2));line(off(pp,nx*1.5,ny*1.5),off(pp,-nx*1.5,-ny*1.5),(230,210,185))
 poly([off(root,nx*5,ny*5),off(root,-nx*5,-ny*5),off(root,-nx*5+vx*2,-ny*5+vy*2),off(root,nx*5+vx*2,ny*5+vy*2)],(230,122,42))
 poly([off(root,nx*1.8,ny*1.8),off(root,-nx*1.8,-ny*1.8),bend,tip,off(bend,nx*2.3,ny*2.3)],(162,54,34));line(off(root,nx*1.7,ny*1.7),off(bend,nx*2.3,ny*2.3),(255,210,110));line(off(bend,nx*2.3,ny*2.3),tip,(255,248,220))
 return surf

# World-space effects follow the animation phase. No opaque balls: each ribbon is
# tapered, layered and irregular, with animated white crests / warm flame tips.
def arc(layer,x,y,d,rx,ry,start,length,phase,power,fire=False,width=12):
 N=48; pts=[];outer=[];inner=[];light=[]
 for i in range(N+1):
  q=i/N;a=start+q*length;w=width*(.12+.88*math.sin(math.pi*q)**.65)*power
  wiggle=math.sin(q*38-phase*23)*w*.16
  c=(x+d*(rx+wiggle)*math.cos(a),y+(ry+wiggle)*math.sin(a));pts.append(c)
  outer.append((c[0]+d*w*math.cos(a),c[1]+w*math.sin(a)))
  inner.append((c[0]-d*w*.7*math.cos(a),c[1]-w*.7*math.sin(a)))
  light.append((c[0]+d*w*.4*math.cos(a),c[1]+w*.4*math.sin(a)))
 alpha=int(235*power); cols=((147,33,26),(255,81,22),(255,191,72),(255,248,194)) if fire else ((13,67,165),(30,148,242),(105,220,255),(240,254,255))
 def p(seq):return [(round(a),round(b)) for a,b in seq]
 pygame.draw.polygon(layer,cols[0]+(alpha,),p(outer+inner[::-1]));pygame.draw.polygon(layer,cols[1]+(alpha,),p(light+inner[::-1]));pygame.draw.lines(layer,cols[2]+(alpha,),False,p(pts),max(1,round(width*.43*power)));pygame.draw.lines(layer,cols[3]+(alpha,),False,p(light),max(1,round(width*.13*power)))
 rng=random.Random(741+int(phase*180))
 for j in range(26):
  a=start+length*rng.random();r=rng.uniform(4,width*1.9); px=x+d*(rx+r)*math.cos(a);py=y+(ry+r)*math.sin(a); sz=rng.uniform(1,4)*power
  if fire:pygame.draw.polygon(layer,cols[2]+(alpha,),p([(px,py),(px-d*sz*2,py-sz*3),(px+d*sz,py-sz)]))
  else:pygame.draw.circle(layer,cols[3]+(alpha,), (round(px),round(py)),max(1,round(sz)))

def effects(s,x,y,d,style,phase,power):
 if power<=.01:return
 w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA); fire=True; ang=phase*math.tau*2
 if style=='charge':
  for j in range(7):arc(l,x,y-40,d,17+j*3,32+j*3,-2.7+ang+j*.7,2.2,phase+j*.1,power*.6,True,3)
 elif style in ('stream','fireline','flare'):
  # Layered travelling luminous ribbon, sampled from the video’s dash accents.
  colors=((155,30,23),(250,91,25),(255,198,70),(255,251,217)) if fire else ((20,73,184),(26,150,245),(122,223,255),(235,255,255))
  extent=118 if style!='flare' else 155
  for j,c in enumerate(colors):
   pts=[];rev=[]
   for i in range(41):
    q=i/40;xx=x+d*(-36+extent*q);yy=y-42+(10 if style=='flare' else 4)*math.sin(q*7-phase*16)
    width=(18-j*4)*(.15+.85*math.sin(math.pi*q)**.7)*power
    pts.append((round(xx),round(yy-width)));rev.append((round(xx),round(yy+width)))
   pygame.draw.polygon(l,c+(round(230*power),),pts+rev[::-1])
  for j in range(2):arc(l,x+34*d,y-45,d,38+j*8,23+j*8,-.9+j*2.1+ang*.2,2.7,phase+j*.1,power,fire,7)
 elif style=='cut':
  # Thin crescent plus blade-aligned trail, instead of the broad water ring.
  arc(l,x+12*d,y-43,d,40,31,-1.6+ang*.15,2.2,phase,power*.66,True,3)
 elif style=='cross':
  arc(l,x+23*d,y-46,d,52,35,-2.0,2.5,phase,power,True,8)
  arc(l,x+23*d,y-42,d,48,34,-.25,-2.5,phase+.12,power*.85,True,7)
 elif style=='firefall':
  for j in range(3):arc(l,x+26*d,y-55+j*10,d,32+j*8,50+j*8,-2.6+j*.35,3.7,phase+j*.1,power,True,13-j*2)
 elif style in ('wheel','firewheel','spiral'):
  for j in range(3):arc(l,x+12*d,y-45,d,44+j*9,43+j*7,ang+j*2.1,5.15,phase+j*.1,power,fire,10-j*2)
 elif style=='falls':
  for j in range(7):
   xx=x+d*(28+(j-3)*9); ht=(125+25*math.sin(j+phase*8))*power
   for w,col in [(12,(190,38,19)),(8,(255,112,20)),(4,(255,226,100))]:
    pygame.draw.polygon(l,col+(round(235*power),),[(round(xx-w),round(y)),(round(xx+w),round(y)),(round(xx+w*.5),round(y-ht*.6)),(round(xx+math.sin(j+phase*9)*8),round(y-ht)),(round(xx-w*.5),round(y-ht*.45))])
 elif style=='rise':
  for j in range(3):arc(l,x+42*d,y-55-j*31,d,26+j*6,55+j*18,-1.9+math.sin(ang+j)*.35,3.1,phase+j*.1,power,True,15-j*3)
 elif style in ('dragon','torrent'):
  # Serpentine ribbon with a distinct head and tapered tail.
  pts=[]; upper=[];lower=[];inner=[];core=[]
  for i in range(65):
   q=i/64;xx=x+d*(5+135*q);yy=y-46-22*math.sin(q*9-ang*.65)*(0.55+q*.45)
   ww=(3+16*q)*power
   pts.append((round(xx),round(yy)));upper.append((round(xx),round(yy-ww)));lower.append((round(xx),round(yy+ww)))
   inner.append((round(xx),round(yy-ww*.52)));core.append((round(xx),round(yy+ww*.27)))
  alpha=int(245*power);outer=(172,34,28) if fire else (20,82,182);middle=(255,107,25) if fire else (34,164,245);bright=(255,213,106) if fire else (165,237,255);white=(255,250,211) if fire else (240,255,255)
  pygame.draw.polygon(l,outer+(alpha,),upper+lower[::-1]);pygame.draw.polygon(l,middle+(alpha,),inner+lower[::-1]);pygame.draw.lines(l,bright+(alpha,),False,core,6);pygame.draw.lines(l,white+(alpha,),False,pts,2)
  xx,yy=pts[-1]
  def head(points,c):pygame.draw.polygon(l,c+(alpha,),[(round(xx+d*a*power),round(yy+b*power)) for a,b in points])
  head([(-22,-12),(-12,-28),(-3,-18),(9,-30),(12,-12),(26,-5),(35,-1),(24,6),(12,4),(25,16),(6,14),(-12,22),(-22,8)],outer)
  head([(-20,-9),(-9,-20),(0,-12),(9,-21),(12,-8),(28,-2),(13,2),(17,11),(0,10),(-14,15)],middle)
  head([(-9,-8),(2,-11),(15,-5),(5,0),(-2,10),(-11,6)],bright)
  head([(4,-8),(11,-6),(6,-3)],white)
  rng=random.Random(int(phase*90)+83)
  for j in range(48):
   i=rng.randrange(len(pts));px,py=pts[i];py+=rng.randrange(-29,30);sz=rng.randrange(1,4);pygame.draw.line(l,bright+(alpha,), (px,py),(px-d*(sz+3),py-sz),max(1,sz//2))
 elif style=='final':
  for j in range(3):arc(l,x+d*(25+j*19),y-48,d,48+j*9,36+j*10,ang+j*1.8,4.8,phase+j*.12,power,True,13)
  if phase>.86:
   for j in range(4):arc(l,x+d*(65+j*25),y-38,d,34+j*7,28+j*6,ang+j,4.9,phase+j*.1,power,True,16)
 else:
  for j in range(2 if style!='cut' else 1):arc(l,x+10*d,y-43,d,48+j*6,38+j*7,-1.8+math.sin(ang)*.7+j*.25,2.9,phase+j*.1,power,fire,10 if style!='cut' else 5)
 s.blit(l,(0,0))

def blade_trail(s,f,m,u,x,y):
    from characters.rengoku import animation
    from sprites import skeleton,full,_extent
    if not .29 < u < .86:return
    current=animation(m.slot,u,m)
    if current['tan_style']=='charge':return
    strength=current['tan_power']; fire=current['tan_style'] in ('fire','firewheel','dragon','final','firefall','fireline','flare')
    if strength<.05:return
    b=f.data.rig.get('scale',1.0);d=f.facing
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    def endpoints(t):
        pose=full(animation(m.slot,t,m)); J=skeleton(pose)
        offy=-_extent(J)*b if pose['ground'] else -36
        hand=J['hf']; ang=math.radians(pose.get('sword_angle',-52));vx,vy=math.cos(ang),math.sin(ang)
        def T(q):return (round(x+q[0]*b*d),round(y+offy+q[1]*b))
        return T(off(hand,vx*9,vy*9)),T(off(hand,vx*44,vy*44))
    step=.025 if m.active<20 else min(.013,.7/max(1,m.active))
    samples=[endpoints(max(.29,u-step*i)) for i in range(10,-1,-1)]
    dark,light=(255,88,22),(255,218,110)
    for j in range(len(samples)-1):
        a,b0=samples[j];c,d0=samples[j+1];fade=(j+1)/len(samples)*strength
        # Skip discontinuities at a change of animation pose.
        if math.dist(b0,d0)>75:continue
        pygame.draw.polygon(layer,dark+(round(140*fade),),[a,b0,d0,c])
        pygame.draw.polygon(layer,light+(round(200*fade),),[lerp(a,b0,.65),b0,d0,lerp(c,d0,.65)])
        pygame.draw.line(layer,(255,255,244,round(225*fade)),b0,d0,max(1,round(2*fade)))
    s.blit(layer,(0,0))

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
    """Non-graphic arcade contact flash: layered star, streaks, colored sparks."""
    t=max(0.,min(1.,age/max(.01,life)));fade=1-t
    if fade<=0:return
    fire=True
    radius=(39 if heavy else 23)*(.70+.55*min(1,t*5)); layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    colors=((231,62,18),(255,146,39),(255,222,128),(255,255,238))
    angle=seed*.81+direction*.18
    rng=random.Random(int(seed)+42);a=[];rays=[rng.uniform(.74,1.32) for _ in range(9)]
    for j in range(18):
        a0=angle+j*math.pi/9;r=radius*(rays[j//2] if j%2==0 else .25)
        a.append((math.cos(a0)*r,math.sin(a0)*r))
    def star(scale,c,alpha):
        pygame.draw.polygon(layer,c+(round(alpha*fade),),[(round(x+px*scale),round(y+py*scale)) for px,py in a])
    if t<.78:
        star(1.18,colors[0],180);star(1,colors[1],245);star(.65,colors[2],255);star(.38,colors[3],255)
    rcol=(255,172,45) if fire else (115,213,255)
    for j in range(2 if heavy else 1):
        r=radius*(.58+t*1.15+j*.21);pts=[(round(x+math.cos(angle+i*.13)*r),round(y+math.sin(angle+i*.13)*r*.7)) for i in range(28)]
        pygame.draw.lines(layer,rcol+(round(160*fade),),False,pts,max(1,round(3*fade)))
    for j in range(11 if heavy else 6):
        a0=angle+j*2.4;r=radius*(.8+t*rng.uniform(.8,1.8));px=x+math.cos(a0)*r;py=y+math.sin(a0)*r
        q=8+10*fade;col=colors[2] if j%3 else rcol
        pygame.draw.line(layer,col+(round(235*fade),),(round(px),round(py)),(round(px-math.cos(a0)*q),round(py-math.sin(a0)*q)),max(1,round(2.4*fade)))
    s.blit(layer,(0,0))

def fighter_layer(s,f,frame,cam,gy):
    if f.data.id!='rengoku':return False
    from settings import GROUND_Y
    from characters.rengoku import animation,spec
    from player import phase_u
    x=f.x-cam;y=GROUND_Y-f.alt;m=f.move if f.state=='attack' else None
    if m and spec(m.slot):
        u=phase_u(m,max(0,f.move_f));pose=animation(m.slot,u,m)
        effects(s,x,y,f.facing,pose['tan_style'],pose['tan_phase'],pose['tan_power'])
        blade_trail(s,f,m,u,x,y)
    s.blit(frame,(round(x-frame.get_width()/2),round(y-gy)))
    return True

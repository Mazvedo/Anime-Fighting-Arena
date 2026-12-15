"""Articulated pixel-art sprite and stylized water/fire effects for Tanjiro."""
import math,random
import pygame
OUT=(25,18,29); SKIN=(236,190,151); HI=(255,220,179)
GREEN=(49,145,110); GLO=(26,93,75); GHI=(77,179,137); DARK=(24,31,35)
BROWN=(58,35,44); BHI=(89,50,57); BLO=(37,25,34)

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
  for j in range(rows):
   l0,r0=lerp(a,d,j/rows),lerp(b,c,j/rows);l1,r1=lerp(a,d,(j+1)/rows),lerp(b,c,(j+1)/rows)
   for i in range(cols):
    pts=[lerp(l0,r0,i/cols),lerp(l0,r0,(i+1)/cols),lerp(l1,r1,(i+1)/cols),lerp(l1,r1,i/cols)]
    color=(GLO if shadow else GREEN) if (i+j+shift)%2==0 else DARK
    poly(pts,color,False)
  pygame.draw.lines(surf,OUT,True,[T(p) for p in q],max(1,round(S)))
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];u=pose.get('tan_u',0);power=pose.get('tan_power',0)
 flow=max(0,pose.get('lean',0))*.38+power*math.sin(u*28)*3
 # Back hem of the haori, flowing opposite the movement, never obscures face.
 back=(off(sh,-10,-3),off(ch,-2,1),off(hip,-3,20),off(hip,-22-flow,15))
 checker(back,3,4,1,True)
 P(hip,[(-22-flow,15),(-3,20),(-6,15),(-20-flow,11)],(151,156,149),False)
 for k in ('b','f'):
  hj,kn,an,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k]
  limb(hj,kn,7.1 if k=='f' else 6.0,7.3 if k=='f' else 6.3,BROWN if k=='f' else BLO,BHI if k=='f' else BROWN)
  calf=lerp(kn,an,.55);limb(kn,calf,7.1 if k=='f' else 6.3,5.6 if k=='f' else 4.8,BROWN if k=='f' else BLO,BHI if k=='f' else BROWN)
  limb(calf,an,4.6,3.6,(217,214,209),(246,243,231) if k=='f' else (183,181,181))
  ux,uy=norm(calf,an);nx,ny=-uy,ux
  for j in range(1,5):
   q=lerp(calf,an,j/5);line(off(q,nx*4,ny*4),off(q,-nx*4+ux*1.5,-ny*4+uy*1.5),(145,139,145))
  P(an,[(-4,-1),(3,-2),(7,0),(9,3),(8,5),(-5,5)],(107,48,52));line(off(an,-3,3),off(toe,3,3),(224,194,170),2);line(off(an,-4,5),off(toe,3,5),OUT)
 def arm(k):
  e,hand=J['e'+k],J['h'+k];root=off(sh,3 if k=='f' else -4,0);q=lerp(e,hand,.75)
  checker(quad(root,e,6.6 if k=='f' else 4.9,6.2 if k=='f' else 4.7),2,2,0 if k=='f' else 1,k=='b')
  checker(quad(e,q,6.2 if k=='f' else 4.7,5.1 if k=='f' else 4.0),2,2,1 if k=='f' else 0,k=='b')
  limb(q,hand,4.1,3.6,BROWN,BHI);P(hand,[(-3,-3),(2,-4),(5,-1),(5,3),(2,5),(-3,3)],SKIN)
  line(off(hand,-1,-2),off(hand,3,-1),HI)
 if pose.get('tan_twohand'):
  # Keep the second hand visually attached to the hilt on the two-handed animation.
  J=dict(J); ang=math.radians(pose.get('sword_angle',-52));hand=J['hf']
  J['hb']=off(hand,-math.cos(ang)*6,-math.sin(ang)*6)
  J['eb']=lerp(J['eb'],lerp(off(sh,-4,0),J['hb'],.5),.65)
 arm('b')
 # Turned torso: visible chest plane and a narrower far shoulder.
 poly([off(sh,-8,-4),off(sh,7,-4),off(sh,10,3),off(hip,8,3),off(hip,-8,3)],BROWN)
 poly([off(sh,0,-4),off(sh,7,-3),off(hip,7,1),off(hip,1,1)],BHI,False)
 checker((off(sh,-10,-4),off(sh,-3,-2),off(hip,-1,12),off(hip,-17-flow*.6,11)),2,4,0)
 checker((off(sh,5,-3),off(sh,9,-3),off(hip,12,10),off(hip,6,11)),1,4,1,True)
 poly([off(h,-3,6),off(h,4,6),off(sh,5,-1),off(sh,-3,0)],BROWN)
 line(off(sh,-1,-4),off(sh,5,-3),(222,223,213),2)
 for j in range(3):
  p=lerp(off(sh,4,0),off(hip,4,-1),(j+1)/5);line(p,off(p,1,0),(216,211,204))
 P(hip,[(-7,-3),(7,-3),(7,1),(-7,1)],(225,221,213));P(hip,[(3,-3),(7,-3),(7,1),(3,1)],(172,172,169));line(off(hip,4,-2),off(hip,6,-2),(248,244,232))
 arm('f')
 # Three-quarter face. Back hair, ear and exposed skin precede the fringe.
 P(h,[(-10,5),(-14,1),(-11,-4),(-15,-9),(-10,-10),(-12,-15),(-5,-14),(-6,-19),(0,-15),(3,-19),(5,-14),(10,-15),(9,-11),(13,-9),(10,-5),(11,-1),(6,3),(-4,7)],(65,26,39))
 P(h,[(-7,-6),(-3,-11),(3,-11),(8,-8),(10,-3),(10,3),(7,7),(3,10),(-2,8),(-6,5),(-8,0)],SKIN)
 P(h,[(0,-8),(6,-8),(9,-3),(9,3),(6,7),(3,8),(0,6),(-1,0)],HI,False)
 P(h,[(-8,0),(-6,-1),(-4,1),(-5,4),(-7,4)],(211,155,130))
 P(h,[(-7,0),(-5,1),(-6,3)],SKIN,False)
 # Short burgundy spikes frame the forehead without painting over the eyes.
 P(h,[(-10,1),(-11,-6),(-14,-10),(-9,-10),(-11,-14),(-5,-13),(-5,-17),(0,-13),(3,-17),(5,-13),(10,-14),(9,-10),(12,-8),(10,-5),(8,-5),(6,-8),(3,-9),(0,-8),(-2,-10),(-4,-6),(-6,-2),(-7,4)],(83,31,46))
 for pts in [[(-10,-9),(-7,-12),(-5,-10),(-8,-5)],[(-4,-14),(0,-11),(-2,-8)],[(3,-14),(6,-11),(4,-10)],[(8,-12),(10,-8),(8,-9)]]:P(h,pts,(142,58,73),False)
 # Tanjiro's forehead scar remains visible above his near eye.
 P(h,[(-3,-7),(0,-8),(1,-6),(-1,-5),(0,-4),(-3,-4),(-4,-5)],(149,57,58),False)
 # Larger near eye and narrower far eye, on a common baseline.
 for ex,ww in [(-3,5),(4,4)]:
  line(off(h,ex,-2),off(h,ex+ww-1,-3),OUT)
  P(h,[(ex,-1),(ex+ww-1,-1),(ex+ww-1,2),(ex,2)],(250,238,226),False)
  line(off(h,ex+ww-2,-1),off(h,ex+ww-2,2),(124,37,52))
  line(off(h,ex+ww-2,0),off(h,ex+ww-2,0),(188,85,94))
 line(off(h,2,6),off(h,6,5),(110,65,58))
 # Hanafuda earring, behind the jaw.
 P(h,[(-7,5),(-4,5),(-4,14),(-7,14)],(236,231,216));line(off(h,-6,6),off(h,-5,6),(172,53,52),2);line(off(h,-6,11),off(h,-5,11),(58,62,62));line(off(h,-6,13),off(h,-5,13),(58,62,62))
 # Black Nichirin blade follows wrist and interpolated animation angles.
 hand=J['hf']; ang=math.radians(pose.get('sword_angle',-52));vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
 root=off(hand,vx*3,vy*3);tip=off(root,vx*41,vy*41);bend=off(root,vx*31-nx*1.5,vy*31-ny*1.5)
 line(off(hand,-vx*8,-vy*8),root,(72,40,42),4)
 for j in range(3):
  pp=off(hand,-vx*(2+j*2),-vy*(2+j*2));line(off(pp,nx*1.5,ny*1.5),off(pp,-nx*1.5,-ny*1.5),(178,142,123))
 poly([off(root,nx*5,ny*5),off(root,-nx*5,-ny*5),off(root,-nx*5+vx*2,-ny*5+vy*2),off(root,nx*5+vx*2,ny*5+vy*2)],(128,132,138))
 poly([off(root,nx*1.8,ny*1.8),off(root,-nx*1.8,-ny*1.8),bend,tip,off(bend,nx*2.3,ny*2.3)],(48,48,63));line(off(root,nx*1.7,ny*1.7),off(bend,nx*2.3,ny*2.3),(170,179,195));line(off(bend,nx*2.3,ny*2.3),tip,(232,239,247))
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
 w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA); fire=style in ('fire','firewheel','dragon','final','firefall','fireline','flare'); ang=phase*math.tau*2
 if style=='charge':
  for j in range(7):arc(l,x,y-40,d,17+j*3,32+j*3,-2.7+ang+j*.7,2.2,phase+j*.1,power*.6,False,3)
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
  arc(l,x+12*d,y-43,d,40,31,-1.6+ang*.15,2.2,phase,power*.66,False,3)
 elif style=='cross':
  arc(l,x+23*d,y-46,d,52,35,-2.0,2.5,phase,power,False,8)
  arc(l,x+23*d,y-42,d,48,34,-.25,-2.5,phase+.12,power*.85,False,7)
 elif style=='firefall':
  for j in range(3):arc(l,x+26*d,y-55+j*10,d,32+j*8,50+j*8,-2.6+j*.35,3.7,phase+j*.1,power,True,13-j*2)
 elif style in ('wheel','firewheel','spiral'):
  for j in range(3):arc(l,x+12*d,y-45,d,44+j*9,43+j*7,ang+j*2.1,5.15,phase+j*.1,power,fire,10-j*2)
 elif style in ('falls','rise'):
  for j in range(3):arc(l,x+42*d,y-55-j*31,d,26+j*6,55+j*18,-1.9+math.sin(ang+j)*.35,3.1,phase+j*.1,power,False,15-j*3)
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
    from characters.tanjiro import animation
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
    dark,light=((255,88,22),(255,218,110)) if fire else ((27,126,245),(177,237,255))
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
    fire=style in ('fire','firewheel','dragon','final','firefall','fireline','flare')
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
    if f.data.id!='tanjiro':return False
    from settings import GROUND_Y
    from characters.tanjiro import animation,spec
    from player import phase_u
    x=f.x-cam;y=GROUND_Y-f.alt;m=f.move if f.state=='attack' else None
    if m and spec(m.slot):
        u=phase_u(m,max(0,f.move_f));pose=animation(m.slot,u,m)
        effects(s,x,y,f.facing,pose['tan_style'],pose['tan_phase'],pose['tan_power'])
        blade_trail(s,f,m,u,x,y)
    s.blit(frame,(round(x-frame.get_width()/2),round(y-gy)))
    return True

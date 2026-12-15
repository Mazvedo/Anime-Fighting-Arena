"""Articulated pixel-art sprite and beast-style slash effects for Inosuke.
Intentionally distinct from Tanjiro/Zenitsu: pale serrated slash trails, dust and feral rush lines.
"""
import math, random
import pygame
OUT=(24,18,29); SKIN=(238,211,187); HI=(252,236,220)
FUR=(172,160,145); FUR_HI=(205,193,179); FUR_D=(128,118,109)
PINK=(232,162,174); SNOUT=(232,155,162); BLUE=(92,184,244); WHITE=(244,250,255)
PANTS=(36,52,88); PANTS_H=(54,74,118); PANTS_D=(24,34,64); WRAP=(196,182,164)
STEEL=(132,150,172); STEEL_H=(220,236,248); STEEL_D=(82,96,112)
DUST=(176,164,146); DUST_H=(224,214,196)

def off(p,x,y): return (p[0]+x,p[1]+y)
def lerp(a,b,u): return (a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u)
def norm(a,b):
 x,y=b[0]-a[0],b[1]-a[1]; l=max(.1,math.hypot(x,y)); return (x/l,y/l)

def _poly(surf, pts, c, edge=True):
    pygame.draw.polygon(surf,c,pts)
    if edge and len(pts)>=2:
        pygame.draw.lines(surf,OUT,True,pts,1)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
 b=rig.get('scale',1.0); S=scale; dx=anchor[0]; dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 surf=pygame.Surface((round(canvas[0]*S),round(canvas[1]*S)), pygame.SRCALPHA)
 def T(p): return round((dx+p[0]*b)*S), round((dy+p[1]*b)*S)
 def poly(pts,c,edge=True):
  _poly(surf,[T(p) for p in pts],c,edge)
 def P(p,pts,c,edge=True): poly([off(p,*q) for q in pts],c,edge)
 def line(a,z,c,w=1): pygame.draw.line(surf,c,T(a),T(z),max(1,round(w*S)))
 def quad(a,z,w1,w2):
  ux,uy=norm(a,z); nx,ny=-uy,ux
  return (off(a,nx*w1,ny*w1),off(a,-nx*w1,-ny*w1),off(z,-nx*w2,-ny*w2),off(z,nx*w2,ny*w2))
 def limb(a,z,w1,w2,c,hi=None):
  q=quad(a,z,w1,w2); poly(q,c)
  if hi: poly([q[0],a,z,q[3]],hi,False)
 from characters.inosuke import blade_layout
 J,angle_f,angle_b=blade_layout(pose,J)
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head']
 # legs
 for k in ('b','f'):
  hj,kn,an,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k]
  limb(hj,kn,7.3,7.0,PANTS_D if k=='b' else PANTS,PANTS_H if k=='f' else PANTS)
  calf=lerp(kn,an,.55); limb(kn,calf,7.0,5.6,PANTS_D if k=='b' else PANTS,PANTS_H if k=='f' else PANTS)
  q=lerp(calf,an,.76)
  for j in range(6):
   ang=math.radians(-175+j*35); p1=off(q,math.cos(ang)*3.5,math.sin(ang)*3.5); p2=off(p1,math.cos(ang)*5.5,math.sin(ang)*5.5+1.5)
   line(p1,p2,FUR_HI if j%2 else FUR,2)
  P(an,[(-5,-1),(4,-2),(8,1),(11,5),(8,7),(-6,6)],(224,210,197))
  line(off(an,-4,5),off(toe,3,5),OUT)
  for d in (-3,0,3): line(off(toe,d,1),off(toe,d+1,3),(188,170,154),1)
 # torso and abs
 poly([off(sh,-10,-2),off(sh,10,-2),off(hip,9,2),off(hip,-9,2)],SKIN)
 poly([off(sh,-2,-2),off(sh,3,-2),off(hip,3,1),off(hip,-2,1)],HI,False)
 for yy in (2,7,12): line(off(ch,-4,yy),off(ch,4,yy),(212,188,168),1)
 for dx_ab in (-8,-4,4,8): line(off(hip,dx_ab,-2),off(hip,dx_ab*0.6+1,14),(198,174,153),1)
 # waist fur pelt
 pelt=[off(hip,-18,1),off(hip,18,1),off(hip,14,12),off(hip,8,16),off(hip,3,14),off(hip,-2,17),off(hip,-9,14),off(hip,-14,16)]
 poly(pelt,FUR)
 poly([off(hip,-12,5),off(hip,11,5),off(hip,9,12),off(hip,-10,12)],FUR_HI,False)
 for sp in (-16,-11,-6,-1,4,9,14):
  line(off(hip,sp,14),off(hip,sp+(-1 if sp<0 else 1),20),FUR_D,1.4)
 # arms
 def arm(k):
  e,hand=J['e'+k],J['h'+k]; root=off(sh,3 if k=='f' else -4,0); q=lerp(e,hand,.76)
  limb(root,e,6.4,6.0,SKIN,HI if k=='f' else SKIN)
  limb(e,q,6.0,5.0,SKIN,HI if k=='f' else SKIN)
  limb(q,hand,4.4,3.5,SKIN,HI)
  P(hand,[(-3,-3),(2,-4),(5,-1),(5,3),(2,5),(-3,3)],SKIN)
 arm('b'); arm('f')
 # boar head
 P(h,[(-12,5),(-17,0),(-16,-6),(-12,-12),(-4,-16),(6,-15),(12,-10),(15,-4),(14,4),(8,10),(-2,12)],FUR)
 for angd,ln in [(-165,5),(-140,6),(-118,6),(-92,4),(-66,5),(-40,4),(-18,3),(14,4),(36,5),(60,6),(82,5),(112,4)]:
  a=math.radians(angd); p1=off(h,math.cos(a)*10,math.sin(a)*10-2); p2=off(p1,math.cos(a)*ln,math.sin(a)*ln)
  line(p1,p2,FUR_D,2)
 poly([off(h,-10,-7),off(h,-14,-14),off(h,-7,-13)],PINK)
 poly([off(h,9,-6),off(h,13,-12),off(h,6,-13)],PINK)
 for sx in (-6,6):
  ex,ey=T(off(h,sx-3,-2)); ew=max(2,round(6*S)); eh=max(2,round(6*S))
  pygame.draw.ellipse(surf, WHITE, (ex,ey,ew,eh))
  ex,ey=T(off(h,sx-2,-1)); ew=max(2,round(4*S)); eh=max(2,round(4*S))
  pygame.draw.ellipse(surf, (126,204,255), (ex,ey,ew,eh))
  pygame.draw.circle(surf, (28,58,98), T(off(h,sx,-0.2)), max(1,round(1.5*S)))
 poly([off(h,-4,1),off(h,4,1),off(h,7,7),off(h,0,11),off(h,-7,7)],SNOUT)
 ex,ey=T(off(h,-3,5)); pygame.draw.ellipse(surf, (188,108,122), (ex,ey,max(2,round(2*S)),max(2,round(3*S))))
 ex,ey=T(off(h,1,5)); pygame.draw.ellipse(surf, (188,108,122), (ex,ey,max(2,round(2*S)),max(2,round(3*S))))
 poly([off(h,-10,5),off(h,-13,8),off(h,-10,11)],(235,228,215)); poly([off(h,10,5),off(h,13,8),off(h,10,11)],(235,228,215))
 # swords
 def draw_blade(hand,ang_override=None,flip=False):
  ang=math.radians(ang_override); vx,vy=math.cos(ang),math.sin(ang); nx,ny=-vy,vx
  pom=off(hand,-vx*7,-vy*7); root=off(hand,vx*2.5,vy*2.5); tip=off(root,vx*42,vy*42)
  bend=off(root,vx*31 + nx*(1.8 if flip else -1.8), vy*31 + ny*(1.8 if flip else -1.8))
  line(pom,root,WRAP,4)
  for j in range(3):
   pp=off(hand,-vx*(1.5+j*2.1),-vy*(1.5+j*2.1)); line(off(pp,nx*1.3,ny*1.3),off(pp,-nx*1.3,-ny*1.3),(142,130,116))
  poly([off(root,nx*4.8,ny*4.8),off(root,-nx*4.8,-ny*4.8),off(root,-nx*4.8+vx*2.0,-ny*4.8+vy*2.0),off(root,nx*4.8+vx*2.0,ny*4.8+vy*2.0)],(114,116,124))
  poly([off(root,nx*1.8,ny*1.8),off(root,-nx*1.8,-ny*1.8),bend,tip,off(bend,nx*2.4,ny*2.4)],STEEL)
  line(off(root,nx*1.5,ny*1.5),off(bend,nx*2.2,ny*2.2),STEEL_H)
  line(off(bend,nx*2.1,ny*2.1),tip,WHITE)
  teeth=[]
  for j in range(8):
   q=j/7; base=lerp(root,bend,q*.82+.08); side=1 if flip else -1
   teeth.extend([off(base,nx*1.0*side,ny*1.0*side), off(base,nx*3.7*side+vx*1.2,ny*3.7*side+vy*1.2), off(base,nx*1.0*side+vx*2.6,ny*1.0*side+vy*2.6)])
  if teeth: pygame.draw.lines(surf,STEEL_D,False,[T(p) for p in teeth],max(1,round(S)))
 draw_blade(J['hb'],angle_b,True)
 draw_blade(J['hf'],angle_f,False)
 return surf

# --- VFX ---
def _jag_arc(layer,x,y,d,rx,ry,start,length,phase,power,width=10):
 N=32; outer=[]; inner=[]; core=[]
 for i in range(N+1):
  q=i/N; a=start+q*length; wob=math.sin(q*22-phase*16)*0.12+math.sin(q*9+phase*11)*0.08
  rad=1.0+wob; w=width*(.16+.84*math.sin(math.pi*q)**.7)*power
  cx=x+d*(rx*rad)*math.cos(a); cy=y+(ry*rad)*math.sin(a)
  nx=-math.sin(a); ny=math.cos(a)
  outer.append((cx+nx*w*1.15,cy+ny*w*1.15)); inner.append((cx-nx*w*.6,cy-ny*w*.6)); core.append((cx,cy))
 poly_pts=[(round(px),round(py)) for px,py in outer+inner[::-1]]
 pygame.draw.polygon(layer,(92,132,176,int(125*power)),poly_pts)
 pygame.draw.lines(layer,(222,244,255,int(230*power)),False,[(round(px),round(py)) for px,py in core],max(1,round(width*.22*power)))
 pygame.draw.lines(layer,(166,214,248,int(180*power)),False,[(round(px),round(py)) for px,py in outer],max(1,round(width*.12*power)))


def _claw_slash(layer,x,y,d,spread,phase,power,count=2):
 for i in range(count):
  offs=(i-(count-1)/2.0)*spread
  _jag_arc(layer,x+d*(8+offs*0.2),y-42+offs*0.35,d,46+abs(offs)*0.3,28+abs(offs)*0.15,-1.7+phase*0.4+offs*0.01,2.3,phase+i*.07,power,7)


def _dash_streaks(layer,x,y,d,phase,power,length=128):
 cols=[(72,110,152),(142,196,236),(245,251,255)]
 for j,c in enumerate(cols):
  pts=[]; rev=[]
  for i in range(34):
   q=i/33; xx=x+d*(-30+length*q); yy=y-43+3*math.sin(q*7-phase*10)+(j-1)*1.6
   w=(14-j*3)*(.12+.88*math.sin(math.pi*q)**.66)*power
   pts.append((round(xx),round(yy-w))); rev.append((round(xx),round(yy+w)))
  pygame.draw.polygon(layer,c+(round((160+25*j)*power),),pts+rev[::-1])
  for k in range(7):
   q=(k+1)/8.0; cx=x+d*(-12+length*q); cy=y-43+random.Random(int(phase*80)+k).uniform(-6,6)
   pygame.draw.line(layer,(245,251,255,round(220*power)),(round(cx),round(cy)),(round(cx-d*(8+j*5)),round(cy+1+j)),max(1,2-j))


def _dust(layer,x,y,d,power,count=7):
 rng=random.Random(int(x*3+y*5+power*1000))
 for _ in range(count):
  px=x+rng.uniform(-24,18)*d; py=y+rng.uniform(-3,6); rad=rng.uniform(2.5,7.5)*power
  pygame.draw.circle(layer,DUST+(round(110*power),),(round(px),round(py)),max(1,round(rad)))
  pygame.draw.circle(layer,DUST_H+(round(85*power),),(round(px-rad*.35),round(py-rad*.2)),max(1,round(rad*.55)))


def effects(s,x,y,d,style,phase,power):
 if power<=.01:return
 style=str(style).replace('ino_','')
 w,h=s.get_size(); l=pygame.Surface((w,h),pygame.SRCALPHA); ang=phase*math.tau*2
 if style=='charge':
  for j in range(5): _jag_arc(l,x,y-42,d,14+j*3,28+j*3,-2.5+ang+j*.75,1.9,phase+j*.07,power*.52,3)
 elif style in ('dash','drill'):
  _dash_streaks(l,x,y,d,phase,power,156 if style=='drill' else 118)
  _dust(l,x-d*18,y-6,d,power*.8,6)
 elif style=='spin':
  for j in range(3): _jag_arc(l,x+10*d,y-45,d,43+j*8,42+j*6,ang+j*2.0,5.0,phase+j*.08,power,9-j*2)
 elif style=='double':
  _claw_slash(l,x+18*d,y,d,13,phase,power,2)
 elif style=='beast':
  _claw_slash(l,x+20*d,y,d,16,phase,power,3)
  for j in range(2): _jag_arc(l,x+24*d,y-44-j*3,d,34+j*10,20+j*5,-1.0+j*.4+math.sin(ang+j)*.35,2.0,phase+j*.08,power*.78,6)
  _dust(l,x,y-2,d,power*.7,5)
 elif style in ('rise','rain'):
  for j in range(3): _jag_arc(l,x+34*d,y-56-j*26,d,24+j*7,52+j*18,-1.9+math.sin(ang+j)*.3,3.0,phase+j*.09,power,14-j*3)
 elif style in ('cut','fall','low'):
  _jag_arc(l,x+8*d,y-43,d,48,34,-1.7+math.sin(ang)*.6,2.6,phase,power,6)
 else:
  _jag_arc(l,x+10*d,y-43,d,46,34,-1.6+math.sin(ang)*.6,2.4,phase,power,6)
 s.blit(l,(0,0))


def blade_trail(s,f,m,u,x,y):
    from characters.inosuke import animation,blade_layout
    from sprites import skeleton,full,_extent
    if not .08 < u < .97:return
    current=animation(m.slot,u,m)
    if current['ino_style']=='charge':return
    strength=current['ino_power']
    if strength<.05:return
    b=f.data.rig.get('scale',1.0); d=f.facing; layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    def blade_points(hand,ang):
        a=math.radians(ang); vx,vy=math.cos(a),math.sin(a)
        return off(hand,vx*2.5,vy*2.5), off(hand,vx*44.5,vy*44.5)
    def endpoints(t):
        pose=full(animation(m.slot,t,m)); J=skeleton(pose); offy=-_extent(J)*b if pose['ground'] else -36
        J,fa,ba=blade_layout(pose,J)
        def T(q): return (round(x+q[0]*b*d), round(y+offy+q[1]*b))
        a1,b1=blade_points(J['hf'],fa); a2,b2=blade_points(J['hb'],ba)
        return (T(a1),T(b1)),(T(a2),T(b2))
    step=.025 if m.active<20 else min(.013,.7/max(1,m.active))
    samples=[endpoints(max(0.,u-step*i)) for i in range(10,-1,-1)]
    dark=(86,134,182); light=(236,248,255)
    for j in range(len(samples)-1):
        (a1,b1),(a2,b2)=samples[j]; (c1,d1),(c2,d2)=samples[j+1]; fade=(j+1)/len(samples)*strength
        if 2.5<math.dist(b1,d1)<=65:
            pygame.draw.polygon(layer,dark+(round(116*fade),),[a1,b1,d1,c1])
            pygame.draw.polygon(layer,light+(round(172*fade),),[lerp(a1,b1,.66),b1,d1,lerp(c1,d1,.66)])
        if 2.5<math.dist(b2,d2)<=65:
            pygame.draw.polygon(layer,dark+(round(92*fade),),[a2,b2,d2,c2])
            pygame.draw.polygon(layer,light+(round(154*fade),),[lerp(a2,b2,.66),b2,d2,lerp(c2,d2,.66)])
    s.blit(layer,(0,0))


def dash_path(s,x0,x1,y,age,life,style,seed):
    style=str(style).replace('ino_','')
    k=max(0.0,min(1.0,1.0-age/max(.01,life)))
    if k<=0:return
    d=1 if x1>=x0 else -1
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    length=abs(x1-x0)+24
    cx=min(x0,x1)+length/2
    _dash_streaks(layer,cx,y+1,d,seed*0.07,k*.95,length)
    # jagged trailing scratches
    rng=random.Random(int(seed)+321)
    base_y=y-40
    for i in range(7 if style!='dash' else 5):
        t=i/max(1,(6 if style!='dash' else 4))
        px=x0+(x1-x0)*t; py=base_y+rng.uniform(-12,12)
        ln=rng.uniform(10,24)*(1.0 if style=='drill' else .8)
        pygame.draw.line(layer,(246,252,255,round(210*k)),(round(px),round(py)),(round(px-d*ln),round(py+rng.uniform(-4,4))),max(1,2 if style!='dash' else 1))
    _dust(layer,x0,y+2,d,k*.75,4); _dust(layer,x1,y+2,d,k*.95,5)
    s.blit(layer,(0,0))


def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
    style=str(style).replace('ino_','')
    t=max(0.,min(1.,age/max(.01,life))); fade=1-t
    if fade<=0:return
    radius=(36 if heavy else 22)*(.72+.52*min(1,t*5)); layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    colors=((78,118,164),(118,184,236),(232,248,255),(255,255,255))
    angle=seed*.77+direction*.18; rng=random.Random(int(seed)+73); pts=[]; rays=[rng.uniform(.74,1.32) for _ in range(9)]
    for j in range(18):
        a0=angle+j*math.pi/9; r=radius*(rays[j//2] if j%2==0 else .24); pts.append((math.cos(a0)*r,math.sin(a0)*r))
    def star(scale,c,alpha): pygame.draw.polygon(layer,c+(round(alpha*fade),),[(round(x+px*scale),round(y+py*scale)) for px,py in pts])
    if t<.80:
        star(1.15,colors[0],168); star(1,colors[1],236); star(.66,colors[2],255); star(.40,colors[3],255)
    # Two angled claw marks.
    for sign in (-1,1):
        ax=angle+sign*0.48
        r=radius*(.7+t*1.1)
        p0=(round(x+math.cos(ax)*r*.1), round(y+math.sin(ax)*r*.1))
        p1=(round(x+math.cos(ax)*r), round(y+math.sin(ax)*r*.6))
        pygame.draw.line(layer,(240,251,255,round(225*fade)),p0,p1,max(1,round(3*fade if heavy else 2*fade+1)))
    # sparks
    for j in range(11 if heavy else 6):
        a0=angle+j*2.4; r=radius*(.8+t*rng.uniform(.8,1.8)); px=x+math.cos(a0)*r; py=y+math.sin(a0)*r; q=8+10*fade; col=colors[2] if j%3 else colors[1]
        pygame.draw.line(layer,col+(round(235*fade),),(round(px),round(py)),(round(px-math.cos(a0)*q),round(py-math.sin(a0)*q)),max(1,round(2.4*fade)))
    _dust(layer,x,y+10,1,fade*.7,6 if heavy else 4)
    s.blit(layer,(0,0))


def fighter_layer(s,f,frame,cam,gy):
    if f.data.id!='inosuke':return False
    from settings import GROUND_Y
    from characters.inosuke import animation,spec
    from player import phase_u
    x=f.x-cam; y=GROUND_Y-f.alt; m=f.move if f.state=='attack' else None
    if m and spec(m.slot):
        u=phase_u(m,max(0,f.move_f)); pose=animation(m.slot,u,m)
        if pose['ino_style'] in ('charge','dash','drill','beast','spin','rain'):
            effects(s,x,y,f.facing,pose['ino_style'],pose['ino_phase'],pose['ino_power'])
        blade_trail(s,f,m,u,x,y)
    s.blit(frame,(round(x-frame.get_width()/2),round(y-gy)))
    return True

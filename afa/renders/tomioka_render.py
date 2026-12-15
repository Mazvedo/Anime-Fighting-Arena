"""Giyu Tomioka sprite and water-style sword effects."""
import math, random
import pygame
OUT=(22,18,28); SKIN=(235,205,180); HI=(252,232,214)
UNI=(24,36,56); UNI_H=(36,52,78); UNI_D=(18,26,41)
HAIR=(23,28,44); HAIR_H=(48,65,99); WATER=(22,116,226); WATER2=(64,185,255); WATER3=(180,238,255); WHITE=(245,252,255)
MAROON=(156,65,102); MAROON_D=(102,40,70); GREEN=(54,126,104); GOLD=(205,181,88); TEAL=(35,91,82)

def off(p,x,y): return (p[0]+x,p[1]+y)
def lerp(a,b,u): return (a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u)
def norm(a,b):
 x,y=b[0]-a[0],b[1]-a[1]; l=max(.1,math.hypot(x,y)); return (x/l,y/l)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
 b=rig.get('scale',1.0); S=scale; dx=anchor[0]; dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 surf=pygame.Surface((round(canvas[0]*S),round(canvas[1]*S)), pygame.SRCALPHA)
 def T(p): return round((dx+p[0]*b)*S), round((dy+p[1]*b)*S)
 def poly(pts,c,edge=True):
  pts=[T(p) for p in pts]; pygame.draw.polygon(surf,c,pts)
  if edge: pygame.draw.lines(surf,OUT,True,pts,max(1,round(S)))
 def P(p,pts,c,edge=True): poly([off(p,*q) for q in pts], c, edge)
 def line(a,z,c,w=1): pygame.draw.line(surf,c,T(a),T(z),max(1,round(w*S)))
 def quad(a,z,w1,w2):
  ux,uy=norm(a,z); nx,ny=-uy,ux
  return (off(a,nx*w1,ny*w1),off(a,-nx*w1,-ny*w1),off(z,-nx*w2,-ny*w2),off(z,nx*w2,ny*w2))
 def limb(a,z,w1,w2,c,hi=None):
  q=quad(a,z,w1,w2); poly(q,c)
  if hi: poly([q[0],a,z,q[3]],hi,False)
  return q
 def checker(q, cols, rows):
  a,b,c,d=q
  for j in range(rows):
   l0,r0=lerp(a,d,j/rows),lerp(b,c,j/rows); l1,r1=lerp(a,d,(j+1)/rows),lerp(b,c,(j+1)/rows)
   for i in range(cols):
    pts=[lerp(l0,r0,i/cols),lerp(l0,r0,(i+1)/cols),lerp(l1,r1,(i+1)/cols),lerp(l1,r1,i/cols)]
    # The fabric is a three-color tessellation, with each tile following the sleeve.
    a0,b0,c0,d0=pts; center=lerp(lerp(a0,c0,.5),lerp(b0,d0,.5),.5)
    poly(pts,GREEN if (i+j)%2==0 else GOLD,False)
    poly([a0,b0,center],GOLD if (i+j)%2==0 else (235,207,119),False)
    poly([a0,center,d0],TEAL,False)
    poly([b0,c0,center],GREEN,False)
  pygame.draw.lines(surf,OUT,True,[T(p) for p in q],max(1,round(S)))
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head']; u=pose.get('tomi_u',0); power=pose.get('tomi_power',0)
 flow=max(0,pose.get('lean',0))*.34+power*math.sin(u*22)*2.5
 # Low tied ponytail, behind the head and coat. The tips sway with the sprite.
 tail=flow*.45+math.sin(u*18)*power*2
 P(h,[(-7,1),(-13,0),(-18-tail,4),(-24-tail,5),(-19-tail,8),(-27-tail,13),(-20-tail,13),(-25-tail,20),(-17-tail,17),(-19-tail,24),(-12-tail,18),(-8,12),(-4,5)],HAIR)
 P(h,[(-10,3),(-15-tail,5),(-20-tail,8),(-15-tail,8),(-23-tail,13),(-16-tail,12),(-19-tail,19),(-13-tail,15),(-9,8)],HAIR_H,False)
 P(h,[(-10,1),(-13,1),(-14,5),(-11,7),(-9,5)],(35,37,52))
 # haori backs
 left_back=(off(sh,-10,-3),off(ch,-2,1),off(hip,-2,20),off(hip,-22-flow,16))
 poly(left_back,MAROON_D); poly([left_back[0],off(hip,-12-flow,16),left_back[-1]],MAROON,False)
 right_back=(off(sh,2,-2),off(sh,10,-1),off(hip,18,15),off(hip,8,20))
 checker(right_back,2,4)
 # legs
 for k in ('b','f'):
  hj,kn,an,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k]
  limb(hj,kn,7.0,7.2,UNI_D if k=='b' else UNI,UNI_H if k=='f' else UNI)
  calf=lerp(kn,an,.55); limb(kn,calf,7.0,5.8,UNI_D if k=='b' else UNI,UNI_H if k=='f' else UNI)
  limb(calf,an,4.5,3.5,(228,230,234),(249,249,250) if k=='f' else (200,205,214))
  ux,uy=norm(calf,an); nx,ny=-uy,ux
  for j in range(1,5):
   q=lerp(calf,an,j/5); line(off(q,nx*4,ny*4),off(q,-nx*4+ux*1.5,-ny*4+uy*1.5),(158,164,176))
  P(an,[(-4,-1),(3,-2),(7,0),(9,3),(8,5),(-5,5)],(58,72,92)); line(off(an,-3,3),off(toe,3,3),(220,224,230),2); line(off(an,-4,5),off(toe,3,5),OUT)
 # arms
 def arm(k):
  e,hand=J['e'+k],J['h'+k]; root=off(sh,3 if k=='f' else -4,0); q=lerp(e,hand,.75)
  # Haori sleeves are the outermost garment, covering the uniform upper arm.
  if k=='f':
   checker(quad(root,e,7.0,7.0),2,2)
   checker(quad(e,q,7.0,6.5),2,2)
  else:
   limb(root,e,7.0,7.0,MAROON,MAROON_D)
   limb(e,q,7.0,6.5,MAROON,(185,85,116))
  limb(q,hand,3.9,3.4,UNI,UNI_H)
  line(off(q,-2,0),off(q,2,1),(223,225,233))
  P(hand,[(-3,-3),(2,-4),(5,-1),(5,3),(2,5),(-3,3)],SKIN)
  line(off(hand,0,-2),off(hand,3,-1),HI)
 if pose.get('tomi_twohand'):
  J=dict(J); ang=math.radians(pose.get('sword_angle',-50)); hand=J['hf']
  J['hb']=off(hand,-math.cos(ang)*6,-math.sin(ang)*6); J['eb']=lerp(J['eb'],lerp(off(sh,-4,0),J['hb'],.5),.65)
 arm('b')
 # uniform torso
 poly([off(sh,-9,-4),off(sh,9,-4),off(hip,8,3),off(hip,-9,3)],UNI)
 poly([off(sh,-2,-4),off(sh,4,-4),off(hip,4,1),off(hip,-2,1)],UNI_H,False)
 # split haori fronts
 poly([off(sh,-12,-4),off(sh,-4,-3),off(hip,-1,12),off(hip,-14-flow*.6,11)], MAROON)
 poly([off(sh,4,-3),off(sh,11,-4),off(hip,13,9),off(hip,5,10)], TEAL)
 checker((off(sh,4,-3),off(sh,11,-4),off(hip,13,9),off(hip,5,10)),2,4)
 line(off(sh,-3,-4),off(sh,2,-3),(226,229,236),2)
 for j in range(3):
  p=lerp(sh,hip,(j+1)/5); line(off(p,0,-1),off(p,1,0),(216,211,204))
 P(hip,[(-7,-3),(7,-3),(7,1),(-7,1)],(226,228,234)); P(hip,[(1,-3),(5,-3),(5,1),(1,1)],(176,181,188)); line(off(hip,2,-2),off(hip,4,-2),(248,244,232))
 arm('f')
 # Hair behind the face: narrow head silhouette, asymmetric layered locks.
 P(h,[(-7,-7),(-12,-9),(-10,-4),(-16,-2),(-10,0),(-15,5),(-8,3),(-12,11),(-5,8),(-8,15),(0,10),(4,7),(8,0),(8,-8),(3,-13),(-3,-14)],HAIR)
 P(h,[(-7,-9),(-10,-6),(-14,-3),(-7,-5),(-10,1),(-7,0),(-12,5),(-5,3),(-8,10),(-3,7),(-2,-3)],HAIR_H,False)
 # Skin is drawn AFTER the rear hair, so the face cannot disappear under it.
 P(h,[(-5,-7),(1,-10),(6,-7),(8,-3),(8,0),(8,2),(8,4),(7,7),(3,10),(-1,9),(-5,5),(-6,0)],SKIN)
 P(h,[(1,-7),(5,-6),(7,-2),(7,2),(5,6),(2,8),(-1,6),(0,0)],HI,False)
 P(h,[(-6,-1),(-3,-1),(-3,3),(-5,4)],(219,181,157),False)
 # Angular bangs leave the eyes, nose, cheeks and jaw exposed.
 P(h,[(-9,4),(-10,-6),(-13,-10),(-7,-10),(-9,-14),(-3,-12),(-1,-16),(2,-13),(6,-14),(8,-10),(11,-7),(10,-1),(7,-3),(6,-7),(4,-2),(3,-6),(0,-1),(-1,-5),(-4,1),(-5,4),(-7,7)],HAIR)
 P(h,[(-8,-10),(-3,-12),(-6,-6),(-7,-1),(-8,-4)],HAIR_H,False)
 P(h,[(-1,-13),(2,-12),(0,-6),(-3,-2)],HAIR_H,False)
 P(h,[(4,-12),(7,-10),(8,-5),(6,-8)],HAIR_H,False)
 # Matched, compact eyes: a shared baseline, equal height, no detached pixels.
 for ex in (-2,4):
  line(off(h,ex,0),off(h,ex+3,0),OUT)
  P(h,[(ex,1),(ex+3,1),(ex+3,2),(ex,2)],(239,242,247),False)
  line(off(h,ex+2,1),off(h,ex+2,2),(65,131,208))
 line(off(h,3,6),off(h,6,5),(123,85,78))
 # sword
 hand=J['hf']; ang=math.radians(pose.get('sword_angle',-50)); vx,vy=math.cos(ang),math.sin(ang); nx,ny=-vy,vx
 root=off(hand,vx*3,vy*3); tip=off(root,vx*41,vy*41); bend=off(root,vx*31-nx*1.4,vy*31-ny*1.4)
 line(off(hand,-vx*8,-vy*8),root,(82,56,66),4)
 for j in range(3):
  pp=off(hand,-vx*(2+j*2),-vy*(2+j*2)); line(off(pp,nx*1.5,ny*1.5),off(pp,-nx*1.5,-ny*1.5),(188,162,136))
 poly([off(root,nx*5,ny*5),off(root,-nx*5,-ny*5),off(root,-nx*5+vx*2,-ny*5+vy*2),off(root,nx*5+vx*2,ny*5+vy*2)],(214,102,158))
 poly([off(root,nx*1.8,ny*1.8),off(root,-nx*1.8,-ny*1.8),bend,tip,off(bend,nx*2.3,ny*2.3)],(30,56,88)); line(off(root,nx*1.7,ny*1.7),off(bend,nx*2.3,ny*2.3),(88,196,255)); line(off(bend,nx*2.3,ny*2.3),tip,(236,248,255))
 return surf

def arc(layer,x,y,d,rx,ry,start,length,phase,power,width=12):
 N=48; pts=[]; outer=[]; inner=[]; light=[]
 for i in range(N+1):
  q=i/N; a=start+q*length; w=width*(.12+.88*math.sin(math.pi*q)**.65)*power
  wiggle=math.sin(q*34-phase*20)*w*.14
  c=(x+d*(rx+wiggle)*math.cos(a), y+(ry+wiggle)*math.sin(a)); pts.append(c)
  outer.append((c[0]+d*w*math.cos(a),c[1]+w*math.sin(a)))
  inner.append((c[0]-d*w*.7*math.cos(a),c[1]-w*.7*math.sin(a)))
  light.append((c[0]+d*w*.4*math.cos(a),c[1]+w*.4*math.sin(a)))
 def p(seq): return [(round(a),round(b)) for a,b in seq]
 alpha=int(235*power)
 pygame.draw.polygon(layer,WATER+(alpha,),p(outer+inner[::-1])); pygame.draw.polygon(layer,WATER2+(alpha,),p(light+inner[::-1]))
 pygame.draw.lines(layer,WATER3+(alpha,),False,p(pts),max(1,round(width*.38*power))); pygame.draw.lines(layer,WHITE+(alpha,),False,p(light),max(1,round(width*.12*power)))
 rng=random.Random(741+int(phase*180))
 for j in range(22):
  a=start+length*rng.random(); r=rng.uniform(4,width*1.9); px=x+d*(rx+r)*math.cos(a); py=y+(ry+r)*math.sin(a); sz=rng.uniform(1,4)*power
  pygame.draw.circle(layer,WHITE+(alpha,), (round(px),round(py)), max(1,round(sz)))

def effects(s,x,y,d,style,phase,power):
 if power<=.01:return
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA); ang=phase*math.tau*2; style=str(style).replace('tomi_','')
 if style=='charge':
  for j in range(7): arc(l,x,y-40,d,17+j*3,32+j*3,-2.7+ang+j*.7,2.2,phase+j*.1,power*.6,3)
 elif style in ('stream','water'):
  colors=(WATER,WATER2,WATER3,WHITE); extent=124
  for j,c in enumerate(colors):
   pts=[]; rev=[]
   for i in range(41):
    q=i/40; xx=x+d*(-36+extent*q); yy=y-42+4*math.sin(q*7-phase*16)
    width=(18-j*4)*(.15+.85*math.sin(math.pi*q)**.7)*power
    pts.append((round(xx),round(yy-width))); rev.append((round(xx),round(yy+width)))
   pygame.draw.polygon(l,c+(round(220*power),),pts+rev[::-1])
  for j in range(2): arc(l,x+34*d,y-45,d,38+j*8,23+j*8,-.9+j*2.1+ang*.2,2.7,phase+j*.1,power,7)
 elif style=='cut':
  arc(l,x+12*d,y-43,d,40,31,-1.6+ang*.15,2.2,phase,power*.66,3)
 elif style=='cross':
  arc(l,x+23*d,y-46,d,52,35,-2.0,2.5,phase,power,8); arc(l,x+23*d,y-42,d,48,34,-.25,-2.5,phase+.12,power*.85,7)
 elif style in ('wheel','spiral'):
  for j in range(3): arc(l,x+12*d,y-45,d,44+j*9,43+j*7,ang+j*2.1,5.15,phase+j*.1,power,10-j*2)
 elif style in ('falls','rise'):
  for j in range(3): arc(l,x+42*d,y-55-j*31,d,26+j*6,55+j*18,-1.9+math.sin(ang+j)*.35,3.1,phase+j*.1,power,15-j*3)
 elif style in ('torrent','calm'):
  pts=[]; upper=[]; lower=[]; inner=[]; core=[]
  amp = 10 if style=='calm' else 22
  for i in range(65):
   q=i/64; xx=x+d*(5+135*q); yy=y-46-amp*math.sin(q*9-ang*.65)*(0.55+q*.45)
   ww=(3+16*q)*power*(0.66 if style=='calm' else 1.0)
   pts.append((round(xx),round(yy))); upper.append((round(xx),round(yy-ww))); lower.append((round(xx),round(yy+ww)))
   inner.append((round(xx),round(yy-ww*.52))); core.append((round(xx),round(yy+ww*.27)))
  alpha=int(245*power)
  pygame.draw.polygon(l,WATER+(alpha,),upper+lower[::-1]); pygame.draw.polygon(l,WATER2+(alpha,),inner+lower[::-1]); pygame.draw.lines(l,WATER3+(alpha,),False,core,6); pygame.draw.lines(l,WHITE+(alpha,),False,pts,2)
  rng=random.Random(int(phase*90)+83)
  for j in range(48):
   i=rng.randrange(len(pts)); px,py=pts[i]; py+=rng.randrange(-29,30); sz=rng.randrange(1,4)
   pygame.draw.line(l,WATER3+(alpha,), (px,py),(px-d*(sz+3),py-sz),max(1,sz//2))
 else:
  arc(l,x+10*d,y-43,d,48,38,-1.8+math.sin(ang)*.7,2.9,phase,power,10)
 s.blit(l,(0,0))

def blade_trail(s,f,m,u,x,y):
 from characters.tomioka import animation
 from sprites import skeleton, full, _extent
 if not .29<u<.86:return
 current=animation(m.slot,u,m)
 if current['tomi_style']=='charge':return
 strength=current['tomi_power']
 if strength<.05:return
 b=f.data.rig.get('scale',1.0); d=f.facing; layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 def endpoints(t):
  pose=full(animation(m.slot,t,m)); J=skeleton(pose); offy=-_extent(J)*b if pose['ground'] else -36
  hand=J['hf']; ang=math.radians(pose.get('sword_angle',-50)); vx,vy=math.cos(ang),math.sin(ang)
  def T(q): return (round(x+q[0]*b*d), round(y+offy+q[1]*b))
  return T(off(hand,vx*9,vy*9)), T(off(hand,vx*44,vy*44))
 step=.025 if m.active<20 else min(.013,.7/max(1,m.active)); samples=[endpoints(max(.29,u-step*i)) for i in range(10,-1,-1)]
 for j in range(len(samples)-1):
  a,b0=samples[j]; c,d0=samples[j+1]; fade=(j+1)/len(samples)*strength
  if math.dist(b0,d0)>75: continue
  pygame.draw.polygon(layer,WATER+(round(140*fade),),[a,b0,d0,c]); pygame.draw.polygon(layer,WATER2+(round(200*fade),),[lerp(a,b0,.65),b0,d0,lerp(c,d0,.65)])
  pygame.draw.line(layer,WHITE+(round(225*fade),),b0,d0,max(1,round(2*fade)))
 s.blit(layer,(0,0))

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
 t=max(0.,min(1.,age/max(.01,life))); fade=1-t
 if fade<=0:return
 radius=(39 if heavy else 23)*(.70+.55*min(1,t*5)); layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 colors=((36,120,226),(80,190,255),(185,238,255),(255,255,255)); angle=seed*.81+direction*.18; rng=random.Random(int(seed)+42); a=[]; rays=[rng.uniform(.74,1.32) for _ in range(9)]
 for j in range(18):
  a0=angle+j*math.pi/9; r=radius*(rays[j//2] if j%2==0 else .25); a.append((math.cos(a0)*r,math.sin(a0)*r))
 def star(scale,c,alpha): pygame.draw.polygon(layer,c+(round(alpha*fade),),[(round(x+px*scale),round(y+py*scale)) for px,py in a])
 if t<.78: star(1.18,colors[0],180); star(1,colors[1],245); star(.65,colors[2],255); star(.38,colors[3],255)
 for j in range(2 if heavy else 1):
  r=radius*(.58+t*1.15+j*.21); pts=[(round(x+math.cos(angle+i*.13)*r),round(y+math.sin(angle+i*.13)*r*.7)) for i in range(28)]
  pygame.draw.lines(layer,WATER3+(round(160*fade),),False,pts,max(1,round(3*fade)))
 for j in range(11 if heavy else 6):
  a0=angle+j*2.4; r=radius*(.8+t*rng.uniform(.8,1.8)); px=x+math.cos(a0)*r; py=y+math.sin(a0)*r; q=8+10*fade
  col=colors[2] if j%3 else colors[1]
  pygame.draw.line(layer,col+(round(235*fade),),(round(px),round(py)),(round(px-math.cos(a0)*q),round(py-math.sin(a0)*q)),max(1,round(2.4*fade)))
 s.blit(layer,(0,0))

def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='tomioka': return False
 from settings import GROUND_Y
 from characters.tomioka import animation, spec
 from player import phase_u
 x=f.x-cam; y=GROUND_Y-f.alt; m=f.move if f.state=='attack' else None
 if m and spec(m.slot):
  u=phase_u(m,max(0,f.move_f)); p=animation(m.slot,u,m); style=p['tomi_style']; power=p['tomi_power']; phase=p['tomi_phase']
  effects(s,x,y,f.facing,style,phase,power); blade_trail(s,f,m,u,x,y)
 s.blit(frame,(round(x-frame.get_width()/2),round(y-gy))); return True

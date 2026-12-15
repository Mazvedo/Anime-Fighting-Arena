"""Nezuko's independent pixel sprite, rose flame and arcade hit effects."""
import math,random
import pygame
OUT=(28,20,29);SKIN=(244,218,199);SH=(211,167,155);LIT=(255,237,220)
HAIR=(38,29,36);HL=(72,48,54);TIP=(171,77,46);COAT=(53,39,46);COAT_H=(79,58,62)
PINK=(228,148,173);PINK_D=(172,93,125);PINK_H=(250,182,196)
RED=(191,13,66);HOT=(255,42,119);LIGHT=(255,141,200);WHITE=(255,242,250)

def off(p,x,y):return (p[0]+x,p[1]+y)
def lerp(a,b,t):return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 b=rig.get('scale',1.);dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
 def T(p):return (round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale))
 def poly(pts,c,edge=True):
  pts=[T(p) for p in pts];pygame.draw.polygon(s,c,pts)
  if edge:pygame.draw.lines(s,OUT,True,pts,max(1,round(scale)))
 def P(p,pts,c,edge=True):poly([off(p,*v) for v in pts],c,edge)
 def line(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*scale)))
 def quad(a,z,w1,w2):
  x,y=z[0]-a[0],z[1]-a[1];l=max(.1,math.hypot(x,y));nx,ny=-y/l,x/l
  return [off(a,nx*w1,ny*w1),off(a,-nx*w1,-ny*w1),off(z,-nx*w2,-ny*w2),off(z,nx*w2,ny*w2)]
 def limb(a,z,w1,w2,c,hi):
  q=quad(a,z,w1,w2);poly(q,c);poly([q[0],a,z,q[3]],hi,False);return q
 def pattern(q,n=3):
  a,b,c,d=q
  for j in range(n):
   r=j/n; r2=(j+1)/n; left=lerp(a,d,r);right=lerp(b,c,r);left2=lerp(a,d,r2);right2=lerp(b,c,r2);mid=lerp(lerp(left,right,.5),lerp(left2,right2,.5),.5)
   for t in (left,right,left2,right2):line(t,mid,PINK_D)
   if j<n-1:line(left2,right2,PINK_D)
 hip,sh,h=J['hip'],J['sh'],J['head'];p=pose.get('nez_power',0);phase=pose.get('nez_phase',0);flow=max(-6,pose.get('lean',0)*.38)+p*math.sin(phase*2)*4
 # Long hair and coat, with separate trailing ribbons and auburn ends.
 P(h,[(-10,-9),(-15,-2),(-14,11),(-18-flow,26),(-11-flow,39),(-15-flow,53),(-7-flow,49),(-5,30),(6,16),(9,-7)],HAIR)
 P(h,[(-14-flow,33),(-11-flow,39),(-15-flow,53),(-8-flow,48),(-5-flow,39)],TIP)
 line(off(h,-10,5),off(h,-10-flow,37),HL,2)
 back=[off(sh,-8,-1),off(sh,8,-1),off(hip,15,29),off(hip,5,24),off(hip,-3-flow,31),off(hip,-18-flow,29)]
 poly(back,COAT);poly([back[0],off(hip,-10-flow,25),back[-1]],COAT_H,False)
 # Wrapped lower legs, sandals and kimono follow the actual leg rig.
 for k in ('b','f'):
  hj,kn,an,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k]
  q=limb(hj,kn,6.0,6.6,PINK if k=='f' else PINK_D,PINK_H if k=='f' else PINK);pattern(q,2)
  mid=lerp(kn,an,.45);q=limb(kn,mid,6.2,5.0,PINK if k=='f' else PINK_D,PINK_H);pattern(q,1)
  limb(mid,an,4.1,3.8,COAT,(92,70,77))
  for i in range(1,4):
   a=lerp(mid,an,i/4);line(off(a,-3,-1),off(a,3,2),(218,207,201),1.5)
  q=quad(an,toe,3.8,3.2);poly(q,(231,211,201));line(off(an,0,2),off(toe,1,2),(67,45,48),2);line(off(an,0,-1),off(toe,-1,0),(179,96,110),1.5)
 # Kimono bodice, geometric hemp-leaf motifs and red-white obi.
 q=[off(sh,-7,-3),off(sh,7,-3),off(hip,7,4),off(hip,-7,4)];poly(q,PINK);pattern(q,3)
 line(off(sh,-5,-4),off(sh,4,7),(255,229,226),2);line(off(sh,5,-4),off(sh,-1,1),PINK_D,2)
 P(hip,[(-8,-6),(8,-6),(8,2),(-8,2)],(150,59,84))
 for i in range(4):
  P(hip,[(-7+i*4,-5),(-5+i*4,-5),(-5+i*4,-1),(-7+i*4,-1)],(251,230,222) if i%2==0 else (172,62,81),False)
 line(off(hip,-7,-2),off(hip,7,-2),(235,180,83),1.5);line(off(hip,-7,-7),off(hip,7,-7),(113,152,78),1.5)
 # Coat fronts and independently articulated sleeves.
 for sign in (-1,1):
  poly([off(sh,sign*5,-3),off(sh,sign*10,-2),off(hip,sign*9,6),off(hip,sign*6,7)],COAT)
 for k in ('b','f'):
  root=off(sh,3 if k=='f' else -4,0);e,hand=J['e'+k],J['h'+k];q=lerp(e,hand,.76)
  limb(root,e,4.7,5.8,COAT,COAT_H);limb(e,q,5.8,7.1,COAT,COAT_H)
  limb(q,hand,2.8,2.8,SKIN,LIT);P(hand,[(-2,-3),(2,-3),(4,-1),(4,2),(1,3),(-2,2)],SKIN)
 # Face framed by black hair, pink eyes, bamboo muzzle and pink ribbon.
 P(h,[(-11,2),(-12,-6),(-8,-13),(-2,-16),(5,-15),(10,-11),(13,-4),(11,8),(7,13),(-8,12)],HAIR)
 P(h,[(-7,-7),(-1,-11),(6,-9),(9,-4),(9,4),(5,10),(-1,10),(-6,5)],SKIN)
 P(h,[(0,-7),(7,-6),(8,3),(5,7),(1,7)],LIT,False)
 P(h,[(-11,-5),(-8,-13),(-2,-15),(5,-13),(1,-10),(-4,-7),(-6,4),(-8,10),(-11,8)],HAIR)
 P(h,[(0,-12),(6,-13),(11,-8),(12,5),(9,11),(8,-4),(4,-9)],HAIR)
 line(off(h,-8,-9),off(h,-5,-12),HL,2)
 for x in (-3,4):
  P(h,[(x-2,-3),(x+2,-4),(x+3,-1),(x+1,2),(x-2,1)],(255,242,237),False)
  line(off(h,x,-2),off(h,x,1),(190,79,144),2);line(off(h,x,-2),off(h,x,-2),WHITE);line(off(h,x-2,-4),off(h,x+2,-4),OUT)
 P(h,[(-7,3),(8,3),(9,7),(-7,7)],(96,143,76));line(off(h,-6,4),off(h,8,4),(173,210,120),1.3);line(off(h,-3,3),off(h,-3,7),(63,112,65));line(off(h,6,3),off(h,6,7),(63,112,65))
 P(h,[(-11,-11),(-15,-15),(-15,-8),(-10,-10),(-7,-15),(-6,-10)],(244,167,192))
 # Front locks follow body motion and taper to orange tips.
 for sign in (-1,1):
  pts=[off(h,sign*9,2),off(h,sign*10,13),off(h,sign*8-flow*.5,21),off(h,sign*11-flow*.8,33),off(h,sign*6-flow*.8,28),off(h,sign*5,13)]
  poly(pts,HAIR);poly([pts[2],pts[3],pts[4]],TIP,False)
 return s

# Render only stylized, luminous supernatural effects; no injury graphics.
def flame(layer,x,y,rx,ry,power,phase):
 if power<=.01:return
 for j in range(3):
  pts=[];n=36
  for i in range(n+1):
   q=i/n;a=math.pi*q;w=1+.13*math.sin(q*34-phase*8+j)+.09*math.cos(q*63+phase*5);r=(1-j*.18)
   pts.append((round(x+math.cos(a)*rx*r*w*power),round(y-math.sin(a)*ry*r*w*power)))
  pts.extend([(round(x-rx*(1-j*.18)*power),round(y+3)),(round(x+rx*(1-j*.18)*power),round(y+3))])
  pygame.draw.polygon(layer,(RED,HOT,LIGHT)[j]+(round((140+j*38)*power),),pts)
 for i in range(8):
  q=(i+1)/9;xx=x+(q-.5)*rx*1.65*power;hh=ry*(.45+.45*math.sin(phase*4+i*2)**2)*power
  pts=[(round(xx-rx*.11*power),round(y)),(round(xx-rx*.06*power),round(y-hh*.48)),(round(xx+math.sin(phase*6+i)*rx*.10),round(y-hh)),(round(xx+rx*.10*power),round(y-hh*.30)),(round(xx+rx*.12*power),round(y))]
  pygame.draw.polygon(layer,(WHITE if i%3==0 else LIGHT)+(round(220*power),),pts)

def spiral(l,x,y,r,power,phase):
 for k in range(3):
  pts=[]
  for i in range(36):
   q=i/35;a=phase*3+k*math.tau/3+q*4.5;rr=r*(.12+.88*q)*power;pts.append((round(x+math.cos(a)*rr),round(y+math.sin(a)*rr)))
  pygame.draw.lines(l,RED+(round(190*power),),False,pts,7);pygame.draw.lines(l,HOT+(round(245*power),),False,pts,4);pygame.draw.lines(l,WHITE+(round(230*power),),False,pts,1)

def star(l,x,y,r,fade,seed):
 rng=random.Random(seed);pts=[]
 for j in range(24):
  a=j*math.tau/24;rr=r*(rng.uniform(.8,1.2) if j%2==0 else .22);pts.append((math.cos(a)*rr,math.sin(a)*rr))
 for k,c in ((1,(255,79,16)),(.76,(255,181,38)),(.45,(255,244,199)),(.22,(255,255,255))):pygame.draw.polygon(l,c+(round(250*fade),),[(round(x+a*k),round(y+b*k)) for a,b in pts])

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
 q=max(0,min(1,age/max(.01,life)));f=1-q;l=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=(37 if heavy else 24)*(.8+.5*q)
 if q<.78:star(l,x,y,r,f,int(seed))
 rng=random.Random(int(seed)+17)
 for i in range(11 if heavy else 6):
  a=rng.random()*math.tau;rr=r*(.8+q*1.5);p=(round(x+math.cos(a)*rr),round(y+math.sin(a)*rr));end=(round(x+math.cos(a)*(rr+10*f)),round(y+math.sin(a)*(rr+10*f)));pygame.draw.line(l,(255,174,74,round(230*f)),p,end,max(1,round(2*f)))
 s.blit(l,(0,0))

def projectile(s,p,cam,t):
 if not p.data.name.startswith('nezuko:'):return False
 style=p.data.name.split(':')[1];x=p.x-cam;y=p.y;w,h=p.data.size;phase=t*10;power=.75+.25*math.sin(phase)**2;l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if style=='pillar':flame(l,x,y+h*.48,w*.54,h,power,phase)
 elif style=='flare':
  flame(l,x,y+h*.4,w*.56,h*.86,power,phase);spiral(l,x,y,w*.51,power,phase)
  for i in range(2):pygame.draw.circle(l,LIGHT+(90,), (round(x),round(y)),max(1,round(w*(.38+.08*i)*power)),2)
 else:flame(l,x,y+h*.4,w*.56,h*.8,power,phase)
 s.blit(l,(0,0));return True

def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='nezuko':return False
 from settings import GROUND_Y
 from characters.nezuko import animation,spec
 from player import phase_u
 x=f.x-cam;y=GROUND_Y-f.alt;m=f.move if f.state=='attack' else None
 if m and spec(m.slot):
  u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);style=p['nez_style'];power=p['nez_power'];phase=p['nez_phase'];l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
  if style=='charge':flame(l,x,y+2,32,92,power,phase)
  elif style in ('burst','pillar','flare') and u<.42:spiral(l,x+f.facing*24,y-46,25,power,phase)
  elif style=='cinema' and u<1/3:spiral(l,x,y-42,42,power,phase)
  elif style in ('rush','cinema') and 1/3<=u<2/3:
   for j in range(8):
    yy=y-10-j*5;xx=x-f.facing*(12+j*3);pygame.draw.line(l,(255,235,244,round(140*power)),(round(xx),round(yy)),(round(xx-f.facing*(12+7*j)*power),round(yy)),1+j%2)
  elif style=='kick' and 1/3<=u<2/3:
   # A compact crescent accent, not an elemental sword trail.
   pts=[(round(x+f.facing*(18+35*math.cos(-1.4+i*.12))),round(y-38+28*math.sin(-1.4+i*.12))) for i in range(19)]
   pygame.draw.lines(l,(255,238,244,round(120*power)),False,pts,2)
  s.blit(l,(0,0))
 s.blit(frame,(round(x-frame.get_width()/2),round(y-gy)));return True

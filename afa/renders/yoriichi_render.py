"""Yoriichi: original articulated pixel sprite and solar effects for the arcade engine."""
import math
import pygame
from renders.tokito_render import off,mix,unit,pts,rgba
OUT=(27,17,25); DARK=(29,22,30); UNI=(48,32,41); UH=(77,50,57)
SK=(237,190,155); SS=(174,117,100); SH=(255,219,181)
RED=(115,34,58); RHI=(157,51,72); RSH=(72,22,42)
WHITE=(241,235,221); GOLD=(221,175,68); FIRE=(255,87,20); HOT=(255,192,43); CORE=(255,247,207)

def blade(p,J):
 h=off(J['hf'],3,1);a=math.radians(p.get('sword_angle',-27));v=(math.cos(a),math.sin(a));return off(h,v[0]*5,v[1]*5),off(h,v[0]*45,v[1]*45)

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
  q=quad(a,z,w1,w2);poly(q,c);poly([q[0],mix(q[0],q[1],.35),mix(q[3],q[2],.35),q[3]],hi,False)
 h,sh,hip=J['head'],J['sh'],J['hip'];power=pose.get('sun_power',0.);phase=pose.get('sun_phase',0.);flow=max(0,pose['lean'])*.35+power*6*math.sin(phase*1.4)
 # Burgundy ponytail: rear silhouette, separated long locks and red highlights.
 P(h,[(-9,-10),(-3,-16),(6,-15),(10,-10),(7,-6),(-4,-3),(-9,3),(-14-flow*.25,12),(-24-flow*.65,18),(-18-flow*.65,11),(-29-flow,10),(-23-flow,3),(-29-flow,-2),(-19-flow,-3),(-15,-12)],(39,19,30))
 for q in [[(-12,-8),(-19-flow,-1),(-25-flow,3),(-15,0)],[(-10,0),(-14-flow*.4,10),(-22-flow*.7,15),(-13,7)],[(-6,-13),(0,-14),(5,-9),(-5,-10)]]:P(h,q,(89,29,48),False)
 # Long haori under hakama, with angular folds and moving hem.
 poly([off(sh,-11,-5),off(sh,10,-3),off(hip,15,26),off(hip,5,29),off(hip,-8,25),off(hip,-24-flow,30),off(sh,-15-flow*.3,5)],RSH)
 for k,sgn in [('b',-1),('f',1)]:
  hj,kn,an=J['hj'+k],J['k'+k],J['a'+k];hj=off(hj,sgn*1,0);kn=off(kn,sgn*1,0);an=off(an,sgn*1,0);cuff=mix(kn,an,.86)
  limb(hj,kn,7.7,10.5,DARK if k=='b' else UNI,UNI if k=='b' else UH);limb(kn,cuff,10.5,9,UNI,UH)
  q=quad(hj,cuff,7.6,9);poly([q[0],mix(q[0],q[1],.4),mix(q[3],q[2],.3),q[3]],DARK,False)
  limb(cuff,an,4.4,3.6,(188,186,188),WHITE)
  P(an,[(-4,-2),(3,-2),(8,1),(8,4),(-5,4)],WHITE);line(off(an,-4,4),off(an,7,4),(136,91,63));line(off(an,-2,0),off(an,3,2),(114,32,54),2);line(off(an,5,-1),off(an,3,2),(114,32,54),2)
 # Draping outer coat remains separate from the dark hakama.
 for a,z,c,e in [(off(sh,-12,-2),off(sh,-5,0),off(hip,-10-flow*.4,28),off(hip,-24-flow,29)),(off(sh,6,-2),off(sh,12,2),off(hip,17-flow*.15,27),off(hip,9,25))]:
  poly([a,z,c,e],RED);poly([a,mix(a,z,.37),mix(e,c,.4),e],RHI,False);line(mix(a,z,.77),mix(e,c,.8),RSH,2)
 def arm(k):
  sx=4 if k=='f' else -5;root=off(sh,sx,0);el=off(J['e'+k],sx,1);hand=off(J['h'+k],sx-1 if k=='f' else sx,1);cuff=mix(root,el,.83)
  limb(root,cuff,5.5,8.1,RED if k=='f' else RSH,RHI if k=='f' else RED);limb(cuff,el,8.1,5.1,RSH,RED);limb(el,hand,3.4,2.8,SK,SH)
  line(off(el,-3,0),off(el,3,0),WHITE,2);P(hand,[(-3,-3),(2,-3),(3,-1),(2,3),(-2,3)],SK);line(off(hand,0,-2),off(hand,2,-1),SH)
 arm('b')
 poly([off(sh,-9,-4),off(sh,9,-4),off(hip,8,0),off(hip,-9,0)],(207,160,118))
 # Layered cream kimono and black crossed collar.
 P(sh,[(-8,-4),(-2,-6),(7,4),(4,11),(-8,2)],(246,213,172),False)
 P(sh,[(-4,-7),(0,-7),(6,3),(9,-4),(11,-1),(3,11),(-1,7)],DARK)
 line(off(sh,-3,-6),off(sh,4,4),WHITE,2);line(off(sh,8,-4),off(sh,4,4),WHITE,2)
 P(sh,[(-10,-4),(-6,-4),(-7,9),(-10,14)],RED);P(sh,[(8,-4),(12,-2),(11,14),(8,12)],RED)
 P(hip,[(-9,-3),(9,-3),(9,1),(-9,2)],WHITE);P(hip,[(0,-2),(4,-1),(6,6),(1,3),(-4,7),(-3,1)],WHITE);line(off(hip,-8,0),off(hip,8,0),(173,166,166))
 # Black scabbard at rear hip, visible behind the sword hand.
 line(off(hip,-4,-1),off(hip,-21-flow*.15,21),OUT,5);line(off(hip,-4,-1),off(hip,-21-flow*.15,21),(60,45,49),3);line(off(hip,-20-flow*.15,20),off(hip,-21-flow*.15,21),GOLD,3)
 arm('f')
 # Three-quarter head: far eye narrower, tapered jaw, quiet expression.
 P(h,[(-9,-9),(-5,-13),(3,-14),(9,-9),(10,-3),(8,4),(4,9),(-1,9),(-6,5),(-9,0)],SK)
 P(h,[(-9,-8),(-5,-9),(-5,2),(-1,8),(-6,5),(-9,0)],SS,False)
 P(h,[(1,-9),(7,-7),(9,-2),(7,4),(4,7),(1,5)],SH,False)
 # Eyes and upper eyelids.
 # Thin upper eyelids, red-brown irises and unequal widths.
 P(h,[(-5,-3),(-1,-3),(2,-1),(1,1),(-4,0)],OUT,False);P(h,[(4,-3),(7,-4),(9,-3),(8,0),(4,0)],OUT,False)
 P(h,[(-4,-2),(-1,-2),(1,-1),(-3,0)],WHITE,False);P(h,[(5,-2),(8,-3),(8,-1),(5,-1)],WHITE,False)
 line(off(h,-1,-2),off(h,-1,0),(128,36,53),2);line(off(h,7,-2),off(h,7,-1),(128,36,53));line(off(h,-1,-1),off(h,-1,-1),(220,92,94));line(off(h,7,-1),off(h,7,-1),(220,92,94))
 line(off(h,-4,-5),off(h,1,-4),(63,24,38));line(off(h,4,-5),off(h,8,-5),(63,24,38))
 line(off(h,4,1),off(h,5,3),SS);line(off(h,3,5),off(h,6,5),(115,61,61))
 # Flame-shaped forehead birthmark, on the visible side.
 P(h,[(1,-12),(4,-12),(3,-9),(6,-10),(7,-7),(5,-5),(4,-7),(2,-6),(3,-9),(1,-8)],(132,29,48),False)
 # Wavy black/burgundy fringe, no overlap of the eyes.
 P(h,[(-10,-9),(-9,-14),(-4,-17),(3,-17),(9,-14),(12,-9),(9,-6),(7,-11),(4,-13),(1,-10),(-1,-12),(-4,-8),(-5,-5),(-7,-8),(-8,-1),(-11,1)],(41,19,32))
 for q in [[(-9,-11),(-5,-15),(-1,-15),(-6,-12)],[(-1,-16),(4,-15),(7,-12),(3,-13)],[(7,-12),(10,-10),(9,-7)]]:P(h,q,(100,35,54),False)
 # Hanafuda earrings: white hanging rectangular panels and red sun.
 for x,y in [(-7,2),(8,2)]:
  line(off(h,x,y),off(h,x,y+3),GOLD);P(h,[(x-1,y+3),(x+2,y+3),(x+2,y+10),(x-1,y+10)],WHITE);line(off(h,x,y+5),off(h,x+1,y+5),(172,46,51));line(off(h,x,y+8),off(h,x+1,y+8),(87,94,102))
 a,z=blade(pose,J);ux,uy=unit(a,z);nx,ny=-uy,ux;hand=off(J['hf'],3,1)
 line(off(hand,-ux*9,-uy*9),a,(112,80,37),4)
 for j in range(3):
  q=off(hand,-ux*(j*3+1),-uy*(j*3+1));line(off(q,nx,ny),off(q,-nx,-ny),WHITE)
 line(off(a,nx*4,ny*4),off(a,-nx*4,-ny*4),GOLD,3)
 line(a,z,OUT,4);line(a,z,(143,30,42),2);line(off(a,nx,ny),off(z,nx,ny),(255,149,89));line(off(z,-ux*3,-uy*3),z,WHITE)
 return s

def arc(l,x,y,d,rx,ry,a,span,k,width=9):
 if k<=.01:return
 for thick,col,alpha in [(width*1.8,(153,21,10),95),(width,FIRE,230),(width*.60,HOT,245),(width*.25,CORE,255)]:
  outer=[];inner=[]
  for i in range(51):
   t=i/50;q=a+span*t;th=thick*math.sin(math.pi*t)**.65*(.8+.2*math.sin(t*49));px=x+d*rx*math.cos(q);py=y+ry*math.sin(q);outer.append((px+d*th*math.cos(q),py+th*math.sin(q)));inner.append((px-d*th*.55*math.cos(q),py-th*.55*math.sin(q)))
  pygame.draw.polygon(l,rgba(col,alpha*k),pts(outer+inner[::-1]))

def flame(l,x,y,height,width,k,phase):
 if k<=.01:return
 for j,(col,a) in enumerate([((152,21,12),110),(FIRE,225),(HOT,240),(CORE,235)]):
  w=width*(1-j*.19);h=height*(1-j*.18);wob=math.sin(phase*1.7+j)*w*.27
  p=[(x-w,y),(x-w*.77,y-h*.35),(x-w*.9,y-h*.64),(x+wob-w*.18,y-h*.52),(x+wob,y-h),(x+w*.46,y-h*.64),(x+w*.32,y-h*.39),(x+w*.9,y-h*.48),(x+w,y-h*.13),(x+w*.7,y)]
  pygame.draw.polygon(l,rgba(col,a*k),pts(p))

def ray(l,x,y,d,k,length=160):
 for w,col,alpha in [(15,(175,24,10),100),(8,FIRE,230),(3,CORE,250)]:
  pygame.draw.line(l,rgba(col,alpha*k),(round(x),round(y)),(round(x+d*length),round(y)),w)

def dragon(l,x,y,d,phase,k):
 # A solar flame silhouette, moving along a serpentine path.
 for i in range(32):
  t=i/31;px=x+d*t*210;py=y-35*math.sin(t*math.tau*1.25+phase*.35);flame(l,px,py+10,30+12*math.sin(t*12),11,k*(.3+.7*t),phase+i*.4)
 hx=x+d*210;hy=y-35*math.sin(math.tau*1.25+phase*.35)
 pygame.draw.polygon(l,rgba(HOT,245*k),pts([(hx-d*18,hy-15),(hx+d*2,hy-24),(hx+d*8,hy-10),(hx+d*24,hy-3),(hx+d*21,hy+6),(hx+d*6,hy+3),(hx-d*10,hy+14)]));pygame.draw.line(l,rgba(CORE,255*k),(round(hx+d*2),round(hy-7)),(round(hx+d*11),round(hy-4)),3)

def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='yoriichi':return False
 from settings import GROUND_Y
 from characters.yoriichi import animation,spec
 from player import phase_u
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;m=f.move if f.state=='attack' else None;pos=(round(x-frame.get_width()/2),round(y-gy));w,h=s.get_size()
 if not m or not spec(m.slot):s.blit(frame,pos);return True
 u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);k=p['sun_power'];phase=p['sun_phase'];style=p['sun_style'];l=pygame.Surface((w,h),pygame.SRCALPHA)
 if style=='final':
  fade=max(0,min(1,u*7,(1-u)*7));l.fill((14,3,5,round(200*fade)))
  for i in range(17):
   yy=(i*31+int(phase*3))%h;pygame.draw.line(l,rgba(FIRE,75*fade),(0,yy),(w,yy),1+i%3)
  s.blit(l,(0,0));l=pygame.Surface((w,h),pygame.SRCALPHA)
  if u<1/3: # Original pixel-art cinematic, not a video screenshot.
   glow=min(1,u*12);pygame.draw.circle(l,rgba((115,20,15),120*glow),(round(x),round(y-57)),62);arc(l,x,y-55,d,65,65,-math.pi,math.tau,glow,4);s.blit(l,(0,0));l=pygame.Surface((w,h),pygame.SRCALPHA)
 if style in ('dash','final') and k>.05:
  for i in (3,2,1):g=frame.copy();g.set_alpha(round(k*(100-i*23)));s.blit(g,(pos[0]-d*i*18,pos[1]))
 s.blit(frame,pos)
 if k<=.02:return True
 mode=style
 if style=='final':mode=('cut','ring','pillar','ray','dash','dragon','rise','flare','ring','pillar','dragon','ray','flare')[min(12,int(phase*13/max(1,spec(m.slot)[2])))]
 if mode in ('cut','rise','dash','dance'):
  for i in range(2 if mode=='dance' else 1):arc(l,x+d*24,y-51,d,66+i*12,58 if mode=='rise' else 34,-2.5+phase*.55+i*1.7,3.45,k,8 if mode=='cut' else 12)
 if mode in ('ring','flare'):
  for i in range(3 if mode=='flare' else 2):arc(l,x+d*(24+i*15),y-48,d,55+i*15,35+i*13,phase*.52+i*1.2,5.5,k*(1-i*.12),11+i*2)
 if mode in ('pillar','flare'):
  for i in range(5):flame(l,x+d*(30+i*21),y-4,65+35*math.sin(i*1.2+phase*.2)**2,18,k*(.75+.05*i),phase+i)
 if mode=='ray':ray(l,x+d*20,y-55,d,k,170)
 if mode=='dragon':dragon(l,x+d*18,y-58,d,phase,k)
 if style=='final' and phase>spec(m.slot)[2]*.88:
  for i in range(4):flame(l,x+d*(25+i*30),y,120+i*7,25,k,phase+i)
  arc(l,x+d*48,y-68,d,112,80,phase*.07,5.7,k,16)
 # Flickering embers and speed streaks; fade according to move phase.
 for i in range(18 if style!='final' else 30):
  a=i*2.399+phase*.19;r=13+i*3;px=x+d*45+math.cos(a)*r;py=y-48+math.sin(a)*r;pygame.draw.line(l,rgba(HOT if i%3 else CORE,215*k),(round(px),round(py)),(round(px+math.cos(a)*8),round(py-7-math.sin(a)*4)),1+i%2)
 s.blit(l,(0,0));return True

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
 k=max(0,1-age/max(.01,life));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=(38 if heavy else 21)*(1.25-.25*k)
 for i in range(10 if heavy else 6):
  a=i*2.399+seed*.17;v=(math.cos(a),math.sin(a));pygame.draw.line(l,rgba(FIRE,210*k),(round(x+v[0]*r*.18),round(y+v[1]*r*.18)),(round(x+v[0]*r),round(y+v[1]*r)),3 if heavy else 2);pygame.draw.line(l,rgba(CORE,235*k),(round(x),round(y)),(round(x+v[0]*r*.7),round(y+v[1]*r*.7)),1)
 arc(l,x,y,direction,r,r*.75,age*7,5.2,k,5);pygame.draw.circle(l,rgba(CORE,235*k),(round(x),round(y)),max(1,round(5*k)));s.blit(l,(0,0))

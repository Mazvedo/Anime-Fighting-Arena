"""Sanemi: articulated three-quarter pixel art and original Wind Breathing arcade VFX."""
import math
import pygame
from renders.tokito_render import off,mix,unit,pts,rgba
OUT=(22,24,29); DARK=(20,30,32); UNI=(34,49,47); UH=(65,82,77)
SK=(232,184,151); SS=(178,126,105); SH=(255,217,184)
WHITE=(242,241,232); WS=(168,175,173); WH=(210,216,208)
GREEN=(69,239,133); CORE=(228,255,233); DEEP=(13,128,77)

def blade(p,J):
 h=off(J['hf'],3,1); a=math.radians(p.get('sword_angle',-48)); v=(math.cos(a),math.sin(a)); return off(h,v[0]*5,v[1]*5),off(h,v[0]*47,v[1]*47)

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
 h,sh,hip=J['head'],J['sh'],J['hip'];power=pose.get('wind_power',0.);phase=pose.get('wind_phase',0.);flow=max(0,pose['lean'])*.27+power*5*math.sin(phase*2)
 # Short white coat, with asymmetric trailing panels.
 cape=[off(sh,-11,-5),off(sh,10,-4),off(sh,15,4),off(hip,13-flow*.2,5),off(hip,3,4),off(hip,-5,5),off(hip,-17-flow,9),off(sh,-16-flow*.3,7)]
 poly(cape,WHITE);poly([cape[0],off(sh,-7,1),off(hip,-8-flow,5),cape[6],cape[7]],WS,False);poly([off(sh,-11,1),off(hip,-6-flow,4),off(hip,-13-flow,6)],WH,False)
 for k,sgn in [('b',-1),('f',1)]:
  hj,kn,an=J['hj'+k],J['k'+k],J['a'+k];hj=off(hj,sgn*2,0);kn=off(kn,sgn*2,0);an=off(an,sgn*2,0);cuff=mix(kn,an,.48)
  limb(hj,kn,6.8,9,DARK if k=='b' else UNI,UNI if k=='b' else UH);limb(kn,cuff,9,6.5,UNI,UH)
  q=quad(hj,kn,6.8,9);poly([q[0],mix(q[0],q[1],.50),mix(q[3],q[2],.31),q[3]],DARK,False)
  limb(cuff,an,4.6,3.5,WS,WHITE)
  for t in (.15,.35,.55,.75):
   a=mix(cuff,an,t);line(off(a,-3,1),off(a,3,-1),(126,139,140))
  P(an,[(-4,-2),(3,-2),(8,1),(8,4),(-5,4)],(45,63,59));line(off(an,-4,4),off(an,7,4),(153,165,157));line(off(an,-1,0),off(an,4,1),(91,117,100),2)
 def arm(k):
  sx=4 if k=='f' else -5;root=off(sh,sx,0);e=off(J['e'+k],sx,1);hand=off(J['h'+k],sx-1 if k=='f' else sx,1);cuff=mix(root,e,.83)
  limb(root,cuff,5.6,7,WHITE,WH);limb(cuff,e,7,5.1,WS,WHITE);limb(e,hand,4.4,3.1,SK,SH)
  P(hand,[(-3,-3),(2,-3),(4,-1),(3,3),(-2,3)],SK);line(off(hand,0,-2),off(hand,2,-1),SH)
 arm('b')
 poly([off(sh,-9,-4),off(sh,9,-4),off(hip,8,1),off(hip,-9,1)],UNI)
 # Open uniform neckline, compact chest shading, and stylized healed scar marks.
 poly([off(sh,-4,-4),off(sh,5,-4),off(sh,4,7),off(hip,4,-5),off(hip,-4,-5),off(sh,-5,6)],SK)
 poly([off(sh,-3,-3),off(sh,-1,7),off(hip,-2,-6),off(hip,-4,-5)],SS,False)
 for a,z in [((0,0),(3,4)),((-3,5),(3,1)),((-3,10),(2,13)),((3,9),(-2,14))]:line(off(sh,*a),off(sh,*z),SS)
 P(sh,[(-9,-5),(-4,-6),(-4,5),(-8,7)],WHITE);P(sh,[(5,-6),(10,-4),(8,8),(5,5)],WHITE)
 P(hip,[(-9,-3),(8,-3),(8,2),(-9,2)],WHITE);P(hip,[(0,-3),(5,-3),(5,2),(0,2)],WS);line(off(hip,1,-2),off(hip,4,-2),(255,255,255));line(off(hip,1,0),off(hip,4,0),OUT)
 arm('f')
 # Narrow angular three-quarter face, large intense eyes and white layered spikes.
 P(h,[(-8,-9),(-4,-12),(4,-11),(8,-7),(9,-1),(8,4),(5,7),(2,9),(-2,8),(-6,4),(-8,0)],SK)
 P(h,[(-7,-6),(-4,-8),(-3,0),(-3,5),(0,8),(-4,6),(-7,1)],SS,False)
 P(h,[(0,-8),(5,-7),(8,-3),(8,3),(5,6),(2,8),(0,6)],SH,False)
 P(h,[(-5,-3),(0,-2),(1,-1),(0,2),(-4,2)],OUT);P(h,[(3,-2),(7,-4),(8,-2),(7,1),(3,1)],OUT)
 P(h,[(-4,-2),(-1,-1),(0,0),(-1,1),(-4,1)],WHITE,False);P(h,[(3,-1),(7,-3),(7,0),(3,0)],WHITE,False)
 line(off(h,-1,-1),off(h,-1,1),(143,98,167));line(off(h,6,-2),off(h,6,0),(143,98,167));line(off(h,-1,0),off(h,-1,0),OUT);line(off(h,6,-1),off(h,6,-1),OUT)
 line(off(h,-5,-5),off(h,0,-3),OUT);line(off(h,3,-3),off(h,7,-6),OUT)
 line(off(h,2,1),off(h,3,3),SS);line(off(h,0,5),off(h,4,4),(109,70,62));line(off(h,-5,3),off(h,-2,5),SS);line(off(h,4,2),off(h,6,4),SS)
 P(h,[(-9,1),(-13,-3),(-10,-6),(-15,-8),(-10,-10),(-13,-15),(-7,-14),(-9,-20),(-3,-17),(-1,-21),(2,-17),(7,-20),(7,-15),(13,-17),(11,-12),(15,-10),(10,-8),(12,-4),(8,-4),(7,-8),(4,-5),(2,-9),(0,-5),(-2,-8),(-4,-4),(-6,-7),(-8,-2)],WHITE)
 for q in [[(-12,-8),(-7,-12),(-8,-5)],[(-8,-15),(-3,-16),(-5,-8)],[(-1,-17),(2,-12),(0,-6)],[(7,-16),(9,-12),(6,-7)],[(12,-10),(8,-8),(10,-5)]]:P(h,q,WS,False)
 
 for a,z in [((-9,-12),(-7,-8)),((-4,-15),(-5,-10)),((3,-15),(2,-10)),((9,-11),(7,-8))]:line(off(h,*a),off(h,*z),(255,255,250))
 a,z=blade(pose,J);ux,uy=unit(a,z);nx,ny=-uy,ux;hand=off(J['hf'],3,1)
 line(off(hand,-ux*8,-uy*8),a,(39,85,62),4)
 for j in range(3):
  q=off(hand,-ux*(j*3+1),-uy*(j*3+1));line(off(q,nx,ny),off(q,-nx,-ny),WHITE)
 line(off(a,nx*4,ny*4),off(a,-nx*4,-ny*4),(83,139,101),3)
 poly([off(a,nx*2,ny*2),off(a,-nx*2,-ny*2),off(z,-ux*1,-uy*1),z],(114,159,134));line(off(a,nx,ny),z,WHITE);line(off(a,-nx, -ny),off(z,-ux*3,-uy*3),(41,85,64))
 return s

def arc(l,x,y,d,rx,ry,a,span,k,width=5,col=GREEN):
 if k<=.01:return
 outer=[];inner=[];mid=[]
 for i in range(49):
  t=i/48;q=a+span*t;th=width*math.sin(math.pi*t)**.75;px=x+d*rx*math.cos(q);py=y+ry*math.sin(q);mid.append((px,py));outer.append((px+d*th*math.cos(q),py+th*math.sin(q)));inner.append((px-d*th*.5*math.cos(q),py-th*.5*math.sin(q)))
 pygame.draw.polygon(l,rgba(col,180*k),pts(outer+inner[::-1]));pygame.draw.lines(l,rgba(CORE,245*k),False,pts(mid),max(1,width//3))

def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='sanemi':return False
 from settings import GROUND_Y
 from characters.sanemi import animation,spec
 from player import phase_u
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;m=f.move if f.state=='attack' else None;pos=(round(x-frame.get_width()/2),round(y-gy))
 if not m or not spec(m.slot):s.blit(frame,pos);return True
 u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);k=p['wind_power'];phase=p['wind_phase'];style=p['wind_style'];w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA)
 if style=='final':
  fade=min(1,u*10,(1-u)*8);l.fill((3,20,13,round(172*fade)))
  if u<.33:
   for i in range(24):
    yy=round(h*.25+i*h*.5/24);pygame.draw.rect(l,rgba(GREEN,fade*(90+i%3*40)),(0,yy,w,4+i%4))
  else:
   for i in range(12):
    yy=round((i*31+phase*4)%h);pygame.draw.line(l,rgba((157,226,170),fade*65),(0,yy),(w,yy),1+i%3)
  s.blit(l,(0,0));l=pygame.Surface((w,h),pygame.SRCALPHA)
 if style in ('dash','final') and k>.05:
  for i in (3,2,1):g=frame.copy();g.set_alpha(round(k*(86-i*20)));s.blit(g,(pos[0]-d*i*18,pos[1]))
 s.blit(frame,pos)
 if k<=.03:return True
 if style in ('ring','dance','final'):
  for i in range(7 if style=='final' else 4):arc(l,x+d*30,y-48-i*3,d,45+i*11,27+i*9,phase*.7+i*1.27,4.2,k*(1-i*.07),8+i%2*3)
 if style=='claws':
  for i in range(5):arc(l,x+d*(25+i*12),y-42-i*6,d,42+i*5,56-i*4,-2.4+phase*.3+i*.31,2.9,k,9)
 if style=='wall':
  # Repeating luminous vertical waves, ground dust and airborne stone fragments.
  for i in range(7):
   xx=x+d*(23+i*23+12*math.sin(phase*.65));arc(l,xx,y-57,d,18+i*2,53-i*2,-2.5+phase*.12,4.7,k*(1-i*.06),11)
   pygame.draw.circle(l,rgba((164,188,173),65*k),(round(xx),round(y-4)),10+i%4*3)
  for i in range(20):
   xx=x+d*(12+i*8);yy=y-abs(math.sin(phase*.75+i*1.7))*(13+i%7*8);r=2+i%4
   pygame.draw.polygon(l,rgba((91,107,98),220*k),pts([(xx-r,yy),(xx-r*.5,yy-r),(xx+r,yy-r*.4),(xx+r*.6,yy+r)]))
 if style in ('cut','dash','rise'):arc(l,x+d*22,y-46,d,58,58 if style=='rise' else 34,-2.1+phase*.5,3.25,k,9)
 if style=='dash':
  for i in range(7):pygame.draw.line(l,rgba(CORE,160*k),(round(x-d*(47+i*10)),round(y-20-i*9)),(round(x+d*68),round(y-24-i*9)),1+i%3)
 if style=='final' and u>.32:
  for i in range(8):arc(l,x+d*(51+i*3),y-16-i*15,d,54+i*5,16+i*3,phase*.6+i*.7,5.1,k*.9,9,(44,216,108))
 for i in range(14):
  a=i*2.399+phase*.8;r=13+i*3;px=x+d*40+math.cos(a)*r;py=y-45+math.sin(a)*r
  pygame.draw.line(l,rgba(CORE,190*k),(round(px),round(py)),(round(px+math.cos(a)*8),round(py+math.sin(a)*8)),1+i%2)
 s.blit(l,(0,0));return True

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
 k=max(0,1-age/max(.01,life));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=(40 if heavy else 21)*(1.25-.25*k)
 for i in range(12 if heavy else 7):
  a=i*2.399+seed*.17;v=(math.cos(a),math.sin(a));pygame.draw.line(l,rgba(GREEN,210*k),(round(x+v[0]*r*.18),round(y+v[1]*r*.18)),(round(x+v[0]*r),round(y+v[1]*r)),3 if heavy else 2);pygame.draw.line(l,rgba(CORE,235*k),(round(x),round(y)),(round(x+v[0]*r*.7),round(y+v[1]*r*.7)),1)
 arc(l,x,y,direction,r,r*.75,age*7,5.2,k,6);pygame.draw.circle(l,rgba(CORE,235*k),(round(x),round(y)),max(1,round(5*k)));s.blit(l,(0,0))

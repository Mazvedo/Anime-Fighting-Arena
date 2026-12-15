"""Original three-quarter sprite, flexible ribbon blade and Love Breathing effects."""
import math
import pygame
from renders.tokito_render import off,mix,unit,pts,rgba
OUT=(34,20,37); PINK=(220,111,153); PS=(150,61,103); PH=(255,171,196)
GREEN=(151,191,83); GS=(82,125,47); GH=(206,229,134)
SKIN=(240,207,185); SL=(255,231,212); SS=(193,149,143)
UNI=(45,28,48); UD=(27,19,32); UH=(78,49,73)
WHITE=(247,242,246); WS=(177,166,190); WH=(255,255,255)
ROSE=(255,69,147); HOT=(255,155,203); CORE=(255,237,247)

def blade(p,J):
    h=off(J['hf'],3,1); a=math.radians(p.get('sword_angle',12)); power=p.get('love_power',0); phase=p.get('love_phase',0)
    length=52+65*power; bend=(.7+1.4*power)*math.sin(phase*1.7+.9)
    if p.get('love_style') in ('ring','storm','final'):bend+=1.5*power
    path=[off(h,math.cos(a)*5,math.sin(a)*5)]
    for i in range(1,31):
        t=i/30; theta=a+bend*t+power*.9*math.sin(t*math.tau+phase)*math.sin(math.pi*t)
        path.append(off(path[-1],length/30*math.cos(theta),length/30*math.sin(theta)))
    return h,path

def sprite(rig,pose,scale,canvas,anchor,J,extent):
 b=rig.get('scale',1.); S=scale;dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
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
  q=quad(a,z,w1,w2);poly(q,c);poly([q[0],mix(q[0],q[1],.30),mix(q[3],q[2],.30),q[3]],hi,False)
 h,sh,hip=J['head'],J['sh'],J['hip']; phase=pose.get('love_phase',0); power=pose.get('love_power',0);flow=max(0,pose['lean'])*.22+power*4*math.sin(phase*2)
 def braid(x,y,side,segments):
  # Alternating interwoven locks with separate green tips; braids follow head and motion.
  for i in range(segments):
   xx=x+side*(2.4*math.sin(i*.9)+i*.85)-flow*i*.32; yy=y+i*5.3
   c,lo,hi=(PINK,PS,PH) if i<segments-3 else (GREEN,GS,GH)
   w=4.8-i*.23; p=off(h,xx,yy);q=[(-w,-3),(-w*.5,-5),(w*.55,-4),(w,0),(w*.55,4),(-w*.55,4),(-w,1)]
   P(p,q,c);P(p,[(-w,-2),(-w*.45,-4),(w*.6,-2),(w*.65,0),(-w*.45,1)],hi,False)
   line(off(p,-w*.55,2),off(p,w*.55,-1),lo)
  P(off(h,x+side*1.5-flow*segments*.32,y+segments*5.3-2),[(-2,-2),(3,-3),(3,2),(0,6),(-3,1)],GREEN)
 braid(-9,1,-1,8)
 # legs: dark stocking cuffs, lime socks, sandals, articulated independently.
 for k in ('b','f'):
  hj,kn,an=J['hj'+k],J['k'+k],J['a'+k]; top=mix(hj,kn,.54); cuff=mix(hj,kn,.69)
  limb(hj,top,5.7,4.8,SKIN if k=='f' else SS,SL if k=='f' else SKIN)
  limb(top,cuff,4.8,4.6,(42,53,70),(68,81,99));limb(cuff,kn,4.6,4.2,GREEN,GH);limb(kn,an,4.2,3.0,GREEN if k=='f' else GS,GH if k=='f' else GREEN)
  line(off(kn,1,1),off(an,1,-1),GS);P(an,[(-4,-2),(3,-2),(8,1),(8,4),(-5,4)],GREEN);line(off(an,-4,3),off(an,7,3),(223,221,213));line(off(an,-2,-1),off(an,4,2),PINK,2);line(off(an,3,-1),off(an,0,2),PH)
 # Pleated uniform skirt, attached to hip, follows directional movement.
 q=[off(hip,-7,-2),off(hip,7,-2),off(hip,13-flow*.2,13),off(hip,6,15),off(hip,-5,15),off(hip,-13-flow*.3,12)]
 poly(q,UNI);poly([q[0],off(hip,-3,-1),off(hip,-6,14),q[-1]],UH,False);poly([off(hip,1,-1),off(hip,4,-1),off(hip,7,15),off(hip,2,14)],UH,False);line(off(hip,-1,0),off(hip,-2,13),UD)
 # sheath and hilt details in the background
 limb(off(hip,-5,0),off(hip,-25-flow*.35,34),2,2,(208,205,220),WHITE)
 def arm(k):
  sx=3 if k=='f' else -5;root=off(sh,sx,0);el=off(J['e'+k],sx,1);hand=off(J['h'+k],sx,1);cuff=mix(el,hand,.80)
  limb(root,el,5.5,6.8,WHITE if k=='f' else WS,WH if k=='f' else WHITE);limb(el,cuff,6.8,7.7,WHITE if k=='f' else WS,WH if k=='f' else WHITE)
  q=quad(el,cuff,6.8,7.7);poly([q[1],mix(q[1],q[0],.28),mix(q[2],q[3],.36),q[2]],WS,False)
  limb(cuff,hand,3.4,3,UNI,UH);P(hand,[(-3,-3),(2,-3),(4,-1),(3,3),(-2,3)],SKIN)
 arm('b')
 # White haori, dark high-neck uniform and silver belt.
 poly([off(sh,-8,-4),off(sh,8,-3),off(hip,7,1),off(hip,-7,1)],UNI)
 poly([off(sh,-8,-5),off(sh,-4,-3),off(hip,-1,0),off(hip,-10,4),off(hip,-13-flow*.3,0)],WHITE)
 poly([off(sh,5,-4),off(sh,9,-3),off(hip,13,3),off(hip,4,2),off(sh,3,4)],WHITE)
 line(off(sh,-6,-2),off(hip,-8,1),WS);line(off(sh,7,0),off(hip,9,2),WS)
 P(sh,[(-4,-5),(4,-5),(4,1),(-4,1)],UD);line(off(sh,-4,-5),off(sh,4,-5),WHITE);line(off(sh,0,-4),off(sh,0,1),WHITE)
 for j in range(3):
  p=mix(sh,hip,(j+1)/5);line(p,off(p,1,0),(217,177,94))
 P(hip,[(-8,-3),(8,-3),(8,1),(-8,1)],WHITE);P(hip,[(0,-3),(5,-3),(5,1),(0,1)],(142,142,155));line(off(hip,1,-2),off(hip,4,-2),WH)
 arm('f')
 # 3/4 face: near eye wider, jaw and nose turned right. Separate fringe above both eyes.
 P(h,[(-11,-5),(-10,-11),(-5,-15),(2,-16),(8,-13),(11,-7),(11,3),(6,8),(-7,8),(-11,3)],PINK)
 P(h,[(-6,-8),(0,-10),(6,-8),(9,-4),(10,1),(8,5),(6,7),(4,8),(1,8),(-3,7),(-5,5),(-7,2)],SKIN)
 P(h,[(-1,-7),(5,-6),(8,-2),(9,2),(7,5),(5,7),(2,7),(0,6),(-2,2)],SL,False)
 for x,w in [(-4,4),(3,5)]:
  P(h,[(x,-2),(x+w,-2),(x+w+1,0),(x+w,3),(x,3),(x-1,0)],WH,False)
  P(h,[(x+1,-1),(x+w-1,-1),(x+w-1,3),(x+1,3)],GREEN,False);line(off(h,x+2,0),off(h,x+2,2),GS);line(off(h,x-1,-2),off(h,x+w+1,-2),OUT);line(off(h,x+1,-1),off(h,x+1,-1),WH)
 line(off(h,-4,-4),off(h,0,-4),PS);line(off(h,4,-4),off(h,8,-3),PS);line(off(h,-3,5),off(h,-1,5),(210,137,146));line(off(h,6,5),off(h,8,5),(210,137,146));line(off(h,1,6),off(h,4,6),(137,76,87));line(off(h,2,6.5),off(h,3,6.5),(187,106,113))
 P(h,[(-11,-7),(-8,-13),(-3,-15),(4,-15),(9,-11),(11,-6),(9,-3),(7,-7),(5,-5),(3,-8),(1,-4),(-1,-7),(-3,-4),(-5,-6),(-7,0),(-10,3)],PINK)
 for x in (-7,-2,4):P(h,[(x,-12),(x+3,-13),(x+2,-8),(x+1,-5),(x-1,-7)],PH,False)
 P(h,[(-8,-7),(-6,-9),(-5,-6),(-7,-2),(-9,0)],GREEN,False);P(h,[(0,-9),(3,-9),(2,-5),(1,-4),(-1,-7)],GH,False);P(h,[(7,-8),(9,-7),(9,-3),(7,-4)],GREEN,False)
 braid(13,1,1,8)
 # Flexible pink blade: the same path drives the battle effects.
 hand,path=blade(pose,J); ux,uy=unit(hand,path[0]);nx,ny=-uy,ux
 line(off(hand,-ux*7,-uy*7),path[0],(99,142,81),3);line(off(hand,-ux*4,-uy*4),hand,PS,1)
 line(off(path[0],nx*3,ny*3),off(path[0],-nx*3,-ny*3),(239,186,84),3)
 pygame.draw.lines(s,OUT,False,[T(q) for q in path],max(2,round(S*3)))
 pygame.draw.lines(s,(238,98,158),False,[T(q) for q in path],max(1,round(S*2)))
 pygame.draw.lines(s,CORE,False,[T(q) for q in path],max(1,round(S)))
 return s

def ribbon(layer,path,k,width=3):
 if k<=0 or len(path)<2:return
 q=pts(path);pygame.draw.lines(layer,rgba(ROSE,80*k),False,q,width+7);pygame.draw.lines(layer,rgba(ROSE,165*k),False,q,width+3);pygame.draw.lines(layer,rgba(HOT,235*k),False,q,width);pygame.draw.lines(layer,rgba(CORE,240*k),False,q,1)

def crescent(l,x,y,d,rx,ry,start,span,k,w=6):
 a=[];b=[];c=[]
 for i in range(41):
  t=i/40;ang=start+t*span;th=w*math.sin(math.pi*t);cx=x+d*rx*math.cos(ang);cy=y+ry*math.sin(ang);a.append((cx+d*th*math.cos(ang),cy+th*math.sin(ang)));b.append((cx-d*th*.5*math.cos(ang),cy-th*.5*math.sin(ang)));c.append((cx,cy))
 pygame.draw.polygon(l,rgba(ROSE,145*k),pts(a+b[::-1]));ribbon(l,c,k,max(2,w//2))

def world_path(f,m,u,x,y):
 from characters.mitsuri import animation
 from sprites import skeleton,full,_extent
 p=full(animation(m.slot,u,m));J=skeleton(p);b=f.data.rig.get('scale',1.);dy=-_extent(J)*b if p['ground'] else -36
 return [(x+q[0]*b*f.facing,y+dy+q[1]*b) for q in blade(p,J)[1]]

def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='mitsuri':return False
 from settings import GROUND_Y
 from characters.mitsuri import animation,spec
 from player import phase_u
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;m=f.move if f.state=='attack' else None;pos=(round(x-frame.get_width()/2),round(y-gy))
 if not m or not spec(m.slot):s.blit(frame,pos);return True
 u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);k=p['love_power'];phase=p['love_phase'];style=p['love_style'];w,h=s.get_size()
 l=pygame.Surface((w,h),pygame.SRCALPHA)
 if style=='final':
  fade=min(1,max(0,u*7),max(0,(1-u)*7));l.fill((42,0,18,round(170*fade)))
  for j in range(16):
   yy=(j*23+phase*3)%h;pygame.draw.line(l,rgba(ROSE,90*fade),(0,round(yy)),(w,round(yy)),1+j%3)
  if .05<u<.26:
   pygame.draw.rect(l,rgba(ROSE,150*fade),(0,h//3,w,h//4));pygame.draw.line(l,rgba(GH,230*fade),(0,h//3),(w,h//3),4)
  s.blit(l,(0,0));l=pygame.Surface((w,h),pygame.SRCALPHA)
 if k>.03 and style in ('dash','storm','final'):
  for j in (3,2,1):
   ghost=frame.copy();ghost.set_alpha(round(k*(85-j*19)));s.blit(ghost,(pos[0]-d*j*15,pos[1]+j))
 s.blit(frame,pos)
 if k<=.03:return True
 path=world_path(f,m,u,x,y);ribbon(l,path,k,2)
 # Animated trails sampled from earlier blade trajectories; tapered layered crescents.
 for j in (5,3,1):
  old=world_path(f,m,max(0,u-.011*j),x,y);ribbon(l,old,k*(.55-.075*j),2)
 if style=='dash':
  for j in range(5):
   yy=y-35-j*8;ribbon(l,[(x-d*(55+j*9),yy+4),(x+d*18,yy),(x+d*(75+j*3),yy-2)],k*.65,2)
 elif style in ('ring','dance','storm','final'):
  for j in range(3 if style=='dance' else 5):
   crescent(l,x+d*28,y-44,d,48+j*10,21+j*7,phase*.7+j*1.38,3.5,k*(1-j*.12),6)
  if style=='final' and u>.32:
   # Expanding rose-red spiral column, with rising pink ribbons and bright cores.
   for j in range(9):
    yy=y-14-j*19;rx=38+j*4;cx=x+d*(45+6*math.sin(phase+j*.6));crescent(l,cx,yy,d,rx,14,phase*.9+j*.65,5.4,k*(.95-j*.045),8)
 elif style=='rise':crescent(l,x+d*12,y-50,d,48,56,-2.5+phase*.15,3.2,k,6)
 else:crescent(l,x+d*25,y-43,d,45,26,-1.5+phase*.45,2.6,k*.8,4)
 tip=path[-1]
 for j in range(11):
  a=j*2.399+phase*.8;r=7+j*4;px=tip[0]+math.cos(a)*r;py=tip[1]+math.sin(a)*r*.7
  pygame.draw.polygon(l,rgba(HOT,190*k),pts([(px,py-3),(px+3,py),(px,py+3),(px-2,py)]))
 s.blit(l,(0,0));return True

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
 k=max(0,1-age/max(.01,life))
 if not k:return
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=(32 if heavy else 17)*(1.35-.35*k)
 for j in range(10 if heavy else 6):
  a=j*2.399+seed*.23;px=x+math.cos(a)*r;py=y+math.sin(a)*r;ribbon(l,[(x,y),(px,py)],k,2)
 crescent(l,x,y,direction,r,r*.75,age*9,5.8,k,5);pygame.draw.circle(l,rgba(CORE,215*k),(round(x),round(y)),max(1,round(5*k)));s.blit(l,(0,0))

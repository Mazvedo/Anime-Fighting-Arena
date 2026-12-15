"""Original pixel-art pot form and aquatic visual effects."""
import math
import pygame
from renders.tokito_render import off,mix,unit,pts,rgba
from renders.hantengu_render import path,arc,sparks
from characters.gyokko import animation,spec
OUT=(30,24,37); IV=(235,230,211); LIGHT=(255,249,226); SH=(159,117,145); DARK=(92,62,95); PUR=(99,54,145); PH=(157,95,193); GREEN=(36,119,72); GOLD=(250,195,51); AQUA=(66,189,249); RED=(207,66,95)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
 s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA);S=scale;u=pose.get('gy_u',0);p=pose.get('gy_power',0);em=pose.get('gy_emerge',1);style=pose.get('gy_fx',''); lean=pose.get('lean',0)*.34; sway=math.sin(u*math.tau)*2+p*math.sin(u*17)*3;cx,cy=anchor
 def T(x,y):return round((cx+x)*S),round((cy+y)*S)
 def poly(q,c,edge=True):
  a=[T(*z) for z in q];pygame.draw.polygon(s,c,a)
  if edge:pygame.draw.lines(s,OUT,True,a,max(1,round(S)))
 def line(a,b,c,w=1):pygame.draw.line(s,c,T(*a),T(*b),max(1,round(w*S)))
 def ell(x,y,rx,ry,c,edge=True):
  rect=(*T(x-rx,y-ry),max(1,round(2*rx*S)),max(1,round(2*ry*S)));pygame.draw.ellipse(s,c,rect)
  if edge:pygame.draw.ellipse(s,OUT,rect,max(1,round(S)))
 def pot(x=0,y=0):
  poly([(x-10,y-22),(x-10,y-18),(x-16,y-13),(x-18,y-7),(x-15,y-1),(x-9,y),(x+9,y),(x+15,y-1),(x+18,y-7),(x+16,y-13),(x+10,y-18),(x+10,y-22)],(186,165,139))
  poly([(x-10,y-18),(x-15,y-12),(x-14,y-5),(x-9,y-1),(x-4,y-1),(x-8,y-8),(x-7,y-15)],(103,95,93),False)
  poly([(x+2,y-17),(x+10,y-14),(x+13,y-8),(x+9,y-4),(x+6,y-8)],(223,206,169),False)
  for side in (-1,1):
   for i in range(4):
    a=(x+side*(5+i*2),y-16+i*3);b=(a[0]-side*3,a[1]+3);line(a,b,GREEN);ell(a[0],a[1],1.6,1,(65,125,90),False)
  for i in (-7,0,7):ell(x+i,y-13,2,1.6,(134,56,70),False);ell(x+i,y-13,1,1,GOLD,False)
  ell(x,y-21,11,3,(93,73,72));ell(x,y-21,8,1.3,(35,30,41),False)
 if em<.12:pot();return s
 # Body coordinates are compressed into the vase during the opening animation.
 def B(x,y):return (x+sway+lean*((-y-20)/90),-21+(y+21)*em)
 def bp(q,c,e=True):poly([B(*a) for a in q],c,e)
 def be(x,y,rx,ry,c,e=True):a=B(x,y);ell(*a,rx,max(1,ry*em),c,e)
 def bl(a,b,c,w=1):line(B(*a),B(*b),c,w)
 # Serpentine silhouette, layered violet highlights.
 bp([(-5,-21),(-10,-31),(-7,-41),(9,-47),(13,-54),(4,-59),(-14,-61),(-22,-72),(-20,-88),(6,-96),(23,-83),(19,-65),(24,-52),(18,-40),(4,-34),(1,-28),(5,-21)],(42,31,48))
 bp([(-7,-29),(-3,-40),(15,-48),(17,-55),(10,-62),(19,-59),(22,-52),(16,-42),(3,-35),(0,-27)],(75,46,76),False)
 # Multiple small animated arms around the body, rounded toy-like hands.
 def arm(x,y,side,i):
  a=math.sin(u*12+i*1.7)*5+p*4;root=(x,y);el=(x+side*(9+i%2*3),y-4+a);hand=(el[0]+side*9,el[1]-4+math.cos(u*10+i)*4)
  if i>=8:
   angle=math.radians(pose["arm_f" if side>0 else "arm_b"][1]);hand=(hand[0]+math.sin(angle)*p*12,hand[1]-math.cos(angle)*p*11)
  bl(root,el,OUT,8);bl(root,el,SH,6);be(*el,4,4,SH);bl(el,hand,OUT,5);bl(el,hand,IV,3)
  be(*hand,3,2.8,IV)
  for j in range(3):bl(hand,(hand[0]+side*(4-j%2),hand[1]-3+j*3),IV,1)
 for i,(x,y) in enumerate([(-12,-45),(12,-48),(-15,-63),(15,-65),(-20,-77),(20,-79),(-13,-91),(13,-92)]):arm(x,y,-1 if x<0 else 1,i)
 # Pale broad torso with shaded shoulders and a tapered waist.
 bp([(-17,-93),(-24,-86),(-23,-75),(-15,-68),(-10,-56),(2,-52),(12,-58),(18,-70),(24,-82),(19,-94),(7,-99),(-7,-99)],IV)
 bp([(-22,-85),(-17,-78),(-8,-77),(-4,-72),(-10,-66),(-5,-55),(-13,-60),(-18,-70),(-23,-75)],SH,False)
 bp([(2,-96),(15,-96),(22,-87),(19,-77),(11,-73),(3,-77)],LIGHT,False)
 for i in range(3):
  y=-72+i*5;bp([(-4,y),(2,y-2),(7,y),(5,y+3),(-2,y+3)],SH,False)
 bp([(-9,-58),(-3,-52),(8,-52),(13,-59),(10,-54),(5,-48),(-3,-49)],(119,39,75),False)
 # Shoulder appendages swing with the current pose.
 arm(-17,-91,-1,8);arm(17,-91,1,9);arm(-9,-83,-1,10);arm(9,-84,1,11)
 # Three-quarter head: vertical eyes at forehead and mouth, green cheek-mouth motifs.
 bp([(-13,-122),(-6,-130),(7,-130),(15,-122),(16,-112),(11,-102),(4,-98),(-6,-101),(-13,-109),(-15,-116)],IV)
 bp([(-14,-119),(-10,-110),(-6,-104),(2,-100),(-5,-102),(-12,-109)],SH,False)
 bp([(3,-128),(12,-124),(14,-115),(9,-105),(4,-101),(1,-106),(4,-113)],LIGHT,False)
 # Purple shell-like hair lobes.
 for i,(x,y,rx,ry) in enumerate([(-13,-125,5,7),(-8,-132,6,8),(2,-134,7,8),(11,-129,5,7),(15,-122,4,6)]):
  be(x,y,rx,ry,PUR);be(x-1,y-2,rx*.65,ry*.65,PH,False);bl((x-2,y-ry+2),(x+1,y+ry-2),(72,40,113))
 bp([(8,-136),(13,-145),(19,-149),(23,-146),(25,-139),(19,-141),(15,-137)],PUR);bl((12,-142),(22,-146),PH)
 for x,y in [(-4,-125),(2,-127),(7,-125)]:be(x,y,1.1,1.1,DARK,False)
 # Vertical forehead eye with golden iris.
 bp([(1,-124),(-4,-119),(-3,-114),(1,-111),(5,-115),(6,-120)],OUT,False)
 be(1,-118,3.1,4,IV,False);be(1,-118,1.9,2.4,GOLD,False);be(1,-118,.7,1.2,OUT,False)
 for x,y,side in [(-8,-111,-1),(9,-111,1)]:
  bp([(x-5,y-2),(x-3,y-5),(x,y-3),(x+4,y-4),(x+5,y),(x+2,y+4),(x-3,y+3)],GREEN)
  bl((x-3,y),(x+3,y-1),OUT,2);bl((x-2,y),(x+2,y),LIGHT);bl((x-1,y+2),(x+2,y+2),RED)
 bl((2,-112),(4,-107),DARK);bl((4,-107),(2,-106),DARK)
 bp([(-1,-104),(4,-107),(9,-107),(8,-102),(4,-100),(1,-101)],OUT,False);be(4,-103,3,2,IV,False);be(4,-103,1.8,1.5,GOLD,False);be(4,-103,.7,.8,OUT,False)
 pot();return s

def fish(s,x,y,d,r,k):
 c=rgba((75,189,237),220*k);p=pts([(x-d*r,y),(x,y-r*.6),(x+d*r,y),(x,y+r*.6)]);pygame.draw.polygon(s,c,p);pygame.draw.polygon(s,rgba((173,243,255),230*k),pts([(x-d*r,y),(x-d*r*1.7,y-r*.7),(x-d*r*1.7,y+r*.7)]));pygame.draw.circle(s,rgba((255,254,232),255*k),(round(x+d*r*.45),round(y-1)),max(1,round(r*.14)))
def fx(s,x,y,d,style,k,phase,u,cost=0):
 if k<=.01:return
 cy=y-75;px=x+d*52;c=AQUA
 if style in ('school','fish','final'):
  # Secondary ceramic vases appear as visual sources for the shoals.
  for j in range(3 if style=='final' else 1):
   vx=x+d*(36+j*64);vy=y-4
   pygame.draw.ellipse(s,rgba((168,150,127),210*k),(round(vx-10),round(vy-17),20,17));pygame.draw.ellipse(s,rgba((55,43,54),230*k),(round(vx-7),round(vy-19),14,5));pygame.draw.line(s,rgba((61,131,84),235*k),(round(vx-5),round(vy-13)),(round(vx+3),round(vy-4)),2)
  n=15 if style=='final' else 9 if style=='school' else 4
  for i in range(n):
   q=(phase*.17+i*.137)%1;xx=x+d*(22+q*200);yy=cy+math.sin(q*7+i*2)*36;fish(s,xx,yy,d,7+i%3*2,k*(1-q*.35));path(s,[(xx-d*28,yy+3),(xx-d*12,yy)],c,k*.65,1)
  if style=='final':
   for i in range(5):arc(s,x+d*(35+i*40),cy,26+i*3,45,phase*.18,5.7,c,k,2)
 elif style=='bubble':
  r=37+9*math.sin(phase*.6);xx=x+d*100
  pygame.draw.ellipse(s,rgba(c,42*k),(round(xx-r),round(cy-r),round(r*2),round(r*2)));arc(s,xx,cy,r,r,0,math.tau,c,k,2);arc(s,xx-3,cy-3,r-7,r-7,3.4,1.5,(175,239,255),k,2)
  for i in range(6):arc(s,xx+math.sin(i*2+phase)*r*.75,cy+math.cos(i*2+phase)*r*.75,4,5,0,math.tau,c,k*.6,1)
 elif style=='geyser':
  for i in range(4 if cost else 1):
   xx=px+d*i*45;h=48+24*math.sin(phase+i)**2;path(s,[(xx+math.sin(j*1.7+phase+i)*10,y-j*h/9) for j in range(10)],c,k,4);arc(s,xx,y-3,25,7,0,math.tau,c,k,2);sparks(s,xx,y-h*.6,c,k,phase+i,8,32)
 elif style in ('wave','vortex'):
  for i in range(5 if cost else 3):
   q=(phase*.18+i*.21)%1;xx=px+d*q*145;arc(s,xx,cy+12,24+q*36,24+q*30,phase*.4+i*.65,4.9,c,k*(1-q*.45),3)
 elif style=='tail':
  p=[(x+d*(10+i*12),cy+math.sin(i*.55+phase)*13) for i in range(10)];path(s,p,RED,k,3)
 elif style=='dash':
  for i in range(5):path(s,[(x-d*(65+i*6),cy+i*13),(x+d*24,cy+i*13-3)],c,k*.8,2)
 else:arc(s,px,cy,19,17,phase,4.7,c,k,2)
 sparks(s,px,cy,c,k,phase,12 if cost else 6,45 if cost else 25)

def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='gyokko':return False
 from settings import GROUND_Y
 from player import phase_u
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;pos=(round(x-frame.get_width()/2),round(y-gy));m=f.move if f.state=='attack' else None
 if not m or not spec(m.slot):s.blit(frame,pos);return True
 u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);k=p['gy_power'];style=p['gy_fx'];phase=p['gy_phase'];l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if style=='final':
  l.fill((7,18,34,round(120*max(0,min(1,u*7,(1-u)*7)))));s.blit(l,(0,0));l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if style=='dash':
  for i in (3,2,1):
   ghost=frame.copy();ghost.set_alpha(round(k*(80-i*15)));s.blit(ghost,(pos[0]-d*i*18,pos[1]))
 s.blit(frame,pos);fx(l,x,y,d,style,k,phase,u,m.cost);s.blit(l,(0,0));return True


def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
 k=max(0,1-age/max(.01,life));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);c=RED if style.endswith('tail') else AQUA;r=32 if heavy else 16;sparks(l,x,y,c,k,seed+age,15 if heavy else 8,r);arc(l,x,y,r,r*.8,0,math.tau,c,k,2);s.blit(l,(0,0))

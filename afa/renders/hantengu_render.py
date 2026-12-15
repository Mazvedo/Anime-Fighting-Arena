"""Articulated four-form sprites and abstract arcade VFX."""
import math
import pygame
from renders.tokito_render import off,mix,unit,pts,rgba
from characters.hantengu import COLORS,animation,spec
OUT=(24,18,31); SK=(184,119,86); HI=(222,157,117); SH=(112,65,65); HAIR=(40,33,45); HL=(79,66,80); GOLD=(228,178,77); WHITE=(234,220,216)
EYES={'sekido':(255,63,72),'aizetsu':(89,151,255),'karaku':(103,228,91),'urogi':(255,205,65)}

def sprite(rig,pose,scale,canvas,anchor,J,extent):
 form=pose.get('ht_form','sekido'); b=rig.get('scale',1.);S=scale;dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 s=pygame.Surface((round(canvas[0]*S),round(canvas[1]*S)),pygame.SRCALPHA)
 def T(p):return round((dx+p[0]*b)*S),round((dy+p[1]*b)*S)
 def poly(q,c,e=True):
  ps=[T(p) for p in q];pygame.draw.polygon(s,c,ps)
  if e:pygame.draw.lines(s,OUT,True,ps,max(1,round(S)))
 def P(p,q,c,e=True):poly([off(p,*a) for a in q],c,e)
 def line(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(S*w)))
 def circle(p,r,c):pygame.draw.circle(s,c,T(p),max(1,round(r*b*S)))
 def quad(a,z,w1,w2):
  ux,uy=unit(a,z);nx,ny=-uy,ux;return [off(a,nx*w1,ny*w1),off(a,-nx*w1,-ny*w1),off(z,-nx*w2,-ny*w2),off(z,nx*w2,ny*w2)]
 def limb(a,z,w1,w2,c,light):
  q=quad(a,z,w1,w2);poly(q,c);poly([q[0],mix(q[0],q[1],.37),mix(q[3],q[2],.32),q[3]],light,False);return q
 h,sh,hip=J['head'],J['sh'],J['hip']; u=pose.get('ht_u',0);power=pose.get('ht_power',0);flow=max(0,pose['lean'])*.2+2*power*math.sin(u*24)
 if form=='urogi':
  for sign in (-1,1):
   root=off(sh,sign*5,2);rise=13*math.sin(u*14)*power
   # Tapered feather silhouette; each outer primary has its own pointed tip.
   P(root,[(0,0),(sign*12,-24-rise),(sign*28,-40-rise),(sign*43,-35-rise),(sign*52,-23-rise),(sign*56,-6-rise),(sign*49,21-rise*.25),(sign*39,29-rise*.25),(sign*24,20),(sign*12,9)],(111,68,59))
   for i in range(9):
    x=8+i*4.6; a=off(root,sign*x,-23-rise-7*math.sin(i*.45)); z=off(root,sign*(x+8),21-i*.35-rise*.2+8*math.sin(i*.38));
    poly([a,off(a,sign*9,-1),off(z,sign*4,-9),z,off(z,-sign*6,-7)],(177,121,88) if i%2 else (211,157,109));line(off(a,sign*3,2),off(z,0,-4),(114,68,61))
   for i in range(6):
    x=7+i*6.4;a=off(root,sign*x,-22-rise-9*math.sin(i*.55));P(a,[(0,0),(sign*9,-6),(sign*17,1),(sign*9,9),(sign*2,12)],(240,191,139));line(off(a,sign*2,1),off(a,sign*11,3),(191,137,98))
 if form=='aizetsu':
  for sign in (-1,1):
   for i in range(7):
    a=(i/6)*math.pi;pt=off(sh,sign*(10+8*math.sin(a)),-2-18*math.cos(a));circle(pt,4,OUT);circle(pt,3.1,(41,66,146));circle(off(pt,-1,-1),1.3,(92,125,215))
 # Hair layered behind shoulders; individual angular locks.
 for x,l in [(-11,26),(-7,34),(-2,32),(4,29),(8,25)]:
  P(h,[(x-4,-8),(x+4,-6),(x+5,8),(x+3-flow,17),(x+5-flow,l-6),(x-flow,l),(x-3-flow,l-7),(x-7,13)],HAIR)
  P(h,[(x-2,-6),(x+1,8),(x-1-flow,18),(x-flow,l-5),(x-4-flow,18),(x-4,4)],HL,False)
 colors={'sekido':((48,42,49),(91,75,71)), 'aizetsu':((34,40,75),(67,71,113)), 'karaku':((38,56,47),(74,91,70)), 'urogi':((68,43,57),(123,77,87))}
 base,light=colors[form]
 for side in ('b','f'):
  hj,kn,an=J['hj'+side],J['k'+side],J['a'+side];cuff=mix(kn,an,.72)
  q=limb(hj,kn,8,10,base,light);q2=limb(kn,cuff,10,8,base,light)
  if form=='aizetsu':
   for a,z in ((q[0],q[3]),(q2[0],q2[3])):line(off(a,1,0),off(z,1,0),WHITE,2)
  if form=='sekido':
   for a,z in ((q[0],q[3]),(q2[0],q2[3])):line(off(a,2,1),off(z,2,0),GOLD,2)
  if form=='urogi':
   limb(cuff,an,4.2,3.1,(169,112,37),(244,189,70))
   for i in range(4):
    p=mix(cuff,an,i/4);line(off(p,-3,0),off(p,3,1),(114,72,34))
   P(an,[(-4,-2),(3,-2),(10,2),(8,4),(4,3),(3,5),(0,4),(-5,4)],GOLD);line(off(an,6,3),off(an,10,4),OUT)
  else:
   limb(cuff,an,4,3.7,base,light);P(an,[(-4,-2),(4,-2),(8,1),(8,4),(-5,4)],SK if form=='sekido' else base);line(off(an,-4,3),off(an,7,3),GOLD if form=='sekido' else OUT)
 def arm(side):
  sx=5 if side=='f' else -5;root=off(sh,sx,0);e=off(J['e'+side],sx,1);hand=off(J['h'+side],sx,1);cuff=mix(e,hand,.75)
  if form=='sekido':
   c=(151,23,38) if side=='f' else base;cl=(208,47,56) if side=='f' else light
   limb(root,e,6,7,c,cl);q=limb(e,cuff,7,9,c,cl);line(q[3],q[2],WHITE,2)
   if side=='b':line(q[0],q[3],GOLD,2)
  elif form=='aizetsu':
   q=limb(root,e,5.5,5,base,light);line(q[0],q[3],WHITE,2);q=limb(e,cuff,5,4,base,light);line(q[0],q[3],WHITE,2)
  else:
   limb(root,e,6.8,5.8,SK,HI);limb(e,hand,5.4,3.6,GOLD if form=='urogi' else SK,(245,198,77) if form=='urogi' else HI)
   if form=='urogi':
    for i in range(4):p=mix(e,hand,i/4);line(off(p,-3,0),off(p,3,1),(141,87,39))
  P(hand,[(-3,-3),(2,-3),(4,-1),(4,2),(1,4),(-3,3)],GOLD if form=='urogi' else SK)
  if form=='urogi':
   for i in range(3):line(off(hand,1+i,-1+i),off(hand,6+i,1+i),WHITE)
 arm('b')
 torso=quad(off(sh,0,-3),off(hip,0,-1),10,8);poly(torso,SK if form in ('karaku','urogi') else base);poly([torso[0],mix(torso[0],torso[1],.37),mix(torso[3],torso[2],.37),torso[3]],SH if form in ('karaku','urogi') else light,False)
 if form=='sekido':
  poly([off(sh,5,-4),off(sh,11,0),off(hip,8,1),off(hip,-6,0)],(155,25,42));line(off(sh,-7,-3),off(hip,-6,0),GOLD,3);line(off(sh,-5,-4),off(sh,3,8),WHITE,2);P(hip,[(-10,-2),(10,-2),(10,3),(-10,3)],(99,53,157));line(off(hip,-8,0),off(hip,9,0),(154,100,202))
 elif form=='aizetsu':
  line(off(sh,-6,-4),off(sh,0,5),WHITE,2);line(off(sh,7,-4),off(sh,0,5),WHITE,2)
  for i in (8,16):P(sh,[(-4,i),(0,i-2),(4,i), (0,i+2)],(104,100,194))
 elif form=='karaku':
  for sign in (-1,1):
   poly([off(sh,sign*10,-4),off(sh,sign*6,-3),off(hip,sign*5,12),off(hip,sign*10,12)],(39,32,48));
   for i in range(3):pt=mix(off(sh,sign*8,0),off(hip,sign*8,0),i/3);circle(pt,3.2,WHITE);circle(off(pt,1,1),1.2,(170,155,194))
  P(hip,[(-9,-2),(9,-2),(9,2),(-9,2)],(156,37,49));P(hip,[(-2,1),(2,1),(5,11),(0,7),(-4,11)],(177,44,58))
 else:
  for i in range(6):pt=off(hip,-9+i*3.5,0);circle(pt,2.8,OUT);circle(pt,2.2,GOLD);circle(off(pt,-.7,-.8),.8,(255,230,155))
  for i in range(7):P(hip,[(-12+i*3,2),(-7+i*3,2),(-8+i*3,17),(-14+i*3,12)],base)
 if form in ('karaku','urogi'):
  for j in (6,12,18):line(off(sh,-3,j),off(sh,4,j+1),SH);line(off(sh,0,j-3),off(sh,0,j+1),SH)
 arm('f')
 # Fantasy props follow the animated hand, rather than floating independently.
 hand=off(J['hf'],5,1); a=math.radians(-82+power*95*math.sin(u*15));ux,uy=math.cos(a),math.sin(a)
 if form in ('sekido','aizetsu','karaku'):
  length=36 if form=='sekido' else 42 if form=='aizetsu' else 23;z=off(hand,ux*length,uy*length);back=off(hand,-ux*25,-uy*25)
  line(back,z,OUT,4);line(back,z,(118,87,68),2)
  if form=='sekido':
   circle(z,7,GOLD);circle(z,5,OUT);line(off(z,-6,0),off(z,6,0),GOLD,2);line(off(z,0,-8),off(z,0,9),GOLD,2)
   for i in (-5,-2,2,5):line(off(z,i,2),off(z,i*1.3,12),GOLD,2)
  elif form=='aizetsu':
   nx,ny=-uy,ux;poly([off(z,-nx*5,-ny*5),off(z,ux*16,uy*16),off(z,nx*5,ny*5),off(z,-ux*3,-uy*3)],(194,201,218));line(z,off(z,ux*15,uy*15),WHITE);poly([off(z,-nx*14,-ny*14),off(z,ux*3,uy*3),off(z,nx*14,ny*14),off(z,-ux*4,-uy*4)],(140,151,179))
  else:
   for i in range(6):
    aa=a+(i-2.5)*.40;vx,vy=math.cos(aa),math.sin(aa);nx,ny=-vy,vx;tip=off(z,vx*(26-abs(i-2.5)*2),vy*(26-abs(i-2.5)*2));mid=off(z,vx*15,vy*15);poly([z,off(mid,nx*5,ny*5),tip,off(mid,-nx*5,-ny*5)],(106,171,52));poly([z,off(mid,nx*3,ny*3),off(z,vx*18,vy*18),off(mid,-nx*3,-ny*3)],(222,83,42),False);line(z,tip,(65,96,45))
 # Head: angular face, visible far eye, horns, red forehead markings, layered bangs.
 P(h,[(-9,-6),(-7,-12),(1,-14),(9,-10),(12,-4),(10,4),(6,9),(1,10),(-5,6),(-8,1)],SK)
 P(h,[(-2,-9),(7,-8),(10,-4),(9,4),(5,8),(1,9),(-1,5)],HI,False)
 P(h,[(-8,-8),(-2,-11),(6,-10),(9,-6),(7,-3),(4,-5),(1,-3),(-3,-5),(-6,-3)],(155,46,64),False)
 for x in (-5,0,5):line(off(h,x,-9),off(h,x+1,-7),(109,38,54));line(off(h,x+1,-7),off(h,x-1,-5),(109,38,54))
 P(h,[(-9,-6),(-14,-9),(-11,-2),(-8,1)],SK);P(h,[(9,-7),(14,-10),(11,-2),(9,0)],SK)

 eye=EYES[form];P(h,[(-6,-3),(-1,-2),(-1,1),(-5,0)],OUT,False);P(h,[(3,-2),(9,-4),(8,0),(3,1)],OUT,False);line(off(h,-5,-1),off(h,-2,0),eye);line(off(h,4,-1),off(h,7,-2),eye);circle(off(h,6,-1),.6,WHITE)
 line(off(h,-6,-4),off(h,-1,-3),OUT);line(off(h,3,-3),off(h,9,-5),OUT);line(off(h,2,3),off(h,3,3),SH)
 if form=='aizetsu':line(off(h,1,6),off(h,6,6),SH)
 elif form=='sekido':line(off(h,1,6),off(h,6,5),OUT)
 else:line(off(h,0,5),off(h,3,7),OUT);line(off(h,3,7),off(h,7,4),OUT);line(off(h,2,6),off(h,5,6),WHITE)
 P(h,[(-12,-5),(-15,-12),(-11,-11),(-13,-19),(-6,-17),(-3,-22),(1,-18),(5,-21),(8,-17),(14,-18),(12,-12),(16,-10),(12,-6),(9,-9),(7,-13),(3,-9),(0,-13),(-4,-9),(-7,-13),(-9,-6)],HAIR)
 P(h,[(-12,-13),(-8,-16),(-4,-14),(-1,-18),(2,-15),(6,-18),(9,-14),(12,-15),(8,-12),(4,-13),(1,-11),(-3,-14),(-7,-11)],HL,False)
 P(h,[(-9,-8),(-12,-14),(-9,-21),(-5,-11),(-5,-8)],(171,145,119));P(h,[(5,-10),(9,-20),(11,-13),(10,-8)],(213,180,139));line(off(h,8,-17),off(h,9,-10),WHITE)
 return s

def path(s,p,c,k,w=2):
 if k<=.01:return
 pp=pts(p);pygame.draw.lines(s,rgba(c,65*k),False,pp,w+6);pygame.draw.lines(s,rgba(c,175*k),False,pp,w+2);pygame.draw.lines(s,rgba((251,250,255),240*k),False,pp,w)
def arc(s,x,y,rx,ry,a,span,c,k,w=2):
 path(s,[(x+rx*math.cos(a+span*i/40),y+ry*math.sin(a+span*i/40)) for i in range(41)],c,k,w)
def sparks(s,x,y,c,k,phase,n=14,r=55):
 for i in range(n):
  a=i*2.399+phase*.17;rr=r*(.15+.85*((i*.618+phase*.13)%1));px=x+rr*math.cos(a);py=y+rr*math.sin(a);path(s,[(px,py),(px+10*math.cos(a),py+10*math.sin(a))],c,k*.8,1)
def fx(s,x,y,d,form,style,k,phase,u,cost=0):
 if k<=.01:return
 c=COLORS[form];cy=y-53;px=x+d*55
 if style in ('team','duo','duo2'):style={'sekido':'pillars','aizetsu':'burst','karaku':'storm','urogi':'sonic'}[form]
 if style in ('bolt','pillars'):
  for i in range(4 if style=='pillars' else 1):
   xx=px+d*(i*47);top=y-150-(i%2)*30;points=[(xx+math.sin(j*3.9+phase+i)*13*(j%2),top+(y-top)*j/10) for j in range(11)];path(s,points,c,k,3);arc(s,xx,y-2,23+i*3,7,0,math.tau,c,k,2);sparks(s,xx,y-8,c,k,phase+i,8,35)
 elif style in ('wind','storm','sonic'):
  for i in range(5 if style=='storm' else 3):
   q=(phase*.25+i*.19)%1;cx=px+d*q*118;rx=22+q*35;ry=17+q*36;arc(s,cx,cy,rx if style!='sonic' else 10+q*20,ry,phase*.4+i*.75,math.tau if style=='sonic' else 4.5,c,k*(1-q*.6),2)
  sparks(s,px,cy,c,k,phase,20,70)
 elif style in ('burst','wave'):
  for i in range(3):
   xx=px+d*(i*55);yy=y-12 if style=='burst' else cy;arc(s,xx,yy,32+i*5,12 if style=='burst' else 24+i*4,-1,5,c,k,2)
   path(s,[(xx-22,yy),(xx+18,yy)],c,k,3);path(s,[(xx,yy-25),(xx,yy+14)],c,k,2);sparks(s,xx,yy,c,k,phase+i,12,42)
 elif style in ('arc','dash'):
  arc(s,px,cy,40,39,phase*.5-1.8,3.9,c,k,3);sparks(s,px,cy,c,k,phase)
 else:
  sparks(s,px,cy,c,k,phase,9,23);arc(s,px,cy,14,14,0,math.tau,c,k,1)
def tiny_base(s,x,y):
 # Decorative miniature original Hantengu, not a separate hitbox.
 x,y=round(x),round(y);pygame.draw.ellipse(s,(34,25,35),(x-8,y-6,16,6));pygame.draw.polygon(s,(117,23,37),[(x-7,y-3),(x-5,y-17),(x+4,y-17),(x+7,y-3)]);pygame.draw.circle(s,(122,77,64),(x,y-19),5);pygame.draw.circle(s,(119,68,51),(x,y-24),4);pygame.draw.line(s,GOLD,(x-4,y-13),(x-2,y-5),2);pygame.draw.line(s,(229,69,73),(x-2,y-19),(x+2,y-19),1)
def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='hantengu':return False
 from settings import GROUND_Y
 from player import phase_u
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;pos=(round(x-frame.get_width()/2),round(y-gy));m=f.move if f.state=='attack' else None
 if f.state not in ('ko','knockdown','thrown'):tiny_base(s,x-d*47,GROUND_Y)
 if not m or not spec(m.slot):s.blit(frame,pos);return True
 u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);k=p['ht_power'];style=p['ht_fx'];form=p['ht_form'];phase=p['ht_phase'];l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if style in ('team','duo','duo2'):
  l.fill((19,10,29,round(100*max(0,min(1,u*7,(1-u)*7)))));s.blit(l,(0,0));l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if style=='dash' or form=='urogi':
  for i in (3,2,1):
   ghost=frame.copy();ghost.set_alpha(round(k*(72-i*12)));s.blit(ghost,(pos[0]-d*i*14,pos[1]))
 s.blit(frame,pos);fx(l,x,y,d,form,style,k,phase,u,m.cost);s.blit(l,(0,0));return True

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
 k=max(0,1-age/max(.01,life));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);form=style.split('_')[-1];c=COLORS.get(form,(245,75,95));r=30 if heavy else 16;sparks(l,x,y,c,k,seed+age,15 if heavy else 8,r);arc(l,x,y,r,r,0,math.tau,c,k,2);s.blit(l,(0,0))

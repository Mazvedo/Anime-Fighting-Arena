"""Obanai: articulated three-quarter pixel art and original Wind Breathing arcade VFX."""
import math
import pygame
from renders.tokito_render import off,mix,unit,pts,rgba
OUT=(22,24,29); DARK=(19,20,35); UNI=(35,40,66); UH=(65,69,100)
SK=(232,184,151); SS=(178,126,105); SH=(255,217,184)
WHITE=(242,241,232); WS=(168,175,173); WH=(210,216,208)
VIOLET=(190,77,250); CORE=(249,232,255); DEEP=(87,36,135)

def blade(p,J):
 h=off(J['hf'],3,1); a=math.radians(p.get('sword_angle',-48)); v=(math.cos(a),math.sin(a)); return off(h,v[0]*5,v[1]*5),off(h,v[0]*43,v[1]*43)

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
 h,sh,hip=J['head'],J['sh'],J['hip'];power=pose.get('snake_power',0.);phase=pose.get('snake_phase',0.);flow=max(0,pose['lean'])*.27+power*5*math.sin(phase*2)
 # Long striped haori; stripes follow the cloth panels.
 cape=[off(sh,-11,-5),off(sh,10,-4),off(sh,14,4),off(hip,15-flow*.2,21),off(hip,3,19),off(hip,-5,20),off(hip,-20-flow,23),off(sh,-15-flow*.3,7)]
 poly(cape,WHITE)
 for j in range(5):
  t=j/5; top=mix(cape[0],cape[1],t); top2=mix(cape[0],cape[1],t+.09); bot=mix(cape[6],cape[3],t); bot2=mix(cape[6],cape[3],t+.09)
  poly([top,top2,bot2,bot],(39,43,48),False)
 line(mix(cape[6],cape[0],.10),mix(cape[3],cape[1],.10),(48,52,57),2)
 for k,sgn in [('b',-1),('f',1)]:
  hj,kn,an=J['hj'+k],J['k'+k],J['a'+k];hj=off(hj,sgn*2,0);kn=off(kn,sgn*2,0);an=off(an,sgn*2,0);cuff=mix(kn,an,.48)
  limb(hj,kn,6.8,9,DARK if k=='b' else UNI,UNI if k=='b' else UH);limb(kn,cuff,9,6.5,UNI,UH)
  q=quad(hj,kn,6.8,9);poly([q[0],mix(q[0],q[1],.50),mix(q[3],q[2],.31),q[3]],DARK,False)
  limb(cuff,an,4.6,3.5,WS,WHITE)
  for t in (.15,.35,.55,.75):
   a=mix(cuff,an,t);line(off(a,-3,1),off(a,3,-1),(126,139,140))
  P(an,[(-4,-2),(3,-2),(8,1),(8,4),(-5,4)],(39,45,75));line(off(an,-4,4),off(an,7,4),(153,165,157));line(off(an,-1,0),off(an,4,1),(83,88,125),2)
 # Outer coat panels remain visible over the trousers, not hidden by the legs.
 for top0,top1,bot0,bot1 in [(off(sh,-13,0),off(sh,-6,1),off(hip,-21-flow,22),off(hip,-10-flow*.5,24)),(off(sh,7,1),off(sh,12,4),off(hip,9,19),off(hip,16-flow*.25,21))]:
  poly([top0,top1,bot1,bot0],WHITE)
  for t in (.12,.58):
   poly([mix(top0,top1,t),mix(top0,top1,t+.23),mix(bot0,bot1,t+.23),mix(bot0,bot1,t)],(44,48,54),False)
  line(mix(bot0,top0,.16),mix(bot1,top1,.16),(45,48,54),2)
  line(mix(bot0,top0,.06),mix(bot1,top1,.06),(45,48,54),1)
 def arm(k):
  sx=4 if k=='f' else -5;root=off(sh,sx,0);e=off(J['e'+k],sx,1);hand=off(J['h'+k],sx-1 if k=='f' else sx,1);cuff=mix(root,e,.83)
  limb(root,cuff,5.2,8,WHITE,WH);q=quad(root,cuff,5.2,8)
  for t in (.12,.48,.8):
   poly([mix(q[0],q[1],t),mix(q[0],q[1],t+.15),mix(q[3],q[2],t+.15),mix(q[3],q[2],t)],(40,44,51),False)
  limb(cuff,e,8,5.1,WS,WHITE);limb(e,hand,3.6,2.8,SK,SH)
  P(hand,[(-3,-3),(2,-3),(3,-1),(2,3),(-2,3)],SK);line(off(hand,0,-2),off(hand,2,-1),SH)
 arm('b')
 poly([off(sh,-9,-4),off(sh,9,-4),off(hip,8,1),off(hip,-9,1)],UNI)
 # Closed dark collar and gold buttons, with two striped lapels.
 P(sh,[(-9,-5),(-4,-6),(-3,8),(-5,16),(-10,10)],WHITE)
 P(sh,[(5,-6),(10,-4),(10,14),(6,15),(4,4)],WHITE)
 line(off(sh,-7,-4),off(sh,-7,12),(45,48,53),2);line(off(sh,8,-3),off(sh,8,12),(45,48,53),2)
 P(sh,[(-3,-7),(3,-7),(4,-1),(-3,-1)],DARK)
 for yy in (2,8,14):P(sh,[(0,yy),(2,yy),(2,yy+2),(0,yy+2)],(187,143,57),False)
 P(hip,[(-9,-3),(8,-3),(8,2),(-9,2)],WHITE);P(hip,[(0,-3),(5,-3),(5,2),(0,2)],WS);line(off(hip,1,-2),off(hip,4,-2),(255,255,255));line(off(hip,1,0),off(hip,4,0),OUT)
 arm('f')
 # Black bob, layered fringe and a compact three-quarter face.
 P(h,[(-10,-10),(-7,-15),(2,-17),(9,-13),(11,-6),(10,7),(13,12),(6,11),(2,8),(-5,11),(-12,9),(-10,2),(-13,-2)],(31,28,39))
 P(h,[(-7,-8),(-3,-11),(4,-10),(8,-6),(9,-1),(7,4),(4,7),(0,8),(-5,5),(-7,0)],SK)
 P(h,[(-7,-7),(-4,-8),(-4,1),(-1,7),(-5,5),(-7,0)],SS,False)
 P(h,[(1,-8),(6,-6),(8,-2),(7,4),(3,6),(1,5)],SH,False)
 # Unequal eye widths maintain the three-quarter turn.
 P(h,[(-4,-3),(0,-4),(2,-1),(0,1),(-4,1)],OUT);P(h,[(3,-3),(7,-4),(8,-2),(7,0),(3,0)],OUT)
 P(h,[(-3,-2),(0,-3),(1,-1),(0,0),(-3,0)],WHITE,False);P(h,[(4,-2),(7,-3),(7,-1),(4,-1)],WHITE,False)
 line(off(h,-1,-2),off(h,-1,0),(213,165,46));line(off(h,0,-2),off(h,0,-1),(153,104,30));line(off(h,6,-3),off(h,6,-1),(75,183,177));line(off(h,7,-2),off(h,7,-1),(32,116,129))
 # Bandage conceals lower face without changing its outline.
 P(h,[(-6,1),(0,2),(8,0),(8,4),(4,7),(0,8),(-5,5)],(236,234,227))
 line(off(h,-5,2),off(h,5,5),(155,155,158));line(off(h,-4,5),off(h,7,2),(171,171,174))
 P(h,[(-10,-10),(-6,-15),(2,-16),(8,-13),(10,-7),(7,-4),(5,-10),(4,-5),(2,-2),(1,-9),(-1,-5),(-3,-3),(-3,-11),(-6,-5),(-8,3),(-11,7)],(37,33,44))
 for q in [[(-8,-12),(-5,-13),(-7,-5)],[(-1,-14),(1,-13),(-1,-7)],[(5,-13),(7,-11),(6,-7)]]:P(h,q,(70,65,78),False)
 # Kaburamaru coils around neck and lifts its head beside the hair.
 neck=[off(sh,-10,-4),off(sh,-6,0),off(sh,1,1),off(sh,8,-2),off(sh,11,-7),off(h,13,-4),off(h,15,-9),off(h,14,-14),off(h,10,-16)]
 for i in range(len(neck)-1):line(neck[i],neck[i+1],OUT,5)
 for i in range(len(neck)-1):line(neck[i],neck[i+1],(229,230,231),3)
 for i in range(1,len(neck)-1):line(off(neck[i],-1,1),off(neck[i],1,0),(165,172,180))
 P(neck[-1],[(-3,-3),(1,-3),(4,-1),(3,2),(0,3),(-3,1)],(245,244,241));line(off(neck[-1],2,0),off(neck[-1],2,0),(172,58,72))
 a,z=blade(pose,J);ux,uy=unit(a,z);nx,ny=-uy,ux;hand=off(J['hf'],3,1)
 line(off(hand,-ux*8,-uy*8),a,(50,34,78),4)
 for j in range(3):
  q=off(hand,-ux*(j*3+1),-uy*(j*3+1));line(off(q,nx,ny),off(q,-nx,-ny),WHITE)
 line(off(a,nx*4,ny*4),off(a,-nx*4,-ny*4),(181,147,64),3)
 path=[off(mix(a,z,i/24),nx*2.3*math.sin(i/24*math.pi*4),ny*2.3*math.sin(i/24*math.pi*4)) for i in range(25)]
 for i in range(24):line(path[i],path[i+1],OUT,4)
 for i in range(24):line(path[i],path[i+1],(185,170,220),2)
 for i in range(24):line(off(path[i],nx,ny),off(path[i+1],nx,ny),WHITE)
 return s

def arc(l,x,y,d,rx,ry,a,span,k,width=5,col=VIOLET):
 if k<=.01:return
 outer=[];inner=[];mid=[]
 for i in range(49):
  t=i/48;q=a+span*t;th=width*math.sin(math.pi*t)**.75;px=x+d*rx*math.cos(q);py=y+ry*math.sin(q);mid.append((px,py));outer.append((px+d*th*math.cos(q),py+th*math.sin(q)));inner.append((px-d*th*.5*math.cos(q),py-th*.5*math.sin(q)))
 pygame.draw.polygon(l,rgba(col,180*k),pts(outer+inner[::-1]));pygame.draw.lines(l,rgba(CORE,245*k),False,pts(mid),max(1,width//3))

def ribbon(l,x,y,d,phase,k,length=150,amp=25,offset=0):
 if k<=.01:return []
 path=[(x+d*length*t,y+amp*math.sin(t*math.pi*2.6+phase+offset)) for t in [i/64 for i in range(65)]]
 for width,col,alpha in [(17,DEEP,75),(11,VIOLET,160),(4,CORE,230)]:
  pygame.draw.lines(l,rgba(col,alpha*k),False,pts(path),width)
 return path

def serpent(l,path,k,thick=15):
 if not path:return
 for width,col in [(thick+5,(60,36,95)),(thick,(159,155,190)),(max(2,thick-5),(242,239,250))]:pygame.draw.lines(l,rgba(col,245*k),False,pts(path),width)
 for i in range(5,len(path)-3,5):
  a=path[i];b=path[i+1];ux,uy=unit(a,b);pygame.draw.line(l,rgba((145,135,175),180*k),pts([off(a,-uy*thick*.36,ux*thick*.36),off(a,uy*thick*.36,-ux*thick*.36)])[0],pts([off(a,uy*thick*.36,-ux*thick*.36)])[0],1)
 h=path[-1];ux,uy=unit(path[-5],h);nx,ny=-uy,ux
 def H(a,b):return off(h,ux*a+nx*b,uy*a+ny*b)
 pygame.draw.polygon(l,rgba((220,215,239),255*k),pts([H(-12,-thick*.6),H(2,-thick*.65),H(12,-thick*.35),H(15,0),H(8,thick*.5),H(-10,thick*.6)]))
 pygame.draw.line(l,rgba((60,29,83),250*k),pts([H(2,thick*.28)])[0],pts([H(12,0)])[0],2)
 pygame.draw.circle(l,rgba((224,174,65),250*k),pts([H(4,-thick*.27)])[0],max(2,thick//6))

def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='obanai':return False
 from settings import GROUND_Y
 from characters.obanai import animation,spec
 from player import phase_u
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;m=f.move if f.state=='attack' else None;pos=(round(x-frame.get_width()/2),round(y-gy))
 if not m or not spec(m.slot):s.blit(frame,pos);return True
 u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);k=p['snake_power'];phase=p['snake_phase'];style=p['snake_style'];w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA)
 if style=='final':
  fade=min(1,u*8,(1-u)*7);l.fill((15,4,29,round(180*fade)))
  for i in range(22):
   a=i*math.tau/22+phase*.035;pygame.draw.line(l,rgba(VIOLET,90*fade),(round(x+math.cos(a)*80),round(y-55+math.sin(a)*70)),(round(x+math.cos(a)*w),round(y-55+math.sin(a)*w)),2)
  s.blit(l,(0,0));l=pygame.Surface((w,h),pygame.SRCALPHA)
 if style in ('dash','final') and k>.05:
  for i in (3,2,1):g=frame.copy();g.set_alpha(round(k*(90-i*20)));s.blit(g,(pos[0]-d*i*16,pos[1]+int(math.sin(phase+i)*5)))
 s.blit(frame,pos)
 if k<=.03:return True
 if style in ('cut','dash','rise','claws'):
  for i in range(3 if style=='claws' else 1):
   ribbon(l,x+d*12,y-48-i*13,d,phase*1.3+i*.8,k,115+i*13,35 if style=='rise' else 17)
  arc(l,x+d*22,y-46,d,56,52 if style=='rise' else 31,-2.1+phase*.4,3.3,k,7)
 if style in ('ring','dance','final','wall'):
  for i in range(5 if style in ('final','wall') else 3):arc(l,x+d*(25+i*11),y-48-i*4,d,44+i*13,23+i*8,phase*.55+i*1.6,4.6,k*(1-i*.06),7+i%2*3)
 if style in ('wall','final'):
  path=ribbon(l,x+d*5,y-65,d,phase*.42,k,220 if style=='final' else 170,48 if style=='final' else 31)
  serpent(l,path,k,25 if style=='final' else 13)
  if style=='final':serpent(l,ribbon(l,x-d*35,y-56,d,phase*.35+2.3,k*.85,260,67),k*.85,19)
 if style=='dash':
  for i in range(6):pygame.draw.line(l,rgba(CORE,130*k),(round(x-d*(40+i*12)),round(y-16-i*11)),(round(x+d*60),round(y-20-i*11)),1+i%2)
 for i in range(14):
  a=i*2.399+phase*.8;r=13+i*3;px=x+d*45+math.cos(a)*r;py=y-45+math.sin(a)*r
  pygame.draw.line(l,rgba(VIOLET,200*k),(round(px),round(py)),(round(px+math.cos(a)*9),round(py+math.sin(a)*9)),1+i%2)
 s.blit(l,(0,0));return True

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
 k=max(0,1-age/max(.01,life));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=(40 if heavy else 21)*(1.25-.25*k)
 for i in range(12 if heavy else 7):
  a=i*2.399+seed*.17;v=(math.cos(a),math.sin(a));pygame.draw.line(l,rgba(VIOLET,210*k),(round(x+v[0]*r*.18),round(y+v[1]*r*.18)),(round(x+v[0]*r),round(y+v[1]*r)),3 if heavy else 2);pygame.draw.line(l,rgba(CORE,235*k),(round(x),round(y)),(round(x+v[0]*r*.7),round(y+v[1]*r*.7)),1)
 arc(l,x,y,direction,r,r*.75,age*7,5.2,k,6);pygame.draw.circle(l,rgba(CORE,235*k),(round(x),round(y)),max(1,round(5*k)));s.blit(l,(0,0))

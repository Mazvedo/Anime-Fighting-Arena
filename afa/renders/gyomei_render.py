"""Gyomei: original pixel rig and abstract arcade Stone Breathing effects."""
import math
import pygame
from renders.tokito_render import off,mix,unit,pts,rgba
OUT=(25,21,29); UNI=(36,35,40); UD=(20,21,26); UH=(63,61,68)
OL=(151,143,52); OS=(91,86,34); OH=(190,178,74)
SK=(224,170,125); SS=(163,109,80); SH=(250,200,150)
WHITE=(237,235,229); WS=(163,163,171); RED=(163,37,59)
GOLD=(255,197,55); CORE=(255,250,211); STEEL=(94,92,104)

def weapon(p,J):
    power=p.get('stone_power',0.);phase=p.get('stone_phase',0.);a=math.radians(p.get('sword_angle',35)); h=off(J['hf'],6,1); hb=off(J['hb'],-6,1)
    reach=18+65*power; tip=off(h,math.cos(a)*reach,math.sin(a)*reach)
    ax=off(hb,math.cos(a-math.radians(63))*17,math.sin(a-math.radians(63))*17)
    path=[mix(ax,h,i/16) for i in range(17)]
    path=[off(q,0,7*math.sin(i*math.pi/16)) for i,q in enumerate(path)]
    path += [off(mix(h,tip,i/20),-math.sin(a)*math.sin(i*math.pi/20)*power*12*math.cos(phase),math.cos(a)*math.sin(i*math.pi/20)*power*12*math.cos(phase)) for i in range(1,21)]
    return h,hb,ax,tip,path

def sprite(rig,pose,scale,canvas,anchor,J,extent):
 b=rig.get('scale',1.);S=scale;dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-44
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
 def limb(a,z,w1,w2,c,hi):
  q=quad(a,z,w1,w2);poly(q,c);poly([q[0],mix(q[0],q[1],.27),mix(q[3],q[2],.27),q[3]],hi,False)
 def bead(p,r=2.1):
  circle(p,r+0.5,OUT);circle(p,r,WHITE);circle(p,r*.71,RED);circle(off(p,-.45,-.55),r*.29,(255,212,210))
 h,sh,hip=J['head'],J['sh'],J['hip'];power=pose.get('stone_power',0.);phase=pose.get('stone_phase',0.);flow=max(0,pose['lean'])*.24+power*5*math.sin(phase*2)
 prayer=pose.get('prayer',0)>0.5
 # Thick haori silhouette and angular folds behind the articulated body.
 cape=[off(sh,-16,-5),off(sh,13,-4),off(sh,18,4),off(hip,20-flow*.2,22),off(hip,8,20),off(hip,-7,19),off(hip,-22-flow,23),off(sh,-20-flow*.35,9)]
 poly(cape,OL);poly([cape[0],off(sh,-10,-2),off(hip,-14-flow,16),cape[6],cape[7]],OH,False)
 poly([off(sh,-13,2),off(hip,-5,5),off(hip,-10-flow,18),off(hip,-16-flow,18)],OS,False)
 poly([off(sh,13,0),off(hip,15,7),off(hip,20-flow*.2,22),off(hip,10,18)],OS,False)
 # Wide charcoal trousers, white wraps, sandals.
 for k,sgn in [('b',-1),('f',1)]:
  hj,kn,an=J['hj'+k],J['k'+k],J['a'+k];hj=off(hj,sgn*4,0);kn=off(kn,sgn*3,0);an=off(an,sgn*3,0);cuff=mix(kn,an,.43)
  limb(hj,kn,8,10,UD if k=='b' else UNI,UNI if k=='b' else UH);limb(kn,cuff,10,7,UNI,UH)
  q=quad(hj,kn,8,10);poly([q[0],mix(q[0],q[1],.49),mix(q[3],q[2],.33),q[3]],UD,False)
  limb(cuff,an,5,4,WS,WHITE)
  for t in (.17,.38,.58,.79):
   q=mix(cuff,an,t);line(off(q,-4,1),off(q,4,-1),(120,119,133))
  P(an,[(-5,-2),(3,-2),(8,1),(8,4),(-5,4)],SK);line(off(an,-5,4),off(an,8,4),(107,91,72),2);line(off(an,-3,-1),off(an,5,2),(48,43,43),2);line(off(an,2,-1),off(an,0,2),(48,43,43),2)
 # Broad uniform, collar, two embroidered white strips.
 poly([off(sh,-14,-4),off(sh,13,-4),off(sh,12,8),off(hip,9,2),off(hip,-11,2),off(sh,-15,8)],UNI)
 poly([off(sh,-9,-3),off(sh,1,5),off(hip,-7,-2),off(sh,-12,9)],UH,False)
 P(sh,[(-7,-6),(7,-6),(7,1),(1,9),(-5,1)],WHITE);P(sh,[(-4,-4),(4,-4),(0,5)],SK);P(sh,[(-5,0),(1,7),(5,0),(3,10),(0,13),(-5,6)],(65,46,87),False)
 for i in range(2):circle(mix(sh,hip,.58+.24*i),1.3,(225,176,58))
 P(hip,[(-12,-3),(11,-3),(11,2),(-12,2)],WHITE);P(hip,[(0,-3),(6,-3),(6,2),(0,2)],WS);line(off(hip,1,-2),off(hip,5,-2),(255,255,255));line(off(hip,1,0),off(hip,4,0),OUT)
 for side in (-1,1):
  a=off(sh,side*10,-5);z=off(hip,side*13-flow*.20,17)
  limb(a,z,3.0,3.2,WHITE,(255,255,252))
  for i in range(5):
   q=mix(a,z,.17+i*.16);line(off(q,-1.8,-1),off(q,1.6,-1),OUT);line(off(q,-.4,-2),off(q,-.4,2),OUT);line(off(q,-1.7,1),off(q,1.5,2 if i%2 else 0),OUT)
 # Thick forearms and cuffs; prayer hands meet at chest when resting.
 for k,side in [('b',-1),('f',1)]:
  root=off(sh,side*10,1);el=off(J['e'+k],side*7,1);hand=off(J['h'+k],side*6,1)
  if prayer:el=off(sh,side*13,17);hand=off(sh,side*2+1,9)
  cuff=mix(root,el,.82);limb(root,cuff,6,7,UNI,UH);limb(cuff,el,7,6,WHITE,WS);limb(el,hand,5.7,3.5,SK,SH)
  q=mix(el,hand,.30);r=mix(el,hand,.75);line(off(q,side*2,0),off(r,side*1,0),SS)
  if prayer:P(hand,[(-2,-8),(1,-9),(3,-5),(3,3),(-3,3),(-3,-3)],SK);line(off(hand,0,-7),off(hand,0,1),SS)
  else:P(hand,[(-4,-3),(3,-4),(5,-1),(4,4),(-3,4)],SK)
  for i in range(3):bead(off(hand,-3+i*3,4),1.65)
 # Face, strong jaw and distinctly white pupil-less eyes in three-quarter perspective.
 P(h,[(-8,-8),(-4,-11),(4,-11),(8,-7),(9,-1),(8,3),(5,7),(3,9),(-1,9),(-5,6),(-7,1)],SK)
 P(h,[(-7,-6),(-4,-9),(-3,0),(-2,6),(0,8),(-5,6),(-7,1)],SS,False)
 P(h,[(0,-9),(5,-9),(7,-5),(8,1),(5,6),(2,8),(0,7)],SH,False)
 P(h,[(-9,-2),(-10,-5),(-8,-6),(-6,-4),(-7,1)],SK);line(off(h,-8,-4),off(h,-7,-1),SS)
 # Layered spikes, highlights and forehead scar.
 P(h,[(-11,-5),(-14,-10),(-10,-11),(-14,-16),(-8,-15),(-7,-20),(-3,-17),(0,-22),(4,-18),(8,-21),(8,-16),(14,-17),(11,-12),(14,-10),(10,-6),(8,-10),(5,-8),(2,-10),(-2,-8),(-5,-10),(-8,-5)],(23,23,29))
 for x,y in [(-10,-15),(-6,-17),(-1,-19),(5,-17),(10,-13)]:P(h,[(x,y),(x+4,y+4),(x+2,y+7)],(58,55,60),False)
 line(off(h,-5,-7),off(h,7,-6),SS)
 for i in range(6):line(off(h,-4+i*2,-8+(i%2)),off(h,-3+i*2,-6+(i%2)),(136,83,62))
 P(h,[(-5,-4),(0,-3),(1,-1),(-4,-1)],OUT);P(h,[(2.5,-3),(7.5,-4),(7,-1),(3.5,0)],OUT)
 P(h,[(-4,-3),(0,-2),(0,0),(-3,-1)],WHITE,False);P(h,[(3.5,-2),(6.5,-3),(6,-1),(3.5,0)],WHITE,False)
 line(off(h,-5,-5),off(h,0,-4),OUT,2);line(off(h,2.5,-4),off(h,7.5,-6),OUT,2)
 line(off(h,2.3,0),off(h,4.3,3),SS);line(off(h,4.3,3),off(h,2.3,3),SS);line(off(h,-1.1,5),off(h,3.9,5),(91,54,48))
 for i in range(7):bead(off(sh,-9+i*3, -5+3*math.sin(i*math.pi/6)),2.25)
 if not prayer:
  hand,hb,ax,tip,path=weapon(pose,J)
  # Stylized chain links; curve follows the current pose, not a static image.
  for i in range(1,len(path)):
   a,z=path[i-1],path[i];line(a,z,OUT,4);line(a,z,STEEL,2)
   if i%2==0:line(off(a,0,-1),off(z,0,-1),(195,192,203))
  a=math.radians(pose.get('sword_angle',35)-63);v=(math.cos(a),math.sin(a));n=(-v[1],v[0]);shaft=off(hb,v[0]*17,v[1]*17)
  line(hb,shaft,OUT,5);line(hb,shaft,(90,70,58),3)
  poly([off(shaft,-v[0]*5,-v[1]*5),off(shaft,n[0]*10,n[1]*10),off(shaft,v[0]*7+n[0]*11,v[1]*7+n[1]*11),off(shaft,v[0]*10+n[0]*4,v[1]*10+n[1]*4),off(shaft,v[0]*6,v[1]*6)],STEEL)
  line(off(shaft,n[0]*10,n[1]*10),off(shaft,v[0]*7+n[0]*11,v[1]*7+n[1]*11),WHITE,2)
  for i in range(8):
   a=i*math.tau/8+phase*.3;P(tip,[(5*math.cos(a-.35),5*math.sin(a-.35)),(10*math.cos(a),10*math.sin(a)),(5*math.cos(a+.35),5*math.sin(a+.35))],STEEL)
  circle(tip,7.2,OUT);circle(tip,6.3,STEEL);circle(off(tip,-2,-2),3.1,(147,145,158));circle(off(tip,-2.5,-3),1.3,(218,215,221))
 return s

def arc(l,x,y,d,rx,ry,a,span,k,width=5,col=GOLD):
 if k<=.01:return
 outer=[];inner=[];mid=[]
 for i in range(40):
  t=i/39;q=a+span*t;th=width*math.sin(math.pi*t);px=x+d*rx*math.cos(q);py=y+ry*math.sin(q);mid.append((px,py));outer.append((px+d*th*math.cos(q),py+th*math.sin(q)));inner.append((px-d*th*.4*math.cos(q),py-th*.4*math.sin(q)))
 pygame.draw.polygon(l,rgba(col,175*k),pts(outer+inner[::-1]));pygame.draw.lines(l,rgba(CORE,245*k),False,pts(mid),max(1,width//3))

def rocks(l,x,y,d,phase,k,large=False):
 for i in range(15 if large else 8):
  t=i/14;px=x+d*(12+i*8);py=y-abs(math.sin(phase*.9+i*1.7))*(14+i*4)*k;r=3+i%5
  pygame.draw.polygon(l,rgba((117,100,82),210*k),pts([(px-r,py+3),(px-r*.7,py-r),(px+r*.4,py-r*1.3),(px+r,py+1),(px,py+r)]));pygame.draw.line(l,rgba((219,194,147),220*k),(round(px-r*.7),round(py-r)),(round(px+r*.4),round(py-r*1.3)),2)
 for i in range(7):
  px=x+d*(i*14-20);pygame.draw.circle(l,rgba((195,176,143),55*k),(round(px),round(y-4-i%3*3)),int(9+i%4*3))

def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='gyomei':return False
 from settings import GROUND_Y
 from characters.gyomei import animation,spec
 from player import phase_u
 from sprites import skeleton,full,_extent
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;m=f.move if f.state=='attack' else None;pos=(round(x-frame.get_width()/2),round(y-gy))
 if not m or not spec(m.slot):s.blit(frame,pos);return True
 u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);k=p['stone_power'];phase=p['stone_phase'];style=p['stone_style'];w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA)
 if style=='final':
  fade=min(1,u*9,(1-u)*8);l.fill((20,12,8,round(185*fade)))
  for i in range(6):arc(l,x,y-55,d,35+i*13,30+i*8,phase*.2+i,4.4,fade*.55,4)
  s.blit(l,(0,0));l=pygame.Surface((w,h),pygame.SRCALPHA)
 if style=='dash' and k>.05:
  for i in (3,2,1):g=frame.copy();g.set_alpha(round(k*(75-i*15)));s.blit(g,(pos[0]-d*i*18,pos[1]))
 s.blit(frame,pos)
 if k<=.03:return True
 if style in ('ring','storm','final'):
  for i in range(6 if style=='final' else 4):arc(l,x+d*30,y-52,d,48+i*13,26+i*10,phase*.9+i*1.25,3.8,k*(1-i*.085),7+i%2*2)
 if style=='final':
  for i in range(3):arc(l,x+d*55,y-48,d,70+i*17,42+i*10,-phase*.55+i*2.1,4.8,k*.85,10,(255,119,25))
 if style=='slam' or style=='final':
  rocks(l,x+d*38,y, d,phase,k,style=='final');arc(l,x+d*50,y-12,d,62,15,phase*.5,5.7,k,9)
 if style in ('rise','cut','dash','slam'):
  arc(l,x+d*25,y-55,d,58,55 if style=='rise' or style=='slam' else 29,-1.7+phase*.5,3.4,k,7)
 if style=='dash':
  for i in range(6):pygame.draw.line(l,rgba(CORE,155*k),(round(x-d*(55+i*9)),round(y-23-i*10)),(round(x+d*60),round(y-25-i*10)),1+i%2)
 # Gold-white arcs follow the physical chain from the same pose.
 J=skeleton(full(p));b=f.data.rig['scale'];dy=-_extent(J)*b if p['ground'] else -44
 tip=weapon(p,J)[3];tx=x+d*tip[0]*b;ty=y+dy+tip[1]*b
 for i in range(9):
  a=i*2.399+phase;r=8+i*4;pygame.draw.line(l,rgba(GOLD,190*k),(round(tx+math.cos(a)*r*.45),round(ty+math.sin(a)*r*.45)),(round(tx+math.cos(a)*r),round(ty+math.sin(a)*r)),2)
 s.blit(l,(0,0));return True

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
 k=max(0,1-age/max(.01,life));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=(42 if heavy else 23)*(1.25-.25*k)
 for i in range(13 if heavy else 8):
  a=i*2.399+seed*.17;v=(math.cos(a),math.sin(a));pygame.draw.line(l,rgba((255,153,35),210*k),(round(x+v[0]*r*.25),round(y+v[1]*r*.25)),(round(x+v[0]*r),round(y+v[1]*r)),3 if heavy else 2);pygame.draw.line(l,rgba(CORE,235*k),(round(x),round(y)),(round(x+v[0]*r*.77),round(y+v[1]*r*.77)),1)
 arc(l,x,y,direction,r,r*.75,age*7,5.6,k,5);pygame.draw.circle(l,rgba(CORE,240*k),(round(x),round(y)),max(1,round(7*k)))
 if 'slam' in style or 'final' in style:rocks(l,x,y+22,direction,age*20,k,heavy)
 s.blit(l,(0,0))

"""Kokushibo: original articulated pixel sprite and lunar effects for the arcade engine."""
import math
import pygame
from renders.tokito_render import off,mix,unit,pts,rgba
OUT=(21,13,30); DARK=(20,18,31); UNI=(34,31,49); UH=(55,52,76)
SK=(232,221,218); SS=(172,151,163); SH=(249,237,229)
RED=(112,65,171); RHI=(146,92,208); RSH=(45,26,83)
WHITE=(241,235,221); GOLD=(221,175,68); FIRE=(255,87,20); HOT=(255,192,43); CORE=(255,247,207)

def blade(p,J):
 h=off(J['hf'],3,1);a=math.radians(p.get('sword_angle',-27));v=(math.cos(a),math.sin(a));return off(h,v[0]*5,v[1]*5),off(h,v[0]*(54+18*p.get("moon_power",0)),v[1]*(54+18*p.get("moon_power",0)))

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
 h,sh,hip=J['head'],J['sh'],J['hip'];power=pose.get('moon_power',0.);phase=pose.get('moon_phase',0.);flow=max(0,pose['lean'])*.35+power*6*math.sin(phase*1.4)
 # Long layered wine-black hair; broad moving locks behind head and shoulders.
 P(h,[(-12,-12),(-15,-19),(-8,-17),(-4,-22),(0,-19),(7,-20),(11,-15),(15,-17),(12,-10),(17,-6),(12,-4),(15,3),(10,4),(15,12),(9,10),(14,19),(6,16),(2,24),(-3,16),(-9,26),(-11-flow*.4,18),(-21-flow,27),(-17-flow*.6,17),(-27-flow,22),(-22-flow,10),(-30-flow,13),(-23-flow,2),(-25-flow,-5),(-18,-7),(-20,-14)],(32,16,33))
 for q in [[(-12,-12),(-19-flow*.5,-6),(-26-flow,10),(-18-flow*.5,3)], [(-10,-5),(-15-flow*.4,12),(-24-flow,24),(-15-flow*.4,17)], [(-5,-15),(-3,-20),(3,-17),(-1,-12)],[(9,-12),(13,-7),(9,-5),(11,4)],[(7,6),(13,17),(8,14),(3,18)]]:P(h,q,(102,33,69),False)
 for k,sgn in [('b',-1),('f',1)]:
  hj,kn,an=J['hj'+k],J['k'+k],J['a'+k];hj=off(hj,sgn*1,0);kn=off(kn,sgn*1,0);an=off(an,sgn*1,0);cuff=mix(kn,an,.96)
  limb(hj,kn,8.5,11.8,DARK if k=='b' else UNI,UNI if k=='b' else UH);limb(kn,cuff,11.8,12,UNI,UH)
  q=quad(hj,cuff,7.6,9);poly([q[0],mix(q[0],q[1],.4),mix(q[3],q[2],.3),q[3]],DARK,False)
  limb(cuff,an,4.4,3.6,(188,186,188),WHITE)
  P(an,[(-4,-2),(3,-2),(8,1),(8,4),(-5,4)],WHITE);line(off(an,-4,4),off(an,7,4),(136,91,63));line(off(an,-2,0),off(an,3,2),(44,119,165),2);line(off(an,5,-1),off(an,3,2),(44,119,165),2)
 # Geometric violet kimono; polygons are tied to the articulated garment.
 def fabric(a,z,w1,w2,back=False):
  q=quad(a,z,w1,w2);poly(q,RSH if back else RED)
  def uv(u,v):return mix(mix(q[0],q[1],u),mix(q[3],q[2],u),v)
  for cell in [[(.0,.10),(.37,.04),(.63,.32),(.39,.57),(.0,.47)],[(.63,.32),(1.,.21),(1.,.63),(.72,.72),(.39,.57)],[(.0,.77),(.37,.67),(.65,.88),(.51,1.),(.0,1.)]]:
   poly([uv(u,v) for u,v in cell],(28,17,54),False)
  line(uv(.06,.03),uv(.06,.94),RHI)
 def arm(k):
  sx=5 if k=='f' else -6;root=off(sh,sx,0);el=off(J['e'+k],sx,1);hand=off(J['h'+k],sx-1 if k=='f' else sx,1)
  fabric(root,el,6.8,10.2,k=='b');fabric(el,mix(el,hand,.76),10.2,8.5,k=='b');limb(mix(el,hand,.78),hand,3.4,2.8,SK,SH)
  P(hand,[(-3,-3),(2,-3),(3,-1),(2,3),(-2,3)],SK);line(off(hand,0,-2),off(hand,2,-1),SS)
 arm('b')
 fabric(off(sh,0,-4),off(hip,0,-1),11.5,10.3)
 # Crossed inner collar over patterned fabric.
 P(sh,[(-6,-7),(-2,-7),(4,3),(9,-6),(11,-3),(4,11),(-1,7)],WHITE)
 P(sh,[(-8,-4),(-4,-5),(5,8),(4,11),(1,12)],RHI)
 P(sh,[(9,-5),(12,-3),(5,12),(2,12)],RED)
 P(hip,[(-9,-3),(9,-3),(9,1),(-9,2)],WHITE);P(hip,[(0,-2),(4,-1),(6,6),(1,3),(-4,7),(-3,1)],WHITE);line(off(hip,-8,0),off(hip,8,0),(173,166,166))
 # Black scabbard at rear hip, visible behind the sword hand.
 line(off(hip,-4,-1),off(hip,-21-flow*.15,21),OUT,5);line(off(hip,-4,-1),off(hip,-21-flow*.15,21),(158,82,107),3);line(off(hip,-20-flow*.15,20),off(hip,-21-flow*.15,21),GOLD,3)
 arm('f')
 # Six separate eyes, 3/4 proportions: far column visibly narrower.
 P(h,[(-10,-10),(-6,-15),(3,-16),(10,-11),(12,-5),(11,4),(7,11),(3,12),(-3,9),(-8,5),(-10,0)],SK)
 P(h,[(-10,-9),(-6,-10),(-6,4),(-2,9),(-8,5),(-10,0)],SS,False)
 P(h,[(1,-13),(8,-10),(10,-4),(9,5),(6,9),(2,8)],SH,False)
 # Forehead and cheek markings, away from the eye interiors.
 P(h,[(-1,-14),(2,-14),(1,-11),(4,-12),(5,-9),(3,-8),(2,-10),(0,-9)],(157,37,44),False)
 P(h,[(-8,4),(-6,4),(-7,6),(-5,7),(-4,9),(-6,9),(-8,7)],(157,37,44),False)
 # Lowered eyes with mirrored, gently sloping upper and lower lids.
 for yy in (-8,-3,2):
  for xx,w,tilt in [(-3.4,3.5,.32),(6.7,2.5,-.40)]:
   def eye(q,c):
    P(h,[(xx+x,yy+y+tilt*x) for x,y in q],c,False)
   eye([(-w-.7,-1.25),(-w*.35,-1.65),(w+.15,-.65),(w+.1,.75),(.1,1.8),(-w*.65,1.15)],OUT)
   eye([(-w+.15,-.65),(-w*.25,-.85),(w-.45,-.25),(w-.6,.4),(.1,1.05),(-w*.6,.65)],(193,43,46))
   # Compact circular golden iris, with a dark centre and no protruding highlight.
   center=T(off(h,xx+.1,yy+.05));radius=max(1,round(S*b*.80))
   pygame.draw.circle(s,(255,194,54),center,radius)
   line(off(h,xx+.1,yy+.05),off(h,xx+.1,yy+.05),(145,48,36))

 line(off(h,5,5),off(h,6,6),SS);line(off(h,3,8),off(h,7,8),(112,72,82))
 # Spiked front locks frame all six eyes instead of covering them.
 P(h,[(-12,-9),(-12,-15),(-6,-19),(-8,-21),(-1,-18),(5,-20),(10,-16),(16,-17),(12,-10),(15,-7),(10,-8),(9,-13),(4,-15),(0,-13),(-3,-15),(-6,-12),(-8,-5),(-10,3),(-13,8),(-12,0)],(32,16,33))
 for q in [[(-11,-14),(-6,-18),(-2,-17),(-7,-14)],[(-1,-18),(5,-19),(10,-15),(4,-16)],[(12,-15),(13,-11),(10,-10)], [(-10,-8),(-9,-5),(-12,3)]]:P(h,q,(114,37,76),False)
 a,z=blade(pose,J);ux,uy=unit(a,z);nx,ny=-uy,ux;hand=off(J['hf'],3,1)
 line(off(hand,-ux*11,-uy*11),a,(48,95,49),4)
 for j in range(3):
  q=off(hand,-ux*(j*3+1),-uy*(j*3+1));line(off(q,nx,ny),off(q,-nx,-ny),(214,161,57))
 line(off(a,nx*4,ny*4),off(a,-nx*4,-ny*4),GOLD,3)
 # Stylized rose blade with oval gold/red motifs.
 line(a,z,OUT,6);line(a,z,(150,66,94),4);line(off(a,nx*1.6,ny*1.6),off(z,nx*1.6,ny*1.6),(249,180,181),1)
 for j in range(1,8):
  q=mix(a,z,j/9);line(off(q,-ux*1.4,-uy*1.4),off(q,ux*1.4,uy*1.4),(75,29,56),3);line(q,q,(247,183,66))
 line(off(z,-ux*3,-uy*3),z,WHITE)
 return s

PALETTES={
 'red':((115,12,35),(238,39,32),(255,153,43),(255,249,210)),
 'violet':((73,19,122),(176,48,238),(255,135,248),(255,230,255)),
 'cyan':((30,57,143),(46,182,237),(147,244,255),(242,250,255)),
}
def arc(l,x,y,d,rx,ry,a,span,k,width=9,palette='red'):
 if k<=.01:return
 for thick,col,alpha in zip((width*1.7,width,width*.58,width*.23),PALETTES[palette],(90,220,245,255)):
  outer=[];inner=[]
  for i in range(45):
   t=i/44;q=a+span*t;th=thick*math.sin(math.pi*t)**.65*(.88+.12*math.sin(t*43));px=x+d*rx*math.cos(q);py=y+ry*math.sin(q);outer.append((px+d*th*math.cos(q),py+th*math.sin(q)));inner.append((px-d*th*.55*math.cos(q),py-th*.55*math.sin(q)))
  pygame.draw.polygon(l,rgba(col,alpha*k),pts(outer+inner[::-1]))

def moon(l,x,y,d,r,a,k,palette='cyan'):
 # Filled crescent silhouette, no opaque cutout: works over any arena.
 if k<=.01:return
 ca,sa=math.cos(a),math.sin(a)
 def tr(u,v):return (x+d*r*(u*ca-v*sa),y+r*(u*sa+v*ca))
 for size,col,alpha in [(1.16,PALETTES[palette][0],95),(1.,PALETTES[palette][1],235),(.84,PALETTES[palette][2],245),(.66,PALETTES[palette][3],255)]:
  outer=[tr(size*math.cos(q),size*math.sin(q)) for q in [math.pi*.25+i*math.pi*1.5/28 for i in range(29)]]
  inner=[tr(size*(.70*math.cos(q)+.50),size*.98*math.sin(q)) for q in [math.pi*1.75-i*math.pi*1.5/28 for i in range(29)]]
  pygame.draw.polygon(l,rgba(col,alpha*k),pts(outer+inner))

def burst(l,x,y,k,phase,r=38):
 for j,col in enumerate(PALETTES['red']):
  rj=r*(1-j*.22);p=[]
  for i in range(32):
   a=i*math.tau/32+phase*.13;rr=rj*(1 if i%2==0 else .46);p.append((x+rr*math.cos(a),y+rr*math.sin(a)))
  pygame.draw.polygon(l,rgba(col,(130+40*j)*k),pts(p))
 for i in range(7):
  a=i*2.399+phase*.2;px=x+math.cos(a)*r*1.2;py=y+math.sin(a)*r*1.2;pygame.draw.line(l,rgba((255,218,133),220*k),(round(x),round(y)),(round(px),round(py)),1)

def fighter_layer(s,f,frame,cam,gy):
 if f.data.id!='kokushibo':return False
 from settings import GROUND_Y
 from characters.kokushibo import animation,spec
 from player import phase_u
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;m=f.move if f.state=='attack' else None;pos=(round(x-frame.get_width()/2),round(y-gy));w,h=s.get_size()
 if not m or not spec(m.slot):s.blit(frame,pos);return True
 u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);k=p['moon_power'];phase=p['moon_phase'];style=p['moon_style'];l=pygame.Surface((w,h),pygame.SRCALPHA)
 if style=='final':
  fade=max(0,min(1,u*8,(1-u)*8));l.fill((14,3,15,round(220*fade)))
  for i in range(23):
   yy=(i*23+int(phase*3))%h;pygame.draw.line(l,rgba((225,30,45),100*fade),(0,yy),(w,yy),1+i%4)
  s.blit(l,(0,0));l=pygame.Surface((w,h),pygame.SRCALPHA)
  if u<1/3:arc(l,x,y-8,d,44,13,0,math.tau,fade,6,'red');s.blit(l,(0,0));l=pygame.Surface((w,h),pygame.SRCALPHA)
 if style in ('dash','final') and k>.05:
  for i in (3,2,1):g=frame.copy();g.set_alpha(round(k*(105-i*23)));s.blit(g,(pos[0]-d*i*16,pos[1]))
 s.blit(frame,pos)
 if k<=.02:return True
 mode=style
 if style=='final':mode=('cut','ring','ray','pillar','flare','dragon')[min(5,int(phase*6/max(1,spec(m.slot)[2])))]
 palette='red' if m.cost<25 or mode=='dash' else 'violet' if mode in ('ring','dance','rise') else 'cyan'
 if mode in ('cut','rise','dash','dance'):
  for i in range(2 if mode=='dance' else 1):arc(l,x+d*30,y-54,d,75+i*12,72 if mode=='rise' else 36,-2.6+phase*.53+i*1.7,3.65,k,10 if mode=='cut' else 13,palette)
 if mode in ('ring','flare'):
  for i in range(3):arc(l,x+d*(25+i*19),y-49,d,65+i*18,27+i*19,phase*.48+i*1.4,5.5,k*(1-i*.12),12+i*2,palette)
 if mode in ('ray','dragon'):
  for i in range(5):
   px=x+d*(42+i*29);py=y-55-28*math.sin(i*.9+phase*.3);arc(l,px,py,d,34+i*3,43+i*6,-2.3+phase*.12,3.8,k,9,'violet' if i%2 else 'cyan');moon(l,px+10*d,py-15,d,13+i*2,phase*.2,k,'cyan')
 if mode in ('pillar','flare'):
  for i in range(4):
   px=x+d*(45+i*38);height=50+25*i;arc(l,px,y-48,d,28+i*6,height,-2.2+phase*.12,4.5,k,12,'red');burst(l,px,y-12-height*.4,k,phase+i,26+i*5)
   for j in range(4):
    xx=px+(j-1.5)*13;yy=y-3-((phase*9+j*17)%37);pygame.draw.polygon(l,rgba((125,104,119),175*k),pts([(xx-5,yy),(xx-3,yy-8),(xx+5,yy-5),(xx+7,yy+2)]))
 # Small free-floating crescent blades around the large trails; phase changes each rehit.
 n=4 if m.cost==0 else 8 if m.cost<75 else 13
 for i in range(n):
  a=i*2.399+phase*.31;rr=32+i*5;px=x+d*(58+math.cos(a)*rr);py=y-55+math.sin(a)*rr*.73
  moon(l,px,py,d,6+i%4*2,a+.4,k*(.7+.3*math.sin(i+phase)**2),'cyan' if i%3==0 and m.cost else palette)
 if style=='final' and phase>spec(m.slot)[2]*.82:
  for i in range(5):burst(l,x+d*(45+i*30),y-35-i*8,k,phase+i,38+i*6)
  arc(l,x+d*70,y-65,d,145,90,phase*.07,5.8,k,19,'red')
 for i in range(15):
  a=i*2.399+phase*.2;r=15+i*4;px=x+d*53+math.cos(a)*r;py=y-48+math.sin(a)*r;pygame.draw.line(l,rgba(PALETTES[palette][2],175*k),(round(px),round(py)),(round(px+math.cos(a)*9),round(py+math.sin(a)*9)),1+i%2)
 s.blit(l,(0,0));return True

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
 k=max(0,1-age/max(.01,life));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=(38 if heavy else 21)*(1.25-.25*k)
 burst(l,x,y,k,seed*.1,r*.8);moon(l,x+direction*r*.7,y-10,direction,r*.55,age*8,k,'cyan' if heavy else 'red');arc(l,x,y,direction,r,r*.75,age*7,4.8,k,5,'red');s.blit(l,(0,0))

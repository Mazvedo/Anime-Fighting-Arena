"""Procedural Infinity Castle art. No reference-image pixels are used.
Run with Pillow and numpy to regenerate the independent stage textures.
Coordinates are composed around the central 640x360 camera."""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
import random, math, json
ROOT=Path(__file__).parent
H=360
rng=random.Random(8173)

def shade(c,k): return tuple(max(0,min(255,round(v*k))) for v in c[:3])
def mix(a,b,t): return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def p2(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def uv(q,u,v): return p2(p2(q[0],q[1],u),p2(q[3],q[2],u),v)
class Layer:
 def __init__(self,w):
  self.w=w;self.o=(w-640)//2;self.im=Image.new('RGBA',(w,H));self.d=ImageDraw.Draw(self.im);self.lamps=[]
 def pt(self,p): return (round(p[0]+self.o),round(p[1]))
 def poly(self,q,c,edge=None): self.d.polygon([self.pt(p) for p in q],fill=c,outline=edge)
 def line(self,q,c,w=1): self.d.line([self.pt(p) for p in q],fill=c,width=w)
 def rect(self,x,y,w,h,c,edge=None): self.poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c,edge)
 def ellipse(self,x,y,rx,ry,c,edge=None): self.d.ellipse((x+self.o-rx,y-ry,x+self.o+rx,y+ry),fill=c,outline=edge)
 def lamp(self,x,y,s=1,top=None): self.lamps.append((x,y,s,top))
 def finish(self,name,grain=1.5):
  # Low-amplitude grain adds material variation without smoothing pixel edges.
  a=np.array(self.im); gen=np.random.default_rng(92+self.w); n=gen.integers(-int(grain),int(grain)+1,size=a.shape[:2]); rgb=np.clip(a[:,:,:3].astype(int)+n[:,:,None],0,255); a[:,:,:3]=rgb
  # Atmospheric perspective: distant rooms converge toward a warm, low-contrast haze.
  if name in ('far','mid','near'):
   yy,xx=np.mgrid[:H,:self.w]; center=np.exp(-((xx-self.w/2)/170)**2-((yy-180)/180)**2)
   if name=='far': fog=.20+.22*center; tone=np.array([116,100,82]); a[:,:,:3]=np.clip(a[:,:,:3]*(1-fog[:,:,None])+tone*fog[:,:,None],0,255)
   elif name=='mid': fog=.08+.20*center; tone=np.array([125,106,85]); a[:,:,:3]=np.clip(a[:,:,:3]*(1-fog[:,:,None])+tone*fog[:,:,None],0,255)
   else:
    # Contact shadows and overhead falloff leave the nearest timbers darker.
    falloff=.86+.13*np.exp(-((yy-170)/160)**2); a[:,:,:3]=np.clip(a[:,:,:3]*falloff[:,:,None],0,255)
  self.im=Image.fromarray(a);self.d=ImageDraw.Draw(self.im)
  for x,y,s,top in self.lamps:
   r=round(24*s+5); gx,gy=np.meshgrid(np.arange(-r,r+1),np.arange(-r,r+1)); dist=(gx*gx+gy*gy)/(max(1,r*r)); alpha=(np.maximum(0,1-dist)**3*77).astype('uint8'); g=np.zeros((2*r+1,2*r+1,4),dtype='uint8');g[:,:,:3]=(255,182,83);g[:,:,3]=alpha
   self.im.alpha_composite(Image.fromarray(g),(round(x+self.o-r),round(y-r)))
   if top is not None:self.line([(x,top),(x,y-6*s)],(60,45,31),max(1,round(s)))
   self.ellipse(x,y,4.7*s,7*s,(119,75,38));self.ellipse(x,y,3.6*s,6*s,(244,172,76));self.ellipse(x-.5*s,y,2.5*s,5.5*s,(255,213,135));self.line([(x,y-5*s),(x,y+5*s)],(255,232,175),1); self.line([(x-2*s,y-6*s),(x+2*s,y-6*s)],(102,63,34)); self.line([(x-2*s,y+6*s),(x+2*s,y+6*s)],(110,70,38))
  self.im.save(ROOT/f'infinity_{name}.png')
  return [[round(x+self.o),round(y),s] for x,y,s,_ in self.lamps]

# Framed, projected panels; grid follows the perspective of the walls.
def wall(L,q,k=1,cols=5,rows=3,kind='shoji'):
 wood=shade((91,66,45),k); edge=shade((39,29,22),k); hi=shade((136,101,69),k)
 L.poly(q,wood,edge)
 for j in range(rows):
  for i in range(cols):
   u0=(i+.08)/cols;u1=(i+.92)/cols;v0=(j+.10)/rows;v1=(j+.90)/rows
   # broad architectural bays and small paper lattice windows
   cell=[uv(q,u0,v0),uv(q,u1,v0),uv(q,u1,v1),uv(q,u0,v1)]
   if kind=='shoji':
    c=shade((180+rng.randrange(-12,12),162+rng.randrange(-8,8),126),k)
    L.poly(cell,c,edge)
    for g in (1/3,2/3): L.line([uv(cell,g,0),uv(cell,g,1)],shade((105,83,59),k))
    for g in (1/3,2/3): L.line([uv(cell,0,g),uv(cell,1,g)],shade((105,83,59),k))
   else:L.poly(cell,shade((146,122,91),k),edge)
 L.line([q[0],q[1]],hi,2);L.line([q[3],q[2]],edge,2)
 for i in range(cols+1):
  u=i/cols;L.line([uv(q,u,0),uv(q,u,1)],edge,2)

def beam(L,a,b,w,k=1):
 # projected solid timber with bright edge and dark lower plane
 dx,dy=b[0]-a[0],b[1]-a[1];l=max(1,math.hypot(dx,dy)); nx=-dy/l*w/2;ny=dx/l*w/2
 q=[(a[0]+nx,a[1]+ny),(b[0]+nx,b[1]+ny),(b[0]-nx,b[1]-ny),(a[0]-nx,a[1]-ny)]
 L.poly(q,shade((84,59,42),k),shade((36,26,21),k));L.line([q[3],q[2]],shade((130,91,59),k));L.line([q[0],q[1]],shade((48,35,27),k),2)
 for z in (.22,.44,.67,.82):
  L.line([uv(q,0,z),uv(q,1,z)],shade((95,68,48),k))

def deck(L,a,b,depth=8,thick=6,k=1,rail=True):
 # a,b front edge, projected rear edge toward vanishing point
 backa=p2(a,(320,166),depth/100);backb=p2(b,(320,166),depth/100)
 L.poly([backa,backb,b,a],shade((139,111,71),k),shade((55,39,29),k))
 L.poly([a,b,(b[0],b[1]+thick),(a[0],a[1]+thick)],shade((70,49,35),k),shade((35,27,22),k))
 L.line([a,b],shade((144,100,66),k),2)
 for i in range(1,max(3,round(abs(b[0]-a[0])/13))):
  n=max(3,round(abs(b[0]-a[0])/13)); x,y=p2(a,b,i/n);L.line([(x,y+2),(x,y+thick-1)],shade((43,31,24),k))
 if rail:
  n=max(3,round(abs(b[0]-a[0])/12));rh=max(5,round(thick*1.5));L.line([(a[0],a[1]-rh),(b[0],b[1]-rh)],shade((72,50,36),k),2);L.line([(a[0],a[1]-rh+4),(b[0],b[1]-rh+4)],shade((115,80,53),k))
  for i in range(n+1):
   x,y=p2(a,b,i/n);L.line([(x,y),(x,y-rh)],shade((72,51,37),k),2)

def room(L,x,y,w,h,dep,k=1,rail=True):
 # front + visible receding side, with floor and overhanging eave
 direction=1 if x+w/2<320 else -1;dx=dep*direction;dy=-abs(dep)*.23
 side_x=x+w if direction>0 else x
 side=[(side_x,y),(side_x+dx,y+dy),(side_x+dx,y+h+dy),(side_x,y+h)]
 wall(L,side,k*.67,max(1,round(abs(dep)/18)),2)
 wall(L,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],k,max(2,round(w/23)),max(1,round(h/20)))
 deck(L,(x-4,y+h+2),(x+w+4,y+h+2),8,max(4,round(h*.12)),k,rail)
 beam(L,(x-5,y-2),(x+w+5,y-2),5,k)
 L.poly([(side_x,y-4),(side_x+dx,y+dy-4),(side_x+dx,y+dy),(side_x,y)],shade((54,43,35),k))

def stair(L,a,b,w=13,k=1):
 # treads, stringers, posts, handrail; b is elevated landing
 q=[a,(a[0]+w,a[1]),(b[0]+w,b[1]),b];L.poly(q,shade((72,48,35),k),shade((39,29,23),k))
 n=max(5,round(abs(a[1]-b[1])/4))
 for i in range(n+1):
  x,y=p2(a,b,i/n);L.line([(x,y),(x+w,y)],shade((139,100,65),k),1);L.line([(x,y+1),(x+w,y+1)],shade((48,34,25),k))
 for shift in (0,w):
  L.line([(a[0]+shift,a[1]),(b[0]+shift,b[1])],shade((46,32,25),k),2)
  L.line([(a[0]+shift,a[1]-9),(b[0]+shift,b[1]-9)],shade((104,72,47),k),2)
  for i in range(0,n+1,2):
   x,y=p2(a,b,i/n);L.line([(x+shift,y),(x+shift,y-9)],shade((72,49,35),k))

# Far opaque atmosphere, brightest at the distant vanishing point.
S=Layer(704);yy,xx=np.mgrid[:H,:S.w];r=((xx-S.w/2)/330)**2+((yy-178)/230)**2; light=np.exp(-r*1.3); a=np.zeros((H,S.w,4),dtype=np.uint8)
for j,(v,b) in enumerate(zip((38,29,24),(93,78,62))):a[:,:,j]=np.clip(v+b*light*.65,0,255)
a[:,:,3]=255;S.im=Image.fromarray(a);S.d=ImageDraw.Draw(S.im);S.finish('sky',2)
# Deep vertical shaft with many smaller floors, less contrast and warmer haze.
F=Layer(800)
for row in range(8):
 y=-28+row*44
 for x in range(-90+(row%2)*19,750,65):
  if 285<x<345 and row in (2,3,5):continue
  room(F,x,y,52,31,9,.62,True)
  if rng.random()<.35:F.lamp(x+26,y+12,.36)
for a,b in [((240,155),(283,124)),((360,199),(400,165)),((275,260),(312,224)),((355,301),(405,265)),((180,75),(225,43))]:stair(F,a,b,8,.66)
# transparent warm mist gently flattens contrast in the deepest floors
mist=Image.new('RGBA',F.im.size,(128,111,90,55));F.im=Image.alpha_composite(F.im,mist);F.d=ImageDraw.Draw(F.im); fl=F.finish('far',1)
# Mid-level rooms receding on either side, below the hanging platform too.
M=Layer(1024)
for x,y,w,h,dep,k in [(88,-28,112,49,45,.68),(440,-26,112,49,45,.68),(172,41,105,55,27,.78),(363,40,104,54,28,.78),(219,111,61,40,16,.70),(360,112,66,41,14,.73),(145,158,71,42,24,.83),(422,157,72,44,24,.81),(235,170,60,28,12,.66),(348,173,55,30,12,.66),(158,234,95,55,27,.68),(387,236,95,55,28,.67),(244,263,68,42,15,.62),(337,266,67,42,16,.61)]:room(M,x,y,w,h,dep,k)
for a,b,w,k in [((174,184),(226,141),15,.83),((391,144),(447,189),15,.83),((281,171),(309,150),10,.7),((339,150),(366,172),10,.7),((174,277),(221,229),15,.76),((405,278),(456,233),15,.76)]:stair(M,a,b,w,k)
for a,b,w,k in [((100,95),(540,95),8,.8),((195,138),(445,138),6,.76),((230,196),(410,196),5,.72),((188,254),(452,254),7,.65),((279,-15),(279,258),6,.77),((362,-15),(362,260),6,.73)]:beam(M,a,b,w,k)
for x,y,s in [(164,57,.65),(244,52,.64),(395,56,.65),(463,84,.65),(209,152,.55),(379,151,.55),(300,165,.36),(338,179,.37),(235,243,.55),(407,246,.55),(184,282,.5),(451,278,.5)]:M.lamp(x,y,s)
ml=M.finish('mid',2)
# Near layer: side wings with diagonal perspective; keep the central shaft open.
N=Layer(1184)
# Outlying rooms make the whole scrolling arena architectural rather than blank.
for x in (-270,-155,685,800):
 for y in (-12,80,175,240):room(N,x,y,104,62,26,.84)
# Side corridors: projecting walls taper into the central distance.
for side in (0,1):
 def mirror(p):return (640-p[0],p[1]) if side else p
 def Q(q):return [mirror(p) for p in q]
 for top,bottom in [(-22,53),(66,126),(145,207),(226,277)]:
  q=Q([(-30,top),(186,top+(166-top)*.42),(186,bottom+(166-bottom)*.42),(-30,bottom)])
  wall(N,q,.94,7,3 if bottom-top>63 else 2)
  a,b=Q([(-35,bottom),(192,bottom+(166-bottom)*.42)])
  deck(N,a,b,8,9,.97,top<130)
 # distinct projecting corner rooms and roofline below the balcony
 x=105 if not side else 439; room(N,x,64,96,53,34,.98)
 x=5 if not side else 512;room(N,x,149,123,57,41,1.0,False)
 roof=Q([(-18,136),(110,147),(170,165),(125,158),(0,153)])
 N.poly(roof,(62,60,48),(32,29,24));
 for i in range(0,15):
  u=i/15;N.line([p2(roof[0],roof[1],u),p2(roof[-1],roof[-2],u)],(86,80,63))
 a,b=Q([(70,206),(132,160)]);stair(N,a,b,16 if not side else -16,.98)
 a,b=Q([(151,201),(201,156)]);stair(N,a,b,14 if not side else -14,.87)
 # walkways frame the dark shaft and connect to the central platform
 a,b=Q([(-40,224),(230,210)]);deck(N,a,b,14,11,1.0,False)
 a,b=Q([(-40,265),(140,253)]);deck(N,a,b,8,8,.88,True)
 for x,y,s in [(25,154,1.0),(105,162,.83),(164,175,.68),(119,93,.88),(60,49,.8),(173,233,.75),(64,240,.76)]:
  x,y=mirror((x,y));N.lamp(x,y,s,y-20*s)
# Upper structural beams: strong vanishing diagonals and crossbeam.
for a,b,w,k in [((149,-20),(288,150),21,1.0),((491,-20),(352,150),21,1.0),((18,37),(622,37),17,1.0),((188,102),(452,102),9,.9),((210,26),(210,211),9,.9),((421,26),(421,211),10,.9)]:beam(N,a,b,w,k)
for x,y,s in [(164,48,.75),(243,55,.8),(395,52,.8),(485,49,.78),(211,108,1.0),(504,112,1.0),(562,91,.85),(616,66,1.1)]:N.lamp(x,y,s,0 if y<80 else y-28)
# Hanging tatami platform centered in the frame, suspended by four ropes.
q=[(248,203),(387,203),(412,216),(225,216)];N.poly(q,(156,133,85),(49,34,26))
for i in range(1,6):N.line([p2(q[0],q[1],i/6),p2(q[3],q[2],i/6)],(88,83,54))
N.line([p2(q[0],q[3],.52),p2(q[1],q[2],.52)],(86,78,51));deck(N,q[3],q[2],0,9,1,False)
for x in (234,402):
 N.line([(x,29),(x,214)],(52,39,29),2);N.line([(x+1,29),(x+1,214)],(135,106,73))
 for y in range(32,212,6):N.line([(x-1,y),(x+2,y+1)],(109,81,54))
# Biwa on a small cushion, behind the combat plane.
N.ellipse(320,207,10,2,(64,43,58));N.ellipse(319,202,4,7,(171,119,57),(67,43,27));N.line([(320,197),(328,184)],(116,76,40),2);N.line([(327,184),(331,186)],(75,49,32),2);N.line([(320,203),(328,186)],(223,186,109))
nl=N.finish('near',2)
# Combat platform: unobstructed from one world edge to the other; feet at y316.
G=Layer(1280);G.rect(-320,264,1280,96,(125,100,64));
# Tatami mats extend into the scrolling margins.
for x in range(-320,960,92):
 G.rect(x,265,91,57,(151,132,87),(69,68,44))
 for y in range(267,321,2):G.line([(x+2,y),(x+89,y)],(159+(y%4)*3,139,93))
 G.line([(x,265),(x,322)],(70,77,50),3)
G.line([(-320,285),(960,285)],(84,87,54),2)
# planks fan out toward the viewer
q=[(151,264),(489,264),(610,322),(30,322)];G.poly(q,(132,91,58),(65,44,31))
for i in range(29):
 a=i/29;b=(i+1)/29; qp=[p2(q[0],q[1],a),p2(q[0],q[1],b),p2(q[3],q[2],b),p2(q[3],q[2],a)]
 c=shade((145,101,65),rng.uniform(.82,1.12));G.poly(qp,c);G.line([qp[0],qp[3]],(70,46,31));G.line([p2(qp[0],qp[1],.15),p2(qp[3],qp[2],.15)],shade(c,1.17))
 for z in range(3):
  u=rng.uniform(.2,.85);v=rng.uniform(.04,.9);v2=min(.98,v+rng.uniform(.1,.45));G.line([uv(qp,u,v),uv(qp,u,v2)],shade(c,.84))
 v=rng.uniform(.22,.85);G.line([uv(qp,0,v),uv(qp,1,v)],shade(c,.65))
# trim, visible front fascia and structural supports
G.rect(-320,322,1280,8,(83,57,38),(39,28,22));G.line([(-320,322),(960,322)],(176,125,79),2)
G.rect(-320,330,1280,30,(54,38,28))
for x in range(-320,961,49):
 G.rect(x+4,333,42,27,(76,51,34),(37,27,22));G.line([(x+6,334),(x+6,359)],(112,77,47))
G.line([(-320,264),(960,264)],(83,58,39),2)
# pools of amber light on the wood and tatami, softly blended, not solid circles
arr=np.array(G.im); yy,xx=np.mgrid[:H,:G.w]; luminous=np.zeros((H,G.w))
for x in [-210,40,145,320,495,600,850]:luminous+=np.exp(-((xx-(x+G.o))/58)**2-((yy-280)/26)**2)*.15
luminous=np.minimum(luminous,.29)*(arr[:,:,3]>0);arr[:,:,:3]=np.clip(arr[:,:,:3].astype(float)*(1+luminous[:,:,None])+luminous[:,:,None]*np.array([42,22,0]),0,255).astype('uint8');G.im=Image.fromarray(arr);G.d=ImageDraw.Draw(G.im);G.finish('ground',2)
# small transparent additive-style sprite, used only at actual lamp locations
r=20;yy,xx=np.mgrid[-r:r+1,-r:r+1];a=np.zeros((2*r+1,2*r+1,4),np.uint8);a[:,:,:3]=(255,199,112);a[:,:,3]=(np.maximum(0,1-(xx*xx+yy*yy)/r**2)**3*42).astype('uint8');Image.fromarray(a).save(ROOT/'infinity_glow.png')
(ROOT/'infinity_lamps.json').write_text(json.dumps({'far':fl,'mid':ml,'near':nl}))

def preview(cam=320,t=0):
 im=Image.new('RGBA',(640,H),(0,0,0,255));glow=Image.open(ROOT/'infinity_glow.png')
 for name,factor,lamps in [('sky',.10,[]),('far',.25,fl),('mid',.60,ml),('near',.85,nl),('ground',1,[])]:
  layer=Image.open(ROOT/f'infinity_{name}.png');offset=max(0,min(layer.width-640,int(cam*factor)));im.alpha_composite(layer.crop((offset,0,offset+640,H)))
  for j,(x,y,s) in enumerate(lamps):
   size=max(7,round(41*s));g=glow.resize((size,size),Image.Resampling.NEAREST);g.putalpha(g.getchannel('A').point(lambda v:round(v*(.65+.25*math.sin(t*1.7+j*2.4)))));im.alpha_composite(g,(x-offset-size//2,y-size//2))
 return im.convert('RGB')
if __name__=='__main__':
 import sys
 if len(sys.argv)>1:preview().resize((1280,720),Image.Resampling.NEAREST).save(sys.argv[1])

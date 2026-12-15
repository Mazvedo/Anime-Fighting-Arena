"""Original, deterministic Shibuya pixel-art layers. No photographic input.
Run with Pillow to regenerate the shipped PNG layers; game only needs pygame.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import random, math
OUT=Path(__file__).parent
H=360; W=1280; FAR=800; MID=1056
rng=random.Random(814)
def mix(a,b,t): return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def lerp(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def rect(d,box,c): d.rectangle(tuple(map(int,box)),fill=c)
def poly(d,pts,c): d.polygon([(round(x),round(y)) for x,y in pts],fill=c)
def line(d,pts,c,w=1): d.line([(round(x),round(y)) for x,y in pts],fill=c,width=w)
def grad(d,x0,y0,x1,y1,a,b):
 for y in range(max(0,y0),y1+1): rect(d,(x0,y,x1,y),mix(a,b,(y-y0)/max(1,y1-y0)))
def save(im,name): im.save(OUT/f'shibuya_{name}.png')
# Dark navy sky, light pollution and low clouds.
im=Image.new('RGB',(640,H)); d=ImageDraw.Draw(im)
grad(d,0,0,639,359,(9,16,32),(54,75,88))
for k in range(24):
 x=rng.randrange(-100,640); y=rng.randrange(8,140); w=rng.randrange(70,200); h=rng.randrange(3,12)
 c=mix((15,28,43),(32,46,60),y/150)
 poly(d,[(x,y+h),(x+12,y+3),(x+w*.4,y),(x+w*.8,y+2),(x+w,y+h)],c)
save(im,'sky')
# Distant skyline with tiny windows and rooftop antennas.
im=Image.new('RGBA',(FAR,H));d=ImageDraw.Draw(im)
for z in range(2):
 x=-20
 while x<FAR:
  w=rng.randrange(24,67); top=rng.randrange(51,162) if z==0 else rng.randrange(95,191); base=257
  c=(25+z*9,37+z*9,52+z*10)
  rect(d,(x,top,x+w,base),c);rect(d,(x+w-5,top,x+w,base),(20+z*7,30+z*8,44+z*8));rect(d,(x+3,top-4,x+w-7,top),c)
  if rng.random()<.35:line(d,[(x+w//2,top-15),(x+w//2,top)],(58,70,83));rect(d,(x+w//2,top-15,x+w//2+1,top-14),(146,65,68))
  for yy in range(top+9,245,9):
   for xx in range(x+5,x+w-6,7):
    if rng.random()<.31:rect(d,(xx,yy,xx+2,yy+2),rng.choice([(60,87,103),(98,116,119),(132,121,86),(52,105,119)]))
  x+=w+rng.randrange(3,12)
save(im,'far')
# City geometry in world space: streets and near buildings share the same
# camera offset, so road mouths cannot slide away from their sidewalks.
MID=W
im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
# Four branching avenues, each with its own perspective vanishing point.
roads=[(112,78,155),(429,366,494),(795,733,862),(1134,1078,1198)]
for y in range(212,278):
 rect(d,(0,y,W-1,y),mix((46,59,68),(70,78,80),(y-212)/66))
for vp,l,r in roads:
 poly(d,[(vp-5,207),(vp+5,207),(r+14,273),(l-14,273)],(37,48,58))
 for k in (0,1):
  edge=l if k==0 else r
  poly(d,[(vp,207),(vp+(-3 if k==0 else 3),208),(edge+(-12 if k==0 else 12),273),(edge,273)],(103,110,108))
  line(d,[(vp,210),(edge,273)],(151,150,133))
 for j in range(5):
  a=(j/5)**1.6; b=((j+.45)/5)**1.6
  ya=212+59*a;yb=212+59*b;wa=1+2*a;wb=1+2*b
  poly(d,[(vp-wa,ya),(vp+wa,ya),(vp+wb,yb),(vp-wb,yb)],(119,119,109))
# Generic perspective face: local coordinates map to a four-point wall.
def uv(q,u,v): return lerp(lerp(q[0],q[1],u),lerp(q[3],q[2],u),v)
def patch(q,u0,v0,u1,v1,c): poly(d,[uv(q,u0,v0),uv(q,u1,v0),uv(q,u1,v1),uv(q,u0,v1)],c)
def face(q,tone,cols,rows,side=False,glass=False):
 poly(d,q,tone)
 for j in range(rows):
  v0=.055+j*.78/rows; v1=v0+.57/rows
  patch(q,.025,v0-.008,.975,v1+.01,mix(tone,(13,23,37),.56))
  for i in range(cols):
   a=(i+.18)/cols; b=(i+.83)/cols
   col=rng.choice([(34,57,72),(43,76,91),(70,95,105),(118,111,88),(181,152,103),(30,48,66)])
   if side: col=mix(col,tone,.32)
   patch(q,a,v0,b,v1,col)
   if rng.random()<.75:patch(q,a,v0,b,v0+.008,mix(col,(157,193,194),.38))
   if not glass and rng.random()<.45:patch(q,(a+b)/2,v0,(a+b)/2+.012,v1,mix(col,(19,28,40),.45))
  patch(q,0,v1+.012,1,v1+.026,mix(tone,(12,23,35),.43))
 # shop fronts along the street-level plane
 patch(q,.01,.84,.99,.975,mix(tone,(13,28,38),.49))
 for i in range(cols):
  a=(i+.12)/cols;b=(i+.87)/cols
  col=rng.choice([(193,167,110),(151,137,100),(95,140,148),(217,189,130),(82,112,125)])
  if side:col=mix(col,tone,.40)
  patch(q,a,.875,b,.968,col);patch(q,a,.88,b,.894,mix(col,(255,242,194),.55));patch(q,(a+b)*.5,.896,(a+b)*.5+.013,.97,(52,61,66))
 patch(q,0,.83,1,.855,mix(tone,(142,152,146),.35));patch(q,0,.98,1,1,(24,35,44))
 line(d,[q[0],q[1]],mix(tone,(160,175,181),.37),2)
 line(d,[q[1],q[2]],mix(tone,(14,24,37),.48),2)
# Signs follow the plane of the facade, including on receding walls.
def board(q,u0,v0,u1,v1,c,kind='text'):
 patch(q,u0-.014,v0-.009,u1+.014,v1+.009,mix(c,(16,27,43),.55));patch(q,u0,v0,u1,v1,c)
 hi=mix(c,(255,251,226),.76); lo=mix(c,(12,28,58),.28)
 if kind=='screen':
  for j in range(10):patch(q,u0+.012,v0+(v1-v0)*j/10,u1-.012,v0+(v1-v0)*(j+1)/10,mix(hi,lo,j/11))
  poly(d,[uv(q,u0,v1*.65+v0*.35),uv(q,u0+(u1-u0)*.38,v0),uv(q,u0+(u1-u0)*.62,v0),uv(q,u0+(u1-u0)*.28,v1)],mix(c,(255,202,144),.65))
  poly(d,[uv(q,u0+(u1-u0)*.58,v1),uv(q,u1,v0),uv(q,u1,v1)],mix(c,(166,218,247),.65))
 else:
  n=5 if kind=='vertical' else 1; m=1 if kind=='vertical' else 5
  for j in range(n):
   for i in range(m):
    a=u0+(u1-u0)*(i+.18)/m;b=u0+(u1-u0)*(i+.8)/m
    v=v0+(v1-v0)*(j+.18)/n;h=(v1-v0)*.6/n
    glyph=(i+j+int(u0*100)+int(v0*100))%5
    patch(q,a,v,b,v+h*.2,hi)
    if glyph in (0,2,4):patch(q,a,v,a+(b-a)*.25,v+h,hi)
    if glyph in (1,2,3):patch(q,b-(b-a)*.25,v,b,v+h,hi)
    if glyph!=3:patch(q,a,v+h*.65,b,v+h*.85,hi)
    if glyph in (1,4):patch(q,(a+b)*.5,v,(a+b)*.5+(b-a)*.2,v+h,hi)
# Place progressively larger buildings along both edges of each avenue.
for vp,l,r in roads:
 for side in (-1,1):
  for dep in (0.16,.31,.49,.70):
   edge=vp+((l if side<0 else r)-vp)*dep; base=211+61*dep
   ww=13+36*dep; hh=25+92*dep+rng.randrange(8,30)
   x=edge-ww if side<0 else edge
   q=[(x,base-hh),(x+ww,base-hh+3),(x+ww,base),(x,base)]
   tone=mix((49,69,80),rng.choice([(83,76,82),(67,89,104),(95,87,82)]),dep)
   face(q,tone,2,max(3,int(hh/15)),side=True)
   board(q,.64,.20,.89,.69,rng.choice([(138,70,83),(52,130,161),(142,121,71),(62,132,112)]),'vertical')
# Main blocks face the crossing. Each side wall converges toward the street
# vanishing point, with floors/windows scaled along the receding wall.
def building(x0,x1,top,base,side,vp,tone,kind,signs):
 q=[(x0,top+3),(x1,top),(x1,base),(x0,base)]
 edge=x1 if side>0 else x0; k=.42
 xb=lerp((edge,0),(vp,0),k)[0];yb=base+(210-base)*k; yt=top+(210-top)*k
 a=q[1] if side>0 else q[0];b=q[2] if side>0 else q[3]
 sq=[a,(xb,yt),(xb,yb),b] if side>0 else [(xb,yt),a,b,(xb,yb)]
 face(sq,mix(tone,(12,27,42),.38),max(2,int(abs(xb-edge)/14)),max(4,int((base-top)/18)),True,kind=='glass')
 face(q,tone,max(3,int((x1-x0)/13)),max(4,int((base-top)/18)),False,kind=='glass')
 for u,v,U,V,c,typ in signs:board(q,u,v,U,V,c,typ)
 board(sq,.26,.22,.60,.61,rng.choice([(177,77,82),(58,155,174),(182,129,68)]),'vertical')
 # roof lip and structural edge
 line(d,[q[0],q[1]],mix(tone,(172,183,181),.3),2)
 line(d,[sq[0],sq[1]],mix(tone,(172,183,181),.22),2)
 return q
# Near architecture drawn after distant side streets; varied silhouettes.
building(-40,68,10,267,1,112,(75,80,87),'bands',[(.08,.10,.94,.17,(173,64,58),'text'),(.08,.21,.94,.26,(48,132,187),'text')])
building(160,270,39,262,-1,112,(65,78,95),'glass',[(.10,.13,.40,.62,(159,95,140),'screen'),(.48,.68,.94,.75,(40,143,155),'text')])
building(270,350,1,269,1,429,(82,79,80),'bands',[(.07,.07,.93,.15,(166,62,57),'text'),(.07,.20,.93,.25,(50,141,190),'text'),(.66,.31,.88,.73,(190,102,97),'vertical')])
building(503,563,50,261,-1,429,(74,85,91),'bands',[(.08,.18,.91,.43,(101,172,193),'screen'),(.1,.52,.9,.59,(80,157,112),'text'),(.08,.63,.9,.69,(180,85,154),'text')])
# Central landmark: curved blue billboard tower, with lit edges and wraparound bands.
q=building(566,717,17,268,1,795,(45,66,86),'glass',[(.12,.25,.86,.49,(65,156,219),'screen'),(.29,.54,.79,.70,(50,153,124),'screen')])
for v in (.21,.50,.72,.82):
 line(d,[uv(q,0,v+.012),uv(q,.18,v),uv(q,.8,v),uv(q,1,v+.012)],(22,36,54),3)
# Highlight vertical mullions on the round glass tower.
for u in (.035,.92,.965):line(d,[uv(q,u,.07),uv(q,u,.81)],(90,113,131),2)
building(878,971,4,270,-1,795,(67,85,100),'glass',[(.07,.11,.93,.34,(85,163,205),'screen'),(.08,.61,.9,.68,(176,148,86),'text')])
building(974,1058,54,263,1,1134,(75,70,81),'bands',[(.08,.12,.31,.63,(182,75,111),'vertical'),(.4,.45,.94,.53,(61,150,155),'text')])
building(1210,1320,14,269,-1,1134,(60,79,93),'glass',[(.08,.1,.89,.32,(68,149,196),'screen'),(.10,.62,.9,.70,(176,141,77),'text')])
# Sidewalk islands and curb edges do not seal off the street entrances.
for a,b in [(-20,70),(160,350),(503,717),(878,1058),(1210,1300)]:
 poly(d,[(a,263),(b,263),(b+7,275),(a-7,275)],(87,93,91))
 line(d,[(a-7,275),(b+7,275)],(140,140,130),2)
 for x in range(max(0,a),min(W,b),13):line(d,[(x,265),(x+2,272)],(68,76,78))
# Near and distant lamps strengthen the depth cue.
for vp,l,r in roads:
 for dep in (.35,.66,1):
  for edge in (l,r):
   x=round(vp+(edge-vp)*dep);y=round(211+62*dep);h=round(38*dep+5)
   line(d,[(x,y),(x,y-h),(x+round(8*dep),y-h)],(36,48,57),max(1,round(3*dep)))
   rect(d,(x+round(5*dep),y-h-1,x+round(12*dep),y-h+1),(238,216,159))
for x in (30,216,321,534,686,918,1025,1250):
 rect(d,(x-2,234,x+2,269),(42,50,47))
 for j in range(23):
  xx=x+rng.randrange(-17,18); yy=rng.randrange(213,239); rr=rng.randrange(4,10)
  d.ellipse((xx-rr,yy-rr//2,xx+rr,yy+rr//2),fill=rng.choice([(22,45,43),(28,58,49),(38,69,55),(50,79,63)]))
for x in (358,726,1067):
 line(d,[(x,274),(x,172),(x-37,172)],(26,35,45),3);line(d,[(x,177),(x-18,172)],(47,57,65))
 rect(d,(x-40,170,x-23,180),(20,29,39));rect(d,(x-37,173,x-34,177),(225,71,65));rect(d,(x-31,173,x-28,177),(77,68,51))
save(im,'mid')
# Foreground crossing, with several distinct diagonal zebra crossings and a
# continuous clear battle surface. All paint and reflections are world-space.
im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
grad(d,0,276,W-1,359,(57,66,73),(30,39,47))
for k in range(320):
 x=rng.randrange(W);y=rng.randrange(277,343);w=rng.randrange(2,31);h=rng.randrange(1,4)
 c=rng.choice([(44,61,72),(46,77,87),(74,65,61),(81,77,65),(38,53,66),(78,56,68),(63,69,72)])
 poly(d,[(x,y),(x+w*.7,y),(x+w,y+h),(x+w*.1,y+h)],c)
for x in (80,180,300,390,520,610,675,810,920,1040,1170,1250):
 c=rng.choice([(74,124,148),(125,91,75),(108,74,103),(62,116,118),(137,119,83)])
 for y in range(278,338,3):
  if rng.random()<.75:
   shift=rng.randrange(-14,13); w=rng.randrange(5,25);rect(d,(x+shift,y,x+shift+w,y+1),mix(c,(39,48,56),(y-278)/76))
# Crossings are in front of street mouths and run diagonally out toward camera.
for vp,l,r in roads:
 for j in range(8):
  a=(j/8)**1.25;b=((j+.57)/8)**1.25;ya=277+round(64*a);yb=277+round(64*b)
  # Shift outer crossings slightly outward to suggest the scramble intersection.
  slant=-34 if vp in (112,429) else 34
  xa=vp+slant*a;xb=vp+slant*b;wa=31+51*a;wb=31+51*b
  poly(d,[(xa-wa,ya),(xa+wa,ya),(xb+wb,yb),(xb-wb,yb)],mix((119,129,132),(172,174,168),a))
  for _ in range(5):
   xx=rng.randrange(round(xa-wa+3),round(xa+wa-2));rect(d,(xx,ya,xx+rng.randrange(2,8),ya),(87,98,101))
# Short cross street markings between islands, leaving center lanes dark.
for x in range(15,W-30,54):
 if not any(l-20<x<r+20 for _,l,r in roads):poly(d,[(x,280),(x+25,280),(x+29,284),(x+2,284)],(103,114,118))
for x in range(30,W,140):line(d,[(x,313),(x+44,313)],(83,88,89))
# Curb/tactile paving at the bottom, below the unchanged fighter plane.
rect(d,(0,344,W-1,347),(110,113,108));rect(d,(0,348,W-1,350),(29,38,45));rect(d,(0,351,W-1,359),(78,82,78))
for x in range(0,W,34):line(d,[(x,351),(x-6,359)],(47,56,58))
for x in range(0,W,5):
 if (x//110)%3!=1:rect(d,(x,353,x+2,355),(155,129,71));rect(d,(x,357,x+2,359),(136,112,62))
save(im,'ground')

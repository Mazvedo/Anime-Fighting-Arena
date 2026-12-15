"""Original pixel-art arena, drawn as independent game layers. No source image used."""
from pathlib import Path
from PIL import Image, ImageDraw
import random, math
import numpy as np
OUT=Path(__file__).parent
W,H=1280,360
rng=random.Random(541)
def mix(a,b,t): return tuple(round(x+(y-x)*max(0,min(1,t))) for x,y in zip(a,b))
def poly(d,p,c): d.polygon([(round(x),round(y)) for x,y in p],fill=c)
def line(d,p,c,w=1): d.line([(round(x),round(y)) for x,y in p],fill=c,width=w)
def save(im,n): im.save(OUT/f'torneio_{n}.png')
# Fractal nebula built from procedural multi-scale noise, rendered on the native pixel grid.
N=np.random.default_rng(541)
ww=800; hh=360
Y,X=np.mgrid[0:hh,0:ww]; X=X/ww;Y=Y/hh
noise=np.zeros((hh,ww))
for a,b,weight in [(7,4,.43),(15,8,.25),(31,17,.16),(62,34,.09),(124,68,.05),(250,130,.025)]:
    layer=Image.fromarray(np.uint8(N.random((b,a))*255)).resize((ww,hh),Image.Resampling.BICUBIC)
    noise+=np.asarray(layer)/255*weight
ribbon=np.exp(-((Y-(.30+.19*np.sin(X*8+1.2)+.10*np.sin(X*18)))**2)/.035)
val=np.clip((noise-.38)*2.8+ribbon*.42,0,1)
val=np.floor(val*25)/25
palette=np.array([(5,17,24),(9,37,34),(12,67,48),(22,103,62),(62,147,79),(121,188,104),(194,222,144)])
z=val*6;i=np.minimum(5,z.astype(int)); f=z-i
rgb=palette[i]*(1-f[...,None])+palette[i+1]*f[...,None]
rgb+=N.integers(-2,3,(hh,ww,1));rgb=np.uint8(np.clip(rgb,0,255))
im=Image.fromarray(rgb);d=ImageDraw.Draw(im)
for k in range(340):
    x,y=rng.randrange(ww),rng.randrange(245); c=rng.choice([(85,137,117),(139,186,147),(204,225,176),(83,165,151)])
    d.point((x,y),fill=c)
    if k%23==0:
        d.point((x-1,y),fill=mix(c,(12,46,39),.55));d.point((x+1,y),fill=mix(c,(12,46,39),.55));d.point((x,y-1),fill=mix(c,(12,46,39),.55));d.point((x,y+1),fill=mix(c,(12,46,39),.55))
save(im,'sky')
# Faceted floating debris and miniature platforms at several distances.
def rock(d,x,y,s,seed,far=False):
    r=random.Random(seed); base=(77,79,66) if not far else (37,78,65); hi=(143,143,109) if not far else (73,115,86)
    p=[(-.94,-.22),(-.56,-.70),(.16,-.82),(.87,-.40),(1,.02),(.40,.78),(-.25,1),(-.73,.48)]
    p=[(x+a*s,y+b*s) for a,b in p];poly(d,p,(25,42,37));poly(d,[p[0],p[1],p[2],p[3],(x+.52*s,y+.03*s),(x-.30*s,y+.12*s)],hi)
    poly(d,[p[0],(x-.30*s,y+.12*s),p[6],p[7]],mix(base,hi,.16));poly(d,[(x-.30*s,y+.12*s),(x+.52*s,y+.03*s),p[5],p[6]],base);poly(d,[p[3],p[4],p[5],(x+.52*s,y+.03*s)],mix(base,(18,35,34),.55))
    line(d,[p[1],(x-.17*s,y-.39*s),(x+.52*s,y+.03*s)],mix(hi,(39,60,45),.5))
    if s>12: line(d,[(x-.17*s,y-.39*s),(x+.14*s,y-.62*s)],mix(hi,(39,60,45),.5))
far=Image.new('RGBA',(800,H));d=ImageDraw.Draw(far)
for k in range(29):rock(d,rng.randrange(800),rng.randrange(22,220),rng.randrange(2,9),k,True)
for x,y,s in [(95,82,35),(378,43,17),(710,110,25),(564,158,13)]:
    poly(d,[(x-s,y),(x+s,y),(x+s*.58,y+s*.35),(x,y+s*.72),(x-s*.63,y+s*.31)],(34,73,66))
    d.ellipse((x-s,y-s*.20,x+s,y+s*.16),fill=(84,111,91),outline=(122,143,104)); d.ellipse((x-s*.76,y-s*.13,x+s*.76,y+s*.08),outline=(43,77,64))
    d.rectangle((x-2,y-s*.36,x+2,y),fill=(90,115,94))
save(far,'far')
# Elevated broken curved spectator walkway, behind the main fighting disk.
mid=Image.new('RGBA',(W,H));d=ImageDraw.Draw(mid)
def rail(a,r=1):return (640+1070*r*math.cos(a),217+102*r*math.sin(a))
a0,a1=math.radians(191),math.radians(349)
for i in range(170):
    a=a0+(a1-a0)*i/170;b=a0+(a1-a0)*(i+1)/170
    p,q=rail(a),rail(b); rr,ss=rail(b,.86),rail(a,.86)
    poly(d,[p,q,(q[0],q[1]+10),(p[0],p[1]+10)],(49,50,51));poly(d,[p,q,rr,ss],(117,85,59))
for j in [0,.14,.35,.58,.84,1]:
    r=1-.14*j; pts=[rail(a0+(a1-a0)*i/170,r) for i in range(171)]
    line(d,pts,(45,49,48) if j in (0,1) else (164,118,76),2 if j in (0,1) else 1)
for x,y,s in [(63,159,23),(221,106,16),(452,166,13),(841,101,20),(1061,170,28),(1214,84,13)]:rock(d,x,y,s,x)
save(mid,'mid')
# Stone fighting disk: ellipse projection, stone mosaic rings and foreground sidewall.
ground=Image.new('RGBA',(W,H));d=ImageDraw.Draw(ground)
cx,cy,rx,ry=640,279,1180,66
def pt(r,a,dy=0):return (cx+rx*r*math.cos(a),cy+ry*r*math.sin(a)+dy)
def ellipse(r,dy=0):return (cx-rx*r,cy-ry*r+dy,cx+rx*r,cy+ry*r+dy)
# Extruded rim visible along the foreground.
for i in range(96):
    a=math.pi*i/96;b=math.pi*(i+1)/96
    p,q=pt(1,a),pt(1,b)
    c=mix((50,77,82) if i%2 else (114,99,70),(30,34,38),.20+.25*abs(math.cos(a)))
    poly(d,[p,q,(q[0],q[1]+54),(p[0],p[1]+54)],c);line(d,[p,(p[0],p[1]+54)],(37,45,44))
d.ellipse(ellipse(1),fill=(83,74,55),outline=(42,48,43),width=2)
# Rings have alternating sandstone and blue-green stone tiles.
for r,c in [( .985,(189,172,123)),(.953,(111,95,65)),(.926,(203,185,136)),(.805,(103,89,61)),(.783,(174,158,112)),(.758,(59,86,91)),(.595,(142,125,88)),(.572,(211,192,141)),(.545,(125,110,77)),(.415,(195,179,126)),(.393,(100,89,63)),(.369,(186,168,117)),(.346,(61,91,94)),(.14,(197,178,126)),(.116,(117,100,69))]:
    d.ellipse(ellipse(r),fill=c,outline=(74,69,53))
for r0,r1,n,kind in [(.808,.924,48,'tri'),(.598,.757,52,'tile'),(.418,.543,40,'tri'),(.145,.344,62,'tile')]:
    for i in range(n):
        a=2*math.pi*i/n;b=2*math.pi*(i+1)/n;mid_a=(a+b)/2
        tone=(68,99,103) if i%2 else (153,131,86)
        if kind=='tile':
            poly(d,[pt(r0,a),pt(r1,a),pt(r1,b),pt(r0,b)],mix(tone,(224,203,149),rng.uniform(0,.12)));line(d,[pt(r0,a),pt(r1,a)],(73,69,51))
        else:
            poly(d,[pt(r0,a),pt(r0,b),pt(r1,mid_a)],(111,96,67));line(d,[pt(r0,a),pt(r1,mid_a),pt(r0,b)],(83,73,54))
# Discrete stone grain, cracks and small chips; no clutter on the collision line.
for k in range(2900):
    x=rng.randrange(W);y=rng.randrange(215,350)
    if ((x-cx)/rx)**2+((y-cy)/ry)**2 < .95:
        c=ground.getpixel((x,y))[:3];d.point((x,y),fill=mix(c,(69,65,48) if k%3 else (237,220,174),rng.uniform(.08,.22)))
for x,y in [(113,298),(308,325),(460,253),(780,321),(987,274),(1150,319),(564,300),(665,335)]:
    line(d,[(x-17,y-2),(x-6,y-1),(x,y),(x+9,y-5),(x+23,y-4)],(79,69,53));line(d,[(x,y),(x+3,y+4),(x+14,y+5)],(103,89,65))
    d.ellipse((x+16,y-10,x+22,y-7),fill=(91,83,64));d.point((x+18,y-10),fill=(174,158,113))
# Central cylindrical pillar, striped blue, gold and pale stone; it stands behind fighters.
x=640; top=32;base=279; half=38
# Foot shadow in the arena plane.
d.ellipse((x-64,base-7,x+64,base+10),fill=(93,83,58));d.ellipse((x-47,base-9,x+47,base+7),fill=(133,117,77))
colors=[(57,98,111),(164,138,78),(220,198,143),(62,108,124),(205,180,120)]
for j,c in enumerate(colors):
    y0=top+j*(base-top)/5;y1=top+(j+1)*(base-top)/5
    for xx in range(-half,half+1):
        u=xx/half; lit=max(0,1-abs(u+.35));co=mix(c,(239,231,192),lit*.33);co=mix(co,(22,37,43),max(0,u)*.47)
        d.line((x+xx,round(y0),x+xx,round(y1)),fill=co)
    d.ellipse((x-half,y1-8,x+half,y1+8),fill=c,outline=(59,66,58));
    # The following stripe overlaps the upper half of this ellipse.
    for k in range(20):
        xx=x+rng.randrange(-half+2,half-1);yy=rng.randrange(int(y0)+2,max(int(y0)+3,int(y1)-3));d.line((xx,yy,xx,yy+rng.randrange(1,5)),fill=mix(c,(36,48,45),.15))
d.ellipse((x-half,top-10,x+half,top+10),fill=(111,146,148),outline=(38,57,61),width=2)
d.ellipse((x-27,top-6,x+27,top+6),fill=(54,53,42),outline=(195,179,125))
line(d,[(x-half,top),(x-half,base)],(33,48,50),2);line(d,[(x+half,top),(x+half,base)],(38,50,49),2)
save(ground,'ground')

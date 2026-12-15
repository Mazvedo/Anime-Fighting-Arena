"""Gera a arte original do domínio (Pillow + NumPy, apenas para desenvolvimento)."""
from pathlib import Path
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W,H=640,360
HY=178
R=random.Random(720)
rng=np.random.default_rng(720)
Y,X=np.mgrid[0:H,0:W]

def noise(w,h):
    return np.asarray(Image.fromarray(rng.integers(0,256,(h,w),dtype=np.uint8)).resize((W,H),Image.Resampling.BICUBIC),dtype=float)/255

def rgb(a):return Image.fromarray(np.uint8(np.clip(a,0,255)))
cloud=.56*noise(9,9)+.26*noise(22,15)+.12*noise(44,26)+.06*noise(96,65)
cloud=np.clip((cloud-.30)*2.3,0,1)
# Long, turbulent black cloud banks above a red horizon.
red=np.clip((.25+.85*Y/H)*cloud + .15*np.sin(X/62+Y/19),0,1)
red*=1-.64*np.clip((cloud-.66)*4,0,1)
base=np.zeros((H,W,3));base[:,:,0]=7+108*red;base[:,:,1]=3+9*red;base[:,:,2]=8+19*red
haze=np.exp(-((Y-HY+8)/19)**2)*(.35+.65*noise(17,6))
base+=haze[:,:,None]*np.array([26,30,38])
# Turquoise marbled slabs under a dark reflective surface.
water=.48*noise(15,12)+.24*noise(33,28)+.18*noise(80,55)+.10*noise(180,120)
veins=np.exp(-((water-.52)/.035)**2)
v=np.clip((water-.24)*1.7,0,1)
near=np.clip((Y-HY)/(H-HY),0,1)
light=np.exp(-((X-145)/38)**2)+np.exp(-((X-495)/38)**2)
centre=np.exp(-((X-320)/107)**2)
water_rgb=np.stack([4+7*v+6*veins,12+48*v+19*veins,19+61*v+24*veins],axis=-1)
water_rgb+=light[:,:,None]*np.array([0,26,42])*(.45+.55*v[:,:,None])
water_rgb*= (1-.42*near[:,:,None])*(1-.57*centre[:,:,None])
base[HY:]=water_rgb[HY:]
bg=rgb(base).convert('RGBA');d=ImageDraw.Draw(bg)
# Recessed seams between long slabs. Perspective expands towards foreground.
for x in range(-400,1050,70):
    xx=320+(x-320)*.52
    d.line((xx,HY,x,H),fill=(3,15,22),width=2)
for y in (190,210,239,278,330):
    d.line((0,y,W,y),fill=(5,23,32),width=2)
# Vertical cyan reflections with irregular highlights, precomposited glow.
glow=Image.new('RGBA',(W,H));g=ImageDraw.Draw(glow)
for x in (144,496):
    g.polygon([(x-11,HY),(x+10,HY),(x+22,H),(x-23,H)],fill=(2,145,230,110))
    g.polygon([(x-4,HY),(x+5,HY),(x+9,290),(x-10,290)],fill=(35,209,255,110))
    for j in range(22):
        y=R.randrange(HY,H);ww=R.randrange(4,15);cx=x+R.randrange(-8,9)
        g.rectangle((cx-ww,y,cx+ww,y+R.randrange(1,7)),fill=(30,150,215,R.randrange(25,95)))
bg=Image.alpha_composite(bg,glow.filter(ImageFilter.GaussianBlur(7)));bg=Image.alpha_composite(bg,glow.filter(ImageFilter.GaussianBlur(1.5)))
# Shrine is a separately drawn architectural layer, mirrored exactly.
sh=Image.new('RGBA',(W,HY));p=ImageDraw.Draw(sh);cx=320

def poly(pts,c):p.polygon(pts,fill=c)
def line(pts,c,w=1):p.line(pts,fill=c,width=w,joint='curve')
def rect(box,c):p.rectangle(box,fill=c)
# Black island, carved foundation and silhouettes behind the columns.
poly([(210,177),(226,164),(245,158),(264,151),(376,151),(404,161),(430,177)],(5,12,17))
poly([(228,170),(240,158),(400,158),(415,170),(402,175),(238,175)],(17,29,32))
for j in range(70):
    x=R.randrange(223,417);y=R.randrange(158,178);rr=R.randrange(2,9)
    poly([(x-rr,y),(x,y-rr),(x+rr,y-2),(x+rr,y+2)],R.choice([(7,16,20),(17,25,27),(24,34,37),(10,20,24)]))
rect((248,78,392,159),(8,12,15));rect((251,84,389,155),(27,24,25))
# Side niches and decorative secondary mouths, abstract carved masks.
for side in (-1,1):
    x=cx+side*66
    poly([(x-17,99),(x-10,89),(x+10,89),(x+17,99),(x+16,152),(x-16,152)],(8,13,17))
    for yy in (108,132,147):
        line([(x-11,yy),(x-6,yy-4),(x+6,yy-4),(x+11,yy)],(54,74,75),2)
        for j in range(4):rect((x-9+j*5,yy,x-7+j*5,yy+4),(86,131,137))
    line([(x-18,92),(x-18,155)],(51,40,35),2)
# Arched central black entrance surrounded by cool stone carving.
poly([(286,157),(286,119),(290,105),(300,95),(313,91),(327,91),(340,95),(350,105),(354,119),(354,157)],(3,7,11))
line([(286,145),(283,117),(289,103),(300,94),(315,90),(329,90),(343,96),(352,105),(357,117),(354,145)],(27,53,59),5)
for j in range(11):
    a=math.pi+j*math.pi/10;x=320+32*math.cos(a);y=120+24*math.sin(a)
    poly([(x-3,y),(x+3,y-1),(x+2,y+8),(x-1,y+5)],R.choice([(98,151,159),(52,98,109),(138,182,180)]))
for j in range(10):
    x=289+j*6.7;y=150+2*math.cos(j*.9)
    poly([(x-2,y+3),(x-2,y-4),(x+1,y-8),(x+3,y-2),(x+3,y+3)],R.choice([(58,105,120),(107,161,164),(44,82,92)]))
# Red lacquer columns with faceted shadows, illuminated edge and carved capitals.
for x in (267,373):
    poly([(x-7,83),(x+8,83),(x+6,158),(x-8,158)],(73,16,14))
    poly([(x-5,86),(x+4,86),(x+3,156),(x-5,156)],(172,47,22))
    poly([(x-5,88),(x-2,88),(x-3,155),(x-6,155)],(238,89,36))
    rect((x-10,155,x+10,159),(76,35,25));rect((x-12,80,x+12,84),(111,32,19))
    for k in range(3):
        yy=75+k*4;rect((x-15+k*2,yy,x+15-k*2,yy+2),(152-20*k,45,22))
    for k in (-1,1):
        poly([(x,83),(x+k*18,79),(x+k*12,90),(x+k*4,94)],(106,25,18));line([(x,83),(x+k*13,82),(x+k*5,89)],(191,61,30),1)
# Horns curved away from roof. Multiple layered strokes give a bone-like form.
for side in (-1,1):
    for off,hh in ((44,32),(69,46)):
        pts=[]
        for i in range(15):
            u=i/14;pts.append((cx+side*(off+math.sin(u*math.pi*.9)*13),61-hh*u))
        poly([(x-side*(5*(1-i/14)+.5),y) for i,(x,y) in enumerate(pts)]+[(x+side*(4*(1-i/14)+.3),y) for i,(x,y) in reversed(list(enumerate(pts)))],(28,34,49))
        line([(x-side*2,y) for x,y in pts],(92,121,153),2);line([(x-side*3,y) for x,y in pts[2:]],(151,175,186),1)
# Gabled black-green roof with sloping ribs and ornamental apex.
poly([(229,65),(261,55),(287,42),(320,24),(353,42),(379,55),(411,65),(400,76),(240,76)],(7,16,19))
for j in range(8):
    line([(320,29+j),(291-j*4,46+j),(242-j,65+j)],(14+j*2,31+j*2,32+j*2));line([(320,29+j),(349+j*4,46+j),(398+j,65+j)],(14+j*2,31+j*2,32+j*2))
poly([(304,56),(308,46),(320,41),(332,46),(336,56)],(12,38,42))
for i in range(5):rect((311+i*4,48,313+i*4,55),(68+i*9,136+i*9,140+i*8))
# Curved eaves, orange tiled roof edge and small bracket details.
for j,(yy,ww) in enumerate(((64,92),(70,86),(77,74))):
    poly([(320-ww-5,yy-5),(320-ww,yy),(320-ww*.66,yy+2),(320+ww*.66,yy+2),(320+ww,yy),(320+ww+5,yy-5),(320+ww-6,yy+7),(320-ww+6,yy+7)],(68+j*17,22+j*5,17))
    line([(320-ww-5,yy-5),(320-ww,yy),(320-ww*.65,yy+2),(320+ww*.65,yy+2),(320+ww,yy),(320+ww+5,yy-5)],(163+j*19,65+j*11,25),2)
    for x in range(320-ww+6,320+ww-3,5):
        line([(x,yy+2),(x-1,yy+6)],(213,103,43),1)
        if j==0:rect((x,yy-1,x+1,yy),(229,151,66))
rect((284,84,356,87),(182,42,24));rect((292,87,348,89),(81,20,18))
# Add a small, soft bloom to the architecture, then mirror the exact pixels.
alpha=sh.getchannel('A');bloom=sh.filter(ImageFilter.GaussianBlur(3));bloom.putalpha(bloom.getchannel('A').point(lambda x:int(x*.35)))
reflection=sh.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
arr=np.array(reflection,dtype=float);ry=np.arange(HY)[:,None];arr[:,:,:3]*=np.array([.72,.78,.91]);arr[:,:,3]*=(.78-.37*ry/HY)
# Slight horizontal displacement and horizontal ripples in the water image.
for y in range(HY):
    arr[y]=np.roll(arr[y],int(2*math.sin(y*.42)+math.sin(y*.16)),axis=0)
    if y%11==4:arr[y,:,3]*=.63
ref=Image.fromarray(np.uint8(arr));bg.alpha_composite(ref,(0,HY));bg.alpha_composite(bloom,(0,0));bg.alpha_composite(sh,(0,0))
# Horizon mist: brighter on both sides, leaving the building readable.
mist=np.exp(-((Y-HY)/8.5)**2)*(.2+.8*(1-centre))*(.45+.55*noise(11,5))
fog=np.zeros((H,W,4));fog[:,:,:3]=[81,168,180];fog[:,:,3]=mist*145
bg=Image.alpha_composite(bg,Image.fromarray(np.uint8(fog)))
# Cinematic edge shading, controlled contrast in playable foreground.
a=np.array(bg.convert('RGB'),dtype=float);vignette=np.clip(1-.34*((X-W/2)/(W/2))**2-.18*((Y-H/2)/(H/2))**2,.5,1);a*=vignette[:,:,None]
result=rgb(a)
result.save(Path(__file__).with_name('malevolent_shrine.png'))

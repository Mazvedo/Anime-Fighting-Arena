"""Original pixel art and sand animation based on the supplied Gaara footage."""
import math, random
import pygame
from settings import GROUND_Y
OUT=(34,24,34)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
    b=rig.get('scale',1);dx=anchor[0];dy=anchor[1]-extent(J)*b if pose.get('ground',True) else anchor[1]-36
    def T(p):return (round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale))
    def off(p,x,y):return (p[0]+x,p[1]+y)
    def poly(p,seq,c,edge=True):
        pts=[T(off(p,x,y)) for x,y in seq];pygame.draw.polygon(s,c,pts)
        if edge:pygame.draw.lines(s,OUT,True,pts,max(1,round(scale)))
    def line(a,b,c,w=1):pygame.draw.line(s,c,T(a),T(b),max(1,round(w*scale)))
    def circ(p,r,c):pygame.draw.circle(s,c,T(p),max(1,round(r*scale)))
    def limb(a,z,w1,w2,c,sh):
        vx,vy=z[0]-a[0],z[1]-a[1];L=max(.1,math.hypot(vx,vy));nx,ny=-vy/L,vx/L
        p,q,u,v=off(a,nx*w1,ny*w1),off(z,nx*w2,ny*w2),off(z,-nx*w2,-ny*w2),off(a,-nx*w1,-ny*w1)
        pts=[T(i) for i in (p,q,u,v)];pygame.draw.polygon(s,c,pts);pygame.draw.lines(s,OUT,True,pts,max(1,round(scale)));pygame.draw.polygon(s,sh,[T(i) for i in (p,q,z,a)])
    hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];skin=(238,208,183);skin_sh=(190,147,129);coat=(113,32,70);dark=(65,21,47);hi=(159,52,92);pants=(68,64,77);pd=(39,37,49);wrap=(206,194,187)
    # Two lobes, cork, diagonal belts; deliberately behind the silhouette.
    g=off(ch,-11,11)
    poly(g,[(-5,-24),(2,-24),(3,-19),(5,-15),(9,-10),(7,-4),(13,4),(14,12),(11,21),(4,25),(-7,24),(-14,18),(-17,10),(-15,2),(-10,-4),(-12,-10),(-10,-16),(-6,-19)],(205,175,123))
    poly(g,[(-11,-12),(-8,-17),(-4,-18),(2,-14),(4,-10),(1,-5),(-5,-3),(-12,-5)],(238,211,155),False)
    poly(g,[(-13,4),(-7,-2),(2,1),(8,6),(7,17),(2,21),(-8,20),(-12,15)],(230,200,145),False)
    poly(g,[(-5,-24),(2,-24),(2,-19),(-5,-19)],(126,83,51))
    line(off(g,-13,-3),off(g,7,-6),(101,63,43),2);line(off(g,-13,2),off(g,10,-1),(144,100,63),2)
    for u,v in [(-8,-11),(-9,7),(-5,14),(2,16),(4,8)]:line(off(g,u,v),off(g,u+2,v+1),(169,132,89))
    # legs and shin cuffs
    for key in ('b','f'):
        k,a,toe=J['k'+key],J['a'+key],J['toe'+key]
        limb(J['hj'+key],k,5.1,4.7,pants,pd);limb(k,a,4.6,3.5,pants,pd)
        mid=(k[0]*.18+a[0]*.82,k[1]*.18+a[1]*.82);limb(mid,a,3.6,3.6,wrap,(155,144,144))
        poly(a,[(-4,-1),(3,-1),(7,1),(8,3),(-4,3)],(36,33,43));poly(toe,[(-2,-1),(3,-1),(3,1),(-2,1)],skin,False)
    # Lower coat opens in front, flaps follow hip and knees.
    sway=math.sin(math.radians(pose.get('lean',0)))*10
    poly(hip,[(-9,-3),(0,-1),(-1,13),(-5,23),(-15-sway,21),(-12-sway,12)],dark)
    poly(hip,[(1,-2),(9,-3),(10,7),(12-sway,22),(4-sway,24),(1,13)],coat)
    line(off(hip,7,0),off(hip,7-sway,19),hi,2)
    # rear sleeve/hand, fitted tunic and grey vest/strap detail
    eb,hb=J['eb'],J['hb'];limb(sh,eb,4.8,4.1,dark,(42,18,35));limb(eb,hb,3.9,3.1,dark,(42,18,35));poly(hb,[(-3,-3),(2,-3),(4,0),(2,3),(-3,2)],skin_sh)
    torso=[off(sh,-8,-2),off(sh,8,-2),off(hip,7,-2),off(hip,-7,-2)]
    pygame.draw.polygon(s,coat,[T(p) for p in torso]);pygame.draw.lines(s,OUT,True,[T(p) for p in torso],max(1,round(scale)))
    poly(sh,[(-8,-1),(-2,-3),(0,8),(-3,16),(-7,15)],dark,False)
    poly(sh,[(2,-2),(7,-1),(6,12),(2,14)],hi,False)
    line(off(sh,-6,-3),off(hip,6,-5),(145,139,150),3);line(off(sh,-6,-3),off(hip,6,-5),(188,181,183),1)
    poly(hip,[(-8,-6),(8,-6),(8,-2),(-8,-2)],(72,66,79));poly(hip,[(0,-6),(4,-6),(4,-2),(0,-2)],(170,160,160))
    poly(sh,[(-5,-6),(5,-6),(7,-1),(-6,-1)],dark)
    ef,hf=J['ef'],J['hf'];limb(off(sh,2,0),ef,4.8,4.2,coat,dark);limb(ef,hf,3.9,3.0,coat,dark)
    line(off(ef,0,1),off(hf,0,0),hi,1);poly(hf,[(-3,-3),(1,-4),(4,-1),(4,2),(1,3),(-3,2)],skin);line(off(hf,1,-1),off(hf,3,0),skin_sh)
    # Standard roster-sized head, visible forehead and teal eyes with black lining.
    poly(h,[(-6,-7),(2,-8),(6,-5),(8,-1),(7,3),(4,7),(0,8),(-5,6),(-7,2)],skin)
    poly(h,[(-5,-4),(-2,-4),(-1,5),(-4,5),(-6,1)],skin_sh,False)
    poly(h,[(-7,1),(-9,-3),(-12,-4),(-10,-8),(-12,-11),(-7,-11),(-8,-15),(-3,-13),(-2,-17),(2,-14),(5,-16),(7,-12),(11,-13),(10,-9),(12,-7),(8,-5),(4,-5),(2,-3),(0,-5),(-3,-3),(-5,-1)],(143,27,47))
    poly(h,[(-8,-10),(-5,-12),(-4,-8),(-2,-14),(1,-10),(2,-13),(5,-9),(8,-10),(6,-6),(2,-6),(-2,-7),(-5,-5)],(192,45,64),False)
    line(off(h,-5,-11),off(h,-2,-9),(232,80,91));line(off(h,3,-12),off(h,6,-9),(221,65,78))
    poly(h,[(1,-1),(6,-2),(7,0),(5,2),(1,2)],(36,29,38),False);line(off(h,2,0),off(h,5,0),(235,239,222));circ(off(h,4,0),.8,(83,159,140))
    line(off(h,5,2),off(h,6,3),skin_sh);line(off(h,2,5),off(h,5,5),(115,73,70))
    # Red forehead mark at native pixel scale.
    line(off(h,-3,-3),off(h,-1,-3),(151,24,35));line(off(h,-2,-4),off(h,-2,0),(151,24,35));line(off(h,-4,-1),off(h,-1,0),(151,24,35))
    return s

SAND=(205,169,128);LIT=(239,213,171);DARK=(137,99,73);SHADOW=(103,75,60)

def inside(x,y,pts):
    hit=False;j=len(pts)-1
    for i,(a,b) in enumerate(pts):
        c,d=pts[j]
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:hit=not hit
        j=i
    return hit

def sand_shape(s,pts,col,seed=0,grain=1):
    pygame.draw.polygon(s,col,pts)
    pygame.draw.lines(s,DARK,True,pts,1)
    l=max(0,int(min(x for x,y in pts)));r=min(s.get_width()-1,int(max(x for x,y in pts)));t=max(0,int(min(y for x,y in pts)));b=min(s.get_height()-1,int(max(y for x,y in pts)))
    rng=random.Random(seed)
    if l>=r or t>=b:return
    for _ in range(min(2400,max(16,int((r-l)*(b-t)*.18*grain)))):
        x=rng.randint(l,r);y=rng.randint(t,b)
        if inside(x,y,pts):
            v=rng.choice((-43,-25,-12,14,29));c=tuple(max(0,min(255,k+v)) for k in col[:3]);pygame.draw.line(s,c,(x,y),(x+(1 if rng.random()<.18 else 0),y),1)

def dust(s,x,y,w,h,a,alpha=110):
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);rng=random.Random(24)
    for j in range(25):
        u=(j*.173+a*.019)%1;xx=x+(rng.random()-.5)*w;yy=y-u*h;r=(10+rng.random()*16)*(1+u*.6);aa=int(alpha*(1-u)*(.5+.5*math.sin(j+1)**2))
        pygame.draw.ellipse(layer,(194,161,128,aa),(xx-r,yy-r*.7,r*2,r*1.4))
    s.blit(layer,(0,0))

def sparks(s,x,y,w,h,a,face=1):
    rng=random.Random(812)
    for j in range(65):
        u=(a*.055+j*.137)%1;xx=x+face*(rng.uniform(-1,1)*w*.5*u);yy=y-rng.random()*h*u+u*u*14;rr=1+(j%5==0)
        pygame.draw.circle(s,rng.choice((LIT,SAND,DARK)),(round(xx),round(yy)),rr)

def star(s,x,y,a):
    for j in range(8):
        ang=j*math.tau/8+a*.1;rr=9+(j%3)*7
        pygame.draw.line(s,(244,167,72),(x,y),(x+math.cos(ang)*rr,y+math.sin(ang)*rr),3)
        pygame.draw.line(s,(255,246,216),(x,y),(x+math.cos(ang)*rr*.8,y+math.sin(ang)*rr*.8),1)
    pygame.draw.circle(s,(255,252,230),(round(x),round(y)),4)

def guardian(s,x,base,a):
    # The sand figure rises with folded arms before the pyramid seals it.
    k=min(1,max(.05,a/11)); y=base-125*k
    def form(pts,col,seed):sand_shape(s,[(x+u*k,base+(v-125)*k) for u,v in pts],col,seed)
    form([(-33,114),(-35,62),(-28,42),(-15,29),(12,29),(28,42),(38,70),(32,112),(18,125),(-19,125)],SAND,330)
    form([(-17,30),(-22,19),(-18,6),(-8,-3),(7,-5),(19,5),(23,19),(14,35),(0,39),(-14,34)],(214,176,139),331)
    form([(-15,18),(-7,25),(4,26),(13,19),(13,29),(4,33),(-6,31)],DARK,332)
    form([(-26,44),(-39,60),(-32,82),(-10,92),(24,79),(23,66),(4,70),(-15,65)],(225,190,150),333)
    form([(24,40),(37,50),(37,68),(19,87),(-18,78),(-26,68),(-19,59),(8,68),(18,60)],(188,147,110),334)
    for u,v in [(-9,15),(9,15)]:pygame.draw.line(s,DARK,(x+(u-4)*k,y+v*k),(x+(u+4)*k,y+(v+2)*k),2)
    dust(s,x,base,100,135,a,185);sparks(s,x,base,125,140,a)

def pyramid(s,x,base,w,h,a,life):
    # Solid two-faced pyramid, with an apex and a clear front ridge; no generic energy orb.
    k=min(1,max(.06,(a-27)/35));collapse=min(1,max(0,life/18));k*=collapse
    ww=w*(.25+.75*k);hh=h*k;apex=(x-ww*.06,base-hh);ridge=(x+ww*.08,base);left=(x-ww*.56,base-7);right=(x+ww*.56,base-8)
    sand_shape(s,[apex,left,ridge],(174,137,103),711,1.8);sand_shape(s,[apex,ridge,right],(224,190,150),812,1.8)
    pygame.draw.line(s,(116,83,61),apex,ridge,2);pygame.draw.line(s,(241,213,175),apex,right,1)
    dust(s,x,base,w*1.08,24,a,120);sparks(s,x,base,w,50,a)

def pillar(s,x,base,w,h,a,face=1):
    k=min(1,a/10);hh=h*k;pts=[(x-w*.48,base),(x-w*.43,base-hh*.32),(x-w*.25,base-hh*.58),(x-w*.13,base-hh*.94),(x+w*.05,base-hh),(x+w*.30,base-hh*.83),(x+w*.37,base-hh*.45),(x+w*.48,base)]
    sand_shape(s,pts,SAND,17);sand_shape(s,[(x-w*.30,base),(x-w*.18,base-hh*.4),(x+w*.05,base-hh*.88),(x+w*.26,base-hh*.35),(x+w*.16,base)],LIT,21);dust(s,x,base,w,hh*.8,a,100);sparks(s,x,base,w,h,a,face)

def hand(s,x,y,w,a,face=1,origin=None):
    k=min(1,a/9);ww=w*.45*k;xx=x-face*ww*.45;yy=y+6
    def pts(p):return [(xx+face*u*ww,yy+v*ww) for u,v in p]
    start=origin if origin else (xx-face*ww*1.2,yy+ww*.42)
    sand_shape(s,[start,*pts([(-.78,.23),(-.10,-.26),(.34,-.20),(.38,.19),(-.20,.36)]),(start[0],start[1]+12)],SAND,62)
    # Palm with five clearly separated fingers that curl toward the target.
    sand_shape(s,pts([(-.1,-.24),(.37,-.36),(.65,-.14),(.58,.26),(.14,.39),(-.15,.18)]),LIT,64)
    for i in range(4):
        y0=-.30+i*.17;f=.32+(.12 if i in (1,2) else 0);curl=.08*math.sin(a*.15)
        sand_shape(s,pts([(.44,y0),(.64,y0-.06),(.86+f*.25,y0-.02),(1.00,y0+.06+curl),(.89,y0+.14+curl),(.65,y0+.10),(.47,y0+.10)]),SAND if i%2 else LIT,65+i)
    sand_shape(s,pts([(.05,.28),(.37,.29),(.58,.48),(.46,.56),(.22,.49),(-.03,.38)]),SAND,74)
    dust(s,x,y+20,w*.7,42,a,75);sparks(s,x,y+35,w*.8,70,a,face)

def coffin(s,x,base,w,h,a):
    k=min(1,a/12);ww=w*.54;hh=h*.78*k
    # Stacked, asymmetrical slabs close around the opponent.
    for j in range(5):
        yy=base-j*hh/5;wwj=ww*(1-.065*j);height=hh/5+3
        pts=[(x-wwj,yy-3),(x-wwj*.87,yy-height),(x+wwj*.75,yy-height-2),(x+wwj,yy-height*.5),(x+wwj*.85,yy),(x-wwj*.72,yy+2)]
        sand_shape(s,pts,(196+j*5,155+j*5,116+j*5),32+j)
    dust(s,x,base,w,hh*.65,a,105);sparks(s,x,base,w,hh,a)

def wave(s,x,base,w,h,a,face,flat=False):
    k=min(1,a/12);ww=w*.56*k;hh=h*(.42 if flat else .78)*k
    pts=[(x-ww,base)]
    for j in range(31):
        u=j/30;xx=x-ww+2*ww*u;yy=base-hh*math.sin(math.pi*u)**.65*(.87+.11*math.sin(u*22+a*.04)+.05*math.cos(u*44));pts.append((xx,yy))
    pts.append((x+ww,base));sand_shape(s,pts,(196,157,119),87)
    front=[(x-ww,base)]+[(x-ww+2*ww*j/22,base-hh*.42*math.sin(math.pi*j/22)**.7*(.8+.17*math.sin(j*.8+a*.07))) for j in range(23)]+[(x+ww,base)];sand_shape(s,front,(222,185,139),89)
    if not flat and a>24:
        for j in range(9):
            xx=x+(j-4)*ww*.17;ht=hh*.45*(.6+.5*math.sin(j*1.83)**2);sand_shape(s,[(xx-10,base-4),(xx+face*18,base-ht-hh*.28),(xx+14,base)],LIT,90+j)
    dust(s,x,base,w,hh*.75,a,110);sparks(s,x,base,w,hh,a,face)

def projectile(s,p,cam,t):
    if not p.data.name.startswith('gaara:'):return False
    style=p.data.name.split(':',2)[1];x=p.x-cam;y=p.y;a=p.age;w,h=p.data.size;f=p.facing;life=p.life
    base=min(GROUND_Y,y+44);owner=p.owner;origin=(owner.x-cam+f*12,GROUND_Y-getattr(owner,'alt',0)-48)
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if style=='pyramid':
        if a<32:
            guardian(layer,x,base,a);dust(layer,x,base,150,145,a,180)
        else:
            pyramid(layer,x,base,285,265,a,life)
        if life<13:dust(layer,x,base,360,155,a,220)
    elif style in ('tsunami','burial'):wave(layer,x,base,w,h,a,f,style=='burial')
    elif style=='coffin':coffin(layer,x,base,w*.68,h,a)
    elif style=='pillar':pillar(layer,x,base,w*.85,h,a,f)
    elif style=='spikes':
        for j in range(7):
            xx=x+(j-3)*w*.12;hh=h*(.48+.32*math.sin(j*1.7)**2)*min(1,max(0,(a-j)/8));sand_shape(layer,[(xx-12,base),(xx+f*19,base-hh),(xx+11,base)],SAND,15+j);sand_shape(layer,[(xx-4,base),(xx+f*19,base-hh),(xx+11,base)],LIT,35+j)
        dust(layer,x,base,w,45,a,100)
    elif style=='hand':hand(layer,x,y,w*.72,a,f,origin)
    else:
        k=min(1,a/8);dx=x-origin[0];dy=y-origin[1]
        for j in range(5):
            oy=(j-2)*8;tip=(origin[0]+dx*k,y+oy);pts=[origin,(origin[0]+dx*.35*k,origin[1]+dy*.35+oy-9),(tip[0]-f*10,tip[1]-7),tip,(tip[0]-f*8,tip[1]+8),(origin[0]+dx*.45*k,origin[1]+dy*.4+oy+7)];sand_shape(layer,pts,SAND if j%2 else LIT,100+j)
        dust(layer,x,y+12,w,50,a,85);sparks(layer,x,y+25,w,h*.6,a,f)
    if getattr(p,'last_hit_age',-999)>=0 and a-getattr(p,'last_hit_age',-999)<3:star(layer,x,y,a)
    if style!='pyramid':layer.set_alpha(round(255*min(1,(a+1)/4,max(0,life/5))))
    s.blit(layer,(0,0));return True

def background(s,fighters,projectiles,cam):
    if any(p.data.name.startswith(('gaara:pyramid:','gaara:tsunami:','gaara:burial:')) and not p.dead for p in projectiles):
        lay=pygame.Surface(s.get_size(),pygame.SRCALPHA);lay.fill((32,20,15,85));s.blit(lay,(0,0))


def charge(s,f,cam):
    if f.data.id!='gaara' or f.state!='attack' or not f.move or f.move.slot!='cr_sk':return
    a=f.move_f;alpha=min(1,a/8,max(0,(f.move.total-a)/8))
    x=f.x-cam;y=GROUND_Y-f.alt
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    for j in range(12):
        u=(j*.17+a*.07)%1; xx=x+(j-5.5)*3.6+math.sin(a*.18+j)*4; hh=20+u*65
        pts=[(xx-4,y-6),(xx-6,y-hh*.55),(xx+math.sin(j+a*.12)*6,y-hh),(xx+4,y-hh*.4),(xx+5,y-6)]
        pygame.draw.polygon(layer,(255,167,50,int(90*alpha*(1-u*.4))),pts)
        pygame.draw.line(layer,(255,233,166,int(220*alpha*(1-u*.4))),(xx,y-7),(xx+math.sin(j+a*.12)*3,y-hh),1)
    for r in (22,30):pygame.draw.ellipse(layer,(255,224,152,int(170*alpha)),(x-r,y-6,r*2,12),1)
    s.blit(layer,(0,0))

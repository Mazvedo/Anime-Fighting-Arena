"""Gojo Shinjuku — articulated pixel art and stylized cursed-energy effects."""
import math, random, os
from functools import lru_cache
import pygame
OUT=(24,23,34)
BLUE=(42,145,255); RED=(255,54,91); PURPLE=(179,57,255); WHITE=(245,250,255)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
    b=rig.get('scale',1.0);dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
    def T(p):return round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
    def off(p,x,y):return p[0]+x,p[1]+y
    def poly(pts,c,edge=True):
        q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
        if edge:pygame.draw.lines(s,OUT,True,q,max(1,round(scale)))
    def P(p,pts,c,edge=True):poly([off(p,*q) for q in pts],c,edge)
    def ln(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*scale)))
    def limb(a,z,w1,w2,c,hi):
        vx,vy=z[0]-a[0],z[1]-a[1];ll=max(.1,math.hypot(vx,vy));nx,ny=-vy/ll,vx/ll
        p,q,r,u=off(a,nx*w1,ny*w1),off(z,nx*w2,ny*w2),off(z,-nx*w2,-ny*w2),off(a,-nx*w1,-ny*w1)
        poly([p,q,r,u],c);poly([p,q,z,a],hi,False)
    hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head']
    skin=(229,174,141);hi=(255,211,176);shade=(164,108,87)
    shirt=(22,23,32);shirt_hi=(48,50,67);shirt_lo=(10,12,20)
    pants=(204,210,221);pants_hi=(245,247,250);pants_lo=(129,140,160)
    for k in ('b','f'):
        kn,an,toe=J['k'+k],J['a'+k],J['toe'+k];root=J['hj'+k]
        cuff=off(an,(kn[0]-an[0])*.20,(kn[1]-an[1])*.20)
        limb(root,kn,8.0,7.3,pants if k=='f' else pants_lo,pants_hi if k=='f' else pants)
        limb(kn,cuff,7.4,4.8,pants if k=='f' else pants_lo,pants_hi if k=='f' else pants)
        ln(off(kn,-4,1),off(kn,3,3),pants_lo);ln(off(cuff,-4,-2),off(cuff,3,-3),pants_lo)
        limb(cuff,an,3.0,2.8,skin,hi)
        P(an,[(-4,-2),(3,-2),(5,0),(9,2),(9,4),(-4,4)],shirt_lo)
        ln(off(an,-2,3),off(toe,3,3),(96,99,116),1)
    def arm(k):
        e,hand=J['e'+k],J['h'+k];root=off(sh,4 if k=='f' else -4,0)
        sleeve=off(root,(e[0]-root[0])*.56,(e[1]-root[1])*.56)
        limb(root,sleeve,6.2,5.3,shirt,shirt_hi if k=='f' else shirt_lo)
        limb(sleeve,e,4.5,3.5,skin,hi if k=='f' else shade);limb(e,hand,3.5,2.7,skin,hi if k=='f' else shade)
        P(hand,[(-3,-3),(2,-4),(4,-2),(4,1),(2,3),(-3,3)],skin);P(hand,[(-2,-2),(2,-3),(3,-1),(0,0)],hi,False)
        ln(off(hand,2,1),off(hand,3,2),shade)
    arm('b')
    poly([off(sh,-10,-4),off(sh,10,-4),off(ch,11,4),off(hip,7,1),off(hip,-7,1)],shirt)
    poly([off(sh,-8,-3),off(ch,-3,5),off(hip,-4,-1),off(hip,-7,-1)],shirt_lo,False)
    poly([off(sh,3,-3),off(sh,8,-2),off(ch,7,5),off(hip,5,-2)],shirt_hi,False)
    ln(off(ch,-5,8),off(ch,3,10),shirt_hi);ln(off(hip,0,-5),off(hip,5,-8),shirt_hi)
    P(hip,[(-8,-3),(8,-3),(9,3),(-8,3)],pants);ln(off(hip,-7,-1),off(hip,7,0),pants_hi,2)
    P(hip,[(-2,-2),(3,-1),(2,3),(-2,3)],shirt_lo);P(hip,[(0,1),(-3,5),(-6,11),(-2,9),(3,3),(4,10),(7,11),(5,3)],shirt_lo)
    arm('f')
    # Compact swept white spikes. Hair never hides the eye or chin.
    P(h,[(-7,-7),(3,-8),(8,-5),(8,1),(10,3),(7,4),(5,8),(0,9),(-5,6),(-8,1)],skin)
    P(h,[(-1,-6),(5,-5),(7,1),(5,6),(0,8),(-2,3)],hi,False)
    P(h,[(-9,2),(-12,-3),(-10,-7),(-14,-12),(-8,-11),(-10,-19),(-4,-15),(-2,-23),(2,-17),(6,-23),(8,-16),(13,-19),(11,-12),(16,-13),(12,-8),(13,-4),(8,-4),(5,-7),(2,-5),(-2,-7),(-5,-3),(-6,2)],(226,235,247))
    P(h,[(-10,-5),(-7,-9),(-9,-15),(-3,-12),(-2,-20),(1,-15),(6,-20),(5,-11),(11,-15),(8,-8),(12,-9),(7,-6),(2,-8),(-3,-6),(-5,-4)],(251,253,255),False)
    ln(off(h,-9,-5),off(h,-5,-10),(153,169,193),1);ln(off(h,2,-7),off(h,6,-15),(163,176,198),1)
    P(h,[(1,-2),(7,-3),(7,-1),(2,0)],OUT,False);P(h,[(2,0),(7,-1),(6,2),(3,2)],(243,249,255),False)
    ln(off(h,5,0),off(h,5,1.7),(46,163,234),2);ln(off(h,6,1),off(h,6,2),(15,69,117),1)
    ln(off(h,3,6),off(h,6,5),(116,77,69),1)
    return s

def line(s,pts,c,w=1):pygame.draw.lines(s,c,False,[(round(x),round(y)) for x,y in pts],max(1,round(w)))
def poly(s,pts,c):pygame.draw.polygon(s,c,[(round(x),round(y)) for x,y in pts])
def ell(s,x,y,rx,ry,c,w=0):pygame.draw.ellipse(s,c,(round(x-rx),round(y-ry),max(1,round(rx*2)),max(1,round(ry*2))),max(0,round(w)))
def spark(s,x,y,r,t,c):
    poly(s,[(x+math.cos(t+i*math.tau/16)*r*(1 if i%2==0 else .16),y+math.sin(t+i*math.tau/16)*r*(1 if i%2==0 else .16)) for i in range(16)],c)

_ASSET=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets','gojo')
@lru_cache(maxsize=24)
def _orb_source(style,phase):
    return pygame.image.load(os.path.join(_ASSET,f'{style}_{phase}.png'))

@lru_cache(maxsize=160)
def _orb_image(style,phase,size):
    return pygame.transform.smoothscale(_orb_source(style,phase),(size,size))

def energy(s,x,y,r,t,color,d=1,style='blue',a=240):
    """Round plasma with animated radial lighting; no spiral across the core."""
    r=max(3.,r);a=max(0,min(255,int(a)))
    if not a:return
    size=max(8,round(r*3.3));phase=int(t/2)%8
    im=_orb_image(style,phase,size)
    if a!=255:
        im=im.copy();im.set_alpha(a)
    s.blit(im,(round(x-size/2),round(y-size/2)))
    rng=random.Random(int(t)//2+47)
    light={'blue':(191,247,255),'red':(255,218,228),'purple':(255,185,255)}[style]
    # Irregular short electric tendrils remain outside the spherical body.
    for j in range(6 if style!='purple' else 9):
        th=j*math.tau/(6 if style!='purple' else 9)+t*.09
        pts=[]
        for k in range(4):
            rr=r*(.94+k*.13);ang=th+rng.uniform(-.10,.10)
            pts.append((x+math.cos(ang)*rr,y+math.sin(ang)*rr))
        line(s,pts,(*color,round(a*.54)),max(1,r*.055))
        line(s,pts,(*light,round(a*.85)),1)

def crescent(s,x,y,rx,ry,t,d,col,span=2.5):
    th=t;pts=[(x+d*math.cos(th+k*span/25)*rx,y+math.sin(th+k*span/25)*ry) for k in range(26)]
    line(s,pts,(*col,85),11);line(s,pts,(*col,200),6);line(s,pts,(235,252,255,240),2)

def projectile(s,p,cam,t):
    data=p.data
    if not data.name.startswith('gojo:') or data.gojo_domain:return False
    style=data.name.split(':')[1];x=p.x-cam;y=p.y;d=p.facing;age=p.age;w,h=data.size;r=min(w,h)*.40
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA);a=round(255*min(1,(age+1)/3,max(0,p.life/10)))
    kind='blue' if style.startswith('blue') else 'red' if style.startswith('red') else 'purple'
    color={'blue':BLUE,'red':RED,'purple':PURPLE}[kind]
    r=min(w,h)*.45
    if style=='fusion':r*=1+.20*min(1,getattr(p,'gojo_hits',0)/25)
    if kind=='blue':
        for j in range(12):
            th=j*2.399963+age*.06;rr=r*(1.15+((j*.23-age*.045)%1)*1.15);cs,sn=math.cos(th),math.sin(th)
            line(l,[(x+cs*rr,y+sn*rr),(x+cs*(rr-r*.22),y+sn*(rr-r*.22))],(102,217,255,round(a*.66)),2)
    rng=random.Random(719+int(age)//3)
    if style in ('blue_pull','blue_max'):
        # Stones and dust are pulled inward, not drawn over the orb.
        for j in range(15 if style=='blue_max' else 8):
            th=j*2.39996+age*.045;rr=r*(1.18+1.4*((j*.37-age*.022)%1))
            xx=x+math.cos(th)*rr;yy=y+math.sin(th)*rr
            k=(3+j%6)*(1.5 if style=='blue_max' else .8)
            poly(l,[(xx-k,yy),(xx-k*.5,yy-k),(xx+k*.5,yy-k*.7),(xx+k,yy+1),(xx,yy+k)],(78,65,58,min(a,230)))
            line(l,[(xx-k,yy),(xx-k*.5,yy-k),(xx+k*.5,yy-k*.7)],(145,126,105,min(a,210)),2)
    if kind=='red':
        # Compact white-hot center, red aura; short straight speed lines behind it.
        for j in range(8):
            yy=y+rng.uniform(-r*.8,r*.8);xx=x-d*rng.uniform(r*.8,r*2.3)
            line(l,[(xx-d*r*.5,yy),(xx,yy)],(255,85,115,round(a*.55)),2)
    if kind=='purple':
        # Purple-black orb with strong magenta rays from its edge, as at 132s.
        for j in range(9):
            th=j*math.tau/9+age*.035;cs,sn=math.cos(th),math.sin(th)
            rr=r*(1.4+rng.random()*.9)
            pts=[(x+cs*r*.92,y+sn*r*.92)]
            for k in range(1,6):
                rad=r*.92+(rr-r*.92)*k/5;off=rng.uniform(-.12,.12)*r
                pts.append((x+cs*rad-sn*off,y+sn*rad+cs*off))
            line(l,pts,(156,31,250,round(a*.30)),max(2,r*.065));line(l,pts,(241,150,255,round(a*.8)),1)
        if style=='fusion':
            for j in range(3):
                rr=r*(1.10+j*.29+age%12*.025)
                ell(l,x,y,rr,rr,(247,137,255,round(a*.25/(j+1))),2)
    energy(l,x,y,r,age,color,d,kind,a)
    if kind=='red' and age<7:spark(l,x,y,r*1.35,age*.18,(255,236,238,round(a*.65)))
    s.blit(l,(0,0));return True

def fighter_layer(s,f,frame,cam,gy):
    if f.data.id!='gojo':return False
    from characters.gojo import visual_style
    from settings import GROUND_Y
    x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;m=f.move if f.state=='attack' else None
    if not m:s.blit(frame,(round(x-frame.get_width()/2),round(y-gy)));return True
    style=visual_style(m.slot);t=max(0,f.move_f);l=pygame.Surface(s.get_size(),pygame.SRCALPHA);q=min(1,t/max(1,m.startup));power=min(1,(t+1)/max(1,m.startup),max(0,(m.total-t)/max(1,m.recovery)))
    active=m.startup<=t<m.startup+m.active
    lift=0
    if style in ('fusion','purple') and not m.slot.startswith('air_'):
        lift=round((26 if style=='fusion' else 13)*math.sin(math.pi*min(1,t/max(1,m.startup+m.recovery))))
    fy=y-lift
    if t<m.startup:
        if style in ('purple','fusion'):
            # First Blue, then Red; raise both, converge above Gojo, then release.
            if q<.78:
                cy=fy-51-45*q;sep=25+24*math.sin(math.pi*q)
                xx=x-d*sep;yy=cy+5*math.sin(q*8)
                energy(l,xx,yy,10+q*15,t,BLUE,d,'blue')
                if q>.20:
                    rr=(q-.20)/.58
                    energy(l,x+d*sep*(1-.78*rr),cy-8,5+rr*13,t,RED,d,'red')
                for j in range(5):
                    th=j*math.tau/5+t*.10
                    line(l,[(x+math.cos(th)*24,fy-43+math.sin(th)*35),(x+math.cos(th)*30,fy-48+math.sin(th)*44)],(100,238,231,150),3)
            else:
                k=(q-.78)/.22;cy=fy-98+44*k;cx=x+d*24*k
                energy(l,cx,cy,18+k*(37 if style=='fusion' else 18),t,PURPLE,d,'purple')
                for j in range(3):
                    rr=26+k*42+j*11
                    ell(l,cx,cy,rr,rr,(241,151,255,100-j*23),2)
        elif style.startswith('blue'):
            # Raised hand: small blue light forms and floats ahead of Gojo.
            cx=x+d*(9+28*q);cy=fy-(75 if style=='blue_max' else 67)+16*q
            energy(l,cx,cy,4+q*(27 if style=='blue_max' else 13),t,BLUE,d,'blue')
        elif style.startswith('red'):
            energy(l,x+d*(12+22*q),fy-53,3+q*12,t,RED,d,'red')
            for j in range(5):
                ang=j*math.tau/5+t*.16;rr=8+q*14
                line(l,[(x+d*(12+22*q)+math.cos(ang)*rr,fy-53+math.sin(ang)*rr),(x+d*(12+22*q)+math.cos(ang)*(rr+7),fy-53+math.sin(ang)*(rr+7))],(255,113,145,150),1)
        elif style in ('rush','dash','flash','charge'):
            for j in range(7):
                xx=x+(j-3)*7;yy=y-((t*5+j*13)%77)
                line(l,[(xx-d*7,yy+19),(xx,yy),(xx+d*3,yy-10)],(52,163,255,125),3)
    if style=='charge' and active:
        for j in range(11):
            xx=x+(j-5)*4;yy=y-((t*5+j*17)%82)
            line(l,[(xx,yy+17),(xx+2,yy-4)],(64,178,255,145),2)
        for j in range(2):crescent(l,x,y-7,27+j*10,9+j*4,t*.13+j*2,d,BLUE,2.9)
    if style=='barrier':
        for j in range(3):crescent(l,x,y-45,30+j*9,39+j*8,t*.13+j*2,d,BLUE,2.1)
    if style=='domain' and t<m.startup:
        # Restrained white-blue light at the hand seal.
        power0=math.sin(math.pi*q*.5)
        for j in range(2):
            rr=5+power0*11+j*5
            ell(l,x+d*15,y-54,rr,rr,(195,223,255,round(80*power0/(j+1))),1)
    s.blit(l,(0,0));s.blit(frame,(round(x-frame.get_width()/2),round(fy-gy)))
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if active and style in ('quick','arc','rush','dash','flash','rise','ground'):
        idx=(t-m.startup)//max(1,m.rehit);p=(t-m.startup)%max(1,m.rehit)/max(1,m.rehit);col=(65,230,220) if style=='flash' else BLUE
        cy=y-(24 if m.slot.startswith('cr_') else 44);cx=x+d*40
        if style in ('arc','rise','flash','rush'):
            crescent(l,cx,cy,42 if style in ('arc','flash') else 29,23 if style!='rise' else 37,idx*1.1-1.4+p,d,col,span=1.8)
        else:
            for j in range(3):
                yy=cy+(j-1)*5
                line(l,[(x+d*12,yy+4),(cx+d*8,yy)],(112,214,255,190),3)
                line(l,[(x+d*21,yy+3),(cx+d*10,yy)],(239,254,255,240),1)
        if style in ('rush','dash','flash'):
            for j in range(3):
                yy=cy+math.sin(idx*2+j*2)*21
                line(l,[(x-d*43,yy+6),(cx,yy),(cx+d*22,yy-2)],(*col,150),4);line(l,[(x,yy+3),(cx+d*22,yy-2)],(234,249,255,230),1)
        if style=='flash':
            for j in range(6):
                th=j*math.tau/6+t*.23;pts=[(cx+math.cos(th+k*.12)*(10+k*6),cy+math.sin(th+k*.12)*(10+k*6)) for k in range(8)]
                line(l,pts,(22,27,49,185),7);line(l,pts,(56,231,218,220),2)
        if style=='ground':
            ell(l,cx,y-3,50,9,(197,231,255,150),3)
            for j in range(8):
                xx=cx+(j-3)*12;yy=y-8-16*math.sin(j*2+t*.2)
                poly(l,[(xx-4,yy),(xx+1,yy-5),(xx+7,yy-1),(xx+4,yy+4)],(130,125,145,190))
        if p<.5:spark(l,cx,cy,14+8*(1-p),idx*.5,(255,244,198,230))
    if m.projectile and style!='domain' and m.startup<=t<m.startup+12:
        col=PURPLE if style in ('purple','fusion') else RED if style.startswith('red') else BLUE
        p=(t-m.startup)/12
        for j in range(2):
            rr=12+j*9+p*28
            ell(l,x+d*34,y-53,rr,rr,(*col,round(130*(1-p)/(j+1))),2)
    s.blit(l,(0,0));return True

# Vazio Ilimitado is a real procedural battle scene. No reference bitmap is loaded.
@lru_cache(maxsize=3)
def _void_stage(w,h):
    from settings import GROUND_Y, INTERNAL_H
    base=pygame.Surface((w,h),pygame.SRCALPHA)
    horizon=round(h*.65);ground=round(GROUND_Y*h/INTERNAL_H)
    cx=w*.40;cy=h*.36;r=h*.156
    for yy in range(h):
        q=yy/h
        col=(int(5+10*q),int(9+20*q),int(19+35*q),255)
        pygame.draw.line(base,col,(0,yy),(w,yy))
    # Soft volumetric blue corona surrounding a genuinely opaque black center.
    for rr in range(round(r*3.1),round(r*.86),-1):
        q=rr/r;v=math.exp(-((q-1.75)/.54)**2)*.70+math.exp(-((q-2.8)/.20)**2)*.37
        col=(round(5+75*v),round(10+145*v),round(20+205*v),255)
        ell(base,cx,cy,rr,rr,col)
    for j in range(4):
        rr=r*(1.35+j*.48)
        ell(base,cx,cy,rr,rr,(37+j*5,73+j*7,117+j*10,255),2)
    for rr in range(round(r*1.12),round(r*.68),-1):
        q=rr/r;v=math.exp(-((q-1.0)/.055)**2)
        ell(base,cx,cy,rr,rr,(round(2+154*v),round(5+211*v),round(10+244*v),255))
    ell(base,cx,cy,r*.86,r*.86,(2,4,10,255))
    rng=random.Random(72)
    for j in range(340):
        xx=rng.uniform(0,w);yy=rng.uniform(0,horizon)
        if math.hypot(xx-cx,yy-cy)<r*1.13:continue
        v=rng.randrange(55,170);rr=1 if j%23 else 2
        ell(base,xx,yy,rr*.55,rr*.55,(v,v,min(255,v+30),255))
    # Actual navigable floor aligned to the engine ground. Distant fragments give depth.
    for j in range(14):
        xx=j*w/13;yy=horizon-rng.randrange(6,35);z=rng.randrange(8,24)
        if abs(xx-cx)<r*1.2:continue
        poly(base,[(xx-z,yy+3),(xx-4,yy-z*.5),(xx+z,yy),(xx+z*.5,yy+z*.35),(xx-z*.4,yy+z*1.5)],(14,25,44,255))
        line(base,[(xx-z,yy+3),(xx-4,yy-z*.5),(xx+z,yy)],(55,79,109,255),1)
    for yy in range(horizon,h):
        q=(yy-horizon)/max(1,h-horizon)
        glow=math.exp(-((q-.32)/.38)**2)
        col=(round(7+9*glow),round(13+15*glow),round(26+26*glow),255)
        pygame.draw.line(base,col,(0,yy),(w,yy))
    for j in range(-10,11):
        xx=w/2+j*w*.15
        line(base,[(w*.5+(xx-w*.5)*.10,horizon),(xx,h)],(23,41,66,255),1)
    for k in range(1,8):
        yy=horizon+(h-horizon)*(k/7)**2
        line(base,[(0,yy),(w,yy)],(27,48,75,255),1)
    # Broad faint reflection in the floor, not a flat picture pasted over the stage.
    for j in range(4):
        ell(base,cx,ground-13,r*(1.1+j*.48),r*(.13+j*.045),(31+j*5,61+j*5,91+j*7,255),1)
    return base

def unlimited_void(s,t,remaining,elapsed):
    w,h=s.get_size();elapsed=max(0.,elapsed);opacity=min(1.,elapsed/.40,max(0.,remaining/.65))
    bg=_void_stage(w,h).copy();cx=w*.40;cy=h*.36;r=h*.156
    layer=pygame.Surface((w,h),pygame.SRCALPHA)
    # White ink-like clouds along diagonal streams, moving independently of the floor.
    rng=random.Random(883)
    for j in range(48):
        side=-1 if j<24 else 1;phase=(j*.173+elapsed*.08)%1
        xx=cx+side*(r*2.4+phase*w*.48);yy=cy-side*(xx-cx)*.27+math.sin(j*2.3+elapsed*.8)*h*.115
        rr=(4+12*rng.random())*(.5+.5*math.sin(phase*math.pi));alpha=int(80+125*math.sin(phase*math.pi))
        if math.hypot(xx-cx,yy-cy)>r*2.2:
            pts=[(xx+math.cos(k*math.tau/11)*rr*(.6+rng.random()*.55),yy+math.sin(k*math.tau/11)*rr*(.6+rng.random()*.55)) for k in range(11)]
            poly(layer,pts,(222,240,255,alpha))
    for j in range(105):
        th=j*2.399963;u=(j*.137+elapsed*.20)%1;rr=r*1.18+u*max(w,h)*.68
        xx=cx+math.cos(th)*rr;yy=cy+math.sin(th)*rr;length=2+u*20
        if yy<h*.76:line(layer,[(xx,yy),(xx+math.cos(th)*length,yy+math.sin(th)*length)],(219,243,255,round(175*math.sin(math.pi*u))),1 if j%15 else 2)
    for j in range(4):
        q=(elapsed*.32+j/4)%1;rr=r*(1.15+q*2.2)
        ell(layer,cx,cy,rr,rr,(163,223,255,round(85*(1-q))),2)
    if elapsed<.65:
        q=elapsed/.65;rr=r+q*math.hypot(w,h)*.62
        ell(layer,cx,cy,rr,rr,(245,251,255,round(180*math.sin(math.pi*q))),4)
    bg.blit(layer,(0,0));bg.set_alpha(round(255*opacity));s.blit(bg,(0,0))

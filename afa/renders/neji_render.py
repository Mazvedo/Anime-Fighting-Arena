"""Neji's articulated sprite, chakra ribbons and original Hakke effects."""
import math
import random
import pygame
from settings import GROUND_Y
OUT=(30,28,30);WHITE=(245,253,255);CYAN=(102,226,255);BLUE=(39,123,237)

def off(p,x,y):return p[0]+x,p[1]+y

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    if rig.get('hinata_variant'):
        return sprite_hinata(rig,pose,scale,canvas,anchor,J,extent)
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
    b=rig.get('scale',1.0);dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
    def T(p):return round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
    def poly(pts,c,edge=True):
        q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
        if edge:pygame.draw.lines(s,OUT,True,q,max(1,round(scale)))
    def P(p,pts,c,edge=True):poly([off(p,*q) for q in pts],c,edge)
    def ln(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*scale)))
    def circ(p,r,c,edge=True):
        rr=max(1,round(r*b*scale));pt=T(p)
        if edge:pygame.draw.circle(s,OUT,pt,rr+max(1,round(scale)))
        pygame.draw.circle(s,c,pt,rr)
    def limb(a,z,w1,w2,c,hi):
        vx,vy=z[0]-a[0],z[1]-a[1];length=max(.1,math.hypot(vx,vy));nx,ny=-vy/length,vx/length
        p,q,r,u=off(a,nx*w1,ny*w1),off(z,nx*w2,ny*w2),off(z,-nx*w2,-ny*w2),off(a,-nx*w1,-ny*w1)
        poly([p,q,r,u],c);poly([p,q,z,a],hi,False)
    hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];u=pose.get('neji_u',0);style=pose.get('neji_style','');phase=pose.get('neji_phase','');back=pose.get('neji_back',False)
    ivory=(222,224,211);light=(246,246,230);shade=(166,171,158);dark=(93,99,82);skirt=(101,99,73);skhi=(135,133,102);sklo=(63,65,47);hair=(51,43,33);hairhi=(91,75,55);hairlo=(32,28,23);skin=(230,188,155);skinhi=(253,214,180)
    flow=min(15,abs(pose.get('lean',0))*.34)+(8*math.sin(u*47) if style=='rotation' and phase=='hit' else 0)
    # Straight dark hair behind the shoulders, narrowed into the tied tail.
    P(h,[(-9,-7),(-11,2),(-15,14),(-17-flow*.5,23),(-14-flow*.5,34),(-18-flow,41),(-23-flow,55),(-15-flow,49),(-8-flow,39),(-7,27),(2,18),(7,2),(7,-7)],hair)
    P(h,[(-9,-4),(-12,12),(-13-flow*.5,24),(-10-flow*.5,33),(-14-flow,44),(-17-flow,50),(-9-flow,39),(-6,25),(-4,9)],hairhi,False)
    ln(off(h,-11-flow*.5,34),off(h,-6-flow*.5,36),(115,107,85),2)
    for k in ('b','f'):
        kn,an,toe=J['k'+k],J['a'+k],J['toe'+k];hj=J['hj'+k]
        limb(hj,kn,5.8,5.1,ivory,shade if k=='b' else light);limb(kn,an,4.9,3.6,ivory,shade if k=='b' else light)
        q=off(an,(kn[0]-an[0])*.22,(kn[1]-an[1])*.22);limb(q,an,4.0,3.9,dark,sklo)
        ln(off(an,-3,-4),off(an,3,-4),skhi);ln(off(an,-3,-1),off(an,3,-1),sklo)
        P(an,[(-4,-2),(3,-2),(6,0),(8,2),(8,4),(-4,4)],sklo);P(toe,[(-2,-2),(3,-1),(3,2),(-2,2)],skin,False);ln(off(an,-3,3),off(toe,4,3),OUT,2)
        # Long dark split overskirt, follows each thigh; angular folds.
        end=off(kn,(an[0]-kn[0])*.24,(an[1]-kn[1])*.24)
        dx0=end[0]-hj[0];dy0=end[1]-hj[1];ll=max(1,math.hypot(dx0,dy0));nx=-dy0/ll;ny=dx0/ll
        poly([off(hj,nx*7,ny*7),off(hj,-nx*7,-ny*7),off(end,-nx*10-flow*.14,-ny*10),off(end,nx*10-flow*.32,ny*10)],skirt if k=='f' else sklo)
        poly([off(hj,nx*2,ny*2),off(end,nx*9-flow*.32,ny*9),off(end,nx*3-flow*.25,ny*3)],skhi if k=='f' else skirt,False)
    def arm(k):
        e,hand=J['e'+k],J['h'+k];root=off(sh,4 if k=='f' else -4,0)
        limb(root,e,6.2,5.7,ivory,light if k=='f' else shade);limb(e,hand,5.6,4.7,ivory,shade if k=='b' else light)
        vx,vy=hand[0]-e[0],hand[1]-e[1];ll=max(1,math.hypot(vx,vy));nx,ny=-vy/ll,vx/ll;ux,uy=vx/ll,vy/ll
        q=off(hand,-ux*2,-uy*2);ln(off(q,nx*4,ny*4),off(q,-nx*4,-ny*4),shade,1)
        # open hand silhouette with fingertips, not a round boxing fist.
        poly([off(hand,-ux*2+nx*2, -uy*2+ny*2),off(hand,ux*5+nx*2,uy*5+ny*2),off(hand,ux*5-nx*1.5,uy*5-ny*1.5),off(hand,ux*1-nx*3.2,uy*1-ny*3.2),off(hand,-ux*2-nx*1.8,-uy*2-ny*1.8)],skin)
        ln(off(hand,ux*1+nx*.7,uy*1+ny*.7),off(hand,ux*4+nx*.7,uy*4+ny*.7),(166,117,91))
    arm('b')
    poly([off(sh,-10,-3),off(sh,9,-3),off(ch,9,7),off(hip,8,1),off(hip,-9,1)],ivory)
    poly([off(sh,-8,-2),off(ch,-2,5),off(hip,-5,-1),off(hip,-8,-1)],shade,False)
    if not back:
        poly([off(sh,-6,-4),off(sh,1,-4),off(ch,5,10),off(ch,2,13),off(ch,-4,6)],light,False);ln(off(sh,1,-4),off(ch,5,10),shade,1);ln(off(ch,5,10),off(hip,4,-1),shade)
        poly([off(sh,2,-3),off(sh,8,-2),off(ch,7,8),off(ch,4,7)],light,False)
    else:ln(off(sh,-1,-2),off(hip,-2,-1),shade)
    P(hip,[(-10,-5),(9,-5),(9,4),(-10,4)],skirt);ln(off(hip,-8,-3),off(hip,8,-3),skhi,2)
    arm('f')
    if back:
        P(h,[(-10,-7),(-7,-12),(1,-13),(7,-9),(9,-2),(7,7),(-8,9),(-10,2)],hair)
        ln(off(h,-6,-7),off(h,-5,6),hairhi,2)
    else:
        P(h,[(-7,-7),(3,-9),(8,-5),(8,2),(5,7),(0,9),(-5,6),(-7,0)],skin)
        P(h,[(-1,-5),(5,-5),(6,3),(3,7),(-1,6)],skinhi,False)
        # Compact rounded crown and straight face-framing locks.
        P(h,[(-10,4),(-12,-3),(-11,-10),(-7,-14),(-2,-16),(3,-15),(7,-12),(9,-8),(8,-4),(4,-7),(-5,-7),(-5,3),(-7,12),(-11,14)],hair)
        P(h,[(-10,-5),(-9,-10),(-6,-12),(-4,-12),(-6,3),(-8,10),(-9,7)],hairhi,False)
        P(h,[(7,-8),(9,-6),(9,4),(7,10),(6,6),(7,-1)],hairlo)
        P(h,[(-5,-7),(7,-8),(7,-3),(-5,-2)],(93,98,99));P(h,[(-4,-6),(6,-7),(6,-4),(-4,-3)],(219,222,214),False)
        ln(off(h,0,-5),off(h,4,-5),(77,82,82));ln(off(h,1,-6),off(h,1,-4),(77,82,82));ln(off(h,3,-5),off(h,2,-4),(77,82,82))
        # Byakugan: pale lavender-white iris, no black pupil; narrow anime eye.
        P(h,[(1,-.8),(6.6,-1.2),(6,1.8),(2.1,1.5)],(244,244,250));ln(off(h,4.8,-.2),off(h,4.8,1),(198,193,213));ln(off(h,1,-2.1),off(h,6.6,-2.3),hairlo)
        ln(off(h,5.3,2.4),off(h,6.8,3.6),(152,103,82));ln(off(h,2.5,5.8),off(h,5.5,5.6),(113,75,62))
        if pose.get('neji_byakugan'):
            ln(off(h,-1.3,-.2),off(h,-.2,1.5),(151,102,105));ln(off(h,-.2,1.5),off(h,1.1,2.1),(151,102,105));ln(off(h,-.2,1.5),off(h,-1.7,2.5),(151,102,105))
    power=pose.get('neji_power',0)
    if style in ('palm','rush','hakke','burst') and phase=='hit':
        hand=J['h'+pose.get('neji_hand','f')];q=T(hand);r=max(2,round(3.5*scale));pygame.draw.circle(s,(107,206,255),q,r);pygame.draw.circle(s,WHITE,q,max(1,r//2))
        # fine tapered hand trails; effect follows the articulated wrist.
        for j in range(3):ln(off(hand,-10-j*4,-3+j*3),off(hand,4,-1+j),CYAN if j!=1 else WHITE,1)
    return s

def _ell(s,x,y,rx,ry,c,width=0):
    pygame.draw.ellipse(s,c,(round(x-rx),round(y-ry),max(1,round(rx*2)),max(1,round(ry*2))),max(0,round(width)))
def _line(s,pts,c,width=1):pygame.draw.lines(s,c,False,[(round(x),round(y)) for x,y in pts],max(1,round(width)))
def _poly(s,pts,c):pygame.draw.polygon(s,c,[(round(x),round(y)) for x,y in pts])
def _spark(s,x,y,r,a,c=WHITE):
    pts=[(x+math.cos(a+i*math.tau/16)*r*(1 if i%2==0 else .13),y+math.sin(a+i*math.tau/16)*r*(1 if i%2==0 else .13)) for i in range(16)];_poly(s,pts,c)

def field(s,x,y,t,style,power=1):
    """Hakke ground diagram, energy charge, and Kaiten dome. Coordinates are world-screen."""
    if power<=0:return
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA);a=round(210*power)
    if style=='hakke':
        rx,ry=145,39
        for r in (1,.78,.36):_ell(l,x,y,rx*r,ry*r,(63,222,190,a//2),5);_ell(l,x,y,rx*r,ry*r,(158,255,228,a),1)
        for j in range(8):
            theta=j*math.tau/8;cs,sn=math.cos(theta),math.sin(theta);xx=x+cs*rx*.86;yy=y+sn*ry*.86
            for k in range(3):
                r=.75+k*.073;cx=x+cs*rx*r;cy=y+sn*ry*r;vx=-sn*12;vy=cs*4
                for aa,bb in ((-1,1),) if (j>>k)&1 else ((-1,-.23),(.23,1)):_line(l,[(cx+vx*aa,cy+vy*aa),(cx+vx*bb,cy+vy*bb)],(172,255,233,a),2)
        _ell(l,x,y,25,8,(230,255,245,a),2)
    elif style=='charge':
        for j in range(3):_ell(l,x,y,26+j*12+(t%10)*.8,5+j*3,(180,230,255,a),2)
        for j in range(12):
            th=j*math.tau/12+t*.12;rx=20+9*math.sin(j+t*.13);xx=x+math.cos(th)*rx;yy=y-48+math.sin(th)*rx*1.35
            _line(l,[(xx,yy),(xx+math.cos(th)*18,yy+math.sin(th)*18)],(35,122,255,a),5);_spark(l,xx,yy,8,th,(213,250,255,a))
    elif style=='rotation':
        rx=77*power;ry=55*power;cy=y-43*power
        # The reference has a rapidly spinning dome, bright at the base, not a solid orb.
        _ell(l,x,cy,rx,ry,(29,145,241,round(65*power)))
        _ell(l,x,y-6,rx*1.05,ry*.24,(220,250,255,round(175*power)))
        for j in range(10):
            z=(j-4.5)/5;yy=cy+z*ry*.86;rad=rx*math.sqrt(max(.08,1-z*z));theta=t*.32+j*.91
            pts=[]
            for k in range(30):
                th=theta+k*.113;xx=math.cos(th)*rad;pts.append((x+xx,yy+math.sin(th)*ry*.25-xx*.15))
            _line(l,pts,(31,140,245,a),10);_line(l,pts,(74,208,255,a),7);_line(l,pts,(174,244,255,a),4);_line(l,pts,(250,255,255,a),2)
        for j in range(6):
            angle=t*.24+j*math.tau/6;xx=x+math.cos(angle)*rx;yy=y-5+math.sin(angle)*ry*.21
            _line(l,[(xx-18,yy+3),(xx+8,yy)],(229,252,255,a),3)
        _ell(l,x,y-3,rx*1.1,ry*.21,(231,254,255,a),4)
    s.blit(l,(0,0))

def fighter_layer(s,f,frame,cam,gy):
    if f.data.id not in ('neji','hinata'):return False
    x=f.x-cam;y=GROUND_Y-f.alt;t=f.move_f if f.move else f.t
    from characters.neji import spec
    m=f.move if f.state=='attack' else None;cfg=spec(m.slot) if m else None
    style=cfg[6] if cfg else 'charge' if m and m.slot=='cr_sk' else ''
    power=1.0
    if m:power=min(1.,max(0.,(t+1)/max(1,m.startup)),max(0.,(m.total-t)/max(1,m.recovery)))
    if style in ('hakke','charge'):field(s,x,GROUND_Y,t,style,power)
    s.blit(frame,(round(x-frame.get_width()/2),round(y-gy)))
    if style=='rotation':field(s,x,y,t,style,power)
    if style in ('hakke','rush','burst') and m.startup<=t<m.startup+m.active:
        l=pygame.Surface(s.get_size(),pygame.SRCALPHA);idx=(t-m.startup)//max(1,m.rehit);p=(t-m.startup)%max(1,m.rehit)/max(1,m.rehit);d=f.facing
        count=(2 if idx<16 else 4 if idx<64 else 6) if style=='hakke' else 2
        for j in range(count):
            yy=y-45+math.sin(idx*1.4+j*2.5)*16;xx=x+d*(29+j*8);length=22+12*idx%31
            _line(l,[(xx-d*length,yy+3),(xx+d*13,yy)],(54,167,255,130),5);_line(l,[(xx-d*length*.65,yy+2),(xx+d*13,yy)],(230,255,255,210),2)
        if p<.5:_spark(l,x+d*48,y-44,15+13*(1-p),idx*.4,(245,255,255,220))
        if cfg and cfg[2]==128 and idx==127:
            for j in range(3):
                rr=18+j*13+12*p
                _ell(l,x+d*58,y-44,rr,rr*1.25,(115,226,255,180-j*35),3)
            _spark(l,x+d*58,y-44,46,idx*.4,(250,255,255,240))
        s.blit(l,(0,0))
    return True

def projectile(s,p,cam,t):
    if not (p.data.name.startswith('neji:') or p.data.name.startswith('hinata:')):return False
    x=p.x-cam;y=p.y;d=p.facing;a=p.age;w,h=p.data.size;l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    f=min(1,(a+1)/5);alpha=round(245*max(.1,1-a/p.data.lifetime));rx=w*.5*f;ry=h*.49*f
    is_hinata=p.data.name.startswith('hinata:')
    c0=(110,142,245,alpha//2) if is_hinata else (46,139,237,alpha//2)
    c1=(186,220,255,alpha) if is_hinata else (137,225,255,alpha)
    c2=(250,245,255,alpha) if is_hinata else (250,255,255,alpha)
    for j in range(4):
        xx=x-d*j*rx*.32;rr=ry*(1-j*.13);pts=[(xx+d*math.cos(th)*rx*.6, y+math.sin(th)*rr) for th in [-1.42+k*2.84/24 for k in range(25)]]
        _line(l,pts,c0,9-j);_line(l,pts,c1,5-j*.6);_line(l,pts,c2,2)
    for j in range(7):
        yy=y+math.sin(a*.3+j*2.3)*ry*.82;xx=x-d*(rx*.65+(a*4+j*13)%max(1,int(rx)))
        _line(l,[(xx-d*rx*.48,yy),(xx+d*rx*.28,yy)],c1,2)
    s.blit(l,(0,0));return True


def sprite_hinata(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
    b=rig.get('scale',1.0);dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
    def T(p):return round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
    def poly(pts,c,edge=True):
        q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
        if edge:pygame.draw.lines(s,OUT,True,q,max(1,round(scale)))
    def P(p,pts,c,edge=True):poly([off(p,*q) for q in pts],c,edge)
    def ln(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*scale)))
    def limb(a,z,w1,w2,c,hi=None):
        vx,vy=z[0]-a[0],z[1]-a[1];length=max(.1,math.hypot(vx,vy));nx,ny=-vy/length,vx/length
        p,q,r,u=off(a,nx*w1,ny*w1),off(z,nx*w2,ny*w2),off(z,-nx*w2,-ny*w2),off(a,-nx*w1,-ny*w1)
        poly([p,q,r,u],c)
        if hi is not None: poly([p,q,z,a],hi,False)
    hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];u=pose.get('neji_u',0);style=pose.get('neji_style','');phase=pose.get('neji_phase','');back=pose.get('neji_back',False)
    hoodie=(166,147,193);hood_hi=(188,173,211);hood_gray=(222,223,229);hood_sh=(159,161,178)
    pants=(73,83,128);pants_hi=(100,110,157);pants_lo=(46,53,89);sandal=(30,33,44)
    skin=(236,190,164);skinhi=(250,216,190);hair=(30,32,57);hair2=(54,60,92);hair3=(19,21,38)
    eye=(241,240,247);hood_dark=(120,117,141)
    # Hair is anchored to the head and torso, not a long vertical strip.
    # Tips reach the hip, with limited trailing motion in fast poses.
    sway= max(-8,min(8,pose.get('lean',0)*.17)) + (math.sin(u*40)*5 if style=='rotation' and phase=='hit' else 0)
    mid=off(ch,-13-sway*.45,12)
    tip=off(hip,-13-sway,0)
    poly([off(h,-8,-10),off(h,-11,-4),off(h,-11,6),off(mid,-3,-4),off(tip,-5,-7),off(tip,-4,0),off(tip,0,4),off(tip,5,1),off(tip,8,-6),off(mid,8,-2),off(h,6,0),off(h,6,-10)],hair)
    poly([off(h,-8,-7),off(h,-9,5),off(mid,-1,-4),off(tip,-3,-6),off(tip,0,1),off(tip,1,-8),off(mid,2,-5),off(h,-5,-6)],hair2,False)
    poly([off(h,-3,1),off(mid,4,0),off(tip,4,1),off(tip,8,-6),off(mid,8,-2),off(h,6,0)],hair3,False)
    for k in ('b','f'):
        kn,an,toe=J['k'+k],J['a'+k],J['toe'+k];hj=J['hj'+k]
        # pants
        limb(hj,kn,6.2,5.3,pants if k=='f' else pants_lo,pants_hi if k=='f' else None)
        cuff=off(kn,(an[0]-kn[0])*.76,(an[1]-kn[1])*.76)
        limb(kn,cuff,5.2,4.0,pants if k=='f' else pants_lo,pants_hi if k=='f' else None)
        limb(cuff,an,2.9,2.6,skin,skinhi)
        if k=='f':
            # White thigh wrap, moves with leg rather than fixed screen axis.
            for t in (.30,.47,.64):
                q=off(hj,(kn[0]-hj[0])*t,(kn[1]-hj[1])*t)
                vv=(kn[0]-hj[0],kn[1]-hj[1]);ll=max(1,math.hypot(*vv));nx,ny=-vv[1]/ll,vv[0]/ll
                ln(off(q,nx*4.7,ny*4.7),off(q,-nx*4.7,-ny*4.7),(223,225,231),2)
        # ankle strap
        ln(off(an,-2.6,-2),off(an,2.6,-2),sandal,2)
        # sandal
        P(an,[(-5,-1),(3,-1),(6,1),(7,4),(-3,4)],sandal)
        P(toe,[(-2,-2),(4,-1),(4,2),(-2,2)],skinhi,False)
        ln(off(an,-3,3),off(toe,4,3),OUT,2)
    def arm(k):
        e,hand=J['e'+k],J['h'+k];root=off(sh,3 if k=='f' else -3,0)
        sleeve=hood_gray if k=='f' else hood_sh
        limb(root,e,5.7,5.3,sleeve,(241,240,245) if k=='f' else hood_gray)
        cuff=off(e,(hand[0]-e[0])*.72,(hand[1]-e[1])*.72)
        limb(e,cuff,5.2,4.9,sleeve,hood_gray if k=='b' else (241,240,245))
        limb(cuff,hand,4.9,3.8,hoodie,hood_hi)
        vx,vy=hand[0]-e[0],hand[1]-e[1];ll=max(1,math.hypot(vx,vy));nx,ny=-vy/ll,vx/ll;ux,uy=vx/ll,vy/ll
        q=off(hand,-ux*2,-uy*2);ln(off(q,nx*4,ny*4),off(q,-nx*4,-ny*4),(200,200,210),1)
        poly([off(hand,-ux*2+nx*2,-uy*2+ny*2),off(hand,ux*5+nx*2,uy*5+ny*2),off(hand,ux*5-nx*1.5,uy*5-ny*1.5),off(hand,ux*1-nx*3.2,uy*1-ny*3.2),off(hand,-ux*2-nx*1.8,-uy*2-ny*1.8)],skin)
        ln(off(hand,ux*1+nx*.7,uy*1+ny*.7),off(hand,ux*4+nx*.7,uy*4+ny*.7),(173,129,112))
    arm('b')
    # torso / jacket / hood
    poly([off(sh,-10,-3),off(sh,9,-3),off(ch,9,9),off(hip,11,6),off(hip,-10,6),off(ch,-9,9)],hoodie)
    poly([off(sh,-8,0),off(ch,-3,8),off(hip,-6,4),off(hip,-9,5),off(ch,-9,9)],(132,119,159),False)
    poly([off(sh,-14,-7),off(sh,-6,-10),off(ch,-1,-2),off(ch,-5,5),off(sh,-11,-1)],hood_gray)
    poly([off(sh,3,-10),off(sh,13,-6),off(ch,8,4),off(ch,2,1)],hood_gray)
    poly([off(ch,-3,-2),off(ch,4,-2),off(hip,5,6),off(hip,-4,6)],hood_hi,False)
    ln(off(ch,0,-1),off(hip,0,6),hood_dark,1)
    # neck mesh and protector hint
    P(ch,[(-3,-2),(3,-2),(4,3),(-4,3)],(74,76,92),False)
    # Protector is on the neck, clear of the chin.
    neck=off(h,0,11)
    P(neck,[(-4,-2),(5,-2),(5,3),(-4,3)],(42,43,57))
    P(neck,[(-2,-1),(5,-1),(5,2),(-2,2)],(190,195,207),False)
    ln(off(neck,1,0),off(neck,3,0),(80,87,109));ln(off(neck,2,0),off(neck,2,1),(80,87,109))
    # pocket lines
    ln(off(ch,-4,6),off(ch,-4,17),hood_dark,1);ln(off(ch,4,6),off(ch,4,17),hood_dark,1)
    # waist hem
    P(hip,[(-10,4),(11,4),(11,7),(-10,7)],hoodie)
    ln(off(hip,-8,5),off(hip,9,5),hood_hi)
    ln(off(hip,0,3),off(hip,0,6),hood_dark)
    arm('f')
    # Compact head, tidy fringe above the eye, and a single near-side lock.
    if back:
        P(h,[(-9,3),(-10,-6),(-8,-11),(-4,-14),(2,-15),(7,-12),(10,-7),(9,3),(6,9),(-6,9)],hair)
        P(h,[(-8,-6),(-5,-11),(0,-12),(5,-10),(7,-7),(2,-8),(-3,-8)],hair2,False)
    else:
        P(h,[(-7,-7),(-2,-10),(5,-9),(8,-5),(8,0),(9,2),(7,3),(6,7),(3,9),(-2,8),(-6,4),(-7,0)],skin)
        P(h,[(-2,-7),(5,-7),(7,-4),(7,1),(5,5),(3,8),(-1,7),(-3,3)],skinhi,False)
        # Far-side hair ends behind the face, not over the nose/eye.
        P(h,[(-9,3),(-10,-5),(-9,-10),(-6,-13),(-1,-15),(4,-14),(8,-12),(10,-8),(10,-3),(7,-4),(6,-5),(4,-4),(2,-5),(0,-4),(-2,-5),(-4,-4),(-5,0),(-7,6),(-9,9)],hair)
        # Subtle curved highlight clusters, not vertical striped bars.
        P(h,[(-8,-8),(-5,-11),(-2,-12),(-1,-10),(-4,-9),(-6,-6)],hair2,False)
        P(h,[(0,-12),(3,-12),(6,-10),(7,-8),(4,-9),(2,-10)],hair2,False)
        P(h,[(-8,-3),(-6,-4),(-5,2),(-5,7),(-7,14),(-9,16),(-8,9),(-9,4)],hair)
        ln(off(h,-8,0),off(h,-7,9),hair2)
        # Pale iris with a small dark upper eyelid and clear skin around it.
        P(h,[(1,-1.8),(6.9,-2),(7,0),(5.7,1.8),(2.2,1.6)],(237,234,248))
        ln(off(h,1,-2.1),off(h,6.8,-2.2),hair3)
        ln(off(h,4.9,-.8),off(h,4.9,.9),(182,179,206))
        ln(off(h,2,-3.6),off(h,6,-3.3),hair3)
        ln(off(h,7.2,2.2),off(h,6.3,3.2),(172,119,101))
        ln(off(h,3.8,5.6),off(h,5.9,5.5),(140,92,82))
        if pose.get('neji_byakugan'):
            ln(off(h,-2,-.2),off(h,-.5,1.1),(166,113,113));ln(off(h,-.5,1.1),off(h,.8,2),(166,113,113));ln(off(h,-.5,1.1),off(h,-2,2.7),(166,113,113))
    # glove-like chakra on attacks
    if style in ('palm','rush','hakke','burst') and phase=='hit':
        hand=J['h'+pose.get('neji_hand','f')];q=T(hand);r=max(2,round(3.5*scale));pygame.draw.circle(s,(130,205,255),q,r);pygame.draw.circle(s,WHITE,q,max(1,r//2))
        for j in range(3):ln(off(hand,-10-j*4,-3+j*3),off(hand,4,-1+j),(170,228,255) if j!=1 else WHITE,1)
    return s

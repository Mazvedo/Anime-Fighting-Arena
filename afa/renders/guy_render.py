"""Might Guy pixel sprite and pressure, fire and dragon effects."""
import math
import random
import pygame
from settings import GROUND_Y
OUT=(30,28,30);WHITE=(245,253,255);CYAN=(102,226,255);BLUE=(39,123,237)

def off(p,x,y):return p[0]+x,p[1]+y

def sprite(rig,pose,scale,canvas,anchor,J,extent):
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
    hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head']
    gate=pose.get('guy_gate','');red=gate=='red';skin=(207,103,88) if red else (226,183,145);hi=(250,148,126) if red else (249,209,167);shade=(132,65,54) if red else (151,101,74)
    suit=(43,100,76);suitdark=(28,63,52);suitlight=(73,130,98);vest=(110,137,96);vlight=(151,174,124);vdark=(65,89,66);orange=(213,148,65);orangehi=(244,181,91);orangelo=(157,94,44);hair=(25,24,28);hairhi=(66,65,70)
    for k in ('b','f'):
        kn,an,toe=J['k'+k],J['a'+k],J['toe'+k];root=J['hj'+k]
        limb(root,kn,6,5.3,suit,suitdark if k=='b' else suitlight)
        limb(kn,an,5.5,4.3,orange,orangelo if k=='b' else orangehi)
        for z in (.15,.35,.58,.8):
            xx=kn[0]+(an[0]-kn[0])*z;yy=kn[1]+(an[1]-kn[1])*z
            ln((xx-3,yy),(xx+3,yy+1),orangelo)
        P(an,[(-4,-3),(3,-3),(5,0),(9,1),(9,4),(-4,4)],(24,52,72));P(toe,[(-1,-1),(3,-1),(3,2),(-1,2)],skin,False);ln(off(an,-3,3),off(toe,4,3),OUT,2)
        for j in (0,2):ln(off(toe,j,-1),off(toe,j,1),shade)
    def arm(k):
        e,hand=J['e'+k],J['h'+k];root=off(sh,4 if k=='f' else -4,0)
        limb(root,e,5.5,4.8,suit,suitlight if k=='f' else suitdark);limb(e,hand,4.6,3.6,suit,suitlight if k=='f' else suitdark)
        P(hand,[(-3,-3),(2,-4),(4,-2),(4,2),(1,4),(-3,3)],skin);P(hand,[(-2,-2),(2,-3),(3,-1),(0,0)],hi,False);ln(off(hand,1,1),off(hand,3,1),shade)
    arm('b')
    poly([off(sh,-12,-4),off(sh,10,-4),off(ch,10,9),off(hip,9,1),off(hip,-10,1)],vest)
    poly([off(sh,-10,-2),off(ch,-4,3),off(hip,-5,-1),off(hip,-9,-1)],vdark,False)
    poly([off(sh,2,-3),off(sh,9,-2),off(ch,8,8),off(hip,5,-1),off(hip,2,-1)],vlight,False)
    ln(off(sh,1,-3),off(hip,1,1),vdark,2);ln(off(sh,2,-1),off(hip,2,0),vlight)
    P(sh,[(-8,-6),(-3,-7),(-1,-2),(-5,3),(-9,0)],vest);P(sh,[(4,-7),(9,-5),(10,0),(5,3),(3,-1)],vest)
    circ(off(sh,-5,-2),.9,vlight,False);circ(off(sh,7,-2),.9,vlight,False)
    for xx in (-6,4):
        P(ch,[(xx,6),(xx+4,6),(xx+4,16),(xx,16)],vdark);P(ch,[(xx,6),(xx+4,6),(xx+4,8),(xx,8)],vlight,False);ln(off(ch,xx+2,9),off(ch,xx+2,15),vest)
    P(hip,[(-10,-3),(9,-3),(9,3),(-10,3)],vest);ln(off(hip,-8,-1),off(hip,8,-1),vlight,2)
    arm('f')
    # A larger adult jaw, compact fringe, thick angled eyebrows and no arm wraps.
    P(h,[(-7,-8),(3,-9),(8,-5),(8,2),(6,7),(1,10),(-5,7),(-8,2)],skin)
    P(h,[(-1,-6),(5,-5),(7,2),(4,7),(1,8),(-1,4)],hi,False);circ(off(h,-7,1),1.7,skin)
    if red:
        P(h,[(-9,1),(-12,-7),(-10,-14),(-7,-21),(-4,-17),(-1,-24),(2,-20),(5,-26),(8,-19),(12,-17),(10,-11),(10,-5),(6,-3),(3,-7),(-1,-5),(-4,-7),(-6,2)],(104,32,27));ln(off(h,-5,-7),off(h,-4,-17),(211,74,53),2);ln(off(h,3,-9),off(h,5,-21),(239,99,66),2)
    else:
        P(h,[(-9,4),(-12,-3),(-11,-10),(-7,-14),(-1,-16),(5,-14),(9,-10),(10,-5),(7,-3),(4,-5),(1,-4),(-2,-6),(-5,-4),(-6,3)],hair)
        P(h,[(-10,-7),(-7,-12),(-2,-14),(4,-12),(7,-10),(3,-11),(-2,-11),(-7,-9)],hairhi,False)
        for i in range(4):ln(off(h,-7+i*3,-10),off(h,-6+i*3,-8),(171,169,160))
    P(h,[(1,-2),(7,-3),(7,-1),(2,0)],(30,24,25));P(h,[(2,0),(7,-.5),(6,2),(3,2)],(255,255,247))
    if not red:ln(off(h,5,0),off(h,5,1.5),(23,22,23),1)
    ln(off(h,6,2),off(h,7,4),shade);P(h,[(2,5),(7,4),(6,6),(3,7)],(248,246,226));ln(off(h,3,7),off(h,6,6),shade)
    if red:ln(off(h,-1,1),off(h,0,4),shade);ln(off(h,0,4),off(h,2,3),shade)
    phase=pose.get('guy_phase');power=pose.get('guy_power',0);visual=pose.get('guy_visual','');u=pose.get('guy_u',0)
    if phase=='hit' and visual in ('wind','redrush'):
        from renders.lee_fx import ribbon,streak
        x,y=T(J['toef'] if pose.get('guy_foot') else J['hf']);layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        for i in range(3):ribbon(layer,x-10,y,26+i*6,11+i*3,u*21+i*.3,u*21+i*.3+4.1,-.35,(255,250,248,210-i*38),4-i)
        for i in range(4):streak(layer,x+5,y-7+i*5,1,-.12,25+i*6,1.3,(174,218,245,155))
        s.blit(layer,(0,0))
    return s

# Visual effects use arena coordinates, not scaled sprite pixels.
def _poly(s,pts,c):pygame.draw.polygon(s,c,[(round(x),round(y)) for x,y in pts])
def _line(s,pts,c,w=1):pygame.draw.lines(s,c,False,[(round(x),round(y)) for x,y in pts],max(1,round(w)))
def _ell(s,x,y,rx,ry,c,w=0):pygame.draw.ellipse(s,c,(round(x-rx),round(y-ry),max(1,round(rx*2)),max(1,round(ry*2))),max(0,round(w)))
def spark(s,x,y,r,t,c):
    _poly(s,[(x+math.cos(t+i*math.tau/20)*r*(1 if i%2==0 else .16),y+math.sin(t+i*math.tau/20)*r*(1 if i%2==0 else .16)) for i in range(20)],c)
def aura(s,x,y,t,power,red):
    if power<=.02:return
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA);a=round(175*power);rng=random.Random(int(t)//2+45)
    c=(243,18,38) if red else (35,234,77);inner=(255,95,83) if red else (183,255,166)
    for j in range(9):
        xx=x+(j-4)*9;ht=(82+31*math.sin(t*.17+j*2.1)+rng.randint(0,25))*power
        _poly(l,[(xx-15,y),(xx-18,y-ht*.45),(xx-7,y-ht*.72),(xx-9,y-ht*.88),(xx+4,y-ht),(xx+9,y-ht*.6),(xx+15,y-ht*.42),(xx+12,y)],(*c,a//2))
        _poly(l,[(xx-7,y),(xx-9,y-ht*.45),(xx+1,y-ht*.82),(xx+6,y-ht*.35),(xx+8,y)],(*inner,a//2))
    for j in range(21):
        xx=x+rng.uniform(-38,38);yy=y-(t*5+j*17)%125;_line(l,[(xx,yy+15),(xx+2,yy)],(*c,a),2)
    _ell(l,x,y-2,48*power,8,(*inner,a),2);s.blit(l,(0,0))
def dragon(s,x,y,d,t,power=1):
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA);a=round(235*power);rng=random.Random(int(t)//2+8)
    # Dragon silhouette: long tapering serpentine body, swept horns, snout, jaw and teeth.
    def P(pts,c):_poly(l,[(x+d*px,y+py) for px,py in pts],c)
    body=[(-230,-15),(-170,-56),(-106,-54),(-48,-38),(8,-55),(65,-51),(83,-67),(100,-54),(118,-47),(143,-26),(148,-12),(122,-3),(93,-9),(108,9),(139,17),(122,34),(83,34),(48,16),(-5,19),(-66,44),(-134,27),(-190,5)]
    P(body,(206,15,34,a));P([(px*.97,py*.76) for px,py in body],(255,54,61,a));P([(px*.94,py*.48) for px,py in body],(255,124,108,a//2));
    # A serrated mane and overlapping flame-shaped contours, sweeping toward the tail.
    for j in range(14):
        px=-190+j*19;py=-29-12*math.sin(j*.73);q=5*math.sin(t*.2+j)
        P([(px-28,py+7),(px-14,py-13-q),(px+2,py-7),(px+14,py+9),(px-5,py+19)],(245,38,53,a//2))
        P([(px-20,py+5),(px-7,py-7-q),(px+9,py+10),(px-5,py+14)],(255,117,96,a//2))
    P([(60,-37),(49,-77),(80,-56),(92,-49)],(255,112,97,a));P([(89,-42),(116,-37),(102,-23)],(255,246,208,a));P([(102,-36),(109,-32),(103,-26)],(104,13,26,a));P([(105,-8),(145,-11),(122,1),(103,0)],(74,9,24,a));P([(109,-6),(118,-7),(115,2),(126,-9),(135,-10),(130,0)],(255,232,221,a))
    for j in range(17):
        yy=rng.uniform(-35,27);xx=rng.uniform(-185,48);pts=[(x+d*(xx+k*11),y+yy+math.sin(k*1.5+j)*6) for k in range(7)];_line(l,pts,(255,184,163,a//2),3);_line(l,pts,(255,244,231,a),1)
    for j in range(9):
        py=-31+j*8;px=-145+13*math.sin(j*3+t*.1)
        pts=[(x+d*(px+k*14),y+py+9*math.sin(k*.6+j+t*.08)) for k in range(14)]
        _line(l,pts,(255,101,108,a//2),5);_line(l,pts,(255,213,204,a//2),2)
    for j in range(34):
        xx=x+d*rng.uniform(-210,130);yy=y+rng.uniform(-65,65)
        _line(l,[(xx-d*rng.uniform(8,29),yy+3),(xx,yy)],(255,175,152,a//2),1)
    s.blit(l,(0,0))
def projectile(s,p,cam,t):
    if not p.data.name.startswith('guy:'):return False
    style=p.data.name.split(':')[1];x=p.x-cam;y=p.y;d=p.facing;age=p.age;w,h=p.data.size;alpha=round(245*min(1,(age+1)/3,max(.1,(p.data.lifetime-age)/5)));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);rng=random.Random(age//2+123)
    if style=='fire':
        for j in range(9):
            px=x+d*((age*13+j*41)%int(w)-w*.5);py=y+math.sin(j*2.6+age*.29)*h*.36;r=13+7*math.sin(j+age*.2)**2
            for k,col in ((1.5,(213,39,15,alpha//2)),(1,(255,91,13,alpha)),(.61,(255,193,39,alpha)),(.27,(255,251,190,alpha))):
                rr=r*k;pts=[(px-d*rr*2.4,py)]+[(px+d*math.cos(i*math.tau/14)*rr*(.8+rng.random()*.3),py+math.sin(i*math.tau/14)*rr) for i in range(14)];_poly(l,pts,col)
            for z in range(4):
                yy=py+(z-1.5)*r*.53;ll=r*(1.5+rng.random()*1.5)
                _poly(l,[(px-d*ll,yy+4),(px-d*r*.6,yy-r*.22),(px+d*r*.7,yy-r*.25),(px+d*r*.4,yy+r*.28),(px-d*r*.8,yy+r*.33)],(255,146+z*18,28,alpha))
            spark(l,px+d*8,py,r*.8,age*.2,(255,243,181,alpha))
        for j in range(23):
            xx=x+rng.uniform(-w*.5,w*.5);yy=y+rng.uniform(-h*.5,h*.5);_line(l,[(xx-d*5,yy+3),(xx,yy)],(255,207,74,alpha),2)
    elif style=='pressure':
        for j in range(5):
            xx=x+d*((age*14+j*43)%int(w)-w*.5);rx=18+j*3;ry=h*.45
            _ell(l,xx,y,rx,ry,(105,194,242,alpha//3),9);_ell(l,xx+d*2,y,rx,ry,(244,255,255,alpha),4)
        for j in range(12):
            yy=y+rng.uniform(-h*.45,h*.45);_line(l,[(x-d*w*.5,yy),(x+d*w*.5,yy+rng.uniform(-6,6))],(231,251,255,alpha//2),2)
        spark(l,x+d*w*.38,y,34+10*math.sin(age*.5)**2,age*.17,(255,255,255,alpha))
    else:
        # White tiger-shaped mass of compressed air with blue-gray contours and concentric gusts.
        def P(pts,c):_poly(l,[(x+d*px*w/270,y+py*h/170) for px,py in pts],c)
        pts=[(-136,-8),(-96,-32),(-64,-49),(-28,-55),(-8,-75),(15,-64),(28,-45),(55,-59),(80,-43),(98,-18),(130,-1),(125,20),(104,32),(67,35),(45,56),(9,54),(-35,41),(-79,25),(-117,11)]
        P(pts,(96,178,230,alpha//2));P([(a*.97,b*.91) for a,b in pts],(239,251,255,alpha));P([(23,-30),(51,-44),(68,-25),(47,-11)],(129,184,218,alpha));P([(81,-16),(103,-9),(90,-1)],(83,132,170,alpha));P([(91,12),(127,10),(110,25),(86,23)],(97,143,180,alpha));P([(94,13),(103,12),(100,21),(111,11),(121,11),(114,20)],(255,255,255,alpha));
        # Stripes, swept ears, whiskers and curved air-flow around the face.
        for pts2 in [[(13,-56),(30,-45),(19,-22)],[(41,-49),(53,-35),(42,-15)],[(60,-34),(76,-23),(63,-5)],[(6,32),(25,19),(15,48)],[(34,30),(52,13),(47,45)]]:P(pts2,(151,207,237,alpha))
        for j in range(3):
            _line(l,[(x+d*w*.39,y+h*(.045+j*.035)),(x+d*w*.23,y+h*(.02+j*.085))],(104,172,218,alpha),2)
        for j in range(6):_ell(l,x-d*(60+j*14),y,14+j*3,h*(.37+j*.025),(214,246,255,alpha//2),3)
        for j in range(13):
            yy=y+rng.uniform(-h*.5,h*.5);_line(l,[(x-d*w*.6,yy),(x+d*w*.25,yy+2)],(255,255,255,alpha//2),2)
    s.blit(l,(0,0));return True

def fighter_layer(s,f,frame,cam,gy):
    if f.data.id!='might_guy':return False
    from characters.might_guy import spec,animation
    from player import phase_u
    x=f.x-cam;y=GROUND_Y-f.alt;m=f.move if f.state=='attack' else None;cfg=spec(m.slot) if m else None
    pose=animation(m.slot,phase_u(m,f.move_f)) if m and (cfg or m.slot=='cr_sk') else {};power=pose.get('guy_power',0);gate=pose.get('guy_gate','');visual=pose.get('guy_visual','')
    if gate:aura(s,x,y,f.t,power,gate=='red')
    if visual=='dragon' and pose.get('guy_phase')=='hit':dragon(s,x+f.facing*50,y-52,f.facing,f.t,power)
    s.blit(frame,(round(x-frame.get_width()/2),round(y-gy)))
    return True

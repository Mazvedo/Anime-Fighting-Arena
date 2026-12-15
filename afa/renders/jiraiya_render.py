"""Original pixel-art Jiraiya sprite and animated game VFX."""
import math,random
import pygame
from settings import GROUND_Y
OUT=(32,28,29)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
    b=rig.get('scale',1.05);dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
    def T(p):return round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
    def off(p,x,y):return p[0]+x,p[1]+y
    def poly(pts,c,edge=True):
        pts=[T(p) for p in pts];pygame.draw.polygon(s,c,pts)
        if edge:pygame.draw.lines(s,OUT,True,pts,max(1,round(scale)))
    def P(p,pts,c,edge=True):poly([off(p,*q) for q in pts],c,edge)
    def ln(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*scale)))
    def circ(p,r,c,edge=True):
        rr=max(1,round(r*b*scale))
        if edge:pygame.draw.circle(s,OUT,T(p),rr+max(1,round(scale)))
        pygame.draw.circle(s,c,T(p),rr)
    def limb(a,z,w1,w2,c,hi):
        vx,vy=z[0]-a[0],z[1]-a[1];l=max(.1,math.hypot(vx,vy));nx,ny=-vy/l,vx/l
        p,q,r,u=off(a,nx*w1,ny*w1),off(z,nx*w2,ny*w2),off(z,-nx*w2,-ny*w2),off(a,-nx*w1,-ny*w1)
        poly([p,q,r,u],c);poly([p,q,z,a],hi,False)
    hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];sage=bool(pose.get('jir_sage'));fx=pose.get('jir_fx','');u=pose.get('jir_u',0)
    red=(163,62,48);redhi=(206,85,65);redlo=(104,42,39);olive=(137,145,107);olhi=(170,176,132);ollo=(80,90,65);mesh=(79,83,80);skin=(233,182,140);skinhi=(255,212,164);white=(240,239,230);grey=(164,169,166)
    flow=min(15,abs(pose.get('lean',0))*.32)
    # Long hair always behind the shoulders and scroll.
    P(h,[(-10,-10),(-20,-8),(-17,1),(-28,4),(-22,13),(-33-flow,18),(-25-flow,22),(-38-flow,31),(-29-flow,31),(-41-flow,43),(-24-flow,38),(-29-flow,50),(-15,42),(-8,49),(-5,30),(0,19),(3,0)],grey)
    P(h,[(-9,-9),(-18,-5),(-14,4),(-25,9),(-19,15),(-32-flow,22),(-24-flow,24),(-35-flow,35),(-20-flow,29),(-25-flow,43),(-11,36),(-6,45),(-4,25),(0,0)],white,False)
    for j in range(4):ln(off(h,-7-j*3,6+j*3),off(h,-17-flow-j*3,24+j*4),grey)
    # scroll, dark green rolled ends, crimson paper body
    sc=off(hip,-17-flow*.18,-4);P(sc,[(-10,-7),(12,-6),(13,6),(-10,7)],(125,77,65));P(sc,[(-7,-5),(9,-4),(9,0),(-7,-1)],(165,109,83),False)
    circ(off(sc,-10,0),7,ollo);circ(off(sc,-10,0),4.6,(183,145,93));circ(off(sc,12,0),6,(83,94,62));ln(off(sh,-7,1),off(sc,1,-5),(179,159,107),2)
    for k in ('b','f'):
        kn,an,toe=J['k'+k],J['a'+k],J['toe'+k];hj=J['hj'+k]
        limb(hj,kn,6.4,6.1,olive,ollo if k=='b' else olhi)
        end=off(kn,(an[0]-kn[0])*.35,(an[1]-kn[1])*.35);limb(kn,end,6.1,5.3,olive,olhi);limb(end,an,3.7,3.2,mesh,(116,118,107))
        for i in range(1,5):
            q=off(end,(an[0]-end[0])*i/5,(an[1]-end[1])*i/5);ln(off(q,-3,-2),off(q,3,2),(43,47,45));ln(off(q,-3,2),off(q,3,-2),(43,47,45))
        limb(an,toe,3.4,3.0,skin,skinhi);ln(off(an,-4,3),off(toe,4,3),redlo,4);ln(off(an,-4,2),off(toe,4,2),redhi,2);ln(off(an,0,-1),off(toe,-2,2),OUT,2);ln(off(an,-2,4),off(an,-2,6),redlo,2);ln(off(toe,1,4),off(toe,1,6),redlo,2)
    def arm(k):
        e,hand=J['e'+k],J['h'+k];root=off(sh,4 if k=='f' else -5,1)
        limb(root,e,5.6,4.8,olive,olhi if k=='f' else ollo);limb(e,hand,4.1,3.5,mesh,(126,128,115))
        for j in range(1,4):
            q=off(e,(hand[0]-e[0])*j/4,(hand[1]-e[1])*j/4);ln(off(q,-3,-2),off(q,3,2),(42,46,44));ln(off(q,-3,2),off(q,3,-2),(42,46,44))
        circ(hand,3.6,skin);ln(off(hand,-1,-1),off(hand,2,0),(150,103,79));ln(off(hand,-1,1),off(hand,2,2),(150,103,79))
    arm('b')
    poly([off(sh,-10,-3),off(sh,10,-2),off(hip,8,1),off(hip,-8,1)],olive);poly([off(sh,-5,-1),off(ch,3,6),off(hip,-4,0),off(hip,-7,0)],olhi,False)
    ln(off(sh,3,-2),off(ch,-2,7),ollo,2);ln(off(hip,-8,0),off(hip,8,0),(55,57,42),3)
    # Red sleeveless coat, split tails and gold discs.
    poly([off(sh,-11,-3),off(sh,-5,-4),off(hip,-4,0),off(hip,-5-flow*.3,19),off(hip,-14-flow*.5,18),off(hip,-11,0)],red)
    poly([off(sh,5,-4),off(sh,11,-1),off(hip,11,0),off(hip,14-flow*.25,18),off(hip,6-flow*.25,20),off(hip,4,1)],red)
    ln(off(sh,-9,0),off(hip,-12-flow*.3,16),redhi,2);ln(off(sh,9,0),off(hip,11-flow*.25,16),redlo,2)
    circ(off(sh,8,5),2.8,(222,192,99));circ(off(sh,-8,5),2.4,(222,192,99));arm('f')
    # Head and red facial markings; forehead protector separate from hair.
    P(h,[(-7,-6),(4,-8),(8,-3),(8,3),(5,8),(0,9),(-5,6),(-8,0)],skin);P(h,[(0,-5),(5,-4),(6,3),(3,7),(-1,6)],skinhi,False)
    hair=[(-12,3),(-15,-2),(-11,-5),(-17,-10),(-10,-11),(-13,-18),(-6,-15),(-6,-22),(-1,-17),(2,-24),(5,-17),(11,-22),(10,-15),(17,-17),(13,-11),(18,-8),(12,-5),(15,0),(9,-2),(7,-8),(-3,-8),(-5,4),(-7,10),(-10,4)]
    P(h,hair,white);P(h,[(-12,-3),(-7,-9),(-8,4),(-7,10),(-11,5)],grey,False);ln(off(h,-4,-16),off(h,-2,-10),grey);ln(off(h,5,-17),off(h,7,-10),grey)
    P(h,[(-6,-8),(7,-9),(8,-3),(-5,-2)],(145,150,149));P(h,[(-5,-7),(6,-8),(7,-4),(-4,-3)],(218,222,213),False);ln(off(h,1,-7),off(h,1,-4),OUT);ln(off(h,-1,-6),off(h,4,-6),OUT);ln(off(h,3,-7),off(h,3,-4),OUT)
    if sage:P(h,[(0,-2),(7,-2),(7,3),(2,4),(-1,1)],(174,66,62),False)
    ln(off(h,1,-1),off(h,7,-1),OUT,1);ln(off(h,2,0),off(h,6,0),(250,248,230),2);ln(off(h,5,0),off(h,5,1),(225,171,57) if sage else OUT,1)
    ln(off(h,2,2),off(h,1,6),(177,53,47),2);ln(off(h,7,1),off(h,7,5),(177,53,47));ln(off(h,5,3),off(h,7,4),(155,92,71));ln(off(h,3,6),off(h,6,6),OUT)
    if sage:
        for k in (-1,1):
            p=off(sh,k*11,-3);circ(p,4,(120,155,83));circ(off(p,1,-2),1.7,(222,186,74));ln(off(p,-2,1),off(p,2,2),OUT)
        for j in range(5):
            a=u*23+j*2.4;p=off(sh,math.sin(a)*18,-8-(u*70+j*13)%30);circ(p,2.2,(75,197,255),False);circ(off(p,0,-2),1.1,(215,250,255),False)
    if fx in ('rasengan','giant'):
        p=J['hf'];r=7+4*math.sin(math.pi*u);circ(p,r,(36,144,236),False);circ(p,r*.68,(138,226,255),False);circ(p,r*.34,(255,255,255),False)
        for j in range(4):
            a=u*24+j*math.pi/2;ln(off(p,math.cos(a)*r,math.sin(a)*r),off(p,math.cos(a+1.1)*r,math.sin(a+1.1)*r),(222,250,255),1)
    if fx in ('hair','shield'):
        if fx=='shield':
            for j in range(16):
                a=j*math.tau/16;root=off(ch,math.cos(a)*12,math.sin(a)*20);P(root,[(0,-2),(math.cos(a)*16,math.sin(a)*24),(3,2)],white)
        else:
            for j in range(7):P(h,[(-6,-8+j*3),(24+j*2,-6+j*3),(3,-4+j*3)],white)
    return s

def projectile(s,p,cam,t):
    if not p.data.name.startswith('jiraiya:'):return False
    style=p.data.name.split(':',2)[1];x=p.x-cam;y=p.y;a=p.age;d=p.facing;w,h=p.data.size;u=a/max(1,p.data.lifetime);r=random.Random(a//2+103);q=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    def poly(pts,c):pygame.draw.polygon(q,c,[(round(xx),round(yy)) for xx,yy in pts])
    def line(pts,c,width=1):pygame.draw.lines(q,c,False,[(round(xx),round(yy)) for xx,yy in pts],max(1,int(width)))
    def circle(xx,yy,rr,c,width=0):pygame.draw.circle(q,c,(round(xx),round(yy)),max(1,round(rr)),width)
    def ell(xx,yy,rx,ry,c,width=0):pygame.draw.ellipse(q,c,(round(xx-rx),round(yy-ry),max(1,round(rx*2)),max(1,round(ry*2))),width)
    def flash(xx,yy,rad):
        poly([(xx+math.cos(j*math.pi/10+a*.08)*rad*(1 if j%2==0 else .18),yy+math.sin(j*math.pi/10+a*.08)*rad*(1 if j%2==0 else .18)) for j in range(20)],(245,252,255,230))
    if style in ('rasengan','giant'):
        radius=min(w,h)*.47*min(1,.45+a/7)
        circle(x,y,radius+6,(68,151,255,65));circle(x,y,radius,(24,119,231,220));circle(x,y,radius*.85,(69,198,255));circle(x,y,radius*.58,(185,239,255));circle(x,y,radius*.35,(255,255,255))
        for j in range(7):
            theta=a*.24+j*math.tau/7;pts=[(x+math.cos(theta+k*.13)*radius*(.32+k*.045),y+math.sin(theta+k*.13)*radius*(.32+k*.045)) for k in range(15)];line(pts,(242,255,255,230),3 if style=='giant' else 2)
        for j in range(3):ell(x,y,radius*(1.05+j*.08),radius*(.43+j*.12),(181,239,255,170),2)
    elif style in ('fire','oilfire'):
        length=p.cur_len
        for j in range(20):
            f=j/19;xx=x+d*length*f;ry=(8+f*h*.42)*(0.7+.3*abs(math.sin(a*.35+j)))
            poly([(xx-d*17,y-ry*.4),(xx+d*25,y-ry),(xx+d*43,y-ry*.35),(xx+d*52,y),(xx+d*36,y+ry*.66),(xx,y+ry)],(224,64,22,220));ell(xx,y,20+f*13,ry*.73,(255,153,28));ell(xx,y,15+f*10,ry*.35,(255,245,145))
            if j%3==0:circle(xx,y-r.uniform(8,ry+15),r.uniform(2,5),(255,198,45,180))
        if style=='oilfire':line([(x,y+7),(x+d*length,y+12)],(255,253,214),3)
    elif style=='hair':
        for j in range(30):
            xx=x+d*((a*19+j*37)%max(1,p.cur_len));yy=y+r.uniform(-h*.42,h*.42);ln=r.uniform(20,48);poly([(xx-d*ln,yy-2),(xx+d*8,yy),(xx-d*ln,yy+2)],(248,248,239));line([(xx-d*ln,yy+2),(xx+d*8,yy)],(146,159,171))
    elif style=='shield':
        for j in range(26):
            th=j*math.tau/26;xx=x+math.cos(th)*25;yy=y+math.sin(th)*31;poly([(xx-4,yy),(x+math.cos(th)*54,y+math.sin(th)*58),(xx+4,yy)],(230,231,226));line([(xx-4,yy),(x+math.cos(th)*54,y+math.sin(th)*58)],(128,136,143))
    elif style in ('toad','smalltoad'):
        z=1 if style=='toad' else .65;by=min(GROUND_Y,y+65*z);cx=x;cy=by-58*z
        for j in range(11):ell(cx+(j-5)*19*z,by-r.uniform(0,14),22*z,10*z,(216,211,198,165))
        # broad crouched toad, distinct dark vest, gold eye, round shield.
        color=(184,45,111) if style=='toad' else (206,106,48);shade=(109,30,72) if style=='toad' else (130,54,31)
        ell(cx,cy+25*z,79*z,41*z,(34,29,37));ell(cx,cy+20*z,75*z,37*z,color);ell(cx-d*45*z,by-8*z,40*z,18*z,shade);ell(cx+d*38*z,by-8*z,40*z,17*z,color)
        poly([(cx-58*z,cy-18*z),(cx-28*z,cy-28*z),(cx+16*z,cy+36*z),(cx-40*z,cy+51*z)],(42,43,49));line([(cx-47*z,cy-18*z),(cx-25*z,cy+28*z)],(212,211,200),4)
        ell(cx+d*23*z,cy-25*z,51*z,37*z,OUT);ell(cx+d*23*z,cy-25*z,48*z,34*z,color);poly([(cx-10*z,cy-42*z),(cx+d*13*z,cy-67*z),(cx+d*34*z,cy-46*z)],color)
        ell(cx+d*37*z,cy-35*z,8*z,5*z,(245,203,63));ell(cx+d*38*z,cy-35*z,2*z,4*z,OUT);line([(cx+d*4*z,cy-14*z),(cx+d*41*z,cy-9*z),(cx+d*66*z,cy-15*z)],OUT,3)
        if style=='toad':ell(cx+d*69*z,cy+5*z,39*z,51*z,(237,225,188));ell(cx+d*69*z,cy+5*z,35*z,47*z,(192,176,140),2);line([(cx+d*69*z,cy-35*z),(cx+d*69*z,cy+45*z)],(135,105,71),3)
    elif style=='sound':
        for j in range(10):
            f=((a*4+j*43)%max(1,p.cur_len));xx=x+d*f;rr=22+f*.11;ell(xx,y,12+f*.035,rr,(230,225,251,150),2);ell(xx,y,9+f*.035,rr*.92,(255,255,255,180),1)
        for j in range(2):line([(x+d*i*p.cur_len/24,y+math.sin(i*.72+a*.2+j)*13) for i in range(25)],(249,234,255,215),2)
    elif style=='stomach':
        sw,sh=q.get_size();q.fill((105,14,22,220))
        for j in range(22):
            xx=(j*127)%sw;yy=(j*67)%sh;ell(xx,yy,50+18*math.sin(j),35+8*math.cos(j),(149,39,39,220));ell(xx-4,yy-5,31,19,(205,73,46,200));line([(xx-30,yy),(xx,yy-17),(xx+25,yy)],(240,112,61,180),3)
        for j in range(5):ell(x+r.uniform(-110,110),y+r.uniform(-75,75),24,18,(255,173,53,110))
    if p.is_continuous_beam and p.owner.alt>20 and p.owner.move and p.owner.move.slot.startswith('air_'):
        sy=GROUND_Y-p.owner.alt-52; sx=p.owner.x-cam+d*15
        col=(255,167,42,210) if style in ('fire','oilfire') else (221,244,255,175)
        line([(sx,sy),(x+d*min(65,p.cur_len),y)],col,8)
        line([(sx,sy),(x+d*min(65,p.cur_len),y)],(255,253,230,220),3)
    if p.last_hit_age>=0 and a-p.last_hit_age<2:flash(x if not p.is_continuous_beam else x+d*min(p.cur_len,120),y,30)
    if p.life<6:q.set_alpha(max(0,int(p.life*255/6)))
    s.blit(q,(0,0));return True

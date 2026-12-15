"""Rangiku: original articulated side-profile sprite."""
import math
import pygame

INK=(19,20,29)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
    b=float(pose.get('body_scale',rig.get('scale',1.0)));dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
    def T(p):return (round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale))
    def o(p,x,y):return p[0]+x,p[1]+y
    def poly(pts,c,edge=True):
        pts=[T(p) for p in pts];pygame.draw.polygon(s,c,pts)
        if edge:pygame.draw.lines(s,INK,True,pts,max(1,round(scale)))
    def local(p,pts,c,e=True):poly([o(p,*q) for q in pts],c,e)
    def ln(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*scale)))
    def mix(a,z,t):return (a[0]+(z[0]-a[0])*t,a[1]+(z[1]-a[1])*t)
    def limb(a,z,w1,w2,c,shade):
        vx,vy=z[0]-a[0],z[1]-a[1];L=max(.1,math.hypot(vx,vy));nx,ny=-vy/L,vx/L
        p,q,r,u=o(a,nx*w1,ny*w1),o(z,nx*w2,ny*w2),o(z,-nx*w2,-ny*w2),o(a,-nx*w1,-ny*w1)
        poly([p,q,r,u],c);poly([p,q,z,a],shade,False)
    cloth=(37,39,50);shadow=(22,24,34);hi=(69,73,89);white=(244,244,244);gray=(173,178,189)
    skin=(244,207,185);ss=(191,143,129);light=(255,229,211);hair=(28,31,45);hs=(17,20,31);hh=(67,73,92)
    hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head']
    frost=0.0
    def fade(a,b):return a
    hair=(195,116,39);hs=(119,65,31);hh=(247,177,72)
    phase=pose.get('matsumoto_phase',0);sw=math.sin(phase)*3+pose.get('lean',0)*.13
    # Long layered wavy hair behind the shoulders.
    local(h,[(-7,-12),(-13,-7),(-14,4),(-18+sw,13),(-15+sw,19),(-22+sw,28),(-24+sw,37),(-16+sw,44),(-7+sw,42),(-11+sw,38),(-5+sw,30),(-8+sw,23),(-3,14),(4,7),(9,-5),(3,-14)],hair)
    local(h,[(-10,-5),(-11,9),(-15+sw,19),(-12+sw,24),(-18+sw,34),(-15+sw,41),(-9+sw,41),(-12+sw,34),(-7+sw,23),(-8+sw,12),(-4,3)],hs,False)
    for j in range(3):
        pts=[o(h,-10+j*3,-5),o(h,-12+j*3,8),o(h,-15+j*3+sw,17),o(h,-13+j*3+sw,24),o(h,-19+j*3+sw,34),o(h,-15+j*3+sw,40)]
        pygame.draw.lines(s,hh,False,[T(q) for q in pts],max(1,round(scale)))
    # Pink scarf trails behind the body with a different phase from the hair.
    local(sh,[(-7,-1),(-12,1),(-17+sw,14),(-20+sw,28),(-31+sw,40),(-23+sw,43),(-12+sw,29),(-9,13)],(182,75,116))
    local(sh,[(-10,1),(-13,13),(-17+sw,27),(-27+sw,41),(-22+sw,40),(-12+sw,26)],(238,142,173),False)
    # Broad, articulated hakama. Each leg is a continuous fabric panel.
    for k in ('b','f'):
        a,kn,ank,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k];hem=mix(kn,ank,.88)
        limb(hem,ank,3.8,3.1,white,gray)
        local(ank,[(-4,-3),(3,-3),(4,1),(8,2),(9,4),(-4,4)],white)
        ln(o(ank,-4,4),o(toe,3,3),(49,42,36),1.3);ln(o(ank,0,-1),o(toe,1,2),(105,91,74),1.1)
        poly([o(a,-6,-2),o(a,6,-2),o(kn,9,0),o(hem,10,0),o(hem,7,2),o(hem,-6,2),o(hem,-9,0),o(kn,-9,0)],cloth)
        poly([o(a,-5,-1),o(kn,-4,0),o(hem,-4,1),o(hem,-8,0),o(kn,-8,0)],shadow,False)
        poly([o(a,2,0),o(kn,4,1),o(hem,6,0),o(hem,2,1),o(kn,1,2)],hi,False)
        ln(o(kn,-1,3),o(hem,0,-1),shadow,1)
    if frost>.45:
        # Continuous ceremonial gown, following the feet without covering them.
        knees=[J['kf'],J['kb']];ankles=[J['af'],J['ab']]
        left=min(a[0] for a in ankles);right=max(a[0] for a in ankles);bottom=max(a[1] for a in ankles)-5
        midy=(hip[1]+bottom)/2
        skirt=[o(hip,-7,0),o(hip,7,0),(max(right+9,hip[0]+12),midy),(right+10,bottom-3),(right+5,bottom),(left-7,bottom),(left-10,bottom-5),(min(left-8,hip[0]-13),midy)]
        poly(skirt,cloth);poly([skirt[0],skirt[-1],skirt[-2],skirt[-3],(hip[0]-1,bottom-3)],shadow,False)
        for j in range(4):
            p=o(hip,-5+j*3,2);q=(left+(right-left+12)*j/4-4,bottom-2);ln(p,q,(177,190,216),.9)
        ln(o(hip,-5,2),(right+6,bottom-4),(139,153,188),1.8);ln(o(hip,-3,2),(right+8,bottom-5),(251,254,255),1.2)
    def arm(k):
        a=o(sh,3.5 if k=='f' else -4.0,1);e,hand=J['e'+k],J['h'+k];cuff=mix(e,hand,.18);wrist=mix(e,hand,.86)
        limb(a,e,5.7,7.2,cloth,shadow);limb(e,cuff,7.2,7.4,cloth,shadow)
        if frost>.01:
            poly([o(e,-5,-2),o(e,5,-2),o(hand,5,6*frost),o(hand,-9,13*frost),o(e,-8,5)],cloth)
            poly([o(e,-5,0),o(hand,-9,13*frost),o(hand,-3,7*frost)],shadow,False)
        limb(cuff,wrist,3.5,2.7,white,gray)
        # White hem of the loose black sleeve, following the arm.
        vx,vy=hand[0]-e[0],hand[1]-e[1];L=max(.1,math.hypot(vx,vy));nx,ny=-vy/L,vx/L
        ln(o(cuff,nx*6.6,ny*6.6),o(cuff,-nx*6.6,-ny*6.6),white,2)
        ln(mix(a,e,.16),mix(a,e,.78),hi,1.1)
        ln(mix(cuff,wrist,.46),o(wrist,-1,0),gray,1)
        local(hand,[(-2.7,-3),(2,-3),(3.5,-1),(2.8,3),(-1,4),(-3.6,1)],skin)
        ln(o(hand,-1,-.8),o(hand,1.8,.3),ss,.8)
    arm('b')
    # Neck is underneath the white crossed collar, never drawn over it.
    poly([o(h,-4,5),o(h,4,5),o(sh,3,1),o(sh,-3,1)],skin,False)
    poly([o(sh,-9,-2),o(sh,9,-2),o(ch,8,7),o(hip,7,1),o(hip,-7,1),o(ch,-9,7)],cloth)
    poly([o(sh,-8,-1),o(ch,-4,5),o(hip,-4,1),o(hip,-7,1),o(ch,-9,7)],shadow,False)
    poly([o(sh,7,0),o(ch,7,6),o(hip,5,-3),o(ch,3,5)],hi,False)
    poly([o(h,-3.8,6),o(sh,-5,0),o(ch,1,10),o(sh,6,0),o(h,3.5,6),o(ch,1,6)],white)
    ln(o(sh,-3,1),o(ch,1,7),gray,1)
    local(hip,[(-8,-3),(8,-3),(8,2),(-8,2)],white);ln(o(hip,-7,0),o(hip,7,0),gray)
    local(hip,[(-1,-1),(-5,2),(-6,7),(-1,5),(1,2)],white)
    local(hip,[(1,-1),(5,2),(6,7),(2,5),(0,2)],white)
    local(hip,[(-1,-1),(2,-1),(3,2),(1,4),(-2,2)],white)
    # Pink shoulder sash, white obi and long tied fabric.
    poly([o(sh,-8,-2),o(sh,-4,-1),o(ch,-3,8),o(ch,-7,6)],(216,120,157))
    poly([o(hip,2,0),o(hip,8,1),o(hip,9,19),o(hip,6,29),o(hip,2,24),o(hip,4,12)],white)
    ln(o(hip,5,4),o(hip,6,24),gray)
    arm('f')
    if frost>.45:
        # Sculpted layered collar and shoulder fins.
        for d in (-1,1):
            for j in range(3):
                y=-7+j*3
                local(sh,[(d*3,y+5),(d*6,y-4),(d*(13+j),y-7),(d*(11+j),y-1)],(226,235,247))
                ln(o(sh,d*4,y+4),o(sh,d*(12+j),y-3),(147,162,195),1)
        # Ice flower on the chest.
        for j in range(6):
            a=j*math.tau/6;z=o(ch,math.cos(a)*5,5+math.sin(a)*5)
            ln(o(ch,0,5),z,(151,220,231),1)
    # Blade remains in the animated hand, as in the existing moveset.
    a=J['hf'];ang=math.radians(float(pose.get('matsumoto_blade',-45.)));L=max(14.,float(pose.get('sword_len',46.)));vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
    def B(d,n=0):return o(a,vx*d+nx*n,vy*d+ny*n)
    ln(B(-9),B(4),INK,4);ln(B(-8),B(3),fade((105,46,58),(224,228,243)),2.7)
    for j in range(4):ln(B(-7+j*2,-.9),B(-6+j*2,1),(211,191,123),1)
    poly([B(3,-4),B(5,-4),B(6,4),B(3,4)],fade((201,180,116),(190,209,235)))
    if pose.get('matsumoto_ash',0)<.5:
        poly([B(6,-1.8),B(L-5,-1.8),B(L,0),B(L-4,1.4),B(6,1.4)],(171,192,207));ln(B(7,-1),B(L-4,-1),white,1.4)
    local(a,[(-2.7,-3),(2,-3),(3.5,-1),(2.8,3),(-1,4),(-3.6,1)],skin)
    # Side profile, one visible blue eye and a small nose.
    local(h,[(-7,-8),(-2,-11),(5,-9),(8,-5),(8,-1),(10,2),(8,3),(8,5),(5,8),(1,10),(-5,7),(-8,2)],skin)
    local(h,[(-7,-5),(-3,-2),(-2,5),(1,10),(-5,7),(-8,2)],ss,False)
    local(h,[(-13,0),(-13,-7),(-9,-12),(-4,-15),(2,-16),(7,-13),(10,-8),(9,-4),(6,-8),(3,-11),(0,-9),(-3,-4),(-4,3),(-7,9),(-12,12),(-9,5)],hair)
    local(h,[(-11,-6),(-8,-11),(-3,-14),(2,-14),(6,-11),(3,-12),(-1,-11),(-6,-6),(-8,3),(-11,8)],hh,False)
    ln(o(h,-8,-8),o(h,-10,4),hs);ln(o(h,1,-13),o(h,6,-9),hh)
    local(h,[(4,-2),(8,-3),(8,-.5),(5,1)],white,False)
    ln(o(h,4,-2),o(h,8,-3),INK);ln(o(h,7,-2),o(h,7,0),(56,91,139));ln(o(h,4,-4),o(h,7,-5),hs)
    ln(o(h,5,5),o(h,8,5),(133,72,69));ln(o(h,3,7),o(h,5,8),ss)
    return s

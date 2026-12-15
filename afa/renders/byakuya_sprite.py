"""Byakuya: white captain haori, scarf and kenseikan in native-resolution cel shading."""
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
    wind=float(pose.get('coat_wind',0))+abs(pose.get('lean',0))*.22
    scarf=(204,230,218);scarf_shadow=(145,181,171);scarf_light=(240,248,241)
    # Long black hair and flowing scarf behind the body, animated with the pose.
    local(h,[(-11,-7),(-7,-14),(4,-15),(10,-10),(10,0),(5,9),(-1,13),(-5-wind*.2,24),(-13-wind*.4,29),(-16-wind*.35,25),(-10,10)],hair)
    local(h,[(-9,-6),(-7,6),(-12-wind*.3,24),(-8-wind*.2,20),(-3,7)],hh,False)
    for j in range(2):
        a=o(sh,-5+j*7,0);z=o(hip,-18-wind*.85+j*8,25+j*6)
        poly([a,o(a,5,2),o(hip,-10-wind*.4+j*6,9),o(z,6,-2),z,o(hip,-16-wind*.5+j*6,8)],scarf)
        poly([a,o(hip,-16-wind*.5+j*6,8),z,o(z,3,-2),o(hip,-13-wind*.45+j*6,8)],scarf_shadow,False)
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
    # Long white captain coat, with dark inner lining and angular folds.
    for k in ('b','f'):
        side=1 if k=='f' else -1; kn,ank=J['k'+k],J['a'+k];hem=mix(kn,ank,.84)
        top=o(hip,side*7,1);mid=o(kn,side*12-wind*.45,-1);end=o(hem,side*12-wind*.75,0)
        poly([o(top,-4,-2),o(top,4,-1),o(mid,5,0),o(end,4,-1),o(end,0,3),o(mid,-4,2),o(top,-4,7)],white)
        poly([o(top,-3,0),o(mid,-3,0),o(end,0,3),o(mid,0,1),o(top,0,3)],gray,False)
        ln(o(top,3,1),o(mid,4,1),(219,225,234),1.3)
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
    # White haori lapels over the black shihakusho.
    for side in (-1,1):
        a=o(sh,side*8,-2);m=o(ch,side*8,5);z=o(hip,side*8,1)
        poly([o(a,-3,0),o(a,3,0),o(m,3,1),o(z,2,0),o(z,-2,1),o(m,-3,0)],white)
        ln(o(a,1,2),o(m,1,2),gray,1.3);ln(o(m,1,2),o(z,1,0),gray,1)
    arm('f')
    # Scarf wraps the collar and both shoulders, in front of the neck.
    local(sh,[(-11,-4),(-6,-8),(3,-7),(9,-5),(13,0),(7,5),(1,8),(-8,4),(-12,1)],scarf)
    local(sh,[(-10,-2),(-5,1),(1,5),(8,1),(12,0),(7,5),(1,8),(-8,4)],scarf_shadow,False)
    ln(o(sh,-8,-3),o(sh,0,2),scarf_light,2);ln(o(sh,0,2),o(sh,8,-1),scarf_light,2)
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
    a=J['hf'];ang=math.radians(float(pose.get('sword_angle',-38.)));L=max(14.,float(pose.get('sword_len',46.)));vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
    def B(d,n=0):return o(a,vx*d+nx*n,vy*d+ny*n)
    ln(B(-9),B(4),INK,4);ln(B(-8),B(3),fade((116,91,143),(224,228,243)),2.7)
    for j in range(4):ln(B(-7+j*2,-.9),B(-6+j*2,1),(211,191,123),1)
    poly([B(3,-4),B(5,-4),B(6,4),B(3,4)],fade((201,180,116),(190,209,235)))
    if not pose.get('byakuya_release'):
        poly([B(6,-1.8),B(L-5,-1.8),B(L,0),B(L-4,1.4),B(6,1.4)],(171,192,207));ln(B(7,-1),B(L-4,-1),white,1.4)
    local(a,[(-2.7,-3),(2,-3),(3.5,-1),(2.8,3),(-1,4),(-3.6,1)],skin)
    # Compact profile with the signature long diagonal forelock and short black bob.
    local(h,[(-8,-7),(-3,-10),(5,-9),(8,-5),(9,0),(7,4),(3,8),(0,9),(-5,6),(-8,2)],skin)
    local(h,[(-8,-4),(-4,-2),(-2,4),(0,9),(-5,6),(-8,2)],ss,False)
    local(h,[(0,-6),(5,-5),(7,-1),(6,4),(3,7),(0,5)],light,False)
    # Swept black hair, long diagonal forelock, and three pale kenseikan.
    local(h,[(-11,4),(-13,-3),(-12,-9),(-8,-14),(-3,-16),(4,-15),(10,-12),(11,-7),(9,-3),(6,-6),(0,-8),(-5,-5),(-7,3),(-9,10)],hair)
    local(h,[(-11,-7),(-7,-12),(-2,-14),(4,-13),(8,-10),(3,-10),(-4,-11),(-8,-6)],hh,False)
    local(h,[(-1,-12),(2,-11),(4,-6),(5,0),(7,6),(3,3),(1,-2),(-2,-6)],hair)
    ln(o(h,0,-10),o(h,3,-3),hh,1)
    for j in range(3):
        x=-5+j*3
        local(h,[(x,-15),(x+2,-17),(x+4,-15),(x+5,-8),(x+2,-10)],(210,229,224))
        ln(o(h,x+1,-15),o(h,x+3,-10),(119,149,145),.8)
    for j in range(2):
        x=-11+j*2
        local(h,[(x,-8+j),(x+1,-10+j),(x+4,-7+j),(x+3,-4+j)],(221,233,229))
    # Narrow visible eye under the fringe, understated violet iris.
    local(h,[(4,-.8),(7,-1.2),(8,0),(6,1.6),(4,1.2)],white,False)
    ln(o(h,4,-.9),o(h,8,-1.2),INK,1);ln(o(h,6,0),o(h,6,1.3),(104,78,139),1)
    ln(o(h,4,-2.4),o(h,7,-2.7),hs,.8);ln(o(h,3,5),o(h,6,5),(122,79,77),.8)
    return s

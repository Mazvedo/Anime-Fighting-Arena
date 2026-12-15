"""Rukia's shihakusho at native resolution, using Aizen's outlined cel planes."""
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
    frost=max(0.,min(1.,float(pose.get('rukia_frost',1. if pose.get('rukia_bankai_form') else 0.))))
    def fade(a,b):return tuple(round(x+(y-x)*frost) for x,y in zip(a,b))
    cloth=fade(cloth,(244,248,251));shadow=fade(shadow,(168,181,205));hi=fade(hi,(217,225,240))
    hair=fade(hair,(223,219,243));hs=fade(hs,(141,141,185));hh=fade(hh,(248,247,255))
    if frost>.01:
        # Smooth ribbon loops, with a second edge that reads as folded silk.
        t=float(pose.get('rukia_ribbon_phase',0));a=o(sh,-5,1)
        for j in range(4):
            pts=[]
            for i in range(31):
                u=i/30;v=math.sin(math.pi*u);xx=-v*(33+j*8)*frost;yy=(-36+j*24)*v*frost+math.sin(u*math.tau+t+j)*4*v*frost
                pts.append(T(o(a,xx,yy)))
            pygame.draw.lines(s,(144,158,185),False,pts,max(2,round(3*scale)))
            pygame.draw.lines(s,(248,251,255),False,pts,max(1,round(1.8*scale)))
    # Back of the short bob, behind the face and neck.
    local(h,[(-10,6),(-12,0),(-12,-6),(-8,-12),(-2,-15),(4,-15),(10,-11),(12,-5),(11,2),(8,7),(3,8),(-5,8)],hair)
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
        if k=='f' and frost<.45:
            # Thirteenth division badge: gold wood plaque over pale arm bands.
            m=mix(a,e,.32);vx,vy=e[0]-a[0],e[1]-a[1];L=max(.1,math.hypot(vx,vy));vx/=L;vy/=L;nx,ny=-vy,vx
            def B(d,n):return o(m,vx*d+nx*n,vy*d+ny*n)
            for d in (-1,2):ln(B(d,-4.5),B(d,4.5),gray,1.6)
            poly([B(-4,-3),B(-5,1),B(-2,4),B(5,3),B(6,-2),B(2,-4)],(190,165,100));ln(B(-3,-1),B(4,-1),(239,221,166),1);ln(B(-1,1),B(3,2),(96,81,51),1)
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
    a=J['hf'];ang=math.radians(float(pose.get('sword_angle',-38.)));L=max(14.,float(pose.get('sword_len',46.)));vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
    def B(d,n=0):return o(a,vx*d+nx*n,vy*d+ny*n)
    ln(B(-9),B(4),INK,4);ln(B(-8),B(3),fade((105,46,58),(224,228,243)),2.7)
    for j in range(4):ln(B(-7+j*2,-.9),B(-6+j*2,1),(211,191,123),1)
    poly([B(3,-4),B(5,-4),B(6,4),B(3,4)],fade((201,180,116),(190,209,235)))
    poly([B(6,-1.8),B(L-5,-1.8),B(L,0),B(L-4,1.4),B(6,1.4)],(171,192,207));ln(B(7,-1),B(L-4,-1),white,1.4)
    local(a,[(-2.7,-3),(2,-3),(3.5,-1),(2.8,3),(-1,4),(-3.6,1)],skin)
    # Compact profile with the signature long diagonal forelock and short black bob.
    local(h,[(-8,-7),(-3,-10),(5,-9),(8,-5),(9,0),(7,4),(3,8),(0,9),(-5,6),(-8,2)],skin)
    local(h,[(-8,-4),(-4,-2),(-2,4),(0,9),(-5,6),(-8,2)],ss,False)
    local(h,[(0,-6),(5,-5),(7,-1),(6,4),(3,7),(0,5)],light,False)
    # Fringe drawn in separate coherent planes instead of noisy texture.
    local(h,[(-11,5),(-12,-2),(-12,-7),(-8,-12),(-3,-15),(2,-16),(8,-13),(11,-9),(12,-3),(9,-4),(7,-6),(4,-8),(1,-8),(-2,-5),(-5,-2),(-6,4),(-8,7)],hair)
    local(h,[(-11,-6),(-8,-11),(-3,-14),(2,-14),(7,-12),(9,-9),(5,-10),(0,-11),(-5,-8),(-8,-4)],hh,False)
    local(h,[(-11,-1),(-8,-6),(-6,-4),(-6,4),(-8,7),(-10,4)],hs,False)
    local(h,[(-2,-11),(1,-10),(2,-5),(3,0),(5,5),(2,3),(0,-1),(-2,-5)],hair)
    ln(o(h,-1,-9),o(h,0,-4),hh,.8)
    if frost>.45:
        # Crystalline flower/feathers in the pale hair.
        a=o(h,-7,-5)
        for j in range(5):
            th=-2.5+j*.49;vx,vy=math.cos(th),math.sin(th)
            poly([a,o(a,vx*5-vy*2,vy*5+vx*2),o(a,vx*11,vy*11),o(a,vx*5+vy*2,vy*5-vx*2)],(218,250,255),False)
            ln(a,o(a,vx*10,vy*10),(135,205,229),1)
    # Narrow visible eye under the fringe, understated violet iris.
    local(h,[(4,-.8),(7,-1.2),(8,0),(6,1.6),(4,1.2)],white,False)
    ln(o(h,4,-.9),o(h,8,-1.2),INK,1);ln(o(h,6,0),o(h,6,1.3),(104,78,139),1)
    ln(o(h,4,-2.4),o(h,7,-2.7),hs,.8);ln(o(h,3,5),o(h,6,5),(122,79,77),.8)
    # Preserve the ice-colored slash arc from the original attack poses.
    if pose.get('sword_slash_arc'):
        r=min(36.,float(pose.get('slash_radius',28.)));theta=float(pose.get('slash_dir_deg',4.))
        from renders.rukia_ice import crescent,flake
        x,y=T(a);l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        crescent(l,x,y,r*scale,r*scale*.94,math.radians(theta),225)
        for j in range(5):
            ang=math.radians(theta-56+j*28);flake(l,x+math.cos(ang)*r*scale,y+math.sin(ang)*r*scale,2.5*scale,ang,210)
        s.blit(l,(0,0))
    return s

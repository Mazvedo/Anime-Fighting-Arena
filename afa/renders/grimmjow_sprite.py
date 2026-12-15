"""Grimmjow, cel-shaded articulated sprite, including Pantera."""
import math,pygame
INK=(19,24,35)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
    b=rig.get('scale',1);dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
    def T(p):return round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
    def o(p,x,y):return p[0]+x,p[1]+y
    def poly(pts,c,edge=True):
        pts=[T(p) for p in pts];pygame.draw.polygon(s,c,pts)
        if edge:pygame.draw.lines(s,INK,True,pts,max(1,round(scale)))
    def loc(p,pts,c,e=True):poly([o(p,*q) for q in pts],c,e)
    def ln(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*scale)))
    def mix(a,z,t):return a[0]+(z[0]-a[0])*t,a[1]+(z[1]-a[1])*t
    def limb(a,z,w1,w2,c,shade):
        vx,vy=z[0]-a[0],z[1]-a[1];L=max(.1,math.hypot(vx,vy));nx,ny=-vy/L,vx/L
        p,q,r,u=o(a,nx*w1,ny*w1),o(z,nx*w2,ny*w2),o(z,-nx*w2,-ny*w2),o(a,-nx*w1,-ny*w1)
        poly([p,q,r,u],c);poly([p,q,z,a],shade,False)
    pan=pose.get('grimm_pantera',False);wind=pose.get('coat_wind',0);hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head']
    white=(243,246,249);shade=(173,183,199);light=(255,255,255);black=(24,27,37);skin=(239,190,151);ss=(183,123,108);hair=(77,166,222);hh=(169,231,250);hs=(40,94,154)
    if pan:
        pts=[o(hip,-6,4)]+[o(hip,-7-i*3.4,8+math.sin(i*.39+wind*.08)*15+i*.8) for i in range(1,19)]
        for a,z in zip(pts,pts[1:]):ln(a,z,INK,4);ln(a,z,white,2.6)
        # Swept layered mane; five pointed locks with curved silhouettes.
        for i in range(5):
            off=i*3.4;w=wind*.42
            loc(h,[(-5,-13),(-17,-18-off*.2),(-31-w*.5,-13+off*.15),(-43-w-off*.65,-3+off*.65),(-47-w-off*.85,12+off),(-38-w-off*.6,24+off),(-28-w-off*.45,31+off),(-33-w-off*.55,18+off),(-28-w-off*.4,5+off*.4),(-18,-3+off*.3),(-8,4)],hair if i%2==0 else (63,136,194))
            loc(h,[(-8,-12),(-20,-13-off*.2),(-34-w*.7,-5+off*.35),(-42-w-off*.7,9+off),(-36-w-off*.6,3+off),(-27,-5+off*.3)],hh,False)
    for k in ('b','f'):
        a,kn,ank,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k];hem=mix(kn,ank,.91)
        if pan:
            limb(a,kn,6.5,4.8,white,shade);limb(kn,ank,4.7,3,white,shade)
            loc(kn,[(-5,-3),(-10,6),(-5,11),(2,5),(4,0)],white)
        else:
            poly([o(a,-6,-2),o(a,6,-2),o(kn,10,0),o(hem,11,0),o(hem,8,3),o(hem,-8,3),o(hem,-11,0),o(kn,-9,0)],white)
            poly([o(a,-4,-1),o(kn,-3,0),o(hem,-3,3),o(hem,-10,0),o(kn,-8,0)],shade,False)
            ln(o(a,2,2),o(hem,5,1),(194,203,215),1)
        loc(ank,[(-4,-4),(3,-4),(4,0),(9,2),(9,4),(-4,4)],black);ln(o(ank,-2,-2),o(toe,3,2),white,1)
        if pan:
            for j in range(3):ln(o(toe,2+j*2,2),o(toe,4+j*2,5),black,1)
    def arm(k):
        a=o(sh,4 if k=='f' else -4,0);e,z=J['e'+k],J['h'+k];w=mix(e,z,.57)
        limb(a,e,5.9,5.3,white,shade);limb(e,w,5.3,4.1,white,shade);limb(w,z,3.6,2.8,white if pan else skin,shade if pan else ss)
        limb(mix(e,z,.45),w,4.7,4.5,black,black)
        loc(z,[(-3,-3),(2,-3),(4,-1),(3,3),(-2,4),(-4,0)],black if pan else skin)
        if pan:
            for j in range(3):ln(o(z,j-1,1),o(z,4+j,5+j*.5),black,1.2)
    arm('b')
    poly([o(h,-4,4),o(h,4,4),o(sh,4,1),o(sh,-4,1)],skin,False)
    poly([o(sh,-10,-2),o(sh,10,-2),o(ch,9,8),o(hip,8,1),o(hip,-8,1),o(ch,-9,8)],white)
    poly([o(sh,-5,-2),o(sh,5,-2),o(ch,5,9),o(hip,5,-1),o(hip,-5,-1),o(ch,-6,7)],skin,False)
    poly([o(sh,-9,-3),o(sh,-5,-4),o(ch,-5,9),o(hip,-7,0),o(hip,-10,-1)],shade,False)
    for side in (-1,1):
        poly([o(sh,side*9,-3),o(sh,side*5,-6),o(ch,side*5,8),o(ch,side*8,9)],black)
    ln(o(sh,0,3),o(ch,0,7),ss,1);ln(o(ch,-4,4),o(ch,3,4),ss,1)
    pygame.draw.ellipse(s,black,(*T(o(hip,-3,-5)),max(1,round(6*b*scale)),max(1,round(6*b*scale))))
    loc(hip,[(-10,-2),(10,-2),(10,3),(-10,3)],black)
    arm('f')
    if not pan:
        a=J['hf'] if pose.get('grimm_draw') else o(hip,-6,0);ang=math.radians(pose.get('sword_angle',18.) if pose.get('grimm_draw') else 125);v=(math.cos(ang),math.sin(ang));n=(-v[1],v[0]);B=lambda l,w=0:o(a,v[0]*l+n[0]*w,v[1]*l+n[1]*w)
        ln(B(-12),B(4),INK,4);ln(B(-11),B(3),(36,61,119),2.6)
        for j in range(5):ln(B(-10+j*2,-1),B(-9+j*2,1),(185,211,233),.8)
        poly([B(3,-5),B(6,-3),B(6,3),B(3,5)],(154,169,191));poly([B(6,-1.8),B(44,-1.2),B(48,0),B(44,1.4),B(6,1.5)],(161,187,209) if pose.get('grimm_draw') else black);ln(B(7,-.6),B(44,-.6),(237,247,255) if pose.get('grimm_draw') else shade,1)
    loc(h,[(-8,-7),(-3,-10),(5,-9),(8,-5),(9,0),(7,5),(3,9),(-2,8),(-7,5),(-9,0)],skin)
    loc(h,[(-8,-5),(-4,-1),(-3,5),(1,8),(-3,8),(-7,5),(-9,0)],ss,False)
    loc(h,[(-11,1),(-13,-7),(-15,-12),(-9,-10),(-12,-18),(-6,-14),(-5,-22),(-1,-17),(3,-22),(5,-16),(11,-20),(10,-13),(15,-15),(12,-8),(11,-3),(7,-6),(6,-1),(3,-7),(0,-3),(-2,-8),(-5,-2),(-7,-5),(-9,3)],hair)
    loc(h,[(-11,-11),(-8,-15),(-6,-12),(-4,-18),(-1,-13),(3,-17),(5,-12),(10,-15),(8,-9),(3,-10),(-1,-7),(-6,-9)],hh,False)
    ln(o(h,-9,-8),o(h,-6,-3),hs,1);ln(o(h,1,-12),o(h,5,-3),hs,1)
    loc(h,[(2,-1),(7,-2),(8,0),(5,1),(2,1)],light,False);ln(o(h,2,-1),o(h,8,-2),INK,1);ln(o(h,5,-.5),o(h,5,1),(24,141,203),1)
    ln(o(h,3,5),o(h,7,4),INK,1)
    if pan:
        loc(h,[(-8,-6),(-5,-13),(-3,-6),(2,-7),(6,-11),(7,-5),(4,-3),(-4,-3)],white);loc(h,[(-10,-4),(-12,-12),(-6,-6),(-6,0)],(38,144,161))
    else:
        loc(h,[(-8,0),(-5,1),(-4,3),(1,4),(0,7),(-4,8),(-8,5)],white)
        for j in range(3):ln(o(h,-7+j*2,3+j*.5),o(h,-6+j*2,6+j*.3),shade,.8)
    return s

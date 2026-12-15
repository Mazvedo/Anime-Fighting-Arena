"""Subaru: joint-driven lateral sprite, with layered tracksuit cel shading."""
import math
import pygame
INK=(25,23,30)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
    b=float(pose.get('body_scale',rig['scale'])); cx,gy=anchor
    dy=gy-extent(J)*b if pose.get('ground',True) else gy-36*b
    def T(p):return round((cx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
    def o(p,x,y):return p[0]+x,p[1]+y
    def P(pts,c,edge=True):
        q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
        if edge:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
    def Q(p,pts,c,edge=True):P([o(p,*v) for v in pts],c,edge)
    def L(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*b*scale)))
    def mix(a,z,t):return a[0]+(z[0]-a[0])*t,a[1]+(z[1]-a[1])*t
    skin=(240,201,168);ss=(181,132,112);sl=(255,222,188)
    dark=(49,51,61); ds=(29,30,40); dh=(83,85,96); white=(231,231,226); ws=(162,170,182); wh=(253,251,241); orange=(232,150,48); oh=(255,194,85); od=(155,88,31)
    hip,sh,h=J['hip'],J['sh'],J['head'];td=J['tdir'];perp=(-td[1],td[0])
    def body(t,x):return hip[0]+td[0]*t+perp[0]*x,hip[1]+td[1]*t+perp[1]*x
    def BP(coords,col,edge=True):P([body(*v) for v in coords],col,edge)
    def BL(a,z,c,w=1):L(body(*a),body(*z),c,w)
    def tube(a,z,w1,w2,base,shadow,hi,trim=False):
        dx,dy=z[0]-a[0],z[1]-a[1];d=max(.01,math.hypot(dx,dy));n=(-dy/d,dx/d)
        def q(p,w):return o(p,n[0]*w,n[1]*w)
        mid=mix(a,z,.55)
        P([q(a,w1),q(mid,(w1+w2)*.52),q(z,w2),q(z,-w2),q(mid,-(w1+w2)*.5),q(a,-w1)],base)
        P([q(a,w1),q(z,w2),q(z,w2*.27),q(mid,w2*.18),q(a,w1*.18)],shadow,False)
        L(q(mix(a,z,.12),-w1*.55),q(mix(a,z,.72),-w2*.58),hi,.8)
        if trim:L(q(a,-w1*.84),q(z,-w2*.84),orange,.85)
        L(q(mix(a,z,.8),-w2*.55),q(mix(a,z,.9),w2*.22),shadow,.75)
    def leg(k):
        a,kn,z=J['hj'+k],J['k'+k],J['a'+k]
        tube(a,kn,6.0,4.8,dark,ds,dh,True);tube(kn,z,4.8,3.6,dark,ds,dh,True)
        Q(z,[(-4,-5),(4,-5),(5,-1),(10,1),(12,4),(9,6),(-5,6),(-6,3)],ds)
        Q(z,[(-4,-4),(3,-4),(4,0),(8,2),(7,3),(-4,2)],dark,False)
        Q(z,[(3,0),(8,1),(10,3),(7,4),(4,3)],orange,False)
        L(o(z,-4,4),o(z,10,4),orange,1.2);L(o(z,-4,5),o(z,9,5),od,.7)
        for i in range(3):L(o(z,1+i*1.4,-1+i*.5),o(z,4+i*1.4,-.3+i*.5),oh,.65)
    def arm(k):
        a=o(sh,4 if k=='f' else -4,0);e,z=J['e'+k],J['h'+k]
        tube(a,e,5.2,4.2,dark,ds,dh,True);tube(e,z,4.3,3.15,dark,ds,dh,True)
        tube(mix(e,z,.81),z,3.4,3.15,orange,od,oh)
        Q(z,[(-3,-2),(0,-4),(3,-3),(5,0),(3,4),(-1,4),(-4,1)],skin)
        Q(z,[(-3,0),(1,1),(3,3),(-1,4),(-4,1)],ss,False);L(o(z,0,-2),o(z,3,-1),sl,.8);L(o(z,1,0),o(z,3,1),ss,.7)
    leg('b');arm('b');leg('f')
    # Hood, shoulder yoke, white front, seams and zip follow torso rotation.
    BP([(-2,-8),(9,-9),(18,-10),(23,-10),(27,-6),(27,5),(23,10),(13,9),(4,8),(-2,7)],dark)
    BP([(24,-7),(22,-3),(18,-2),(20,-8),(24,-9),(27,-5)],orange)
    BP([(24,3),(20,2),(18,8),(23,9),(27,5)],orange)
    BP([(18,-8),(20,-3),(20,3),(18,8),(5,8),(-1,6),(-1,-7),(9,-8)],white)
    BP([(18,-8),(20,-3),(14,-4),(8,-4),(2,-6),(-1,-7)],ws,False)
    BP([(18,3),(18,7),(6,7),(2,4),(6,3)],wh,False)
    BP([(25,-3),(25,3),(20,2),(18,0),(20,-2)],ds,False)
    BL((18,-8),(20,-3),oh,1.2);BL((20,-3),(20,3),orange,1.5);BL((20,3),(18,8),oh,1.2)
    BL((18,0),(-1,0),ds,1);BL((16,1),(2,1),wh,.7)
    BL((8,-7),(5,-2),ws,.8);BL((8,7),(5,3),ws,.8);BL((4,-7),(1,-4),ds,.9);BL((4,7),(1,5),ds,.9)
    BP([(-2,-7),(0,-8),(1,8),(-2,8)],ds);BL((0,-7),(0,7),dh,.9)
    # Small N chest logo.
    BL((17,4),(13,4),ds,.8);BL((17,4),(13,6),ds,.8);BL((13,6),(17,6),ds,.8)
    arm('f')
    # Profile face and short swept hair; visible eye remains small.
    Q(h,[(-4,3),(4,4),(4,10),(-5,10)],skin)
    Q(h,[(-7,-8),(-3,-12),(5,-11),(8,-7),(8,-3),(10,0),(8,2),(7,6),(2,9),(-4,7),(-8,2)],skin)
    Q(h,[(-7,-7),(-4,-4),(-4,1),(-2,5),(2,9),(-4,7),(-8,2)],ss,False)
    Q(h,[(4,-8),(6,-5),(7,-2),(8,0),(6,2),(4,1)],sl,False)
    Q(h,[(-8,2),(-10,-2),(-9,-7),(-12,-11),(-8,-11),(-10,-16),(-5,-15),(-5,-20),(-1,-17),(2,-21),(4,-17),(9,-18),(8,-14),(12,-13),(10,-9),(10,-6),(7,-5),(5,-9),(2,-6),(0,-10),(-3,-5),(-4,-8),(-6,-3),(-7,2)],(41,42,47))
    Q(h,[(-9,-11),(-5,-15),(-5,-18),(-2,-15),(0,-17),(3,-19),(4,-15),(8,-16),(6,-12),(1,-12),(-2,-9),(-5,-11)],(82,84,85),False)
    for a,z in [((-7,-12),(-4,-8)),((-3,-15),(-1,-11)),((2,-16),(4,-12)),((6,-13),(8,-9))]:L(o(h,*a),o(h,*z),(112,113,108),.7)
    Q(h,[(-7,-3),(-5,-2),(-5,1),(-7,2),(-8,0)],skin);L(o(h,-7,-1),o(h,-6,1),ss,.7)
    Q(h,[(2,-3),(7,-4),(7,-1),(4,0)],(252,247,232),False);L(o(h,2,-4),o(h,8,-5),INK,1);L(o(h,6,-3),o(h,6,-1),(66,61,54),1)
    L(o(h,3,5),o(h,7,4),(121,76,70),.8);L(o(h,5,2),o(h,8,2),ss,.7)
    return s

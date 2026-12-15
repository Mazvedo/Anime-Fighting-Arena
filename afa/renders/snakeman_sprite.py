"""Snakeman's articulated sprite: every part follows the existing fight skeleton.
No external image assets; all shapes are drawn at the native game resolution.
"""
import math
import pygame

INK=(33,20,31); SKIN=(231,177,135); SHADE=(165,106,88); HI=(252,209,169)
HAKI=(16,13,22); HSH=(8,7,14); HMID=(35,23,36); HH=(194,24,64)
HEDGE=(190,21,57); HEDGE_BACK=(113,15,39); HGLINT=(255,235,241)
PANTS=(177,48,38); PS=(104,28,36); PH=(221,73,46)
HAIR=(21,22,29); HAIR_H=(55,55,66); VEST=(28,29,34)
STEAM=(235,237,247); ST_SH=(175,184,213); ST_H=(253,251,247)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface(tuple(round(v*scale) for v in canvas),pygame.SRCALPHA)
    b=float(pose.get('body_scale',rig.get('scale',1.22))); cx,gy=anchor
    dy=gy-extent(J)*b if pose.get('ground',True) else gy-36
    def T(p): return round((cx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
    def P(pts,c,edge=True):
        q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
        if edge:pygame.draw.lines(s,INK if edge is True else edge,True,q,max(1,round(scale)))
    def L(a,z,c,w=1):pygame.draw.line(s,c,T(a),T(z),max(1,round(w*scale)))
    def C(p,r,c):pygame.draw.circle(s,c,T(p),max(1,round(r*b*scale)))
    def Q(o,pts,c,edge=True):P([(o[0]+x,o[1]+y) for x,y in pts],c,edge)
    def mix(a,z,t):return (a[0]+(z[0]-a[0])*t,a[1]+(z[1]-a[1])*t)
    def axis(a,z):
        dx,yy=z[0]-a[0],z[1]-a[1];n=max(.01,math.hypot(dx,yy))
        return lambda t,w:(a[0]+dx*t-yy/n*w,a[1]+yy*t+dx/n*w)
    def segment(a,z,w0,w1,base,shadow,light,back=False):
        f=axis(a,z); wm=max(w0,w1)*1.04
        P([f(0,-w0*.8),f(.18,-wm),f(.45,-wm*.98),f(.82,-w1*1.06),f(1,-w1*.8),f(1,w1*.8),f(.8,w1),f(.43,wm),f(.16,w0),f(0,w0*.75)],base,(HEDGE_BACK if back else HEDGE) if base in (HAKI,HSH) else True)
        P([f(.08,w0*.1),f(.23,w0*.85),f(.48,wm*.88),f(.82,w1*.8),f(.96,w1*.68),f(.9,0),f(.46,-wm*.08)],shadow,False)
        if not back:
            P([f(.15,-wm*.75),f(.35,-wm*.83),f(.62,-w1*.62),f(.79,-w1*.37),f(.53,-wm*.29),f(.3,-wm*.34)],light,False)
        return f
    hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];tx,ty=J['tdir']
    def B(x,y):return hip[0]-ty*x-tx*y,hip[1]+tx*x-ty*y
    def BP(pts,c,edge=True):P([B(*p) for p in pts],c,edge)
    phase=float(pose.get('sn_steam_phase',pose.get('lean',0)*.15+pose.get('hip',(0,0))[1]*.33))
    # A loose, open vapor mantle, behind the body and above the black hair.
    # Offset lobes move with the pose; keep the face and foreground hand clear.
    cloud=[(-16,10,3.1),(-22,6,4.5),(-28,0,5.2),(-27,-7,4.8),(-31,-15,4.4),(-27,-23,5.3),(-22,-30,4.2),(-17,-35,5.0),(-10,-37,4.3),(-5,-35,4.5),(1,-39,5.4),(8,-38,4.2),(14,-35,5.3),(20,-34,3.7),(24,-27,4.6),(26,-20,5.3),(30,-14,4.1),(28,-8,5.4),(23,-1,4.3),(22,5,2.2)]
    nodes=[(h[0]+x+math.sin(phase+i*.71)*1.3,h[1]+y+math.cos(phase+i*.67)*1.1,r) for i,(x,y,r) in enumerate(cloud)]
    # A single flowing ribbon, with irregular scalloped boundaries and a continuous interior.
    for i in range(len(nodes)-1):
        x,y,r=nodes[i];xx,yy,rr=nodes[i+1]
        f=axis((x,y),(xx,yy));P([f(0,-r*.87),f(1,-rr*.87),f(1,rr*.87),f(0,r*.87)],ST_SH,False)
    for x,y,r in nodes:C((x,y),r,ST_SH)
    for i in range(len(nodes)-1):
        x,y,r=nodes[i];xx,yy,rr=nodes[i+1];f=axis((x-.5,y-.7),(xx-.5,yy-.7));P([f(0,-r*.69),f(1,-rr*.69),f(1,rr*.69),f(0,r*.69)],STEAM,False)
    for x,y,r in nodes:C((x-.5,y-.7),r*.76,STEAM)
    for i in (1,4,6,8,10,13,16,18):
        x,y,r=nodes[i];Q((x,y),[(-r*.65,-r*.3),(-r*.48,-r*.7),(0,-r*.81),(r*.6,-r*.52),(r*.27,-r*.26),(-r*.1,-r*.32)],ST_H,False)
    def leg(k):
        back=k=='b';a,n,z=J['hj'+k],J['k'+k],J['a'+k];toe=J['toe'+k]
        f=segment(a,n,8.3 if not back else 7.6,6.4,PANTS if not back else PS,PS,PH,back)
        L(f(.13,-3),f(.68,-4),PS);L(f(.37,2),f(.85,3),PH if not back else PANTS)
        g=segment(n,z,5.7 if not back else 5.1,2.9,HAKI if not back else HSH,HSH,HMID,back)
        # Glossy shin and angular armored bare foot (no sandal).
        P([g(.18,-4.1),g(.34,-4.3),g(.47,-3),g(.36,-1.8)],HH,False)
        L(g(.23,-3.5),g(.28,-3.1),HGLINT)
        L(g(.43,-2.2),g(.68,-.6),HEDGE_BACK if back else HEDGE)
        L(g(.68,-.6),g(.9,-1.1),HEDGE_BACK if back else HEDGE)
        v=axis(z,toe)
        P([v(-.26,-2.8),v(.36,-3.2),v(.94,-1.9),v(1.2,.6),v(.86,2.4),v(.18,2.5),v(-.36,1.4)],HAKI if not back else HSH,HEDGE_BACK if back else HEDGE)
        L(v(.1,-1.8),v(.76,-.8),HEDGE_BACK if back else HEDGE)
        # Irregular fleece trim wrapping the entire knee opening.
        for i in range(6):
            p=f(.95,(i-2.5)*2.3);C(p,2.6,ST_SH);C((p[0]-.35,p[1]-.6),2,STEAM)
        for i in (0,2,4):C(f(.91,(i-2.5)*2.3),1.5,ST_H)
    def arm(k):
        back=k=='b';a=(sh[0]+(-4.3 if back else .4),sh[1]+(.5 if back else 0));e,z=J['e'+k],J['h'+k]
        f=segment(a,e,5.8 if back else 6.5,4.5,SKIN if not back else SHADE,SHADE,HI,back)
        # Armament markings taper upward onto the exposed upper arm.
        P([f(.28,-4.7),f(.55,-5.1),f(.44,-2.2),f(.66,-.4),f(.46,1.9),f(.75,4),f(1,4.6),f(1,-4.6)],HAKI if not back else HSH,HEDGE_BACK if back else HEDGE)
        g=segment(e,z,5.8 if back else 6.6,5.0,HAKI if not back else HSH,HSH,HMID,back)
        P([g(.13,-4.3),g(.29,-5),g(.47,-3.8),g(.41,-2)],HH,False)
        L(g(.22,-4.2),g(.29,-3.7),HGLINT)
        L(g(.38,-1.9),g(.63,-.6),HEDGE_BACK if back else HEDGE)
        L(g(.63,-.6),g(.9,-1.5),HEDGE_BACK if back else HEDGE)
        r=float(pose.get('fist_'+k,6.4 if not back else 5.8))/6.4
        # Closed hand follows the direction of the forearm.
        dx=z[0]-e[0];yy=z[1]-e[1];n=max(.1,math.hypot(dx,yy));ux,uy=dx/n,yy/n
        def F(x,y):return (z[0]+r*(ux*x-uy*y),z[1]+r*(uy*x+ux*y))
        def FP(pts,c,edge=True):P([F(*p) for p in pts],c,edge)
        FP([(-5,-4),(-3,-7),(1,-8),(5,-7),(8,-4),(8,2),(5,6),(-1,7),(-5,4)],HAKI if not back else HSH,HEDGE_BACK if back else HEDGE)
        FP([(-3,-5),(1,-7),(5,-6),(6,-4),(3,-2),(-2,-2)],HMID,False)
        FP([(-4,2),(-1,4),(4,5),(7,2),(5,6),(-1,7)],HSH,False)
        for x in (0,2.8,5.5):L(F(x,-5),F(x,-1),HEDGE_BACK if back else HEDGE)
        L(F(-2,-5.4),F(1,-6.3),HGLINT);L(F(-2,1),F(2,2),HEDGE_BACK if back else HEDGE)
    leg('b');arm('b');leg('f')
    # Red shorts waist and the narrow open black vest.
    BP([(-10,-3),(10,-3),(11,5),(7,9),(0,6),(-7,9),(-11,5)],PANTS)
    BP([(-10,-3),(10,-3),(10,0),(-10,0)],PS,False);L(B(-8,-2),B(8,-2),PH)
    BP([(-8,-3),(-11,-14),(-12,-21),(-8,-26),(-3,-28),(5,-28),(11,-23),(12,-17),(8,-6),(8,-2)],SKIN)
    BP([(-10,-21),(-4,-24),(-1,-19),(-3,-15),(-9,-16)],SHADE,False)
    BP([(0,-22),(6,-25),(10,-21),(10,-17),(5,-15),(0,-17)],HI,False)
    BP([(-6,-14),(-1,-15),(2,-11),(-1,-8),(-5,-10)],SHADE,False)
    for yy in (-13,-9,-5):
        BP([(1,yy),(6,yy-1),(7,yy+2),(3,yy+3),(0,yy+1)],HI,False)
        L(B(0,yy+2),B(5,yy+2),SHADE)
    # The X chest scar is a simple stylized anime marking.
    L(B(-4,-20),B(6,-10),(158,82,80),2);L(B(5,-20),B(-3,-10),(158,82,80),2)
    BP([(-11,-25),(-6,-27),(-5,-18),(-7,-8),(-5,-3),(-13,-5),(-15,-11),(-12,-18)],VEST)
    BP([(-12,-24),(-9,-25),(-10,-17),(-13,-10),(-14,-12)],(57,54,59),False)
    BP([(8,-27),(12,-23),(13,-14),(11,-8),(14,-3),(8,-5),(7,-12),(9,-21)],VEST)
    BP([(9,-25),(11,-23),(10,-15),(9,-10)],(60,56,62),False)
    arm('f')
    # Profile head and flame-shaped black hair, with the face left unobstructed.
    Q(h,[(-4,3),(5,2),(6,10),(0,12),(-5,9)],SHADE)
    Q(h,[(-8,-6),(-5,-10),(3,-10),(7,-7),(8,-3),(8,-1),(11,2),(8,3),(8,6),(5,10),(0,11),(-5,8),(-8,3)],SKIN)
    Q(h,[(-7,-1),(-4,-2),(-2,2),(-5,5),(-7,3)],SHADE,False)
    Q(h,[(0,3),(5,3),(6,7),(3,9),(-1,8)],HI,False)
    Q(h,[(-8,3),(-12,0),(-15,-6),(-13,-11),(-16,-18),(-15,-24),(-11,-20),(-10,-16),(-7,-22),(-9,-29),(-6,-26),(-4,-19),(-1,-24),(-1,-31),(3,-28),(5,-22),(8,-25),(10,-31),(13,-27),(12,-21),(16,-24),(15,-16),(17,-13),(13,-8),(10,-5),(7,-7),(5,-5),(3,-8),(0,-4),(-3,-7),(-6,-2),(-6,3)],HAIR)
    for a in [[(-12,-18),(-10,-11),(-7,-9),(-9,-17)], [(-5,-23),(-3,-17),(-4,-11),(0,-15),(-2,-21)], [(2,-27),(5,-22),(3,-17),(5,-12),(7,-16)], [(10,-23),(9,-18),(12,-15),(9,-10),(12,-12),(14,-17)]]:
        Q(h,a,HAIR_H,False)
    Q(h,[(1,-3),(7,-4),(8,-2),(7,0),(2,0)],INK,False)
    Q(h,[(2,-2.6),(7,-3.3),(6,-.8),(3,-.8)],(250,246,235),False)
    C((h[0]+5.5,h[1]-2.4),1.0,(224,25,43))
    L((h[0]+5.5,h[1]-2.4),(h[0]+5.5,h[1]-2.4),(0,0,0))
    L((h[0]+1,h[1]-5),(h[0]+7,h[1]-6),INK,1.5)
    L((h[0]+2,h[1]+1),(h[0]+4,h[1]+2),SHADE)
    Q(h,[(2,4),(7,3.5),(7,5.6),(4,6),(2,5.5)],INK,False)
    L((h[0]+3,h[1]+4.5),(h[0]+6,h[1]+4.5),(253,247,228))
    # A few vapor wisps at the sides of the waist and behind the ankles.
    for i,(x,y,r) in enumerate([(-16,0,3),(-18,-4,3.7),(-16,-8,3.1)]):
        p=(hip[0]+x+math.sin(phase+i)*1.2,hip[1]+y);C(p,r,ST_SH);C((p[0]-.5,p[1]-.7),r*.75,STEAM)
    if pose.get('luffy_kenbunshoku'):
        C((h[0]+5.5,h[1]-2.4),1.3,(255,65,83))
    L((h[0]+5.5,h[1]-2.4),(h[0]+5.5,h[1]-2.4),(0,0,0))
    if pose.get('luffy_haoshoku'):
        z=J['hf']
        for i in range(6):
            a=phase+i*math.tau/6
            pts=[(z[0]+math.cos(a)*9,z[1]+math.sin(a)*9),(z[0]+math.cos(a+.22)*17,z[1]+math.sin(a+.22)*17),(z[0]+math.cos(a-.10)*23,z[1]+math.sin(a-.10)*23)]
            pygame.draw.lines(s,(225,32,52),False,[T(p) for p in pts],max(1,round(scale*2)))
            pygame.draw.lines(s,INK,False,[T(p) for p in pts],max(1,round(scale)))
    return s

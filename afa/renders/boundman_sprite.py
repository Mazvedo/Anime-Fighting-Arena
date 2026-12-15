"""Boundman's articulated sprite: every part follows the existing fight skeleton.
No external image assets; all shapes are drawn at the native game resolution.
"""
import math
import pygame

INK=(33,20,31); SKIN=(231,177,135); SHADE=(165,106,88); HI=(252,209,169)
HAKI=(16,13,22); HSH=(8,7,14); HMID=(35,23,36); HH=(194,24,64)
HEDGE=(190,21,57); HEDGE_BACK=(113,15,39); HGLINT=(255,235,241)
PANTS=(49,77,151); PS=(25,39,88); PH=(81,117,195)
HAIR=(21,22,29); HAIR_H=(55,55,66); VEST=(166,32,43)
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
    cloud=[(-18,23,3.3),(-26,16,4.8),(-31,7,5.1),(-29,-1,4.6),(-31,-10,4.8),(-24,-17,5.1),(-17,-21,4.3),(-9,-22,3.8),(0,-24,4.4),(8,-22,3.9),(16,-19,4.8),(23,-14,4.5),(28,-7,5.3),(30,1,4.0),(27,9,4.9),(29,16,4.2),(23,23,4.0),(19,28,3.0),(17,32,2.1)]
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
        f=segment(a,n,10.5 if not back else 9.4,8.1,PANTS if not back else PS,PS,PH,back)
        L(f(.13,-3),f(.68,-4),PS);L(f(.37,2),f(.85,3),PH if not back else PANTS)
        g=segment(n,z,6.2 if not back else 5.6,2.5,HAKI if not back else HSH,HSH,HMID,back)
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
            p=f(.95,(i-2.5)*3.0);C(p,2.6,ST_SH);C((p[0]-.35,p[1]-.6),2,STEAM)
        for i in (0,2,4):C(f(.91,(i-2.5)*3.0),1.5,ST_H)
    def fist(z,e,r,back=False):
        dx=z[0]-e[0]; yy=z[1]-e[1]; n=max(.1,math.hypot(dx,yy)); ux,uy=dx/n,yy/n
        def F(x,y):return (z[0]+r*(ux*x-uy*y),z[1]+r*(uy*x+ux*y))
        def FP(pts,c,edge=True):P([F(*p) for p in pts],c,edge)
        edge=HEDGE_BACK if back else HEDGE
        FP([(-.95,-.60),(-.65,-.98),(-.10,-1.09),(.35,-1.12),(.78,-.92),(1.06,-.62),(1.12,.12),(.92,.78),(.45,1.02),(-.27,.97),(-.85,.65)],HAKI if not back else HSH,edge)
        FP([(-.65,-.65),(-.30,-.93),(.35,-1.00),(.75,-.80),(.55,-.55),(-.18,-.43)],HMID,False)
        FP([(-.78,.31),(-.28,.55),(.47,.51),(.94,.23),(.83,.72),(.40,.93),(-.28,.87)],HSH,False)
        for x in (-.19,.20,.59):
            L(F(x,-.92),F(x+.10,-.48),edge);L(F(x+.10,-.48),F(x+.03,-.12),edge)
            FP([(x-.16,-.85),(x-.05,-.94),(x+.09,-.89),(x+.12,-.74),(x-.04,-.71)],HGLINT,False)
        FP([(-.80,.15),(-.58,-.22),(-.27,-.18),(-.05,.17),(-.27,.48),(-.61,.48)],HAKI,edge)
        L(F(-.63,.03),F(-.47,-.09),HGLINT)
        L(F(.98,-.49),F(1.03,-.17),HGLINT)
    def arm(k,override=None):
        back=k=='b'; a=(sh[0]+(-10.5 if back else 8.0),sh[1]+(1 if back else 0)); e,z=J['e'+k],J['h'+k]
        if override:a,e,z=override
        edge=HEDGE_BACK if back else HEDGE
        f=segment(a,e,9.0 if back else 10.8,8.0,HAKI,HSH,HMID,back)
        g=segment(e,z,10.0 if back else 11.3,8.4,HAKI,HSH,HMID,back)
        for t in (f,g):
            L(t(.1,-6),t(.34,-7),edge,1.4);L(t(.34,-7),t(.68,-4.4),edge,1.1)
            P([t(.14,-6.1),t(.23,-7.3),t(.40,-6.6),t(.32,-5.2)],HGLINT,False)
            L(t(.18,4.5),t(.48,6.2),edge,1.2)
        if k=='f' and pose.get('bm_curve_arm'):
            amp=float(pose.get('bm_curve_amp',22))*max(0,min(1,float(pose.get('bm_prog_k',1))))
            dx,dy=z[0]-a[0],z[1]-a[1]
            pts=[a,(a[0]+dx*.25,a[1]+dy*.25),(a[0]+dx*.45,a[1]+dy*.45-amp),(a[0]+dx*.72,a[1]+dy*.72+amp),(a[0]+dx*.86,z[1]),z]
            for u,v in zip(pts,pts[1:]):segment(u,v,8,8,HAKI,HSH,HMID,back)
        r=max(9.3,float(pose.get('fist_'+k,7))*1.35)
        fist(z,e,r,back)
    leg('b');arm('b');leg('f')
    # Inflated torso, dark red open jacket, wide sash and blue shorts.
    BP([(-16,-3),(16,-3),(15,6),(8,10),(0,6),(-8,10),(-16,5)],PANTS)
    BP([(-15,0),(15,0),(8,4),(0,3),(-7,5)],PS,False)
    BP([(-20,-20),(-16,-27),(-6,-30),(7,-30),(16,-26),(20,-18),(20,-9),(15,-2),(0,2),(-15,-2),(-20,-10)],SKIN)
    BP([(-19,-21),(-13,-26),(-10,-18),(-12,-8),(-8,-2),(-16,-4),(-20,-10)],SHADE,False)
    BP([(-9,-26),(0,-27),(2,-22),(-2,-18),(-10,-19)],HI,False)
    BP([(3,-26),(13,-25),(17,-20),(12,-17),(4,-18)],HI,False)
    L(B(-10,-18),B(0,-16),SHADE);L(B(0,-16),B(13,-18),SHADE)
    for yy in (-15,-10,-5):
        BP([(-9,yy),(-2,yy-1),(1,yy+2),(-2,yy+4),(-8,yy+3)],SHADE,False)
        BP([(2,yy),(10,yy-1),(13,yy+1),(9,yy+4),(2,yy+3)],HI,False)
        L(B(2,yy+3),B(9,yy+4),SHADE)
    L(B(-6,-24),B(9,-11),(158,82,80),2);L(B(9,-24),B(-5,-11),(158,82,80),2)
    for sign in (-1,1):
        BP([(sign*16,-26),(sign*8,-28),(sign*5,-23),(sign*9,-21),(sign*12,-24),(sign*14,-20),(sign*17,-18),(sign*19,-20)],(139,30,50),False)
        BP([(sign*16,-15),(sign*11,-18),(sign*13,-12),(sign*17,-9),(sign*14,-6),(sign*19,-8)],(139,30,50),False)
        BP([(sign*16,-27),(sign*20,-24),(sign*21,-12),(sign*19,-2),(sign*15,-6),(sign*16,-17)],VEST)
        L(B(sign*19,-22),B(sign*18,-9),(224,66,67),1.5)
    BP([(-16,-3),(-5,-1),(7,-1),(16,-4),(17,1),(9,4),(-7,4),(-16,1)],(229,184,44))
    L(B(-14,-1),B(12,1),(255,227,104),1.5);L(B(-13,2),B(10,3),(150,105,31))
    BP([(-13,1),(-19,1),(-25,5),(-28,4),(-26,8),(-20,8),(-12,4)],(231,190,46))
    # Straw hat tucked behind the neck.
    Q(h,[(-15,-1),(-12,-8),(-5,-10),(0,-5),(-4,3),(-10,5)],(181,123,37))
    Q(h,[(-15,-1),(-10,-5),(-1,-5),(-3,-2),(-12,3)],(235,194,78))
    L((h[0]-11,h[1]+1),(h[0]-3,h[1]-3),(155,38,40),1.5)
    arm('f')
    # Profile head and flame-shaped black hair, with the face left unobstructed.
    Q(h,[(-4,3),(5,2),(6,10),(0,12),(-5,9)],SHADE)
    Q(h,[(-8,-6),(-5,-10),(3,-10),(7,-7),(8,-3),(8,-1),(11,2),(8,3),(8,6),(5,10),(0,11),(-5,8),(-8,3)],SKIN)
    Q(h,[(-7,-1),(-4,-2),(-2,2),(-5,5),(-7,3)],SHADE,False)
    Q(h,[(0,3),(5,3),(6,7),(3,9),(-1,8)],HI,False)
    Q(h,[(-8,3),(-12,0),(-13,-7),(-10,-9),(-13,-14),(-7,-13),(-8,-18),(-2,-15),(2,-19),(5,-15),(10,-17),(9,-12),(14,-12),(11,-7),(9,-5),(6,-7),(4,-5),(1,-7),(-2,-4),(-5,-6),(-6,3)],HAIR)
    Q(h,[(-10,-10),(-5,-13),(-6,-9),(-2,-6),(-7,-7)],HAIR_H,False)
    Q(h,[(0,-14),(4,-14),(8,-10),(4,-11)],HAIR_H,False)
    # Boundman: pronounced black eye marking, tapering at the outer corner.
    Q(h,[(-.6,-3.6),(2,-4.6),(6.8,-5.0),(8.2,-3.8),(8.5,-1.2),(7.4,1.0),(3.1,1.6),(1.0,.9),(-.7,-.4)],(15,13,20),False)
    Q(h,[(2,-2.6),(7,-3.3),(6,-.8),(3,-.8)],(250,246,235),False)
    C((h[0]+5.5,h[1]-2.4),1.0,(224,25,43))
    L((h[0]+5.5,h[1]-2.4),(h[0]+5.5,h[1]-2.4),(0,0,0))
    L((h[0]+1,h[1]-5),(h[0]+7,h[1]-6),INK,1.5)
    L((h[0]+2,h[1]+1),(h[0]+4,h[1]+2),SHADE)
    # Angry profile grimace: compact curved outline and clenched teeth.
    Q(h,[(-.5,5),(1,3.5),(3,3.1),(7.1,3.6),(7.2,6.1),(5,7.1),(1,7.8),(-.5,6.6)],INK,False)
    Q(h,[(1,5),(2.3,4.15),(5,4.2),(6.15,4.5),(6.1,5.8),(4.8,6.1),(1.3,6.65)],(253,247,228),False)
    L((h[0]+1.1,h[1]+5.6),(h[0]+6,h[1]+5.15),(120,92,82))
    L((h[0]+3.0,h[1]+4.35),(h[0]+3.0,h[1]+5.05),(179,156,143))
    L((h[0]-1.2,h[1]+4.1),(h[0]-.2,h[1]+3.0),SHADE)
    # A few vapor wisps at the sides of the waist and behind the ankles.
    for i,(x,y,r) in enumerate([(-16,0,3),(-18,-4,3.7),(-16,-8,3.1)]):
        p=(hip[0]+x+math.sin(phase+i)*1.2,hip[1]+y);C(p,r,ST_SH);C((p[0]-.5,p[1]-.7),r*.75,STEAM)
    if pose.get('luffy_kenbunshoku'):
        C((h[0]+5.5,h[1]-2.4),1.3,(255,65,83))
    L((h[0]+5.5,h[1]-2.4),(h[0]+5.5,h[1]-2.4),(0,0,0))
    # Preserve the existing animation flags for the special visual forms.
    if pose.get('bm_kong_organ_barrage'):
        phase_b=float(pose.get('bm_barrage_phase',phase)); reach=max(68,math.hypot(J['hf'][0]-sh[0],J['hf'][1]-sh[1]))
        big=float(pose.get('fist_f',20))>=25
        for i in range(6 if big else 4):
            ang=phase_b*math.pi+i*1.05; ln=reach*(.48+.52*abs(math.sin(ang))); yy=-38+(i%4)*24+8*math.sin(ang*2)
            a=(sh[0],sh[1]+yy*.35);e=(a[0]+ln*.52,a[1]+yy*.35);z=(a[0]+ln,a[1]+yy*.65)
            segment(a,e,10,10,HAKI,HSH,HMID);segment(e,z,10,10,HAKI,HSH,HMID)
            fist(z,e, (78 if big else 60)*(1 if i%2==0 else .87))
    elif pose.get('bm_colossal_fist'):
        fist(J['hf'],J['ef'],max(76,float(pose.get('fist_f',76))))
    if pose.get('luffy_haoshoku'):
        z=J['hf']
        for i in range(6):
            a=phase+i*math.tau/6
            pts=[(z[0]+math.cos(a)*9,z[1]+math.sin(a)*9),(z[0]+math.cos(a+.22)*17,z[1]+math.sin(a+.22)*17),(z[0]+math.cos(a-.10)*23,z[1]+math.sin(a-.10)*23)]
            pygame.draw.lines(s,(225,32,52),False,[T(p) for p in pts],max(1,round(scale*2)))
            pygame.draw.lines(s,INK,False,[T(p) for p in pts],max(1,round(scale)))
    return s

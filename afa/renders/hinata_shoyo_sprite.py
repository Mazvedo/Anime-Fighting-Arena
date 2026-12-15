"""Karasuno: shared articulated full-body renderer for Hinata and Kageyama.
All artwork is drawn by the game; the ball has opaque rotating fabric panels.
"""
import math
import pygame
INK=(24,24,34)

def volleyball(s,center,r,angle=0):
    x,y=map(round,center);r=max(3,round(r)); c=(31,49,110)
    def point(a,d=1):return (round(x+r*d*math.cos(a)),round(y+r*d*math.sin(a)))
    pygame.draw.circle(s,INK,(x,y),r+1)
    pygame.draw.circle(s,(230,189,48),(x,y),r)
    for i in range(3):
        a=angle+i*math.tau/3
        # Curving sewn panel: outer arc, then inward sweeping seam.
        pts=[point(a+j*1.05/12) for j in range(13)]
        pts += [point(a+1.05-(j/12)*1.6,1-j/12*.92) for j in range(1,13)]
        pts += [point(a-.55+(j/12)*.55,.08+j/12*.92) for j in range(1,13)]
        pygame.draw.polygon(s,c,pts)
    pygame.draw.arc(s,(255,224,102),(x-r+1,y-r+1,2*r-2,2*r-2),1.6,3.05,1)
    pygame.draw.circle(s,(24,31,60),(x,y),r,1)

def kageyama_pose(mode,u):
    from sprites import full,lerp_pose
    u=max(0,min(1,u));idle=dict(lean=4,arm_f=(14,8),arm_b=(-16,-6),leg_f=(15,-4),leg_b=(-20,0))
    crouch=dict(idle,lean=13,hip=(0,4),leg_f=(44,-28),leg_b=(-20,-25),arm_f=(62,140),arm_b=(42,145))
    if mode=='block': release=dict(idle,lean=-3,arm_f=(164,173),arm_b=(153,165),leg_f=(15,-8),leg_b=(-18,-9))
    elif mode in ('rush','decoy'):release=dict(idle,lean=27,arm_f=(65,130),arm_b=(-35,32),leg_f=(52,-30),leg_b=(-46,-15))
    else:release=dict(idle,lean=-6,arm_f=(145,168),arm_b=(120,165),leg_f=(12,-4),leg_b=(-15,-4))
    if u<.30:a,b,t=idle,crouch,u/.30
    elif u<.56:a,b,t=crouch,release,(u-.30)/.26
    else:a,b,t=release,idle,(u-.56)/.44
    p=lerp_pose(full(a),full(b),t*t*(3-2*t));return p

def _body(s,rig,pose,S,anchor,J,extent):
    kg=rig.get('kageyama',False);B=rig.get('scale',1.02);cx,gy=anchor
    # Ground all poses on the same sole baseline; shared skeleton for both players.
    dy=gy-extent(J)*B-3*B if pose.get('ground',True) else gy-36*B
    def T(p):return (round((cx+p[0]*B)*S),round((dy+p[1]*B)*S))
    def add(p,x,y):return (p[0]+x,p[1]+y)
    def mix(a,b,t):return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
    def P(pts,c,edge=True):
        q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
        if edge:pygame.draw.lines(s,INK,True,q,max(1,round(S*.8)))
    def Q(p,pts,c,edge=True):P([add(p,*v) for v in pts],c,edge)
    def L(a,b,c,w=1):pygame.draw.line(s,c,T(a),T(b),max(1,round(w*S*B)))
    skin=(243,207,173);shad=(191,142,111);lit=(255,230,197);navy=(34,40,58);dark=(22,26,40);fold=(53,61,80);orange=(235,130,39);gold=(255,179,82);white=(242,244,246);gray=(159,166,178)
    hip,sh,h=J['hip'],J['sh'],J['head'];up=J['tdir'];right=(-up[1],up[0]);width=1.08 if kg else .90
    def body(x,y):return (sh[0]+right[0]*x*width-up[0]*y,sh[1]+right[1]*x*width-up[1]*y)
    def torso(pts,c,edge=True):P([body(x,y) for x,y in pts],c,edge)
    def seam(a,b,c,w=1):L(body(*a),body(*b),c,w)
    def tube(a,b,w1,w2,c,shadow,highlight,outline=True):
        dx,dy=b[0]-a[0],b[1]-a[1];n=max(.01,math.hypot(dx,dy));nx,ny=-dy/n,dx/n
        def q(p,w):return add(p,nx*w,ny*w)
        P([q(a,w1),q(b,w2),q(b,-w2),q(a,-w1)],c,outline)
        P([q(a,w1),q(b,w2),q(b,w2*.25),q(a,w1*.3)],shadow,False)
        L(q(a,-w1*.55),q(b,-w2*.6),highlight,.65)
    def leg(k):
        a,kn,z=(J['hj'+k],J['k'+k],J['a'+k]);top=add(a,2 if k=='f' else -2,0);cut=mix(top,kn,.52)
        w=1.07 if kg else .83
        tube(top,kn,4.6*w,3.1*w,skin,shad,lit);tube(kn,z,3.3*w,2.2*w,skin,shad,lit)
        tube(top,cut,5.6*w,5.0*w,navy,dark,fold)
        # orange seam along the outside of the shorts
        dx,dy=cut[0]-top[0],cut[1]-top[1];n=max(.01,math.hypot(dx,dy));nx,ny=-dy/n,dx/n
        L(add(top,nx*4*w,ny*4*w),add(cut,nx*4*w,ny*4*w),orange,1.4)
        tube(mix(top,kn,.84),mix(kn,z,.22),3.9*w,3.6*w,(37,40,48),(23,25,32),(68,72,80))
        tube(mix(kn,z,.86),z,2.8*w,2.8*w,white,gray,white)
        shoe=(35,38,42) if kg else (238,239,242);shoe_s=(71,74,77) if kg else (175,180,189);accent=(164,166,140) if kg else (189,55,48)
        Q(z,[(-3.6,-3.5),(2.7,-3.6),(4.5,-1),(8,0),(9,2.3),(7.5,4.3),(-4,4.3),(-4.5,1)],shoe)
        Q(z,[(-3.5,2),(8,2),(7.5,4),(-4,4)],shoe_s,False)
        L(add(z,-2,-2),add(z,3,0),accent,1);L(add(z,1,-1),add(z,5,1),gray,.7)
    def arm(k):
        a=body(7 if k=='f' else -7,1);e,z=J['e'+k],J['h'+k];e=add(e,2 if k=='f' else -2,0);z=add(z,2 if k=='f' else -2,0)
        w=1.06 if kg else .86
        tube(a,e,3.8*w,2.8*w,skin,shad,lit);tube(e,z,2.9*w,2.1*w,skin,shad,lit)
        cuff=mix(a,e,.44);tube(a,cuff,4.7*w,4.3*w,navy,dark,fold)
        # articulated hands, open during sets/spikes
        opened=pose.get('volley_open',False)
        if opened:
            dx,dy=z[0]-e[0],z[1]-e[1];n=max(.01,math.hypot(dx,dy));ux,uy=dx/n,dy/n;nx,ny=-uy,ux
            tip=add(z,ux*4.5,uy*4.5);tube(z,tip,2.1*w,1.6*w,skin,shad,lit)
            for j in (-1,0,1):L(add(tip,nx*j,ny*j),add(tip,ux*1.6+nx*j*1.3,uy*1.6+ny*j*1.3),skin,.75)
        else:Q(z,[(-2.6,-2.2),(1,-3),(3,-1),(3,2),(1,3.5),(-2.3,2)],skin)
    leg('b');arm('b');leg('f')
    torso([(-8,-2),(-5,-5),(5,-5),(8,-2),(10,4),(8,12),(7,22),(5,25),(-6,25),(-8,21),(-8,10),(-10,4)],navy)
    torso([(-8,2),(-6,4),(-6,18),(-4,24),(-7,23),(-8,18),(-9,6)],dark,False)
    torso([(7,2),(9,4),(7,12),(7,21),(5,24),(4,22),(5,11)],orange,False)
    torso([(-8,2),(-6,4),(-7,11),(-6,22),(-7,22),(-9,6)],orange,False)
    torso([(-4,-5),(0,-1),(4,-5),(5,-3),(0,2),(-5,-3)],orange)
    seam((-4,-4),(0,0),white,.65);seam((0,0),(4,-4),white,.65)
    seam((-5,16),(2,19),fold);seam((-4,23),(4,21),fold);seam((3,3),(5,5),white,.65)
    # Pixel-defined jersey numbers avoid font dependence and read at native scale.
    digits={'1':['010','110','010','010','111'],'0':['111','101','101','101','111'],'9':['111','101','111','001','111']}
    number='9' if kg else '10'; ox=-1.5 if kg else -3.6
    for i,d in enumerate(number):
        for j,row in enumerate(digits[d]):
            for k,v in enumerate(row):
                if v=='1':
                    x=ox+i*4+k;y=7+j*1.45;torso([(x,y),(x+1.2,y),(x+1.2,y+1.5),(x,y+1.5)],white,False)
    arm('f')
    # neck, side-facing face and individual hairstyles
    Q(h,[(-3,4),(3,4),(3,10),(-3,9)],skin);Q(h,[(-3,5),(2,7),(1,9),(-3,8)],shad,False)
    Q(h,[(-7,-7),(-4,-11),(4,-10),(7,-6),(7,-2),(8.4,0),(6,2),(6,5),(2,8),(-2,8),(-6,4),(-7,0)],skin)
    Q(h,[(-7,-5),(-5,-3),(-5,3),(-1,7),(-3,7),(-6,4)],shad,False)
    Q(h,[(-6,-1),(-8,-2),(-8,1),(-6,3),(-5,1)],skin)
    L(add(h,-7,0),add(h,-6,1),shad,.65)
    if kg:
        hair=(23,29,43);hi=(49,59,78)
        Q(h,[(-8,1),(-9,-5),(-8,-10),(-5,-13),(-1,-15),(4,-14),(8,-11),(10,-7),(9,-2),(7,0),(6,-4),(3,0),(1,-4),(-2,-1),(-3,-5),(-6,1)],hair)
        Q(h,[(-7,-8),(-4,-12),(-1,-13),(-3,-9),(-5,-5)],hi,False);Q(h,[(0,-13),(4,-12),(7,-9),(4,-10),(2,-7)],hi,False)
        for a,b in [((-5,-11),(-5,-7)),((-1,-12),(0,-8)),((4,-11),(6,-7))]:L(add(h,*a),add(h,*b),(74,83,102),.55)
    else:
        hair=(239,126,39);shade=(168,77,28);hi=(255,174,79)
        Q(h,[(-8,2),(-10,-2),(-13,-4),(-9,-7),(-13,-11),(-7,-10),(-10,-16),(-4,-13),(-5,-19),(0,-15),(3,-19),(5,-14),(9,-16),(8,-11),(13,-10),(9,-6),(12,-3),(8,-2),(8,1),(4,-4),(2,0),(-1,-5),(-4,-1),(-6,-4)],shade)
        Q(h,[(-10,-5),(-7,-8),(-10,-12),(-5,-11),(-7,-15),(-2,-13),(-3,-17),(1,-14),(3,-17),(5,-12),(8,-14),(7,-10),(11,-9),(7,-6),(9,-4),(5,-5),(3,-2),(1,-7),(-2,-3),(-4,-6),(-7,-4)],hair,False)
        for pts in [[(-7,-12),(-4,-10),(-2,-7)], [(-2,-14),(0,-11),(1,-8)],[(3,-14),(5,-10),(4,-7)],[(8,-9),(6,-7),(8,-6)]]:Q(h,pts,hi,False)
    # small single visible eye, no oversized whites
    L(add(h,2,-2.6),add(h,6,-3 if kg else -2.9),INK,.75)
    Q(h,[(2.6,-1.6),(6,-1.7),(5.6,.2),(3.2,.15)],white,False)
    L(add(h,4.9,-1.5),add(h,4.9,.1),(35,56,86) if kg else (96,58,29),.9)
    L(add(h,2.4,-1.9),add(h,6,-2),INK,.65)
    if kg:L(add(h,2,4.5),add(h,5,4.1),(117,74,64),.7)
    else:
        Q(h,[(1.7,3.5),(5.8,3.1),(5,5.1),(3.3,5.7),(2,4.7)],(119,64,54),False)
        L(add(h,2.5,3.8),add(h,5.2,3.5),white,.7)
    if pose.get('ball_size') and not kg:
        hand=J['hb'] if pose.get('ball_hand')=='back' else J['hf'];off=pose.get('ball_offset',(4,-8));volleyball(s,T(add(hand,*off)),pose['ball_size']*B*S,pose.get('hinata_phase',0)*12)

def draw_kageyama(s,anchor,scale=1,mode='set',phase=.5,ball=False):
    from sprites import skeleton,_extent
    p=kageyama_pose(mode,phase);p['volley_open']=True
    _body(s,{'kageyama':True,'scale':1.17},p,scale,anchor,skeleton(p),_extent)
    if ball:
        x,y=anchor;volleyball(s,((x+10)*scale,(y-91-22*math.sin(math.pi*phase))*scale),6*scale,phase*10)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface(tuple(round(x*scale) for x in canvas),pygame.SRCALPHA)
    mode=pose.get('kageyama_mode');u=float(pose.get('kageyama_phase',0))
    if mode:
        # Same ground as Hinata, not a miniature attached to his torso.
        x,y=anchor;entry=min(1,u/.18);exit=max(0,(u-.82)/.18)
        ax=x-48-26*(1-entry)-24*exit;ay=y
        if mode=='block':ay-=18*max(0,math.sin(math.pi*u))
        draw_kageyama(s,(ax,ay),scale,mode,u,ball=mode=='set' and u<.20 and not pose.get('volley_arc') and not pose.get('ball_size'))
    _body(s,rig,pose,scale,(anchor[0],anchor[1]-pose.get('hinata_lift',0)),J,extent)
    if pose.get('volley_arc'):
        x,y=pose['volley_arc'];volleyball(s,((anchor[0]+x)*scale,(anchor[1]+y)*scale),6.5*scale,pose.get('hinata_phase',0)*24)
    return s

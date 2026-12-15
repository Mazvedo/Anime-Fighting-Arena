"""Native pixel-art renderer for Jonathan Joestar (no Stand).
Keeps the JoJo lateral style used by the other JoJo characters while adding
Hamon-themed impact and projectile VFX.
"""
import math
import pygame
from renders import jojo_gojo_style as gs
OUT=(19,17,27)


def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
    B=rig.get('scale',1.08)
    dx=anchor[0]
    dy=anchor[1]-extent(J)*B if pose.get('ground',True) else anchor[1]-36
    def T(p):return (round((dx+p[0]*B)*scale),round((dy+p[1]*B)*scale))
    def off(p,x,y):return (p[0]+x,p[1]+y)
    def poly(pts,c,edge=True):
        gs.polygon(s,[T(v) for v in pts],c,edge,scale)
    def P(p,coords,c,edge=True): poly([off(p,*v) for v in coords],c,edge)
    def line(a,b,c,w=1): pygame.draw.line(s,c,T(a),T(b),max(1,round(w*scale)))
    def limb(a,b,wa,wb,c,hi):
        gs.limb(s,T,a,b,wa,wb,c,hi,scale)
    def disc(p,r,c,w=0):gs.disc(s,T(p),max(1,round(r*B*scale)),c,max(1,round(w*scale)) if w else 0)

    h,ch,sh,hip=J['head'],J['chest'],J['sh'],J['hip']
    phase=float(pose.get('ora_phase',0.0))
    rush=bool(pose.get('ora_barrage'))
    punch=bool(pose.get('sp_punch')) or pose.get('j_style') in ('punch','dashpunch','hamon','rise','rush','superrush')
    kick=bool(pose.get('sp_kick')) or pose.get('j_style') in ('kick',)
    ext=float(pose.get('sp_ext',0.0))
    kext=float(pose.get('sp_kick_ext',0.0))
    power=float(pose.get('j_power',0.0))

    skin=(236,201,168); skinhi=(248,220,190)
    hair=(29,34,91); hairhi=(76,85,162); hairdk=(16,19,55)
    shirt=(98,122,220); shirt_hi=(137,160,240); shirt_dk=(54,76,168)
    cloth=(220,223,233); cloth_dk=(150,156,178)
    leather=(132,96,68); leather_hi=(173,128,92); leather_dk=(86,58,42)
    gold=(224,182,72); gold_hi=(248,222,118)
    hamon=(255,228,90); hamon2=(255,248,210)

    # legs
    for key,c1,c2 in (('b',cloth_dk,cloth),('f',cloth,cloth_dk)):
        knee=J['k'+key]; ankle=J['a'+key]; foot=J['toe'+key]
        limb(J['hj'+key],knee,5.8,5.0,c1,c2)
        limb(knee,ankle,4.8,4.0,c1,c2)
        # boots with folded tops
        top=off(ankle,0,-1)
        P(top,[(-6,-3),(6,-3),(8,2),(7,7),(-7,7),(-8,2)],leather)
        P(top,[(-5,-2),(5,-2),(6,2),(5,5),(-5,5),(-6,2)],leather_hi,False)
        P(foot,[(-5,-4),(4,-4),(8,-1),(9,3),(5,5),(-5,5),(-7,2)],leather_dk)
        line(off(foot,-4,3),off(foot,6,3),(205,210,220),1)

    # torso and shirt
    poly([off(sh,-9,-4),off(sh,8,-4),off(hip,8,2),off(hip,-8,2)],shirt)
    poly([off(ch,-4,-4),off(ch,6,-4),off(hip,5,-1),off(hip,-4,-1)],shirt_hi,False)
    poly([off(sh,-9,-4),off(ch,-5,-1),off(hip,-4,2),off(hip,-8,3)],shirt_hi,False)
    poly([off(sh,6,-4),off(ch,4,-1),off(hip,5,1),off(hip,8,1)],shirt_dk,False)
    # torn hem
    P(hip,[(-3,0),(2,0),(4,4),(1,6),(-2,4)],shirt_dk,False)
    # belt
    P(off(hip,0,2),[(-8,-2),(8,-2),(8,2),(-8,2)],leather)
    P(off(hip,1,2),[(-2,-3),(2,-3),(4,-1),(4,3),(-4,3),(-4,-1)],gold)
    P(off(hip,1,2),[(-1,-1),(1,-1),(2,1),(-2,1)],gold_hi,False)

    # rear arm
    root_b=off(sh,-4,0)
    e_b=J['eb']; h_b=J['hb']
    limb(root_b,e_b,5.4,4.5,skin,skinhi)
    limb(e_b,h_b,4.5,3.8,leather,leather_hi)
    P(h_b,[(-4,-4),(3,-4),(5,-1),(5,3),(1,5),(-4,3)],skin)
    P(off(h_b,0,1),[(-4,-4),(3,-4),(4,-1),(4,2),(1,4),(-4,2)],leather,False)

    # front arm / rush animation
    root_f=off(sh,5,0)
    lift=float(pose.get("j_raise",0.0))
    if rush:
        # alternate both fists rapidly for SYO barrage
        for j in range(6):
            u=(phase*1.4+j*0.19)%1.0
            spread=(j-2.5)*7.0
            reach=14+10*abs(math.sin(math.pi*u))
            yoff=-4+spread+math.sin(phase*8+j*1.7)*2.6
            target=(root_f[0]+22+reach, root_f[1]+yoff)
            el=off(root_f,(target[0]-root_f[0])*.52,(target[1]-root_f[1])*.52)
            limb(root_f,el,5.5,4.6,skin,skinhi)
            limb(el,target,4.6,3.8,leather,leather_hi)
            P(target,[(-4,-4),(3,-4),(6,-1),(5,3),(1,5),(-4,3)],skin)
            P(off(target,0,1),[(-4,-4),(3,-4),(4,-1),(4,2),(1,4),(-4,2)],leather,False)
            # hamon trails
            trail=pygame.Surface(s.get_size(),pygame.SRCALPHA)
            pygame.draw.line(trail,(255,233,92,155),T(off(target,-15,0)),T(off(target,1,0)),max(1,round(3*scale)))
            pygame.draw.line(trail,(255,249,220,180),T(off(target,-10,-1)),T(off(target,2,-1)),max(1,round(1*scale)))
            s.blit(trail,(0,0))
    else:
        e_f=J['ef']; h_f=J['hf']
        if lift>0:
            e_f=off(root_f,8,-13*lift)
            h_f=off(root_f,9-4*lift,-29*lift)
        elif punch:
            ex=7+ext*.85
            target=off(root_f,13+ex,0)
            e_f=off(root_f,(target[0]-root_f[0])*.5,(target[1]-root_f[1])*.5)
            h_f=target
        elif kick:
            e_f=off(root_f,3,12); h_f=off(root_f,-2,18)
        limb(root_f,e_f,5.5,4.5,skin,skinhi)
        limb(e_f,h_f,4.5,3.8,leather,leather_hi)
        P(h_f,[(-4,-4),(3,-4),(6,-1),(5,3),(1,5),(-4,3)],skin)
        P(off(h_f,0,1),[(-4,-4),(3,-4),(4,-1),(4,2),(1,4),(-4,2)],leather,False)

    # head / side profile / hair
    P(h,[(-7,-7),(2,-8),(7,-5),(8,-1),(7,5),(4,8),(-3,8),(-7,3)],skin)
    P(h,[(0,-5),(5,-4),(6,-1),(6,4),(2,7),(-1,3)],skinhi,False)
    # ear
    P(h,[(-8,-2),(-6,-3),(-5,1),(-7,4),(-8,3)],skin)
    # eye + brow
    line(off(h,2,-1),off(h,7,-2),OUT,2)
    P(h,[(2,0),(6,-1),(7,1),(3,2)],(245,243,238),False)
    disc(off(h,5,0),1,(78,145,162))
    line(off(h,3,5),off(h,7,4),(116,70,76))
    # nose/mouth kept subtle in jojo style
    line(off(h,1,2),off(h,3,3),(169,120,101))
    # Layered indigo locks: upward swept crown, irregular fringe and nape.
    P(h,[(-8,5),(-11,3),(-10,0),(-13,-1),(-10,-6),(-13,-9),
         (-9,-10),(-11,-14),(-6,-13),(-7,-18),(-3,-15),(0,-19),
         (0,-15),(5,-19),(4,-15),(10,-16),(7,-12),(13,-13),
         (10,-9),(15,-9),(11,-6),(13,-3),(9,-3),(10,0),(6,-2),
         (3,1),(2,-3),(-1,0),(-3,-4),(-5,1),(-7,0),(-7,5),(-9,7)],hair)
    P(h,[(-10,-7),(-7,-10),(-6,-14),(-4,-16),(-5,-11),(-3,-9),(-7,-7)],hairhi,False)
    P(h,[(-5,-10),(-2,-14),(0,-17),(-1,-12),(1,-10),(-1,-7)],hairhi,False)
    P(h,[(0,-8),(3,-14),(5,-17),(3,-12),(5,-9),(3,-6)],hairhi,False)
    P(h,[(5,-8),(8,-12),(11,-12),(8,-9),(10,-7),(7,-5)],hairhi,False)
    P(h,[(-10,-4),(-6,-7),(-2,-8),(-5,-3),(-7,1),(-7,-1),(-9,1)],hairdk,False)
    P(h,[(-2,-6),(1,-9),(3,-5),(2,-2),(0,-5),(-1,-1)],hairdk,False)
    P(h,[(4,-6),(7,-8),(11,-6),(8,-3),(6,-4),(5,-1)],hairdk,False)
    line(off(h,-7,-9),off(h,-3,-13),(108,116,191),1)
    line(off(h,3,-11),off(h,6,-14),(108,116,191),1)
    if lift>0:
        # The raised hand is highlighted separately from the barrage frames.
        gx,gy=T(h_f)
        glow=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        for radius,alpha in ((11,45),(7,90),(3,180)):
            pygame.draw.circle(glow,(255,230,92,round(alpha*lift)),(gx,gy),max(1,round(radius*scale)))
        s.blit(glow,(0,0))

    # hamon palm glow during active specials
    if power>0.12 and pose.get('j_style') in ('hamon','wave','superwave','superrush','pillar','orbit'):
        gx,gy=T(off(h if rush else h_f if 'h_f' in locals() else J['hf'], 2, 0))
        gsurf=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        for rad,col,a in ((16,(255,227,84),65),(10,(255,245,200),90),(5,(255,255,255),140)):
            pygame.draw.circle(gsurf,(*col,a), (gx,gy), max(1,round(rad*scale)))
        s.blit(gsurf,(0,0))
    return s


def impact(s,x,y,age,life,style,heavy,direction):
    q=max(0.0,min(1.0,age/life))
    a=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    alpha=round(255*(1-q))
    base=(255,226,78)
    rim=(255,248,214)
    warm=(255,166,52)
    # hamon ripple ring
    rad=(18 if not heavy else 28)+(28 if 'super' in str(style) or heavy else 16)*math.sin(math.pi*q)
    for rr,col,wid in ((rad,(*base,alpha),3),(rad*.72,(*warm,int(alpha*.85)),2),(rad*.42,(*rim,int(alpha*.95)),1)):
        pygame.draw.circle(a,col,(round(x),round(y)),max(1,round(rr)),max(1,wid))
    # spoke burst
    spokes=8 if not heavy else 12
    for i in range(spokes):
        ang=i*math.tau/spokes + direction*0.14 + q*0.6
        ln=rad*(0.55 if i%2 else 0.9)
        p1=(x+math.cos(ang)*rad*0.25,y+math.sin(ang)*rad*0.25)
        p2=(x+math.cos(ang)*(rad+ln*0.28),y+math.sin(ang)*(rad+ln*0.28))
        pygame.draw.line(a,(*rim,int(alpha*.85 if i%2 else alpha)),p1,p2,2 if heavy else 1)
    # star impact core
    pts=[]
    r2=10 if not heavy else 16
    for i in range(12):
        ang=i*math.tau/12 + direction*0.2
        rr=r2*(1.0 if i%2==0 else 0.38)
        pts.append((x+math.cos(ang)*rr,y+math.sin(ang)*rr))
    pygame.draw.polygon(a,(*warm,int(alpha*.92)),pts)
    pygame.draw.polygon(a,(*rim,int(alpha*.95)),pts,1)
    s.blit(a,(0,0))


def projectile(s,p,cam,t):
    if getattr(getattr(p.owner,'data',None),'id','')!='jonathan':
        return False
    x=int(round(p.x-cam)); y=int(round(p.y))
    d=1 if getattr(p,'facing',1)>=0 else -1
    a=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    nm=str(getattr(p.data,'name',''))
    # Hamon wave / beam made of layered ripples.
    beam='Onda' in nm or getattr(p.data,'kind','')=='beam'
    if beam:
        length=min(140, max(56, int(getattr(p.data,'size',(100,20))[0]*0.8)))
        for i in range(5):
            ox=i*length//5
            r=10+int(4*math.sin(t*12+i*1.2))
            cx=x-d*(length//2-ox)
            pygame.draw.circle(a,(255,229,92,120), (cx,y), r, 2)
            pygame.draw.circle(a,(255,248,218,165), (cx,y), max(3,r-4), 1)
        pygame.draw.line(a,(255,224,88,180),(x-d*length//2,y),(x+d*length//2,y),6)
        pygame.draw.line(a,(255,252,230,210),(x-d*length//2,y-1),(x+d*length//2,y-1),2)
    else:
        # circular ripple ball
        for rad,col,al in ((18,(255,227,84),135),(12,(255,248,214),175),(6,(255,255,255),210)):
            pygame.draw.circle(a,(*col,al),(x,y),rad,2 if rad>8 else 0)
        for i in range(6):
            ang=t*6+i*math.tau/6
            pygame.draw.circle(a,(255,214,64,160),(int(x+math.cos(ang)*16),int(y+math.sin(ang)*10)),2)
    s.blit(a,(0,0))
    return True


def backdrop(surf, fighters, cam):
    from characters.jonathan import BARRAGE_SLOTS, barrage_pause
    w,h=surf.get_size()
    for f in fighters:
        if f.data.id != 'jonathan' or f.state != 'attack' or not f.move or f.move.slot not in BARRAGE_SLOTS:
            continue
        frame=f.move_f-f.move.startup
        if not -6 <= frame < f.move.active+8:
            continue
        strength=max(0.,min(1.,(frame+6)/6,(f.move.active+8-frame)/8))
        layer=pygame.Surface((w,h),pygame.SRCALPHA)
        layer.fill((73,43,8,round(175*strength)))
        cx,cy=round(f.x-cam),h//2
        pause=barrage_pause(f.move.slot,frame)
        for radius,alpha in ((max(w,h),25),(h,45),(h//2,55),(h//4,70)):
            pygame.draw.circle(layer,(255,184,34,round(alpha*strength)),(cx,cy),radius)
        for i in range(28):
            angle=i*math.tau/28+.11
            r=h*(.21+.08*math.sin(i*3.1+frame*.09))
            end=max(w,h)*1.8
            p1=(round(cx+math.cos(angle)*r),round(cy+math.sin(angle)*r))
            p2=(round(cx+math.cos(angle)*end),round(cy+math.sin(angle)*end))
            pygame.draw.line(layer,(255,231,109,round((115 if pause else 72)*strength)),p1,p2,1+i%3)
        for i in range(5):
            rad=round(h*(.16+i*.11)+7*math.sin(frame*.09+i))
            pygame.draw.circle(layer,(255,242,145,round((100 if pause else 50)*strength)),(cx,cy),max(1,rad),2)
        surf.blit(layer,(0,0))

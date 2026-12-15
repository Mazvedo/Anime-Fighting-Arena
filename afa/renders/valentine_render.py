"""Improved procedural renderer for Funny Valentine and D4C."""
import math
import pygame
from renders import jojo_gojo_style as gs
from stand_motion import position

OUT=(22,18,32)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    surf=pygame.Surface((round(canvas[0]*scale), round(canvas[1]*scale)), pygame.SRCALPHA)
    B=rig.get('scale',1.12)
    dx=anchor[0]
    dy=anchor[1]-extent(J)*B if pose['ground'] else anchor[1]-36

    def T(p):
        return (round((dx+p[0]*B)*scale), round((dy+p[1]*B)*scale))
    def O(p,x=0,y=0):
        return (p[0]+x,p[1]+y)
    def poly(pts,c,edge=True):
        gs.polygon(surf,[T(v) for v in pts],c,edge,scale)
    def P(p,coords,c,edge=True):
        poly([O(p,*v) for v in coords],c,edge)
    def line(a,b,c,w=1):
        pygame.draw.line(surf,c,T(a),T(b),max(1,round(w*scale)))
    def limb(a,b,wa,wb,c,hi):
        gs.limb(surf,T,a,b,wa,wb,c,hi,scale)
    def disc(p,r,c,w=0):
        gs.disc(surf,T(p),max(1,round(r*B*scale)),c,max(1,round(w*scale)) if w else 0)

    h,ch,sh,hip=J['head'],J['chest'],J['sh'],J['hip']
    phase=float(pose.get('val_phase',0.0))
    style=pose.get('val_style','jab')
    power=float(pose.get('val_power',0.0))
    active=bool(pose.get('val_active'))
    rush=style=='rush'; portal=style=='portal'; love=style=='love'; execute=style=='execute'; clone=style=='clone'

    # palette
    coat=rig.get('coat',(233,124,181)); coat_l=(250,174,216); coat_d=rig.get('coat_dark',(179,78,134)); coat_xd=(117,43,87)
    pants=rig.get('pants',(142,74,198)); pants_l=(181,115,236); pants_d=(88,42,126)
    skin=(233,194,181); skin_l=(255,224,213); skin_sh=(190,140,136)
    hair=(238,226,160); hair_l=(255,245,197); hair_d=(171,148,78)
    glove=(183,104,228); glove_l=(221,170,250); boot=(74,49,105); boot_l=(111,82,149)
    white=(244,242,248); gray=(152,146,166)

    # lower body
    for k in ('b','f'):
        knee,ankle,foot = J['k'+k], J['a'+k], J['toe'+k]
        upper=pants_d if k=='b' else pants
        upper_hi=pants if k=='b' else pants_l
        lower=pants if k=='b' else pants_l
        lower_hi=pants_l if k=='f' else pants_d
        limb(J['hj'+k],knee,5.8,4.9,upper,upper_hi)
        limb(knee,ankle,4.9,3.9,lower,lower_hi)
        P(foot,[(-5,-4),(4,-4),(8,0),(8,5),(-4,5)],boot)
        P(foot,[(-3,-3),(3,-3),(6,0),(5,2),(-2,2)],boot_l,False)
        line(O(foot,-1,2),O(foot,5,2),(175,138,224),1)
        disc(O(knee,0,0),0.6,(96,45,145))

    # coat and torso - long front tail look
    flow=max(-10,min(10,float(pose.get('lean',0))*0.45 + math.sin(phase*0.08)*2))
    hem=hip[1]+24
    # tails behind/inside
    poly([O(sh,-8,-4),O(ch,-11,4),(hip[0]-16-flow,hem+4),(hip[0]-9,hem+1),O(hip,-6,2),O(hip,-4,-1)],coat_d)
    poly([O(sh,8,-4),O(ch,11,4),(hip[0]+10,hem+1),(hip[0]+18+flow,hem+5),O(hip,6,2),O(hip,4,-1)],coat)
    # torso coat body
    poly([O(sh,-8,-5),O(sh,8,-5),O(ch,10,-1),O(hip,8,2),O(hip,-8,2),O(ch,-10,-1)],coat)
    # lapels / opening
    poly([O(sh,-7,-4),O(ch,-4,-1),O(hip,-1,5),O(hip,-5,3),O(ch,-8,4)],coat_l)
    poly([O(sh,7,-4),O(ch,3,-2),O(hip,1,5),O(hip,5,3),O(ch,8,4)],coat_d)
    poly([O(ch,1,-3),O(ch,6,-4),O(hip,4,4),O(hip,2,4)],white)
    # neck ruffle and tie knot
    P(ch,[(-3,-7),(-1,-9),(2,-9),(5,-7),(3,-4),(0,-3),(-3,-4)],white)
    P(ch,[(-2,-5),(1,-5),(3,-3),(0,1),(-3,-2)],(218,143,186))
    line(O(ch,0,-3),O(ch,0,7),gray,1)

    # arms
    for key,shoff,hand,c1,c2 in (('b',-4,J['hb'],coat_d,coat),('f',5,J['hf'],coat,coat_l)):
        e=J['e'+key]
        root=O(sh,shoff,0)
        limb(root,e,4.9,4.1,c1,c2)
        limb(e,hand,4.1,3.4,c1,c2)
        # cuff
        cuff=O(hand,-1,-1)
        P(cuff,[(-4,-2),(3,-2),(3,1),(-4,1)],white,False)
        P(hand,[(-4,-3),(3,-3),(5,1),(1,5),(-4,3)],glove)
        for gy in (-2,0,2):
            line(O(hand,-2,gy),O(hand,2,gy),glove_l,1)

    # Side-facing head: back hair is laid down first, then bare skin,
    # then the narrow forehead fringe. Never fill over the facial opening.
    P(h,[(-11,-5),(-10,-10),(-5,-15),(1,-16),(6,-13),(8,-8),(6,-5),(2,0),(0,8),(-3,14),(-11,13),(-13,8),(-12,2)],hair_d)
    P(h,[(-10,-8),(-6,-13),(-1,-14),(2,-11),(-3,-8),(-5,2),(-9,10),(-12,8)],hair,False)
    P(h,[(-8,-9),(-5,-12),(-2,-12),(-5,-6),(-7,3),(-10,9),(-11,7)],hair_l,False)
    # Neck and high white collar, with head in front of the hair.
    P(h,[(-3,4),(3,5),(3,13),(-3,14),(-5,10)],(222,175,159))
    P(h,[(-5,9),(-1,12),(3,10),(6,12),(2,16),(-5,15),(-7,12)],white)
    P(h,[(-6,-7),(1,-9),(6,-7),(7,-3),(8,0),(9,2),(6,3),(6,6),(3,9),(-3,7),(-6,3)],skin)
    P(h,[(1,-6),(5,-5),(6,-2),(6,1),(7,2),(4,4),(5,6),(2,8),(-1,5),(0,1)],skin_l,False)
    P(h,[(-5,1),(-2,2),(0,6),(3,8),(-2,7),(-5,4)],skin_sh,False)
    P(h,[(-5,-1),(-3,-2),(-2,1),(-4,3),(-6,1)],skin)
    # One eye only: the visible eye faces right, like the other JoJo sprites.
    line(O(h,1,-2),O(h,6,-3),OUT,1)
    P(h,[(1,-.2),(6,-1),(5,1),(2,1.6)],(251,245,241),False)
    disc(O(h,4.7,.2),.8,(77,133,175));line(O(h,5,4),O(h,7,4),(114,64,77))
    # Lower curtain fringe, leaving the visible eye unobstructed.
    P(h,[(-10,-5),(-10,-10),(-5,-14),(0,-16),(5,-13),(8,-9),(8,-4),(7,-2.4),(5,-2.9),(3,-3.6),(1,-4.8),(-1,-4.1),(-4,-1),(-6,4),(-8,7),(-11,9),(-9,2)],hair)
    P(h,[(-8,-9),(-5,-12),(0,-14),(-1,-7),(-4,-3),(-7,2),(-9,5)],hair_l,False)
    P(h,[(1,-13),(4,-12),(7,-8),(7,-4),(5,-4),(3,-6)],hair_l,False)
    line(O(h,-3,-11),O(h,-5,-3),hair_d);line(O(h,-5,-3),O(h,-8,3),hair_d)
    line(O(h,1,-13),O(h,4,-9),hair_d);line(O(h,4,-9),O(h,6,-4),hair_d)
    # Rolled ends: dark hollow centers, gold edge and pale top highlight.
    for xx,yy,rr in [(-13,8,3.5),(-9,11,3.7),(-4,12,3.1)]:
        q=O(h,xx,yy);disc(q,rr,OUT);disc(q,rr-.6,hair);disc(O(q,.2,.5),rr-1.7,(83,77,45));line(O(q,-1,-2),O(q,1,-2),hair_l)

    # D4C placement
    front=min(44.0,(canvas[0]/2-25)/B)
    sx,sy=position(pose,-40.0,front,float(-16-4*power))
    sp=O(hip,sx,sy)
    sch=O(sp,0,-23)
    shd=O(sch,0,-12)
    sf=O(sch,10,0); sb=O(sch,-9,2)
    cyan=(222,243,248); cyan_l=(248,252,255); cyan_d=(137,168,190)
    pink=(235,154,206); pink_l=(255,205,228); slate=(102,118,135); green=(120,198,110)
    def dlimb(a,b,wa,wb,c,hi):
        limb(a,b,wa,wb,c,hi)

    # D4C legs
    for side in (-1,1):
        hipj=O(sp,side*3,1)
        knee=O(sp,side*(9 if side<0 else 8),8 if side<0 else 7)
        foot=O(sp,side*(12 if side<0 else 8),24)
        dlimb(hipj,knee,5.6,4.5,cyan,cyan_l)
        dlimb(knee,foot,4.5,3.7,cyan_d if side<0 else cyan,cyan_l)
        P(foot,[(-4,-4),(4,-4),(7,0),(6,4),(-4,4)],cyan)
        P(foot,[(-3,-3),(3,-3),(5,-1),(4,1),(-2,1)],cyan_l,False)
        disc(O(knee,0,0),1.9,pink)
    # pelvis cloth
    poly([O(sp,-5,2),O(sp,5,2),O(sp,8,7),O(sp,2,10),O(sp,-4,10),O(sp,-8,6)],cyan)
    poly([O(sp,-2,7),O(sp,4,7),O(sp,5,12),O(sp,-3,12)],pink)

    # D4C torso
    chest_pts=[O(sch,-10,-5),O(sch,9,-5),O(sch,12,2),O(sch,8,11),O(sch,4,20),O(sch,-4,20),O(sch,-9,11),O(sch,-12,2)]
    poly(chest_pts,cyan)
    poly([O(sch,-9,-3),O(sch,-2,-5),O(sch,-1,4),O(sch,-7,8),O(sch,-10,2)],cyan_l,False)
    poly([O(sch,1,-5),O(sch,8,-4),O(sch,10,3),O(sch,4,8),O(sch,1,4)],cyan_l,False)
    # Interlocking pale chest plates and blue recessed channels.
    P(sch,[(-6,-3),(-1,-3),(0,0),(3,0),(3,-3),(8,-3),(9,2),(6,5),(3,5),(3,8),(-1,8),(-1,5),(-5,5)],slate,False)
    P(sch,[(-6,-4),(-1,-4),(-1,-1),(3,-1),(3,-4),(7,-4),(8,1),(5,4),(2,4),(2,7),(0,7),(0,4),(-5,4)],cyan_l,False)
    P(sch,[(-5,10),(-1,9),(0,12),(3,12),(4,9),(7,10),(5,15),(3,15),(3,19),(-2,19),(-3,15),(-6,14)],cyan_d,False)
    P(sch,[(-2,12),(2,13),(4,12),(3,18),(-2,18),(-3,15)],cyan_l,False)
    # shoulder bubbles
    for q in (sf,sb):
        disc(q,5.2,pink); disc(O(q,0,-1),3.1,pink_l)
    # seam braids
    seam_specs=[((-8,-3),(-4,-14)),((-6,4),(-9,16)),((5,3),(9,16)),((7,-2),(5,-14)),((0,17),(0,22))]
    for (ax,ay),(bx,by) in seam_specs:
        line(O(sch,ax,ay),O(sch,bx,by),pink,2)
        for t in (.18,.36,.54,.72,.9):
            px=sch[0]+ax+(bx-ax)*t; py=sch[1]+ay+(by-ay)*t
            disc((px,py),1.05,pink_l)

    # D4C profile: two distinctly separated tapered rabbit ears, with
    # stitched pink edges, pale blue helmet and a sculpted white face.
    for coords in ([(-7,-5),(-12,-20),(-13,-39),(-10,-35),(-4,-15),(-3,-7)],[(0,-7),(-2,-20),(-4,-43),(0,-38),(6,-19),(7,-6),(4,-3)]):
        P(shd,coords,cyan_d)
    P(shd,[(-11,-35),(-8,-27),(-4,-12),(-5,-8),(-8,-17)],cyan_l,False)
    P(shd,[(-2,-38),(1,-30),(5,-15),(5,-8),(2,-12)],cyan_l,False)
    def stitches(a,b,n):
        for i in range(n):
            t=(i+.5)/n;q=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
            P(q,[(-.8,-1.3),(.3,-1.5),(1,.1),(.1,1.2),(-.8,.5)],pink,False)
    stitches(O(shd,-12,-36),O(shd,-5,-9),10)
    stitches(O(shd,-3,-39),O(shd,5,-9),11)
    P(shd,[(-8,-7),(-5,-11),(0,-12),(5,-9),(8,-5),(9,-1),(8,5),(4,10),(-2,9),(-6,5),(-8,0)],cyan)
    P(shd,[(-7,-5),(-3,-9),(2,-9),(1,-3),(-1,1),(-2,6),(-5,4),(-7,0)],cyan_d,False)
    P(shd,[(0,-8),(5,-7),(7,-4),(7,-2),(4,-1),(1,-2)],cyan_l,False)
    # Pink eye inside an angular blue-grey socket, not green goggles.
    P(shd,[(0,-1),(7,-3),(8,-1),(5,2),(1,1)],(51,75,95))
    P(shd,[(2,-.5),(6,-1.5),(6,0),(3,1)],pink_l,False)
    disc(O(shd,5,-.2),.65,(140,62,112))
    # Cheek plating and segmented mouth vents.
    P(shd,[(0,2),(4,2),(6,1),(8,3),(6,7),(3,9),(0,6)],cyan_l,False)
    for yy in (3,5,7):line(O(shd,4,yy),O(shd,6,yy-.4),(154,88,128))
    line(O(shd,-4,3),O(shd,-1,8),slate)
    stitches(O(shd,-5,0),O(shd,1,9),5)

    # D4C front arm / attacks
    def fist(root,target,main=cyan,hi=cyan_l):
        mid=O(root,(target[0]-root[0])*.52,(target[1]-root[1])*.52+1)
        dlimb(root,mid,5.0,4.2,main,hi)
        dlimb(mid,target,4.2,3.6,main,hi)
        P(target,[(-4,-4),(3,-4),(6,-1),(5,3),(1,5),(-4,2)],main)
        P(target,[(0,-3),(3,-3),(4,-1),(1,1)],hi,False)
        line(O(target,-4,-1),O(target,-4,2),pink,2)

    if rush and active:
        for j in range(4):
            dd=(j-1.5)*9.0+math.sin(phase*1.8+j)*4.5
            ln=16+24*abs(math.sin(phase*1.4+j*1.2))
            tx=sp[0]+24+ln; ty=sp[1]-12+dd
            qf=(tx,ty-2); qb=(tx-4,ty+3)
            for root,target in ((sb,qb),(sf,qf)):
                fist(root,target)
                aft=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
                pygame.draw.line(aft,(240,160,218,150),T((target[0]-18,target[1])),T((target[0]+4,target[1])),max(1,round(3*scale)))
                pygame.draw.line(aft,(248,240,178,130),T((target[0]-10,target[1]-2)),T((target[0]+5,target[1]-2)),max(1,round(2*scale)))
                surf.blit(aft,(0,0))
    elif execute and active:
        fist(sf,O(sf,30+16*power,-9)); fist(sb,O(sb,7,14))
    elif active and (clone or portal or love):
        fist(sf,O(sf,20+12*power,-1)); fist(sb,O(sb,-9,12))
    elif active and style in ('jab','slash','upper','slam','throw'):
        fist(sf,O(sf,20+8*power,-9 if style=='upper' else 8 if style=='slam' else 0)); fist(sb,O(sb,-9,12))
    else:
        fist(sf,O(sf,8,13)); fist(sb,O(sb,-12,12))

    # ambient effects
    if active and style not in ('portal',):
        a=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
        x,y=T(O(hip,34,-24))
        for i in range(11):
            ang=i*math.tau/11+phase*.05
            rr=(12+4*math.sin(phase*.2+i))*scale
            px=x+math.cos(ang)*rr; py=y+math.sin(ang)*rr*.7
            pygame.draw.circle(a,(255,232,142,70),(round(px),round(py)),max(1,round(2*scale)))
        if style in ('slash','upper','clone','execute'):
            pygame.draw.arc(a,(252,154,214,180),(x-30*scale,y-20*scale,60*scale,40*scale),-.5,1.8,max(1,round(3*scale)))
        surf.blit(a,(0,0))
    if (portal or love) and power>0:
        a=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
        x,y=T(O(hip,2,-18)); alpha=round(165*min(1,power*1.2))
        for j in range(4):
            pygame.draw.ellipse(a,(245,220,115,max(0,alpha-j*28)),(x-round((32+j*8)*scale),y-round((18+j*5)*scale),round((64+j*16)*scale),round((36+j*10)*scale)),max(1,round(2*scale)))
        for i,col in enumerate(((205,34,44,alpha),(250,250,250,max(0,alpha-15)),(44,80,188,max(0,alpha-10)),(250,250,250,max(0,alpha-15)),(205,34,44,alpha))):
            pygame.draw.line(a,col,(x-round(26*scale),y-round((10-i*5)*scale)),(x+round(26*scale),y-round((14-i*5)*scale)),max(1,round(3*scale)))
        surf.blit(a,(0,0))
    return surf


def impact(s,x,y,age,life,heavy,direction):
    a=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    q=min(1.,age/max(.001,life)); rad=(28 if heavy else 18)*max(.08,1-q)
    pts=[]
    for i in range(16):
        ang=i*math.tau/16+.2; rr=rad*(1 if i%2==0 else .3)
        pts.append((x+math.cos(ang)*rr,y+math.sin(ang)*rr))
    pygame.draw.polygon(a,(255,235,166,170),pts)
    pygame.draw.circle(a,(247,154,211,200),(round(x),round(y)),max(1,round(rad*.45)))
    s.blit(a,(0,0))


def backdrop_frame(s,k,u,phase):
    w,h=s.get_size(); a=pygame.Surface((w,h),pygame.SRCALPHA)
    if k in ('love','portal') and u<0.72:
        a.fill((250,230,126,55 if k=='portal' else 92))
        for i,col in enumerate(((205,34,44,75),(250,250,250,68),(44,80,188,68),(250,250,250,68),(205,34,44,75))):
            yy=(i*47+int(phase*1.3))%h
            pygame.draw.polygon(a,col,[(-10,yy+10),(w//3,yy),(w+10,yy+18),(w+10,yy+34),(w//3,yy+16),(-10,yy+26)])
        for i in range(5):
            pygame.draw.ellipse(a,(255,244,186,80),(w*.5-(90+i*28),h*.52-(30+i*12),2*(90+i*28),2*(30+i*12)),2)
    elif k=='rush':
        for i in range(18):
            x=(i*91+int(phase*8))%w; y=(i*41)%h
            pygame.draw.line(a,(250,175,221,70),(x,y),(min(w,x+90),y),1+i%3)
    s.blit(a,(0,0))


def backdrop(s,fighters,cam):
    from characters.valentine import spec
    from player import phase_u
    for f in fighters:
        if f.data.id!='valentine' or f.state!='attack' or not f.move:
            continue
        _,k,_=spec(f.move.slot)
        if k in ('love','portal','rush'):
            backdrop_frame(s,k,phase_u(f.move,f.move_f),f.move_f)

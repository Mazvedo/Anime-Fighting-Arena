"""Joseph Joestar renderer in the same lateral JoJo style used by the other
JoJo characters, while keeping his Hamon scarf, clackers and Tommy Gun props.
"""
import math
import pygame
from renders import jojo_gojo_style as gs

OUT=(18,14,20)


def sprite(rig, pose, scale, canvas, anchor, J, extent):
    s=pygame.Surface((round(canvas[0]*scale), round(canvas[1]*scale)), pygame.SRCALPHA)
    B=float(pose.get('body_scale', rig.get('scale',1.0)))
    dx=anchor[0]
    dy=anchor[1]-extent(J)*B if pose.get('ground',True) else anchor[1]-36
    def T(p): return (round((dx+p[0]*B)*scale), round((dy+p[1]*B)*scale))
    def off(p,x,y): return (p[0]+x,p[1]+y)
    def poly(pts,c,edge=True): gs.polygon(s,[T(v) for v in pts],c,edge,scale)
    def P(p,coords,c,edge=True): poly([off(p,*v) for v in coords],c,edge)
    def line(a,b,c,w=1): pygame.draw.line(s,c,T(a),T(b),max(1,round(w*scale)))
    def limb(a,b,wa,wb,c,hi): gs.limb(s,T,a,b,wa,wb,c,hi,scale)
    def disc(p,r,c,w=0): gs.disc(s,T(p),max(1,round(r*B*scale)),c,max(1,round(w*scale)) if w else 0)

    h=J['head']; ch=J['chest']; sh=J['sh']; hip=J['hip']
    phase=float(pose.get('ora_phase',0.0))
    power=float(pose.get('j_power',0.0))
    style=str(pose.get('j_style',''))
    rush=bool(pose.get('ora_barrage'))
    punch=bool(pose.get('sp_punch')) or style in ('punch','dashpunch','rise')
    kick=bool(pose.get('sp_kick')) or style == 'kick'
    ext=float(pose.get('sp_ext',0.0))
    lift=max(0.0, min(1.0, float(pose.get('j_raise',0.0))))
    flutter=math.sin((phase if rush else power*2.2) * 0.45)

    skin=rig.get('skin',(237,206,172)); skinhi=(252,232,208)
    hair=rig.get('hair',(92,66,48)); hairhi=(136,104,74); hairdk=(58,42,30)
    tank=rig.get('torso',(68,78,58)); tank_hi=(96,108,82); tank_dk=(42,50,34)
    jeans=rig.get('leg_up',(90,120,150)); jeans_hi=(122,150,182); jeans_dk=(60,82,110)
    glove=rig.get('glove',(48,48,52)); glove_hi=(74,74,84); glove_dk=(28,28,32)
    belt=rig.get('belt',(118,86,60)); belt_hi=(164,126,92)
    boot=rig.get('boot',(50,50,56)); boot_hi=(84,84,94)
    scarf_a=rig.get('scarf_a',(114,178,116)); scarf_b=rig.get('scarf_b',(232,214,118)); scarf_dk=(74,116,78)
    gold=(228,186,76); gold_hi=(249,223,126)
    hamon=(255,228,90); hamon2=(255,248,210)

    # legs
    for key,c1,c2 in (('b',jeans_dk,jeans),('f',jeans,jeans_dk)):
        knee=J['k'+key]; ankle=J['a'+key]; foot=J['toe'+key]
        limb(J['hj'+key],knee,5.8,5.0,c1,c2)
        limb(knee,ankle,4.8,4.0,c1,c2)
        top=off(ankle,0,-1)
        P(top,[(-6,-3),(6,-3),(8,2),(7,7),(-7,7),(-8,2)],boot)
        P(top,[(-5,-2),(5,-2),(6,2),(5,5),(-5,5),(-6,2)],boot_hi,False)
        P(foot,[(-5,-4),(4,-4),(8,-1),(9,3),(5,5),(-5,5),(-7,2)],glove_dk)
        line(off(foot,-4,3),off(foot,6,3),(205,210,220),1)

    # torso / shirt
    poly([off(sh,-9,-4),off(sh,8,-4),off(hip,8,2),off(hip,-8,2)],tank)
    poly([off(ch,-4,-4),off(ch,6,-4),off(hip,5,-1),off(hip,-4,-1)],tank_hi,False)
    poly([off(sh,-9,-4),off(ch,-5,-1),off(hip,-4,2),off(hip,-8,3)],tank_hi,False)
    poly([off(sh,6,-4),off(ch,4,-1),off(hip,5,1),off(hip,8,1)],tank_dk,False)
    line(off(ch,-1,-2),off(ch,1,6),tank_dk,1)
    line(off(ch,-8,0),off(ch,-2,3),tank_dk,1)
    line(off(ch,6,0),off(ch,1,3),tank_dk,1)
    line(off(hip,-3,-1),off(hip,-1,5),tank_dk,1)
    line(off(hip,2,-1),off(hip,0,5),tank_dk,1)

    # belt
    P(off(hip,0,2),[(-8,-2),(8,-2),(8,2),(-8,2)],belt)
    P(off(hip,1,2),[(-2,-3),(2,-3),(4,-1),(4,3),(-4,3),(-4,-1)],gold)
    P(off(hip,1,2),[(-1,-1),(1,-1),(2,1),(-2,1)],belt_hi,False)

    # scarf
    scarf_root=off(ch,0,-6)
    P((0,0),[off(scarf_root,-8,-1),off(scarf_root,7,-2),off(scarf_root,9,2),off(scarf_root,5,5),off(scarf_root,-6,4),off(scarf_root,-10,1)],scarf_a)
    P((0,0),[off(scarf_root,-5,0),off(scarf_root,4,-1),off(scarf_root,6,2),off(scarf_root,2,4),off(scarf_root,-4,3)],scarf_b,False)
    tail_l=off(scarf_root,-2,1)
    tail_r=off(scarf_root,5,0)
    P((0,0),[tail_l,off(tail_l,-8,-2-flutter),off(tail_l,-18,-6-2*flutter),off(tail_l,-24,-1),off(tail_l,-18,2),off(tail_l,-10,2)],scarf_a)
    P((0,0),[off(tail_l,-2,1),off(tail_l,-8,0),off(tail_l,-16,-3-flutter),off(tail_l,-19,0),off(tail_l,-15,1),off(tail_l,-8,2)],scarf_b,False)
    P((0,0),[tail_r,off(tail_r,7,-6+flutter),off(tail_r,17,-12+2*flutter),off(tail_r,26,-10+2*flutter),off(tail_r,18,-3+flutter),off(tail_r,8,0)],scarf_a)
    P((0,0),[off(tail_r,2,-1),off(tail_r,7,-4+flutter),off(tail_r,16,-8+2*flutter),off(tail_r,20,-7+2*flutter),off(tail_r,14,-4+flutter),off(tail_r,7,-1)],scarf_b,False)
    line(off(tail_l,-12,-1),off(tail_l,-18,-2),scarf_dk,1)
    line(off(tail_r,9,-5+flutter),off(tail_r,16,-8+2*flutter),scarf_dk,1)

    # rear arm
    root_b=off(sh,-4,0)
    e_b=J['eb']; h_b=J['hb']
    if style=='clacker':
        e_b=off(root_b,-2,-8); h_b=off(root_b,-8,-18)
    elif style=='gun':
        e_b=off(root_b,7,-6); h_b=off(root_b,8,-18)
    limb(root_b,e_b,5.4,4.5,skin,skinhi)
    limb(e_b,h_b,4.5,3.8,glove,glove_hi)
    P(h_b,[(-4,-4),(3,-4),(5,-1),(5,3),(1,5),(-4,3)],skin)
    P(off(h_b,0,1),[(-4,-4),(3,-4),(4,-1),(4,2),(1,4),(-4,2)],glove,False)

    # front arm / attack arm
    root_f=off(sh,5,0)
    if rush:
        for j in range(5):
            u=(phase*1.35+j*0.22)%1.0
            spread=(j-2.0)*8.5
            reach=14+10*abs(math.sin(math.pi*u))
            yoff=-4+spread+math.sin(phase*8+j*1.5)*2.4
            target=(root_f[0]+23+reach, root_f[1]+yoff)
            el=off(root_f,(target[0]-root_f[0])*.52,(target[1]-root_f[1])*.52)
            limb(root_f,el,5.5,4.6,skin,skinhi)
            limb(el,target,4.6,3.8,glove,glove_hi)
            P(target,[(-4,-4),(3,-4),(6,-1),(5,3),(1,5),(-4,3)],skin)
            P(off(target,0,1),[(-4,-4),(3,-4),(4,-1),(4,2),(1,4),(-4,2)],glove,False)
            trail=pygame.Surface(s.get_size(),pygame.SRCALPHA)
            pygame.draw.line(trail,(255,232,92,145),T(off(target,-14,0)),T(off(target,1,0)),max(1,round(3*scale)))
            pygame.draw.line(trail,(255,249,220,175),T(off(target,-9,-1)),T(off(target,2,-1)),max(1,round(1*scale)))
            s.blit(trail,(0,0))
    else:
        e_f=J['ef']; h_f=J['hf']
        if style=='clacker':
            e_f=off(root_f,8,-8); h_f=off(root_f,12,-18)
        elif style=='gun':
            e_f=off(root_f,8,-4); h_f=off(root_f,24,-4)
        elif lift>0:
            e_f=off(root_f,8,-13*lift); h_f=off(root_f,9-4*lift,-29*lift)
        elif punch:
            target=off(root_f,13+7+ext*.85,0)
            e_f=off(root_f,(target[0]-root_f[0])*.5,(target[1]-root_f[1])*.5); h_f=target
        elif kick:
            e_f=off(root_f,3,12); h_f=off(root_f,-2,18)
        limb(root_f,e_f,5.5,4.5,skin,skinhi)
        limb(e_f,h_f,4.5,3.8,glove,glove_hi)
        P(h_f,[(-4,-4),(3,-4),(6,-1),(5,3),(1,5),(-4,3)],skin)
        P(off(h_f,0,1),[(-4,-4),(3,-4),(4,-1),(4,2),(1,4),(-4,2)],glove,False)

    # props
    if style=='clacker' and not rush:
        c1=off(h_f,8,-2); c2=off(h_f,14,-6)
        line(h_f,c1,(84,84,84),1); line(c1,c2,(84,84,84),1)
        disc(c1,2,(190,190,194)); disc(c2,2,(190,190,194))
    if style=='gun' and not rush:
        gun=off(h_f,4,-1)
        P(gun,[(-8,-3),(10,-3),(13,-1),(13,2),(-8,2)],glove_dk)
        P(gun,[(-3,2),(4,2),(6,5),(-2,5)],glove_dk)
        P(gun,[(-8,-2),(-4,-2),(-10,4),(-12,4)],boot)
        P(gun,[(10,-1),(20,-1),(22,0),(20,1),(10,1)],boot_hi,False)
        disc(off(gun,-1,5),4,(58,58,64),False)
        disc(off(gun,-1,5),2,(88,88,96),False)
        line(off(gun,10,0),off(gun,23,0),(186,188,194),1)
        line(off(gun,8,-2),off(gun,14,-2),(104,104,112),1)
        if power>0.10:
            mx=off(gun,24,0)
            flash=pygame.Surface(s.get_size(),pygame.SRCALPHA)
            for pts,col in (([(0,0),(6,-3),(13,0),(6,3)],(255,194,82,190)),([(0,0),(4,-2),(8,0),(4,2)],(255,239,184,220))):
                pygame.draw.polygon(flash,col,[T((mx[0]+x,mx[1]+y)) for x,y in pts])
            for r,a in ((8,46),(4,88)):
                pygame.draw.circle(flash,(245,245,245,a),tuple(map(round,T(mx))),max(1,round(r*scale)))
            for i in range(3):
                cx,cy=T(off(mx,4+i*4,-1-i))
                pygame.draw.circle(flash,(196,196,202,42-i*8),(round(cx),round(cy)),max(1,round((4+i)*scale)))
            s.blit(flash,(0,0))

    # head / face in the same JoJo side-view language as the others
    P(h,[(-7,-7),(2,-8),(7,-5),(8,-1),(7,5),(4,8),(-3,8),(-7,3)],skin)
    P(h,[(0,-5),(5,-4),(6,-1),(6,4),(2,7),(-1,3)],skinhi,False)
    P(h,[(-8,-2),(-6,-3),(-5,1),(-7,4),(-8,3)],skin)
    line(off(h,2,-1),off(h,7,-2),OUT,2)
    P(h,[(2,0),(6,-1),(7,1),(3,2)],(245,243,238),False)
    disc(off(h,5,0),1,(78,145,162))
    line(off(h,3,5),off(h,7,4),(116,70,76))
    line(off(h,1,2),off(h,3,3),(169,120,101))
    # wavier Joseph hair, but shaded like the other JoJo sprites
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

    # hamon glow
    if power>0.12 and style in ('clacker','wave','superwave','superrush','pillar','orbit','rush'):
        palm = h_f if 'h_f' in locals() else J['hf']
        gx,gy=T(off(palm,2,0))
        gsurf=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        for rad,col,a in ((16,hamon,65),(10,hamon2,90),(5,(255,255,255),140)):
            pygame.draw.circle(gsurf,(*col,a),(gx,gy),max(1,round(rad*scale)))
        s.blit(gsurf,(0,0))
    return s

def impact(s,x,y,age,life,style,heavy,direction):
    q=max(0.0,min(1.0,age/life))
    a=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    alpha=round(255*(1-q))
    rad=(16 if not heavy else 26)+(24 if 'super' in str(style) or heavy else 14)*math.sin(math.pi*q)
    pygame.draw.circle(a,(255,228,90,alpha),(round(x),round(y)),max(1,round(rad)),max(1,round(2+2*(1-q))))
    pygame.draw.circle(a,(255,248,212,max(0,alpha-40)),(round(x),round(y)),max(1,round(rad*.52)))
    for i in range(7):
        ang=(math.tau*i/7)+(direction*.2)
        p1=(round(x+math.cos(ang)*4),round(y+math.sin(ang)*4))
        p2=(round(x+math.cos(ang)*(16+10*(1-q))),round(y+math.sin(ang)*(16+10*(1-q))))
        pygame.draw.line(a,(255,190,74,max(0,alpha-30)),p1,p2,2 if heavy else 1)
    s.blit(a,(0,0))


def projectile(surf,p,cam,t):
    if not getattr(getattr(p,'owner',None),'data',None) or getattr(p.owner.data,'id','')!='joseph':
        return False
    x=round(p.x-cam); y=round(p.y); age=getattr(p,'age',0.0); data=p.data
    name=(getattr(data,'name','') or '').lower(); w,h=getattr(data,'size',(60,22))
    layer=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
    if 'bullet' in name or 'gun' in name:
        # thicker, hotter bullet stream with muzzle bloom and smoke, closer to the reference art
        span=max(24, w)
        for i in range(5):
            offx=(i*18 + age*220)% (span+28)
            start=(x-offx, y-(2-i%3))
            end=(x-offx+22+i*3, y-(2-i%3))
            pygame.draw.line(layer,(255,182,68,165),start,end,3 if i%2==0 else 2)
            pygame.draw.line(layer,(255,247,220,220),(start[0]+3,start[1]),(min(end[0]-5,x+6),end[1]),1)
        # muzzle flash anchored near projectile head
        for pts,col in (([(0,0),(-10,-5),(-18,0),(-10,5)],(255,198,88,170)),([(0,0),(-6,-3),(-10,0),(-6,3)],(255,242,198,225))):
            poly=[(x+px,y+py) for px,py in pts]
            pygame.draw.polygon(layer,col,poly)
        # drifting smoke
        for i in range(4):
            pygame.draw.circle(layer,(188,188,196,55-i*8),(x-8-i*5,y-2-i),6-i)
        # ejected shell suggestion
        shell_x=x-10-int((age*90)%8); shell_y=y-6-int((age*45)%4)
        pygame.draw.line(layer,(214,178,78,180),(shell_x,shell_y),(shell_x+4,shell_y-1),2)
    elif 'clacker' in name:
        phase=age*8
        for i in range(2):
            px=x+round(math.cos(phase+i*1.9)*10)
            py=y+round(math.sin(phase+i*1.9)*10)
            pygame.draw.line(layer,(92,92,92,160),(x,y),(px,py),1)
            pygame.draw.circle(layer,(210,210,214,220),(px,py),5)
            pygame.draw.circle(layer,(255,250,240,180),(px-1,py-1),2)
        for r,a in ((18,50),(11,90)):
            pygame.draw.circle(layer,(255,226,92,a),(x,y),r,2)
    else:
        for r,a in ((w//4,55),(w//6,85),(w//8,130)):
            pygame.draw.circle(layer,(255,226,92,a),(x,y),max(2,r),2)
        pygame.draw.line(layer,(255,249,220,170),(x-w//4,y),(x+w//4,y),max(1,h//10))
    surf.blit(layer,(0,0))
    return True


def backdrop(surf, fighters, cam):
    for f in fighters:
        if getattr(getattr(f,'data',None),'id','')!='joseph' or not getattr(f,'move',None):
            continue
        if getattr(f.move,'cost',0)<50:
            continue
        frame=max(0,getattr(f,'move_f',0)-getattr(f.move,'startup',0))
        strength=max(0.,min(1.,(frame+6)/6,(getattr(f.move,'active',1)+8-frame)/8))
        layer=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
        cx,cy=round(f.x-cam),surf.get_size()[1]//2
        for radius,alpha in ((max(surf.get_size()),20),(surf.get_size()[1],40),(surf.get_size()[1]//2,60),(surf.get_size()[1]//4,70)):
            pygame.draw.circle(layer,(255,184,34,round(alpha*strength)),(cx,cy),radius)
        for i in range(24):
            angle=i*math.tau/24+.11
            r=surf.get_size()[1]*(.21+.08*math.sin(i*3.1+frame*.09))
            end=max(surf.get_size())*1.6
            p1=(round(cx+math.cos(angle)*r),round(cy+math.sin(angle)*r))
            p2=(round(cx+math.cos(angle)*end),round(cy+math.sin(angle)*end))
            pygame.draw.line(layer,(255,231,109,round(90*strength)),p1,p2,1+i%2)
        surf.blit(layer,(0,0))

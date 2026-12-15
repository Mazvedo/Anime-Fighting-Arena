
"""Original Minato articulated sprite in the roster style."""
import math
import random
import pygame
from settings import GROUND_Y

OUT=(23,23,30)

def sprite(rig, pose, scale, canvas, anchor, J, extent):
    s = pygame.Surface((round(canvas[0] * scale), round(canvas[1] * scale)), pygame.SRCALPHA)
    b = float(pose.get('body_scale', rig.get('scale', 1.0)))
    dx = anchor[0]
    dy = anchor[1] - extent(J) * b if pose['ground'] else anchor[1] - 36

    def T(p):
        return (round((dx + p[0] * b) * scale), round((dy + p[1] * b) * scale))

    def off(p, x, y):
        return (p[0] + x, p[1] + y)

    def poly(points, col, edge=True, edge_col=OUT, width=1):
        pts = [T(p) for p in points]
        pygame.draw.polygon(s, col, pts)
        if edge and len(pts) >= 3:
            pygame.draw.lines(s, edge_col, True, pts, max(1, round(width * scale)))

    def ln(a, bp, col, w=1):
        pygame.draw.line(s, col, T(a), T(bp), max(1, round(w * scale)))

    def limb(a, bp, w1, w2, col, shade):
        vx, vy = bp[0] - a[0], bp[1] - a[1]
        L = max(0.1, math.hypot(vx, vy))
        nx, ny = -vy / L, vx / L
        p1 = off(a, nx * w1, ny * w1)
        p2 = off(bp, nx * w2, ny * w2)
        p3 = off(bp, -nx * w2, -ny * w2)
        p4 = off(a, -nx * w1, -ny * w1)
        poly([p1, p2, p3, p4], col)
        poly([p1, p2, bp, a], shade, False)

    def hand(p, fingerless=True):
        col = glove if fingerless else skin
        poly([off(p, -3.2, -3.0), off(p, 2.0, -4.0), off(p, 4.8, -1.2), off(p, 4.0, 3.0), off(p, -0.5, 4.0), off(p, -4.0, 1.0)], col)
        if fingerless:
            poly([off(p, 1.2,-3.2), off(p,4.2,-2.3), off(p,4.0,-0.4), off(p,1.0,-0.2)], skin, False)

    def hair_spikes(head):
        # Short, layered blond spikes; never extend below the jaw.
        pts=[(-8,1),(-11,-3),(-15,-2),(-12,-8),(-16,-11),(-9,-12),(-12,-18),(-6,-16),(-5,-21),(-1,-17),(2,-23),(4,-17),(10,-21),(9,-15),(15,-17),(12,-10),(17,-8),(12,-5),(13,-1),(8,-2),(5,-5),(2,-4),(-2,-3),(-5,3)]
        poly([off(head,x,y) for x,y in pts],hair)
        for points in [[(-11,-11),(-5,-15),(-6,-9),(-10,-5)], [(-4,-17),(2,-21),(0,-12),(-4,-8)],[(4,-16),(10,-19),(7,-11),(3,-6)],[(10,-12),(14,-15),(11,-7),(7,-5)]]:
            poly([off(head,x,y) for x,y in points],hair_hi,False)
        poly([off(head,-8,-3),off(head,-5,-4),off(head,-3,2),off(head,-5,7),off(head,-8,4)],hair)

    chakra = bool(rig.get('minato_chakra', False))
    kurama = bool(rig.get('minato_kurama', False))
    fx = pose.get('minato_fx', 'none')
    power = float(pose.get('minato_power', 0.0))

    skin = rig.get('skin', (218, 184, 154))
    skin_light = (242, 213, 186)
    vest = rig.get('vest', (118, 129, 111))
    vest_dark = (51, 80, 52)
    vest_hi = (144, 165, 116)
    shirt = rig.get('shirt', (41, 47, 84))
    shirt_hi = (50, 93, 145)
    pants = rig.get('pants', (33, 40, 77))
    pants_hi = (52, 60, 103)
    glove = rig.get('glove', (24, 28, 54))
    mask = rig.get('mask', (32, 39, 72))
    band = rig.get('band', (186, 191, 198))
    band_dark = (113, 118, 129)
    boot = rig.get('boot', (28, 34, 72))
    wrap = (230, 230, 222)
    hair = rig.get('hair', (237, 196, 43))
    hair_hi = (255, 237, 114)
    if chakra and kurama:
        skin = rig.get('skin', (255, 246, 235))
        skin_light = (255, 252, 244)
        vest = rig.get('vest', (255, 244, 225))
        vest_dark = (255, 191, 88)
        vest_hi = (255, 252, 238)
        shirt = rig.get('shirt', (255, 241, 220))
        shirt_hi = (255, 250, 236)
        pants = rig.get('pants', (255, 238, 214))
        pants_hi = (255, 247, 232)
        glove = rig.get('glove', (255, 236, 214))
        mask = (243, 155, 42)
        band = (255, 250, 231)
        band_dark = (206, 117, 24)
        boot = rig.get('boot', (255, 229, 201))
        wrap = (255, 241, 221)
        hair = rig.get('hair', (255, 248, 195))
        hair_hi = (255, 255, 230)

    hip, ch, sh, h = J['hip'], J['chest'], J['sh'], J['head']

    # Manto do Hokage com movimento mais marcado e barra flamejante.
    flow=min(22,max(0,abs(pose.get('lean',0))*0.72))
    hem_y=max(J['kb'][1],J['kf'][1])+10
    hx=hip[0]-16-flow
    cloak=[off(sh,-10,-2),off(h,-8,2),off(ch,-11,3),(hx-14,hem_y-4),(hx+1,hem_y+7),(hip[0]+5,hem_y+2),off(hip,5,-2),off(ch,4,-1)]
    cloak_col = (255,250,240) if kurama else (241,240,234)
    cloak_shade = (255,210,122) if kurama else (170,172,184)
    cloak_flame = (255,102,26) if kurama else (188,39,59)
    poly(cloak, cloak_col)
    poly([off(sh,-8,1),(hx-10,hem_y-5),(hx+1,hem_y+7),off(hip,-4,-3)], cloak_shade, False)
    poly([(hx-14,hem_y-4),(hx-10,hem_y-16),(hx-7,hem_y-7),(hx-2,hem_y-18),(hx+1,hem_y-7),(hx+6,hem_y-15),(hx+1,hem_y+7)], cloak_flame, False)
    # Legs in the same style family as Sanji/Madara/Obito.
    for key in ('b', 'f'):
        k, a, toe = J['k' + key], J['a' + key], J['toe' + key]
        limb(J['hj' + key], k, 5.6, 5.0, pants, (20, 26, 52))
        limb(k, a, 4.2, 3.8, wrap, (176, 178, 172))
        ln(off(k, -2, 3), off(a, -1, -2), (248, 249, 234), 1)
        poly([off(a, -4.0, -2.0), off(a, 3.2, -2.0), off(toe, 2.4, -1.0), off(toe, 3.0, 3.0), off(a, -4.0, 3.0)], boot)
        poly([off(toe, -1.0, -1.4), off(toe, 3.0, -1.2), off(toe, 3.0, 1.0), off(toe, -1.0, 1.0)], skin, False)
        if key == 'f':
            for u in (.44, .60):
                a0 = J['hj' + key]
                q = (a0[0] + (k[0] - a0[0]) * u, a0[1] + (k[1] - a0[1]) * u)
                ln(off(q, -4, 0), off(q, 4, 0), wrap, 2)

    # Back arm
    eb, hb = J['eb'], J['hb']
    limb(off(sh, -4.0, 0), eb, 5.2, 4.5, shirt, (24, 30, 58))
    limb(eb, hb, 4.3, 3.4, glove, (16, 18, 36))
    hand(hb, False)

    kb, kf = J['kb'], J['kf']

    # Torso base
    poly([off(ch, -9, -2), off(ch, 7, -2), off(sh, 10, 4), off(hip, 8, -3), off(hip, -8, -3), off(sh, -10, 5)], shirt)
    poly([off(ch, -8.5, -1.0), off(ch, -2, 0.5), off(hip, -2.5, -2.5), off(hip, -8, -3), off(sh, -10, 5)], (25, 30, 58), False)
    poly([off(ch, 1.5, -0.5), off(sh, 8, 4), off(hip, 5.6, -4.2), off(sh, 3.4, 13)], shirt_hi, False)

    # Open vest with zipper and pockets.
    poly([off(ch, -10, -1), off(ch, 10, -1), off(hip, 9, -4), off(hip, -9, -4)], vest)
    poly([off(ch, -10, -1), off(ch, -2, 0), off(hip, -3, -4), off(hip, -9, -4)], vest_dark, False)
    poly([off(ch, 0, -1), off(ch, 10, -1), off(hip, 9, -4), off(hip, 1, -4)], vest_hi, False)
    poly([off(sh, -10, 1), off(sh, -2, -2), off(sh, 0, 3), off(sh, -9, 5)], vest)
    poly([off(sh, 2, -2), off(sh, 10, 1), off(sh, 9, 5), off(sh, 0, 3)], vest)
    # Vest collar
    poly([off(ch, -9.2, -2.8), off(h, -4.8, 5.2), off(h, 4.2, 5.2), off(ch, 8.7, -2.8), off(ch, 4.6, 1.3), off(ch, -5.0, 1.3)], vest_dark)
    ln(off(ch, 0, -1), off(hip, 0, -4), (218, 224, 214), 1)
    ln(off(ch, 1, -1), off(hip, 1, -4), vest_dark, 1)
    # pockets
    for ox in (-5.2, 2.2):
        poly([off(ch, ox, -1.7), off(ch, ox + 4.4, -1.7), off(ch, ox + 4.4, 5.0), off(ch, ox, 5.0)], vest_dark)
        poly([off(ch, ox, 0.3), off(ch, ox + 4.4, 0.3), off(ch, ox + 4.4, 5.0), off(ch, ox, 5.0)], vest, False)
        ln(off(ch, ox + 0.7, -0.1), off(ch, ox + 3.5, -0.1), (176, 184, 166), 1)
        ln(off(ch, ox + 0.8, 2.0), off(ch, ox + 3.4, 2.0), (176, 184, 166), 1)
        ln(off(ch, ox + 0.8, 4.0), off(ch, ox + 3.4, 4.0), (176, 184, 166), 1)

    # White cloak front panels and high purple-lined collar.
    panel=[off(sh,-11,-2),off(ch,-7,3),off(hip,-7,-3),(hip[0]-10-flow*.5,hem_y+4),(hip[0]-21-flow*.65,hem_y),off(ch,-13,3)]
    poly(panel, (255,251,243) if kurama else (250,249,242))
    poly([(hip[0]-21-flow*.65,hem_y),(hip[0]-17-flow*.6,hem_y-10),(hip[0]-15-flow*.6,hem_y-4),(hip[0]-12-flow*.55,hem_y-15),(hip[0]-10-flow*.5,hem_y+4)], (255,98,24) if kurama else (188,39,59), False)
    poly([off(sh,8,-3),off(ch,10,2),off(hip,9,-3),(hip[0]+13-flow*.35,hem_y),(hip[0]+5-flow*.4,hem_y+4),off(hip,3,-5),off(ch,5,0)], (255,248,236) if kurama else (245,245,240))
    poly([(hip[0]+5-flow*.4,hem_y+4),(hip[0]+8-flow*.4,hem_y-10),(hip[0]+10-flow*.4,hem_y-4),(hip[0]+13-flow*.35,hem_y-11),(hip[0]+13-flow*.35,hem_y)], (255,98,24) if kurama else (192,40,60), False)
    poly([off(h,-8,3),off(h,-13,-1),off(sh,-9,5),off(ch,-4,2)], (255,177,61) if kurama else (105,107,128))
    poly([off(h,6,4),off(h,11,0),off(sh,10,5),off(ch,5,1)], (255,248,236) if kurama else (246,245,236))
    # Front arm
    ef, hf = J['ef'], J['hf']
    limb(off(sh, 3.0, 1.0), ef, 5.0, 4.1, shirt, (24, 30, 58))
    limb(ef, hf, 3.9, 3.1, glove, (16, 18, 36))
    hand(hf, False)

    # Head / face in cleaner roster style.
    poly([off(h, -6.8, -7.0), off(h, 3.0, -8.2), off(h, 7.2, -4.8), off(h, 7.8, 1.0), off(h, 7.0, 4.6), off(h, 4.6, 7.2), off(h, 1.2, 8.6), off(h, -3.8, 8.0), off(h, -6.9, 4.0)], skin)
    poly([off(h, -0.8, -6.0), off(h, 4.1, -5.2), off(h, 5.8, -1.2), off(h, 5.4, 3.8), off(h, 2.6, 6.8), off(h, 0.0, 4.0)], skin_light, False)
    hair_spikes(h)

    # Forehead protector, tilted but leaving the visible eye clear.
    poly([off(h, -7.2, -5.3), off(h, 7.0, -5.6), off(h, 7.0, -2.4), off(h, -7.2, -2.0)], glove)
    poly([off(h, -5.4, -5.1), off(h, 5.6, -5.4), off(h, 5.6, -2.5), off(h, -5.2, -2.1)], band)
    ln(off(h, -4.7, -4.6), off(h, 4.7, -4.7), (239, 242, 247), 1)
    # Simple leaf symbol
    ln(off(h, -0.7, -3.8), off(h, 1.8, -3.8), band_dark, 1)
    ln(off(h, 0.6, -4.5), off(h, 0.2, -3.0), band_dark, 1)
    pygame.draw.arc(s, band_dark, (T(off(h, -1.5, -4.8))[0], T(off(h, -1.5, -4.8))[1], max(4, int(4 * scale)), max(4, int(3 * scale))), math.radians(200), math.radians(15), max(1, int(scale)))

    # Unmasked blue eyes and blond locks.
    poly([off(h,0.3,-1.8),off(h,7.1,-1.9),off(h,6.5,1.1),off(h,0.8,1.1)],(253,248,230),False)
    ln(off(h,4,-.6),off(h,6.6,-.8),OUT,1)
    ln(off(h,4.8,.2),off(h,5.8,.2), (255,92,36) if kurama else (44,126,205), 1.6 if kurama else 1.4)
    ln(off(h,4.6,4.5),off(h,6.4,4.2), (137,80,64), .8)
    if kurama:
        ln(off(h, 1.6, 1.3), off(h, 3.6, 1.3), (126, 74, 32), 1)
        ln(off(h, 1.4, 3.1), off(h, 3.6, 3.1), (126, 74, 32), 1)
        ln(off(h, 1.5, 4.9), off(h, 3.8, 4.9), (126, 74, 32), 1)
    poly([off(h,-7,-5),off(h,-4,-3),off(h,-3,5),off(h,-5,10),off(h,-7,3)],hair)
    poly([off(h,7,-7),off(h,9,-4),off(h,8,1),off(h,7,-1)],hair)
    if kurama:
        core = pygame.Surface(s.get_size(), pygame.SRCALPHA)
        # peito e abdômen com símbolos simples do modo Kurama
        for ox in (-6, -1, 4):
            pygame.draw.circle(core, (126, 74, 32, 220), T(off(ch, ox, 10)), max(1, round(1.8 * scale)))
        cx, cy = T(off(hip, 0, -8))
        for rr, start_ang, end_ang, col in ((7*scale, 0.2, 5.5, (126,74,32,220)), (4.5*scale, 0.3, 5.4, (255,166,64,180))):
            pygame.draw.arc(core, col, pygame.Rect(cx-rr, cy-rr, rr*2, rr*2), start_ang, end_ang, max(1, round(1.2*scale)))
        pygame.draw.line(core, (126,74,32,220), (cx+round(2*scale), cy), (cx+round(6*scale), cy), max(1, round(1.2*scale)))
        s.blit(core, (0, 0))
    if fx in ('kunai','slash'):
        x,y=hf
        poly([(x-2,y+2),(x+4,y-3),(x+10,y-4),(x+8,y-8),(x+19,y-5),(x+11,y+3),(x+10,y-1),(x+4,y+4)],(194,204,217))
        ln((x+4,y-1),(x+14,y-4),(255,255,245),1)
    X,Y=T(hf); c=T(ch)
    if power>0 and fx in ('rasengan','seal','flash','slash','chakra','charge'):
        layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        phase=float(pose.get('minato_phase',power*12))
        if fx in ('rasengan','chakra'):
            orb(layer,X,Y,(9+9*power)*scale,phase,False)
            if fx=='chakra':
                flash(layer,X,Y,8*power*scale,phase,.45)
        elif fx=='flash':
            flash(layer,c[0],c[1],(13+13*power)*scale,phase,min(1,power))
        elif fx=='seal':
            ring(layer,X,Y,(12+14*power)*scale,phase)
        elif fx=='charge':
            for j in range(9):
                u=(phase*.09+j*.121)%1
                xx=c[0]+math.sin(j*2.4+phase*.15)*21*scale
                yy=c[1]+(30-65*u)*scale
                pygame.draw.polygon(layer,(82,206,255,180),[(xx-3*scale,yy+8*scale),(xx,yy-8*scale),(xx+3*scale,yy+8*scale)])
                pygame.draw.line(layer,(230,255,255,220),(xx,yy-4*scale),(xx,yy+5*scale),max(1,round(scale)))
        elif fx=='slash':
            crescent(layer,X,Y,(17+12*power)*scale,phase)
        s.blit(layer,(0,0))
    if chakra:
        phase=float(pose.get('minato_phase',power*12))
        aura=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        cx,cy=c; sc=scale
        # Tapered orange-red streams, not opaque overlay or long wire tails.
        for j in range(6):
            side=-1 if j<4 else 1
            length=(28+(j%3)*8)*sc
            root=(cx+side*5*sc,cy+19*sc)
            pts=[]; left=[]; right=[]
            for k in range(16):
                u=k/15; xx=root[0]+side*length*u+math.sin(u*5+j+phase*.2)*4*sc*u
                yy=root[1]-(12+(j%4)*8)*sc*u+math.sin(u*4+j)*7*sc*u
                width=(1-u)*5*sc+1
                left.append((xx,yy-width)); right.append((xx,yy+width)); pts.append((xx,yy))
            pygame.draw.polygon(aura,(237,61,24,170),left+right[::-1])
            pygame.draw.lines(aura,(255,190,75,245),False,pts,max(1,round(2*sc)))
        for j in range(14):
            u=(phase*.06+j*.071)%1
            xx=cx+math.sin(j*2.39+phase*.12)*22*sc; yy=cy+(35-75*u)*sc
            pygame.draw.line(aura,(255,100,42,190),(xx,yy),(xx+math.sin(j)*4*sc,yy-7*sc),max(1,round(2*sc)))
        aura.blit(s,(0,0));s=aura
    return s

def flash(s,x,y,r,t,opacity=1):
    r=max(3,r); a=lambda v:round(v*max(0,min(1,opacity)))
    for q,col,alpha in [(1.05,(255,192,22),42),(.67,(255,221,65),100),(.31,(255,250,179),245)]:
        pygame.draw.circle(s,(*col,a(alpha)),(round(x),round(y)),max(1,round(r*q)))
    for i in range(8):
        ang=i*math.tau/8+t*.04; length=r*(1.25 if i%2==0 else .65)
        dx,dy=math.cos(ang),math.sin(ang); w=max(1,r*.085)
        pts=[(x-dy*w,y+dx*w),(x+dx*length,y+dy*length),(x+dy*w,y-dx*w),(x-dx*r*.18,y-dy*r*.18)]
        pygame.draw.polygon(s,(255,240,116,a(230)),pts)
    pygame.draw.circle(s,(255,255,235,a(255)),(round(x),round(y)),max(1,round(r*.15)))

def ring(s,x,y,r,t):
    r=max(3,r)
    for q,col,w in [(1.12,(255,190,28,40),5),(1.,(255,229,78,215),2),(.94,(255,255,202,160),1)]:
        pygame.draw.circle(s,col,(round(x),round(y)),max(1,round(r*q)),max(1,min(w,round(r*q))))
    for j in range(4):
        ang=t*.08+j*math.pi/2; xx=x+math.cos(ang)*r; yy=y+math.sin(ang)*r
        pygame.draw.line(s,(255,248,162,210),(xx,yy),(x+math.cos(ang)*r*.68,y+math.sin(ang)*r*.68),1)
    flash(s,x,y,r*.32,t,.65)

def crescent(s,x,y,r,t):
    # Smooth tapered blade, white-hot center and golden outside.
    for q,col in [(1.12,(255,170,15,110)),(1,(255,215,48,245)),(.72,(255,255,215,255))]:
        outer=[];inner=[]
        for j in range(28):
            u=j/27; a=-1.75+u*2.8+t*.012; thick=math.sin(math.pi*u)**.85*r*.23*q
            rr=r+thick;ri=r-thick
            outer.append((x+math.cos(a)*rr,y+math.sin(a)*rr*.78));inner.append((x+math.cos(a)*ri,y+math.sin(a)*ri*.78))
        pygame.draw.polygon(s,col,outer+inner[::-1])

def orb(s,x,y,r,t,red=False):
    # Rasengan in the reference remains cyan even in the chakra mode.
    r=max(3,r);xy=(round(x),round(y))
    for q,c in [(1.38,(27,148,255,35)),(1.17,(31,181,255,90)),(1.0,(33,153,239,255)),(.91,(103,221,255,255)),(.70,(185,249,255,255)),(.34,(246,255,255,255))]:
        pygame.draw.circle(s,c,xy,max(1,round(r*q)))
    for i in range(7):
        a=t*.26+i*math.tau/7; pts=[]
        for j in range(26):
            u=j/25; b=a+u*3.6; rr=r*(.16+.78*u)
            pts.append((x+math.cos(b)*rr,y+math.sin(b)*rr*.84))
        pygame.draw.lines(s,(20,149,251,220),False,pts,max(1,round(r*.11)))
        pygame.draw.lines(s,(242,255,255,255),False,pts,max(1,round(r*.035)))
    for j in range(5):
        a=j*math.tau/5+t*.17
        pygame.draw.arc(s,(224,253,255,235),(x-r*1.11,y-r*1.11,r*2.22,r*2.22),a,a+.85,max(1,round(r*.07)))

def teleport_trail(s,x0,x1,y,life):
    g=pygame.Surface(s.get_size(),pygame.SRCALPHA); k=max(0,min(1,life)); span=x1-x0
    for j in range(7):
        off=(j-3)*3; yy=y+off; a=round(180*k*(1-abs(j-3)*.19))
        pygame.draw.polygon(g,(255,208,36,a),[(x0-span*.03,yy),(x0+span*.25,yy-2*k),(x1+span*.04,yy),(x0+span*.65,yy+3*k)])
    pygame.draw.line(g,(255,253,192,round(240*k)),(x0,y),(x1,y),max(1,round(3*k)))
    for x in (x0,x1):
        flash(g,x,y,17+16*(1-k),k*12,k); ring(g,x,y,10+20*(1-k),k*15)
    g.set_alpha(round(255*k));s.blit(g,(0,0))

def projectile(s,p,cam,t):
    if not p.data.name.startswith('minato:'):return False
    style=p.data.name.split(':')[1]; x=p.x-cam;y=p.y;a=p.age;face=p.facing;w,h=p.data.size
    g=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if style=='kunai':
        for j in range(5):
            pygame.draw.line(g,(255,218,64,155-j*25),(x-face*(12+j*8),y+j%2),(x+face*10,y),max(1,4-j))
        pts=[(x+face*17,y),(x+face*4,y-5),(x+face*5,y-10),(x-face*4,y-4),(x-face*12,y-3),(x-face*12,y+3),(x-face*4,y+4),(x+face*5,y+10),(x+face*4,y+5)]
        pygame.draw.polygon(g,(28,32,42),pts);pygame.draw.lines(g,(202,218,234),True,pts,1)
        pygame.draw.line(g,(255,255,235),(x-face*4,y),(x+face*17,y),1);pygame.draw.circle(g,(202,212,229),(round(x-face*15),round(y)),4,2)
        flash(g,x-face*18,y,6,a,.75)
    elif style=='seal':
        r=min(w,h)*(.34+.13*min(1,a/7));ring(g,x,y,r,a);flash(g,x,y,r*.52,a,.8)
    else:
        r=min(w,h)*(.27+.19*min(1,a/8));orb(g,x,y,r,a)
        for j in range(12):
            ang=j*math.tau/12+a*.09;u=(a*.11+j*.13)%1
            rr=r*(.92+u*.8);px=x+math.cos(ang)*rr;py=y+math.sin(ang)*rr
            pygame.draw.line(g,(165,238,255,round(210*(1-u))),(px,py),(px+math.cos(ang)*r*.25,py+math.sin(ang)*r*.25),max(1,round(r*.045)))
        if style=='chakra':
            # Golden flash surrounding a cyan Rasengan, matching the reference's two-color palette.
            for j in range(3):
                ang=a*.1+j*math.tau/3; xx=x+math.cos(ang)*r*1.36; yy=y+math.sin(ang)*r*1.05
                flash(g,xx,yy,r*.24,a+j,.55)
        if a<7 or p.life<8:
            flash(g,x,y,r*1.15,a,.35 if a<7 else .65)
    if p.life<7:g.set_alpha(max(0,round(255*p.life/7)))
    s.blit(g,(0,0));return True

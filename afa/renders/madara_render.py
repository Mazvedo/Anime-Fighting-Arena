"""Madara sprite and VFX package."""
import math
import random
import pygame

OUT = (22, 22, 28)
TAU = math.tau


def draw_hair(s, pose, scale, T, head, front=False):
    """The unchanged v3 hair geometry, drawn in the shared character rig."""
    hair_dark = (30, 37, 33)
    hair_mid = (52, 64, 53)
    hair_hi = (84, 95, 77)
    def off(p,x,y): return (p[0]+x,p[1]+y)
    def poly(points,col,edge=True):
        pts=[tuple(round(v) for v in T(p)) for p in points]
        pygame.draw.polygon(s,col,pts)
        if edge: pygame.draw.lines(s,OUT,True,pts,max(1,round(scale)))
    def ln(a,b,col,w=1):
        pygame.draw.line(s,col,tuple(round(v) for v in T(a)),tuple(round(v) for v in T(b)),max(1,round(w*scale)))
    def back_hair(head):
        # All long locks lie behind the torso, trailing towards the rear (-x).
        # The roots and silhouette follow the animated head and upper body.
        hx,hy=head
        lean=pose.get('lean',0)
        sweep=max(-5,min(7,lean*.13))
        def h(x,y): return off(head,x-sweep*max(0,y)/40,y)
        poly([h(-8,-9),h(-15,-13),h(-13,-19),h(-20,-15),h(-14,-25),h(-7,-19),h(-3,-24),h(4,-20),h(10,-12),h(4,2),h(-1,13),h(-4,24),h(-6,39),h(-12,33),h(-13,43),h(-17,33),h(-23,40),h(-22,29),h(-29,32),h(-24,20),h(-30,21),h(-22,8),h(-23,4),h(-15,-1)],hair_dark)
        for pts in [ [(-12,-12),(-8,-6),(-11,11),(-18,25),(-23,28),(-17,12)], [(-7,-8),(-1,-4),(-4,13),(-9,31),(-13,37),(-12,20)], [(-17,-9),(-12,-5),(-17,9),(-24,18),(-21,7)] ]:
            poly([h(x,y) for x,y in pts],hair_mid,False)
        for pts in [[(-11,-15),(-10,-6),(-15,9),(-21,24)],[(-5,-11),(-4,1),(-9,19),(-13,34)],[(-18,-10),(-16,-4),(-23,13)]]:
            for a,b in zip(pts,pts[1:]):ln(h(*a),h(*b),hair_hi,.85)

    def front_hair(head):
        def h(x,y):return off(head,x,y)
        # Spiky, irregular crown with an asymmetric fringe. Only the far eye is covered.
        poly([h(-9,6),h(-13,2),h(-11,-3),h(-17,-4),h(-12,-9),h(-19,-12),h(-10,-13),h(-14,-20),h(-6,-17),h(-6,-25),h(-1,-19),h(3,-25),h(5,-19),h(13,-21),h(9,-15),h(16,-14),h(10,-10),h(14,-7),h(7,-6),h(4,-8),h(3,-5),h(1,-3),h(-1,4),h(-4,10),h(-5,4),h(-8,11)],hair_dark)
        for pts in [[(-13,-11),(-7,-13),(-3,-20),(-4,-9),(-8,-1),(-9,5)], [(-4,-16),(3,-21),(1,-12),(-2,-4),(-4,6)], [(4,-17),(10,-18),(6,-12),(3,-9)], [(-11,-17),(-8,-14),(-10,-8)]]:
            poly([h(x,y) for x,y in pts],hair_mid,False)
        ln(h(-10,-12),h(-5,-17),hair_hi,.85)
        ln(h(-3,-13),h(1,-19),hair_hi,.85)
        ln(h(4,-15),h(8,-17),hair_hi,.85)

    if front: front_hair(head)
    else: back_hair(head)


def _glow(s, x, y, r, color, a=160):
    for i in range(8, 0, -1):
        rr = max(1, int(r * i / 8))
        pygame.draw.circle(s, (*color, int(a * (1 - i / 9) ** 1.45)), (int(x), int(y)), rr)


def _jagged_ring(g, x, y, r, color, width=3, points=22, phase=0.0):
    pts = []
    for i in range(points):
        ang = phase + i * TAU / points
        rr = r + math.sin(ang * 3.0 + phase) * (r * 0.08) + ((i % 2) * 2 - 1) * (r * 0.04)
        pts.append((x + math.cos(ang) * rr, y + math.sin(ang) * rr))
    pygame.draw.lines(g, color, True, pts, width)


def _shock(g, x, y, r, col):
    for ang in (-0.85, -0.35, 0.1, 0.55, 1.0):
        pts = [(x, y)]
        for k in range(1, 5):
            pts.append((x + math.cos(ang) * r * (k * 0.22) + (k % 2) * 8 - 4,
                        y + math.sin(ang) * r * (k * 0.22) + ((k + 1) % 2) * 8 - 4))
        pygame.draw.lines(g, col, False, pts, 2)


def _fire(s, x, y, r, t, cone=False, face=1):
    """Opaque, irregular flame silhouettes, hot interiors and coherent trails."""
    g=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    # Draw in local forward-facing coordinates. A wave widens towards its front.
    def P(u,v):return (round(x+face*u),round(y+v))
    def poly(pts,col):pygame.draw.polygon(g,col,[P(u,v) for u,v in pts])
    length=r*(2.65 if cone else 1.85)
    height=r*(.94 if cone else .72)
    grow=min(1,.38+t*.12)
    phase=t*.19
    # Rounded forward head, tapered streaming tail and animated tongues.
    def silhouette(k,shift):
        pts=[]
        for i in range(64):
            a=i*TAU/64
            f=1+.067*math.sin(a*5+phase+shift)+.035*math.sin(a*9-phase*1.7)
            u=math.cos(a)*length*.50*k*f
            v=math.sin(a)*height*k*f*grow
            if u<0:
                u*=1.30
                v*=.92+.21*math.sin(a*3+phase)
            pts.append((u+shift*r*.08,v))
        return pts
    for k,col in [(1.12,(125,31,14,90)),(1.0,(177,42,9,255)),(.93,(244,76,12,255)),(.78,(255,126,18,255)),(.53,(255,190,36,255)),(.29,(255,239,120,255)),(.14,(255,252,202,255))]:
        poly(silhouette(k,0.9-k),col)
    def tongue(u,v,span,width,phase2,col):
        # Tapered sinuous streams; all flames sweep backwards from the head.
        top=[];bottom=[]
        for j in range(22):
            q=j/21
            px=u-span*q
            py=v+math.sin(q*math.pi*1.5+phase2)*width*.75*q
            ww=width*(math.sin(math.pi*q)**.65)*(.95-.50*q)
            top.append((px,py-ww));bottom.append((px,py+ww))
        poly(top+bottom[::-1],col)
    for j in range(11 if cone else 8):
        v=(j%6-2.5)*height*.24
        u=length*(.39-.11*(j%4))
        span=length*(.5+.20*math.sin(j*1.73+phase))
        wid=height*(.13+.055*math.cos(j*2.4+phase))
        tongue(u,v,span,wid*1.45,phase+j*1.4,(238,65,9,255))
        tongue(u+r*.03,v,span*.86,wid,phase+j*1.4,(255,147+int(26*(1+math.sin(j+phase))),22,255))
        tongue(u+r*.04,v,span*.64,wid*.38,phase+j*1.4,(255,235,104,250))
    # Stable sparks flow backwards and dissipate instead of flickering in place.
    for i in range(33 if cone else 22):
        q=(i*.137+t*.034)%1
        u=length*.43-q*length*1.28
        v=math.sin(i*2.37+q*3)*height*(.27+q*.85)
        alpha=int(230*(1-q*.77))
        pygame.draw.line(g,(255,210+int(34*(1-q)),100,alpha),P(u,v),P(u-r*(.07+q*.13),v+math.sin(i)*4),max(1,int(3-q*2)))
    s.blit(g,(0,0))

def _wood_dragon(s, x, y, w, t, face=1):
    g = pygame.Surface(s.get_size(), pygame.SRCALPHA)
    pts = []
    for i in range(13):
        u = i / 12.0
        xx = x + face * (u * w)
        yy = y - math.sin(u * math.pi * 1.12 + t * 0.05) * (28 - u * 8) - (1 - u) * 6
        pts.append((xx, yy))
    pygame.draw.lines(g, (52, 34, 18, 220), False, pts, 28)
    pygame.draw.lines(g, (106, 78, 40, 235), False, pts, 20)
    pygame.draw.lines(g, (154, 124, 70, 245), False, pts, 10)
    pygame.draw.lines(g, (206, 186, 110, 185), False, pts, 3)
    # Fins / spines.
    for j, p in enumerate(pts[1:-1], 1):
        size = 7 + (j % 3) * 2
        tri = [(p[0] - face * size * 0.8, p[1] - 4), (p[0] - face * size * 0.15, p[1] - 16 - (j % 2) * 4), (p[0] + face * size * 0.4, p[1] - 3)]
        pygame.draw.polygon(g, (132, 122, 78, 200), tri)
        pygame.draw.lines(g, (184, 170, 108), True, tri, 1)
    hx, hy = pts[-1]
    head = [
        (hx + face * 20, hy), (hx + face * 10, hy - 18), (hx - face * 10, hy - 23),
        (hx - face * 24, hy - 9), (hx - face * 20, hy + 7), (hx - face * 4, hy + 18), (hx + face * 12, hy + 12)
    ]
    pygame.draw.polygon(g, (92, 74, 40, 248), head)
    pygame.draw.polygon(g, (152, 128, 78, 248), [
        (hx + face * 12, hy), (hx + face * 3, hy - 10), (hx - face * 7, hy - 13),
        (hx - face * 13, hy - 3), (hx - face * 8, hy + 5), (hx + face * 5, hy + 4)
    ])
    pygame.draw.circle(g, (204, 255, 112), (int(hx + face * 3), int(hy - 6)), 3)
    # mouth / horn
    pygame.draw.line(g, (206, 230, 126), (hx + face * 10, hy - 2), (hx + face * 20, hy - 8), 2)
    pygame.draw.line(g, (194, 170, 108), (hx - face * 1, hy - 16), (hx + face * 8, hy - 25), 2)
    pygame.draw.line(g, (194, 170, 108), (hx - face * 7, hy - 15), (hx - face * 15, hy - 24), 2)
    # green chakra / debris.
    for j in range(16):
        px = x + face * (w * j / 16.0) + ((j % 2) * 3 - 1) * 5
        py = y - math.sin(j * 0.8 + t * 0.07) * 18 + (j % 3) * 4 - 7
        pygame.draw.circle(g, (174, 248, 118, 110), (int(px), int(py)), 3)
    s.blit(g, (0, 0))


def _susanoo_wave(s,x,y,r,t,face=1):
    """Long curved chakra slash with tapering points, not a circular orb."""
    g=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    def P(u,v):return (round(x+face*u),round(y+v))
    def crescent(k,col):
        outer=[];inner=[]
        for i in range(31):
            u=i/30; a=-1.38+u*2.78
            xx=(math.cos(a)-.35)*r*1.42
            yy=math.sin(a)*r*.95
            w=math.sin(math.pi*u)**.65*r*.32*k
            outer.append(P(xx+w,yy));inner.append(P(xx-w,yy))
        pygame.draw.polygon(g,col,outer+inner[::-1])
    for k,c in [(1.55,(28,74,255,70)),(1.10,(52,136,255,190)),(.68,(112,210,255,235)),(.23,(230,255,255,255))]:crescent(k,c)
    for j in range(12):
        q=(j*.17+t*.045)%1; yy=(j%7-3)*r*.26
        pygame.draw.line(g,(145,220,255,int(200*(1-q))),P(r*(.1-q),yy),P(r*(.65-q),yy-r*.2),max(1,3-int(2*q)))
    s.blit(g,(0,0))


def _susanoo_avatar(s,x,y,scale=1.0,alpha=210,face=1,age=0,form='full'):
    """Layered translucent spectral warrior with tengu helmet and plated armor.
    y is the ground/feet anchor, never the projectile's centre."""
    g=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    phase=age*.14
    def P(u,v):return (round(x+face*u*scale),round(y+v*scale))
    def C(rgb,a=1):return (*rgb,max(0,min(255,round(alpha*a))))
    dark=(25,65,174); mid=(47,126,232); light=(101,191,255); edge=(160,226,255); white=(226,250,255)
    def poly(pts,c=mid,a=.62,w=1):
        pp=[P(*v) for v in pts];pygame.draw.polygon(g,C(c,a),pp)
        if w:pygame.draw.lines(g,C(edge,.92),True,pp,max(1,round(w*scale)))
    def line(pts,c=edge,a=.85,w=1):pygame.draw.lines(g,C(c,a),False,[P(*v) for v in pts],max(1,round(w*scale)))
    # Flickering irregular blue flame banks with pale cores.
    for i in range(22):
        u=-68+i*6.4; hh=9+18*(.5+.5*math.sin(i*2.2+phase*2)); dx=5*math.sin(i+phase)
        def flicker(k,c,a):
            left=[];right=[]
            for j in range(12):
                q=j/11;xx=u+dx*q+2.1*math.sin(q*6+i+phase)*q;ww=(6.5*(1-q)**.75+1)*k
                left.append((xx-ww,-q*hh*k));right.append((xx+ww,-q*hh*k))
            poly(left+right[::-1],c,a,0)
        flicker(1.18,(26,63,227),.66);flicker(.86,(71,132,255),.95);flicker(.50,white,.99)
    if form=='rib':
        # Skeleton guard seen in the video: spine, curved ribs and enormous chakra arm.
        for j in range(5):
            v=-32-j*14
            poly([(-32,v-5),(-47,v-11),(-42,v-18),(-17,v-9),(10,v-11),(37,v-19),(43,v-12),(26,v),(1,v+4),(-17,v+3)],mid,.60,1.5)
        poly([(-12,-108),(-4,-115),(9,-112),(12,-20),(-7,-18)],light,.48)
        poly([(-34,-86),(-48,-94),(-66,-72),(-75,-32),(-63,-22),(-52,-57),(-24,-69)],mid,.60,1.5)
        poly([(30,-92),(45,-97),(76,-64),(92,-53),(91,-30),(68,-27),(60,-45),(33,-66)],mid,.66,1.5)
        poly([(73,-53),(97,-54),(105,-42),(99,-26),(80,-24),(68,-35)],light,.68,1.5)
        for j in range(4):line([(75+j*6,-46),(77+j*6,-31)],white,.7)
    else:
        # silhouette, back wings, greaves and layered battle skirt
        if form=='full':
            for d in (-1,1):
                poly([(d*22,-120),(d*58,-155),(d*91,-206),(d*83,-145),(d*111,-170),(d*89,-110),(d*48,-81)],dark,.37,1.3)
                line([(d*28,-118),(d*67,-153),(d*91,-206)],light,.7,2)
        for d in (-1,1):
            poly([(d*7,-71),(d*33,-69),(d*43,-30),(d*35,-8),(d*48,-2),(d*18,0),(d*14,-26)],dark,.72,1.4)
            poly([(d*13,-61),(d*32,-64),(d*37,-37),(d*24,-29),(d*14,-40)],mid,.72)
            poly([(d*16,-28),(d*33,-28),(d*34,-10),(d*44,-5),(d*19,-4)],light,.52)
        poly([(-31,-110),(31,-110),(25,-68),(39,-40),(12,-34),(0,-46),(-12,-34),(-39,-40),(-25,-68)],dark,.70,1.5)
        for j in range(3):
            v=-69+j*9
            for d in (-1,1):poly([(d*2,v),(d*24,v-3),(d*(30+j*3),v+9),(d*4,v+13)],mid,.66)
        # breastplate and waist seal
        poly([(-32,-143),(-14,-153),(0,-147),(14,-153),(32,-143),(26,-106),(0,-92),(-26,-106)],mid,.69,1.5)
        poly([(-24,-139),(0,-146),(24,-139),(19,-119),(0,-110),(-19,-119)],light,.45,1.5)
        poly([(0,-136),(10,-128),(0,-116),(-10,-128)],dark,.7)
        for j in range(3):line([(-19,-111+j*5),(0,-105+j*5),(19,-111+j*5)],edge,.8)
        # shoulders and articulated, plated arms. Forward arm extends during attack.
        reach=12*math.sin(min(1,age/16)*math.pi/2)
        for d in (-1,1):
            ex=d*(59+(reach if d==1 else 0));ey=-102 if d==1 else -99
            poly([(d*20,-146),(d*43,-151),(d*54,-134),(d*45,-117),(d*25,-123)],mid,.75,1.6)
            poly([(d*24,-143),(d*43,-145),(d*46,-133),(d*31,-129)],light,.56)
            poly([(d*42,-125),(d*49,-129),(ex+7*d,ey-5),(ex-3*d,ey+7),(d*37,-116)],dark,.75,1.4)
            hx=ex+d*(26 if d==1 else 5);hy=ey+(-8 if d==1 else 26)
            poly([(ex-5*d,ey-5),(ex+7*d,ey-8),(hx+7*d,hy-6),(hx+6*d,hy+6),(hx-6*d,hy+7),(ex-5*d,ey+7)],mid,.78,1.3)
            line([(ex,ey),(hx,hy)],light,.7,2)
            poly([(hx-7,hy-8),(hx+8,hy-8),(hx+13,hy),(hx+8,hy+10),(hx-7,hy+10),(hx-12,hy)],light,.7,1.3)
            for j in range(3):line([(hx-5+j*5,hy-5),(hx-5+j*5,hy+6)],white,.55)
        # Helmet: pointed crown, horns, long mask and glowing eyes.
        poly([(-16,-149),(-21,-169),(-13,-180),(-21,-204),(-5,-190),(0,-215),(8,-190),(24,-204),(18,-179),(22,-164),(14,-149),(0,-143)],dark,.84,1.7)
        poly([(-15,-174),(-7,-187),(0,-201),(8,-187),(15,-174),(9,-161),(0,-154),(-9,-161)],mid,.83,1.2)
        poly([(-13,-174),(-3,-169),(-8,-166),(-14,-169)],white,1,0)
        poly([(13,-174),(3,-169),(8,-166),(14,-169)],white,1,0)
        poly([(0,-174),(6,-161),(0,-151),(-6,-161)],light,.65,1)
        line([(-9,-156),(0,-149),(9,-156)],edge,.9)
        if form=='full':
            # Twin curved energy blades, broad bright edges, tapered tips.
            for d in (-1,1):
                poly([(d*80,-96),(d*85,-110),(d*113,-139),(d*140,-177),(d*132,-143),(d*109,-111),(d*91,-94)],light,.73,1.8)
                line([(d*85,-106),(d*111,-136),(d*140,-177)],white,.98,2.5)
    # Animated chakra motes; no solid circles around the character.
    for i in range(32):
        q=(i*.137+age*.026)%1;u=math.sin(i*2.399+phase*.4)*(53+q*22);v=-q*(120 if form=='rib' else 205)
        pygame.draw.line(g,C(light,1-q*.6),P(u,v),P(u+2*math.sin(i),v-3-4*q),max(1,round(1.5*scale)))
    s.blit(g,(0,0))

def _meteor(s, x, y, r, t, big=False):
    g = pygame.Surface(s.get_size(), pygame.SRCALPHA)
    # fiery aura and trail
    for i in range(6):
        _glow(g, x, y, r * (1.06 + i * 0.12), (255, 122, 48), 56)
    for j in range(14):
        ang = 2.52 + (j - 7) * 0.05
        dist = r * (1.2 + j * 0.12) + (t * 3 % 10)
        pygame.draw.line(g, (255, 150, 52, 200), (x + math.cos(ang) * r * 0.7, y + math.sin(ang) * r * 0.7), (x + math.cos(ang) * dist, y + math.sin(ang) * dist), 3)
    pygame.draw.circle(g, (70, 58, 52, 255), (int(x), int(y)), int(r))
    pygame.draw.circle(g, (112, 96, 84, 255), (int(x), int(y)), int(r * 0.87))
    rng = random.Random(int(t) * 19 + (11 if big else 5))
    for i in range(42 if big else 28):
        a = i * TAU / (42 if big else 28) + 0.24
        rr = r * (0.22 + rng.random() * 0.60)
        px = x + math.cos(a) * rr
        py = y + math.sin(a) * rr
        pygame.draw.circle(g, (86, 72, 62, 220), (int(px), int(py)), rng.randint(3, 10 if big else 8))
    # cracks
    for ang in (-1.2, -0.55, 0.05, 0.72, 1.36, 2.1):
        ex = x + math.cos(ang) * r * 0.76
        ey = y + math.sin(ang) * r * 0.76
        pygame.draw.line(g, (46, 40, 38, 210), (x, y), (ex, ey), 3)
    s.blit(g, (0, 0))


def projectile(s, p, cam, t):
    if not p.data.name.startswith('madara:'):
        return False
    style = p.data.name.split(':', 1)[1]
    x = p.x - cam
    y = p.y
    age = p.age
    face = 1 if getattr(p, 'facing', 1) >= 0 else -1
    if style == 'fireball':
        _fire(s, x, y, 50, age, False, face)
        return True
    if style == 'flamewave':
        _fire(s, x + face * 24, y, 76, age, True, face)
        return True
    if style == 'wooddragon':
        _wood_dragon(s, x - face * 34, y + 12, 172, age, face)
        return True
    if style == 'susanoowave':
        # Avatar remains over Madara while the crescent moves independently.
        ox=getattr(p.owner,'x',p.x)-cam; ground=316-getattr(p.owner,'alt',0)
        if age<22:_susanoo_avatar(s,ox,ground,.94,min(210,95+age*18, max(0,(23-age)*30)),face,age,'rib')
        _susanoo_wave(s,x,y,86,age,face)
        return True
    if style == 'susanooburst':
        ox=getattr(p.owner,'x',p.x)-cam; ground=316-getattr(p.owner,'alt',0)
        fade=min(1,(age+1)/4,max(0,getattr(p,'life',p.data.lifetime-age))/6)
        _susanoo_avatar(s,ox,ground,1.05,round(220*fade),face,age,'rib')
        if age>4:_susanoo_wave(s,x,y,62+min(20,age*2),age,face)
        return True
    if style == 'giantsusanoo':
        ox=getattr(p.owner,'x',p.x)-cam; ground=316-getattr(p.owner,'alt',0)
        fade=min(1,(age+1)/6,max(0,getattr(p,'life',p.data.lifetime-age))/10)
        _susanoo_avatar(s,ox,ground,1.36,round(225*fade),face,age,'full')
        if age>7:_susanoo_wave(s,x+face*40,y,118,age,face)
        return True
    if style in ('meteor', 'meteorbig'):
        big = style == 'meteorbig'
        r = 98 if big else 78
        yy = y - 150 + min(150, age * (2.4 if big else 2.9))
        _meteor(s, x, yy, r, age, big)
        if age > max(32, p.data.lifetime - 18):
            splash = pygame.Surface(s.get_size(), pygame.SRCALPHA)
            for i in range(5):
                _glow(splash, x, y + 8, 92 + i * 18, (255, 236, 214), 90)
            _shock(splash, x, y + 10, 120, (255, 208, 120, 155))
            s.blit(splash, (0, 0))
        return True
    return False

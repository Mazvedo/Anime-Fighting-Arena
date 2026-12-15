
"""Kakashi custom sprite and projectile effects."""
import math
import random
import pygame
from settings import GROUND_Y

OUT=(23,23,30)

def sprite(rig, pose, scale, canvas, anchor, J, extent):
    s = pygame.Surface((round(canvas[0] * scale), round(canvas[1] * scale)), pygame.SRCALPHA)
    b = rig.get('scale', 1.0)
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
        # Hair arranged in sharper upward spikes like roster/Sanji style.
        hair_pts = [
            off(head, -7, -1), off(head, -11, -7), off(head, -15, -7), off(head, -11, -13),
            off(head, -13, -18), off(head, -7, -16), off(head, -6, -24), off(head, -1, -18),
            off(head, 2, -25), off(head, 5, -18), off(head, 10, -23), off(head, 10, -16),
            off(head, 15, -18), off(head, 12, -11), off(head, 17, -9), off(head, 13, -4),
            off(head, 9, -2), off(head, 5, 1), off(head, 0, 0), off(head, -3, 3), off(head, -5, 1)
        ]
        poly(hair_pts, hair)
        ln(off(head, -7, -12), off(head, -4, -9), hair_hi, 1)
        ln(off(head, -1, -18), off(head, 1, -12), hair_hi, 1)
        ln(off(head, 4, -19), off(head, 6, -12), hair_hi, 1)
        ln(off(head, 9, -16), off(head, 10, -9), hair_hi, 1)

    skin = rig.get('skin', (218, 184, 154))
    skin_light = (242, 213, 186)
    vest = rig.get('vest', (118, 129, 111))
    vest_dark = (86, 97, 82)
    vest_hi = (149, 160, 141)
    shirt = rig.get('shirt', (41, 47, 84))
    shirt_hi = (58, 66, 112)
    pants = rig.get('pants', (33, 40, 77))
    pants_hi = (52, 60, 103)
    glove = rig.get('glove', (24, 28, 54))
    mask = rig.get('mask', (32, 39, 72))
    band = rig.get('band', (186, 191, 198))
    band_dark = (113, 118, 129)
    boot = rig.get('boot', (28, 34, 72))
    wrap = (230, 230, 222)
    hair = rig.get('hair', (207, 214, 226))
    hair_hi = (246, 247, 252)

    hip, ch, sh, h = J['hip'], J['chest'], J['sh'], J['head']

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
    hand(hb, True)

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

    # Front arm
    ef, hf = J['ef'], J['hf']
    limb(off(sh, 3.0, 1.0), ef, 5.0, 4.1, shirt, (24, 30, 58))
    limb(ef, hf, 3.9, 3.1, glove, (16, 18, 36))
    hand(hf, True)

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

    # Visible eye region and mask.
    poly([off(h, 0.5, -1.9), off(h, 7.2, -2.1), off(h, 6.8, 1.5), off(h, 1.1, 1.4)], (239, 235, 224))
    ln(off(h, 4.1, -0.4), off(h, 6.1, -0.5), OUT, 1)
    ln(off(h, 4.2, 0.3), off(h, 5.9, 0.3), (48, 52, 56), 1)
    if pose.get('kakashi_eye'):
        ln(off(h, 4.1, 0.2), off(h, 5.7, 0.2), (224, 37, 47), 1.5)
    poly([off(h, -6.2, 2.0), off(h, 0.8, 2.0), off(h, 4.3, 1.8), off(h, 7.0, 1.4), off(h, 7.0, 4.1), off(h, 4.2, 6.8), off(h, 0.0, 8.0), off(h, -5.2, 5.0)], mask)
    poly([off(h, 1.0, 2.8), off(h, 6.0, 2.4), off(h, 5.3, 4.9), off(h, 2.0, 5.8)], (49, 57, 90), False)
    # Hair side that drops over the covered eye.
    poly([off(h, -5.5, -3.0), off(h, 0.6, -3.6), off(h, -0.7, 2.0), off(h, -5.8, 2.7)], glove)
    ln(off(h, 2.0, 5.0), off(h, 3.6, 5.1), (74, 82, 102), 1)

    if pose.get('kakashi_cut'):
        x, y = T(hf)
        rr = 26 * scale
        pts = [(x + math.cos(-1.3 + i * .13) * rr, y + math.sin(-1.3 + i * .13) * rr) for i in range(20)]
        pygame.draw.lines(s, (142, 170, 213), False, pts, max(1, round(3 * scale)))
        pygame.draw.lines(s, (244, 250, 255), False, pts, max(1, round(scale)))
    return s

def _lightning(s,x,y,r,t,elong=1.0):
    rng = random.Random(int(t)*23+7)
    for j in range(7):
        pts=[(x-r*0.35,y)]
        for i in range(1,6):
            px = x-r*0.35 + i*(r*0.30*elong) + rng.randint(-8,8)
            py = y + rng.randint(-int(r*0.5), int(r*0.5))
            pts.append((px,py))
        for w,c in ((8,(56,105,255)), (4,(118,205,255)), (2,(245,252,255))):
            pygame.draw.lines(s,c,False,pts,w)
    pygame.draw.circle(s,(88,184,255),(int(x),int(y)),max(4,int(r*0.22)),2)
    pygame.draw.circle(s,(240,250,255),(int(x),int(y)),max(3,int(r*0.12)))


def _kunai(s,x,y,face,a):
    ang = a * 0.35
    pts=[]
    for px,py in [(-12,0),(0,-5),(16,0),(0,5)]:
        rx = math.cos(ang)*px - math.sin(ang)*py
        ry = math.sin(ang)*px + math.cos(ang)*py
        pts.append((x+rx*face,y+ry))
    pygame.draw.polygon(s,(220,226,236),pts)
    pygame.draw.polygon(s,(66,72,90),pts,2)
    pygame.draw.line(s,(92,54,30),(x-16*face,y),(x-4*face,y),3)
    pygame.draw.circle(s,(220,226,236),(int(x-18*face),int(y)),3,1)


def _hound_pack(s,x,y,r,t,face):
    for i in range(3):
        ox = x - face*(38 - i*26)
        oy = y + 18 - i*8
        body=[(ox-face*24,oy+6),(ox-face*10,oy-6),(ox+face*8,oy-10),(ox+face*20,oy-2),(ox+face*12,oy+10),(ox-face*8,oy+12)]
        pygame.draw.polygon(s,(74,155,255),body)
        pygame.draw.polygon(s,(236,242,255),body,2)
        pygame.draw.line(s,(236,242,255),(ox-face*6,oy+9),(ox-face*12,oy+20),2)
        pygame.draw.line(s,(236,242,255),(ox+face*6,oy+8),(ox+face*2,oy+22),2)
        pygame.draw.line(s,(236,242,255),(ox+face*14,oy-1),(ox+face*24,oy-8),2)
        for z in range(3):
            pygame.draw.line(s,(90,190,255),(ox-face*26-z*6*face,oy+6-z*2),(ox-face*38-z*8*face,oy+3-z*4),1)


def _beast(s,x,y,r,t,face):
    pts=[(x-face*r*0.75,y+r*0.12),(x-face*r*0.28,y-r*0.35),(x+face*r*0.10,y-r*0.42),(x+face*r*0.34,y-r*0.18),(x+face*r*0.68,y-r*0.05),(x+face*r*0.82,y+r*0.08),(x+face*r*0.36,y+r*0.24)]
    pygame.draw.polygon(s,(56,120,255),pts)
    pygame.draw.polygon(s,(236,250,255),pts,3)
    for j in range(8):
        _lightning(s, x-face*r*0.2+j*face*12, y-r*0.02+math.sin((t+j)*0.3)*3, r*0.35, t+j, 0.7)
    pygame.draw.circle(s,(242,250,255),(int(x+face*r*0.72),int(y-r*0.01)),max(2,int(r*0.05)))


def _earth_wall(s,x,y,w,h):
    rect=pygame.Rect(int(x-w/2), int(y-h), int(w), int(h))
    pygame.draw.rect(s,(111,88,63),rect)
    pygame.draw.rect(s,(214,192,154),rect,3)
    for i in range(5):
        xx=rect.left+8+i*w/5
        pygame.draw.line(s,(76,58,42),(xx,rect.top+4),(xx+8,rect.bottom-4),2)
    for i in range(4):
        yy=rect.top+8+i*h/4
        pygame.draw.line(s,(148,124,98),(rect.left+4,yy),(rect.right-4,yy+2),2)



def _bolt(s,pts,width=5):
    for w,c in ((width+5,(27,66,222,110)),(width+2,(39,139,255,225)),(width,(77,209,255,255)),(max(1,width//3),(242,253,255,255))):
        pygame.draw.lines(s,c,False,pts,w)

def _electric(s,x,y,r,a,face=1):
    rng=random.Random(int(a)*31+11)
    for j in range(9):
        ang=j*math.tau/9+a*.17
        pts=[(x,y)]
        for i in range(1,6):
            f=i/5;pts.append((x+math.cos(ang)*r*f+rng.uniform(-6,6),y+math.sin(ang)*r*f*.75+rng.uniform(-6,6)))
        _bolt(s,pts,3)
    for rr,c in [(r*.30,(33,108,240)),(r*.22,(64,204,255)),(r*.13,(250,255,255))]:
        pygame.draw.circle(s,c,(int(x),int(y)),max(2,int(rr)))

def _crescent(s,x,y,r,a):
    pts=[(x+math.cos(a*.08+i*.10)*r,y+math.sin(a*.08+i*.10)*r*.48) for i in range(45)]
    _bolt(s,pts,3)

def _water(s,x,y,w,h,a,face):
    # Coiled dragon, raised column, head with a snout and crest, falling water.
    u=min(1,a/10);r=w*.37; top=y-h*.53*u; base=y+h*.24
    for j in range(10):
        yy=base-(base-top)*j/10;xx=x+math.sin(j*.72+a*.09)*r*.26
        pygame.draw.ellipse(s,(25,136,212,105),(xx-r*.44,yy-14,r*.88,31))
        pygame.draw.ellipse(s,(76,211,248,110),(xx-r*.30,yy-10,r*.60,20))
    for j in range(3):
        pts=[]
        for i in range(51):
            q=i/50; ang=q*math.tau*1.8+a*.09+j*.65
            pts.append((x+math.sin(ang)*r*(.65+.35*q),base-(base-top)*q))
        for width,col in ((29,(16,102,205,140)),(20,(32,174,243,220)),(13,(76,222,255,245)),(4,(222,252,255,240))):
            pygame.draw.lines(s,col,False,pts,width)
    hx=x+face*r*.45;hy=top+12
    def pts(seq):return [(hx+face*i,hy+j) for i,j in seq]
    pygame.draw.polygon(s,(30,152,224,240),pts([(-38,12),(-29,-18),(-15,-12),(-8,-30),(2,-15),(15,-25),(19,-10),(43,-4),(52,4),(41,14),(18,12),(38,24),(12,23),(-14,14)]))
    pygame.draw.polygon(s,(132,239,255,255),pts([(-27,1),(-15,-11),(-8,-22),(0,-9),(15,-15),(17,-5),(42,2),(46,5),(18,7),(5,4),(-6,11)]))
    pygame.draw.polygon(s,(10,75,155),pts([(11,2),(22,4),(14,6)]));pygame.draw.line(s,(247,255,255),*pts([(18,3),(22,4)]),2)
    for j in range(24):
        phase=(a*.12+j*.19)%1;ang=j*2.4
        px=x+math.cos(ang)*r*(.4+phase);py=base-phase*h*.55
        pygame.draw.line(s,(165,242,255,220),(px,py),(px+math.cos(ang)*8,py+8),2)
    for j in range(15):
        ang=j*2.4; px=x+math.cos(ang)*r*(.5+(j%4)*.16);py=base+math.sin(ang)*12
        pygame.draw.circle(s,(84,220,255,220),(int(px),int(py)),5+j%5)
        pygame.draw.circle(s,(223,252,255,230),(int(px-2),int(py-2)),2+j%4)
    _crescent(s,x,base,w*.48,a)

def _fire_new(s,x,y,w,h,a,face):
    # Irregular flame tongues, bright core and rearward tapered plume.
    r=h*.50; rng=random.Random(44); phase=a*.19
    for scale,col in ((1.17,(115,16,9,125)),(1,(232,48,12,245)),(.77,(255,114,14,255)),(.51,(255,196,48,255)),(.28,(255,247,183,255))):
        pts=[]
        for i in range(52):
            ang=i*math.tau/52; rear=max(0,-math.cos(ang)*face)
            rr=r*scale*(1+.16*math.sin(ang*7+phase)+.09*math.sin(ang*13-phase*2))
            pts.append((x+math.cos(ang)*rr*(1+rear*1.15),y+math.sin(ang)*rr*.84))
        pygame.draw.polygon(s,col,pts)
    for j in range(22):
        ang=j*2.399;u=.28+.48*((j*7%19)/19);px=x+math.cos(ang+phase*.45)*r*u;py=y+math.sin(ang)*r*u*.76
        rr=max(3,int(r*(.12+.06*math.sin(phase+j))))
        pygame.draw.ellipse(s,(255,125+int(80*(1-u)),29,220),(px-rr,py-rr*.7,rr*2,rr*1.4))
        if j%3==0:pygame.draw.ellipse(s,(255,235,123,230),(px-rr*.48,py-rr*.34,rr*.96,rr*.68))
    for j in range(35):
        u=(a*.09+rng.random())%1;px=x-face*(r*.2+u*w*.78);py=y+(rng.random()-.5)*h*(1-u*.65)
        pygame.draw.line(s,(255,172,42,int(240*(1-u))), (px,py),(px-face*(5+u*20),py-3),2)

def _dogs(s,x,y,a,face):
    # Original small ninja dogs emerge from rounded white smoke clouds.
    for j in range(5):
        u=min(1,max(0,(a-j*3)/10));xx=x-face*(80-j*32)*(1-u*.6);yy=y+35-j%2*12
        for i in range(6):
            rr=max(2,int((12+i%2*5)*(1-u*.75)));ang=i*math.tau/6
            pygame.draw.circle(s,(229,239,246,int(230*(1-u*.65))),(int(xx+math.cos(ang)*12),int(yy+math.sin(ang)*9)),rr)
        if u<.18:continue
        c=[(120,92,66),(172,143,99),(105,108,120),(197,176,136),(80,68,60)][j]
        def pp(seq):return [(xx+face*i,yy+k) for i,k in seq]
        body=pp([(-23,0),(-13,-10),(4,-10),(12,-5),(19,-7),(24,0),(18,7),(9,7),(7,15),(2,15),(1,7),(-11,7),(-16,15),(-21,15),(-17,5)])
        pygame.draw.polygon(s,c,body);pygame.draw.polygon(s,(42,37,37),body,2)
        pygame.draw.polygon(s,c,pp([(6,-7),(9,-19),(17,-11),(20,-18),(24,-7),(29,-1),(22,6),(12,3)]))
        pygame.draw.line(s,(54,85,122),*pp([(8,-5),(17,4)]),4);pygame.draw.line(s,(205,213,224),*pp([(10,-5),(15,-2)]),2)
        pygame.draw.circle(s,(24,24,29),tuple(map(int,pp([(23,-4)])[0])),2)
        pygame.draw.line(s,c,*pp([(-20,0),(-30,-12)]),4)

def _pillars(s,x,y,w,a):
    rng=random.Random(int(a)*13+8)
    for j in range(5):
        xx=x+(j-2)*w*.16;pts=[(xx,0)]
        for i in range(1,10):pts.append((xx+rng.randint(-15,15),i*max(20,y+30)/9))
        _bolt(s,pts,9 if j==2 else 4)
    _electric(s,x,y+25,w*.6,a);_crescent(s,x,y+26,w*.63,a)

def _kamui(s,x,y,r,a,life):
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);layer.fill((3,8,29,140));s.blit(layer,(0,0));layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    k=min(1,a/8);r*=k
    for j in range(7):
        pts=[]
        for i in range(61):
            u=i/60;ang=j*math.tau/7+a*.13+u*4.4;rr=r*(1-u*.91)
            pts.append((x+math.cos(ang)*rr*1.5,y+math.sin(ang)*rr))
        for ww,col in ((18,(96,138,211,65)),(9,(173,217,249,145)),(3,(239,248,255,220))):pygame.draw.lines(layer,col,False,pts,ww)
    pygame.draw.circle(layer,(225,242,255),(int(x),int(y)),max(4,int(r*.11)))
    pygame.draw.circle(layer,(4,5,12),(int(x),int(y)),max(2,int(r*.08)))
    if life<7:
        f=pygame.Surface(s.get_size(),pygame.SRCALPHA);f.fill((250,253,255,int(180*(7-life)/7)));layer.blit(f,(0,0))
    s.blit(layer,(0,0))

def projectile(s,p,cam,t):
    if not p.data.name.startswith('kakashi:'):return False
    style=p.data.name.split(':',2)[1];x=p.x-cam;y=p.y;a=p.age;face=p.facing;w,h=p.data.size
    if style=='kamui':_kamui(s,x,y,w*.58,a,p.life);return True
    g=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if style=='kunai':_kunai(g,x,y,face,a)
    elif style in ('fire','fireball'):_fire_new(g,x,y,w,h,a,face)
    elif style=='dogs':_dogs(g,x,y,a,face)
    elif style=='water':_water(g,x,y,w,h,a,face)
    elif style=='pillar':_pillars(g,x,y,w,a)
    elif style=='arc':
        if a<12:_electric(g,x,y,42,a,face)
        else:
            rng=random.Random(a*7+4)
            for j in range(4):
                pts=[(x+face*(j-2)*8,y+45)]
                for k in range(1,12):pts.append((x+face*math.sin(k*.26+j)*w*.21+rng.randint(-8,8),y+45-k*25))
                _bolt(g,pts,7 if j==2 else 3)
            _crescent(g,x,y+30,58,a)
            _electric(g,x,y-40,36,a,face)
    else:_electric(g,x,y,min(w,h)*.65,a,face)
    if p.life<6:g.set_alpha(max(0,int(255*p.life/6)))
    s.blit(g,(0,0));return True

def fighter_layer(s,f,frame,cam,gy):
    if f.data.id!='kakashi':return False
    x=int(f.x-cam);y=int(GROUND_Y-f.alt);m=f.move;t=f.move_f if m else 0
    slot=m.slot if m and f.state=='attack' else ''
    g=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if slot in ('sk','f_sk','air_sk') and 3<=t<m.startup+m.active:
        if t>=m.startup-4:
            for i in range(3,0,-1):
                ghost=frame.copy();ghost.set_alpha(35+i*12);s.blit(ghost,(x-frame.get_width()//2-f.facing*i*13,y-gy))
        _electric(g,x+f.facing*20,y-40,32,t,f.facing)
    elif slot=='cr_sk' and m.startup<=t<m.startup+m.active:
        for j in range(12):
            xx=x+(j-5.5)*4;phase=(t*3+j*13)%65;hh=25+phase
            pygame.draw.polygon(g,(22,77+phase,245,135),[(xx-8,y),(xx-11,y-hh*.4),(xx+math.sin(t*.2+j)*11,y-hh),(xx+8,y-hh*.42),(xx+5,y)])
        _crescent(g,x,y-5,30,t)
    elif slot in ('sp_ult','air_sp_ult') and t<m.startup:
        pygame.draw.circle(g,(191,25,52,220),(x+f.facing*6,y-66),13,2)
        for j in range(3):
            ang=t*.15+j*math.tau/3;pygame.draw.circle(g,(207,39,59),(int(x+f.facing*6+math.cos(ang)*9),int(y-66+math.sin(ang)*9)),3)
    s.blit(frame,(x-frame.get_width()//2,y-gy));s.blit(g,(0,0));return True

"""Obito: original articulated pixel-art and reference-inspired game effects."""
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

    def hand(p, gloved=True):
        col = glove if gloved else skin
        poly([off(p, -3.2, -3.0), off(p, 2.0, -4.0), off(p, 4.8, -1.2), off(p, 4.0, 3.0), off(p, -0.5, 4.0), off(p, -4.0, 1.0)], col)

    def spiky_hair(head):
        # Compact anime-style Obito hair in the same family as the roster.
        hair = [
            off(head, -8, -2), off(head, -10, -8), off(head, -14, -9), off(head, -11, -14),
            off(head, -7, -16), off(head, -6, -22), off(head, -2, -18), off(head, 2, -23),
            off(head, 5, -17), off(head, 10, -20), off(head, 11, -14), off(head, 15, -13),
            off(head, 12, -7), off(head, 15, -4), off(head, 10, -2), off(head, 8, 3),
            off(head, 4, -2), off(head, 1, 2), off(head, -2, -2), off(head, -4, 3)
        ]
        poly(hair, hair_dark)
        ln(off(head, -7, -12), off(head, -4, -10), hair_hi, 1.1)
        ln(off(head, -1, -17), off(head, 1, -12), hair_hi, 1.1)
        ln(off(head, 5, -15), off(head, 7, -9), hair_hi, 1.1)
        ln(off(head, 9, -12), off(head, 10, -7), hair_hi, 1.0)

    skin = (228, 186, 154)
    skin_light = (246, 212, 182)
    cloth = (74, 76, 90)
    cloth_mid = (92, 94, 108)
    fold = (42, 44, 56)
    inner = (208, 212, 194)
    belt = (162, 142, 186)
    belt_buckle = (186, 190, 166)
    glove = (72, 58, 46)
    boot = (38, 40, 40)
    wrap = (226, 227, 216)
    hair_dark = (34, 54, 50)
    hair_hi = (76, 106, 96)
    scar = (142, 96, 80)

    hip, ch, sh, h = J['hip'], J['chest'], J['sh'], J['head']
    war=rig.get('war_mask',False)
    if war:
        cloth=(65,57,99);cloth_mid=(89,80,132);fold=(37,32,64);inner=(181,181,163);belt=(137,130,180);glove=cloth
        # Gunbai on the back: a decorative silhouette attached to the shoulder.
        a=off(sh,-16,-36);tip=off(hip,-8,33)
        ln(a,tip,(83,74,64),5);ln(a,off(a,0,12),(219,213,182),3)
        poly([off(sh,-18,-12),off(sh,-32,-3),off(hip,-35,5),off(hip,-25,21),off(hip,-10,26),off(hip,-3,15),off(sh,-7,2),off(sh,-9,-9)],(63,65,75))
        poly([off(sh,-18,-8),off(sh,-28,0),off(hip,-31,5),off(hip,-23,17),off(hip,-12,21),off(hip,-7,14),off(sh,-11,0)],(216,218,213),False)


    # Legs - same proportions as the rest of the roster.
    for key in ('b', 'f'):
        k, a, toe = J['k' + key], J['a' + key], J['toe' + key]
        limb(J['hj' + key], k, 5.7, 5.0, (50, 52, 50), (36, 38, 38))
        limb(k, a, 4.3, 3.7, inner, (166, 171, 164))
        ln(off(k, -2, 3), off(a, -1, -2), (248, 249, 234), 1)
        poly([off(a, -4.0, -2.0), off(a, 3.2, -2.0), off(toe, 2.4, -1.0), off(toe, 3.0, 3.0), off(a, -4.0, 3.0)], boot)
        poly([off(toe, -1.0, -1.4), off(toe, 3.0, -1.2), off(toe, 3.0, 1.0), off(toe, -1.0, 1.0)], skin, False)

    # Back arm.
    eb, hb = J['eb'], J['hb']
    limb(off(sh, -4.0, 0), eb, 5.6, 4.8, fold, (30, 32, 42))
    limb(eb, hb, 4.6, 3.6, cloth, fold)
    hand(hb, True)

    kb, kf = J['kb'], J['kf']
    # Long coat split, closer to roster style.
    poly([off(hip, -9, -2), off(hip, -1, 0), off(kb, 2, 5), off(kb, -8, 7)], cloth)
    poly([off(hip, -8, 1), off(kb, -8, 7), off(kb, 0, 5), off(hip, -3, 4)], fold, False)
    poly([off(hip, 1, 0), off(hip, 10, -2), off(kf, 8, 7), off(kf, 0, 6)], inner)
    poly([off(hip, 1.5, 0), off(hip, 9.5, -1.5), off(kf, 7.5, 6.5), off(kf, 1, 3)], cloth)
    ln(off(hip, -1, 2), off(kb, 1, 6), (228, 230, 210), 1)
    ln(off(hip, 1, 2), off(kf, 0, 6), (228, 230, 210), 1)

    if war:
        # Longer split coat following the moving knees, with beige lining.
        ab,af=J['ab'],J['af']
        poly([off(hip,-9,-1),off(hip,0,0),off(kb,0,6),off(ab,2,-3),off(ab,-9,-2),off(kb,-12,3)],inner)
        poly([off(hip,-8,0),off(hip,-1,1),off(kb,-2,6),off(ab,-1,-5),off(ab,-9,-3),off(kb,-12,3)],cloth)
        poly([off(hip,1,0),off(hip,10,-2),off(kf,13,1),off(af,12,-4),off(af,1,-3),off(kf,0,5)],cloth)
        poly([off(hip,7,1),off(kf,9,4),off(af,8,-4),off(af,3,-4)],fold,False)
        ln(off(hip,1,2),off(af,1,-3),inner,1)
    # Torso and collar.
    poly([off(ch, -9, -2), off(ch, 7, -2), off(sh, 10, 4), off(hip, 8, -3), off(hip, -8, -3), off(sh, -10, 5)], cloth)
    poly([off(ch, -8.5, -1.0), off(ch, -2, 0.5), off(hip, -2.5, -2.5), off(hip, -8, -3), off(sh, -10, 5)], fold, False)
    poly([off(ch, 1.5, -0.5), off(sh, 8, 4), off(hip, 5.6, -4.2), off(sh, 3.4, 13)], cloth_mid, False)
    poly([off(hip, -9.2, -5.0), off(hip, 9.2, -5.0), off(hip, 10.0, 5.0), off(hip, -9.2, 5.0)], inner)
    poly([off(hip, -9.2, -2.0), off(hip, 9.2, -2.0), off(hip, 9.2, 2.0), off(hip, -9.2, 2.0)], belt)
    poly([off(hip, 3.0, -2.0), off(hip, 7.0, -2.0), off(hip, 7.0, 2.0), off(hip, 3.0, 2.0)], belt_buckle)
    ln(off(hip, 5.0, -1.0), off(hip, 5.0, 1.0), fold, 1)

    # High collar.
    poly([off(ch, -10, 0), off(h, -8, 5), off(ch, -4, -3), off(ch, 7, -4), off(h, 6, 6), off(ch, 10, 2), off(ch, 6, 5), off(ch, -8, 5)], (66, 68, 80))
    ln(off(h, -7, 5), off(ch, -6, -1), (156, 158, 164), 1)
    ln(off(ch, 1, 3), off(ch, 9, 2), (38, 40, 46), 1)

    # Front arm with torn sleeve.
    ef, hf = J['ef'], J['hf']
    if war:
        limb(off(sh,3,0),ef,5.5,5,cloth,fold);limb(ef,hf,5,6.5,cloth,fold);hand(hf,True)
        # Oval white mask, concentric grooves and colored eye openings.
        for i in range(2):
            y=5+i*4
            poly([off(h,-7,y-4),off(h,-16,y-4-i*3),off(h,-28,y-8+i*8),off(h,-35,y-9+i*8),off(h,-25,y-3+i*8),off(h,-7,y)],(24,24,34))
        poly([off(h,-7,-8),off(h,-3,-12),off(h,4,-12),off(h,9,-7),off(h,10,0),off(h,7,7),off(h,3,10),off(h,-4,9),off(h,-8,3)],(230,232,232))
        for rr in (7,4):
            pts=[off(h,2+rr*math.cos(j*math.tau/32)*.85,rr*math.sin(j*math.tau/32)) for j in range(33)]
            pygame.draw.lines(s,(125,128,139),False,[T(z) for z in pts],max(1,round(scale)))
        for xx,yy,col in [(1,-6,(46,46,62)),(6,0,(151,47,55)),(-1,3,(104,86,160))]:
            pygame.draw.circle(s,(30,32,42),T(off(h,xx,yy)),max(1,round(2*scale)));pygame.draw.circle(s,col,T(off(h,xx,yy)),max(1,round(scale)))
        return s

    limb(off(sh, 3.0, 1.0), ef, 4.6, 3.7, skin, (176, 132, 110))
    limb(ef, hf, 3.6, 3.0, skin, (176, 132, 110))
    poly([off(sh, -2.0, -2.0), off(sh, 6.5, -2.0), off(sh, 8.0, 1.0), off(sh, 2.0, 4.0), off(sh, -2.0, 3.0)], cloth)
    poly([off(sh, -1.0, -1.0), off(sh, 8.0, 1.0), off(sh, 6.0, 6.0), off(sh, 4.0, 4.0), off(sh, 1.0, 8.0), off(sh, -2.0, 4.0)], (202, 206, 183))
    # bandage patch on forearm
    ln(off(ef, -2, 2), off(hf, -1, -4), (238, 239, 225), 4)
    hand(hf, True)

    # Face and hair.
    poly([off(h, -6.8, -7.0), off(h, 3.2, -8.6), off(h, 7.4, -5.0), off(h, 7.8, 0.8), off(h, 7.0, 4.6), off(h, 4.6, 7.0), off(h, 1.8, 9.0), off(h, -3.8, 8.0), off(h, -6.8, 4.0)], skin)
    poly([off(h, -1.0, -6.0), off(h, 4.4, -5.2), off(h, 6.0, -1.2), off(h, 6.0, 3.8), off(h, 2.8, 6.8), off(h, 0.0, 4.0)], skin_light, False)
    spiky_hair(h)

    # Eyes
    ln(off(h, 0.8, -0.4), off(h, 3.6, -0.2), (174, 40, 48), 1.0)
    ln(off(h, 5.3, 0.7), off(h, 7.5, 0.7), (164, 147, 215), 1.0)
    ln(off(h, 5.1, -0.1), off(h, 7.5, -0.3), OUT, 0.8)
    # Scars on left side of face.
    for i in range(3):
        ln(off(h, -3 + i * 1.0, -1 + i * 2.0), off(h, 0 + i * 1.0, 2 + i * 2.0), scar, 1.0)
    ln(off(h, 3.2, 1.0), off(h, 4.6, 4.0), (128, 86, 74), 0.8)
    ln(off(h, 3.0, 5.0), off(h, 5.0, 5.0), (102, 72, 66), 0.9)
    return s

def _spiral(s,x,y,r,t,color=(228,233,250)):
    r=max(4,r);pygame.draw.circle(s,(13,12,23),(int(x),int(y)),int(r*.58))
    for j in range(5):
        pts=[]
        for i in range(31):
            u=i/30;a=j*math.tau/5+t*.22+u*4.1;rr=r*(1-u*.83)
            pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr*.84))
        pygame.draw.lines(s,(28,25,40),False,pts,6);pygame.draw.lines(s,color,False,pts,2)
    pygame.draw.circle(s,(135,104,235),(int(x),int(y)),max(2,int(r*.13)),2)

def _wood(s,x,y,r,t):
    for j in range(9):
        a=math.pi+(j+.5)*math.pi/9; reach=r*(.72+.28*math.sin(j*4.1)**2);u=min(1,.2+t/12)
        tip=(x+math.cos(a)*reach*u,y+math.sin(a)*reach*u); mid=(x+math.cos(a+.35)*reach*.52*u,y+math.sin(a+.35)*reach*.52*u)
        pygame.draw.polygon(s,(47,35,24),[(x-13,y),(mid[0]-9,mid[1]),tip,(mid[0]+6,mid[1]+5),(x+13,y)])
        pygame.draw.polygon(s,(132,108,63),[(x-6,y),(mid[0]-3,mid[1]),tip,(mid[0]+3,mid[1]+4),(x+5,y)])
        pygame.draw.line(s,(196,163,90),(x,y-3),mid,2)

def _fire(s,x,y,r,t):
    for j in range(18):
        a=j*2.399+t*.13;rr=r*(.25+(j%6)*.11);px=x+math.cos(a)*rr;py=y+math.sin(a)*rr*.8
        rad=max(3,int(r*(.21+.08*math.sin(j+t*.3))));pygame.draw.circle(s,(168,35,15),(int(px),int(py)),rad+3);pygame.draw.circle(s,(255,104,20),(int(px),int(py)),rad);pygame.draw.circle(s,(255,211,66),(int(px-2),int(py-3)),max(2,rad//2))
    pygame.draw.circle(s,(255,246,181),(int(x),int(y)),max(3,int(r*.19)))
    for j in range(12):
        a=j*2.399;rr=(t*5+j*17)%max(8,int(r*1.6));px=x+math.cos(a)*rr;py=y+math.sin(a)*rr
        pygame.draw.line(s,(255,170,47),(px,py),(px+math.cos(a)*9,py+math.sin(a)*9),2)

def _bolt(s,x,y,t,w=90):
    rng=random.Random(int(t)*17+8)
    for j in range(5):
        pts=[(x+(j-2)*w/7,-8)]
        for i in range(1,9):pts.append((x+(j-2)*w/8+rng.randint(-20,20),i*y/8))
        pygame.draw.lines(s,(47,71,201),False,pts,10);pygame.draw.lines(s,(72,186,255),False,pts,5);pygame.draw.lines(s,(244,254,255),False,pts,2)
    pygame.draw.circle(s,(101,190,255),(int(x),int(y)),int(w*.32),3)

def projectile(s,p,cam,t):
    if not p.data.name.startswith('obito:'):return False
    style=p.data.name.split(':',2)[1];x=p.x-cam;y=p.y;a=p.age;w,h=p.data.size;r=min(w,h)*.48
    if style in ('wood','woodfire','airfire'):
        _wood(s,x,y+42,max(54,r),a)
        if style!='wood' and a>p.data.lifetime*.30:_fire(s,x,y,r*(.65+.27*math.sin(a*.08)**2),a)
        return True
    if style in ('vortex','kamui','rush'):
        _spiral(s,x,y,r,a)
        for i in range(7):
            yy=y+(i-3)*9;xx=x-p.facing*(20+(i*23+a*8)%120);pygame.draw.line(s,(236,239,247),(xx,yy),(xx+p.facing*(30+i*5),yy-2),1)
        return True
    if style=='fire':_fire(s,x,y,r,a);return True
    if style=='lightning':_bolt(s,x,y+38,a,w);return True
    if style=='statue':
        from renders.gedo_render import foreground
        foreground(s,p,cam)
        return True
    return False

def backdrop(s,fighters):
    for f in fighters:
        if f.data.id not in ('obito','tobi','tobi_guerra') or f.state!='attack' or not f.move:continue
        if f.move.slot not in ('sk_ult','sp_ult','il_ult','air_sk_ult','air_sp_ult','air_il_ult'):continue
        w,h=s.get_size();layer=pygame.Surface((w,h),pygame.SRCALPHA);layer.fill((5,5,17,178));s.blit(layer,(0,0))
        if f.move_f < f.move.startup:
            x=w//2;y=h//2;r=round(15+f.move_f*1.3);pygame.draw.circle(s,(48,33,125),(x,y),r,3);pygame.draw.line(s,(134,105,255),(x-r*3,y),(x+r*3,y),2);pygame.draw.circle(s,(240,235,255),(x,y),5)

def fighter_layer(s,f,frame,cam,gy):
    if f.data.id not in ('obito','tobi','tobi_guerra'):return False
    x=int(f.x-cam);y=int(GROUND_Y-f.alt);m=f.move;t=f.move_f if m else 0
    phase=getattr(f,'mui_dodge_invuln',0)>0
    if m and f.state=='attack' and m.slot in ('sk','f_sk','air_sk') and t<m.startup:phase=True
    if phase:
        fr=frame.copy();fr.set_alpha(105);s.blit(fr,(x-fr.get_width()//2,y-gy));_spiral(s,x,y-42,39,f.t,(189,190,216));return True
    s.blit(frame,(x-frame.get_width()//2,y-gy))
    if m and f.state=='attack' and m.slot=='cr_sk' and m.startup<=t<m.startup+m.active:
        pygame.draw.ellipse(s,(90,172,237),(x-42,y-10,84,17),2)
        for j in range(8):
            px=x+(j*19+t*3)%57-28;py=y-(t*5+j*23)%82;pygame.draw.circle(s,(151,208,255),(px,py),2)
    return True

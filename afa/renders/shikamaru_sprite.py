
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
    vest_dark = (72,88,56)
    vest_hi = (154,174,123)
    shirt = rig.get('shirt', (41, 47, 84))
    shirt_hi = (76,81,62)
    pants = rig.get('pants', (33, 40, 77))
    pants_hi = (52, 60, 103)
    glove = (54,59,46)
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
        limb(J['hj' + key], k, 5.6, 5.0, pants, (36,40,32))
        mid=(k[0]*.55+a[0]*.45,k[1]*.55+a[1]*.45)
        limb(k,mid,4.8,4.1,pants,(36,40,32));limb(mid,a,3.5,3.0,(168,163,145),(111,113,99))
        for i in range(4):
            q=(mid[0]+(a[0]-mid[0])*i/4,mid[1]+(a[1]-mid[1])*i/4)
            ln(off(q,-2,-1),off(q,2,2),(69,72,60),1);ln(off(q,2,-1),off(q,-2,2),(69,72,60),1)
        poly([off(a, -4.0, -2.0), off(a, 3.2, -2.0), off(toe, 2.4, -1.0), off(toe, 3.0, 3.0), off(a, -4.0, 3.0)], boot)
        poly([off(toe, -1.0, -1.4), off(toe, 3.0, -1.2), off(toe, 3.0, 1.0), off(toe, -1.0, 1.0)], skin, False)
        if key == 'f':
            for u in (.44, .60):
                a0 = J['hj' + key]
                q = (a0[0] + (k[0] - a0[0]) * u, a0[1] + (k[1] - a0[1]) * u)
                ln(off(q, -4, 0), off(q, 4, 0), wrap, 2)

    # Back arm
    eb, hb = J['eb'], J['hb']
    limb(off(sh, -4.0, 0), eb, 5.2, 4.5, shirt, (31,34,27))
    limb(eb, hb, 4.3, 3.4, glove, (30,34,27))
    hand(hb, False)

    kb, kf = J['kb'], J['kf']

    # Torso base
    poly([off(ch, -9, -2), off(ch, 7, -2), off(sh, 10, 4), off(hip, 8, -3), off(hip, -8, -3), off(sh, -10, 5)], shirt)
    poly([off(ch, -8.5, -1.0), off(ch, -2, 0.5), off(hip, -2.5, -2.5), off(hip, -8, -3), off(sh, -10, 5)], (34,39,30), False)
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
    poly([off(ch,-9,-2),off(h,-6,6),off(h,-1,6),off(ch,-2,2)],vest)
    poly([off(ch,2,2),off(h,3,6),off(h,7,6),off(ch,9,-2)],vest)
    # pockets
    for ox in (-5.2, 2.2):
        poly([off(ch, ox, -1.7), off(ch, ox + 4.4, -1.7), off(ch, ox + 4.4, 5.0), off(ch, ox, 5.0)], vest_dark)
        poly([off(ch, ox, 0.3), off(ch, ox + 4.4, 0.3), off(ch, ox + 4.4, 5.0), off(ch, ox, 5.0)], vest, False)
        ln(off(ch, ox + 0.7, -0.1), off(ch, ox + 3.5, -0.1), (176, 184, 166), 1)
        ln(off(ch, ox + 0.8, 2.0), off(ch, ox + 3.4, 2.0), (176, 184, 166), 1)
        ln(off(ch, ox + 0.8, 4.0), off(ch, ox + 3.4, 4.0), (176, 184, 166), 1)

    # Front arm
    ef, hf = J['ef'], J['hf']
    limb(off(sh, 3.0, 1.0), ef, 5.0, 4.1, shirt, (31,34,27))
    limb(ef, hf, 3.9, 3.1, glove, (30,34,27))
    for elbow, wrist in ((eb,hb),(ef,hf)):
        for i in range(3):
            f=.63+i*.12;q=(elbow[0]+(wrist[0]-elbow[0])*f,elbow[1]+(wrist[1]-elbow[1])*f)
            ln(off(q,-2,-1),off(q,2,1),(147,148,125),1);ln(off(q,2,-1),off(q,-2,1),(147,148,125),1)
    hand(hf, False)

    # Shikamaru's slick hair and high spiked ponytail, drawn behind the face.
    def H(pts,c,e=True):poly([off(h,x,y) for x,y in pts],c,e)
    hd=(29,32,25); hm=(45,49,35); hh=(72,78,54)
    sway=max(-3,min(5,pose.get('lean',0)*.13))
    H([(-7,-8),(-13,-11),(-23-sway,-8),(-18-sway,-14),(-28-sway,-16),(-19-sway,-18),(-24-sway,-25),(-15-sway,-21),(-16-sway,-31),(-10-sway,-23),(-7-sway,-28),(-6,-18),(-3,-12)],hd)
    H([(-10,-13),(-21-sway,-16),(-12-sway,-18),(-15-sway,-25),(-8,-19),(-7,-13)],hm,False)
    ln(off(h,-11,-12),off(h,-8,-17),(176,172,139),2)
    H([(-7,-8),(-5,-12),(2,-13),(7,-10),(9,-5),(8,0),(9,2),(7,3),(6,6),(3,9),(-3,8),(-7,4),(-8,-2)],skin)
    H([(-7,-2),(-4,0),(-3,5),(1,8),(-3,8),(-7,4)],(182,136,110),False)
    H([(1,-6),(6,-5),(7,-1),(6,3),(3,7),(1,5)],skin_light,False)
    H([(-8,4),(-10,-3),(-10,-8),(-7,-12),(-2,-14),(4,-13),(8,-10),(9,-6),(6,-8),(5,-6),(3,-8),(1,-6),(-1,-7),(-3,-4),(-5,0),(-6,5)],hd)
    H([(-9,-7),(-6,-11),(-1,-12),(4,-11),(6,-9),(1,-10),(-4,-9),(-7,-4)],hm,False)
    ln(off(h,-7,-9),off(h,1,-11),hh,1)
    # One narrow lateral eye, same solid dark iris palette as Hashirama.
    ln(off(h,2.8,-1.5),off(h,6.7,-.7),OUT,1)
    ln(off(h,3.2,.4),off(h,6.4,.4),rig.get('eye',(55,39,28)),1.6)
    ln(off(h,4,5.3),off(h,6.4,5.1),(115,79,62),1)
    # Ear and small stud.
    H([(-7,0),(-5,-1),(-4,1),(-5,4),(-7,3)],skin)
    ln(off(h,-6,1),off(h,-5,2),(166,119,93),1)
    pygame.draw.circle(s,(182,185,168),T(off(h,-6,3)),max(1,round(scale)))
    return s

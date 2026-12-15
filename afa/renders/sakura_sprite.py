
"""Sakura War: adapted from Kakashi’s flak vest renderer."""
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
    hair_hi = (255, 185, 191)

    hip, ch, sh, h = J['hip'], J['chest'], J['sh'], J['head']

    # Legs in the same style family as Sanji/Madara/Obito.
    for key in ('b', 'f'):
        k, a, toe = J['k' + key], J['a' + key], J['toe' + key]
        limb(J['hj' + key], k, 5.6, 5.0, pants, (20, 26, 52))
        mid = (k[0]+(a[0]-k[0])*.56, k[1]+(a[1]-k[1])*.56)
        limb(k, mid, 4.7, 4.0, pants, (20, 26, 52))
        limb(mid, a, 3.6, 3.3, wrap, (176, 178, 172))
        for u in (.2,.4,.6,.8):
            q=(mid[0]+(a[0]-mid[0])*u,mid[1]+(a[1]-mid[1])*u)
            vx,vy=a[0]-mid[0],a[1]-mid[1]; L=max(.1,math.hypot(vx,vy)); nx,ny=-vy/L*3.2,vx/L*3.2
            ln(off(q,nx,ny),off(q,-nx,-ny),(155,155,156),.7)
        poly([off(a, -4.0, -2.0), off(a, 3.2, -2.0), off(toe, 2.4, -1.0), off(toe, 3.0, 3.0), off(a, -4.0, 3.0)], boot)
        poly([off(toe, -1.0, -1.4), off(toe, 3.0, -1.2), off(toe, 3.0, 1.0), off(toe, -1.0, 1.0)], skin, False)
        if key == 'f':
            for u in (.44, .60):
                a0 = J['hj' + key]
                q = (a0[0] + (k[0] - a0[0]) * u, a0[1] + (k[1] - a0[1]) * u)
                ln(off(q, -4, 0), off(q, 4, 0), wrap, 2)

            # Side pouch follows the thigh instead of floating on the canvas.
            a0=J['hj'+key]; q=(a0[0]+(k[0]-a0[0])*.48,a0[1]+(k[1]-a0[1])*.48)
            poly([off(q,-6,-5),off(q,-3,-5),off(q,-2,5),off(q,-5,5)],(40,47,67))
            ln(off(q,-5,-4),off(q,-4,3),(75,84,102),.8)

    # Back arm
    eb, hb = J['eb'], J['hb']
    limb(off(sh, -4.0, 0), eb, 5.2, 4.5, shirt, (24, 30, 58))
    limb(eb, hb, 4.0, 3.2, shirt, (24, 30, 58))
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

    poly([off(hip,-9,-7),off(hip,9,-7),off(hip,9,-2),off(hip,-9,-2)],vest)
    ln(off(hip,-7,-5),off(hip,7,-5),vest_hi,.8)
    ln(off(hip,0,-7),off(hip,0,-2),(218,224,214),.8)
    for x in (-7,5):
        ln(off(sh,x,1),off(sh,x+1.5,2),vest_hi,1)
    # Front arm
    ef, hf = J['ef'], J['hf']
    limb(off(sh, 3.0, 1.0), ef, 5.0, 4.1, shirt, (24, 30, 58))
    limb(ef, hf, 3.9, 3.0, shirt, (24, 30, 58))
    hand(hf, False)

    # Rounded, layered pink bob; one visible eye, lateral silhouette.
    hd=(151,65,91); hm=(225,115,140); hh=(255,179,187); light=(255,206,211)
    def H(points,c,edge=True): poly([off(h,x,y) for x,y in points],c,edge)
    # Fuller rounded back, continuous with the crown; no change to face or bangs.
    H([(-20,-1),(-22,-5),(-21,-10),(-18,-14),(-13,-17),(-7,-18),(-5,-17),(1,-17),(7,-15),(11,-11),(13,-5),(13,3),(14,9),(9,8),(7,11),(1,8),(-5,11),(-10,9),(-15,10),(-19,7),(-20,3)],hm)
    H([(-21,-7),(-18,-12),(-15,-14),(-17,-8),(-16,-2),(-17,3),(-14,8),(-15,10),(-19,7),(-20,3),(-20,-1)],hd,False)
    H([(-19,-10),(-16,-14),(-11,-16),(-7,-16),(-12,-13),(-15,-9),(-16,-5),(-18,-3),(-19,-6)],hh,False)
    H([(-16,-1),(-13,-6),(-11,-9),(-12,-3),(-11,4),(-9,8),(-13,9),(-15,5)],hd,False)
    H([(-15,-12),(-11,-15),(-7,-15),(-10,-12),(-12,-9),(-14,-7)],light,False)
    H([(-5,-7),(3,-10),(8,-6),(8,-2),(9,1),(7,2),(7,5),(4,8),(0,9),(-5,6),(-7,1)],skin)
    H([(-5,0),(-2,1),(0,7),(3,8),(0,9),(-5,6),(-7,1)],(201,147,129),False)
    H([(1,-5),(6,-5),(7,-1),(7,4),(4,7),(2,4)],skin_light,False)
    # Red band and metal plate remain visible on top of the hair.
    H([(-12,-12),(-8,-15),(-2,-16),(4,-15),(7,-12),(5,-11),(0,-13),(-6,-13),(-10,-10)],(136,38,64))
    H([(-5,-15),(0,-16),(5,-14),(5,-12),(0,-13),(-5,-13)],band)
    ln(off(h,-3,-14.8),off(h,2,-14.2),(244,245,247),.7)
    ln(off(h,0,-14.6),off(h,1.8,-13.7),band_dark,.7)
    # Long side locks hug the cheek and end around the collar.
    H([(-10,-11),(-5,-13),(0,-11),(1,-8),(-2,-5),(-3,0),(-4,6),(-5,9),(-8,7),(-8,1),(-9,-5)],hm)
    H([(-9,-10),(-5,-12),(-2,-10),(-5,-6),(-6,3),(-7,5),(-7,-4)],hh,False)
    H([(-5,-11),(-3,-10),(-5,-7),(-6,-4),(-6,-7)],light,False)
    H([(2,-12),(6,-12),(10,-9),(12,-4),(12,3),(13,8),(9,7),(8,1),(7,-5),(5,-8)],hm)
    H([(4,-11),(7,-10),(10,-6),(11,0),(9,-1),(8,-6)],hh,False)
    H([(2.0,-.8),(5.3,-1.0),(6.0,.1),(5.4,2.3),(3.4,2.7),(2.1,1.4)],(245,245,236),False)
    H([(3.5,-.5),(5.4,-.7),(5.4,1.6),(4.5,2.1),(3.5,1.3)],(64,149,111),False)
    ln(off(h,2,-1.5),off(h,5.8,-1.8),(39,29,38),1)
    ln(off(h,4.5,-.6),off(h,4.5,.6),(29,62,49),.7)
    ln(off(h,4,5.1),off(h,6.1,4.8),(118,70,70),.7)
    if pose.get('sakura_mark'):
        H([(2,-5),(3,-6),(4,-5),(3,-4)],(103,56,128),False)
    return s

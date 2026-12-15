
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

    skin=rig.get('skin',(242,198,164)); shade=(190,137,111); light=(255,223,187)
    green=(91,139,111); dark=(39,76,60); hi=(136,177,144); edge=(28,47,40)
    pants=(42,57,80); pants_dark=(23,33,54); pants_hi=(72,89,112); glove=skin
    hair=(226,199,143); hd=(150,119,78); hh=(253,232,186)
    hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head']
    sway=math.sin(math.radians(pose.get('lean',0)))*9
    # flowing green haori behind the legs; folds follow torso angle and the stance.
    poly([off(sh,-10,-2),off(ch,8,0),off(hip,10,2),off(hip,13-sway,25),off(hip,2-sway,31),off(hip,-13-sway,28),off(hip,-21-sway,21),off(ch,-12,0)],dark)
    poly([off(sh,-9,1),off(ch,-5,4),off(hip,-7,5),off(hip,-10-sway,19),off(hip,-20-sway,21),off(hip,-13,4)],green,False)
    for key in ('b','f'):
        k,a,toe=J['k'+key],J['a'+key],J['toe'+key]
        limb(J['hj'+key],k,6.0,5.0,pants,pants_dark)
        mid=(k[0]+(a[0]-k[0])*.56,k[1]+(a[1]-k[1])*.56)
        limb(k,mid,4.9,4.0,pants,pants_dark); limb(mid,a,3.7,2.8,skin,shade)
        ln(off(k,1,0),off(mid,1,0),pants_hi,1)
        poly([off(a,-3,-2),off(a,3,-2),off(toe,3,-1),off(toe,4,3),off(a,-4,3)],(35,31,42))
        poly([off(toe,-1,-1),off(toe,3,-1),off(toe,3,1),off(toe,-1,1)],skin,False)
        ln(off(a,-3,-4),off(a,2,-4),(40,34,43),2)
    # Back sleeve and bare forearm.
    eb,hb=J['eb'],J['hb'];ef,hf=J['ef'],J['hf']
    limb(off(sh,-4,0),eb,6.5,5.7,green,dark);limb(eb,hb,3.5,2.8,skin,shade);hand(hb,False)
    # Grey wrap tunic, blue sash, and front skirt panels; modest neckline.
    poly([off(ch,-7,-3),off(ch,6,-3),off(hip,8,-3),off(hip,12,10),off(hip,1,12),off(hip,-1,8),off(hip,-10,11),off(hip,-9,-2)],(187,190,188))
    poly([off(ch,-6,-3),off(ch,0,0),off(hip,3,-5),off(hip,-1,8),off(hip,-10,11),off(hip,-8,-2)],(139,148,150),False)
    poly([off(ch,-4,-3),off(ch,5,-3),off(ch,1,5)],skin,False)
    ln(off(ch,-4,-3),off(hip,2,-5),(52,54,59),1);ln(off(ch,5,-3),off(hip,-3,-5),(83,89,93),1)
    ln(off(hip,0,1),off(hip,-3,10),(93,98,102),1);ln(off(hip,4,1),off(hip,7,10),(112,117,119),1)
    poly([off(hip,-9,-7),off(hip,9,-7),off(hip,9,-2),off(hip,-9,-2)],(43,59,85));ln(off(hip,-7,-5),off(hip,7,-5),(77,96,126),1)
    # Open coat lapels and broad sleeves.
    poly([off(sh,-10,-3),off(ch,-8,-3),off(hip,-8,-2),off(hip,-13-sway,24),off(hip,-18-sway,23),off(ch,-13,4)],green)
    poly([off(sh,-7,-3),off(ch,-4,0),off(hip,-5,-3),off(hip,-10-sway,24),off(hip,-13-sway,24),off(ch,-8,0)],edge,False)
    poly([off(sh,6,-3),off(ch,10,0),off(hip,12,0),off(hip,15-sway,21),off(hip,9-sway,25),off(hip,7,-2)],green)
    ln(off(sh,7,-2),off(hip,9,-2),dark,2)
    limb(off(sh,3,0),ef,6.3,5.8,green,dark);ln(off(sh,6,-1),off(ef,2,-2),hi,1)
    limb(ef,hf,3.7,3.0,skin,shade);hand(hf,False)
    # Two low blonde tails behind the head, animated with the lean.
    def H(pts,col,e=True):poly([off(h,x,y) for x,y in pts],col,e)
    H([(-8,0),(-12,5),(-17-sway,10),(-24-sway,16),(-23-sway,9),(-18-sway,3),(-12,-2)],hd)
    H([(-7,1),(-12,6),(-18-sway,9),(-27-sway,12),(-24-sway,5),(-16-sway,0),(-10,-4)],hair)
    H([(-12,3),(-18-sway,5),(-24-sway,10),(-20-sway,4),(-14,0)],hh,False)
    H([(-9,-6),(-7,-12),(-1,-15),(5,-14),(10,-10),(11,-3),(10,5),(6,9),(-4,9),(-10,4)],hair)
    H([(-9,-7),(-6,-11),(-6,-1),(-4,7),(-9,5),(-10,1)],hd,False)
    # Profile face; the near eye and forehead diamond are kept legible at 1x.
    H([(-4,-6),(3,-9),(8,-5),(8,-1),(9,1),(7,2),(7,5),(4,8),(0,8),(-5,4),(-6,0)],skin)
    H([(-4,0),(-2,4),(0,8),(-5,4),(-6,0)],shade,False)
    H([(2,-5),(6,-4),(7,2),(4,6),(3,4)],light,False)
    H([(1,-2),(5,-2),(7,-1),(5,1),(2,1)],(251,246,230),False)
    H([(4,-2),(6,-1),(5,1),(4,1)],(117,84,46),False)
    ln(off(h,1,-3),off(h,6,-3.5),(54,43,35),1);ln(off(h,4,4.6),off(h,6,4.4),(143,89,79),1)
    H([(2,-7),(3.2,-8.4),(4.4,-7),(3.2,-5.7)],(111,73,139),False)
    # Center part and long face-framing blonde locks, in front of the coat.
    H([(-7,-12),(-1,-14),(3,-11),(0,-8),(-2,-3),(-3,3),(-5,9),(-8,6),(-9,0)],hair)
    H([(-6,-11),(-2,-13),(0,-11),(-4,-6),(-6,2),(-7,4),(-7,-4)],hh,False)
    H([(2,-13),(6,-13),(10,-9),(11,-2),(10,4),(8,8),(7,2),(7,-4),(5,-8)],hair)
    H([(4,-12),(7,-11),(9,-6),(9,0),(8,-3),(7,-8)],hh,False)
    if pose.get('tsunade_mark'):
        for pts in [[(3,-6),(2,-4),(0,-3),(0,1),(-2,3)],[(3,-6),(6,-4),(7,-2)],[(1,3),(3,6)]]:
            for a,bp in zip(pts,pts[1:]):ln(off(h,*a),off(h,*bp),(72,49,91),1)
    return s

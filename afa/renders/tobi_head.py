"""Masked Tobi head renderer used by the Akatsuki robe sprite pack."""
import math
import pygame


def draw_head(surf, c, T, scale, rig, pose):
    ink=(18,18,24)
    hair=rig.get('hair',(34,37,43))
    hair_deep=(22,24,29)
    mask=(223,116,46)
    mask_shade=(184,89,33)
    mask_light=(243,152,76)
    def at(p):
        return tuple(round(v) for v in T((c[0]+p[0], c[1]+p[1])))
    def shape(pts,col,edge=False):
        p=[at(v) for v in pts]
        pygame.draw.polygon(surf,col,p)
        if edge:
            pygame.draw.lines(surf,ink,True,p,max(1,round(scale)))
    def stroke(pts,col,w=1):
        pygame.draw.lines(surf,col,False,[at(v) for v in pts],max(1,round(w*scale)))
    def circle(pos,r,col,edge=False,ew=1):
        pygame.draw.circle(surf,col,at(pos),max(1,round(r*scale)))
        if edge:
            pygame.draw.circle(surf,ink,at(pos),max(1,round(r*scale)),max(1,round(ew*scale)))

    # Small messy spikes peeking from behind the mask.
    hair_back=[(-10,6),(-12,1),(-12,-4),(-15,-8),(-10,-9),(-12,-13),(-6,-12),(-5,-17),(0,-14),(4,-18),(7,-13),(11,-15),(10,-10),(14,-8),(12,-4),(12,1),(8,4),(2,6),(-4,7)]
    shape(hair_back,hair,True)
    shape([(-11,-2),(-10,-7),(-6,-11),(-2,-13),(-5,-8),(-7,-3),(-8,2),(-10,5)],hair_deep)
    # Main mask silhouette.
    face=[(-6,-8),(2,-10),(7,-7),(8,-3),(8,0),(9,2),(8,5),(5,8),(1,9),(-4,7),(-7,2),(-7,-3)]
    shape(face,mask,True)
    shape([(-5,-2),(-2,-1),(-1,3),(2,7),(0,8),(-4,6),(-6,2)],mask_shade)
    shape([(1,-5),(6,-5),(7,-2),(6,3),(4,6),(2,6)],mask_light)

    # Spiral mask rings converging to the eye.
    center=(3.0,-0.6)
    max_r=9.6
    turns=4.3
    pts=[]
    steps=72
    for i in range(steps+1):
        t=i/steps
        ang=turns*math.tau*t + 0.55
        r=max_r*(1.0-t)
        pts.append((center[0] + math.cos(ang)*r, center[1] + math.sin(ang)*r*0.93))
    stroke(pts,ink,1.15)
    # a second thinner groove for extra relief
    pts2=[]
    for i in range(steps+1):
        t=i/steps
        ang=turns*math.tau*t + 0.95
        r=max_r*(1.0-t)-1.1
        if r<=0: break
        pts2.append((center[0] + math.cos(ang)*r, center[1] + math.sin(ang)*r*0.91))
    if len(pts2)>1:
        stroke(pts2,(120,58,22),0.8)

    # Eye hole.
    eye_hole=[(0.8,-2.3),(4.9,-2.8),(5.8,-0.8),(4.8,0.8),(1.3,0.6)]
    shape(eye_hole,(0,0,0))
    # Small bottom edge shadows to add volume.
    stroke([(-4.5,6.5),(-1.5,7.7),(2.3,7.4),(5.2,6.3)],(143,70,26),0.85)
    stroke([(6.7,-4.8),(7.3,-1.4),(7.1,2.0)],(153,74,28),0.75)

"""Itachi's lateral head, anchored to the animated skeleton (all poses)."""
import pygame


def draw_head(surf, c, T, scale, rig, pose):
    ink=(19,19,27); hair=(32,33,42); deep=(22,23,31); sheen=(63,65,76)
    skin=rig['skin']; shadow=(195,145,116); light=(250,211,178)
    def at(p): return tuple(round(v) for v in T((c[0]+p[0],c[1]+p[1])))
    def shape(pts,col,edge=False):
        p=[at(v) for v in pts]
        pygame.draw.polygon(surf,col,p)
        if edge: pygame.draw.lines(surf,ink,True,p,max(1,round(scale)))
    def stroke(pts,col,w=1):
        pygame.draw.lines(surf,col,False,[at(v) for v in pts],max(1,round(w*scale)))
    # Low tied ponytail, behind the skull, swept back toward the nape.
    shape([(-9,0),(-12,3),(-13,7),(-16,11),(-19,14),(-16,14),(-12,12),(-9,8),(-7,3)],deep,True)
    shape([(-11,5),(-13,9),(-17,13),(-13,11),(-10,8)],sheen)
    shape([(-12,3),(-9,4),(-10,6),(-13,5)],(66,42,47))
    # Smooth, layered crown: more volume at the back, no oversized spikes.
    shape([(-10,7),(-13,3),(-14,-4),(-12,-10),(-8,-14),(-3,-16),(2,-16),(7,-13),(10,-9),(11,-4),(10,4),(8,9),(4,9),(-3,8),(-8,10)],hair,True)
    shape([(-13,-4),(-10,-11),(-5,-14),(0,-15),(-3,-10),(-7,-5),(-9,3),(-10,8),(-12,3)],deep)
    shape([(-11,-7),(-8,-12),(-3,-14),(0,-14),(-5,-11),(-8,-7),(-10,-2)],sheen)
    shape([(2,-14),(6,-12),(9,-8),(9,-4),(7,-7),(5,-11)],(49,51,62))
    # Slim profile, visible jaw and cheek shading. Only one eye is exposed.
    shape([(-5,-8),(3,-10),(7,-7),(8,-3),(8,0),(9,2),(8,3),(7,6),(4,9),(0,9),(-4,6),(-6,2)],skin,True)
    shape([(-5,-2),(-2,-1),(-1,4),(2,8),(0,9),(-4,6),(-6,2)],shadow)
    shape([(1,-5),(6,-5),(7,-2),(6,4),(4,7),(2,6)],light)
    # Dark forehead protector, plate and crossed-out Leaf emblem.
    shape([(-8,-8),(-3,-9),(4,-9),(8,-7),(8,-3),(3,-4),(-3,-4),(-8,-3)],(35,41,56),True)
    shape([(-2,-8),(4,-8),(7,-7),(7,-4),(0,-4),(-2,-5)],(162,171,184),True)
    stroke([(-1,-7),(5,-7)],(222,229,234),.7)
    stroke([(2,-6),(3,-7),(4,-6),(3,-5),(2,-6),(1,-5)],(63,68,78),.65)
    stroke([(0,-6),(6,-6)],(82,87,98),.65)
    # Parted bangs are connected to the crown, then taper past the jaw.
    shape([(-1,-15),(-6,-12),(-8,-7),(-9,-2),(-8,5),(-6,11),(-4,14),(-5,6),(-4,-1),(-2,-7),(2,-12)],hair,True)
    shape([(-4,-13),(-7,-8),(-7,-2),(-6,4),(-5,8),(-5,-1),(-3,-7),(-1,-12)],(55,57,69))
    shape([(2,-15),(7,-13),(10,-8),(10,-2),(10,5),(8,10),(7,12),(7,5),(7,-1),(6,-6),(3,-11)],deep,True)
    shape([(4,-13),(7,-10),(9,-5),(9,2),(8,6),(8,-2),(7,-6)],sheen)
    # Narrow red Sharingan, eyebrow and the characteristic cheek crease.
    shape([(0,-.5),(3,-1.5),(6,-1.5),(7,-.5),(6,1),(2,1.4)],ink)
    shape([(2,0),(6,-.5),(6,.8),(3,1)],rig.get('eye',(215,24,42)))
    stroke([(4.5,0),(4.5,.8)],(70,14,27),.65)
    stroke([(0,-2),(3,-2.8),(6,-2.7)],(38,31,35),.8)
    stroke([(2,2.5),(1,4.6),(2,6)],(154,105,85),.75)
    stroke([(6,3.2),(7,3.7)],(181,125,100),.7)
    stroke([(3,6.1),(6,5.8)],(112,72,65),.75)

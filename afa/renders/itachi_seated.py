"""Front-facing seated variant of the Itachi rig for the Uchiha hideout.
Uses the playable character's palette and shared Akatsuki coat colors.
"""
import pygame
from renders.akatsuki_cloak import BASE, SHADOW, LIGHT, LINING, TRIM, WHITE, RED

def draw(surf, cx, foot_y, rig):
    d=pygame.draw
    ink=(19,19,27); hair=(32,33,42); deep=(22,23,31); sheen=(63,65,76)
    skin=rig['skin']; shadow=(195,145,116); light=(250,211,178)
    def at(p):return (round(cx+p[0]),round(foot_y+p[1]))
    def P(pts,col,edge=False):
        pts=[at(p) for p in pts];d.polygon(surf,col,pts)
        if edge:d.lines(surf,ink,True,pts,1)
    def L(pts,col,w=1):d.lines(surf,col,False,[at(p) for p in pts],w)
    # Bent legs, knee positions and sandals establish an unmistakably seated pose.
    for sign in (-1,1):
        def mirror(pts):return [(sign*x,y) for x,y in pts]
        P(mirror([(2,-25),(18,-27),(20,-19),(14,-13),(12,-5),(5,-5),(3,-16)]),rig['leg_lo'],True)
        P(mirror([(6,-19),(14,-18),(10,-6),(6,-6)]), (65,66,75))
        P(mirror([(5,-8),(12,-8),(13,-4),(17,-2),(16,0),(4,0),(3,-3)]),skin,True)
        P(mirror([(4,-7),(12,-7),(13,-4),(9,-3),(5,-4)]),(42,43,52),True)
        L(mirror([(5,-1),(15,-1)]),(215,211,200))
    # Coat across torso and lap, sleeves bent inward onto the knees.
    P([(-10,-62),(-22,-55),(-26,-40),(-23,-28),(-19,-18),(-4,-17),(0,-21),(4,-17),(19,-18),(23,-28),(26,-40),(22,-55),(10,-62)],BASE,True)
    P([(-11,-58),(-20,-53),(-22,-39),(-18,-28),(-8,-23),(-4,-29),(-8,-42)],LIGHT)
    P([(9,-58),(21,-51),(22,-39),(18,-28),(8,-23),(4,-29),(8,-42)],SHADOW)
    P([(-4,-38),(0,-41),(4,-38),(5,-23),(0,-21),(-5,-23)],LINING)
    L([(0,-58),(0,-39),(0,-24)],TRIM,2)
    cloud=[(-8,0),(-6,-1),(-5,-3),(-2,-4),(0,-3),(1,-5),(4,-5),(6,-3),(6,-1),(8,0),(8,2),(6,4),(3,4),(1,6),(-2,6),(-4,4),(-6,4),(-7,2)]
    def emblem(x,y,z):
        P([(x+a*z,y+b*z) for a,b in cloud],WHITE)
        P([(x+a*z*.79,y+b*z*.76) for a,b in cloud],RED)
    emblem(9,-46,.67);emblem(-13,-24,.76);emblem(14,-24,.62)
    for sign in (-1,1):
        P(mirror([(19,-52),(26,-43),(24,-34),(14,-30),(7,-34),(10,-40),(17,-40)]),BASE,True)
        P(mirror([(20,-49),(23,-42),(21,-37),(13,-35),(11,-38),(18,-40)]),LIGHT)
        L(mirror([(8,-34),(12,-39)]),TRIM,2)
        P(mirror([(9,-37),(4,-38),(1,-36),(2,-32),(8,-32),(11,-34)]),skin,True)
        L(mirror([(4,-34),(8,-34)]),shadow)
    # Front adaptation of the playable head: same parted bangs, plate and eyes.
    P([(-10,-63),(-14,-73),(-13,-84),(-9,-90),(-3,-93),(4,-93),(10,-89),(14,-82),(14,-73),(10,-63)],hair,True)
    P([(-12,-80),(-9,-87),(-3,-91),(1,-91),(-3,-85),(-8,-79),(-11,-72)],sheen)
    P([(-9,-80),(9,-80),(10,-73),(8,-66),(4,-62),(-4,-62),(-8,-66),(-10,-73)],skin,True)
    P([(-9,-75),(-6,-72),(-5,-65),(-2,-63),(-5,-63),(-8,-66)],shadow)
    P([(4,-75),(8,-75),(7,-68),(4,-65),(2,-65)],light)
    P([(-10,-85),(10,-85),(11,-78),(-11,-78)],(35,41,56),True)
    P([(-7,-84),(7,-84),(8,-79),(-8,-79)],(162,171,184),True)
    L([(-6,-83),(6,-83)],(222,229,234));L([(-2,-81),(0,-82),(2,-81),(0,-80),(-1,-81)],(63,68,78));L([(-4,-81),(4,-81)],(82,87,98))
    for sign in (-1,1):
        P(mirror([(0,-91),(7,-91),(11,-86),(13,-77),(12,-68),(9,-61),(8,-70),(8,-79),(4,-86)]),hair if sign<0 else deep,True)
        L(mirror([(4,-89),(8,-85),(10,-77),(10,-70)]),sheen)
        P(mirror([(2,-75),(7,-76),(8,-74),(6,-72),(2,-73)]),ink)
        L(mirror([(3,-74),(6,-74)]),rig.get('eye',(215,24,42)))
        L(mirror([(2,-77),(6,-78)]),(38,31,35))
        L(mirror([(5,-71),(4,-69),(5,-67)]),(154,105,85))
    L([(0,-72),(-1,-69),(1,-69)],shadow);L([(-2,-65),(2,-65)],(112,72,65))
    # High red-lined collar in front of the neck.
    P([(-10,-66),(-19,-64),(-12,-56),(0,-60),(12,-56),(19,-64),(10,-66),(7,-61),(0,-59),(-7,-61)],LINING,True)
    L([(-18,-63),(-12,-57),(0,-60),(12,-57),(18,-63)],TRIM)

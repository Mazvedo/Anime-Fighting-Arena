"""Shared Gojo-style pixel rendering for JoJo's existing costume geometry.
Uses the same material facets as the main Gojo Shinjuku renderer; keeps
costume emblems, palette, rig joints, hair contours and Stand choreography.
"""
import math
import pygame
from renders import sprite_detail

OUT = (24, 16, 30)


def polygon(surf, points, color, edge, scale):
    # Keep small costume details at their original resolution.
    pygame.draw.polygon(surf, color, points)
    if not edge or len(color) != 3:
        return
    w = max(x for x,y in points)-min(x for x,y in points)
    h = max(y for x,y in points)-min(y for x,y in points)
    if w >= 7*scale and h >= 7*scale:
        sprite_detail.polygon_volume(surf, points, color)
    pygame.draw.lines(surf, OUT, True, points, max(1, round(scale * (1.35 if min(w,h)>=12*scale else 1))))


def limb(surf, T, a, b, wa, wb, color, highlight, scale):
    """Tapered capsule with bevelled joints and the original material colors."""
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=math.hypot(dx,dy)
    if length < .2:
        return
    ux,uy=dx/length,dy/length
    nx,ny=-uy,ux
    def p(t,d):
        radius=wa+(wb-wa)*max(0,min(1,t))
        return T((a[0]+dx*t+nx*d*radius,a[1]+dy*t+ny*d*radius))
    # Keep the centerline and reach; rounded shoulders and joints instead of
    # rectangular stick segments. No changes to hitboxes or animation timing.
    pts=[p(-.11,0),p(.03,.78),p(.22,1),p(.76,1),p(.97,.72),p(1.09,0),p(.97,-.72),p(.76,-1),p(.22,-1),p(.03,-.78)]
    polygon(surf,pts,color,True,scale)
    if nx*(-.65)+ny*(-.75)<0:
        sign=-1
    else:
        sign=1
    # Narrow highlights leave room for the shadow plane; match Gojo's
    # faceted sleeves and trousers instead of the former half-width stripe.
    if length >= 3:
        shadow,_=sprite_detail.tones(tuple(color))
        pygame.draw.polygon(surf,shadow,[p(.15,-.25*sign),p(.32,-.77*sign),p(.78,-.75*sign),p(.92,-.19*sign)])
        pygame.draw.polygon(surf,highlight,[p(.16,.19*sign),p(.32,.65*sign),p(.73,.62*sign),p(.88,.18*sign)])


def disc(surf,center,r,color,width=0):
    pygame.draw.circle(surf,color,center,r,width)
    if not width and r>=4 and len(color)==3:
        sprite_detail.round_volume(surf,center,r,color)

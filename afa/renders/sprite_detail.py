"""Pixel-art material renderer. Shading is drawn inside the existing geometry.
No new animation frames, collision data or transparent afterimages are introduced.
All functions use the same coordinate space as the original rig renderer.
"""
import math
from functools import lru_cache
import pygame

MATERIAL_KEYS = ('skin','hair','torso','under','belt','arm_up','arm_lo','glove',
                 'leg_up','leg_lo','boot','hair_hi','blue_tone','orange_tone','headband','sash_color')


def palette(rig):
    colors = set()
    for key in MATERIAL_KEYS:
        c = rig.get(key)
        if isinstance(c,(tuple,list)) and len(c)==3:
            colors.add(tuple(c))
    armor = rig.get('armor') or {}
    if isinstance(armor,dict):
        for c in armor.values():
            if isinstance(c,(tuple,list)) and len(c)==3: colors.add(tuple(c))
    return tuple(sorted(colors))


@lru_cache(maxsize=16384)
def is_material(col, colors):
    if len(col)!=3: return False
    # Recognize original palette shades and custom costume highlights. This
    # avoids treating particle colors and translucent aura as solid cloth.
    if col in colors: return True
    for base in colors:
        for factor in (.78,.85,.92,1.0,1.12):
            if sum(abs(v-min(255,int(b*factor))) for v,b in zip(col,base)) <= 18:
                return True
    return False


@lru_cache(maxsize=2048)
def tones(col):
    # Cool shadows / warm-neutral reflected light. Keep hue identity even for
    # very dark cloth and white hair; avoid pure black or blown-out highlights.
    r,g,b=col[:3]
    shadow=(max(0,round(r*.71)), max(0,round(g*.73)), max(0,round(b*.80)))
    light=(round(r+(255-r)*.23),round(g+(250-g)*.20),round(b+(255-b)*.19))
    if max(col)<75:
        light=tuple(min(255,v+d) for v,d in zip(col,(24,26,32)))
    if min(col)>205:
        shadow=(round(r*.78),round(g*.81),round(b*.87))
    return shadow,light


def _xy(p): return (int(round(p[0])),int(round(p[1])))


def capsule(surf, a, b, width, col):
    """Faceted longitudinal planes, inset from the original capsule outline."""
    if width < 5: return
    dx,dy=b[0]-a[0],b[1]-a[1]; length=math.hypot(dx,dy)
    if length<3: return
    ux,uy=dx/length,dy/length
    nx,ny=-uy,ux
    if nx*(-.65)+ny*(-.75)<0: nx,ny=-nx,-ny
    r=(width-1)*.5
    shadow,light=tones(tuple(col))
    def pt(t,d): return _xy((a[0]+dx*t+nx*d*r,a[1]+dy*t+ny*d*r))
    # Angular bands get wider in the center and taper at the joints. This
    # gives the sleeve/boot/limb readable volume without growing the sprite.
    pygame.draw.polygon(surf,shadow,[pt(.10,-.24),pt(.32,-.90),pt(.82,-.90),pt(.94,-.25),pt(.72,-.34)])
    pygame.draw.polygon(surf,light,[pt(.13,.19),pt(.34,.70),pt(.75,.65),pt(.89,.22),pt(.60,.31)])
    if width>=11 and length>=12:
        # A short angular fold, not a long stripe across the entire costume.
        pygame.draw.line(surf,shadow,pt(.76,-.58),pt(.88,.03),1)


def round_volume(surf, center, radius, col):
    """Small opaque facets on heads, gloves, boots, armour and solid spheres."""
    if radius<3: return
    x,y=center; r=radius-0.8
    shadow,light=tones(tuple(col))
    def p(a,b): return _xy((x+a*r,y+b*r))
    pygame.draw.polygon(surf,shadow,[p(-.89,.10),p(-.48,.53),p(.20,.66),p(.72,.34),p(.75,.59),p(.25,.91),p(-.45,.77),p(-.86,.43)])
    if radius>=5:
        pygame.draw.polygon(surf,light,[p(-.63,-.33),p(-.40,-.72),p(.05,-.87),p(.43,-.65),p(-.03,-.48),p(-.38,-.15)])
    else:
        pygame.draw.line(surf,light,p(-.44,-.39),p(.03,-.58),1)


def polygon_volume(surf, points, col):
    """Directional edge facets clipped to the original concave polygon.
    This works on spiky hair, robes, belts and armour without painting over
    neighbouring details or changing transparency outside the original shape.
    """
    if len(points)<3: return
    pts=[_xy(p) for p in points]
    x0=min(x for x,y in pts); y0=min(y for x,y in pts)
    w=max(x for x,y in pts)-x0+1; h=max(y for x,y in pts)-y0+1
    if w<7 or h<7 or w*h>24000: return
    local=[(x-x0,y-y0) for x,y in pts]
    area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(local,local[1:]+local[:1]))
    if abs(area)<30: return
    sign=1 if area>0 else -1
    patch=pygame.Surface((w,h),pygame.SRCALPHA)
    mask=pygame.Surface((w,h),pygame.SRCALPHA)
    pygame.draw.polygon(mask,(255,255,255,255),local)
    shadow,light=tones(tuple(col))
    for a,b in zip(local,local[1:]+local[:1]):
        dx=b[0]-a[0];dy=b[1]-a[1]; length=math.hypot(dx,dy)
        if length<4: continue
        nx,ny=-dy/length*sign,dx/length*sign
        exposure=nx*.65+ny*.75
        if abs(exposure)<.20: continue
        depth=min(4.0,max(1.4,length*.17),min(w,h)*.22)
        def v(t,dist): return _xy((a[0]+dx*t+nx*dist,a[1]+dy*t+ny*dist))
        pygame.draw.polygon(patch,light if exposure>0 else shadow,[v(.10,.5),v(.91,.5),v(.72,depth),v(.28,depth*.64)])
    patch.blit(mask,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
    surf.blit(patch,(x0,y0))

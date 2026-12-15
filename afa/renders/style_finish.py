"""Non-destructive sprite finish: only empty pixels may receive an outline.
Original sprite colors and alpha remain untouched, including internal shading.
"""
import pygame

_OUTLINE = (24, 16, 30, 205)


def apply_finish(surf, rig=None):
    if surf is None or not rig or not rig.get('tz_style_finish', False):
        return surf
    if rig.get('tanjiro_sprite') or rig.get('zenitsu_sprite') or rig.get('luffy_classic_sprite'):
        return surf
    # Never use additive blending on a sprite: it clips the original RGB to white.
    # Work only within its occupied rectangle to limit cost for wide attack frames.
    bounds = surf.get_bounding_rect(min_alpha=1)
    if not bounds.width or not bounds.height:
        return surf
    bounds = bounds.inflate(2, 2).clip(surf.get_rect())
    crop = surf.subsurface(bounds)
    opaque = pygame.mask.from_surface(crop, 254)
    occupied = pygame.mask.from_surface(crop, 0)
    edge = pygame.mask.Mask(crop.get_size())
    for offset in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        edge.draw(opaque, offset)
    edge.erase(occupied, (0, 0))
    if not edge.count():
        return surf
    outline = edge.to_surface(setcolor=_OUTLINE, unsetcolor=(0, 0, 0, 0))
    result = surf.copy()
    result.blit(outline, bounds.topleft)
    return result

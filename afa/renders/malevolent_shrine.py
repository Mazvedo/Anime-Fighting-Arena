"""Shared full-screen domain environment, independent of combat logic."""
import math
from pathlib import Path
import pygame

_ART = Path(__file__).resolve().parent.parent / 'assets' / 'stages' / 'malevolent_shrine.png'
_base = None
_scaled = {}
_PREFIXES = ('sukuna_itadori:shrine:', 'sukuna_shinjuku:shrine:')
_IDS = ('sukuna', 'sukuna_shinjuku')

def is_shrine_move(move):
    return getattr(getattr(move, 'projectile', None), 'name', '').startswith(_PREFIXES)

def domain_alpha(fighters, projectiles=()):
    opacity = 0.0
    for f in fighters:
        if getattr(f.data, 'id', '') not in _IDS or f.state != 'attack':
            continue
        m = getattr(f, 'move', None)
        if is_shrine_move(m):
            frame = f.move_f
            opacity = max(opacity, min(1.0, frame/8.0, (m.total-12-frame)/12.0))
    for p in projectiles:
        if not getattr(p, 'dead', False) and getattr(p.data, 'name', '').startswith(_PREFIXES):
            opacity = max(opacity, min(1.0, (p.age+1)/4.0, (p.data.lifetime-p.age)/12.0))
    return max(0.0, opacity)

def draw(surf, seconds, opacity=1.0):
    global _base
    if opacity <= 0:
        return False
    if _base is None:
        _base = pygame.image.load(str(_ART))
    size = surf.get_size()
    if size not in _scaled:
        _scaled[size] = _base if _base.get_size() == size else pygame.transform.scale(_base, size)
    base = _scaled[size]
    w,h = size
    layer = base.copy()
    horizon = round(h*178/360)
    # Horizontal water ripples, sampled from cached art (no cumulative shift).
    for y in range(horizon+8, h-3, 4):
        shift = round(math.sin(y*.17+seconds*2.8)*2 + math.sin(y*.072-seconds*1.7))
        left = w//2-round(w*.165)
        width = round(w*.33)
        layer.blit(base, (left+shift,y), (left,y,width,min(4,h-y)))
    mist = pygame.Surface(size, pygame.SRCALPHA)
    for j in range(13):
        x = round((j*97+seconds*(9+j%3*4))%(w+120))-60
        y = horizon-2+(j%4)*3
        a = 9+round(7*(1+math.sin(seconds*1.1+j)))
        pygame.draw.ellipse(mist,(72,158,180,a),(x,y,65+j%4*13,3+j%3))
    for j in range(17):
        y = horizon+12+round((j*.618%1)*(h-horizon-17))
        x = round((j*137+seconds*(7+j%4))%w)
        a = round(12+12*(1+math.sin(seconds*2.1+j)))
        pygame.draw.line(mist,(55,145,174,a),(x,y),(min(w-1,x+9+j%4*8),y),1)
    layer.blit(mist,(0,0))
    layer.set_alpha(round(255*min(1.0,opacity)))
    surf.blit(layer,(0,0))
    return True

def backdrop(surf, fighters, projectiles, seconds):
    return draw(surf, seconds, domain_alpha(fighters, projectiles))

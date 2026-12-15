"""Shared Chibaku Tensei: opaque stone plates and animated debris, no generic energy orb."""
import math
import random
from pathlib import Path
from functools import lru_cache
import pygame
from settings import GROUND_Y

_ASSETS = Path(__file__).resolve().parent.parent / 'assets' / 'chibaku'

@lru_cache(maxsize=2)
def _texture(name):
    return pygame.image.load(str(_ASSETS / (name + '.png')))

@lru_cache(maxsize=64)
def _scaled(name, w, h):
    return pygame.transform.scale(_texture(name), (w, h))


def _rock(surf, x, y, radius, angle, seed):
    rng = random.Random(seed)
    points = []
    for j in range(6):
        a = angle + j * math.tau / 6
        r = radius * rng.uniform(.72,1.15)
        points.append((int(x+math.cos(a)*r),int(y+math.sin(a)*r*1.24)))
    pygame.draw.polygon(surf,(60,55,48),points)
    pygame.draw.polygon(surf,(116,107,94),[points[0],points[1],points[2],(int(x),int(y))])
    pygame.draw.polygon(surf,(30,27,23),points,1)


def draw(surf,p,cam,t):
    x,y=int(p.x-cam),int(p.y)
    # Begin gathering rocks immediately. The visual does not depend on the target's evasion.
    age=max(0,p.age)
    full=int(min(p.data.size)*.57)
    growth=min(1.,(age+2)/17.)
    radius=max(12,int(full*(.16+.84*growth)))
    if getattr(p,'rock_formed',False):
        radius=max(radius,int(full*.68))
    # Debris rises from the ground continuously, with different rock silhouettes.
    rng=random.Random(812)
    for i in range(54):
        lane=rng.uniform(-1,1);phase=rng.random();size=rng.uniform(2,6);angle=rng.uniform(0,math.tau)
        u=(phase+age*.022)%1
        bottom=max(y+radius+22,GROUND_Y-4)
        yy=bottom+(y+radius*.67-bottom)*u
        xx=x+lane*full*(1.0-.22*u)+math.sin(age*.065+i)*8
        _rock(surf,xx,yy,size,angle+age*.035,i+90)
    # Opaque stone, drawn once with a dedicated texture, not as overlapping circles.
    d=radius*2
    surf.blit(_scaled('stone',d,d),(x-radius,y-radius))
    if growth>.32:
        dw=int(radius*2.85);dh=max(10,int(radius*.43))
        dust=_scaled('dust',dw,dh)
        surf.blit(dust,(x-dw//2+int(math.sin(age*.12)*5),y+int(radius*.66)-dh//2))
    # Loose fragments at the edge of the lower hemisphere.
    for i in range(13):
        a=i*math.tau/13+age*.025
        if math.sin(a)>.18:
            _rock(surf,x+math.cos(a)*radius*1.04,y+math.sin(a)*radius*1.05,2+i%4,a,i+302)

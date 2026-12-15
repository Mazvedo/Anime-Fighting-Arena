"""Soft animated, character-colored arcade aura. No full-screen flash."""
import math
import random
import pygame
from settings import GROUND_Y
from ki import color


def aura(surf, fighter, cam):
    if not getattr(fighter, 'ki_charging', False) or fighter.state != 'ground':
        return
    x, y = round(fighter.x-cam), round(GROUND_Y-fighter.alt)
    c = color(fighter.data)
    hi = tuple(round(v+(255-v)*.72) for v in c)
    t = fighter.t
    layer = pygame.Surface((144,160), pygame.SRCALPHA)
    cx, gy = 72, 143
    h = max(76, fighter.data.stand_h + 30)
    if fighter.data.id == 'rengoku': h=max(h,105)
    for j in range(3):
        radius=32-j*6
        pts=[]
        for i in range(25):
            ang=math.tau*i/24
            wig=1+.14*math.sin(i*2.1-t*.24+j)+.08*math.cos(i*4.3+t*.13)
            pts.append((round(cx+math.cos(ang)*radius*wig),round(gy-h*.46+math.sin(ang)*h*.52*wig)))
        pygame.draw.polygon(layer,c+(22+j*9,),pts)
        pygame.draw.lines(layer,c+(76+j*28,),True,pts,1+j)
    for side in (-1,1):
        for j in range(5):
            off=17+j*3.2
            height=26+((t*2+j*19)%67)
            base=cx+side*off
            tip=base+side*(3+5*math.sin(t*.14+j))
            pts=[(round(base-5),gy-4),(round(base-4),round(gy-height*.43)),(round(tip),round(gy-height)),(round(base+4),round(gy-height*.35)),(round(base+5),gy-4)]
            pygame.draw.polygon(layer,c+(134,),pts)
            pygame.draw.line(layer,hi+(205,),pts[1],pts[2],1)
    pygame.draw.ellipse(layer,c+(145,),(cx-35,gy-6,70,10),2)
    rng=random.Random(72)
    for i in range(27):
        sx=cx+rng.uniform(-42,42)
        sy=gy-((rng.uniform(0,110)+t*rng.uniform(.65,1.55))%110)
        pygame.draw.line(layer,hi+(190,), (round(sx),round(sy)),(round(sx+.5),round(sy-2-i%4)),1)
    surf.blit(layer,(x-cx,y-gy))

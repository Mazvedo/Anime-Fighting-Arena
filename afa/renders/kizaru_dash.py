"""Kizaru's movement-only light transformation. Pure rendering; no collision changes."""
import math
import pygame
from settings import GROUND_Y


def active(f):
    return f.data.id == 'kizaru' and f.state in ('dash', 'backdash')


def draw(s, f, cam):
    """Draw luminous form. Return True to suppress normal sprite while transformed."""
    if not active(f):
        return False
    tick = f.state_t
    total = f.data.dash_frames if f.state == 'dash' else f.data.backdash_frames
    d = getattr(f, 'kizaru_dash_direction', f.facing if f.state == 'dash' else -f.facing)
    x = round(f.x-cam)
    y = round(GROUND_Y-f.alt-53)
    origin = getattr(f, 'kizaru_dash_origin', f.x)
    dist = max(0, (f.x-origin)*d)
    length = min(175, dist)
    p = min(1., (tick+1)/2)
    reform = tick >= total-2
    strength = .8 if reform else 1.
    l = pygame.Surface(s.get_size(), pygame.SRCALPHA)
    def line(points, color, width):
        pygame.draw.lines(l, color, False, [(round(a),round(b)) for a,b in points], width)
    # Curved ribbons wind together at the leading point, not generic afterimages.
    if length > 3:
        for j in range(3):
            pts=[]
            for i in range(33):
                u=i/32
                taper=math.sin(math.pi*u)**.7
                yy=y+(math.sin(u*math.tau*1.15+tick*.64+j*math.tau/3)*18+(j-1)*9)*taper
                pts.append((x-d*length*u,yy))
            for width,col in ((12,(255,167,5,23)),(7,(255,210,18,65)),(4,(255,245,74,200)),(2,(255,255,205,255))):
                line(pts,col,width)
        # thin straight light streaks, taper away from the star
        for j in range(8):
            u=((j*37+tick*11)%97)/97
            px=x-d*length*u;py=y+math.sin(j*4.1+tick*.4)*28
            span=min(length*(1-u),12+j%4*8)
            if span>1:line([(px,py),(px-d*span,py+1)],(255,240,117,100+j%3*35),1)
    # Soft amber halo around a white-hot four-point light star.
    r=(18+2*math.sin(tick*1.7))*p*strength
    for i in range(19,0,-1):
        rad=max(1,round(r*(.45+i*.125)))
        a=round((7+(19-i)**1.6*1.5)*strength)
        pygame.draw.circle(l,(255,231,46,min(180,a)),(x,y),rad)
    for size,col in ((1.35,(255,218,24,160)),(1.,(255,249,115,255)),(.70,(255,255,239,255))):
        a=r*size
        pts=[(x,y-a*2.15),(x+a*.37,y-a*.38),(x+a*2.75,y),(x+a*.37,y+a*.38),(x,y+a*2.15),(x-a*.37,y+a*.38),(x-a*2.75,y),(x-a*.37,y-a*.38)]
        pygame.draw.polygon(l,col,[(round(xx),round(yy)) for xx,yy in pts])
    pygame.draw.circle(l,(255,255,249,255),(x,y),max(1,round(r*.65)))
    # Sparkling points and cross glints around the core.
    for j in range(6):
        ang=j*2.399+tick*.32;rr=16+j*3
        px=round(x+math.cos(ang)*rr);py=round(y+math.sin(ang)*rr)
        a=2+j%3
        pygame.draw.line(l,(255,250,145,200),(px-a,py),(px+a,py),1)
        pygame.draw.line(l,(255,255,230,230),(px,py-a),(px,py+a),1)
    s.blit(l,(0,0))
    return not reform

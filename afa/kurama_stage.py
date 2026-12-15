"""Selo da Kurama — desenho procedural original, sem imagens de referência como assets."""
import math
import random
import pygame
from settings import INTERNAL_W, INTERNAL_H, GROUND_Y


def curve(points, n=7):
    # Catmull-Rom, para contornos orgânicos.
    p=[points[0],*points,points[-1]]; out=[]
    for i in range(1,len(p)-2):
        a,b,c,d=p[i-1:i+3]
        for j in range(n):
            t=j/n
            out.append(tuple(round(.5*((2*b[k])+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c[k]+d[k])*t**3)) for k in (0,1)))
    return out+[points[-1]]


class KuramaSealArena:
    id='selo_kurama'
    name='Selo da Kurama'
    width=960
    fighter_bounds=(34,926)
    def __init__(self):
        self.factor=.32
        self.w=round(INTERNAL_W+(self.width-INTERNAL_W)*self.factor)
        self.cx=self.w//2
        self.base=pygame.Surface((self.w,INTERNAL_H))
        self.gate=pygame.Surface((self.w,INTERNAL_H),pygame.SRCALPHA)
        self._chamber(); self._fox(); self._bars()
        self.background=self.base.copy(); self.background.blit(self.gate,(0,0))
        self.floor=pygame.Surface((self.width,INTERNAL_H),pygame.SRCALPHA)
        self._floor()
        band=self.background.subsurface((0,202,self.w,80))
        self.reflection=pygame.transform.smoothscale(pygame.transform.flip(band,False,True),(self.w,78))
        self.reflection.set_alpha(86)
        rnd=random.Random(970)
        self.ripples=[(rnd.randrange(self.width),rnd.randrange(293,356),rnd.uniform(0,6.28),rnd.randrange(10,65)) for _ in range(26)]

    def _chamber(self):
        s=self.base; d=pygame.draw; w=self.w; c=self.cx; r=random.Random(932)
        # Brown-black recess, warm light near the waterline.
        for y in range(INTERNAL_H):
            q=(y/INTERNAL_H)**1.6
            for x in range(0,w,4):
                h=max(0,1-abs(x-c)/(w*.56)); v=round(9*h+15*q)
                d.rect(s,(18+v,19+v,20+round(v*.65)),(x,y,4,1))
        # Side walls with stacked stone slabs and irregular cracks.
        for side in (-1,1):
            def p(x,y): return (c+side*x,y)
            d.polygon(s,(48,45,36),[p(270,0),p(440,0),p(440,293),p(268,280)])
            for k in range(8):
                y=k*39-12; col=(53+k%3*3,48+k%3*2,37+k%3*2)
                d.polygon(s,col,[p(282,y),p(440,y-9),p(440,y+28),p(282,y+36)])
                d.line(s,(26,26,25),p(282,y+37),p(440,y+29),2)
                d.line(s,(76,65,47),p(283,y+35),p(440,y+27))
            for k in range(14):
                x=r.randrange(290,400); y=r.randrange(8,280)
                d.lines(s,(30,29,26),False,[p(x,y),p(x-9,y+8),p(x+3,y+16),p(x-8,y+24)])
        # Dim vertical masonry visible through the gate.
        for x in range(c-252,c+253,30):
            d.rect(s,(23,23,24),(x,0,2,280));d.rect(s,(39,35,29),(x+2,0,1,280))

    def _fox(self):
        # Recorte da imagem fornecida pelo jogador, sem personagens nem HUD.
        # O portão e todos os demais elementos continuam desenhados pelo jogo.
        from pathlib import Path
        path = Path(__file__).resolve().parent / 'assets' / 'stages' / 'kurama_rosto_referencia.png'
        face = pygame.image.load(str(path)).convert_alpha()
        # Mantém o rosto grande, com proporção menos alongada.
        face = pygame.transform.smoothscale(face, (420, 276))
        # Limita o desenho ao interior do portão, sem invadir o piso.
        self.base.blit(face, (self.cx - face.get_width() // 2, 0),
                       (0, 5, face.get_width(), 271))

    def _bars(self):
        s=self.gate;d=pygame.draw;c=self.cx;r=random.Random(781)
        # outer monumental pillars and ornamental carved panels
        for side in (-1,1):
            a=c+side*247; left=a-22
            d.rect(s,(27,26,25),(left,0,44,281))
            d.rect(s,(46,43,33),(left+3,0,38,281))
            d.rect(s,(35,33,29),(left+8,0,28,281))
            for x in (left+1,left+5,left+38,left+42):
                d.line(s,(77,64,43),(x,0),(x,280),2)
                d.line(s,(27,26,24),(x+2,0),(x+2,280))
            for y in range(-15,278,39):
                for sign in (-1,1):
                    pts=[(a,y+4),(a+sign*9,y+12),(a+sign*10,y+22),(a+sign*4,y+28),(a,y+24),(a+sign*6,y+17)]
                    d.lines(s,(70,59,41),False,curve(pts),2)
                    d.lines(s,(46,41,32),False,curve([(x+1,yy+1) for x,yy in pts]),1)
                d.line(s,(65,54,38),(a,y+25),(a,y+43),2)
        # paired metal gates; tall evenly spaced rounded bars with highlights.
        for x in range(c-221,c+222,13):
            d.rect(s,(16,17,18,225),(x-2,0,5,281))
            d.line(s,(47,44,37,245),(x,0),(x,280),2)
            d.line(s,(77,67,47,215),(x+1,23),(x+1,278))
            d.line(s,(27,27,26,255),(x+3,0),(x+3,280))
        for x in (c-222,c-9,c+2,c+219):
            d.rect(s,(24,25,25),(x-2,0,10,281));d.rect(s,(48,46,39),(x,0,3,281));d.rect(s,(17,19,20),(x+6,0,3,281))
        d.rect(s,(34,31,25),(c-225,272,450,12));d.line(s,(82,68,45),(c-225,274),(c+225,274),2);d.line(s,(18,18,19),(c-225,282),(c+225,282),2)
        # Paper sealing talisman over the center seam, original brush-like glyph.
        x=c-5;y=178
        d.polygon(s,(104,95,70),[(x-6,y),(x+11,y-1),(x+10,y+33),(x-5,y+34)])
        d.polygon(s,(156,143,102),[(x-5,y+1),(x+10,y),(x+9,y+31),(x-4,y+32)])
        for pts in [[(x-1,y+5),(x+7,y+5)],[(x+2,y+3),(x+1,y+14)],[(x-2,y+10),(x+7,y+9)],[(x+4,y+9),(x+2,y+19)],[(x-2,y+15),(x+7,y+15)],[(x,y+16),(x-2,y+20)],[(x+5,y+16),(x+6,y+22)]]:d.lines(s,(56,43,28),False,pts,1)
        for _ in range(550):
            x=r.randrange(c-270,c+270); y=r.randrange(275); 
            if abs((x-(c-221))%13)<2 or abs(x-c)>225:
                d.line(s,(83,70,49,70),(x,y),(x,y+r.randrange(1,5)))

    def _floor(self):
        s=self.floor;d=pygame.draw;r=random.Random(431)
        for y in range(282,360):
            q=(y-282)/78; v=round(11*math.sin(q*2.2)+5*q)
            d.line(s,(55+v,43+v,30+round(v*.6),205),(0,y),(self.width,y))
        texture=pygame.Surface((self.width,INTERNAL_H),pygame.SRCALPHA)
        for _ in range(1600):
            x=r.randrange(self.width);y=r.randrange(283,360);q=(y-282)/78
            k=r.randrange(-12,16);ln=r.randrange(4,20)+round(q*45)
            d.line(texture,(max(0,67+k),max(0,52+k),max(0,36+k),r.randrange(20,65)),(x,y),(x+ln,y+r.choice([0,0,0,1])))
        for y in (285,290,301,317,342,358):d.line(texture,(46,36,26,65),(0,y),(self.width,y))
        s.blit(texture,(0,0))

    def draw(self,surf,cam_x,t):
        cam_x=max(0,min(self.width-INTERNAL_W,cam_x));cx=round(cam_x*self.factor)
        surf.blit(self.background,(-cx,0))
        # Reflection of the lower gate, vertically compressed over the wet floor.
        surf.blit(self.reflection,(-cx,282));surf.blit(self.floor,(-round(cam_x),0))
        fx=pygame.Surface((INTERNAL_W,INTERNAL_H),pygame.SRCALPHA)
        for x,y,p,w in self.ripples:
            k=.5+.5*math.sin(t*1.4+p);xx=round(x-cam_x); a=round(12+17*k)
            pygame.draw.line(fx,(153,117,73,a),(xx,y),(xx+round(w*(.65+.35*k)),y))
        surf.blit(fx,(0,0))

    def thumbnail(self,size=(176,99)):
        s=pygame.Surface((INTERNAL_W,INTERNAL_H));self.draw(s,(self.width-INTERNAL_W)/2,0)
        return pygame.transform.scale(s,size)

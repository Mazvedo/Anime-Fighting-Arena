"""Apresentação em resolução nativa. O relógio dos efeitos é o da luta."""
import math
import random
from functools import lru_cache
import pygame as pg
import ui
from characters import ROSTER, load_character

INK = (14, 13, 37)
GOLD = (255, 214, 90)
PINK = (255, 79, 103)
WHITE = (255, 248, 228)
FEATURES = ('saber', 'goku', 'ichigo', 'naruto')
ACCENTS = {e.id: e.accent for e in ROSTER}


@lru_cache(None)
def skyline():
    bg = ui.gradient(640, 360, (37, 22, 85), (255, 91, 104))
    rng = random.Random(49)
    for _ in range(110):
        bg.set_at((rng.randrange(640),rng.randrange(175)), WHITE)
    for r, color in [(116,(239,95,120)),(108,(255,148,99)),(104,GOLD)]:
        pg.draw.circle(bg,color,(472,148),r)
    for j in range(9):
        pg.draw.rect(bg,(255,116,95),(348,140+j*12,250,j+1))
    for base, color in [(268,(101,42,95)),(303,(46,24,68)),(340,INK)]:
        for x in range(260,640,19):
            y = base-rng.randrange(22,94)
            pg.draw.rect(bg,color,(x,y,20,156))
            pg.draw.line(bg,color,(x+8,y),(x+8,y-rng.randrange(23)))
            for v in range(y+5,base,7):
                if rng.random()<.45:
                    pg.draw.rect(bg,PINK,(x+5,v,4,2))
    for x,c in [(371,PINK),(364,INK)]:
        pg.draw.polygon(bg,c,[(0,0),(x,0),(x-120,360),(0,360)])
    return bg


def rim(dst, sprite, x, y, color, width=1):
    mask = pg.mask.from_surface(sprite)
    edge = mask.to_surface(setcolor=color, unsetcolor=(0,0,0,0))
    dst.blit(edge,(x-width,y-width))
    dst.blit(edge,(x+width,y))


def home(scene, s):
    t = scene.t
    s.blit(skyline(),(0,0))
    for i in range(34):
        x = 323+int((i*79+t*27)%320)
        y = int((i*53-t*(15+i%20))%325)
        pg.draw.line(s,WHITE if i%3 else GOLD,(x,y),(x+3,y-2))
    key = FEATURES[scene.feature]
    if key not in scene.models:
        scene.models[key] = load_character(key)
    data = scene.models[key]
    img = scene.game.sprites.menu_preview(data,int(t*60),False,True,230,190)
    pg.draw.ellipse(s,INK,(362,248,218,23))
    pg.draw.ellipse(s,GOLD,(362,248,218,23),2)
    if img:
        scale = min(2,302/img.get_width())
        art = pg.transform.scale_by(img,scale)
        x,y = art.get_rect(midbottom=(471,259)).topleft
        rim(s,art,x,y,WHITE,2)
        s.blit(art,(x,y))
    ui.text(s,'<    '+data.name.upper()+'    >',(471,280),26,WHITE,'center')
    for i in range(len(FEATURES)):
        pg.draw.rect(s,GOLD if i==scene.feature else (114,86,134),(441+i*16,305,12,3))
    ui.text(s,'ANIME',(35,24),38,PINK)
    ui.text(s,'FIGHTING',(32,47),72,WHITE)
    ui.text(s,'ARENA',(32,96),72,GOLD)
    for i,it in enumerate(scene.menu.items):
        selected = i==scene.menu.i
        x = 35 + (9+int(2*math.sin(t*5)) if selected else 0)
        y = 163+39*i
        pg.draw.polygon(s,GOLD if selected else (42,35,73),[(x,y),(x+219,y),(x+209,y+32),(x-10,y+32)])
        ui.text(s,'0'+str(i+1),(x+8,y+10),16,INK if selected else PINK,outline=None)
        ui.text(s,it['label'].upper(),(x+40,y+8),24,INK if selected else WHITE,outline=None)
    pg.draw.rect(s,INK,(0,328,640,32))
    ui.text(s,'CIMA / BAIXO    Navegar          ENTER / A    Confirmar          ESQ / DIR    Trocar destaque',(320,339),16,WHITE,'center')


class CombatArt:
    def __init__(self):
        self.bursts = []
        self.banner = None
        self.active = set()

    def event(self, ev, match):
        if ev['type']=='hit' and ev.get('strength') in ('heavy','ultimate'):
            self.bursts.append((match.tick,ev['x'],ev['y'],ev['strength']=='ultimate'))
            self.bursts = self.bursts[-8:]

    def observe(self, scene):
        from player import ultimate_active
        match = scene.match
        active = set()
        for side, f in enumerate(match.fighters):
            if not ultimate_active(f):
                continue
            key = (id(f),id(f.move))
            active.add(key)
            if key in self.active:
                continue
            frame, _ = scene._sprite_of(side)
            box = frame.get_bounding_rect()
            if box:
                art = pg.transform.scale_by(frame.subsurface(box),2)
                self.banner = (match.tick,side,art,f.data,f.move.name)
        self.active = active

    def impacts(self,s,m,cam):
        self.bursts = [b for b in self.bursts if m.tick-b[0]<14]
        for start,x,y,ult in self.bursts:
            u = (m.tick-start)/14
            r = int((85 if ult else 55)*(1-(1-u)**3))+4
            x,y = int(x-cam),int(y)
            if u<.6:
                pg.draw.circle(s,WHITE,(x,y),r,max(1,int(3-4*u)))
            for i in range(12):
                a = i*math.pi/6+start
                dx,dy = math.cos(a),math.sin(a)
                length = r*(1+i%3*.3)
                w = 4*(1-u)
                px,py = x+dx*length*u,y+dy*length*u
                pg.draw.polygon(s,GOLD if i%2 else WHITE,[(px-dy*w,py+dx*w),(px+dy*w,py-dx*w),(x+length*dx,y+length*dy)])

    def overlay(self,s,m):
        if not self.banner:
            return
        start,side,art,data,title = self.banner
        age = m.tick-start
        if age>=26:
            self.banner = None
            return
        c = ACCENTS.get(data.id,GOLD)
        strip = pg.Surface((640,108))
        strip.fill(INK)
        for i in range(28):
            x = (i*109+age*18)%800-120
            y = i*37%108
            pg.draw.line(strip,c,(x,y),(x+80,y-6))
        tx,ax = (227,114) if not side else (25,526)
        pg.draw.rect(strip,INK,(tx-6,16,397,76))
        pos = art.get_rect(midtop=(ax, -8)).topleft
        rim(strip,art,*pos,c,3)
        strip.blit(art,pos)
        ui.text(strip,'ULTIMATE   /   '+data.name.upper(),(tx,26),20,c)
        size = 36
        while size>12 and ui.text_width(title,size)>377:
            size-=1
        ui.text(strip,title,(tx,52),size,WHITE)
        for y in (0,105):
            pg.draw.rect(strip,c,(0,y,640,3))
        offset = max(0,3-age,age-22)**2*60
        s.blit(strip,(-offset if not side else offset,86))

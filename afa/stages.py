"""Arenas em camadas com parallax. Cada arena é uma classe com draw().
Para criar uma nova: herde de Stage, desenhe as camadas em __init__ e
registre em STAGE_LIST."""
import math
from pathlib import Path
import random
from collections import namedtuple

import pygame

from settings import INTERNAL_W, INTERNAL_H, GROUND_Y
import ui


class Stage:
    name = "Arena"
    width = 1280

    def layer(self, factor, painter):
        w = int(INTERNAL_W + (self.width - INTERNAL_W) * factor)
        s = pygame.Surface((w, INTERNAL_H), pygame.SRCALPHA)
        painter(s, w)
        return s

    def draw(self, surf, cam_x, t):
        raise NotImplementedError

    def thumbnail(self, size=(176, 99)):
        s = pygame.Surface((INTERNAL_W, INTERNAL_H))
        self.draw(s, (self.width - INTERNAL_W) / 2, 0.0)
        return pygame.transform.scale(s, size)


class RockyArena(Stage):
    """Terra árida com mesas e pilares de pedra (inspirada em Dragon Ball)."""
    name = "Terra Rochosa"

    def __init__(self):
        rnd = random.Random(7)
        self.sky = ui.gradient(INTERNAL_W, 300, (88, 160, 226), (238, 196, 148))
        pygame.draw.circle(self.sky, (255, 246, 214), (470, 70), 26)
        pygame.draw.circle(self.sky, (255, 252, 236), (470, 70), 18)
        self.clouds = [(rnd.randint(0, 800), rnd.randint(20, 120), rnd.uniform(6, 14), rnd.randint(30, 60))
                       for _ in range(6)]
        self.far = self.layer(0.18, lambda s, w: self._mesas(s, w, rnd))
        self.mid = self.layer(0.45, lambda s, w: self._pillars(s, w, rnd))
        self.ground = self.layer(1.0, lambda s, w: self._ground(s, w, rnd))
        self.motes = [(rnd.uniform(0, 1), rnd.uniform(0.2, 1), rnd.uniform(8, 20)) for _ in range(26)]

    def _mesas(self, s, w, rnd):
        x = -20
        while x < w:
            mw, mh = rnd.randint(70, 150), rnd.randint(40, 90)
            top = 252 - mh
            pts = [(x, 252), (x + 8, top + 6), (x + 14, top), (x + mw - 14, top), (x + mw - 6, top + 8), (x + mw, 252)]
            pygame.draw.polygon(s, (214, 150, 112), pts)
            pygame.draw.polygon(s, (190, 124, 92), [(x + mw * 0.55, top), (x + mw - 14, top), (x + mw - 6, top + 8),
                                                     (x + mw, 252), (x + mw * 0.7, 252)])
            pygame.draw.rect(s, (226, 168, 128), (x + 14, top, int(mw * 0.4), 3))
            x += mw + rnd.randint(-10, 40)
        pygame.draw.rect(s, (206, 142, 104), (0, 250, w, 50))

    def _pillars(self, s, w, rnd):
        x = rnd.randint(-10, 30)
        while x < w:
            pw, ph = rnd.randint(34, 70), rnd.randint(90, 190)
            top = 290 - ph
            body = [(x, 296), (x + 3, top + 14), (x + 10, top), (x + pw - 8, top + 4), (x + pw, top + 20), (x + pw - 3, 296)]
            pygame.draw.polygon(s, (158, 96, 64), body)
            pygame.draw.polygon(s, (126, 74, 52), [(x + pw * 0.6, top + 2), (x + pw - 8, top + 4), (x + pw, top + 20),
                                                    (x + pw - 3, 296), (x + pw * 0.62, 296)])
            for yy in range(top + 18, 292, 14):
                pygame.draw.line(s, (112, 66, 46), (x + 4, yy), (x + pw - 4, yy + rnd.randint(-2, 2)), 1)
            x += pw + rnd.randint(30, 150)

    def _ground(self, s, w, rnd):
        pygame.draw.rect(s, (196, 146, 96), (0, 294, w, INTERNAL_H - 294))
        pygame.draw.rect(s, (216, 168, 114), (0, 294, w, 5))
        pygame.draw.rect(s, (176, 126, 82), (0, 334, w, INTERNAL_H - 334))
        for _ in range(170):
            x, y = rnd.randint(0, w), rnd.randint(302, 356)
            ln = rnd.randint(4, 18)
            pygame.draw.line(s, (150, 104, 68), (x, y), (x + ln, y + rnd.randint(-1, 1)), 1)
        for _ in range(26):
            x, y = rnd.randint(0, w), rnd.randint(304, 352)
            r = rnd.randint(2, 5)
            pygame.draw.ellipse(s, (130, 90, 62), (x, y, r * 2 + 2, r + 1))
            pygame.draw.ellipse(s, (170, 124, 88), (x + 1, y, r * 2, max(1, r - 1)))
        for _ in range(7):
            x = rnd.randint(20, w - 60)
            pts = [(x, 322), (x + rnd.randint(8, 16), 330), (x + rnd.randint(20, 34), 326), (x + rnd.randint(36, 56), 336)]
            for a, b in zip(pts, pts[1:]):
                pygame.draw.line(s, (122, 82, 56), a, b, 1)

    def draw(self, surf, cam_x, t):
        surf.blit(self.sky, (0, 0))
        for bx, by, sp, cw in self.clouds:
            x = int((bx + t * sp - cam_x * 0.05) % (INTERNAL_W + 200)) - 100
            for dx, dy, rw in ((0, 0, cw), (cw // 3, -6, int(cw * 0.7)), (-cw // 4, 3, int(cw * 0.6))):
                pygame.draw.ellipse(surf, (255, 255, 255), (x + dx, by + dy, rw, 14))
                pygame.draw.ellipse(surf, (226, 236, 248), (x + dx, by + dy + 6, rw, 8))
        surf.blit(self.far, (-int(cam_x * 0.18), 0))
        surf.blit(self.mid, (-int(cam_x * 0.45), 0))
        surf.blit(self.ground, (-int(cam_x), 0))
        for u, v, sp in self.motes:
            x = int((u * (INTERNAL_W + 100) + t * sp - cam_x * 0.9) % (INTERNAL_W + 100)) - 50
            y = int(270 + v * 80 + math.sin(t * 1.3 + u * 9) * 5)
            pygame.draw.rect(surf, (236, 206, 160), (x, y, 2, 1))


class PixelArena(Stage):
    """Hand-authored pixel-art layers. Same world size and floor as RockyArena."""
    def __init__(self, stage_id, name):
        self.id, self.name = stage_id, name
        folder = Path(__file__).resolve().parent / "assets" / "stages"
        self.layers = [
            (factor, pygame.image.load(str(folder / f"{stage_id}_{part}.png")))
            for part, factor in (("sky", 0.0), ("far", .22), ("mid", .55), ("ground", 1.0))
        ]
        rng = random.Random(104 + sum(map(ord, stage_id)))
        self.motes = [(rng.random(), rng.random(), rng.uniform(4, 13)) for _ in range(20)]

    def draw(self, surf, cam_x, t):
        cam_x = max(0, min(self.width - INTERNAL_W, cam_x))
        for i, (factor, layer) in enumerate(self.layers):
            # Round at the pixel-art grid and clamp to the actual layer extent.
            x = min(layer.get_width() - INTERNAL_W, max(0, int(cam_x * factor)))
            surf.blit(layer, (-x, 0))
            if i == 1 and self.id == "ship":
                # Subtle animated glints on the ocean, behind the ship.
                for u, v, speed in self.motes:
                    xx = int((u * 750 + t * speed - cam_x * factor) % 750) - 55
                    yy = int(164 + v * 105)
                    pygame.draw.line(surf, (133, 187, 221), (xx, yy), (xx + 7 + int(v * 12), yy), 2)
            if i == 2 and self.id in ("konoha", "hunter"):
                # Sparse floating pollen/leaves; no effect on hitboxes.
                color = (155, 186, 133) if self.id == "hunter" else (111, 154, 136)
                for u, v, speed in self.motes:
                    xx = int((u * 740 + t * speed - cam_x * .65) % 740) - 50
                    yy = int(35 + v * 230 + math.sin(t * .8 + u * 12) * 6)
                    pygame.draw.rect(surf, color, (xx, yy, 2, 2))

def konoha_arena(): return PixelArena("konoha", "Floresta de Konoha")
def ship_arena(): return PixelArena("ship", "Navio Pirata")
def soul_arena(): return PixelArena("soul_society", "Soul Society")
def jujutsu_arena(): return PixelArena("jujutsu", "Escola de Jujutsu")
def hunter_arena(): return PixelArena("hunter", "Floresta de Hunter x Hunter")
def kamui_arena(): return PixelArena("kamui", "Dimensão do Kamui")
def preliminar_arena(): return PixelArena("preliminar", "Arena Preliminar")
def chunnin_arena(): return PixelArena("chunnin", "Arena Chunnin")
class MoriohArena(Stage):
    """Panorama pixelado da referência, com perspectiva contínua da rua."""
    name = "Morioh em Chamas"
    id = "morioh"

    def __init__(self):
        folder = Path(__file__).resolve().parent / "assets" / "stages"
        self.panorama = pygame.image.load(str(folder / "morioh_panorama.png"))

    def draw(self, surf, cam_x, t):
        x = max(0, min(self.panorama.get_width() - INTERNAL_W, round(cam_x)))
        surf.blit(self.panorama, (-x, 0))

def morioh_arena(): return MoriohArena()


class ShibuyaArena(Stage):
    """Original pixel-art crossing, with four independent parallax layers.

    Each layer is drawn by assets/stages/build_shibuya.py, not cut from
    a reference photograph. Street markings stay in world coordinates.
    """
    name = "Shibuya à Noite"
    id = "shibuya"
    width = 1280

    def __init__(self):
        folder = Path(__file__).resolve().parent / "assets" / "stages"
        self.layers = [(factor, pygame.image.load(str(folder / f"shibuya_{part}.png")))
                       for part, factor in (("sky", 0.0), ("far", .25), ("mid", 1.0), ("ground", 1.0))]
        rng = random.Random(818)
        self.glints = [(rng.randrange(self.width), rng.randrange(278, 330),
                        rng.uniform(.8, 2.5), rng.randrange(3, 10), rng.uniform(0, math.tau))
                       for _ in range(34)]

    def draw(self, surf, cam_x, t):
        cam_x = max(0, min(self.width - INTERNAL_W, cam_x))
        for i, (factor, layer) in enumerate(self.layers):
            x = max(0, min(layer.get_width() - INTERNAL_W, int(cam_x * factor)))
            surf.blit(layer, (-x, 0))
            if i == 2:
                # Slow luminous scanning bands, confined to the two central screens.
                for sx, sy, sw, sh, color in ((588, 85, 105, 52, (135, 199, 235)),
                                               (613, 156, 69, 32, (116, 202, 174))):
                    yy = sy + int((t * 8) % sh)
                    pygame.draw.line(surf, color, (sx-x, yy), (sx+sw-1-x, yy))
        # Reflections shimmer in place; they never affect collision or the camera.
        for xx, yy, speed, length, phase in self.glints:
            if math.sin(t * speed + phase) > .78:
                px = int(xx - cam_x)
                if -length < px < INTERNAL_W:
                    pygame.draw.line(surf, (76, 102, 112), (px, yy), (px+length, yy))




class InfinityCastleArena(Stage):
    """Original five-layer castle. Lanterns remain anchored to their respective layers."""
    id = "infinity_castle"
    name = "Castelo Infinito"
    width = 1280

    def __init__(self):
        import json
        folder = Path(__file__).resolve().parent / "assets" / "stages"
        self.layers = [(part, factor, pygame.image.load(str(folder / f"infinity_{part}.png")))
                       for part, factor in (("sky", .10), ("far", .25), ("mid", .60), ("near", .85), ("ground", 1.0))]
        self.lanterns = json.loads((folder / "infinity_lamps.json").read_text(encoding="utf-8"))
        glow = pygame.image.load(str(folder / "infinity_glow.png"))
        self.glows = {}
        for lamps in self.lanterns.values():
            for _, _, scale in lamps:
                size = max(7, round(41 * scale))
                if size not in self.glows:
                    self.glows[size] = pygame.transform.scale(glow, (size, size))

    def draw(self, surf, cam_x, t):
        cam_x = max(0, min(self.width - INTERNAL_W, cam_x))
        for part, factor, layer in self.layers:
            offset = max(0, min(layer.get_width() - INTERNAL_W, int(cam_x * factor)))
            surf.blit(layer, (-offset, 0))
            # Draw light before subsequent foreground layers, so nearer geometry occludes it.
            for j, (x, y, scale) in enumerate(self.lanterns.get(part, ())):
                size = max(7, round(41 * scale))
                px = x - offset - size // 2
                if px + size < 0 or px >= INTERNAL_W:
                    continue
                glow = self.glows[size]
                glow.set_alpha(round(255 * (.65 + .25 * math.sin(t * 1.7 + j * 2.4))))
                surf.blit(glow, (px, y - size // 2))

class TorneioArena(Stage):
    """World-space tournament disk with independent cosmic parallax."""
    id = "torneio_poder"
    name = "Torneio do Poder"
    width = 1280

    def __init__(self):
        folder = Path(__file__).resolve().parent / "assets" / "stages"
        self.layers = [(factor, pygame.image.load(str(folder / f"torneio_{part}.png")))
                       for part, factor in (("sky", .18), ("far", .25), ("mid", 1.0), ("ground", 1.0))]
        rng = random.Random(541)
        self.motes = [(rng.randrange(800), rng.randrange(15, 190), rng.uniform(0, math.tau)) for _ in range(18)]

    def draw(self, surf, cam_x, t):
        cam_x = max(0, min(self.width - INTERNAL_W, cam_x))
        for i, (factor, layer) in enumerate(self.layers):
            x = max(0, min(layer.get_width() - INTERNAL_W, int(cam_x * factor)))
            surf.blit(layer, (-x, 0))
            if i == 0:
                for xx, yy, phase in self.motes:
                    if math.sin(t * 1.2 + phase) > .45:
                        px = int(xx - cam_x * .18)
                        pygame.draw.line(surf, (174, 220, 161), (px, yy), (px+1, yy))


class PlanetaSemNomeArena(Stage):
    """Arena branca, Super Esferas e cúpula transparente; arte procedural Pygame."""
    id = "planeta_sem_nome"
    name = "Planeta Sem Nome"
    width = 960
    fighter_bounds = (48, 912)

    def __init__(self):
        rng = random.Random(821)
        self.sky = self.layer(.16, lambda s,w: self._sky(s,w,rng))
        self.cliffs = self.layer(.32, lambda s,w: self._cliffs(s,w,rng))
        self.tribunes = self.layer(.75, self._tribunes)
        self.floor = self.layer(1, self._floor)
        self.barrier = pygame.Surface((INTERNAL_W, INTERNAL_H),pygame.SRCALPHA)
        # Glass dome: the distant scenery remains visible through the blue haze.
        for y in range(92,236):
            q=(y-92)/144
            pygame.draw.line(self.barrier,(79,213,244,int(7+105*q**1.85)),(0,y),(INTERNAL_W,y))
        for y,alpha in [(233,65),(234,140),(235,220),(236,190),(237,100)]:
            pygame.draw.line(self.barrier,(30,183,229,alpha),(0,y),(INTERNAL_W,y))
        self.stars = [(rng.randrange(self.sky.get_width()), rng.randrange(12,140), rng.random()*math.tau) for _ in range(38)]

    @staticmethod
    def _star(s,x,y,r):
        pts=[(round(x+math.cos(-math.pi/2+i*math.pi/5)*r*(1 if i%2==0 else .43)),round(y+math.sin(-math.pi/2+i*math.pi/5)*r*(1 if i%2==0 else .43))) for i in range(10)]
        pygame.draw.polygon(s,(146,38,18),pts)
        pygame.draw.polygon(s,(232,58,29),[(x+(xx-x)*.86,y+(yy-y)*.86) for xx,yy in pts])
        pygame.draw.polygon(s,(255,104,35),[pts[0],pts[1],(x,y),pts[9]])

    @classmethod
    def _ball(cls,s,cx,cy,r,n,rng):
        # Soft graduated amber glass, bright rim, curved internal reflections.
        for rr in range(r+7,r,-1):
            q=(rr-r)/7
            pygame.draw.circle(s,(int(164-50*q),int(76-22*q),int(124-18*q)),(cx,cy),rr)
        pygame.draw.circle(s,(255,236,137),(cx,cy),r)
        for rr in range(r-2,0,-1):
            q=1-rr/r
            col=(255,round(119+99*q),round(24+55*q))
            pygame.draw.circle(s,col,(cx-round(r*.18*q),cy-round(r*.18*q)),rr)
        # Streaks in the amber material (bounded to the circle).
        for j in range(16):
            yy=cy-r+8+j*(2*r-16)/16
            half=math.sqrt(max(0,(r-4)**2-(yy-cy)**2)); xx=cx-half*.8
            points=[]
            for k in range(18):
                px=xx+half*1.6*k/17; py=yy+math.sin(k*.32+j)*r*.035
                if (px-cx)**2+(py-cy)**2<(r-5)**2:points.append((round(px),round(py)))
            if len(points)>1:pygame.draw.lines(s,(255,185+j%4*10,55+j%3*12),False,points,1+j%2)
        for rr in range(max(2,r//6),0,-1):
            q=1-rr/max(2,r//6);pygame.draw.circle(s,(255,round(206+49*q),round(100+155*q)),(cx-round(r*.42),cy-round(r*.43)),rr)
        layout={1:[(0,0)],2:[(-.25,-.05),(.25,.05)],3:[(0,-.27),(-.28,.23),(.28,.23)],4:[(-.25,-.26),(.25,-.26),(-.25,.25),(.25,.25)],5:[(-.25,-.29),(.25,-.29),(0,0),(-.25,.29),(.25,.29)],6:[(-.28,-.3),(.28,-.3),(-.28,0),(.28,0),(-.28,.3),(.28,.3)],7:[(0,0)]+[(.43*math.cos(i*math.tau/6),.43*math.sin(i*math.tau/6)) for i in range(6)]}
        for dx,dy in layout[n]:cls._star(s,round(cx+dx*r),round(cy+dy*r),max(6,round(r*.18)))
        pygame.draw.circle(s,(255,224,116),(cx,cy),r,2)

    @classmethod
    def _sky(cls,s,w,rng):
        for y in range(INTERNAL_H):
            q=min(1,y/205);pygame.draw.line(s,(int(25+114*q),int(13+26*q),int(72+96*q)),(0,y),(w,y))
        # Broad mottled nebula with diffuse colored clouds.
        cloud=pygame.Surface((w,INTERNAL_H),pygame.SRCALPHA)
        for i in range(220):
            x=rng.randrange(-80,w+80);y=int(54+37*math.sin(x*.012)+rng.randrange(-48,49));rw=rng.randrange(22,115);rh=rng.randrange(12,44)
            pygame.draw.ellipse(cloud,(rng.randrange(100,190),rng.randrange(56,120),rng.randrange(185,255),rng.randrange(8,31)),(x,y,rw,rh))
        s.blit(cloud,(0,0))
        for _ in range(650):
            x,y=rng.randrange(w),rng.randrange(190);c=rng.choice([(183,158,229),(216,200,255),(135,111,200),(250,232,255)])
            pygame.draw.rect(s,c,(x,y,1,1))
        for cx,cy,r,n in [(180,65,82,2),(365,27,74,4),(25,87,129,1),(w-83,73,135,3)]:cls._ball(s,cx,cy,r,n,rng)

    @staticmethod
    def _cliffs(s,w,rng):
        pygame.draw.rect(s,(102,37,66),(0,183,w,177))
        # Tall crater wall with jagged profile, faceted vertical faces and fissures.
        x=-24
        while x<w:
            z=rng.randrange(18,43); y=round(152-52*math.sin((x/w)*math.pi*.83)+rng.randrange(-14,15)); bottom=238
            p=[(x,bottom),(x+2,y+18),(x+10,y),(x+z-7,y+3),(x+z,y+14),(x+z+6,bottom)]
            pygame.draw.polygon(s,(79,48,80),p)
            pygame.draw.polygon(s,(132,79,106),[(x+2,y+18),(x+10,y),(x+z-7,y+3),(x+z-12,bottom-6),(x+4,bottom)])
            pygame.draw.polygon(s,(103,63,91),[(x+10,y+9),(x+z-12,y+5),(x+z-17,bottom),(x+5,bottom-12)])
            pygame.draw.lines(s,(54,38,63),False,[(x+z-9,y+7),(x+z-13,y+55),(x+z-8,y+85),(x+z-13,bottom)],3)
            pygame.draw.line(s,(170,103,128),(x+10,y),(x+z-7,y+3),2)
            for j in range(3):
                yy=y+20+j*25; pygame.draw.line(s,(153,95,118),(x+5,yy),(x+11,yy-7),1)
            x+=z

    @staticmethod
    def _god_sprite(cid,maxw,maxh,flip=False):
        from characters import load_character
        from sprites import render_pose,character_idle_poses,skeleton,_extent,GY
        data=load_character(cid)
        pose=character_idle_poses(data,1)[0]
        fr=render_pose(data.rig,pose)
        # Crop at the waist in sprite coordinates, retaining the belt but no legs.
        joints=skeleton(pose)
        body_scale=float(pose.get("body_scale",data.rig.get("scale",1.0)))
        dy=GY-_extent(joints)*body_scale if pose["ground"] else GY-36
        waist=round(dy+(joints["hip"][1]+3)*body_scale)
        fr=fr.subsurface((0,0,fr.get_width(),waist)).copy()
        fr=fr.subsurface(fr.get_bounding_rect()).copy()
        q=min(maxw/fr.get_width(),maxh/fr.get_height())
        fr=pygame.transform.scale(fr,(max(1,round(fr.get_width()*q)),max(1,round(fr.get_height()*q))))
        return pygame.transform.flip(fr,True,False) if flip else fr

    @classmethod
    def _tribunes(cls,s,w):
        # Lower stands behind the arena, leaving a view of the crater walls.
        for a,b in [(-30,w//3-12),(w//3+4,2*w//3-4),(2*w//3+12,w+30)]:
            pygame.draw.polygon(s,(80,78,87),[(a,226),(a+15,191),(b-15,191),(b,226)])
            pygame.draw.polygon(s,(220,228,215),[(a,226),(a+15,191),(b-15,191),(b,226)],2)
            for j in range(6):
                y=195+j*5; inset=max(0,15-j*2)
                pygame.draw.rect(s,(151,173,174),(a+inset,y,b-a-2*inset,4));pygame.draw.line(s,(231,239,229),(a+inset,y),(b-inset,y),1)
            pygame.draw.rect(s,(45,93,73),(a,224,b-a,4));pygame.draw.rect(s,(207,208,184),(a,228,b-a,10))
        for x,cy,rx,ry,col,cid in [(w//5,166,34,61,(120,27,54),'champa'),(w//2,161,20,39,(208,230,235),None),(4*w//5,166,34,61,(27,66,147),'bills')]:
            pygame.draw.polygon(s,(112,72,22),[(x-18,234),(x,cy+ry-2),(x+18,234),(x+10,239),(x-10,239)])
            pygame.draw.polygon(s,(239,184,66),[(x-12,231),(x,cy+ry),(x+12,231),(x,236)])
            for r,c in [(0,(94,59,22)),(2,(248,196,72)),(5,(123,79,24)),(7,col)]:pygame.draw.ellipse(s,c,(x-rx+r,cy-ry+r,2*(rx-r),2*(ry-r)))
            pygame.draw.line(s,(255,224,126),(x,cy-ry-14),(x,cy-ry+4),2)
            pygame.draw.polygon(s,(255,209,78),[(x,cy-ry-15),(x-5,cy-ry-3),(x,cy-ry+4),(x+5,cy-ry-3)])
            if cid is None:
                for dx in (-8,0,8):
                    pygame.draw.line(s,(94,131,155),(x+dx,cy-17),(x,cy),1);pygame.draw.line(s,(94,131,155),(x,cy),(x+dx,cy+17),1)
                    for dy in (-17,0,17):pygame.draw.ellipse(s,(94,131,155),(x+dx-3,cy+dy-4,6,8),1)
            else:
                # Actual in-game waist-up portrait, scaled to fit inside the gilded frame.
                fr=cls._god_sprite(cid,2*(rx-10),2*(ry-14),cid=='bills')
                s.blit(fr,(x-fr.get_width()//2,cy-fr.get_height()//2+3))
                pygame.draw.ellipse(s,(251,213,108),(x-rx+5,cy-ry+5,2*(rx-5),2*(ry-5)),1)
            for side in (-1,1):pygame.draw.circle(s,(250,204,83),(x+side*(rx-2),cy),4)

    @staticmethod
    def _floor(s,w):
        top=238;front=360;cx=w//2
        for y in range(top,front):
            q=(y-top)/(front-top);pygame.draw.line(s,(int(211+33*q),int(211+29*q),int(230+19*q)),(0,y),(w,y))
        for y in [top,245,254,265,279,296,318,345,359]:pygame.draw.line(s,(155,152,179),(0,y),(w,y))
        for x in range(-500,w+501,49):
            far=round(cx+(x-cx)*.58);pygame.draw.line(s,(151,156,181),(far,top),(x,front))
        pygame.draw.line(s,(17,56,89),(0,top),(w,top),4)
        pygame.draw.line(s,(81,204,239),(0,top+2),(w,top+2),1)
        # A few subtle seams and scuffs on the tournament tiles.
        rng=random.Random(203)
        for i in range(24):
            x=rng.randrange(w);y=rng.randrange(255,358)
            pygame.draw.lines(s,(187,181,199),False,[(x,y),(x+4,y-2),(x+7,y+1),(x+12,y-1)],1)

    def draw(self,surf,cam_x,t):
        cam_x=max(0,min(self.width-INTERNAL_W,cam_x))
        surf.blit(self.sky,(-int(cam_x*.16),0))
        surf.blit(self.cliffs,(-int(cam_x*.32),0))
        surf.blit(self.tribunes,(-int(cam_x*.75),0))
        surf.blit(self.barrier,(0,0))
        surf.blit(self.floor,(-int(cam_x),0))
        # A faint moving glass reflection above the ring, behind the fighters.
        glass=pygame.Surface((INTERNAL_W,INTERNAL_H),pygame.SRCALPHA)
        for j in range(4):
            x=round((j*187+t*13-cam_x*.12)%(INTERNAL_W+140))-70
            pygame.draw.polygon(glass,(157,234,255,12),[(x,120),(x+8,120),(x+54,234),(x+43,234)])
        surf.blit(glass,(0,0))


class NamekuseiArena(Stage):
    """Namekusei: procedural terrain and parallax, no background textures."""
    id = 'namekusei'
    name = 'Planeta Namekusei'
    width = 1280

    def __init__(self):
        rng = random.Random(4219)
        self.sky = self.layer(.10, lambda s,w: self._sky(s,w,rng))
        self.far = self.layer(.23, lambda s,w: self._far(s,w,rng))
        self.mid = self.layer(.48, lambda s,w: self._mid(s,w,rng))
        self.floor = self.layer(1.0, lambda s,w: self._floor(s,w,rng))
        self.clouds = [(rng.randrange(800),rng.randrange(30,175),rng.randrange(50,125),rng.uniform(2,5)) for _ in range(10)]
        self.motes = [(rng.randrange(1280),rng.randrange(267,313),rng.random()*math.tau) for _ in range(30)]

    @staticmethod
    def _sky(s,w,rng):
        for y in range(INTERNAL_H):
            q=min(1,y/250)
            pygame.draw.line(s,(round(8+150*q),round(117+99*q),round(71+84*q)),(0,y),(w,y))
        cx,cy,r=w-136,116,81
        for rr in range(r+12,r,-1):
            q=(rr-r)/12
            pygame.draw.circle(s,(round(145-30*q),round(201-8*q),round(117-15*q)),(cx,cy),rr)
        pygame.draw.circle(s,(222,230,151),(cx,cy),r)
        for rr in range(r-1,0,-1):
            q=1-rr/r
            pygame.draw.circle(s,(round(218+30*q),round(205+35*q),round(125+45*q)),(cx-round(18*q),cy-round(13*q)),rr)
        for j in range(15):
            y=cy-r+8+j*10
            half=math.sqrt(max(0,(r-3)**2-(y-cy)**2))
            pts=[]
            for k in range(21):
                x=cx+half*(k/10-1)*.93; yy=y+math.sin(k*.45+j*.8)*3
                if (x-cx)**2+(yy-cy)**2<(r-3)**2:pts.append((round(x),round(yy)))
            if len(pts)>1: pygame.draw.lines(s,(212+j%3*9,201+j%4*5,129+j%3*8),False,pts,2)

    @staticmethod
    def _mesa(s,x,y,w,h,rng,far=False):
        base=y+h
        outline=[(x-9,base),(x+5,y+h*.56),(x+15,y+12),(x+w*.27,y),(x+w*.56,y+4),(x+w*.75,y+1),(x+w-7,y+17),(x+w+12,base)]
        col=(130,158,110) if far else (150,124,79)
        dark=(102,134,98) if far else (103,92,62)
        light=(171,184,124) if far else (207,170,105)
        pygame.draw.polygon(s,dark,outline)
        pygame.draw.polygon(s,col,[(x-9,base),(x+5,y+h*.56),(x+15,y+12),(x+w*.27,y),(x+w*.56,y+4),(x+w*.48,base)])
        pygame.draw.polygon(s,light,[(x+15,y+12),(x+w*.27,y),(x+w*.56,y+4),(x+w*.75,y+1),(x+w-7,y+17),(x+w*.43,y+15)])
        for j in range(5):
            yy=y+20+j*max(3,(h-22)//5)
            if yy<base:pygame.draw.lines(s,dark,False,[(x+10,yy),(x+w*.27,yy+3),(x+w*.46,yy-1),(x+w*.7,yy+2),(x+w-2,yy)],1)
        for j in range(5):
            xx=x+18+j*w*.14
            pygame.draw.lines(s,light,False,[(xx,y+18),(xx-5,y+h*.65),(xx+1,base-2)],1)

    @classmethod
    def _far(cls,s,w,rng):
        pygame.draw.rect(s,(91,156,123),(0,231,w,129))
        for x in range(-45,w+90,81):
            h=rng.randrange(36,76);cls._mesa(s,x,243-h,rng.randrange(76,114),h,rng,True)
        pygame.draw.rect(s,(42,137,136),(0,242,w,32))
        for j in range(90):
            x=rng.randrange(w);y=rng.randrange(245,273);pygame.draw.line(s,rng.choice([(78,175,158),(107,192,166),(34,120,125)]),(x,y),(x+rng.randrange(5,23),y),1)

    @staticmethod
    def _tree(s,x,y,sz,rng):
        pygame.draw.polygon(s,(64,100,83),[(x-3,y),(x-2,y-sz*2.05),(x+2,y-sz*2.05),(x+3,y)])
        pygame.draw.line(s,(174,187,126),(x-1,y),(x-1,y-sz*2),1)
        cy=round(y-sz*2.25)
        pygame.draw.circle(s,(17,66,80),(x,cy),sz)
        for j in range(16):
            a=rng.random()*math.tau;rr=rng.random()*sz*.7
            pygame.draw.circle(s,rng.choice([(28,91,113),(41,116,135),(54,139,150),(23,76,100)]),(round(x+math.cos(a)*rr),round(cy+math.sin(a)*rr)),max(2,sz//3))
        pygame.draw.ellipse(s,(73,157,163),(x-sz//2,cy-sz*3//4,sz, max(2,sz//4)))

    @staticmethod
    def _house(s,x,y):
        # Round Namek dwelling: raised shell, green windows, domed cap and landing legs.
        pygame.draw.ellipse(s,(32,88,90),(x-86,y-8,172,15))
        for dx in (-61,61):
            pygame.draw.polygon(s,(52,78,70),[(x+dx-10,y-36),(x+dx+2,y-34),(x+dx+20,y),(x+dx+5,y)])
            pygame.draw.polygon(s,(209,220,175),[(x+dx-6,y-31),(x+dx,y-32),(x+dx+15,y-2),(x+dx+9,y-2)])
        pygame.draw.ellipse(s,(44,77,68),(x-89,y-60,178,54))
        pygame.draw.ellipse(s,(169,194,132),(x-86,y-57,172,46))
        pygame.draw.ellipse(s,(222,232,180),(x-77,y-65,154,39))
        pygame.draw.ellipse(s,(91,133,103),(x-70,y-59,140,19))
        for dx in range(-62,63,25):
            pygame.draw.ellipse(s,(37,79,76),(x+dx-11,y-51,22,16))
            pygame.draw.ellipse(s,(81,140,119),(x+dx-8,y-49,16,11))
            pygame.draw.line(s,(172,217,165),(x+dx-4,y-47),(x+dx+4,y-47))
        for dx in (-57,-35,35,57):
            pygame.draw.ellipse(s,(91,121,77),(x+dx-10,y-35,20,25))
            pygame.draw.ellipse(s,(189,209,130),(x+dx-8,y-34,15,21))
            pygame.draw.ellipse(s,(221,230,163),(x+dx-6,y-32,7,12))
        pygame.draw.ellipse(s,(39,77,71),(x-18,y-35,36,31))
        pygame.draw.ellipse(s,(68,111,92),(x-14,y-32,28,25))
        pygame.draw.rect(s,(209,222,171),(x-17,y-9,34,5))
        pygame.draw.ellipse(s,(55,96,87),(x-23,y-77,46,25))
        pygame.draw.ellipse(s,(180,208,164),(x-19,y-75,38,18))
        pygame.draw.ellipse(s,(233,243,211),(x-13,y-74,21,9))

    @staticmethod
    def _frieza_ship(s,x,y):
        # Freeza's saucer: original procedural art, entirely pygame primitives.
        # Draw back supports first, then the shell and its foreground landing legs.
        def poly(c, pts):
            pygame.draw.polygon(s,c,[(round(x+a),round(y+b)) for a,b in pts])
        def ellipse(c, a,b,w,h,outline=0):
            pygame.draw.ellipse(s,c,(round(x+a),round(y+b),round(w),round(h)),outline)
        def line(c,a,b,w=1):
            pygame.draw.line(s,c,(round(x+a[0]),round(y+a[1])),(round(x+b[0]),round(y+b[1])),w)
        ink=(20,37,48); silver=(149,170,180); white=(239,248,243)
        ellipse((26,77,87),-111,-6,222,15)
        # Far-side landing gear, splayed outward.
        for dx,tip in [(-86,-110),(-48,-62),(48,62),(86,110)]:
            poly(ink,[(dx-8,-48),(dx+8,-48),(tip+4,-30),(tip+2,-7),(tip-4,-7),(tip-6,-29)])
            poly(silver,[(dx-5,-45),(dx+4,-45),(tip+1,-28),(tip-1,-10),(tip-4,-28)])
        # Main lower hull: beveled metallic underside and navy belt.
        ellipse(ink,-111,-83,222,70)
        ellipse((99,125,136),-108,-80,216,65)
        ellipse((169,190,195),-105,-78,210,56)
        ellipse(ink,-109,-86,218,64)
        ellipse((13,43,70),-106,-84,212,59)
        ellipse((29,65,91),-102,-83,204,49)
        # Upper saucer: pale dome with warm ribbed side panels.
        ellipse(ink,-105,-112,210,72)
        ellipse((192,104,58),-102,-110,204,68)
        ellipse((244,156,83),-100,-109,195,62)
        for j in range(9):
            u=j/8
            a=16+u*57
            line((157,75,48),(a,-106+u*7),(a+19-u*8,-45-u*10),1)
            line((255,182,111),(a+2,-106+u*7),(a+21-u*8,-46-u*10),1)
        poly((166,181,190),[(-98,-82),(-87,-97),(-57,-108),(-13,-114),(37,-108),(52,-98),(45,-90),(13,-81),(27,-45),(-31,-43),(-76,-51),(-99,-64)])
        poly(white,[(-99,-83),(-87,-96),(-56,-108),(-12,-115),(27,-111),(45,-103),(49,-97),(44,-91),(31,-85),(12,-82),(22,-51),(-28,-50),(-73,-57),(-97,-68)])
        poly((255,255,251),[(-86,-95),(-55,-108),(-12,-114),(27,-110),(43,-103),(29,-98),(-15,-103),(-56,-102)])
        ellipse((73,98,108),-20,-111,42,15)
        ellipse((244,250,247),-18,-110,38,12)
        line((152,172,176),(-12,-108),(15,-101),1)
        # Three turquoise bubble windows on the front of the upper shell.
        for a,b,ww,hh in [(-91,-96,28,25),(-64,-92,43,39),(-23,-76,30,28)]:
            ellipse(ink,a-2,b-2,ww+4,hh+4)
            ellipse((204,236,229),a-1,b-1,ww+2,hh+2)
            ellipse((24,126,124),a,b,ww,hh)
            ellipse((45,166,167),a+2,b+2,ww-4,hh-5)
            ellipse((130,224,222),a+3,b+2,round(ww*.67),round(hh*.47))
            ellipse((239,255,252),a+5,b+4,max(3,ww//5),max(3,hh//5))
        # Highlight following the curved rim.
        pygame.draw.lines(s,(130,196,219),False,[(x-100,y-67),(x-87,y-55),(x-61,y-45),(x-24,y-40),(x+18,y-39),(x+60,y-46),(x+91,y-58)],2)
        # Alternating golden pods and aqua portholes on the navy belt.
        for a,b,ww,hh in [(-101,-75,11,28),(-83,-60,15,35),(-37,-45,18,34),(9,-43,18,35),(53,-51,17,33),(88,-67,14,31),(103,-79,8,25)]:
            ellipse(ink,a-1,b-1,ww+2,hh+2)
            ellipse((163,142,33),a,b,ww,hh)
            ellipse((245,222,57),a+1,b+1,ww-2,hh-2)
            ellipse((255,248,132),a+2,b+2,max(2,ww//2),round(hh*.72))
            ellipse((255,255,218),a+3,b+3,max(2,ww//4),max(3,hh//5))
        for a,b,r in [(-62,-47,4),(-13,-32,7),(32,-34,7),(74,-48,6),(99,-64,4)]:
            ellipse(ink,a-r-1,b-r-1,2*r+2,2*r+2)
            ellipse((40,146,153),a-r,b-r,2*r,2*r)
            ellipse((145,231,228),a-r+1,b-r+1,max(2,r),max(2,r))
        # Foreground legs: white armored joints and pointed metal feet.
        for a,b,tip in [(-91,-29,-104),(-58,-20,-67),(-15,-13,-16),(30,-15,35),(72,-25,86),(99,-39,113)]:
            poly(ink,[(a-6,b-2),(a+6,b-2),(tip+4,b+11),(tip+2,6),(tip-3,6),(tip-5,b+11)])
            poly(silver,[(a-4,b),(a+4,b),(tip+2,b+11),(tip,4),(tip-3,b+11)])
            poly(white,[(a-4,b),(a+1,b),(tip-1,b+10),(tip-2,2),(tip-4,b+10)])
            poly(ink,[(a-7,b-4),(a+6,b-5),(a+12,b+1),(a+5,b+5),(a-9,b+4),(a-12,b)])
            poly(white,[(a-7,b-2),(a+5,b-3),(a+9,b+1),(a+4,b+3),(a-8,b+2),(a-10,b)])

    @classmethod
    def _mid(cls,s,w,rng):
        for x,h,mw in [(35,63,119),(w//2+65,89,156),(w-90,65,130)]:
            cls._mesa(s,x,270-h,mw,h,rng)
        pygame.draw.polygon(s,(30,103,111),[(0,264),(w*.22,259),(w*.4,268),(w*.65,257),(w,264),(w,310),(0,310)])
        pygame.draw.rect(s,(36,128,128),(0,273,w,32))
        # Slightly farther back: preserve the original procedural drawing and
        # scale its entire silhouette, including landing gear and shadow.
        ship = pygame.Surface((240, 132), pygame.SRCALPHA)
        cls._frieza_ship(ship,120,120)
        ship = pygame.transform.scale(ship,(197,108))
        s.blit(ship,(185-98,262-98))
        cls._house(s,w-110,270)
        for x,y,sz in [(68,274,14),(290,268,16),(w//2,273,12),(w-222,278,17),(w-24,276,12)]:cls._tree(s,x,y,sz,rng)
        for j in range(w*3):
            x=rng.randrange(w);y=rng.randrange(273,305);h=rng.randrange(2,8)
            pygame.draw.line(s,rng.choice([(24,99,115),(37,145,151),(69,169,165),(85,181,174)]),(x,y),(x+rng.randrange(-2,3),y-h))

    @staticmethod
    def _floor(s,w,rng):
        # Broad, unobstructed sandy combat lane, aligned with the game's GROUND_Y.
        edge=[(x,round(294+3*math.sin(x*.029)+2*math.sin(x*.071))) for x in range(0,w+20,20)]
        pygame.draw.polygon(s,(191,184,120),edge+[(w,360),(0,360)])
        for y in range(299,360):
            q=(y-299)/61
            pygame.draw.line(s,(round(204-26*q),round(196-26*q),round(132-22*q)),(0,y),(w,y))
        for j in range(w*2):
            x=rng.randrange(w);y=rng.randrange(302,360);c=rng.choice([(161,158,102),(221,211,151),(186,177,115),(197,188,125)])
            pygame.draw.line(s,c,(x,y),(x+rng.randrange(1,6),y))
        for j in range(90):
            x=rng.randrange(w);y=rng.randrange(305,359);r=rng.randrange(1,4)
            pygame.draw.ellipse(s,(145,143,97),(x,y,r*2+1,r+1));pygame.draw.line(s,(215,204,143),(x,y),(x+r,y))
        # Grass only along the far edge; never covers the feet of fighters.
        for j in range(w*2):
            x=rng.randrange(w);y=round(294+3*math.sin(x*.029)+2*math.sin(x*.071))+rng.randrange(-3,3)
            pygame.draw.line(s,rng.choice([(27,105,117),(38,138,145),(75,177,168)]),(x,y),(x+rng.randrange(-2,3),y-rng.randrange(2,7)))

    def draw(self,surf,cam_x,t):
        cam_x=max(0,min(self.width-INTERNAL_W,cam_x))
        surf.blit(self.sky,(-int(cam_x*.10),0))
        clouds=pygame.Surface((INTERNAL_W,INTERNAL_H),pygame.SRCALPHA)
        for bx,by,cw,sp in self.clouds:
            x=round((bx+t*sp-cam_x*.13)%(INTERNAL_W+250))-125
            for dx,dy,rw,rh in [(0,0,cw,12),(cw//5,-7,cw*2//3,18),(-cw//5,6,cw*3//4,9)]:
                pygame.draw.ellipse(clouds,(210,244,197,80),(x+dx,by+dy,rw,rh))
        surf.blit(clouds,(0,0))
        surf.blit(self.far,(-int(cam_x*.23),0))
        surf.blit(self.mid,(-int(cam_x*.48),0))
        surf.blit(self.floor,(-int(cam_x),0))
        for x,y,phase in self.motes:
            xx=round(x-cam_x+math.sin(t*.7+phase)*8); yy=round(y+math.sin(t+phase)*3)
            pygame.draw.rect(surf,(223,225,160),(xx,yy,1,1))


class CellGamesArena(Stage):
    """Arena do Cell: palco de mármore e quatro obeliscos, desenhados em Pygame."""
    id = 'torneio_cell'
    name = 'Torneio do Cell'
    width = 960
    # At GROUND_Y the platform covers x=37..923; allow room for the sprite's feet.
    fighter_bounds = (64, 896)

    def __init__(self):
        rng = random.Random(1993)
        self.sky = ui.gradient(INTERNAL_W, INTERNAL_H, (15,146,203), (190,243,221))
        self.clouds = [(rng.randrange(850),rng.randrange(12,116),rng.randrange(38,112),rng.uniform(2,5)) for _ in range(13)]
        self.far = self.layer(.20, self._hills)
        self.mid = self.layer(.52, self._land)
        self.floor = self.layer(1.0, self._platform)

    def _hills(self,s,w):
        rng = random.Random(113)
        for base, step, palette, height in [(189,55,((104,170,181),(119,187,184)),57),(217,75,((49,131,112),(63,155,115)),85),(238,69,((71,161,96),(91,185,108)),61)]:
            for x in range(-80,w+80,step):
                peak = base-rng.randrange(height//2,height)
                p=[(x-35,base),(x-13,peak+32),(x+1,peak+20),(x+12,peak+11),(x+step//3,peak+4),(x+step//2,peak),(x+step*2//3,peak+5),(x+step-5,peak+18),(x+step+12,peak+29),(x+step+42,base)]
                pygame.draw.polygon(s,palette[0],p)
                pygame.draw.polygon(s,palette[1],p[:6]+[(x+step//2+9,peak+27),(x+step//2+15,base)])
                for j in range(4):
                    xx=x+5+j*step//5; yy=peak+28+j*4
                    if yy<base-6:pygame.draw.line(s,palette[0],(xx,yy),(xx-8,yy+9),2)
        pygame.draw.rect(s,(102,186,105),(0,209,w,151))
        for y in range(211,285):
            q=(y-211)/74
            pygame.draw.line(s,(round(102+52*q),round(186+23*q),round(105-13*q)),(0,y),(w,y))
        # Pale winding trail across the grass toward the arena.
        pts=[(w*.56,210),(w*.58,218),(w*.57,225),(w*.53,235),(w*.48,246),(w*.47,262),(w*.54,285)]
        for i in range(len(pts)-1):
            a,b=pts[i:i+2]; thick=3+i*4
            pygame.draw.polygon(s,(211,224,165),[(a[0]-thick/2,a[1]),(a[0]+thick/2,a[1]),(b[0]+(thick+4)/2,b[1]),(b[0]-(thick+4)/2,b[1])])
        for _ in range(390):
            x=rng.randrange(w);y=rng.randrange(216,283)
            pygame.draw.line(s,rng.choice([(87,170,86),(128,196,99),(157,214,112)]),(x,y),(x+rng.randrange(2,12),y))

    def _land(self,s,w):
        rng=random.Random(811)
        # Layered tan mesas, green flat tops and deep vertical strata.
        for x,b,mw,mh in [(-70,216,132,55),(35,215,150,105),(w-142,224,178,76),(w-28,226,104,48)]:
            top=b-mh
            rim=[(x, b),(x+9,top+14),(x+23,top+4),(x+mw*.37,top),(x+mw*.76,top+2),(x+mw-13,top+9),(x+mw,b)]
            pygame.draw.polygon(s,(171,137,85),rim)
            for j in range(11):
                xx=x+12+j*(mw-24)/11; yy=top+9+rng.randrange(0,9); bb=b-rng.randrange(0,7); z=rng.randrange(5,12)
                pygame.draw.polygon(s,rng.choice([(204,172,111),(238,212,153),(139,112,75),(186,151,96)]),[(xx,yy),(xx+z,yy-4),(xx+z-5,yy+mh*.46),(xx+z+3,bb),(xx-3,bb),(xx+2,yy+mh*.55)])
            pygame.draw.polygon(s,(80,155,64),[rim[1],rim[2],rim[3],rim[4],rim[5],(x+mw-10,top+16),(x+mw*.75,top+12),(x+mw*.35,top+10),(x+11,top+20)])
            pygame.draw.line(s,(146,200,89),rim[2],rim[4],3)
            for j in range(35):
                xx=x+rng.randrange(17,mw-14); yy=top+rng.randrange(19,mh-4)
                # Tiny discontinuities in the rock face, away from the sides.
                if x+24<xx<x+mw-24:
                    pygame.draw.line(s,rng.choice([(158,127,83),(218,190,132)]),(xx,yy),(xx+1,yy+rng.randrange(2,7)))
        # Dry grass edging and ochre dirt behind the ring.
        edge=[(x,252+int(5*math.sin(x*.042))+rng.randrange(-3,4)) for x in range(0,w+16,16)]
        pygame.draw.polygon(s,(209,190,126),edge+[(w,360),(0,360)])
        for _ in range(530):
            x=rng.randrange(w);y=rng.randrange(255,360);c=rng.choice([(185,160,99),(228,212,147),(162,152,88),(131,179,83)])
            pygame.draw.line(s,c,(x,y),(x+rng.randrange(2,10),y+rng.choice([-1,0,0,1])))

    def _obelisk(self,s,x,y,h,half):
        # Polished tapered stone spire on stepped circular pedestal.
        pygame.draw.ellipse(s,(71,103,121),(x-half-7,y-3,(half+7)*2,8))
        for dy,ww,hh in [(0,half+5,7),(-6,half+2,8),(-13,half-1,9)]:
            pygame.draw.rect(s,(128,155,180),(x-ww,y+dy-hh,ww*2,hh))
            pygame.draw.ellipse(s,(205,223,232),(x-ww,y+dy-hh-3,ww*2,6))
            pygame.draw.line(s,(239,249,249),(x-ww+3,y+dy-hh),(x+ww-3,y+dy-hh),1)
        base=y-22; tip=y-h
        p=[(x,tip),(x-half,base-6),(x-half+3,base),(x+half-3,base),(x+half,base-6)]
        pygame.draw.polygon(s,(121,157,192),p)
        pygame.draw.polygon(s,(213,232,245),[(x,tip),(x-half,base-6),(x-3,base),(x+2,base-8)])
        pygame.draw.polygon(s,(72,109,154),[(x,tip),(x+half,base-6),(x+half-3,base),(x+2,base-8)])
        pygame.draw.line(s,(247,253,255),(x,tip+3),(x-half+4,base-8),2)
        pygame.draw.lines(s,(66,102,148),False,p,1)

    def _platform(self,s,w):
        # Back corners are behind combat; front corners outside fighter bounds.
        back=244; front=341; inset=176
        pygame.draw.polygon(s,(138,158,168),[(inset-15,back+4),(w-inset+15,back+4),(w+2,front+17),(-2,front+17)])
        pygame.draw.polygon(s,(75,103,130),[(0,front),(w,front),(w,front+12),(0,front+12)])
        for x in range(0,w,32):
            pygame.draw.rect(s,(91,122,151) if x%64 else (110,142,170),(x,front+2,30,8))
        pygame.draw.line(s,(218,238,245),(0,front+13),(w,front+13),2)
        # Wide perspective-correct white-blue tiles. Fighter feet land at y=316.
        rng=random.Random(1204)
        rows=[0,.07,.15,.24,.34,.46,.59,.74,.91,1]
        cols=32
        def pos(c,r):
            return (round(inset*(1-r)+(w-2*inset*(1-r))*c/cols),round(back+(front-back)*r))
        for i in range(len(rows)-1):
            r0,r1=rows[i:i+2]
            for j in range(cols):
                k=rng.randrange(-5,6); color=(224+k,235+k,241+k)
                pygame.draw.polygon(s,color,[pos(j,r0),pos(j+1,r0),pos(j+1,r1),pos(j,r1)])
        for r in rows:pygame.draw.line(s,(146,170,190),pos(0,r),pos(cols,r))
        for j in range(cols+1):pygame.draw.line(s,(151,174,194),pos(j,0),pos(j,1))
        pygame.draw.line(s,(250,255,255),pos(0,0),pos(cols,0),2)
        pygame.draw.line(s,(220,241,249),(0,front),(w,front),2)
        for x in (inset,w-inset):self._obelisk(s,x,back+3,181,9)
        for x in (15,w-15):self._obelisk(s,x,front+10,290,15)

    def draw(self,surf,cam_x,t):
        cam_x=max(0,min(self.width-INTERNAL_W,cam_x))
        surf.blit(self.sky,(0,0))
        clouds=pygame.Surface((INTERNAL_W,INTERNAL_H),pygame.SRCALPHA)
        for bx,by,cw,sp in self.clouds:
            x=round((bx+t*sp-cam_x*.1)%850)-100
            for dx,dy,ww,hh in [(0,0,cw,10),(cw//4,-5,cw//2,12),(-cw//6,4,cw*2//3,6)]:
                pygame.draw.ellipse(clouds,(235,255,255,160),(x+dx,by+dy,ww,hh))
        surf.blit(clouds,(0,0))
        surf.blit(self.far,(-int(cam_x*.20),0))
        surf.blit(self.mid,(-int(cam_x*.52),0))
        surf.blit(self.floor,(-int(cam_x),0))


class MartialArtsArena(Stage):
    """Torneio de Artes Marciais: arquitetura e piso procedurais em Pygame."""
    id = 'torneio_artes_marciais'
    name = 'Torneio de Artes Marciais'
    width = 960
    fighter_bounds = (48, 912)

    def __init__(self):
        self.sky = ui.gradient(INTERNAL_W, INTERNAL_H, (10,67,125), (126,224,237))
        self.far = self.layer(.15, self._city)
        self.mid = self.layer(.36, self._temple)
        self.floor = self.layer(1., self._tiles)

    def _city(self,s,w):
        d=pygame.draw; r=random.Random(44)
        for x,y,ww in [(15,36,104),(240,26,128),(480,40,92),(650,31,110)]:
            for j in range(9):
                a=r.randrange(14,39); b=r.randrange(13,29)
                d.ellipse(s,(222,248,245),(x+r.randrange(ww),y+r.randrange(30),a,b))
        for x in range(-20,w+30,53):
            h=r.randrange(54,118); y=213-h
            d.rect(s,(92,155,176),(x,y,36,h));d.polygon(s,(61,121,156),[(x+36,y),(x+48,y-7),(x+48,213),(x+36,213)])
            for yy in range(y+7,213,8):d.line(s,(122,181,195),(x+4,yy),(x+31,yy))
        d.rect(s,(76,153,88),(0,205,w,155))

    def _roof(self,s,cx,top,bottom,half):
        d=pygame.draw; r=random.Random(half)
        def edges(q):return half*(.56+.44*q*q)
        for y in range(top,bottom+1):
            q=(y-top)/max(1,bottom-top); a=edges(q)
            c=(round(197-62*q),round(153-61*q),round(65-32*q))
            d.line(s,c,(cx-a,y),(cx+a,y))
        for j in range(165):
            q=r.random(); y=top+q*(bottom-top); a=edges(q); x=cx+r.uniform(-.96,.96)*a; q2=min(1,q+r.uniform(.07,.32)); y2=top+q2*(bottom-top); x2=cx+(x-cx)*edges(q2)/a
            d.line(s,r.choice([(228,184,85),(169,114,40),(239,199,110),(130,86,36)]),(x,y),(x2,y2))
        d.line(s,(67,54,40),(cx-half,bottom),(cx+half,bottom),5)
        d.line(s,(236,199,109),(cx-edges(0),top),(cx+edges(0),top),2)

    def _temple(self,s,w):
        d=pygame.draw; r=random.Random(180); c=w//2
        # Curved festival sails behind the building.
        for side in (-1,1):
            for i,(col,shade) in enumerate([((217,53,63),(171,34,48)),((244,163,37),(205,117,27)),((123,76,182),(82,49,145))]):
                x=c+side*(132+75*i); y=1+49*i
                pts=[(x,y),(x+side*35,y+26),(x+side*62,y+63),(x+side*76,190),(x+side*19,202),(x+side*4,104)]
                d.polygon(s,shade,pts);d.polygon(s,col,pts[:3]+[(x+side*52,178),(x+side*19,184),(x+side*4,104)])
            x=c+side*294
            d.polygon(s,(117,101,62),[(x-5,218),(x+5,218),(x+side*12,102),(x+side*5,102)])
            for j in range(8):
                a=math.pi+j*math.pi/7; xx=x+side*8; yy=104; ex=xx+math.cos(a)*53; ey=yy+math.sin(a)*37
                d.polygon(s,(21,113,75),[(xx,yy),(xx+math.cos(a-.22)*35,yy+math.sin(a-.22)*30),(ex,ey+9),(xx+math.cos(a+.18)*33,yy+math.sin(a+.18)*30)])
                d.line(s,(71,173,92),(xx,yy),(ex,ey+9),2)
        d.rect(s,(211,221,185),(c-248,140,496,85));d.rect(s,(155,163,136),(c-248,140,496,7))
        for x in range(c-226,c+230,49):
            d.rect(s,(101,65,46),(x,152,6,72));d.rect(s,(45,82,78),(x+10,172,28,20));d.line(s,(126,166,152),(x+12,175),(x+35,175),2)
        d.rect(s,(236,223,177),(c-43,40,86,63));d.rect(s,(105,71,47),(c-42,45,7,55));d.rect(s,(105,71,47),(c+35,45,7,55))
        self._roof(s,c,13,48,65);d.circle(s,(227,211,160),(c,12),5);d.line(s,(100,96,73),(c,0),(c,12),3)
        self._roof(s,c,79,154,268)
        # Entrance canopy and doors.
        d.rect(s,(234,213,168),(c-57,168,114,78));d.rect(s,(91,59,42),(c-45,171,90,75));d.rect(s,(36,44,44),(c-28,183,56,63));d.ellipse(s,(36,44,44),(c-28,172,56,36))
        self._roof(s,c,135,177,73)
        for dx in (-52,46):d.rect(s,(229,211,166),(c+dx,177,7,67))
        # Tournament plaque. Hand-painted stylized brush marks.
        d.rect(s,(79,42,30),(c-100,74,200,30));d.rect(s,(185,106,44),(c-97,76,194,25));d.rect(s,(249,235,196),(c-92,79,184,19))
        glyphs=[[(2,2,18,2),(10,2,10,8),(1,8,19,8),(10,8,3,17),(10,8,18,17)],[(2,3,19,3),(4,7,17,7),(1,13,19,13),(10,3,10,16)],[(1,9,19,9)],[(2,2,10,2),(2,7,11,7),(6,7,6,16),(1,16,12,14),(13,1,14,11),(14,11,19,16),(17,2,19,5)],[(2,2,6,6),(2,8,6,8),(6,8,6,15),(2,16,19,17),(9,4,18,4),(12,1,15,1),(10,7,17,7),(10,7,10,14),(17,7,17,14),(10,10,17,10),(10,14,17,14)],[(1,7,10,1),(10,1,19,7),(5,7,15,7),(2,10,18,10),(8,10,4,16),(4,16,17,15),(14,12,18,17)]]
        for j,g in enumerate(glyphs):
            for x1,y1,x2,y2 in g:d.line(s,(35,35,30),(c-79+j*27+x1,79+y1),(c-79+j*27+x2,79+y2),2)
        for side in (-1,1):
            for i in range(8):
                x=c+side*(77+i*25); y=205+r.randrange(-5,5)
                for dx,dy,rr in [(-9,2,11),(0,-7,16),(11,1,12)]:
                    d.circle(s,(30,122,77),(x+dx,y+dy),rr);d.circle(s,(52,159,93),(x+dx-2,y+dy-3),max(3,rr-5))
            x=c- w//2 if side<0 else c+55; ww=w//2-55
            d.rect(s,(230,211,158),(x,213,ww,31));d.rect(s,(197,112,42),(x+5,218,ww-10,17));d.line(s,(249,232,181),(x,213),(x+ww,213),4)
        d.polygon(s,(186,196,174),[(c-25,243),(c+25,243),(c+49,285),(c-49,285)])
        for i in range(400):
            x=r.randrange(w);y=r.randrange(245,281)
            if abs(x-c)>48:d.line(s,r.choice([(61,145,68),(111,187,88),(153,203,103)]),(x,y),(x+3,y-1))

    def _tiles(self,s,w):
        d=pygame.draw;r=random.Random(21); back=268;front=349
        rows=[0,.09,.20,.34,.51,.72,1];cols=30
        def pos(j,q):return (round(w/2+(j/cols-.5)*(w+280*q)),round(back+(front-back)*q))
        for i in range(len(rows)-1):
            a,b=rows[i:i+2]
            for j in range(cols):
                k=r.randrange(-8,9);d.polygon(s,(209+k,218+k,204+k),[pos(j,a),pos(j+1,a),pos(j+1,b),pos(j,b)])
        for q in rows:d.line(s,(143,158,147),pos(0,q),pos(cols,q))
        for j in range(cols+1):d.line(s,(143,158,147),pos(j,0),pos(j,1))
        d.rect(s,(161,48,46),(0,349,w,4));d.rect(s,(34,66,110),(0,353,w,7))

    def draw(self,surf,cam_x,t):
        cam_x=max(0,min(self.width-INTERNAL_W,cam_x));surf.blit(self.sky,(0,0));surf.blit(self.far,(-int(cam_x*.15),0));surf.blit(self.mid,(-int(cam_x*.36),0));surf.blit(self.floor,(-int(cam_x),0))


class WestCityDestroyed(Stage):
    """West City em ruínas, construída em camadas procedurais."""
    id = 'west_city_destruida'
    name = 'West City (Destruída)'
    width = 1120
    fighter_bounds = (40, 1080)

    def __init__(self):
        self.sky = ui.gradient(INTERNAL_W, INTERNAL_H, (56,119,145), (176,199,191))
        self.far = self.layer(.20, self._skyline)
        self.mid = self.layer(.45, self._ruins)
        self.floor = self.layer(1., self._plaza)
        self.fire_x = (280, 384, 484)

    def _skyline(self,s,w):
        d=pygame.draw;r=random.Random(70)
        # Futuristic cylindrical towers, domes and damaged window bands.
        for x in range(-25,w+50,44):
            h=r.randrange(60,143);y=237-h;ww=r.randrange(27,46)
            d.rect(s,(83,112,123),(x,y,ww,h))
            for yy in range(y+7,235,12):
                d.line(s,(55,77,92),(x+2,yy),(x+ww-2,yy),3)
        for x,y,ww in [(130,16,62),(240,47,79),(335,2,55),(465,62,78),(605,27,61),(720,52,65)]:
            d.rect(s,(42,62,78),(x,y+18,ww,232-y));d.ellipse(s,(75,102,116),(x,y,ww,37))
            d.rect(s,(93,125,137),(x+6,y+18,ww//3,220-y))
            d.rect(s,(29,47,66),(x+ww-16,y+18,16,225-y))
            for yy in range(y+25,236,15):
                d.rect(s,(117,146,151),(x+2,yy,ww-4,4))
                for xx in range(x+5,x+ww-5,11):
                    d.rect(s,r.choice([(20,38,54),(44,68,84),(127,156,163)]),(xx,yy+5,7,7))
            for j in range(8):
                xx=x+r.randrange(ww);yy=r.randrange(y+15,200);a=r.randrange(4,17)
                d.polygon(s,(31,39,48),[(xx,yy),(xx+a,yy+5),(xx+a-3,yy+14),(xx-5,yy+9)])
        # Capsule tower and golden dome.
        d.rect(s,(67,86,103),(360,27,17,201));d.ellipse(s,(39,62,81),(336,-12,65,56));d.ellipse(s,(98,128,139),(339,-12,59,32))
        for x in range(342,393,11):d.rect(s,(28,48,64),(x,8,8,8))
        d.ellipse(s,(159,135,94),(465,49,78,40));d.ellipse(s,(200,173,112),(471,51,64,24))
        d.rect(s,(59,75,82),(0,223,w,37))
        for _ in range(38):
            x=r.randrange(w);y=r.randrange(180,228);d.polygon(s,(45,54,64),[(x,y),(x+r.randrange(10,45),y-10),(x+32,239),(x-12,239)])

    def _slab(self,s,r,x,y,a,b):
        d=pygame.draw
        pts=[(x-a,y-b//3),(x-a//2,y-b),(x+a//2,y-b+r.randint(-3,5)),(x+a,y-b//4),(x+a//2,y),(x-a//2,y+2)]
        base=r.choice([(142,143,140),(177,172,160),(117,122,132),(194,184,169),(149,140,137),(99,112,128)])
        dark=tuple(max(0,v-45) for v in base);light=tuple(min(255,v+30) for v in base)
        d.polygon(s,(44,48,54),[(u+1,v+2) for u,v in pts]);d.polygon(s,base,pts)
        d.polygon(s,light,pts[:4]);d.polygon(s,dark,[pts[3],pts[4],pts[5],pts[0],(x,y-b//4)])
        d.lines(s,(62,65,69),True,pts,1)
        if a>12:d.lines(s,(79,79,79),False,[(x-a//2,y-b),(x-2,y-b//2),(x-4,y-b//3),(x+5,y)],1)

    def _ruins(self,s,w):
        d=pygame.draw;r=random.Random(381)
        # Jagged shells frame a collapsed central street.
        for cx,side in [(110,1),(w-110,-1),(w//2-130,1),(w//2+150,-1)]:
            a=88 if cx<125 or cx>w-125 else 48
            top=-28 if a==88 else 100
            pts=[(cx-a,246),(cx-a,top+12),(cx-a//2,top-4),(cx,top+19),(cx+a//3,top+7),(cx+a//2,top+65),(cx+a,top+91),(cx+a+15,246)]
            d.polygon(s,(66,73,83),pts)
            d.polygon(s,(120,124,126),pts[:5]+[(cx+side*10,196),(cx-a,246)])
            for yy in range(max(15,top+20),220,29):
                for xx in range(cx-a+10,cx+a//2,24):
                    if r.random()<.8:d.polygon(s,(28,39,50),[(xx,yy),(xx+17,yy-2),(xx+14,yy+15),(xx-2,yy+13)])
                d.line(s,(165,160,150),(cx-a,yy+19),(cx+a//2,yy+17),3)
            for j in range(19):
                x=cx+r.randint(-a,a//2);y=r.randint(max(0,top+10),220);d.lines(s,(47,53,62),False,[(x,y),(x+9,y+8),(x+4,y+18),(x+17,y+27)],2)
                if j%4==0:d.line(s,(68,55,48),(x,y),(x+r.randint(-26,22),y-23),2)
        # Dense rubble, larger at the margins and lower toward the middle.
        d.rect(s,(63,69,75),(0,229,w,38))
        for row in range(6):
            for _ in range(30):
                x=r.randrange(-15,w+15); edge=abs(x-w/2)/(w/2);y=164+row*17+r.randint(-12,12)
                if row<3 and r.random()>edge**1.3:continue
                a=r.randint(9,30) if row<5 else r.randint(5,17);b=r.randint(8,30)
                self._slab(s,r,x,y,a,b)
        for _ in range(36):
            x=r.randrange(w);y=r.randrange(229,267);d.line(s,(55,45,42),(x,y),(x+r.randint(-18,18),y-r.randint(6,20)),2)
        for _ in range(50):self._slab(s,r,r.randrange(w),r.randrange(253,275),r.randrange(3,10),r.randrange(3,10))

    def _plaza(self,s,w):
        d=pygame.draw;r=random.Random(908)
        rows=[0,.08,.19,.34,.52,.74,1];cols=34;back=266;front=360
        def pos(j,q):return (round(w/2+(j/cols-.5)*(w+350*q)),round(back+(front-back)*q))
        for i in range(len(rows)-1):
            a,b=rows[i:i+2]
            for j in range(cols):
                k=r.randint(-9,9);d.polygon(s,(213+k,204+k,181+k),[pos(j,a),pos(j+1,a),pos(j+1,b),pos(j,b)])
        for q in rows:d.line(s,(148,141,130),pos(0,q),pos(cols,q))
        for j in range(cols+1):d.line(s,(148,141,130),pos(j,0),pos(j,1))
        for _ in range(70):
            x=r.randrange(w);y=r.randrange(269,357);a=r.randint(2,9)
            d.lines(s,(153,146,130),False,[(x,y),(x+a,y+2),(x+a+3,y-2),(x+a*2,y+1)])
        for _ in range(24):self._slab(s,r,r.randrange(w),r.randrange(267,280),r.randrange(3,7),r.randrange(2,5))

    def draw(self,surf,cam_x,t):
        cam_x=max(0,min(self.width-INTERNAL_W,cam_x));surf.blit(self.sky,(0,0));surf.blit(self.far,(-int(cam_x*.20),0))
        # Drifting smoke and layered flames, behind the foreground rubble.
        d=pygame.draw;sm=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
        for i in range(45):
            q=(i*.147+t*.10)%1;x=round(385-cam_x*.45+math.sin(i*3.4+q*4)*70+q*32);y=round(225-q*204);rad=round(12+q*31)
            d.ellipse(sm,(35,36,43,round(75*(1-q)+12)),(x-rad,y-rad,rad*2,rad*2))
        surf.blit(sm,(0,0));fire=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
        for base in self.fire_x:
            x=base-cam_x*.45
            for j in range(9):
                xx=x+(j-4)*9;h=25+43*math.sin(j*2.14+t*6+base)**2
                for k,col in enumerate([(140,39,18,220),(238,79,22,245),(255,164,37,255),(255,229,119,255)]):
                    a=12-k*2;hh=h*(1-k*.18);y=246
                    d.polygon(fire,col,[(xx-a,y),(xx-a,y-hh*.36),(xx+math.sin(j+t*7)*9,y-hh),(xx+a*.55,y-hh*.45),(xx+a,y)])
        surf.blit(fire,(0,0));surf.blit(self.mid,(-int(cam_x*.45),0));surf.blit(self.floor,(-int(cam_x),0))
        # Small visible fires among the closest broken slabs.
        for j in range(6):
            x=round(330+j*15-cam_x*.45);y=266;h=8+round(11*math.sin(t*7+j)**2)
            d.polygon(surf,(231,87,30),[(x-6,y),(x-4,y-h//2),(x+2,y-h),(x+7,y)])
            d.polygon(surf,(255,220,103),[(x-3,y),(x+1,y-h//2),(x+3,y)])


class UchihaHideout(Stage):
    """Stone chamber inspired by the Uchiha hideout; no background bitmap."""
    id = 'esconderijo_uchiha'
    name = 'Esconderijo Uchiha'
    width = 960
    fighter_bounds = (40, 920)

    def __init__(self):
        self.wall = self.layer(.56, self._wall)
        self.floor = self.layer(1., self._floor)
        self.throne = self.layer(.56, self._throne)

    @staticmethod
    def _shade(c, k):
        return tuple(max(0,min(255, v+k)) for v in c)

    def _fracture(self,s,r,x,y,length,angle,depth=3):
        d=pygame.draw; pts=[(x,y)]
        for i in range(5):
            angle += r.uniform(-.52,.52)
            x+=math.cos(angle)*length/5; y+=math.sin(angle)*length/5
            pts.append((round(x),round(y)))
        d.lines(s,(95,107,126),False,[(a+1,b+1) for a,b in pts],1)
        d.lines(s,(41,48,61),False,pts,2 if depth>=3 else 1)
        if depth>0:
            for idx in (2,4):
                a,b=pts[idx]; self._fracture(s,r,a,b,length*r.uniform(.34,.55),angle+r.choice((-1,1))*r.uniform(.5,1.25),depth-1)

    def _impact(self,s,r,cx,cy,rad):
        d=pygame.draw; n=13; outer=[]; inner=[]
        for i in range(n):
            a=i*math.tau/n; q=r.uniform(.72,1.15)
            outer.append((cx+math.cos(a)*rad*q,cy+math.sin(a)*rad*q*.88))
            inner.append((cx+math.cos(a)*rad*.57*q,cy+math.sin(a)*rad*.51*q))
        d.polygon(s,(47,54,67),outer)
        for i in range(n):
            j=(i+1)%n; d.polygon(s,r.choice([(76,87,104),(88,99,117),(59,69,84),(103,114,132)]),[outer[i],outer[j],inner[j],inner[i]])
            x,y=outer[i]; self._fracture(s,r,x,y,r.uniform(25,rad*2.2),math.atan2(y-cy,x-cx),2)
        d.polygon(s,(39,46,58),inner)
        for i in range(14):
            x=cx+r.uniform(-rad*.44,rad*.44); y=cy+r.uniform(-rad*.38,rad*.38); a=r.randint(4,12)
            pts=[(x-a,y+3),(x-a*.3,y-a),(x+a*.75,y-a*.5),(x+a,y+4),(x,y+a)]
            d.polygon(s,r.choice([(64,73,89),(79,88,103),(95,104,119)]),pts);d.lines(s,(47,55,68),True,pts,1)

    def _tomoe(self,s,x,y,r,rot):
        d=pygame.draw; col=(49,53,58)
        def p(a,b):return (round(x+(a*math.cos(rot)-b*math.sin(rot))*r),round(y+(a*math.sin(rot)+b*math.cos(rot))*r))
        d.circle(s,col,(round(x),round(y)),round(r))
        pts=[p(-.82,.46),p(-.38,.93),p(.37,1.05),p(1.09,.79),p(1.56,.24),p(1.68,-.17),p(1.12,.05),p(.78,-.02),p(.55,-.42)]
        d.polygon(s,col,pts)
        spiral=[]
        for i in range(46):
            t=i/45; a=1.0+t*math.tau*1.32; rr=.74*(1-t)+.06
            spiral.append(p(math.cos(a)*rr,math.sin(a)*rr))
        d.lines(s,(99,105,105),False,spiral,1)

    def _wall(self,s,w):
        d=pygame.draw;r=random.Random(176);c=w//2
        # Large cold stone panels, softened by a central pool of light.
        for y in range(360):
            q=min(1,y/260); base=(64+round(18*q),72+round(19*q),88+round(21*q))
            d.line(s,base,(0,y),(w,y))
        for x in range(-12,w+1,12):
            k=round(13*(1-min(1,abs(x-c)/(w*.5))))
            for y in range(0,245,8):
                q=y/260; col=(64+round(18*q)+k,72+round(19*q)+k,88+round(21*q)+k)
                d.rect(s,col,(x,y,12,8))
        for x in (c-282,c-126,c+126,c+282):
            d.line(s,(49,56,70),(x,0),(x,241),2);d.line(s,(101,110,125),(x+2,0),(x+2,241))
        for _ in range(1200):
            x=r.randrange(w);y=r.randrange(240);v=r.randrange(71,100);ln=r.randrange(1,7)
            d.line(s,(v,v+8,v+19),(x,y),(x+ln,y))
        d.rect(s,(43,49,60),(c-125,-8,250,180));d.rect(s,(73,81,83),(c-120,-8,240,173));d.rect(s,(101,109,103),(c-115,-8,230,166))
        for y in range(0,158,2):
            k=round(8*math.sin(y*.033));d.line(s,(100+k,108+k,103+k),(c-115,y),(c+115,y),2)
        for x,y,a in [(c-81,34,0),(c+82,34,math.pi),(c-80,119,-.55),(c,119,-1.15),(c+80,119,2.6)]:self._tomoe(s,x,y,32,a)
        d.ellipse(s,(47,53,57),(c-28,9,56,66),2)
        # Stylised central kanji brush motif, painted into the stone panel.
        ink=(43,49,53)
        for pts,ww in [([(-14,-22),(-5,-13),(-12,-2),(-4,9),(-14,22)],3),([(-16,-4),(-4,-6),(-16,7)],4),([(0,-23),(13,-20),(2,-10),(14,-11)],4),([(5,-20),(4,19)],5),([(0,0),(13,17)],4),([(2,8),(-1,23)],3),([(14,-11),(10,3),(16,10)],3)]:
            d.lines(s,ink,False,[(c+a,42+b) for a,b in pts],ww)
        self._impact(s,r,c-151,157,42);self._impact(s,r,c+135,64,19);self._impact(s,r,c+205,150,13)
        for x,y,a,l in [(c-250,3,1.05,92),(c+280,8,2.2,73),(c-75,0,2.6,35),(c+62,163,-.7,27),(c-322,90,.8,55)]:self._fracture(s,r,x,y,l,a,2)
        d.rect(s,(46,53,67),(0,239,w,4));d.rect(s,(96,106,123),(0,243,w,3))
        # Low debris at the damaged wall base.
        for i in range(34):
            x=c-151+r.randrange(-48,51);y=202+r.randrange(-5,20);a=r.randrange(3,10)
            d.polygon(s,r.choice([(80,91,108),(61,72,87),(105,115,131)]),[(x-a,y),(x-2,y-a),(x+a,y-a//3),(x+a//2,y+3)])

    def _floor(self,s,w):
        d=pygame.draw;r=random.Random(81);back=246;front=360;cols=12;rows=(0,.19,.43,.72,1)
        def pt(j,q):return (round(w/2+(j/cols-.5)*(w+420*q)),round(back+(front-back)*q))
        for i in range(len(rows)-1):
            a,b=rows[i:i+2]
            for j in range(cols):
                k=r.randint(-7,9)+i*3
                d.polygon(s,(112+k,125+k,149+k),[pt(j,a),pt(j+1,a),pt(j+1,b),pt(j,b)])
        for q in rows:
            a,b=pt(0,q),pt(cols,q);d.line(s,(65,77,98),a,b,2);d.line(s,(142,154,177),(a[0],a[1]+2),(b[0],b[1]+2))
        for j in range(cols+1):
            d.line(s,(68,80,100),pt(j,0),pt(j,1),2)
        for _ in range(40):
            x=r.randrange(w);y=r.randrange(252,359);ln=r.randrange(10,48)
            self._fracture(s,r,x,y,ln,r.uniform(-math.pi,math.pi),1)
        for _ in range(180):
            x=r.randrange(w);y=r.randrange(248,360);a=r.randrange(1,6)
            d.line(s,r.choice([(108,121,144),(143,154,175),(94,106,129)]),(x,y),(x+a,y+r.randint(-1,1)))

    def _throne(self,s,w):
        d=pygame.draw;r=random.Random(34);c=w//2;y=270
        d.ellipse(s,(40,47,61,130),(c-62,y-12,124,21))
        # Massive chipped stone backrest, recessed curved top and side posts.
        pts=[(c-40,y-15),(c-40,141),(c-31,141),(c-31,132),(c-15,132),(c-15,150),(c-10,160),(c,165),(c+10,160),(c+15,150),(c+15,132),(c+31,132),(c+31,141),(c+40,141),(c+40,y-15)]
        d.polygon(s,(104,122,151),pts);d.lines(s,(58,72,94),True,pts,2)
        d.polygon(s,(130,148,175),[(c-40,141),(c-31,141),(c-31,132),(c-15,132),(c-15,150),(c-10,160),(c,165),(c-5,169),(c-21,161),(c-22,149),(c-34,149),(c-34,y-15),(c-40,y-15)])
        for side in (-1,1):
            x=c+side*25;d.rect(s,(131,150,178),(x-9,132,18,10));d.line(s,(165,181,202),(x-9,132),(x+8,132),2)
            x=c+side*34;d.polygon(s,(151,167,191),[(x-12,205),(x-7,197),(x+10,197),(x+14,205),(x+9,211),(x-12,211)])
            d.rect(s,(112,130,158),(x-12,208,24,60));d.rect(s,(78,94,119),(x+6,208,6,60));d.line(s,(153,170,195),(x-11,209),(x-11,266),2)
        d.rect(s,(74,90,116),(c-23,229,46,35));d.rect(s,(141,157,183),(c-23,229,46,6))
        for i in range(22):
            x=c+r.choice((-1,1))*r.randint(19,36); yy=r.randrange(150,197);a=r.randint(2,5)
            d.polygon(s,(76,92,119),[(x-a,yy),(x,yy-a),(x+a,yy+1),(x,yy+a)])
            d.line(s,(151,168,191),(x-a,yy),(x,yy-a))
        # Front-facing seated variant shares the playable Itachi's design and palette.
        from characters import load_character
        from renders.itachi_seated import draw as draw_itachi_seated
        draw_itachi_seated(s,c,y-5,load_character('itachi').rig)

    def draw(self,surf,cam_x,t):
        cam_x=max(0,min(self.width-INTERNAL_W,cam_x))
        surf.blit(self.wall,(-int(cam_x*.56),0))
        surf.blit(self.floor,(-int(cam_x),0))
        surf.blit(self.throne,(-int(cam_x*.56),0))


class MarinefordArena(Stage):
    """Marineford: fortaleza, porto e baía congelada, desenhados em Pygame."""
    id = 'marineford'
    name = 'Marineford'
    width = 1120
    fighter_bounds = (35, 1085)

    def __init__(self):
        self.sky = ui.gradient(INTERNAL_W, INTERNAL_H, (12,56,119), (179,229,237))
        self.cloud = self.layer(.10, self._clouds)
        self.far = self.layer(.24, self._fortress)
        self.mid = self.layer(.56, self._harbor)
        self.floor = self.layer(1., self._ice)

    def _clouds(self,s,w):
        d=pygame.draw; r=random.Random(91)
        for cx,cy,scale in [(40,104,1),(155,65,.46),(w-115,43,1.2),(w-34,108,.7),(w//2+90,95,.4)]:
            for j in range(38):
                x=cx+r.randint(-58,58)*scale;y=cy+r.randint(-15,15)*scale; a=r.randint(12,42)*scale;b=r.randint(8,25)*scale
                d.ellipse(s,(181,218,232,180),(x-a,y-b,a*2,b*2))
            for j in range(22):
                x=cx+r.randint(-45,45)*scale;y=cy+r.randint(-21,8)*scale;a=r.randint(10,30)*scale;b=r.randint(7,19)*scale
                d.ellipse(s,(241,251,247,190),(x-a,y-b,a*2,b*2))
        for j in range(9):
            x=100+j*6;y=42+j%3*5;d.lines(s,(218,237,244),False,[(x-3,y),(x,y+2),(x+3,y)],1)

    def _roof(self,s,c,y,a,h):
        d=pygame.draw;r=random.Random(a*17+y)
        # curved, upturned eaves of the Marine headquarters
        pts=[(c-a,y+1),(c-a+11,y+8),(c-a+27,y+5),(c-a*.46,y-h+5),(c,y-h),(c+a*.46,y-h+5),(c+a-27,y+5),(c+a-11,y+8),(c+a,y+1),(c+a-6,y+14),(c+a*.61,y+17),(c-a*.61,y+17),(c-a+6,y+14)]
        d.polygon(s,(21,35,51),pts)
        for j in range(1,9):
            q=j/9; yy=y-h+(h+12)*q; aa=a*(.40+.58*q*q)
            d.lines(s,(45+int(q*16),65+int(q*12),79+int(q*12)),False,[(c-aa,yy+3),(c-aa*.65,yy),(c,yy-1),(c+aa*.65,yy),(c+aa,yy+3)],1)
        for j in range(23):
            x=c+(j/22-.5)*a*1.65
            d.line(s,(39,52,65),(c+(x-c)*.46,y-h+2),(x,y+12))
        d.lines(s,(97,122,133),False,pts[:9],2)
        d.lines(s,(10,25,40),False,pts[8:]+[pts[0]],3)

    def _storey(self,s,c,y,a,h):
        d=pygame.draw
        d.rect(s,(103,52,56),(c-a,y,a*2,h))
        d.rect(s,(183,116,107),(c-a+3,y+2,a*2-6,h-6))
        for x in range(c-a+7,c+a-6,13):
            d.rect(s,(57,49,56),(x,y+5,9,h-12));d.line(s,(193,133,119),(x+4,y+5),(x+4,y+h-8))
            d.line(s,(164,112,105),(x,y+11),(x+8,y+11))
            d.rect(s,(132,70,67),(x-3,y,3,h))
        d.rect(s,(204,165,148),(c-a-3,y+h-5,a*2+6,3));d.rect(s,(90,55,59),(c-a-5,y+h-2,a*2+10,3))

    def _fortress(self,s,w):
        d=pygame.draw;r=random.Random(351); c=w//2
        # distant rocky watchtower islands
        for side in (-1,1):
            x=c+side*278; top=163 if side<0 else 145; base=295
            pts=[(x-58,base),(x-41,top+23),(x-27,top+6),(x-9,top),(x+21,top+4),(x+38,top+23),(x+57,base)]
            d.polygon(s,(105,122,129),pts)
            for j in range(16):
                xx=x-35+j*4; y=top+r.randint(12,32); z=r.randint(-12,12)
                d.polygon(s,r.choice([(143,151,146),(81,103,113),(115,135,135),(169,171,157)]),[(xx,y),(xx+7,y+3),(xx+z+14,base),(xx+z,base)])
            d.polygon(s,(88,134,95),[(x-34,top+10),(x-25,top-3),(x+23,top-5),(x+34,top+10)])
            self._storey(s,x,top-18,13,17);self._roof(s,x,top-20,21,12)
            d.line(s,(74,91,94),(x,top-55),(x,top-30),1)
        # tiered pagoda rising above broad stone base
        for y,a,h in [(128,121,31),(98,83,30),(70,58,28),(42,44,28)]:
            self._storey(s,c,y,a,h);self._roof(s,c,y-1,a+11,13)
        d.polygon(s,(205,205,186),[(c-18,30),(c,10),(c+18,30)])
        d.lines(s,(77,91,102),False,[(c-23,31),(c,7),(c+23,31)],3)
        d.lines(s,(182,130,113),False,[(c-12,27),(c,15),(c+12,27)],2)
        # terrace and sloping massive stone bastion
        top=162;bot=298;a=182
        d.polygon(s,(117,138,157),[(c-a+15,top),(c+a-15,top),(c+a+20,bot),(c-a-20,bot)])
        d.polygon(s,(155,175,187),[(c-a+15,top),(c+a-15,top),(c+a+5,bot),(c-a-20,bot)])
        for y in range(top+5,bot,7):
            q=(y-top)/(bot-top);left=round(c-a+15-35*q);right=round(c+a-15+20*q)
            d.line(s,(128,148,163),(left,y),(right,y))
            for x in range(left+int(y%3)*4,right-5,12):
                d.line(s,(132,150,164),(x,y-6),(x,y));d.line(s,(180,196,201),(x+1,y-5),(min(right,x+5),y-5))
                if r.random()<.32:d.rect(s,r.choice([(143,161,174),(170,187,194),(123,143,159)]),(x+2,y-4,5,3))
        d.rect(s,(188,188,182),(c-a+9,top-8,2*a-18,9));d.line(s,(94,116,137),(c-a+9,top+1),(c+a-9,top+1),2)
        for x in range(c-a+16,c+a-13,18):
            d.rect(s,(174,165,163),(x,top-15,12,10));d.line(s,(151,80,76),(x,top-15),(x+12,top-15),2);d.rect(s,(78,97,113),(x+3,top-11,5,4))
        # side guard towers
        for side in (-1,1):
            x=c+side*158;d.polygon(s,(154,172,183),[(x-10,top+6),(x-8,121),(x+8,121),(x+11,top+6)])
            self._storey(s,x,110,8,14);self._roof(s,x,110,13,8)
        for x in range(c-146,c+148,25):
            d.ellipse(s,(53,72,88),(x-3,top+10,7,9));d.rect(s,(53,72,88),(x-3,top+14,7,6))
        # prominent Marine kanji, stylized strokes matching the reference.
        col=(70,96,122)
        def strokes(origin,seq):
            x,y=origin
            for pts,ww in seq:d.lines(s,col,False,[(x+u,y+v) for u,v in pts],ww)
        strokes((c-112,191),[([(10,0),(0,10)],3), ([(15,17),(4,27)],3), ([(11,34),(0,51)],4), ([(39,0),(24,15),(69,12)],4), ([(30,17),(25,46),(64,43),(70,18),(30,20)],3), ([(42,18),(37,46)],3), ([(54,18),(49,46)],3), ([(24,30),(69,28)],3), ([(19,47),(70,44),(64,55)],4)])
        strokes((c+47,190),[([(0,4),(64,0),(69,12)],4), ([(10,4),(4,15)],3), ([(14,16),(55,14),(51,38),(12,40),(14,16)],4), ([(13,27),(53,25)],3), ([(34,9),(34,57)],4), ([(2,46),(68,43)],4)])
        # iconic gull emblem between the characters
        d.lines(s,col,False,[(c-28,211),(c-19,202),(c-9,202),(c,211),(c+9,202),(c+19,202),(c+28,211)],2)
        d.lines(s,col,False,[(c-13,219),(c-8,212),(c,219),(c+8,212),(c+13,219)],2)
        # arched gates, defensive buttresses and shadowed portcullis
        for x,y,ww,hh in [(c,248,22,50),(c-150,254,15,42),(c+150,254,15,42),(c-56,277,13,20),(c+60,277,13,20)]:
            d.ellipse(s,(67,87,105),(x-ww//2-3,y-ww//2,ww+6,ww+6));d.rect(s,(67,87,105),(x-ww//2-3,y,ww+6,hh))
            d.ellipse(s,(35,52,70),(x-ww//2,y-ww//2+3,ww,ww));d.rect(s,(35,52,70),(x-ww//2,y+2,ww,hh-2))
            if ww>20:
                for xx in range(x-ww//2+3,x+ww//2,4):d.line(s,(76,98,111),(xx,y+5),(xx,y+hh),1)
        for x in (c-128,c-84,c+84,c+128):
            d.polygon(s,(130,151,170),[(x-9,298),(x-6,265),(x+1,260),(x+10,298)]);d.polygon(s,(92,115,139),[(x+1,260),(x+10,298),(x+2,298)])
        for side in (-1,1):
            x=c+side*189;d.ellipse(s,(97,122,139),(x-26,264,52,15));d.rect(s,(116,140,154),(x-26,272,52,28));d.line(s,(180,192,194),(x-24,269),(x+24,269),2)
        d.rect(s,(119,160,173),(0,299,w,61))

    def _harbor(self,s,w):
        d=pygame.draw;r=random.Random(160);c=w//2
        # town at the base of the fortress, low enough not to hide it
        for row in range(2):
            for x in range(-20,w+30,19+row*3):
                yy=281+row*10+r.randint(-7,5);a=r.randint(13,21);h=r.randint(8,17);co=r.choice([(183,186,176),(199,200,187),(161,181,190),(202,180,170)])
                d.rect(s,co,(x,yy,a,h));d.polygon(s,r.choice([(101,145,142),(131,90,91),(97,118,146),(157,104,95)]),[(x-2,yy),(x+a//2,yy-8),(x+a+2,yy)])
                d.rect(s,(70,98,113),(x+4,yy+3,4,5));d.rect(s,(92,115,122),(x+a-6,yy+3,3,5))
        for j in range(26):
            x=r.randrange(w); y=r.randrange(276,296);d.circle(s,(77,119,102),(x,y),r.randint(4,8));d.circle(s,(112,151,111),(x-2,y-2),4)
        # damaged ship lying at the left side of the frozen bay
        x=c-263;y=283
        hull=[(x-105,y-63),(x-58,y-60),(x+1,y-57),(x+39,y-80),(x+57,y-68),(x+68,y-41),(x+59,y-11),(x+29,y+5),(x-66,y+4)]
        d.polygon(s,(81,108,124),hull);d.polygon(s,(193,213,214),[(u,v-4) for u,v in hull]);d.lines(s,(79,111,127),True,hull,2)
        for i in range(10):
            xx=x-88+i*15;d.lines(s,(133,163,173),False,[(xx,y-59),(xx+12,y-34),(xx+5,y-7)],2)
        d.lines(s,(229,230,210),False,[(x-100,y-53),(x-55,y-50),(x+1,y-47),(x+37,y-72)],5)
        for i in range(4):d.rect(s,(40,68,89),(x-84+i*17,y-38+i*2,9,7))
        d.lines(s,(108,79,52),False,[(x-29,y-51),(x-54,y-135)],8);d.line(s,(167,136,86),(x-57,y-133),(x-33,y-54),3)
        d.line(s,(98,74,54),(x-76,y-107),(x-31,y-123),5)
        for i in range(5):d.line(s,(104,133,139),(x-52+i*3,y-123),(x-98+i*13,y-61))
        # gilded bow ornament
        d.lines(s,(179,141,57),False,[(x+28,y-64),(x+39,y-50),(x+31,y-23),(x+18,y-12)],5)
        d.circle(s,(224,190,91),(x+36,y-64),6);d.line(s,(245,218,139),(x+34,y-60),(x+29,y-26),2)
        # ice shards at the rear of the fighting surface
        for j in range(22):
            xx=r.randrange(w); yy=r.randint(293,309);a=r.randint(4,16);h=r.randint(8,29)
            d.polygon(s,(116,188,213),[(xx-a,yy),(xx-a//2,yy-h//3),(xx+2,yy-h),(xx+a,yy)])
            d.polygon(s,(192,240,245),[(xx-a,yy),(xx+2,yy-h),(xx+1,yy)]);d.line(s,(230,250,250),(xx+2,yy-h),(xx+a,yy))

    def _ice(self,s,w):
        d=pygame.draw;r=random.Random(20)
        for y in range(307,360):
            q=(y-307)/53;d.line(s,(round(186+35*q),round(224+13*q),round(233+12*q)),(0,y),(w,y))
        for j in range(260):
            x=r.randrange(w);y=r.randrange(310,360);a=r.randrange(3,22)
            d.line(s,r.choice([(177,216,230),(203,234,241),(229,246,247)]),(x,y),(x+a,y+r.randint(-1,1)))
        for j in range(19):
            x=r.randrange(w);y=r.randrange(311,357);a=r.randint(5,17)
            d.lines(s,(154,197,215),False,[(x-a,y-2),(x,y),(x+3,y+4),(x+a,y+6)],1)
            d.line(s,(243,250,250),(x,y+1),(x+a,y+5))

    def draw(self,surf,cam_x,t):
        cam_x=max(0,min(self.width-INTERNAL_W,cam_x))
        surf.blit(self.sky,(0,0));surf.blit(self.cloud,(-int(cam_x*.10),0))
        surf.blit(self.far,(-int(cam_x*.24),0));surf.blit(self.mid,(-int(cam_x*.56),0));surf.blit(self.floor,(-int(cam_x),0))


class ValleyOfEndArena(Stage):
    """Vale do Fim: paredões, monumentos, cachoeira e leito rochoso procedurais."""
    id = 'vale_do_fim'
    name = 'Vale do Fim'
    width = 960
    fighter_bounds = (35, 925)

    def __init__(self):
        self.sky = ui.gradient(INTERNAL_W, INTERNAL_H, (105,158,164), (151,193,184))
        self.cliffs = self.layer(.28, self._cliffs)
        self.pool = self.layer(.28, self._pool)
        self.rocks = self.layer(1., self._rocks)
        self.center = self.cliffs.get_width()//2

    def _cliffs(self,s,w):
        d=pygame.draw; r=random.Random(812); c=w//2
        # A gorge opening, with darker recesses and strata on both sides.
        for side in (-1,1):
            def p(x,y):return (c+side*x,y)
            edge=w//2+20
            outline=[p(48,-10),p(52,41),p(47,88),p(56,136),p(49,179),p(58,214),p(81,232),p(edge,259),p(edge,-10)]
            d.polygon(s,(44,58,53),outline)
            for j in range(17):
                x=63+j*19+r.randint(-8,8);a=r.randint(11,29);top=r.randint(-68,20);bot=r.randint(218,266)
                pts=[p(x-a,top),p(x+a//3,top-12),p(x+a,top+40),p(x+a-7,top+106),p(x+a+3,bot-28),p(x+a//3,bot),p(x-a,bot-12),p(x-a-7,top+100)]
                col=r.choice([(75,90,76),(91,105,89),(58,75,64),(101,111,94),(65,80,70)])
                d.polygon(s,col,pts)
                d.polygon(s,tuple(max(0,v-23) for v in col),[pts[1],pts[2],pts[3],pts[4],pts[5],p(x+2,bot-40),p(x-3,top+60)])
                d.lines(s,tuple(min(255,v+19) for v in col),False,[pts[0],pts[7],pts[6]],2)
                for k in range(7):
                    yy=top+25+k*32+r.randint(-8,8);xx=x+r.randint(-a//2,a//2)
                    d.lines(s,(43,57,50),False,[p(xx-a//2,yy-6),p(xx,yy),p(xx-4,yy+13),p(xx+11,yy+24)],1)
                    d.polygon(s,tuple(min(255,v+12) for v in col),[p(xx-8,yy+1),p(xx+5,yy+4),p(xx+2,yy+18),p(xx-13,yy+11)])
            # Monument on an independent rocky pedestal, each facing the falls.
            self._statue(s,c,side)
            for j in range(24):
                x=r.randint(66,edge);y=r.randint(224,255);a=r.randint(8,31)
                d.polygon(s,r.choice([(52,68,58),(68,83,71),(84,99,83)]),[p(x-a,y),p(x-a//2,y-8),p(x+a//2,y-11),p(x+a,y),p(x+4,y+4)])

    def _statue(self,s,c,side):
        # Monumental profile: the waist is above the viewport; only legs and feet are visible.
        d=pygame.draw; r=random.Random(27 if side<0 else 42)
        x=c+side*184; scale=1.75
        def p(a,b):return (round(x-side*a*scale),round(b))
        deep=(34,47,41); dark=(49,65,54); shade=(70,85,71); stone=(102,116,96); light=(137,150,124); hi=(157,168,139)
        def poly(col,pts,edge=False):
            pts=[p(*v) for v in pts];d.polygon(s,col,pts)
            if edge:d.lines(s,deep,True,pts,1)
        def line(col,pts,w=1):d.lines(s,col,False,[p(*v) for v in pts],w)
        # The feet rest on a massive carved ledge at the waterline.
        poly(deep,[(-62,228),(-56,213),(-38,207),(40,208),(59,216),(65,230)])
        poly(shade,[(-61,224),(-47,213),(37,212),(56,220),(49,225),(-20,230)])
        poly(light,[(-47,213),(-30,209),(36,210),(48,215),(8,218),(-42,219)])
        # Straight, upright legs in strict profile. Both ankles stay under their hips.
        poly(deep,[(-5,-14),(34,-14),(38,34),(35,79),(34,112),(31,148),(30,178),(32,193),(48,201),(51,215),(7,218),(-6,211),(-1,185),(0,150),(-2,112),(-4,78),(-8,35)],True)
        poly(shade,[(-1,-10),(29,-10),(32,34),(29,79),(28,112),(25,148),(24,180),(27,195),(38,204),(44,211),(8,212),(3,204),(5,177),(6,146),(4,112),(2,78),(-2,35)],True)
        poly(dark,[(21,34),(29,79),(28,112),(25,148),(24,180),(27,195),(16,192),(16,159),(19,113),(19,78)])
        poly(stone,[(5,70),(13,77),(16,109),(13,146),(10,179),(13,197),(6,199),(5,184),(8,149),(8,110)])
        # The near leg has a continuous vertical axis; the knee is not flexed.
        poly(deep,[(-49,-18),(-7,-16),(-3,14),(-5,54),(-9,91),(-10,116),(-13,148),(-15,177),(-15,190),(1,200),(11,203),(14,219),(-43,222),(-53,213),(-47,190),(-48,163),(-49,125),(-50,96),(-51,65),(-54,28)],True)
        poly(stone,[(-45,-15),(-12,-12),(-9,14),(-11,52),(-15,90),(-16,116),(-19,147),(-21,176),(-21,191),(-4,202),(8,205),(9,215),(-41,217),(-47,210),(-42,189),(-43,163),(-44,125),(-45,95),(-46,66),(-48,29)],True)
        poly(light,[(-43,-9),(-29,-6),(-27,30),(-30,62),(-32,88),(-32,116),(-35,150),(-37,177),(-34,190),(-39,199),(-43,187),(-42,163),(-43,125),(-44,95),(-45,66),(-48,29)])
        poly(shade,[(-17,22),(-11,52),(-15,90),(-16,116),(-19,147),(-21,176),(-21,191),(-12,197),(-26,194),(-28,177),(-26,148),(-24,117),(-23,94),(-20,62)])
        # Carved knee and vertical shin plates, with no forward or backward bend.
        poly(shade,[(-43,83),(-19,83),(-16,100),(-20,116),(-41,114),(-45,98)],True)
        poly(light,[(-41,86),(-22,86),(-20,99),(-35,101),(-41,96)])
        poly(shade,[(-42,126),(-21,124),(-22,149),(-25,176),(-40,180),(-44,168)],True)
        poly(stone,[(-39,130),(-24,128),(-25,150),(-29,172),(-39,174),(-41,163)])
        line(light,[(-37,132),(-30,130),(-32,153),(-36,170)],2)
        # Foot in full profile, sandal-like layered stone rim and toe divisions.
        poly(dark,[(-43,186),(-24,185),(-19,193),(-5,201),(8,202),(12,208),(10,219),(-42,219),(-48,211)],True)
        poly(stone,[(-40,190),(-26,190),(-20,198),(-8,205),(6,206),(8,211),(-40,213),(-43,208)],True)
        poly(light,[(-39,191),(-29,192),(-22,201),(-9,206),(2,207),(-5,210),(-38,209)])
        line(deep,[(-43,215),(-19,216),(9,214)],2)
        for a in (-1,4):line(shade,[(a,206),(a+1,211)])
        # Distinct period armor skirts: long plates hang from the unseen waist.
        if side<0:
            # Hashirama: broad rounded overlapping plates.
            for j in range(4):
                yy=-11+j*17
                poly(stone,[(-49,yy),(-19,yy-2),(13,yy+5),(9,yy+21),(-17,yy+18),(-48,yy+15)],True)
                line(light,[(-46,yy+1),(-18,yy),(10,yy+6)],2)
                line(shade,[(-46,yy+12),(-18,yy+15),(8,yy+18)],2)
                for a in (-37,-23,-9,5):line(dark,[(a,yy+5),(a+1,yy+10)])
        else:
            # Madara: more angular segmented hip plates with a pointed front edge.
            for j in range(4):
                yy=-13+j*18
                poly(shade,[(-49,yy),(-17,yy-3),(17,yy+4),(11,yy+22),(-17,yy+19),(-46,yy+15)],True)
                poly(stone,[(-45,yy+1),(-17,yy-1),(13,yy+6),(9,yy+16),(-17,yy+13),(-43,yy+11)])
                line(light,[(-44,yy+1),(-17,yy),(11,yy+6)],2)
                for a in (-34,-17,0):line(dark,[(a,yy+5),(a+1,yy+11)],2)
        # Chiseled fractures, weathered planes, and narrow highlights.
        for pts in [[(-39,69),(-31,76),(-34,84),(-26,91)], [(-31,119),(-27,127),(-31,138)], [(-33,158),(-29,166),(-33,176)], [(20,96),(24,108),(20,117)], [(12,174),(17,182),(15,189)], [(-35,199),(-30,204),(-32,210)]]:line(deep,pts,1)
        for j in range(45):
            a=r.randint(-38,-25);b=r.randint(82,181)
            line(r.choice([shade,light,dark]),[(a,b),(a+2,b+2),(a+1,b+5)])
        for j in range(20):
            a=r.randint(10,19);b=r.randint(105,179)
            line(r.choice([dark,stone]),[(a,b),(a+1,b+3)])
        line(shade,[(-48,222),(-27,224),(-10,220),(11,226),(37,222)],2)

    def _pool(self,s,w):
        d=pygame.draw;r=random.Random(53);c=w//2
        for y in range(225,298):
            q=(y-225)/73;d.line(s,(round(70-16*q),round(115-26*q),round(126-21*q)),(0,y),(w,y))
        for j in range(210):
            y=r.randint(228,294);x=r.randrange(w);a=r.randint(6,40)
            d.line(s,r.choice([(65,110,121),(88,136,145),(105,151,152),(50,92,105)]),(x,y),(x+a,y))
        for side in (-1,1):
            for j in range(9):
                x=c+side*(64+j*8);d.polygon(s,(59+j%3*9,87+j%3*9,87+j%3*9),[(x,228),(x+side*12,228),(x+side*18,274),(x+side*5,262)])

    def _rocks(self,s,w):
        d=pygame.draw;r=random.Random(229)
        ridge=[]
        for x in range(-12,w+25,16):ridge.append((x,282+r.randint(-6,6)))
        d.polygon(s,(38,52,43),ridge+[(w+25,360),(-12,360)])
        # Large irregular slabs in perspective. Flat combat line at GROUND_Y.
        for row,y in enumerate((286,299,316,335,354,374)):
            x=-30
            while x<w+30:
                a=r.randint(23,63)+row*3; h=r.randint(8,16)+row*2; yy=y+r.randint(-4,4)
                pts=[(x-a//2,yy-2),(x-a//3,yy-h),(x+a//4,yy-h-2),(x+a//2,yy-3),(x+a//3,yy+5),(x-a//4,yy+5)]
                col=r.choice([(79,93,74),(95,106,85),(64,79,64),(108,117,93),(52,68,54)])
                d.polygon(s,(32,46,37),[(u,v+3) for u,v in pts]);d.polygon(s,col,pts)
                d.polygon(s,tuple(min(255,v+16) for v in col),[pts[0],pts[1],pts[2],pts[3],(x+2,yy-2)])
                d.line(s,(46,61,46),pts[3],pts[4],2)
                if r.random()<.65:d.lines(s,(57,72,56),False,[(x-4,yy-h+2),(x+3,yy-4),(x-1,yy+1)],1)
                x+=a-r.randint(4,12)
        for j in range(310):
            x=r.randrange(w);y=r.randrange(288,360);a=r.randint(2,9)
            d.line(s,r.choice([(55,71,54),(106,118,92),(79,94,74)]),(x,y),(x+a,y-r.randint(0,2)))

    def draw(self,surf,cam_x,t):
        d=pygame.draw;cam_x=max(0,min(self.width-INTERNAL_W,cam_x));off=int(cam_x*.28);c=self.center-off
        surf.blit(self.sky,(0,0))
        # Bright waterfall in the gap, animated long streams and transparent mist.
        fall=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
        for i in range(-52,53):
            q=1-abs(i)/53; shade=round(20*math.sin(i*.45+t*2))
            d.line(fall,(round(119+96*q+shade/3),round(179+55*q),round(196+41*q),255),(c+i,0),(c+int(i*.91),224),1)
        for j in range(45):
            x=c+round(math.sin(j*4.37)*48);y=round((j*47+t*(85+j%6*17))%268)-28
            d.line(fall,(224,247,244,45+j%4*22),(x,y),(x-1,y+27+j%5*8),1+j%2)
        surf.blit(fall,(0,0));surf.blit(self.cliffs,(-off,0));surf.blit(self.pool,(-off,0))
        # Reflection of the bright falls on water, with subtle horizontal ripples.
        fx=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
        for y in range(226,282):
            q=(y-226)/56;half=round(36+q*14+math.sin(y*.3+t*2)*7)
            d.line(fx,(169,218,222,round(115*(1-q)+15)),(c-half,y),(c+half,y))
        for j in range(22):
            x=c+round(math.sin(j*3.1+t*.4)*(45+j%5*12));y=226+round((j*.13+t*.15)%1*47)
            d.line(fx,(209,239,230,100),(x-9,y),(x+10,y))
        # Suspended rock fragments, as in the reference.
        for dx,yy,a in [(-15,77,8),(19,143,6)]:
            y=yy+round(math.sin(t*1.5+dx)*3);x=c+dx
            d.polygon(fx,(78,96,86),[(x-a,y),(x-3,y-7),(x+a,y-3),(x+a-2,y+13),(x,y+24),(x-a+1,y+11)])
            d.polygon(fx,(150,165,142),[(x-a,y),(x-3,y-7),(x+a,y-3),(x+1,y+4),(x-5,y+8)])
        for j in range(29):
            q=(j*.17+t*.32)%1; x=c+round(math.sin(j*2.4)*(17+q*64));y=220-round(q*17)+j%4*3
            rad=round(7+q*20)
            d.ellipse(fx,(218,242,233,round(44*(1-q)+12)),(x-rad,y-5,rad*2,10+j%3*3))
        for j in range(30):
            q=(j*.197+t*.8)%1;x=c+round(math.sin(j*3.7)*q*59);y=224-round(math.sin(q*math.pi)*21)
            d.line(fx,(232,251,245,round(190*(1-q))),(x,y),(x+1,y+4))
        surf.blit(fx,(0,0));surf.blit(self.rocks,(-int(cam_x),0))


class CairoArena(Stage):
    """Cairo noturno, inspirado em Stardust Crusaders. Arte procedural."""
    id = 'cairo'
    name = 'Cairo'
    width = 1120
    fighter_bounds = (35,1085)

    def __init__(self):
        self.sky = ui.gradient(INTERNAL_W, INTERNAL_H, (8,24,47),(50,101,108))
        self.far = self.layer(.15,self._distant)
        self.mid = self.layer(.34,self._street)
        self.near = self.layer(.55,self._foreground)
        self.floor = self.layer(1.,self._paving)

    @staticmethod
    def _shade(c,n):
        return tuple(max(0,min(255,v+n)) for v in c)

    def _distant(self,s,w):
        d=pygame.draw; r=random.Random(192); c=w//2
        # Moon with a soft turquoise halo and irregular crater relief.
        for radius in range(79,60,-1):
            d.circle(s,(30+(79-radius)*2,74+(79-radius)*2,87+(79-radius)*2),(c-32,65),radius)
        d.circle(s,(73,169,153),(c-32,65),60)
        d.circle(s,(88,188,169),(c-34,63),56)
        moon=pygame.Surface((120,120),pygame.SRCALPHA)
        for j in range(115):
            x=r.randrange(8,112);y=r.randrange(8,112);a=r.randrange(2,13)
            if math.hypot(x-60,y-60)+a<56:
                d.ellipse(moon,r.choice([(34,119,110,55),(127,218,185,65),(48,144,131,90)]),(x-a,y-a//2,a*2,a))
        s.blit(moon,(c-92,5))
        for j in range(15):
            x=r.randrange(w);y=r.randrange(0,135);ww=r.randrange(40,100)
            pts=[(x-ww//2,y+6),(x-ww//3,y),(x-ww//6,y-6),(x,y-1),(x+ww//6,y-9),(x+ww//3,y-4),(x+ww//2,y+3),(x+ww//5,y+5),(x,y+10)]
            d.polygon(s,(34,94,115),pts);d.lines(s,(61,133,141),False,pts[2:7],2)
        # Distant roofline, domes and minarets.
        for x in range(-15,w+25,26):
            h=r.randrange(42,102);y=243-h;ww=r.randrange(23,41)
            d.rect(s,(27,56,61),(x,y,ww,h));d.rect(s,(38,72,74),(x,y,ww,3))
            if r.random()<.45:d.ellipse(s,(27,56,61),(x+2,y-15,ww-4,24))
        for x,h in [(c-169,139),(c-104,185),(c-45,160),(c+60,104),(c+119,155),(c+212,176)]:
            y=245-h;col=(26,52,59)
            d.rect(s,col,(x-6,y+11,12,h));d.rect(s,(38,67,70),(x-9,y+28,18,5))
            d.polygon(s,col,[(x-10,y+11),(x-8,y-1),(x,y-21),(x+8,y-1),(x+10,y+11)])
            d.line(s,(42,74,77),(x,y-25),(x,y-16))

    def _arch(self,s,x,y,w,h,lit=False):
        d=pygame.draw
        d.rect(s,(20,29,29),(x,y+w//2,w,h-w//2));d.ellipse(s,(20,29,29),(x,y,w,w))
        d.rect(s,(67,76,69),(x+2,y+w//2,w-4,h-w//2-2));d.ellipse(s,(67,76,69),(x+2,y+2,w-4,w-4))
        inner=(100,97,57) if lit else (22,33,33)
        d.rect(s,inner,(x+4,y+w//2,w-8,h-w//2-2));d.ellipse(s,inner,(x+4,y+4,w-8,w-8))
        if lit:
            d.line(s,(174,161,92),(x+w//2,y+6),(x+w//2,y+h-3));d.line(s,(41,49,42),(x+4,y+h//2),(x+w-4,y+h//2),2)
        d.line(s,(91,100,86),(x-2,y+h),(x+w+2,y+h),2)

    def _building(self,s,x,y,w,h,seed,side=1,tower=False):
        d=pygame.draw;r=random.Random(seed);base=r.choice([(66,76,71),(58,72,69),(74,79,70),(55,68,67),(70,77,75)])
        edge=self._shade(base,-31);hi=self._shade(base,18);foot=y+h
        # Side wall adds depth toward the avenue.
        z=round(w*.18)*side
        d.polygon(s,edge,[(x+(w if side>0 else 0),y),(x+(w if side>0 else 0)+z,y+13),(x+(w if side>0 else 0)+z,foot),(x+(w if side>0 else 0),foot)])
        d.rect(s,base,(x,y,w,h));d.rect(s,edge,(x,y,w,h),2)
        for yy in range(y+4,foot,8):
            d.line(s,self._shade(base,-8),(x+2,yy),(x+w-2,yy))
            for xx in range(x+((yy//8)%2)*8,x+w,17):d.line(s,self._shade(base,-10),(xx,yy),(xx,yy+7))
        d.rect(s,edge,(x-3,y-4,w+6,7));d.line(s,hi,(x-3,y-4),(x+w+3,y-4),2)
        if tower:
            d.polygon(s,edge,[(x-4,y-5),(x+4,y-16),(x+w//2,y-31),(x+w-4,y-16),(x+w+4,y-5)])
            d.line(s,hi,(x+4,y-16),(x+w//2,y-31),2);d.line(s,edge,(x+w//2,y-43),(x+w//2,y-29),2)
        # cornices, recessed arches and pilasters.
        for yy in range(y+10,foot-32,32):
            d.rect(s,hi,(x-2,yy-4,w+4,3));d.rect(s,edge,(x-1,yy-1,w+2,3))
            n=max(1,(w-8)//23);step=(w-8)/n
            for j in range(n):
                xx=round(x+4+j*step+(step-16)/2);self._arch(s,xx,yy+4,16,19,r.random()<.15)
            for xx in (x+3,x+w-5):d.rect(s,hi,(xx,yy+3,2,25))
        for xx in range(x+3,x+w-12,22):
            if r.random()<.65:self._arch(s,xx,foot-34,19,32,r.random()<.24)
            else:
                d.rect(s,edge,(xx,foot-27,19,26));d.rect(s,(35,43,40),(xx+2,foot-25,15,23))
                for yy in range(foot-23,foot-3,4):d.line(s,base,(xx+2,yy),(xx+16,yy))
        d.rect(s,hi,(x-2,foot-3,w+4,3));d.rect(s,edge,(x-4,foot,w+8,3))

    def _street(self,s,w):
        d=pygame.draw;c=w//2
        # Buildings recede into the dark center of the avenue.
        for side in (-1,1):
            for j,(dist,ww,hh) in enumerate([(15,24,70),(40,29,98),(67,40,118),(101,51,148),(147,66,175)]):
                x=c+side*dist-(ww if side<0 else 0);self._building(s,x,267-hh,ww,hh,80+j+side*8,-side,j%2==0)
        d.polygon(s,(50,62,56),[(0,266),(c-20,257),(c+20,257),(w,266),(w,282),(0,282)])
        # Central ornate narrow tower, spire, and curved roof cornices.
        for side in (-1,1):
            x=c+side*134-30
            self._building(s,x,113,60,154,41+side,-side,True)
            d.rect(s,(54,65,61),(x+10,89,40,28));d.rect(s,(83,91,76),(x+7,109,46,5))
            if side<0:
                d.ellipse(s,(29,46,49),(x+3,52,54,52));d.rect(s,(42,59,61),(x+4,80,52,15))
                for xx in (x+14,x+27,x+40):d.line(s,(79,90,85),(xx,74),(xx,92),2)
                d.line(s,(87,103,98),(x+8,71),(x+19,56),2)
            else:
                d.polygon(s,(28,43,44),[(x+4,89),(x+30,64),(x+56,89)]);d.line(s,(86,94,82),(x+4,89),(x+30,64),2)
            d.line(s,(35,45,43),(x+30,48),(x+30,64),2)

    def _lamp(self,s,x,base,h,phase=0):
        d=pygame.draw; y=base-h
        d.rect(s,(26,47,43),(x-2,y+9,4,h-9));d.line(s,(78,94,66),(x-1,y+10),(x-1,base-3))
        d.ellipse(s,(32,51,45),(x-7,base-4,14,7));d.rect(s,(40,62,51),(x-5,base-11,10,9))
        d.polygon(s,(23,40,36),[(x-7,y+3),(x,y-6),(x+7,y+3),(x+5,y+12),(x-5,y+12)])
        d.rect(s,(197,187,70),(x-3,y+1,6,8));d.rect(s,(251,231,133),(x-1,y+2,3,5))
        halo=pygame.Surface((64,64),pygame.SRCALPHA)
        for rad in range(29,3,-2):
            a=round(5+25*(1-rad/30)**2)
            d.circle(halo,(237,216,55,a),(32,32),rad)
        s.blit(halo,(x-32,y-28))

    def _foreground(self,s,w):
        d=pygame.draw;c=w//2; r=random.Random(449)
        for side in (-1,1):
            for j,(dist,ww,hh) in enumerate([(197,100,193),(294,122,245),(408,133,288)]):
                x=c+side*dist-(ww if side<0 else 0);self._building(s,x,267-hh,ww,hh,99+j+side*14,-side,j!=1)
                if j<2:
                    ax=x+10;ay=241
                    d.polygon(s,(83,44,42),[(ax,ay-15),(ax+ww-24,ay-15),(ax+ww-15,ay+2),(ax-6,ay+2)])
                    d.line(s,(131,72,60),(ax-6,ay+2),(ax+ww-15,ay+2),2)
        # Sidewalk and stepped foundations.
        d.polygon(s,(67,72,58),[(0,267),(c-25,264),(c-47,277),(0,283)])
        d.polygon(s,(67,72,58),[(w,267),(c+25,264),(c+47,277),(w,283)])
        for side in (-1,1):
            for j,(dist,h) in enumerate([(33,30),(64,46),(109,68),(178,111),(279,143)]):
                self._lamp(s,c+side*dist,267+j*2,h)
        # Parked vintage car, viewed at an angle, and metal bollards.
        x=c-244;y=265
        d.ellipse(s,(20,34,36),(x-4,y-4,83,12));d.polygon(s,(45,66,78),[(x,y-4),(x-4,y-18),(x+10,y-25),(x+23,y-39),(x+51,y-39),(x+66,y-24),(x+77,y-18),(x+77,y-3)])
        d.polygon(s,(74,102,112),[(x+11,y-25),(x+25,y-36),(x+50,y-36),(x+61,y-25)])
        d.line(s,(22,39,47),(x+39,y-36),(x+40,y-25),2)
        d.rect(s,(31,49,57),(x+3,y-16,69,11));d.rect(s,(122,136,122),(x+65,y-15,8,4))
        for dx in (12,59):d.ellipse(s,(21,28,28),(x+dx,y-10,13,15));d.circle(s,(71,82,80),(x+dx+6,y-3),3)
        for xx in (c-135,c-115,c+216,c+235):
            d.ellipse(s,(22,44,39),(xx-7,270,14,6));d.rect(s,(42,75,61),(xx-4,250,8,21));d.ellipse(s,(65,99,77),(xx-6,246,12,7))
        # Overhead cables, curved across the night sky.
        for j in range(2):
            pts=[(x,round(31+j*18+57*math.sin(math.pi*x/w)-.035*x)) for x in range(0,w+1,12)]
            d.lines(s,(16,26,30),False,pts,2)

    def _paving(self,s,w):
        d=pygame.draw;r=random.Random(886);c=w/2;back=274;front=360
        rows=[0,.075,.18,.31,.49,.72,1];cols=36
        def pos(j,q):return (round(c+(j/cols-.5)*(w+450*q)),round(back+(front-back)*q))
        for i in range(len(rows)-1):
            a,b=rows[i:i+2]
            for j in range(cols):
                x=(pos(j,a)[0]+pos(j+1,a)[0])/2; k=r.randint(-7,7)
                glow=math.exp(-((x-c)/265)**2)*(.32+b*.68)
                col=(round(85+95*glow+k),round(82+53*glow+k),round(61+20*glow+k))
                pts=[pos(j,a),pos(j+1,a),pos(j+1,b),pos(j,b)];d.polygon(s,col,pts)
                d.lines(s,(64,53,39),True,pts,1)
                d.line(s,self._shade(col,13),(pts[0][0]+1,pts[0][1]+1),(pts[1][0]-1,pts[1][1]+1))
        for _ in range(320):
            x=r.randrange(w);y=r.randrange(back+2,360);k=r.randrange(2,9);d.line(s,r.choice([(96,91,69),(116,103,76),(76,73,58)]),(x,y),(x+k,y+r.randrange(-1,2)))
        for x,y in [(c-252,295),(c+196,333)]:
            d.ellipse(s,(45,52,46),(x-29,y-6,58,13));d.ellipse(s,(97,98,76),(x-26,y-5,52,10),1)
            for j in range(6):d.line(s,(75,78,65),(x-20+j*7,y-3),(x-17+j*7,y+3))

    def draw(self,surf,cam_x,t):
        cam_x=max(0,min(self.width-INTERNAL_W,cam_x));surf.blit(self.sky,(0,0))
        for layer,factor in ((self.far,.15),(self.mid,.34),(self.near,.55),(self.floor,1.)):
            surf.blit(layer,(-int(cam_x*factor),0))


class ColiseuArena(Stage):
    """Coliseu de JoJo, mais fiel à referência de MUGEN."""
    id = 'coliseu'
    name = 'Coliseu'
    width = 1120
    fighter_bounds = (35,1085)

    def __init__(self):
        # darker cyan night sky fading to dirty amber near the horizon
        self.sky = ui.gradient(INTERNAL_W, INTERNAL_H, (18, 34, 54), (126, 92, 58))
        self.far = self.layer(.13,self._hills)
        self.mid = self.layer(.32,self._amphitheatre)
        self.near = self.layer(.55,self._street)
        self.floor = self.layer(1.,self._road)

    @staticmethod
    def shade(c,k):
        return tuple(max(0,min(255,v+k)) for v in c)

    def _hills(self,s,w):
        d=pygame.draw; r=random.Random(827)
        # darker skyline and moonlit clouds
        for j in range(16):
            x=r.randrange(-60,w+60); y=r.randrange(8,120); a=r.randrange(30,110)
            pts=[(x-a,y+8),(x-a//2,y-4),(x-a//5,y-3),(x,y-12),(x+a//3,y-7),(x+a,y+6),(x+a//3,y+10),(x,y+8)]
            d.polygon(s,(39,54,73),pts)
            d.lines(s,(67,84,106),False,pts[2:6],1)
        # background masses at right side like the reference
        pts=[(-20,246)] + [(x, round(150-56*math.exp(-((x-w*.83)/110)**2) + r.randrange(-8,9))) for x in range(-20,w+30,22)] + [(w+20,246)]
        d.polygon(s,(45,40,51),pts)
        # distant towers and building silhouettes
        for x in range(0,w,44):
            hh=r.randrange(32,68); y=244-hh
            d.rect(s,(50,45,54),(x,y,34,hh))
            for yy in range(y+8,239,13):
                for xx in (x+6,x+20): d.rect(s,r.choice([(24,22,28),(101,88,64)]),(xx,yy,5,7))

    def _amphitheatre(self,s,w):
        """Close view of the curved, weathered Roman facade; entirely procedural."""
        d=pygame.draw; r=random.Random(431)
        left,right=20,round(w*.81)
        n=15
        # Narrow bays recede around the left curve; the near right bays are broad.
        weights=[.38+.82*math.sin((i+.5)/n*math.pi*.68) for i in range(n)]
        xx=[left]
        for v in weights:xx.append(xx[-1]+(right-left)*v/sum(weights))
        xx=[round(x) for x in xx]
        def curve(x):
            q=(x-left)/(right-left)
            return round(47*(1-q)**3+7*q*q)
        def point(x,y):return (round(x),round(y+curve(x)))
        def band(y):return [point(x,y) for x in xx]
        def ppoly(color,pts):d.polygon(s,color,[point(x,y) for x,y in pts])
        edge=(32,22,25)
        d.polygon(s,edge,band(-102)+list(reversed(band(248))))
        for j,(a,b) in enumerate(zip(xx,xx[1:])):
            q=j/(n-1); x=(a+b)/2; bay=b-a
            light=round(-39+48*math.sin(q*1.55))
            base=self.shade((126,85,81),light)
            ppoly(base,[(a,-100),(b,-100),(b,244),(a,244)])
            # Staggered masonry joints and irregular erosion on stone.
            for row,y in enumerate(range(-98,244,7)):
                d.line(s,self.shade(base,-19),point(a,y),point(b,y))
                d.line(s,self.shade(base,10),point(a,y+1),point(b,y+1))
                for cut in range(a+((row%2)*6),b,13):
                    d.line(s,self.shade(base,-17),point(cut,y+1),point(cut,y+6))
            for _ in range(100):
                px=r.randrange(a,b); py=r.randrange(-75,243)
                col=self.shade(base,r.choice([-20,-13,12,18]))
                d.line(s,col,point(px,py),point(min(b,px+r.randrange(1,4)),py))
            # Attic: small rectangular apertures, framed by pilasters.
            ppoly(self.shade(base,-43),[(x-bay*.14,-67),(x+bay*.14,-67),(x+bay*.14,-41),(x-bay*.14,-41)])
            # The three large orders of arches. Elliptical arch rings, inset vaults.
            for tier,(y,h) in enumerate([(-24,73),(61,80),(153,88)]):
                half=bay*.34; rad=max(4,half); rise=rad*1.17
                def arch(rx,ry,top,bottom):
                    return [(x-rx,bottom),(x-rx,top+ry)]+[(x+rx*math.cos(math.pi+math.pi*k/16),top+ry+ry*math.sin(math.pi+math.pi*k/16)) for k in range(17)]+[(x+rx,bottom)]
                end=y+h
                ppoly(self.shade(base,-35),arch(rad+4,rise+4,y-4,end+1))
                ppoly(self.shade(base,22),arch(rad+2,rise+2,y-2,end))
                ppoly(self.shade(base,-19),arch(rad,rise,y,end))
                ppoly((28,23,25),arch(max(2,rad-2),max(3,rise-2),y+2,end-2))
                # A warm inner face, but deep black openings dominate the reference.
                if bay>19:
                    ppoly((63+int(q*12),46,34),[(x+rad-3,y+rise),(x+rad-3,end-2),(x+rad-7,end-2),(x+rad-7,y+rise*.77)])
                    d.line(s,self.shade(base,2),point(x+rad-3,y+rise),point(x+rad-3,end-3))
                    if tier==2 and j%3==1:
                        ppoly((84,56,37),[(x-rad+4,end-13),(x+rad-4,end-13),(x+rad-4,end-2),(x-rad+4,end-2)])
                # Individual wedge stones following the curve of the arch.
                for k in range(10):
                    ang=math.pi+math.pi*k/9
                    d.line(s,self.shade(base,-32),point(x+(rad+1)*math.cos(ang),y+rise+(rise+1)*math.sin(ang)),point(x+(rad+4)*math.cos(ang),y+rise+(rise+4)*math.sin(ang)))
                # Tall engaged pilasters with bases, shafts and capitals.
                px=a+bay*.08; pw=max(3,bay*.13)
                ppoly(self.shade(base,-30),[(px-1,y-4),(px+pw+2,y-4),(px+pw+2,end),(px-1,end)])
                ppoly(self.shade(base,10),[(px,y),(px+pw*.58,y),(px+pw*.58,end-7),(px,end-7)])
                d.line(s,self.shade(base,26),point(px,y+1),point(px,end-7))
                for yy,hh,extra in [(y-6,3,2),(y-3,3,1),(end-7,3,1),(end-4,4,3)]:
                    ppoly(self.shade(base,14),[(px-extra,yy),(px+pw+extra,yy),(px+pw+extra,yy+hh),(px-extra,yy+hh)])
                    d.line(s,self.shade(base,-23),point(px-extra,yy+hh),point(px+pw+extra,yy+hh))
        # Continuous mouldings preserve the monument's elliptical sweep.
        for y in (-83,-33,51,55,143,147,242,248):
            d.lines(s,edge,False,band(y+2),5)
            d.lines(s,(112,76,70),False,band(y-2),2)
            d.lines(s,(151,102,88),False,band(y-3),1)
        for j in range(25):
            x=r.choice(xx[1:-1]); y=r.choice([52,145,241,-30])
            d.lines(s,(51,34,37),False,[point(x,y-6),point(x+3,y+1),point(x-1,y+7),point(x+4,y+12)])
        # Ruined right edge, darker return wall behind the outer shell.
        ppoly((60,41,44),[(right-1,-91),(right+15,-67),(right+17,16),(right+10,58),(right+23,100),(right+19,240),(right-1,248)])
        for y in range(-50,240,8):d.line(s,(40,29,33),point(right,y),point(right+15,y+2))

        # Missing upper masonry: the broken silhouette steps down toward the right,
        # revealing the sky and hills behind it, not a painted-on dark patch.
        rng=random.Random(914)
        for j in (2,4,7,9,11,12,13):
            a,b=xx[j:j+2]; bay=b-a; x=(a+b)/2
            for y,h in [(-24,73),(61,80),(153,88)]:
                if rng.random()<.32:continue
                side=rng.choice((-1,1)); px=x+side*bay*.36
                yy=y+rng.randint(8, max(9,h-18)); reach=rng.randint(5,11)
                # Small missing voussoirs and chipped jambs.
                pts=[(px-side*2,yy-6),(px+side*reach,yy-3),(px+side*(reach-3),yy+3),(px+side*(reach+1),yy+8),(px-side*3,yy+11)]
                ppoly((39,27,30),pts)
                d.lines(s,(154,105,91),False,[point(*v) for v in pts[1:]],1)
                d.lines(s,(65,43,44),False,[point(px+side*reach,yy-3),point(px+side*(reach+5),yy-11),point(px+side*(reach+2),yy-18)],1)
        # Long irregular fractures through the cornices and pilasters.
        for j,yy in [(3,45),(6,136),(9,46),(11,134),(13,229),(1,151)]:
            a,b=xx[j:j+2]; x=a+(b-a)*.19
            pts=[(x-6,yy-23),(x+2,yy-12),(x-3,yy-6),(x+5,yy+2),(x+1,yy+12),(x+8,yy+22)]
            d.lines(s,(39,25,30),False,[point(*v) for v in pts],2)
            d.lines(s,(137,91,82),False,[point(u+2,v) for u,v in pts],1)
            d.lines(s,(49,31,34),False,[point(x+5,yy+2),point(x+17,yy-1),point(x+23,yy+7)],1)
        # The outer wall has lost its upper-right corner. The exposed stone
        # edge has individual fractured courses, with a narrow shaded return.
        rim=[(right-115,-112),(right-115,-21),(right-106,-17),(right-108,4),
             (right-91,7),(right-92,23),(right-77,20),(right-74,40),
             (right-59,42),(right-62,54),(right-45,60),(right-47,75),
             (right-32,79),(right-34,96),(right-17,102),(right-20,121),
             (right-5,126),(right-8,145),(right+9,151),(right+8,171),
             (right+23,177),(right+23,247)]
        # No displaced pixels outside this jagged edge.
        d.polygon(s,(0,0,0,0),[point(*v) for v in rim]+[(w+30,360),(w+30,-150)])
        for (x0,y0),(x1,y1) in zip(rim,rim[1:]):
            if y0>235:break
            ppoly((77,51,50),[(x0-5,y0),(x0,y0),(x1,y1),(x1-5,y1)])
            d.line(s,(155,105,89),point(x0-5,y0),point(x1-5,y1),1)
            d.line(s,(39,26,29),point(x0-1,y0),point(x1-1,y1),1)
        # Broken masonry at the base, contained in the backdrop.
        for j in range(20):
            x=right-90+rng.randrange(102);y=236+rng.randrange(11);a=rng.randrange(4,13);b=rng.randrange(4,10)
            pts=[(x-a,y),(x-a//2,y-b),(x+a//3,y-b-2),(x+a,y-2),(x+a//2,y+2)]
            ppoly(rng.choice([(106,72,67),(87,59,60),(129,84,75)]),pts)
            d.lines(s,(51,34,38),True,[point(*v) for v in pts],1)

    def _lamp(self,s,x,base,h,tilt=0):
        d=pygame.draw; y=base-h; xx=x+tilt
        d.line(s,(32,24,34),(x,base),(xx,y+8),6)
        d.line(s,(115,83,102),(x-1,base-5),(xx-1,y+10),2)
        d.ellipse(s,(38,34,42),(x-8,base-4,16,7)); d.rect(s,(58,48,59),(x-5,base-11,10,8))
        halo=pygame.Surface((74,74),pygame.SRCALPHA)
        for rad in range(34,2,-2): d.circle(halo,(255,230,117,round(5+70*(1-rad/35)**2)),(37,37),rad)
        s.blit(halo,(xx-37,y-37))
        d.polygon(s,(41,34,41),[(xx-8,y-4),(xx,y-12),(xx+8,y-4),(xx+6,y+10),(xx-6,y+10)])
        d.polygon(s,(255,221,113),[(xx-4,y-3),(xx+4,y-3),(xx+3,y+6),(xx-3,y+6)]); d.line(s,(255,239,170),(xx,y-2),(xx,y+5),2)

    def _street(self,s,w):
        d=pygame.draw; r=random.Random(922); c=w//2
        d.polygon(s,(82,57,72),[(0,252),(w,252),(w,286),(0,286)])
        # right-side bushes/trees with lamps embedded, like the reference.
        for j in range(42):
            x=r.randrange(int(w*.82),w+26); y=r.randrange(148,246); a=r.randrange(8,24)
            d.ellipse(s,r.choice([(27,40,36),(37,58,44),(56,77,55)]),(x-a,y-a,a*2,a*2))
        pts=[(w-250,276),(w-183,244),(w-120,212),(w-61,200),(w,204),(w,286)]
        d.polygon(s,(82,58,75),pts); d.lines(s,(42,30,44),False,pts[:5],5)
        d.lines(s,(173,126,82),False,[(w-118,273),(w-86,245),(w-54,224),(w-15,216)],3)
        for j in range(9):
            x=w-180+j*21; y=round(242-j*4); d.line(s,(65,54,60),(x,y),(x-2,y-16),2)
        d.lines(s,(104,88,91),False,[(w-182,224),(w-95,208),(w,188)],3)
        # damaged cars and rubble to match the mugen stage.
        for x,y,k in [(c-228,261,1.05),(c-34,252,.62),(c+97,258,.72)]:
            def pt(a,b): return (round(x+a*k), round(y+b*k))
            d.ellipse(s,(31,26,35),(x-5,y-3,round(80*k),10))
            d.polygon(s,(121,111,111),[pt(0,0),pt(-2,-13),pt(10,-20),pt(22,-34),pt(48,-33),pt(61,-20),pt(72,-13),pt(70,0)])
            d.polygon(s,(41,47,56),[pt(13,-20),pt(24,-30),pt(46,-29),pt(56,-20)])
            d.line(s,(162,151,137),pt(38,-29),pt(37,-20),2); d.line(s,(71,62,65),pt(3,-11),pt(66,-9),2)
            for off in (10,51): d.ellipse(s,(26,24,31),(*pt(off,-7),round(13*k),round(12*k)))
        for j in range(122):
            x=r.randrange(w); y=r.randrange(252,283); a=r.randrange(3,16); b=r.randrange(3,10)
            pts=[(x-a,y),(x-a//2,y-b),(x+a//3,y-b+1),(x+a,y-2),(x+a//2,y+2)]
            col=r.choice([(103,82,88),(128,101,99),(76,61,73),(150,123,112)])
            d.polygon(s,col,pts); d.lines(s,(55,40,49),True,pts,1)
        for x,h,tilt in [(c-303,214,8),(c-150,76,0),(c+38,76,0),(c+185,81,-3),(c+320,135,35)]: self._lamp(s,x,267,h,tilt)
        # left leaning pink road sign.
        x=c-274; d.line(s,(133,80,106),(x,271),(x+12,118),8); d.line(s,(196,136,168),(x-1,268),(x+10,118),2)
        d.ellipse(s,(68,48,76),(x-5,100,35,32)); d.ellipse(s,(164,128,171),(x-2,103,29,26)); d.ellipse(s,(218,190,205),(x+1,106,22,19),1)

    def _road(self,s,w):
        d=pygame.draw; r=random.Random(194); c=w/2; back=279
        # big diagonal crosswalk bands like the screenshot.
        rows=[0,.10,.23,.42,.67,1]; cols=34
        def pos(j,q): return (round(c+(j/cols-.5)*(w+430*q)), round(back+(360-back)*q))
        for i in range(len(rows)-1):
            a,b=rows[i:i+2]
            for j in range(cols):
                k=r.randrange(-10,11); q=(a+b)/2; x=pos(j,q)[0]
                glow=math.exp(-((x-c)/350)**2)*q
                if j%6 in (0,1,2):
                    col=self.shade((198,178,139), round(26*q+k))
                else:
                    col=(round(124+78*q+18*glow+k), round(88+60*q+10*glow+k), round(87+24*q+k))
                pts=[pos(j,a),pos(j+1,a),pos(j+1,b),pos(j,b)]
                d.polygon(s,col,pts); d.lines(s,self.shade(col,-28),True,pts,1)
        # extra broken road patches and cracks.
        for j in range(330):
            x=r.randrange(w); y=r.randrange(back,360); a=r.randrange(1,6)
            d.line(s,r.choice([(123,93,85),(149,118,100),(95,71,75)]),(x,y),(x+a,y+r.randrange(-1,2)))
        for j in range(44):
            x=r.randrange(w); y=r.randrange(back,360); a=r.randrange(5,24)
            pts=[(x,y),(x+a//3,y-3),(x+a//2,y+2),(x+a,y-1)]
            d.lines(s,(79,55,60),False,pts); d.line(s,(98,72,70),pts[2],(x+a//2-3,y+7))
        # subtle warm light across the center road
        glow=pygame.Surface((w, INTERNAL_H), pygame.SRCALPHA)
        for rr in range(190, 10, -8):
            pygame.draw.ellipse(glow,(255,204,98,max(0,4-(190-rr)//18)),(c-rr*1.8, 260-rr*.18, rr*3.6, rr*0.9))
        s.blit(glow,(0,0))

    def draw(self,surf,cam_x,t):
        cam_x=max(0,min(self.width-INTERNAL_W,cam_x)); surf.blit(self.sky,(0,0))
        # Moon and clouds over the stage, matching the greenish JoJo night.
        moon=pygame.Surface((180,180), pygame.SRCALPHA)
        pygame.draw.circle(moon,(180,220,170,80),(90,90),58)
        pygame.draw.circle(moon,(166,205,156,135),(90,90),50)
        pygame.draw.circle(moon,(210,238,205,32),(90,90),72)
        surf.blit(moon,(210,18))
        # stylized clouds
        for x,y,sc in [(20,18,1.1),(88,35,.85),(420,28,1.0),(520,58,.72)]:
            for dx,dy,rw,rh,col in [(0,0,66,20,(114,157,173)),(34,-4,54,18,(132,176,190)),(72,2,58,18,(106,148,165))]:
                pygame.draw.ellipse(surf,col,(x+dx,y+dy,int(rw*sc),int(rh*sc)))
        for layer,factor in ((self.far,.13),(self.mid,.32),(self.near,.55),(self.floor,1.)):
            surf.blit(layer,(-int(cam_x*factor),0))


class LeafVillageArena(Stage):
    """Mirante de Konoha: cenário procedural, sem texturas externas."""
    id = 'vila_da_folha'
    name = 'Vila da Folha'
    width = 1120
    fighter_bounds = (35,1085)

    def __init__(self):
        self.sky = ui.gradient(INTERNAL_W, INTERNAL_H, (38,133,224),(190,227,217))
        self.far = self.layer(.15,self._mountain)
        self.city = self.layer(.40,self._village)
        self.rail = self.layer(1.,self._terrace)
        r=random.Random(29)
        self.clouds=[(r.randrange(0,820),r.randrange(8,95),r.randrange(34,86),r.uniform(1,3)) for _ in range(12)]

    @staticmethod
    def _shade(c,k):
        return tuple(max(0,min(255,v+k)) for v in c)

    def _face(self,s,x,y,scale,kind):
        # Local coordinates: carved heads, with planar relief and cast shadows.
        d=pygame.draw
        def p(a,b):return (round(x+a*scale),round(y+b*scale))
        def poly(c,pts):d.polygon(s,c,[p(a,b) for a,b in pts])
        def line(c,pts,n=1):d.lines(s,c,False,[p(a,b) for a,b in pts],max(1,round(n*scale)))
        dark=(115,112,75); shade=(151,145,102); mid=(192,178,122); lit=(224,209,155); hi=(241,222,166); deep=(93,100,71)
        # Carved silhouette, including the surrounding recessed stone.
        poly(deep,[(-25,-29),(-17,-44),(13,-46),(26,-29),(27,9),(15,31),(-1,36),(-18,26),(-28,4)])
        if kind==0: # Hashirama: long hair and forehead plate
            poly(shade,[(-25,-27),(-19,-42),(4,-47),(20,-36),(25,-17),(24,22),(13,35),(9,3),(-14,3),(-18,35),(-28,22)])
            poly(lit,[(-24,-27),(-17,-39),(4,-44),(19,-33),(20,-23),(-21,-22)])
        elif kind==1: # Tobirama: pointed hair and side guards
            poly(mid,[(-27,-20),(-28,-40),(-15,-32),(-12,-48),(-2,-37),(8,-51),(13,-34),(25,-43),(22,-24),(28,-16),(19,-9),(-21,-11)])
            poly(hi,[(-28,-40),(-15,-32),(-12,-48),(-2,-37),(8,-51),(8,-29),(-9,-19),(-24,-24)])
            poly(shade,[(-26,-16),(-17,-22),(-17,17),(-23,10)])
        elif kind==2: # Hiruzen: rounded helmet
            poly(mid,[(-26,-19),(-27,-31),(-18,-43),(1,-47),(20,-40),(27,-26),(23,-15)])
            poly(lit,[(-26,-29),(-17,-40),(1,-45),(15,-38),(18,-27),(-10,-25)])
        else: # Minato: distinctive spiked hair
            poly(mid,[(-30,-22),(-32,-41),(-19,-33),(-21,-50),(-5,-37),(3,-56),(8,-38),(23,-51),(20,-34),(34,-37),(25,-19),(29,-9),(13,-15),(-16,-12)])
            poly(hi,[(-32,-41),(-19,-33),(-21,-50),(-5,-37),(3,-56),(5,-32),(-9,-19),(-24,-23)])
        # Head planes, jaw and neck.
        poly(mid,[(-19,-23),(16,-24),(21,-12),(18,8),(10,23),(0,28),(-12,22),(-21,7),(-23,-8)])
        poly(lit,[(-19,-22),(-3,-26),(2,-13),(-6,-5),(-5,6),(-12,10),(-8,20),(-15,17),(-21,6),(-23,-8)])
        poly(shade,[(8,-23),(17,-21),(21,-10),(18,8),(10,23),(0,28),(5,15),(10,4),(6,-5)])
        poly(dark,[(-12,22),(0,28),(10,23),(14,34),(-9,35)])
        # Forehead plate, brows, eyes, nose and mouth.
        if kind!=3:
            poly(dark,[(-22,-23),(17,-24),(18,-14),(-20,-13)])
            poly(lit,[(-20,-22),(15,-23),(16,-17),(-19,-16)])
            line(shade,[(-6,-20),(0,-21),(4,-19),(0,-17),(-2,-19)],1)
        line(dark,[(-18,-10),(-9,-12),(-3,-9)],2)
        line(dark,[(3,-9),(10,-12),(16,-10)],2)
        poly(deep,[(-16,-7),(-10,-9),(-4,-7),(-10,-5)])
        poly(deep,[(4,-7),(10,-9),(15,-7),(10,-5)])
        line(lit,[(-15,-5),(-7,-4)],1);line(mid,[(5,-5),(12,-5)],1)
        poly(lit,[(-1,-8),(-4,6),(2,9),(5,5),(2,-7)])
        poly(dark,[(2,-7),(5,5),(2,9),(-3,7),(1,6)])
        line(dark,[(-7,14),(-1,12),(5,14),(9,13)],2)
        line(lit,[(-6,16),(4,17)],1)
        line(shade,[(-17,2),(-12,9),(-11,13)],1)
        if kind==2:line(dark,[(-14,17),(-9,23),(0,26),(9,21),(14,16)],2)
        if kind==1:
            line(shade,[(-15,-2),(-16,7)],2);line(shade,[(15,-2),(14,7)],2)
        line(shade,[(-16,-29),(-11,-34),(-7,-34)],1)

    def _mountain(self,s,w):
        d=pygame.draw;r=random.Random(184); c=w//2
        # Forested crest and broad irregular sandstone escarpment.
        tops=[]
        for x in range(-20,w+26,13):
            y=112+round(9*math.sin(x*.024)+5*math.sin(x*.077))+r.randrange(-4,5)
            tops.append((x,y))
            d.ellipse(s,(62,130,104),(x-12,y-12,27,21))
            d.ellipse(s,(86,159,111),(x-9,y-13,17,13))
        d.polygon(s,(167,165,112),tops+[(w+30,243),(-20,243)])
        for i in range(len(tops)-1):
            x,y=tops[i];x2,y2=tops[i+1];a=r.randrange(12,28);end=223+r.randrange(-7,17)
            base=r.choice([(212,193,133),(197,180,123),(184,174,116),(157,155,104),(225,205,144)]) if x<c+110 else r.choice([(120,139,108),(105,129,102),(139,147,105)])
            pts=[(x-5,y+4),(x2+3,y2),(x2+4,y2+31),(x2-a//3,end-20),(x2+2,end),(x-a,end)]
            d.polygon(s,base,pts)
            d.polygon(s,self._shade(base,-35),[(x2,y2),(x2+6,y2+33),(x2-a//3,end-20),(x2+2,end),(x2-10,end),(x2-13,y2+43)])
            d.line(s,self._shade(base,22),(x,y+5),(x-a+5,end-7),2)
            for _ in range(6):
                xx=x+r.randrange(-4,9);yy=r.randrange(max(125,y+15),end-5)
                d.line(s,self._shade(base,-20),(xx,yy),(xx-r.randrange(1,6),yy+r.randrange(4,15)))
        # Large relief recess, then the four individual Hokage faces.
        d.polygon(s,(147,145,99),[(c-132,204),(c-122,156),(c-105,129),(c-79,113),(c-62,127),(c-25,119),(c+19,104),(c+45,111),(c+71,109),(c+107,124),(c+132,139),(c+122,236),(c-124,236)])
        for j in range(40):
            xx=c+r.randrange(-124,125);yy=r.randrange(128,229)
            if min(abs(xx-(c+k)) for k in (-88,-31,26,84))>27:
                d.polygon(s,r.choice([(163,158,108),(126,132,90),(177,168,113)]),[(xx,yy),(xx+5,yy-10),(xx+9,yy+9),(xx+4,yy+17)])
        for x,y,k,z in [(c-88,151,0,1.03),(c-31,169,1,.86),(c+26,143,2,1.03),(c+84,168,3,.90)]:
            self._face(s,x,y,z,k)
        # Fine fissures and talus around the monument, never across eyes.
        for x in (c-124,c-57,c+2,c+56,c+118):
            d.lines(s,(111,123,87),False,[(x,128),(x-5,151),(x+2,168),(x-3,194),(x+6,219)],2)
        for x in range(-8,w+12,12):
            y=r.randrange(218,240);d.ellipse(s,r.choice([(44,113,87),(59,139,98),(77,150,96)]),(x-7,y-10,26,23))

    def _tree(self,s,r,x,y,a):
        d=pygame.draw;d.rect(s,(94,103,61),(x-2,y-a,4,a+4))
        for dx,dy,rr in [(-a*.5,-a*.5,a*.65),(a*.5,-a*.45,a*.65),(0,-a*.9,a*.8),(0,-a*.3,a*.7)]:
            xx=round(x+dx);yy=round(y+dy);rr=round(rr)
            d.circle(s,(30,107,67),(xx,yy),rr)
            d.circle(s,(55,151,76),(xx-2,yy-3),max(2,rr-3))
            d.circle(s,(96,184,81),(xx-rr//3,yy-rr//3),max(2,rr//2))

    def _house(self,s,x,y,w,h,roof,wall,roundhouse=False):
        d=pygame.draw
        dark=self._shade(wall,-45); light=self._shade(wall,19)
        d.rect(s,dark,(x,y-h,w,h));d.rect(s,wall,(x,y-h,w-8,h));d.rect(s,light,(x+3,y-h+3,5,h-4))
        if roundhouse:
            d.ellipse(s,dark,(x,y-10,w,17));d.ellipse(s,roof,(x-5,y-h-10,w+10,22));d.ellipse(s,self._shade(roof,34),(x-5,y-h-14,w+10,17));d.ellipse(s,(225,222,168),(x+2,y-h-12,w-4,10),2)
        else:
            d.polygon(s,self._shade(roof,-30),[(x-7,y-h),(x+4,y-h-16),(x+w-8,y-h-16),(x+w+6,y-h)])
            d.polygon(s,roof,[(x-7,y-h),(x+4,y-h-16),(x+w-8,y-h-16),(x+w-1,y-h-4)])
            for xx in range(x+3,x+w-6,7):d.line(s,self._shade(roof,17),(xx,y-h-13),(xx-5,y-h-3))
        for yy in range(y-h+9,y-7,14):
            for xx in range(x+9,x+w-10,13):
                d.rect(s,self._shade(wall,15),(xx-1,yy-1,9,10));d.rect(s,(65,102,106),(xx,yy,7,8));d.line(s,(150,187,168),(xx+3,yy),(xx+3,yy+7))
        if w>38:d.rect(s,dark,(x+w//2-4,y-13,9,13))

    def _village(self,s,w):
        d=pygame.draw;r=random.Random(735);c=w//2
        roofs=[(48,151,142),(194,108,49),(210,157,56),(69,144,170),(159,82,58),(93,145,99)]
        walls=[(213,204,155),(186,190,150),(229,216,171),(153,181,170),(205,178,141)]
        # Dense distant rooftops and tree canopy.
        for row in range(3):
            y=222+row*15
            for x in range(-25,w+30,22+row*5):
                xx=x+r.randrange(-5,7);ww=r.randrange(18,31)+row*3;hh=r.randrange(12,24)+row*3
                self._house(s,xx,y+r.randrange(-6,7),ww,hh,r.choice(roofs),r.choice(walls),r.random()<.22)
                if r.random()<.6:self._tree(s,r,xx+ww,y+4,r.randrange(6,12)+row*2)
        # Recognizable central Hokage administration building with round red roof.
        x=c-49;y=267
        d.rect(s,(167,92,48),(x,y-34,98,34));d.ellipse(s,(190,106,49),(x,y-9,98,15))
        d.ellipse(s,(122,73,43),(x-9,y-42,116,24));d.ellipse(s,(225,164,64),(x-9,y-46,116,22));d.ellipse(s,(243,190,88),(x-4,y-44,106,11),2)
        d.rect(s,(183,85,53),(c-27,y-67,54,29));d.ellipse(s,(220,179,106),(c-27,y-73,54,13))
        for j in range(5):d.line(s,(241,226,181),(c-23+j*11,y-71),(c-19+j*9,y-88),3)
        d.circle(s,(231,184,112),(c,y-51),9);d.circle(s,(157,79,55),(c,y-51),7,1)
        d.lines(s,(151,67,48),False,[(c,y-57),(c-2,y-49),(c-6,y-45),(c-1,y-49),(c+5,y-45)],2)
        for j in range(8):d.rect(s,(114,78,45),(x+8+j*11,y-23,3,9))
        # Foreground houses and trees around the administration complex.
        for xx,yy,ww,hh,rc,wc,roundh in [(34,281,72,45,roofs[2],walls[0],True),(127,278,68,56,roofs[1],walls[2],True),(c-177,279,61,38,roofs[2],walls[1],True),(c+75,282,67,45,roofs[3],walls[0],False),(c+160,280,55,65,roofs[4],walls[2],False),(w-90,280,75,61,roofs[1],walls[1],False)]:
            self._house(s,xx,yy,ww,hh,rc,wc,roundh)
        for xx,yy,a in [(12,278,24),(c-205,260,32),(c-126,274,22),(c+52,280,19),(c+146,259,27),(w-12,279,25)]:self._tree(s,r,xx,yy,a)

    def _terrace(self,s,w):
        d=pygame.draw;r=random.Random(313)
        # Rooftop terrace, unobstructed at the existing ground anchor.
        for y in range(279,360):
            q=(y-279)/81;d.line(s,(round(224-34*q),round(224-32*q),round(174-27*q)),(0,y),(w,y))
        for x in range(-300,w+300,120):
            d.line(s,(154,165,120),(round(w/2+(x-w/2)*.65),280),(x,359))
        for y in (296,328):d.line(s,(158,165,122),(0,y),(w,y))
        for _ in range(1500):
            x=r.randrange(w);y=r.randrange(282,360);k=r.randrange(-10,11);q=(y-279)/81
            c=(round(224-34*q+k),round(224-32*q+k),round(174-27*q+k));d.line(s,c,(x,y),(x+r.randrange(1,6),y))
        # Railing and small cast shadows, behind fighters.
        for x in range(8,w,45):
            d.polygon(s,(162,171,123),[(x-2,280),(x+3,280),(x+19,291),(x+14,291)])
            d.rect(s,(43,51,40),(x-2,242,5,38));d.rect(s,(128,139,104),(x-2,243,1,34));d.rect(s,(60,65,45),(x-4,277,9,3))
        d.rect(s,(40,50,37),(0,239,w,5));d.rect(s,(154,165,113),(0,239,w,1));d.rect(s,(131,145,100),(0,279,w,2))

    def draw(self,surf,cam_x,t):
        cam_x=max(0,min(self.width-INTERNAL_W,cam_x));surf.blit(self.sky,(0,0))
        d=pygame.draw
        for x,y,a,sp in self.clouds:
            x=round((x+t*sp-cam_x*.06)%840)-100
            for dx,dy,ww,hh in [(-a//4,12,a//2,16),(0,8,a,22),(a//4,-11,a//2,37),(a//2,-1,a//2,26),(a//6,1,a//2,30),(a//8,-7,a//3,25)]:
                d.ellipse(surf,(160,204,213),(x+dx,y+dy,ww,hh))
            for dx,dy,ww,hh in [(0,7,a//2,16),(a//4,-11,a//2,27),(a//2,-1,a//2,18),(a//8,-6,a//3,20),(a//3,-15,a//4,18)]:
                d.ellipse(surf,(229,239,218),(x+dx,y+dy,ww,hh))
                d.ellipse(surf,(249,247,215),(x+dx,y+dy-1,max(3,ww*2//3),max(4,hh//2)))
        for layer,factor in ((self.far,.15),(self.city,.40),(self.rail,1.)):
            surf.blit(layer,(-int(cam_x*factor),0))


class HospitalRooftopArena(LeafVillageArena):
    """Terraço do hospital de Konoha."""
    id = 'terraco_hospital'
    name = 'Terraço do Hospital'
    width = 960
    fighter_bounds = (35, 925)

    def __init__(self):
        self.sky = ui.gradient(INTERNAL_W, INTERNAL_H, (34,112,194), (161,204,212))
        self.far = self.layer(.15, self._mountain)
        self.city = self.layer(.40, self._hospital_view)
        self.fence = self.layer(1., self._fence)
        self.floor = self.layer(1., self._roof_floor)
        self.clothes_frames = [self.layer(1., lambda s,w,i=i: self._laundry(s,w,i*math.tau/12)) for i in range(12)]

    def _hospital_view(self,s,w):
        self._village(s,w)
        d=pygame.draw
        # The neighbouring hospital wing, above the village rooftops.
        x=w-119
        d.polygon(s,(102,120,105),[(x,103),(x+75,82),(w+25,96),(w+25,257),(x,257)])
        d.polygon(s,(224,212,164),[(x+8,112),(x+79,91),(w+20,104),(w+20,252),(x+8,252)])
        d.polygon(s,(52,88,97),[(x-7,107),(x+69,70),(w+24,76),(w+24,91),(x+72,89)])
        d.line(s,(123,170,177),(x-4,105),(x+69,73),3)
        for yy in (121,166,207):
            d.polygon(s,(111,109,83),[(x+8,yy+33),(w+21,yy+23),(w+21,yy+28),(x+8,yy+38)])
            for xx in range(x+18,w+18,30):
                d.rect(s,(102,112,93),(xx-2,yy-2,21,24));d.rect(s,(43,77,78),(xx,yy,17,19));d.line(s,(155,183,159),(xx+8,yy),(xx+8,yy+18));d.line(s,(134,157,144),(xx,yy+10),(xx+16,yy+10))
        d.polygon(s,(174,106,47),[(x-31,189),(x+35,151),(w+25,167),(w+25,193),(x-25,209)])
        d.polygon(s,(235,171,66),[(x-31,189),(x+35,151),(w+25,167),(x+38,184)])
        for j in range(9):d.line(s,(196,129,47),(x+35+j*11,153+j*2),(x-23+j*15,191-j))
        d.line(s,(245,194,93),(x-31,189),(x+38,184),2)

    def _fence(self,s,w):
        d=pygame.draw;top=21;bottom=246;step=13
        # Chain-link screen: two clipped diagonal families, translucent so the village shows through.
        for slope in (-1,1):
            for a in range(-320,w+320,step):
                x0=a;x1=a+slope*(bottom-top)*.77
                # Endpoints remain inside the height band; surface clips the sides.
                d.line(s,(28,66,62,105),(round(x0),top),(round(x1),bottom),1)
                d.line(s,(136,174,142,90),(round(x0)+1,top),(round(x1)+1,bottom),1)
        for x in range(22,w+100,260):
            d.line(s,(44,79,76),(x,top),(x,bottom),11)
            d.line(s,(110,146,120),(x-3,top),(x-3,bottom),3)
            d.line(s,(65,101,83),(x+3,top),(x+3,bottom),2)
            d.line(s,(59,92,82),(x,top),(x-15,-12),8)
            d.line(s,(121,155,125),(x-3,top),(x-17,-12),2)
            d.rect(s,(91,122,105),(x-8,top-4,16,12))
            d.rect(s,(61,92,84),(x-7,bottom-4,14,5))
        d.rect(s,(49,84,75),(0,16,w,10));d.rect(s,(113,149,117),(0,17,w,3));d.rect(s,(74,110,89),(0,22,w,3))
        for x in range(0,w,27):d.line(s,(64,97,83),(x,19),(x,24))
        d.line(s,(47,85,77,135),(0,130),(w,130),2)
        d.rect(s,(55,85,81),(0,bottom-4,w,5))

    def _roof_floor(self,s,w):
        d=pygame.draw;r=random.Random(337);back=249
        for y in range(back,360):
            q=(y-back)/(360-back);col=(round(145-35*q),round(157-32*q),round(157-26*q));d.line(s,col,(0,y),(w,y))
        for y in (262,285,319,351):
            d.line(s,(91,111,116),(0,y),(w,y));d.line(s,(159,170,169),(0,y+1),(w,y+1))
        for x in range(-300,w+320,126):
            a=round(w/2+(x-w/2)*.64);d.line(s,(91,109,115),(a,back),(x,359),1)
            d.line(s,(148,163,163),(a+1,back),(x+1,359))
        for _ in range(950):
            x=r.randrange(w);y=r.randrange(253,360);q=(y-back)/111;k=r.randint(-8,8)
            c=(round(145-35*q+k),round(157-32*q+k),round(157-26*q+k));d.line(s,c,(x,y),(x+r.randrange(1,5),y))
        # The low concrete parapet separates the fence from the rooftop.
        d.rect(s,(83,106,110),(0,244,w,12));d.rect(s,(177,190,183),(0,244,w,3));d.rect(s,(115,137,138),(0,248,w,4));d.rect(s,(63,88,93),(0,254,w,2))
        # Soft broad shadow across the front edge of the roof.
        shadow=pygame.Surface((w,360),pygame.SRCALPHA)
        for y in range(325,360):d.line(shadow,(28,50,63,round(48*(y-325)/35)),(0,y),(w,y))
        s.blit(shadow,(0,0))

    def _laundry(self,s,w,phase):
        d=pygame.draw;c=w//2
        # Two drying racks, framing the arena without obscuring the middle.
        for side in (-1,1):
            cx=c+side*278;left=cx-49;right=cx+49;y=184
            for x in (left,right):
                d.ellipse(s,(32,61,64,75),(x-14,302,28,7))
                d.line(s,(45,87,83),(x,y-5),(x,304),5);d.line(s,(104,151,133),(x-1,y-4),(x-1,300),2)
                d.line(s,(58,101,95),(x,294),(x-10,307),3);d.line(s,(58,101,95),(x,294),(x+11,307),3)
                d.rect(s,(76,115,103),(x-5,y-7,10,7))
            d.line(s,(35,73,77),(left-5,y),(right+5,y),4);d.line(s,(141,174,161),(left-5,y-1),(right+5,y-1),1)
            for j in range(2):
                x=left+7+j*48;a=38;h=68+(j%2)*7;wind=round(4*math.sin(phase+j*.9+side))
                pts=[(x,y),(x+a,y),(x+a-3+wind,y+19),(x+a+wind,y+h-5),(x+a//2+wind,y+h),(x-3+wind,y+h-4),(x+3,y+22)]
                d.polygon(s,(208,217,217),pts);d.polygon(s,(244,247,243),[(x,y),(x+a-4,y),(x+a-11+wind,y+26),(x+wind+12,y+h-3),(x-3+wind,y+h-4),(x+3,y+22)])
                d.polygon(s,(174,189,194),[(x+a-4,y+3),(x+a-8+wind,y+28),(x+a//2+wind,y+h),(x+a+wind,y+h-5),(x+a-3+wind,y+19)])
                d.lines(s,(230,236,234),False,[(x+12,y+4),(x+9+wind,y+27),(x+15+wind,y+h-5)],2)
                for dx in (4,a-8):d.rect(s,(154,139,95),(x+dx,y-3,3,7))

    def draw(self,surf,cam_x,t):
        cam_x=max(0,min(self.width-INTERNAL_W,cam_x));surf.blit(self.sky,(0,0))
        for layer,factor in ((self.far,.15),(self.city,.40),(self.fence,1.),(self.floor,1.)):
            surf.blit(layer,(-int(cam_x*factor),0))
        surf.blit(self.clothes_frames[int(t*5)%len(self.clothes_frames)],(-int(cam_x),0))


class HiddenRainVillageArena(Stage):
    """Amegakure: industrial canyon, broken masonry and flooded street."""
    id = 'aldeia_chuva'
    name = 'Aldeia Oculta da Chuva'
    width = 960
    fighter_bounds = (40, 920)
    horizon = 235

    def __init__(self):
        self.sky = ui.gradient(INTERNAL_W, INTERNAL_H, (58,65,86), (48,57,77))
        self.city = self.layer(.42,self._city)
        self.debris = self.layer(.65,self._debris)
        self.water = self.layer(1.,self._water)
        # The reflection is derived from the actual architecture, not a separate picture.
        w=self.city.get_width(); base=pygame.Surface((w,235))
        base.blit(self.city,(0,0))
        reflected=pygame.transform.flip(base,False,True)
        self.reflection=pygame.transform.scale(reflected,(w,125))
        self.tint=pygame.Surface((640,125),pygame.SRCALPHA)
        for y in range(125):
            pygame.draw.line(self.tint,(33+int(y*.12),49+int(y*.12),68+int(y*.15),170+int(y*.40)),(0,y),(639,y))
        r=random.Random(718)
        self.rain=[(r.randrange(700),r.randrange(420),r.randrange(8,21),r.randrange(170,270)) for _ in range(100)]
        self.ripples=[(r.randrange(960),r.randrange(240,354),r.random(),r.randrange(5,19)) for _ in range(60)]

    @staticmethod
    def _shade(c,k):return tuple(max(0,min(255,v+k)) for v in c)

    def _pipe(self,s,pts,radius,metal=(57,65,79)):
        d=pygame.draw
        pts=[(int(x),int(y)) for x,y in pts]
        for off,col,width in [(0,self._shade(metal,-17),radius+4),(0,metal,radius),(-2,self._shade(metal,13),max(2,radius//2)),(-4,self._shade(metal,23),2)]:
            pp=[(x+off,y+off) for x,y in pts]
            d.lines(s,col,False,pp,width)
            for x,y in pp[1:-1]:d.circle(s,col,(x,y),width//2)
        for x,y in pts[1:-1:2]:
            d.circle(s,self._shade(metal,-8),(x,y),radius//2+2,2)

    def _face(self,s,poly,base,seed):
        # All texture is clipped to the polygon using a point-in-polygon test.
        d=pygame.draw;r=random.Random(seed)
        d.polygon(s,base,poly)
        x0=min(x for x,y in poly);x1=max(x for x,y in poly);y0=min(y for x,y in poly);y1=max(y for x,y in poly)
        def inside(x,y):
            hit=False
            for i,(a,b) in enumerate(poly):
                c,e=poly[i-1]
                if (b>y)!=(e>y) and x<(c-a)*(y-b)/(e-b)+a:hit=not hit
            return hit
        for _ in range(int((x1-x0)*(y1-y0)/36)):
            x=r.randrange(x0,x1);y=r.randrange(y0,y1);length=r.randrange(2,15)
            if inside(x,y) and inside(x,y+length):
                d.line(s,self._shade(base,r.choice((-7,-5,-3,4,6))),(x,y),(x,y+length))
        for y in range(y0+24,y1,43):
            spans=[x for x in range(x0,x1) if inside(x,y)]
            if spans:
                d.line(s,self._shade(base,-9),(spans[0],y),(spans[-1],y));d.line(s,self._shade(base,5),(spans[0],y+1),(spans[-1],y+1))
        d.lines(s,self._shade(base,-9),True,poly,1)

    def _city(self,s,w):
        d=pygame.draw;c=w//2;r=random.Random(31)
        # Dim misty gap between very tall buildings, all tops outside the frame.
        for y in range(235):
            q=y/235;d.line(s,(int(73-14*q),int(80-10*q),int(103-4*q)),(0,y),(w,y))
        for x,y,ww,col in [(c-52,54,28,(62,70,94)),(c-26,17,38,(68,75,97)),(c+10,-10,29,(52,61,82)),(c+34,35,30,(59,66,85))]:
            d.rect(s,col,(x,y,ww,235-y));d.polygon(s,self._shade(col,-12),[(x+ww-8,y),(x+ww,y),(x+ww,235),(x+ww-8,235)])
            for yy in range(y+14,235,22):
                d.rect(s,self._shade(col,-17),(x+4,yy,ww-12,8));d.line(s,self._shade(col,12),(x+2,yy-3),(x+ww-2,yy-3))
        # Narrow central tower, tanks and catwalks visible through the alley.
        x=c-15
        d.rect(s,(41,49,71),(x,92,29,143));d.polygon(s,(54,64,86),[(x-4,95),(x+14,71),(x+33,95)])
        d.rect(s,(79,91,118),(x+5,96,4,133))
        for y in range(101,231,19):
            d.rect(s,(31,40,60),(x+3,y,24,9));d.rect(s,(66,78,103),(x-3,y+10,36,3))
            d.line(s,(37,47,71),(x-3,y+10),(x+32,y+10),2)
        self._pipe(s,[(c-32,235),(c-32,157),(c-25,149),(c-25,115)],9,(66,91,119))
        # Left building: huge street-facing concrete wall and a receding side plane.
        self._face(s,[(0,-10),(c-142,-10),(c-142,209),(0,238)],(74,80,96),71)
        self._face(s,[(c-142,-10),(c-65,26),(c-65,235),(c-142,209)],(59,67,87),72)
        self._face(s,[(c-65,26),(c-41,65),(c-41,235),(c-65,235)],(83,93,115),73)
        for x in (18,57,110,c-169):
            d.rect(s,(43,52,69),(x,-5,16,91));d.rect(s,(83,90,110),(x+3,-5,3,91))
        # Massive horizontal balcony ledges cast shadows.
        for y in (85,99,190):
            d.polygon(s,(43,51,68),[(0,y),(c-142,y),(c-65,y+22),(c-65,y+30),(c-142,y+8),(0,y+8)])
            d.lines(s,(97,105,124),False,[(0,y),(c-142,y),(c-65,y+22)],2)
        self._pipe(s,[(-15,42),(93,42),(109,47),(118,58),(118,82)],13,(63,73,91))
        self._pipe(s,[(5,76),(161,76),(177,87),(177,139),(203,150),(203,232)],14,(74,80,98))
        self._pipe(s,[(c-125,0),(c-125,80),(c-111,92),(c-89,101),(c-89,146)],11,(72,82,102))
        for x in (29,79,130,181):
            d.rect(s,(43,53,70),(x,51,3,33));d.line(s,(105,111,126),(x+3,52),(x+3,81))
        d.polygon(s,(104,112,128),[(c-204,33),(c-172,43),(c-172,63),(c-204,51)])
        # Right wall, deep shadow at the corner and battered concrete panels.
        self._face(s,[(c+48,0),(c+144,-30),(c+144,220),(c+48,235)],(49,57,76),75)
        self._face(s,[(c+144,-30),(w,-30),(w,239),(c+144,220)],(72,80,99),76)
        self._face(s,[(c+95,-5),(c+125,-5),(c+125,222),(c+95,230)],(53,62,83),77)
        for xx in range(c+160,w,62):
            d.line(s,(51,61,79),(xx,0),(xx,220),2)
            for yy in range(24,210,43):d.circle(s,(97,106,124),(xx+5,yy),2)
        self._pipe(s,[(w-18,134),(c+205,134),(c+183,143),(c+183,190)],19,(67,75,92))
        self._pipe(s,[(w-41,0),(w-41,52),(w-29,66),(w-29,229)],15,(53,65,89))
        # Exposed vertical drain with faint blue water.
        x=w-87;d.rect(s,(34,45,67),(x,79,20,150));d.polygon(s,(49,65,91),[(x-6,79),(x+4,64),(x+20,67),(x+25,91),(x+19,102),(x,95)])
        d.rect(s,(64,96,134),(x+5,102,10,127));d.line(s,(91,129,164),(x+6,104),(x+6,228),2)
        # Broken wall seams and branching cracks.
        for x,y,k in [(35,104,1),(96,142,-1),(c-166,104,1),(c+200,74,-1),(w-54,44,1),(w-117,170,1)]:
            pts=[(x,y),(x+9*k,y+10),(x+3*k,y+20),(x+20*k,y+31),(x+15*k,y+44)]
            d.lines(s,(44,51,69),False,pts,2);d.lines(s,(98,104,120),False,[(a+1,b+1) for a,b in pts]);d.line(s,(45,52,69),pts[2],(x-15*k,y+29))
        # Soft shadow across upper walls and the recessed sides of the alley.
        tone=pygame.Surface((w,235),pygame.SRCALPHA)
        for y in range(235):
            for x in range(0,w,6):
                a=int(12+25*(1-y/235)+18*abs(x-c)/c)
                d.rect(tone,(17,24,44,a),(x,y,6,1))
        s.blit(tone,(0,0))
        # Soft blue atmospheric depth, strongest down the passage.
        mist=pygame.Surface((w,235),pygame.SRCALPHA)
        for yy in range(235):
            for xx in range(c-65,c+67,4):
                a=int(22*max(0,1-abs(xx-c)/67)*(0.4+yy/235*.6))
                d.rect(mist,(112,137,173,a),(xx,yy,4,1))
        s.blit(mist,(0,0))

    def _rock(self,s,r,x,y,a,b):
        d=pygame.draw;col=r.choice([(54,61,76),(65,73,89),(76,82,96),(84,91,105),(48,55,72)])
        pts=[(x-a,y-b//3),(x-a//2,y-b),(x+a//4,y-b+r.randrange(-3,6)),(x+a,y-b//2),(x+a//2,y),(x-a//3,y+2)]
        d.polygon(s,self._shade(col,-15),[(u+2,v+3) for u,v in pts]);d.polygon(s,col,pts)
        d.polygon(s,self._shade(col,15),pts[:4]+[(x,y-b//2)])
        d.polygon(s,self._shade(col,-12),[pts[3],pts[4],pts[5],(x,y-b//2)])
        d.lines(s,self._shade(col,-20),True,pts,1)
        d.lines(s,self._shade(col,25),False,pts[:3])
        if a>14:d.lines(s,self._shade(col,-13),False,[(x-a//3,y-b+3),(x-2,y-b//2),(x+4,y-b//3),(x+2,y)])
        for _ in range(a//2):
            u=x+r.randrange(-a//2,max(1,a//2));v=y-r.randrange(3,max(4,b//2));d.line(s,self._shade(col,r.randrange(-10,10)),(u,v),(u+2,v))

    def _debris(self,s,w):
        d=pygame.draw;r=random.Random(941);c=w//2
        # Collapsed concrete on the left and right, with a clear alley in the middle.
        for side in (-1,1):
            def p(x,y):return (c+side*x,y)
            pts=[p(350,248),p(360,163),p(309,156),p(282,172),p(262,166),p(218,190),p(195,184),p(163,211),p(127,227),p(108,244)]
            if side<0:pts=[p(350,247),p(360,184),p(306,167),p(267,181),p(228,176),p(204,205),p(168,213),p(131,239)]
            d.polygon(s,(43,50,67),pts)
            for _ in range(30):
                a=r.randrange(12,39);offset=r.randrange(145,365);y=r.randrange(195,252)-int((offset-145)*.10)
                self._rock(s,r,c+side*offset,y,a,r.randrange(15,42))
            # Slanted slabs, exposed metal rods and damaged piping.
            for offset,y,a,b in [(242,208,45,41),(315,213,49,31),(180,235,32,22)]:self._rock(s,r,c+side*offset,y,a,b)
            for _ in range(18):
                x=c+side*r.randrange(160,370);y=r.randrange(180,238)
                d.line(s,(39,44,57),(x,y),(x+side*r.randrange(6,21),y-r.randrange(5,20)),2)
        # Two thick torn drain pipes extending from piles into the water.
        self._pipe(s,[(c-250,245),(c-211,232),(c-182,235),(c-151,251)],23,(68,67,72))
        d.ellipse(s,(35,40,52),(c-160,241,17,24));d.ellipse(s,(91,90,93),(c-160,241,17,24),2)
        self._pipe(s,[(c+80,184),(c+113,206),(c+156,236)],18,(65,65,70))
        self._pipe(s,[(c+275,236),(c+241,230),(c+210,245),(c+176,259)],30,(61,59,66))
        d.ellipse(s,(31,37,49),(c+164,246,22,28));d.ellipse(s,(92,86,88),(c+164,246,22,28),3)
        for x,y,a,b in [(c-318,254,42,18),(c-217,258,29,15),(c+275,262,46,16),(c+340,244,28,24)]:self._rock(s,r,x,y,a,b)

    def _water(self,s,w):
        # irregular long wave facets, no artificial straight reflection bars.
        d=pygame.draw;r=random.Random(853)
        # Broad, overlapping blue-grey swells become larger toward the camera.
        for _ in range(330):
            y=r.randrange(235,360);q=(y-235)/125;x=r.randrange(-60,w+60);a=r.randrange(12,30)+int(q*60);h=2+int(q*9)
            col=r.choice([(89,108,131,45),(106,128,150,38),(34,50,72,65),(73,92,118,62),(46,60,80,70)])
            d.polygon(s,col,[(x-a,y),(x-a//2,y-h//2),(x-a//5,y-h),(x+a//3,y-h//2),(x+a,y),(x+a//2,y+1),(x+a//5,y+h//2),(x-a//2,y+h//3)])
        for _ in range(850):
            y=r.randrange(235,360);q=(y-235)/125;x=r.randrange(-30,w+30);a=r.randrange(3,12)+int(q*39);h=r.randrange(1,3)+int(q*4)
            k=r.randrange(-14,20);col=(max(0,59+k),max(0,76+k),max(0,99+k),r.randrange(35,100))
            d.polygon(s,col,[(x-a,y),(x-a//3,y-h),(x+a//3,y-h+1),(x+a,y),(x+a//4,y+h),(x-a//3,y+1)])
        for _ in range(230):
            y=r.randrange(237,360);q=(y-235)/125;x=r.randrange(w);a=r.randrange(3,11)+int(q*25)
            d.lines(s,(127,153,176,r.randrange(20,50)),False,[(x-a,y),(x-a//4,y-1),(x+a//4,y),(x+a,y-1)])

    def draw(self,surf,cam_x,t):
        cam_x=max(0,min(self.width-INTERNAL_W,cam_x));d=pygame.draw
        surf.blit(self.sky,(0,0));cx=int(cam_x*.42)
        surf.blit(self.city,(-cx,0));surf.blit(self.reflection,(-cx,235));surf.blit(self.tint,(0,235));surf.blit(self.water,(-int(cam_x),0));surf.blit(self.debris,(-int(cam_x*.65),0))
        fx=pygame.Surface((640,360),pygame.SRCALPHA)
        for x,y,p,a in self.ripples:
            q=(p+t*.7)%1;px=round(x-cam_x);rad=max(2,round(a*q));alpha=round(55*(1-q))
            if -40<px<680:d.ellipse(fx,(151,178,200,alpha),(px-rad*2,y-rad//3,rad*4,max(2,rad//2)),1)
        for x,y,length,speed in self.rain:
            xx=int((x-cam_x*.2-t*25)%700)-30;yy=int((y+t*speed)%420)-30
            d.line(fx,(158,178,206,32),(xx,yy),(xx-3,yy+length))
        surf.blit(fx,(0,0))





class KaraDimensionArena(Stage):
    """Dimensão da Kara: erosão em camadas, platôs e ravinas de pedra azul.

    Toda a arte é procedural, construída uma vez com pygame.draw. Nenhum
    pixel da imagem de referência é carregado pelo jogo.
    """
    id = 'dimensao_kara'
    name = 'Dimensão da Kara'
    width = 960

    def __init__(self):
        self.back = self.layer(.20, self._background)
        self.floor = self.layer(1., self._floor)
        self.cliffs = self.layer(.44, self._cliffs)
        self.near = self.layer(.78, self._near)

    @staticmethod
    def _color(c, k):
        return tuple(max(0, min(255, round(v+k))) for v in c)

    @staticmethod
    def _interp(points, x):
        for (a,b),(c,d) in zip(points, points[1:]):
            if a <= x <= c:
                return b+(d-b)*(x-a)/max(1,c-a)
        return points[0 if x < points[0][0] else -1][1]

    @classmethod
    def _noise(cls, size, seed, base, scale, amplitude):
        # Small, smooth, anisotropic noise fields, layered into the stone.
        r=random.Random(seed); sw,sh=scale
        small=pygame.Surface((sw,sh)); d=pygame.draw
        for y in range(sh):
            for x in range(sw):
                d.rect(small,cls._color(base,r.uniform(-amplitude,amplitude)),(x,y,1,1))
        return pygame.transform.smoothscale(small,size)

    @classmethod
    def _rock(cls,s,w,top,lip,bottom,base,seed,depth=1.):
        """Natural slab: upper eroded surface and individually shaded ribs.
        Profiles are hand-composed; local facets follow the cliff slope.
        """
        r=random.Random(seed); d=pygame.draw; C=cls._color
        # Each silhouette is irregular rather than a straight rectangular face.
        # Draw onto isolated surfaces, then clip brush marks to the rock.
        def erode(points,amp):
            points=sorted(points); out=[]
            for (x,y),(xx,yy) in zip(points,points[1:]):
                out.append((x,y)); n=max(1,round((xx-x)/12))
                for i in range(1,n):
                    t=i/n;out.append((x+(xx-x)*t,y+(yy-y)*t+r.uniform(-amp,amp)))
            out.append(points[-1]);return out
        top=erode(top,1.5);lip=erode(lip,2.4);bottom=erode(bottom,2.8)
        left=int(min(top[0][0],lip[0][0],bottom[0][0]));right=int(max(top[-1][0],lip[-1][0],bottom[-1][0]))
        lo=max(0,left);hi=min(w-1,right)
        if hi<=lo:return
        def cut(surface, poly):
            mask=pygame.Surface(surface.get_size(),pygame.SRCALPHA)
            d.polygon(mask,(255,255,255,255),poly)
            surface.blit(mask,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
        cap_poly=top+lip[::-1]; wall_poly=lip+bottom[::-1]
        cap=pygame.Surface((w,360),pygame.SRCALPHA)
        face=pygame.Surface((w,360),pygame.SRCALPHA)
        capcolor=C(base,31); d.polygon(cap,capcolor,cap_poly)
        d.polygon(face,base,wall_poly)
        # Long broken sedimentary strata on the upper plane.
        for i in range(int((hi-lo)*1.3)):
            x=r.uniform(lo,hi); u=r.random(); a=cls._interp(top,x); b=cls._interp(lip,x)
            y=a+(b-a)*u; length=r.uniform(5,35)*depth; dy=r.uniform(-2,2); h=r.uniform(.5,3.6)*depth
            col=C(capcolor,r.choice([-22,-13,-8,-4,4,9,17,23]))
            d.polygon(cap,col,[(x-length,y),(x-length*.46,y-h),(x+length*.12,y-h*.8+dy),(x+length,y+dy),(x+length*.38,y+h*.65),(x-length*.26,y+h)])
        # Texture of the wall: broad alternating ridges, not parallel bars.
        # Each rock column has a different angle, width and profile.
        ribs=[]
        x=lo-9
        while x<hi+9:
            span=r.uniform(9,31)*depth; xx=x+span
            a=cls._interp(lip,x); b=cls._interp(lip,xx)
            c=cls._interp(bottom,x); e=cls._interp(bottom,xx)
            skew=r.uniform(-19,12)*depth
            mid=x+span*r.uniform(.34,.65)
            # Curving fissure and its lit left shoulder.
            def path(px,yt,yb,sk):
                return [(px,yt),(px+sk*.32+r.uniform(-2,2),yt+(yb-yt)*.23),(px+sk*.66+r.uniform(-2,2),yt+(yb-yt)*.48),(px+sk*.86+r.uniform(-3,3),yt+(yb-yt)*.76),(px+sk,yb)]
            l=path(x,a,c,skew);m=path(mid,(a+b)/2,(c+e)/2,skew*.75);rr=path(xx,b,e,skew*.7)
            shade=r.uniform(-13,13)
            ribs.append((l,m,rr,shade))
            d.polygon(face,C(base,shade+14),l+m[::-1]);d.polygon(face,C(base,shade-17),m+rr[::-1])
            # Deep irregular cracks with varying width and tapered endings.
            d.lines(face,C(base,-30-r.uniform(0,12)),False,rr, max(1,round(r.uniform(1,3)*depth)))
            d.lines(face,C(base,shade+25),False,l[0:4],max(1,round(r.uniform(1,2)*depth)))
            for j in range(r.randint(2,5)):
                t=r.uniform(.05,.85); y=(a+b)/2+((c+e-a-b)/2)*t; q=x+span*r.random()+skew*t
                n=r.uniform(3,10)*depth; h=r.uniform(5,24)*depth
                d.polygon(face,C(base,shade+r.choice([-20,-10,9,21])),[(q-n*.3,y-h*.4),(q+n*.3,y-h*.6),(q+n*.5,y),(q-n*.1,y+h*.65),(q-n*.4,y+h*.25)])
            x=xx
        # Hundreds of short, tapered diagonal erosion marks over the larger faces.
        for i in range(int((hi-lo)*1.4)):
            x=r.uniform(lo,hi); a=cls._interp(lip,x); b=cls._interp(bottom,x); y=r.uniform(min(a,b),max(a,b))
            length=r.uniform(3,12)*depth; dx=r.uniform(-4,2)*depth; thick=r.uniform(.5,1.7)*depth
            k=r.choice([-13,-9,-5,4,8,13]); col=C(base,k)
            d.polygon(face,col,[(x,y-length*.5),(x+thick,y-length*.12),(x+dx+thick*.4,y+length*.6),(x+dx-thick,y+length*.28)])
        # Finish the major erosion channels above the fine grain. Their
        # tapered silhouettes follow the relief rather than forming a grid.
        for l,m,rr,shade in ribs:
            if rr[-1][1]-rr[0][1] < 13: continue
            j=r.uniform(.9,4.6)*depth
            ridge=[(x-j*(.45+0.45*math.sin(k*1.3)),y) for k,(x,y) in enumerate(rr)]
            recess=[(x+j*(.4+0.5*math.sin(k*1.9+.7)),y) for k,(x,y) in enumerate(rr)]
            d.polygon(face,C(base,-34+shade*.25),ridge+recess[::-1])
            if r.random()<.78:
                d.lines(face,C(base,-39+shade*.25),False,rr[:r.choice((3,4,5))],max(1,round(depth)))
            edge=[(x-j-1,y) for x,y in ridge]
            if r.random()<.82:
                d.lines(face,C(base,23+shade*.4),False,edge[:r.choice((2,3,4,5))],max(1,round(depth)))
            if r.random()<.6:
                x,y=rr[2]; d.lines(face,C(base,-29),False,[(x,y),(x-r.uniform(2,5),y+4),(x-r.uniform(5,11),y+10)],1)
        # A little reflected light on the weathered rim, fading into deep shadow.
        wash=pygame.Surface((w,360),pygame.SRCALPHA)
        for x in range(lo,hi+1):
            a=cls._interp(lip,x); b=cls._interp(bottom,x)
            h=max(1,round((b-a)*.32)); light=r.randint(32,58)
            for j in range(h):
                yy=round(a+j)
                if 0<=yy<360:d.rect(wash,(184,198,229,round(light*(1-j/h)**1.7)),(x,yy,1,1))
        face.blit(wash,(0,0))
        # Low frequency stone grain is transparent, not an external bitmap.
        # Blending the facets with it makes the cliff read as solid stone.
        for surface,poly in ((cap,cap_poly),(face,wall_poly)):
            grain=cls._noise((w,360),seed+37,(125,132,152),(max(12,w//13),75),35)
            grain.set_alpha(20);surface.blit(grain,(0,0))
            cut(surface,poly)
        s.blit(cap,(0,0));s.blit(face,(0,0))
        # Broken pale rim and dark contact shadow, short discontinuous segments.
        for p,q in zip(lip,lip[1:]):
            if r.random()<.84:d.line(s,C(base,36+r.uniform(-9,9)),p,q,max(1,round(depth*1.5)))
        for p,q in zip(bottom,bottom[1:]):
            if r.random()<.72:d.line(s,C(base,-24),p,q,1)

    @staticmethod
    def _shift(p,off):return [(round(x+off),y) for x,y in p]

    def _background(self,s,w):
        # Purple distant canyon wall, barely visible over the tall blue cliffs.
        d=pygame.draw;r=random.Random(814); off=(w-640)/2
        for y in range(360):
            q=min(1,y/140);d.line(s,(round(94-20*q),round(74+7*q),round(105+11*q)),(0,y),(w,y))
        self._rock(s,w,[(-30,-40),(w+30,-40)],[(-30,-4),(100,2),(190,-13),(260,-2),(350,8),(430,0),(520,14),(w+30,7)],[(-30,132),(140,120),(280,130),(460,115),(w+30,137)],(105,87,122),44,.9)
        # Majestic rear walls, cropped at the top just as in the reference.
        def R(top,lip,bot,col,seed,scale=1):self._rock(s,w,self._shift(top,off),self._shift(lip,off),self._shift(bot,off),col,seed,scale)
        R([(-160,2),(-5,-5),(60,20),(100,4),(174,-7),(229,-16),(295,-10),(315,1)], [(-160,15),(-8,10),(58,34),(105,17),(180,5),(235,-4),(297,3),(315,12)], [(-160,137),(-10,130),(55,136),(98,121),(174,125),(232,120),(299,111),(335,121)],(77,91,128),101,1.15)
        R([(292,17),(350,21),(400,31),(456,35),(491,47),(510,70)],[(292,25),(351,34),(401,43),(454,47),(486,59),(510,77)],[(283,121),(345,135),(397,124),(456,126),(498,139),(530,149)],(83,98,139),102,1.0)
        R([(490,88),(520,73),(553,48),(581,19),(612,15),(662,7),(800,4)],[(490,98),(525,84),(559,59),(589,30),(620,26),(667,20),(800,17)],[(480,154),(522,139),(571,130),(626,142),(687,135),(800,140)],(91,106,146),103,1.12)
        # soft reflected atmospheric light across farthest surfaces.
        veil=pygame.Surface((w,360),pygame.SRCALPHA)
        for y in range(30,160):d.line(veil,(122,137,176,round(7+19*(y-30)/130)),(0,y),(w,y))
        s.blit(veil,(0,0))

    def _floor(self,s,w):
        # Smooth, dusty basalt with stretched mineral noise and large shadows.
        d=pygame.draw; r=random.Random(121)
        # Multiple scales of procedural noise; long horizontal grains create perspective.
        bg=self._noise((w,166),57,(112,131,172),(15,26),43)
        fine=self._noise((w,166),61,(133,151,188),(75,68),48);fine.set_alpha(83);bg.blit(fine,(0,0))
        s.blit(bg,(0,194))
        brush=pygame.Surface((w,360),pygame.SRCALPHA)
        for i in range(1200):
            y=r.uniform(204,360);q=(y-204)/156;x=r.uniform(-50,w+50);a=r.uniform(10,55)*(0.3+q);h=r.uniform(1,4)*(0.4+q)
            c=r.choice([(186,204,233,42),(155,177,213,62),(51,69,108,65),(79,97,136,70),(216,227,245,58)])
            d.polygon(brush,c,[(x-a,y),(x-a*.5,y-h*.8),(x+a*.15,y-h),(x+a,y),(x+a*.45,y+h*.55),(x-a*.23,y+h)])
        s.blit(brush,(0,0))
        glow=pygame.Surface((w,360),pygame.SRCALPHA)
        # Wide areas of pale mineral dust catch the ambient light.
        for i in range(150):
            x=r.uniform(-70,w+70); y=r.choice((235,264,291,337))+r.uniform(-7,7)
            a=r.uniform(25,100);h=r.uniform(2,8)
            d.ellipse(glow,(188,207,240,r.randint(15,40)),(x-a,y-h,a*2,h*2))
        glow=pygame.transform.smoothscale(pygame.transform.smoothscale(glow,(max(1,w//3),120)),(w,360))
        s.blit(glow,(0,0))
        # Thin scattered fractured shelves, flattened into the combat plane.
        for i in range(55):
            y=r.uniform(213,350);q=(y-204)/156;x=r.uniform(-40,w+30);a=r.uniform(9,38)*(.5+q)
            pts=[(x-a,y),(x-a*.35,y-r.uniform(1,3)*q),(x+a*.14,y-1),(x+a,y+1)]
            d.lines(s,(89,106,144),False,pts,1)
            if i%3==0:d.lines(s,(160,177,209),False,[(a,b+1) for a,b in pts],1)

    def _cliffs(self,s,w):
        off=(w-640)/2
        def R(top,lip,bot,col,seed,scale=1):self._rock(s,w,self._shift(top,off),self._shift(lip,off),self._shift(bot,off),col,seed,scale)
        # Broad rear shelf extends from left to right, with gently sloping strata.
        R([(-160,99),(0,97),(58,86),(118,88),(175,91),(237,98),(295,101),(345,94),(410,92),(470,104),(550,112),(650,111),(800,101)], [(-160,122),(0,119),(60,113),(121,111),(182,118),(239,127),(296,120),(349,111),(410,118),(473,133),(550,137),(650,139),(800,129)], [(-160,166),(0,162),(70,156),(120,150),(180,155),(240,159),(300,157),(345,149),(410,160),(480,165),(550,166),(650,170),(800,167)],(78,94,134),120,.98)
        # Far right ledges with exposed flat upper surfaces.
        R([(470,150),(515,145),(555,149),(601,153),(640,154),(800,143)],[(470,164),(513,161),(556,163),(600,169),(640,166),(800,162)],[(467,202),(515,194),(555,205),(601,202),(645,198),(800,201)],(78,95,137),124,.8)
        # Central plateau: main imposing blue escarpment, with deep vertical chasms.
        R([(32,151),(92,146),(155,139),(220,137),(284,130),(349,130),(411,129),(460,137),(495,145),(508,158)],[(52,167),(106,160),(158,157),(217,154),(271,149),(328,147),(386,143),(433,143),(473,148),(508,160)],[(52,215),(106,210),(160,213),(216,217),(268,211),(325,207),(382,209),(428,215),(474,205),(521,211)],(70,87,128),126,1.18)
        # Lower broken ledges run around the plateau's base.
        R([(238,214),(295,207),(339,207),(377,211),(421,207),(457,209),(502,207),(551,216),(612,214),(800,212)],[(238,225),(295,218),(340,220),(380,224),(425,220),(467,222),(505,219),(552,231),(613,228),(800,225)],[(238,239),(295,232),(340,235),(380,237),(426,233),(467,236),(506,231),(555,244),(613,242),(800,239)],(87,105,149),132,.7)
        # Small terrace tucked into left foreground.
        R([(-160,161),(-12,158),(30,162),(78,171),(122,173),(160,177)], [(-160,178),(-12,174),(35,179),(80,186),(122,187),(160,191)], [(-160,205),(-12,201),(35,205),(82,210),(122,214),(160,214)],(82,100,143),139,.9)

    def _near(self,s,w):
        off=(w-640)/2
        def R(top,lip,bot,col,seed,scale=1):self._rock(s,w,self._shift(top,off),self._shift(lip,off),self._shift(bot,off),col,seed,scale)
        # The left edge is a rocky cliff leaning into view, not a vertical rectangle.
        R([(-160,-30),(-26,-24),(-10,24),(8,61),(18,91),(31,122),(43,149),(60,166)], [(-160,-10),(-30,-5),(-4,32),(14,68),(26,97),(38,129),(55,154),(65,171)], [(-160,186),(-30,177),(-4,178),(15,181),(36,180),(65,184)],(64,80,119),151,1.0)
        # Broad foreground boulder at left, with its distinctive pale flat top and steep slope.
        R([(-180,191),(-40,191),(-12,188),(24,190),(64,188),(107,195),(148,201),(174,210),(198,219)], [(-180,212),(-40,206),(-7,208),(25,211),(64,209),(104,218),(141,226),(174,240),(208,251)], [(-180,287),(-42,286),(-8,282),(27,277),(66,280),(106,283),(146,279),(186,275),(225,270)],(76,94,137),155,1.22)
        # Fine loose fragments at the toe of the outcrop, behind the combat line.
        r=random.Random(159);d=pygame.draw
        for i in range(45):
            x=off+r.uniform(-130,230);y=r.uniform(270,285);a=r.uniform(2,12)
            d.polygon(s,(81,101,145),[(x-a,y),(x-a*.4,y-3),(x+a*.3,y-4),(x+a,y),(x+a*.5,y+2)])
            d.line(s,(123,143,181),(x-a*.4,y-3),(x+a*.3,y-4))

    def draw(self,surf,cam_x,t):
        cam_x=max(0,min(self.width-INTERNAL_W,cam_x))
        for f,layer in ((.20,self.back),(1.,self.floor),(.44,self.cliffs),(.78,self.near)):
            surf.blit(layer,(-int(cam_x*f),0))


class HiddenSandVillageArena(Stage):
    """Sunagakure à noite. Todos os elementos são desenhados proceduralmente."""
    id = 'aldeia_areia'
    name = 'Aldeia Oculta da Areia'
    width = 960
    fighter_bounds = (38, 922)

    def __init__(self):
        self.sky = self.layer(.12, self._sky)
        self.distant = self.layer(.25, self._distant)
        self.city = self.layer(.48, self._city)
        self.floor = self.layer(1., self._floor)

    @staticmethod
    def _tone(c, k):
        return tuple(max(0, min(255, round(v*k))) for v in c)

    def _sky(self, s, w):
        d=pygame.draw; r=random.Random(321); mx=round((w-640)/2)+13; my=95
        for y in range(360):
            q=y/360; d.line(s,(round(19+6*q),round(32+22*q),round(48+22*q)),(0,y),(w,y))
        # Diffuse moon halo, no flat rings.
        for rad in range(77,45,-1):
            q=(77-rad)/32; glow=pygame.Surface((w,360),pygame.SRCALPHA)
            d.circle(glow,(126,181,222,round(2+5*q)),(mx,my),rad)
            s.blit(glow,(0,0))
        # Shaded lunar disc and crater clusters, clipped to its silhouette.
        R=48
        for yy in range(-R,R+1):
            hw=round(math.sqrt(max(0,R*R-yy*yy)))
            for xx in range(-hw,hw+1):
                x=mx+xx; y=my+yy
                if not 0<=x<w: continue
                q=math.sqrt(max(0,1-(xx*xx+yy*yy)/(R*R+1)))
                a=(math.sin(xx*.18+math.sin(yy*.16)*2)+math.cos(yy*.28+xx*.11)+math.sin(xx*.51-yy*.38))
                n=round(7*a+11*q+r.uniform(-3,3))
                s.set_at((x,y),(max(0,144+n),max(0,183+n),min(255,216+n)))
        for _ in range(65):
            x=r.randint(-38,38); y=r.randint(-40,40); a=r.randint(2,8)
            if math.hypot(x,y)+a<46:
                col=r.choice([(140,177,204),(157,190,216),(174,205,228)])
                d.ellipse(s,col,(mx+x-a,my+y-a//2,a*2,a+2))
        for i in range(28):
            x=r.randrange(w); y=r.randrange(10,205)
            if math.hypot(x-mx,y-my)>85 and r.random()<.45:d.circle(s,(45,66,84),(x,y),1)

    def _tower(self, s, cx, top, bottom, half, dome, seed, base=(102,99,111), bands=(), sphere=False):
        d=pygame.draw; r=random.Random(seed); height=bottom-top
        # Cylindrical volume: dome transitions smoothly to vertical masonry.
        def span(y):
            v=(y-top)/max(1,dome)
            return half*math.sqrt(max(0,1-(1-v)**2)) if v<1 else half*(1-.025*max(0,(y-top-dome)/max(1,height-dome)))
        def shade(x,y):
            q=(x-cx)/max(1,span(y)); lit=.69+.46*math.sqrt(max(0,1-q*q))-.30*q
            lit*=.94+.06*math.cos((y-top)/max(1,height)*math.pi)
            return lit
        for y in range(max(0,top),min(360,bottom+1)):
            a=span(y); l=max(0,math.ceil(cx-a)); h=min(s.get_width()-1,math.floor(cx+a))
            for x in range(l,h+1):
                noise=2.8*math.sin(x*.16+y*.07)+1.8*math.cos(y*.21-x*.09)+r.uniform(-2.7,2.7)
                k=shade(x,y); s.set_at((x,y),tuple(max(0,min(255,round(v*k+noise))) for v in base))
        # Curving seams with uneven weathered edges.
        for y in [top+int(dome*.61)]+[bottom-int(height*f) for f in (.13,.39,.63)]:
            if y<top+5 or y>bottom-3:continue
            a=span(y)*.97
            pts=[(round(cx+a*j/12),round(y+3*(1-(j/12)**2)+r.uniform(-1.2,1.2))) for j in range(-12,13)]
            d.lines(s,self._tone(base,.59),False,pts,1)
            d.lines(s,self._tone(base,1.02),False,[(x,v+2) for x,v in pts],1)
        # Surface erosion, small chips and cracks following the stone.
        for _ in range(max(35,int(half*height/62))):
            y=r.randint(max(0,top+6),min(359,bottom-3)); a=span(y)
            x=round(cx+r.uniform(-.87,.87)*a); length=r.randint(1,7)
            if not 0<=x<s.get_width() or abs(x-cx)+length>=a:continue
            k=shade(x,y)*r.uniform(.77,1.13); col=self._tone(base,k)
            if r.random()<.22:d.lines(s,col,False,[(x,y),(x+length//2,y+1),(x+length,y-1)],1)
            else:d.line(s,col,(x,y),(x+length,y+r.randint(0,2)),1)
        for _ in range(max(2,half//19) if bottom-max(0,top+12)>=17 else 0):
            y=r.randint(max(0,top+12),bottom-17); x=round(cx+r.uniform(-.7,.7)*span(y));
            pts=[(x,y),(x-3,y+4),(x-1,y+7),(x-5,y+12)]
            if all(abs(u-cx)<span(v)*.92 for u,v in pts):d.lines(s,self._tone(base,shade(x,y)*.65),False,pts,1)
        # Recessed rings of windows, amber light with restrained halos.
        for y in bands:
            a=span(y)*.985; l=round(cx-a); h=round(cx+a)
            for yy in range(y-5,y+6):
                k=.32 if abs(yy-y)<4 else (.72 if yy<y else 1.0)
                for x in range(max(0,l),min(s.get_width(),h+1)):
                    s.set_at((x,yy),self._tone(base,shade(x,y)*k))
            for x in range(l+5,h-4,max(6,round(half/13))):
                k=shade(x,y); ww=max(2,round(5*(1-abs(x-cx)/max(1,a)*.55)))
                d.rect(s,self._tone(base,k*.68),(x-1,y-3,ww+2,6),1)
                if r.random()<.37:
                    halo=pygame.Surface((35,29),pygame.SRCALPHA)
                    for rad in range(13,1,-1):d.ellipse(halo,(220,185,58,round(4+22*(1-rad/14)**2)),(17-rad,14-rad//2,rad*2+1,rad+1))
                    s.blit(halo,(x-16,y-14))
                    d.rect(s,self._tone((197,174,79),k),(x,y-2,ww,4))
                    d.line(s,self._tone((228,205,112),k),(x,y-2),(x+ww-1,y-2))
                else:d.rect(s,self._tone((62,58,57),k),(x,y-2,ww,4))

    def _distant(self,s,w):
        r=random.Random(443); off=(w-640)//2
        for i in range(22):
            x=off-95+i*40+r.randint(-11,11); half=r.randint(10,24); top=r.randint(224,269)
            self._tower(s,x,top,294,half,r.randint(8,19),i+500,(65,69,79),(282,))
        for i,(x,top,half) in enumerate([(-18,241,24),(58,212,29),(360,219,24),(404,208,18),(574,225,22),(635,211,26),(708,239,22)]):
            self._tower(s,x+off,top,294,half,22,800+i,(79,79,90),(top+35,281))

    def _city(self,s,w):
        d=pygame.draw; off=(w-640)//2
        # Giant central-left adobe cylinder, truncated at the top exactly like the reference.
        self._tower(s,214+off,-8,294,140,125,511,(102,99,111),(132,197,245,284))
        # Narrow tower and distinctive ball-topped building on the right.
        self._tower(s,431+off,190,294,28,13,562,(98,98,111),(208,246,284))
        self._tower(s,524+off,177,294,47,18,567,(104,101,113),(205,244,285))
        # Overhanging masonry collars.
        for yy,hw in [(177,45),(232,48),(269,49)]:
            x=524+off
            d.ellipse(s,(69,66,78),(x-hw-3,yy-4,2*hw+6,12))
            d.ellipse(s,(128,125,137),(x-hw-3,yy-6,2*hw+6,8))
            d.rect(s,(91,88,101),(x-hw-1,yy,2*hw+2,4))
        # Rounded orb with true spherical light falloff.
        cx=524+off; cy=148; rad=33; r=random.Random(845)
        for dy in range(-rad,rad+1):
            hh=round(math.sqrt(rad*rad-dy*dy))
            for dx in range(-hh,hh+1):
                x=cx+dx; y=cy+dy
                if 0<=x<w:
                    z=math.sqrt(max(0,1-(dx*dx+dy*dy)/(rad*rad+1))); k=.74+.35*z-.24*dx/rad-.19*dy/rad
                    c=self._tone((112,109,123),k+r.uniform(-.022,.022));s.set_at((x,y),c)
        self._tower(s,650+off,78,294,56,43,777,(102,100,113),(135,161,226,280))
        for y in (108,137):
            x=650+off; d.line(s,(125,121,133),(x-40,y),(x+40,y),3)

    def _floor(self,s,w):
        d=pygame.draw;r=random.Random(899)
        # Terrace at combat height, dark stone in broad pools of moonlight.
        for y in range(293,360):
            q=(y-293)/67
            for x in range(w):
                light=10*math.exp(-((x-w*.62)/185)**2)*math.exp(-((y-310)/18)**2)
                v=round(55-17*q+light+2.2*math.sin(x*.025+y*.13)+r.uniform(-1.7,1.7))
                s.set_at((x,y),(v,v-1,v+9))
        for i in range(130):
            x=r.randrange(w);y=r.randrange(296,359);a=r.randint(5,35)
            d.line(s,r.choice([(52,51,61),(62,61,70),(46,45,55)]),(x,y),(x+a,y+r.randint(-1,1)))
        # Low metal parapet: double bars and repeating rectangular openings.
        d.rect(s,(39,38,44),(0,290,w,5));d.line(s,(91,88,96),(0,291),(w,291),1)
        for x in range(-10,w+20,28):
            d.rect(s,(33,33,40),(x,275,5,19));d.line(s,(102,98,108),(x+1,276),(x+1,291),1)
            d.lines(s,(71,69,78),False,[(x+5,281),(x+8,279),(x+22,279),(x+25,282),(x+25,289),(x+22,291),(x+8,291),(x+5,288)],2)
        d.rect(s,(37,37,43),(0,273,w,5));d.line(s,(100,96,106),(0,273),(w,273),1);d.line(s,(56,54,64),(0,277),(w,277))

    def draw(self,surf,cam_x,t):
        cam_x=max(0,min(self.width-INTERNAL_W,cam_x))
        for factor,layer in ((.12,self.sky),(.25,self.distant),(.48,self.city),(1.,self.floor)):
            surf.blit(layer,(-int(cam_x*factor),0))



class DragonBallInfernoArena(Stage):
    """Inferno: arte procedural original, em cinco planos de profundidade.
    Sem imagens externas; cache de superfícies construído ao selecionar a arena.
    """
    id = 'inferno_dbz'
    name = 'Inferno'
    width = 1040

    @staticmethod
    def _c(c,k):
        return tuple(max(0,min(255,round(v+k))) for v in c)

    @staticmethod
    def _mix(a,b,t):
        return tuple(round(x+(y-x)*t) for x,y in zip(a,b))

    def __init__(self):
        self.sky=self.layer(.08,self._sky)
        self.far=self.layer(.22,self._far)
        self.mid=self.layer(.48,self._mid)
        self.near=self.layer(.75,self._near)
        self.floor=self.layer(1.,self._floor)
        self.orbs=[]
        # Positions at the central camera, deliberately sparse, like the reference.
        colors=[(249,133,12),(231,43,133),(15,118,219),(115,34,186)]
        specs=[(38,24,19,13,0),(123,17,12,9,1),(115,46,9,7,3),(260,12,20,14,0),(309,56,11,8,1),(420,12,18,13,2),(428,70,13,9,0),(511,27,16,12,2),(572,4,9,6,3)]
        for i,(x,y,a,b,k) in enumerate(specs):
            self.orbs.append((x+30,y,self._orb(a,b,colors[k],i+21),i))
        # Smaller distant globes extending to the sides of the world.
        for i,(x,y,k) in enumerate([(-38,50,2),(675,49,1),(702,17,0),(650,90,2)]):
            self.orbs.append((x+30,y,self._orb(8,6,colors[k],i+99),i+10))

    def _sky(self,s,w):
        # Layered irregular, elongated cloud fields. No flat bands or geometric arcs.
        rng=random.Random(418); d=pygame.draw
        fields=[]
        for a,b in [(9,17),(22,44),(52,92)]:
            small=pygame.Surface((a,b))
            for y in range(b):
                for x in range(a):
                    v=rng.randrange(256);small.set_at((x,y),(v,v,v))
            fields.append(pygame.transform.smoothscale(small,(w,285)))
        for y in range(360):
            for x in range(w):
                yy=min(284,max(0,int(y+9*math.sin(x*.012+y*.019)+5*math.sin(x*.023))))
                n=sum((f.get_at((x,yy))[0]-128)*k for f,k in zip(fields,(.57,.26,.12)))
                q=min(1,y/260)
                # Scarlet sky, orange illuminated cloud streaks, dark crimson horizon.
                v=n+13*math.sin(y*.105+x*.008)+6*math.sin(y*.21-x*.009)
                c=(max(0,min(255,round(228-47*q+v*.48))),max(0,min(255,round(18-8*q+max(0,v-6)*.75))),max(0,min(255,round(12+9*q+v*.12))))
                s.set_at((x,y),c)

    def _spire(self,s,x,y,h,span,seed,base):
        # Sculpt eroded rock as angular fluted ridges, with a pointed uneven outline.
        r=random.Random(seed); d=pygame.draw; C=self._c
        n=12; levels=[i/n for i in range(n+1)]
        centers=[x+span*(.09*math.sin(t*5+seed)+.05*math.sin(t*13+seed)) for t in levels]
        widths=[max(.4,span*(.035+t**1.48*.97)*r.uniform(.87,1.11)) for t in levels]
        left=[(c-w,y-h+h*t) for c,w,t in zip(centers,widths,levels)]
        right=[(c+w,y-h+h*t) for c,w,t in zip(centers,widths,levels)]
        left[0]=right[0]=(x,y-h)
        # Individual ribs share the silhouette and fan outward into talus at the foot.
        ribs=[left]
        count=max(5,int(span/6))
        for j in range(1,count):
            u=j/count
            ribs.append([(c+w*(2*u-1)+r.uniform(-.10,.10)*w,yy+r.uniform(-2,2)*t) if i else (x+r.uniform(-.6,.6),y-h+r.uniform(0,4)) for i,(c,w,t,(_,yy)) in enumerate(zip(centers,widths,levels,left))])
        ribs.append(right)
        d.polygon(s,base,left+right[::-1])
        for j,(a,b) in enumerate(zip(ribs,ribs[1:])):
            k=20-42*j/count+r.uniform(-19,19)
            d.polygon(s,C(base,k),a+b[::-1])
            for i in range(1,n):
                if r.random()<.65:
                    p=a[i];q=b[i];z=a[i+1];v=b[i+1]
                    d.polygon(s,C(base,k+r.choice([-15,-8,7,13])),[p,(p[0]*.35+q[0]*.65,p[1]-r.uniform(0,5)),v,(z[0]*.65+v[0]*.35,z[1]+r.uniform(0,5))])
            d.lines(s,C(base,k-21),False,a[2:],1)
            if j%2==0:d.lines(s,C(base,k+23),False,[(p[0]+1,p[1]) for p in a[4:10]],1)
        # Narrow subsidiary pinnacles on the shoulders, sharply broken at their tips.
        for i in range(max(2,int(span/11))):
            side=r.choice((-1,1)); t=r.uniform(.43,.87); xx=x+side*span*t**1.6; yy=y-h*(1-t)+r.uniform(-7,3); ht=h*r.uniform(.10,.29); ww=span*r.uniform(.06,.15)
            tip=(xx+r.uniform(-ww*.5,ww*.5),yy-ht)
            p=[(xx-ww*1.5,yy+ht*.6),(xx-ww*.6,yy-ht*.30),(tip[0]-1,tip[1]+3),tip,(tip[0]+ww*.25,tip[1]+ht*.4),(xx+ww,yy),(xx+ww*2,yy+ht*.6)]
            d.polygon(s,C(base,r.uniform(-9,9)),p);d.polygon(s,C(base,-25),[tip,p[4],p[5],p[6],(xx,yy+ht*.55)])
        # Long slanting scree and rocky buttresses merge with the wasteland.
        for i in range(int(span*.55)):
            xx=x+r.uniform(-span,span)*.9; t=abs(xx-x)/max(1,span); yy=y-r.uniform(0,1)*(12+24*(1-t)); a=r.uniform(4,16); dy=r.uniform(.7,3)
            d.polygon(s,C(base,r.choice([-15,-9,-5,5,11,18])),[(xx-a,yy+dy),(xx-a*.25,yy-dy),(xx+a*.2,yy-dy*.4),(xx+a,yy+dy),(xx+a*.4,yy+dy*1.4)])

    def _terrain(self,s,w,y0,y1,seed,base):
        d=pygame.draw;r=random.Random(seed);C=self._c
        for y in range(y0,y1):
            q=(y-y0)/max(1,y1-y0);d.line(s,C(base,8*q+5*math.sin(y*.18)),(0,y),(w,y))
        # Irregular sedimentary shelves, broad highlights and shadowed ravines.
        for i in range(420):
            y=r.uniform(y0,y1-1);q=(y-y0)/(y1-y0);x=r.uniform(-20,w+20);a=r.uniform(8,32)*(0.5+q*1.8);b=r.uniform(.6,2.4)*(0.6+q);k=r.choice([-24,-14,-7,-3,5,11,19]);dy=r.uniform(-2,2)
            d.polygon(s,C(base,k),[(x-a,y),(x-a*.5,y-b),(x+a*.12,y-b*.7+dy),(x+a,y+dy),(x+a*.65,y+b),(x-a*.24,y+b*.6)])

    def _far(self,s,w):
        r=random.Random(103);off=(w-640)/2
        self._terrain(s,w,190,277,41,(125,45,91))
        for i,x in enumerate(range(-35,w+45,36)):
            self._spire(s,x+r.randrange(-10,11),204+r.randrange(-6,9),r.randrange(12,50),r.randrange(13,29),100+i,(112,42,85))
        for i,(x,h,a) in enumerate([(55,126,52),(180,160,67),(330,91,40),(433,52,30),(535,128,62),(622,129,54)]):
            self._spire(s,x+off,217,h,a,201+i,(105,40,83))
        # distant talus shelves partly bury the mountain bases.
        self._terrain(s,w,217,277,42,(126,47,92))

    def _mid(self,s,w):
        off=(w-640)/2;d=pygame.draw;r=random.Random(832)
        # A few taller irregular silhouettes in front of the distant range.
        for i,(x,y,h,a) in enumerate([(-95,239,151,68),(42,238,111,48),(163,233,64,41),(203,235,31,45),(353,235,27,35),(515,240,85,52),(672,235,140,67),(760,237,86,56)]):
            self._spire(s,x+off,y,h,a,581+i,(116,43,88))
        # Uneven landforms with dark meandering ledges.
        for i in range(100):
            x=r.uniform(-30,w+30); y=r.uniform(230,268); a=r.uniform(12,65); b=r.uniform(1,6)
            d.polygon(s,self._c((133,47,99),r.choice([-30,-18,-9,8,15,24])),[(x-a,y),(x-a*.42,y-b),(x+a*.1,y-b*1.4),(x+a*.55,y-b*.7),(x+a,y),(x+a*.3,y+b),(x-a*.4,y+b*.5)])

    def _near(self,s,w):
        d=pygame.draw;off=(w-640)/2;r=random.Random(29)
        # Pink rocky outcrops close to the arena. Combat surface begins below them.
        for i,(x,y,h,a) in enumerate([(-32,271,66,61),(15,267,87,57),(91,265,21,32),(220,268,22,43),(540,269,54,39),(659,270,30,36),(750,267,61,47)]):
            self._spire(s,x+off,y,h,a,901+i,(159,56,112))
        # Strange dark thorny growths in the wasteland, without collision.
        for i,(x,y,rad) in enumerate([(327,197,16),(200,219,9),(163,249,14),(595,236,8),(460,249,7)]):
            x+=off
            for j in range(30):
                ang=j*math.tau/30+r.uniform(-.12,.12);a=rad*r.uniform(.8,1.45);cx=x+math.cos(ang)*a;cy=y+math.sin(ang)*a
                d.polygon(s,r.choice([(23,24,34),(33,38,50),(44,48,66)]),[(x+math.cos(ang-.35)*rad*.4,y+math.sin(ang-.35)*rad*.4),(cx,cy),(x+math.cos(ang+.35)*rad*.4,y+math.sin(ang+.35)*rad*.4)])
            d.circle(s,(19,22,29),(round(x),y),max(3,rad//2))
        for i,(x,y,a,b,c) in enumerate([(366,248,36,23,(208,120,14)),(591,238,33,26,(13,81,215)),(-80,251,26,19,(100,170,17))]):
            orb=self._orb(a,b,c,89+i,True);s.blit(orb,(round(x+off-a-2),y-b-2))

    def _orb(self,a,b,col,seed,ground=False):
        # Hand-built optical shading: colored glass rim, soft reflection and internal swirls.
        s=pygame.Surface((2*a+5,2*b+5),pygame.SRCALPHA);r=random.Random(seed);phase=r.random()*6.28
        for y in range(2*b+5):
            for x in range(2*a+5):
                u=(x-a-2)/a;v=(y-b-2)/b;rr=u*u+v*v
                if rr>1.04:continue
                edge=math.sqrt(rr);z=math.sqrt(max(0,1-rr));theta=math.atan2(v,u)
                swirl=math.sin(u*7+v*5+3*math.sin(v*6-u*3+phase));swirl2=math.sin(u*13-v*8+phase)
                k=.54+.38*z+.14*swirl+.05*swirl2-.21*v
                if ground:k-=.18+.20*swirl
                rim=max(0,(edge-.78)/.22);k+=rim*.21
                shine=math.exp(-((u+.43)**2/.09+(v+.49)**2/.035))*.9
                glint=max(0,1-abs(edge-.91)*25)*max(0,math.cos(theta+2.1))**3*.65
                lower=max(0,1-abs(edge-.88)*20)*max(0,math.cos(theta-1.0))**3*.25
                light=min(.97,shine+glint+lower+rim*.10)
                c=tuple(round(max(0,min(255,(v0*k)*(1-light)+255*light))) for v0 in col)
                s.set_at((x,y),(*c,round(255*min(1,max(0,(1.04-rr)*25)))))
        return s

    def _floor(self,s,w):
        d=pygame.draw;r=random.Random(47);C=self._c;start=267
        # Pink-lilac cracked stone. Large contiguous plates, compressed in the distance.
        for y in range(start,360):
            q=(y-start)/93;d.line(s,self._mix((230,164,211),(213,150,198),q),(0,y),(w,y))
        for i in range(1100):
            y=r.uniform(start,360);q=(y-start)/93;x=r.uniform(-15,w+15);a=r.uniform(2,20)*(q+.4);b=r.uniform(.4,2)*(q+.4)
            d.polygon(s,C((220,157,205),r.choice([-11,-6,4,9,15,21])),[(x-a,y),(x-a*.3,y-b),(x+a*.3,y-b*.5),(x+a,y),(x+a*.3,y+b),(x-a*.5,y+b)])
        # Irregular interlocking cracks; each plate shares its edges with neighbors.
        rows=[];n=14
        for j,y in enumerate([267,272,280,293,311,334,363,402]):
            shift=(j%2)*23
            rows.append([(i*(w+140)/n-70+shift+r.uniform(-26,26),y+r.uniform(-3,3)*(1+j*.35)) for i in range(n+1)])
        for j in range(len(rows)-1):
            a,b=rows[j],rows[j+1]
            for i in range(n):
                p=[a[i],a[i+1],b[i+1],b[i]];k=r.uniform(-9,10)
                # Semi-subtle cell shading and a fractured edge instead of tiles outlined equally.
                for m in range(4):
                    u,v=p[m],p[(m+1)%4];mx=(u[0]+v[0])*.5+r.uniform(-5,5);my=(u[1]+v[1])*.5+r.uniform(-2,2)
                    if m==0 or m==3:
                        if r.random()<.80:
                            d.lines(s,(103,53,105),False,[u,(mx,my),v],1 if j<3 else 2)
                            d.lines(s,C((242,187,230),k),False,[(u[0],u[1]+1),(mx,my+1),(v[0],v[1]+1)],1)
                if r.random()<.43:
                    x,y=p[0];d.lines(s,(143,80,141),False,[(x,y),(x+8,y+5),(x+13,y+4),(x+20,y+10)],1)

    def draw(self,surf,cam_x,t):
        cam=max(0,min(self.width-INTERNAL_W,cam_x))
        surf.blit(self.sky,(-int(cam*.08),0))
        for x,y,orb,i in self.orbs:
            surf.blit(orb,(round(x-cam*.15-orb.get_width()/2),round(y-orb.get_height()/2+math.sin(t*.52+i)*1.6)))
        for f,l in ((.22,self.far),(.48,self.mid),(.75,self.near),(1.,self.floor)):
            surf.blit(l,(-int(cam*f),0))


from kurama_stage import KuramaSealArena

StageInfo = namedtuple("StageInfo", "id name anime factory")

STAGE_LIST = [
    StageInfo("aldeia_areia", "Aldeia Oculta da Areia", "Naruto", HiddenSandVillageArena),
    StageInfo("selo_kurama", "Selo da Kurama", "Naruto", KuramaSealArena),
    StageInfo("dimensao_kara", "Dimensão da Kara", "Boruto", KaraDimensionArena),
    StageInfo("terraco_hospital", "Terraço do Hospital", "Naruto", HospitalRooftopArena),
    StageInfo("aldeia_chuva", "Aldeia Oculta da Chuva", "Naruto", HiddenRainVillageArena),
    StageInfo("vila_da_folha", "Vila da Folha", "Naruto", LeafVillageArena),
    StageInfo("coliseu", "Coliseu", "JoJo’s Bizarre Adventure", ColiseuArena),
    StageInfo("cairo", "Cairo", "JoJo’s Bizarre Adventure", CairoArena),
    StageInfo("vale_do_fim", "Vale do Fim", "Naruto", ValleyOfEndArena),
    StageInfo("marineford", "Marineford", "One Piece", MarinefordArena),
    StageInfo("esconderijo_uchiha", "Esconderijo Uchiha", "Naruto", UchihaHideout),
    StageInfo("west_city_destruida", "West City (Destruída)", "Dragon Ball Z", WestCityDestroyed),
    StageInfo("torneio_artes_marciais", "Torneio de Artes Marciais", "Dragon Ball", MartialArtsArena),
    StageInfo("torneio_cell", "Torneio do Cell", "Dragon Ball Z", CellGamesArena),
    StageInfo("namekusei", "Planeta Namekusei", "Dragon Ball Z", NamekuseiArena),
    StageInfo("inferno_dbz", "Inferno", "Dragon Ball Z", DragonBallInfernoArena),
    StageInfo("planeta_sem_nome", "Planeta Sem Nome", "Dragon Ball Super", PlanetaSemNomeArena),
    StageInfo("torneio_poder", "Torneio do Poder", "Dragon Ball Super", TorneioArena),
    StageInfo("rocky", "Terra Rochosa", "Dragon Ball", RockyArena),
    StageInfo("konoha", "Floresta de Konoha", "Naruto", konoha_arena),
    StageInfo("ship", "Navio Pirata", "One Piece", ship_arena),
    StageInfo("soul_society", "Soul Society", "Bleach", soul_arena),
    StageInfo("jujutsu", "Escola de Jujutsu", "Jujutsu Kaisen", jujutsu_arena),
    StageInfo("shibuya", "Shibuya à Noite", "Jujutsu Kaisen", ShibuyaArena),
    StageInfo("infinity_castle", "Castelo Infinito", "Demon Slayer", InfinityCastleArena),
    StageInfo("hunter", "Floresta Selvagem", "Hunter x Hunter", hunter_arena),
    StageInfo("kamui", "Dimensão do Kamui", "Naruto", kamui_arena),
    StageInfo("preliminar", "Arena Preliminar", "Naruto", preliminar_arena),
    StageInfo("chunnin", "Arena Chunnin", "Naruto", chunnin_arena),
]


def load_stage(stage_id):
    for s in STAGE_LIST:
        if s.id == stage_id:
            return s.factory() if callable(s.factory) else RockyArena()
    return RockyArena()

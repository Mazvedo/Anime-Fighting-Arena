"""Texto e desenho de interface compartilhados."""
import pygame

WHITE = (255, 255, 255)
OUTLINE = (20, 14, 30)
GOLD = (255, 214, 80)
GREY = (140, 140, 160)
_fonts = {}


def font(size):
    if size not in _fonts:
        _fonts[size] = pygame.font.Font(None, size)
    return _fonts[size]


def text(surf, s, pos, size=20, color=WHITE, align="left", outline=OUTLINE, shadow=False):
    f = font(size)
    img = f.render(str(s), False, color)
    w, h = img.get_width(), img.get_height()
    x, y = pos
    if align == "center":
        x -= w // 2
    elif align == "right":
        x -= w
    if outline:
        edge = f.render(str(s), False, outline)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)):
            surf.blit(edge, (x + dx, y + dy))
    surf.blit(img, (x, y))
    return w, h


def text_width(s, size):
    return font(size).size(str(s))[0]


def gradient(w, h, top, bottom):
    s = pygame.Surface((w, h))
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        pygame.draw.line(s, c, (0, y), (w, y))
    return s


def panel(surf, rect, fill=(18, 18, 36), border=(255, 214, 80)):
    x, y, w, h = rect
    pygame.draw.rect(surf, fill, (x, y, w, h))
    pygame.draw.rect(surf, border, (x, y, w, h), 2)

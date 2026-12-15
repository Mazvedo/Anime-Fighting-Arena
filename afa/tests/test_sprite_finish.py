"""Regression for the white silhouette bug. Requires pygame."""
import os, sys
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame
from renders.style_finish import apply_finish


def test_original_pixels_preserved():
    frame = pygame.Surface((20, 20), pygame.SRCALPHA)
    pygame.draw.rect(frame, (31, 82, 160, 255), (4, 4, 8, 8))
    pygame.draw.rect(frame, (240, 180, 40, 255), (6, 6, 3, 3))
    frame.set_at((12, 6), (200, 80, 10, 70))
    finished = apply_finish(frame, {'tz_style_finish': True})
    for x in range(20):
        for y in range(20):
            before = frame.get_at((x, y))
            if before.a:
                assert finished.get_at((x, y)) == before, (x, y, before, finished.get_at((x,y)))
    assert finished.get_at((3, 6)).a > 0
    assert finished.get_at((0, 0)).a == 0
    for tag in ('tanjiro_sprite', 'zenitsu_sprite'):
        assert apply_finish(frame, {'tz_style_finish': True, tag: True}) is frame

if __name__ == '__main__':
    test_original_pixels_preserved()
    print('Sprite finish: colors and transparency preserved')

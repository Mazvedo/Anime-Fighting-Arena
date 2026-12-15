"""Regression: browsing the roster must not build combat animations."""
import os
import sys
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import pygame
import sprites
import menus
from animation import SpriteBank
from characters import load_character


def test_selection_never_builds_combat_clips():
    pygame.init()
    bank = SpriteBank()
    game = SimpleNamespace(sprites=bank)
    scene = menus.CharSelectScene(game, 'versus')
    canvas = pygame.Surface((640, 360))
    frame = pygame.Surface((100, 120), pygame.SRCALPHA)
    frame.fill((220, 180, 140, 255))
    portrait = pygame.Surface((56, 56), pygame.SRCALPHA)
    with patch.object(sprites, 'build_clips', side_effect=AssertionError('Combat clips built in menu')), \
         patch.object(sprites, 'render_pose', return_value=frame) as render, \
         patch.object(sprites, 'render_portrait', return_value=portrait) as portraits, \
         patch.object(menus.ui, 'text'), patch.object(menus, 'draw_menu_bg'):
        # Fast navigation across every available slot, with two previews per draw.
        for i in range(len(scene.ids)):
            scene.cur[:] = [i, (i+1) % len(scene.ids)]
            before = render.call_count
            scene.draw(canvas)
            assert render.call_count - before <= 2
        assert not bank._clips
        assert portraits.call_count == len(scene.data)
        # After the initial grid draw no portraits are generated or scaled again.
        grid = scene._grid
        scene.cur[:] = [1, 1]
        for _ in range(15):
            scene.draw(canvas)
        before = render.call_count
        for _ in range(60):
            scene.draw(canvas)
        assert render.call_count == before
        assert scene._grid is grid
        assert not bank._clips
        # Locking the character builds only the six-frame victory preview.
        scene.locked[:] = [True, True]
        before = render.call_count
        for _ in range(15):
            scene.draw(canvas)
        assert render.call_count - before == 6
        assert not bank._clips


def test_full_clips_still_load_only_when_requested():
    bank = SpriteBank()
    data = load_character('deidara')
    result = {'idle': object(), 'ult': object()}
    with patch.object(sprites, 'build_clips', return_value=result) as build:
        assert bank.clips(data) is result
        assert bank.clips(data) is result
        assert build.call_count == 1

"""Regression: pre-start/expired move frames must never produce invalid alpha."""
from types import SimpleNamespace
import pygame
from characters import load_character
from characters.yamamoto import spec
from renders import yamamoto_render


def test_backdrop_alpha_bounds():
    c = load_character('yamamoto')
    screen = pygame.Surface((320, 180), pygame.SRCALPHA)
    tested = 0
    for slot, move in c.moves.items():
        if 'ult' not in slot or spec(slot)[1] not in ('pillar', 'inferno', 'specters'):
            continue
        f = SimpleNamespace(data=c, state='attack', move=move, x=160, move_f=0)
        for t in (-100, -12, -1, 0, 1, 6, 12, move.total//2, move.total-1, move.total, move.total+1, move.total+100):
            f.move_f = t
            yamamoto_render.backdrop(screen, [f], 0)
            tested += 1
    assert tested > 0

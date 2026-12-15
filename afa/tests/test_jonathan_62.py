"""Regression: 31 hits, 1.5s raised-hand hold, 31 hits and final knockback."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from characters import load_character
from characters.jonathan import animation, barrage_pause, BARRAGE_HOLD_STUN, BARRAGE_PAUSE_START
from match import Match
from inputs import NEUTRAL
from player import phase_u

class Stage:
    width = 1280

def test_jonathan_62():
    for slot in ('sp_ult', 'il_ult'):
        for direction in (-1, 1):
            for wall in (False, True):
                match = Match(load_character('jonathan'), load_character('goku'), Stage())
                match._begin_fight()
                a, b = match.fighters
                b.x = (50 if direction < 0 else 1230) if wall else 600
                a.x, a.facing, b.facing = b.x - 40*direction, direction, -direction
                a.energy, b.health = 100, 100000
                a._start_move(a.data.moves[slot], match, False, b)
                frames, fx = [], 0
                for _ in range(500):
                    match.events.clear()
                    match.step(NEUTRAL, NEUTRAL)
                    fx += sum(e['type'] == 'jonathan_hit' for e in match.events)
                    if a.stats['hits'] > len(frames):
                        frames.append(a.move_f)
                    if a.move is None:
                        break
                    if barrage_pause(slot, a.move_f-a.move.startup):
                        pose = animation(slot, phase_u(a.move,a.move_f),a.move)
                        assert a.stats['hits'] == 31 and pose['j_raise'] >= 1.0 and not pose['ora_barrage']
                        if a.move_f - a.move.startup == BARRAGE_PAUSE_START:
                            assert b.stun >= BARRAGE_HOLD_STUN - 2
                assert len(frames) == a.stats['max_combo'] == fx == 62
                assert frames[31]-frames[30] == BARRAGE_HOLD_STUN + 2

if __name__ == '__main__':
    test_jonathan_62()
    print('8 sequencias de 62 hits OK')

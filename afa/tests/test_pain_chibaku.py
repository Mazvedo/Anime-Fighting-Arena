"""Pain and Sasuke share Chibaku Tensei, including spawn timing and capture."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from characters import load_character
from inputs import NEUTRAL
from match import Match

class Stage:
    width = 1280

def run(cid, slot, direction):
    m = Match(load_character(cid), load_character('goku'), Stage())
    m._begin_fight()
    a, b = m.fighters
    a.x, b.x = 600, 600 + direction * 100
    a.facing, b.facing = direction, -direction
    a.energy, b.health = 100, 100000
    if slot.startswith('air_'):
        a.alt = 90
    a._start_move(a.data.moves[slot], m, False, b)
    seen = formed = trapped = False
    for _ in range(1500):
        m.events.clear()
        m.step(NEUTRAL, NEUTRAL)
        seen |= bool(m.projectiles)
        formed |= any(getattr(p, 'rock_formed', False) for p in m.projectiles)
        trapped |= b.chibaku_trapped
        if seen and not m.projectiles and a.move is None:
            break
    assert seen and formed and trapped and not b.chibaku_trapped
    return a.stats['hits'], a.stats['damage']

def test_pain_chibaku():
    pain, sasuke = load_character('pain'), load_character('sasuke')
    for slot in ('cr_ult', 'sp_ult', 'air_sp_ult'):
        assert pain.moves[slot].projectile == sasuke.moves['sp_ult'].projectile
    for direction in (-1, 1):
        ref = run('sasuke', 'sp_ult', direction)
        assert ref[0] > 0
        for slot in ('cr_ult', 'sp_ult', 'air_sp_ult'):
            assert run('pain', slot, direction) == ref

if __name__ == '__main__':
    test_pain_chibaku()
    print('Chibaku: 8 sequencias OK')

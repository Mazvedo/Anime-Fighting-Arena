"""Tanjiro: confirmed contact events for all special and normal-combo slots."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from characters import load_character
from characters.tanjiro import COMBO_SPECS, SPECS, ALIASES, animation
from match import Match
from inputs import NEUTRAL

class Stage:
    width = 1280

def test_confirmed_impacts():
    for slot in (*SPECS, *ALIASES, *COMBO_SPECS):
        for direction in (-1, 1):
            c = load_character('tanjiro')
            g = Match(c, load_character('goku'), Stage())
            g._begin_fight()
            a, b = g.fighters
            a.x, b.x = 600, 600 + 40 * direction
            a.energy, b.health = 100, 100000
            a.facing, b.facing = direction, -direction
            if slot.startswith('air_') or slot == 'd_air_hv':
                a.alt = b.alt = 100
            move = c.moves[slot]
            a._start_move(move, g, False, b)
            contacts = []
            for _ in range(1000):
                g.events.clear()
                g.step(NEUTRAL, NEUTRAL)
                contacts.extend(e for e in g.events if e['type'] == 'tanjiro_hit')
                if a.move is None and not g.projectiles:
                    break
            assert len(contacts) == a.stats['hits'], (slot, direction)
            if slot in COMBO_SPECS:
                assert len(contacts) == 1, (slot, direction)
            for i in range(181):
                assert 0 <= animation(slot, i/180, move)['tan_power'] <= 1

if __name__ == '__main__':
    test_confirmed_impacts()
    print('94 simulations passed')

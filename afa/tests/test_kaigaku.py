import unittest
from characters import load_character, playable_ids
from match import Match
from inputs import NEUTRAL
from characters.zenitsu import dash_spec
from ki import color
class Stage: width=1280

def simulate(cid,slot,d):
    c=load_character(cid); g=Match(c,load_character('goku'),Stage());g._begin_fight();a,b=g.fighters
    a.x,b.x=600,600+40*d;a.energy,b.health=100,100000;a.facing,b.facing=d,-d
    if slot.startswith('air_') or slot=='d_air_hv':a.alt=b.alt=100
    a._start_move(c.moves[slot],g,False,b)
    events=[]
    for _ in range(1000):
        g.events.clear();g.step(NEUTRAL,NEUTRAL);events+=g.events
        if a.move is None:break
    assert a.move is None,slot
    return (a.stats.copy(),a.energy,b.health,a.x,b.x),events
class KaigakuTests(unittest.TestCase):
    def test_kit(self):
        z,k=map(load_character,('zenitsu','kaigaku'))
        self.assertIn(k.id,playable_ids());self.assertEqual(len(k.moves),47)
        self.assertEqual(z.moves,k.moves);self.assertEqual(z.max_health,k.max_health)
        self.assertNotEqual(color(z),color(k));self.assertNotIn('kaigaku_sprite',z.rig)
    def test_combat_parity(self):
        for slot in load_character('kaigaku').moves:
            for d in (-1,1):
                with self.subTest(slot=slot,direction=d):
                    z,ze=simulate('zenitsu',slot,d);k,ke=simulate('kaigaku',slot,d)
                    self.assertEqual(z,k)
                    self.assertTrue(all(e['style'].startswith('kai_') for e in ke if e['type']=='tanjiro_hit'))
                    self.assertTrue(all(e['style'].startswith('kai_') for e in ke if e['type']=='zen_dash'))
                    self.assertEqual(sum(e['type']=='zen_dash' for e in ze),sum(e['type']=='zen_dash' for e in ke))
                    self.assertTrue(all(e.get('dark') for e in ke if e['type']=='zen_cinema'))

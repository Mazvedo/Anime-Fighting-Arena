import unittest
from characters import load_character,playable_ids
from match import Match
from inputs import NEUTRAL
class Stage:width=1280
class JolyneTests(unittest.TestCase):
 def test_roster(self):
  c=load_character('jolyne');self.assertEqual(playable_ids().count('jolyne'),1);self.assertEqual(len(c.moves),47);self.assertTrue(all('Star Finger' not in m.name for m in c.moves.values()))
 def test_attacks(self):
  for slot in load_character('jolyne').moves:
   for direction in (-1,1):
    with self.subTest(slot=slot,direction=direction):
     g=Match(load_character('jolyne'),load_character('goku'),Stage());g._begin_fight();a,b=g.fighters;a.x,b.x=600,600+40*direction;a.energy,b.health=100,100000;a.facing,b.facing=direction,-direction
     if slot.startswith('air_') or slot=='d_air_hv':a.alt=b.alt=100
     a._start_move(a.data.moves[slot],g,False,b)
     for _ in range(1000):
      g.step(NEUTRAL,NEUTRAL)
      if a.move is None and not g.projectiles:break
     self.assertIsNone(a.move);self.assertGreater(a.stats['hits'],0)
     if slot in ('sk_ult','sp_ult'):self.assertEqual(a.stats['hits'],165 if slot=='sk_ult' else 55)

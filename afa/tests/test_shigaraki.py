import unittest
from characters import load_character,playable_ids
from characters.shigaraki import spec
from match import Match
from inputs import NEUTRAL
class Stage:width=1280
class ShigarakiTest(unittest.TestCase):
 def test_kit(self):
  c=load_character('shigaraki');self.assertIn('shigaraki',playable_ids());self.assertEqual(len(c.moves),47)
  for slot,m in c.moves.items():self.assertEqual(m.slot,slot);self.assertIn(slot,c.poses)
 def test_specials(self):
  for slot in ('sp','sk','f_sp','f_sk','cr_sp','ult','sp_ult','sk_ult','hv_ult'):
   for d in (1,-1):
    with self.subTest(slot=slot,direction=d):
     m=Match(load_character('shigaraki'),load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.x=500;b.x=500+58*d;a.facing=d;b.facing=-d;a.energy=100;mv=a.data.moves[slot];a._start_move(mv,m,False,b)
     for _ in range(mv.total+100):m.step(NEUTRAL,NEUTRAL)
     self.assertEqual(a.stats['hits'],spec(slot)[2])

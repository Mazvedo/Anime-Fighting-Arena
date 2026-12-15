import unittest
from characters import load_character
from characters.sukuna import spec
from match import Match
from inputs import NEUTRAL
class Stage:width=1280
class SukunaItadoriTest(unittest.TestCase):
 def test_kit(self):
  c=load_character('sukuna');self.assertEqual(len(c.moves),47);self.assertTrue(c.rig['sukuna_itadori_sprite'])
  for slot,m in c.moves.items():self.assertEqual(m.slot,slot);self.assertIn(slot,c.poses)
 def test_specials(self):
  for slot in ('sp','sk','ult','f_sp','f_sk','cr_sp','sp_ult','sk_ult','hv_ult'):
   for d in (1,-1):
    with self.subTest(slot=slot,direction=d):
     m=Match(load_character('sukuna'),load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.x=600;b.x=600+58*d;a.facing=d;b.facing=-d;a.energy=100;b.health=100000
     mv=a.data.moves[slot];a._start_move(mv,m,False,b)
     for _ in range(max(450,mv.total+120)):m.step(NEUTRAL,NEUTRAL)
     self.assertEqual(a.stats['hits'],spec(slot)[2]);self.assertFalse(m.projectiles)

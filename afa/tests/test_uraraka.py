import unittest
from characters import load_character,playable_ids
from characters.uraraka import spec
from match import Match
from inputs import NEUTRAL
class Stage:width=1280
class UrarakaTest(unittest.TestCase):
 def test_kit(self):
  d=load_character('uraraka');self.assertEqual(len(d.moves),47);self.assertIn('uraraka',playable_ids())
  for slot,m in d.moves.items():self.assertEqual(m.slot,slot);self.assertIn(slot,d.poses)
 def test_specials(self):
  for slot in ('sp','sk','f_sp','f_sk','ult','sp_ult','sk_ult','hv_ult'):
   for direction in (1,-1):
    with self.subTest(slot=slot,direction=direction):
     m=Match(load_character('uraraka'),load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.x=500;b.x=500+58*direction;a.facing=direction;b.facing=-direction;a.energy=100;move=a.data.moves[slot];a._start_move(move,m,False,b);peak=0
     for _ in range(move.total+130):m.step(NEUTRAL,NEUTRAL);peak=max(peak,b.alt)
     self.assertEqual(a.stats['hits'],spec(slot)[2]);self.assertEqual(b.alt,0);self.assertIsNone(b.uraraka_gravity)
     if spec(slot)[1] in ('touch','dash_touch','lift','final','quake'):self.assertGreaterEqual(peak,74)
if __name__=='__main__':unittest.main()

import unittest
from characters import load_character
from characters.mirio import spec
from intro_profiles import PROFILES
from match import Match
from inputs import NEUTRAL
class Stage:width=1280
class MirioTest(unittest.TestCase):
 def test_kit(self):
  d=load_character('mirio');self.assertEqual(len(d.moves),47);self.assertIn(d.id,PROFILES)
  for slot,m in d.moves.items():self.assertEqual(m.slot,slot);self.assertIn(slot,d.poses)
 def test_permeation_window(self):
  from characters.mirio import pose_at
  m=Match(load_character('mirio'),load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.energy=100;move=a.data.moves['sp'];a._start_move(move,m,False,b)
  a.move_f=move.invuln[0];self.assertTrue(a.invulnerable)
  a.move_f=move.startup;self.assertFalse(a.invulnerable)
  self.assertGreater(pose_at('sp',.19,move)['sink'],.95)
  self.assertEqual(pose_at('sp',.4,move)['sink'],0)
 def test_reference_sequences(self):
  for slot in ('sp','sk','f_sp','f_sk','cr_sp','f_ult','ult','sp_ult','sk_ult','hv_ult'):
   for direction in (1,-1):
    with self.subTest(slot=slot,direction=direction):
     m=Match(load_character('mirio'),load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.x=500;b.x=500+70*direction;a.facing=direction;b.facing=-direction;a.energy=100;move=a.data.moves[slot];a._start_move(move,m,False,b)
     for _ in range(move.total+100):m.step(NEUTRAL,NEUTRAL)
     self.assertEqual(a.stats['hits'],spec(slot)[2])
if __name__=='__main__':unittest.main()

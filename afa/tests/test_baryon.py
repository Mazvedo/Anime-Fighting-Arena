import unittest
from characters import load_character,playable_ids
from match import Match
from inputs import NEUTRAL
from intro_profiles import PROFILES
class Stage: width=1280
class Baryon(unittest.TestCase):
 def test_roster(self):
  c=load_character('naruto_baryon');self.assertIn(c.id,playable_ids());self.assertIn(c.id,PROFILES);self.assertEqual(len(c.moves),47);self.assertGreater(c.dash_speed,load_character('naruto_six_paths').dash_speed)
 def simulate(self,slot):
  m=Match(load_character('naruto_baryon'),load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.x=500;b.x=570;a.energy=100;a.facing=1;b.facing=-1;hp=b.health;a._start_move(a.data.moves[slot],m,False,b);peak=0
  for _ in range(a.move.total+95):
   m.step(NEUTRAL,NEUTRAL);peak=max(peak,a.combo_hits,*([c[0] for c in m.combo_display if c] or [0]))
  return hp-b.health,peak
 def test_moves(self):
  for slot in ('lp','hv','sp','sk','ult','sp_ult','sk_ult','hv_ult','f_sp'):
   with self.subTest(slot=slot):self.assertGreater(self.simulate(slot)[0],0)
 def test_finale(self):self.assertEqual(self.simulate('sk_ult')[1],48)

import unittest
from characters import load_character,playable_ids
from intro_profiles import PROFILES
from match import Match
from inputs import NEUTRAL
from characters.hinata_shoyo import SLOTS,pose_at
class Stage:width=1280
class Hinata(unittest.TestCase):
 def test_roster(self):
  d=load_character('hinata_shoyo');self.assertIn(d.id,playable_ids());self.assertIn(d.id,PROFILES);self.assertEqual(len(d.moves),47)
  for slot in SLOTS:
   for u in (0,.15,.27,.36,.55,.82,1):self.assertIn('hinata_phase',pose_at(slot,u,d.moves[slot]))
 def simulate(self,slot):
  m=Match(load_character('hinata_shoyo'),load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.x=500;b.x=555;a.energy=100;a.facing=1;b.facing=-1;hp=b.health;a._start_move(a.data.moves[slot],m,False,b);peak=0;spawn=False
  for _ in range(a.move.total+95):
   m.step(NEUTRAL,NEUTRAL);spawn|=bool(m.projectiles);peak=max(peak,a.combo_hits,*([c[0] for c in m.combo_display if c] or [0]))
  return hp-b.health,peak,spawn
 def test_projectiles(self):
  for slot in ('sp','f_sp','ult','f_ult','sp_ult','hv_ult','sk_ult','cr_sp'):
   with self.subTest(slot=slot):
    damage,_,spawn=self.simulate(slot);self.assertTrue(spawn);self.assertGreater(damage,0)
 def test_finale(self):self.assertEqual(self.simulate('hv_ult')[1],33)
 def test_assist(self):
  d=load_character('hinata_shoyo');self.assertIn('kageyama_mode',pose_at('f_sp',.2,d.moves['f_sp']));self.assertNotIn('kageyama_mode',pose_at('lp',.2,d.moves['lp']))
if __name__=='__main__':unittest.main()

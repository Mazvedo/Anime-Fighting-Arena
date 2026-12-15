import unittest
from characters import load_character,playable_ids
from characters.zeus import spec
from match import Match
from inputs import NEUTRAL,Controls
from zeus_evolution import DURATION
class Stage:width=1280
class ZeusTest(unittest.TestCase):
 def test_kits(self):
  self.assertIn('zeus',playable_ids())
  for form in (0,1):
   d=load_character('zeus',form);self.assertEqual(len(d.moves),47);self.assertEqual(d.rig['zeus_form'],form)
   self.assertTrue(all(m.slot==slot and slot in d.poses for slot,m in d.moves.items()))
 def test_transform(self):
  m=Match(load_character('zeus'),load_character('base_goku'),Stage());m._begin_fight();a,b=m.main_fighters
  a.energy=50;m.step(Controls(pressed=['hv','ult']),NEUTRAL);self.assertEqual(a.state,'ground')
  a.energy=100;a.health-=321;hp=a.health;m.step(Controls(pressed=['hv','ult']),NEUTRAL);self.assertEqual(a.state,'zeus_transform');self.assertEqual(a.energy,25)
  for _ in range(DURATION):m.step(NEUTRAL,NEUTRAL)
  self.assertEqual(a.data.rig['zeus_form'],1);self.assertEqual(a.health,hp);self.assertEqual(a.state,'ground');a.reset_round(200,1);self.assertEqual(a.data.rig['zeus_form'],0)
 def test_specials(self):
  for form in (0,1):
   for slot in ('sp','sk','f_sp','f_sk','cr_sp','cr_sk','f_ult','ult','sp_ult','sk_ult','hv_ult'):
    for direction in (1,-1):
     with self.subTest(form=form,slot=slot,direction=direction):
      m=Match(load_character('zeus'),load_character('base_goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.data=load_character('zeus',form);a.x=500;b.x=500+70*direction;a.facing=direction;b.facing=-direction;a.energy=100;move=a.data.moves[slot];a._start_move(move,m,False,b)
      for _ in range(move.total+100):m.step(NEUTRAL,NEUTRAL)
      self.assertEqual(a.stats['hits'],spec(slot,form)[2])
if __name__=='__main__':unittest.main()

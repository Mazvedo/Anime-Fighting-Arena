"""Headless regression for Enies Lobby Luffy and Gear 2."""
import unittest
from characters import load_character,playable_ids
from match import Match
from inputs import Controls,NEUTRAL
from luffy_pts_evolution import DURATION
class Stage:width=1280
class LuffyPTS(unittest.TestCase):
 def test_forms(self):
  a,b=load_character('luffy_pts'),load_character('luffy_pts',1)
  self.assertIn('luffy_pts',playable_ids());self.assertEqual(len(a.moves),38);self.assertEqual(len(b.moves),38)
  self.assertGreater(b.walk_speed,a.walk_speed);self.assertGreater(b.dash_speed,a.dash_speed)
  for slot,move in a.moves.items():
   for data in (a,b):
    m=data.moves[slot];self.assertEqual(m.slot,slot);self.assertIn(slot,data.poses)
    self.assertFalse(any(getattr(m,k,False) for k in ('luffy_buso_arm','luffy_buso_leg','luffy_haoshoku','luffy_kenbunshoku','luffy_fire_fist')))
   if slot!='hv_ult':self.assertGreater(b.moves[slot].damage,move.damage)
  self.assertLess(b.moves['sp'].total,a.moves['sp'].total)
 def test_transformation(self):
  m=Match(load_character('luffy_pts'),load_character('base_goku'),Stage());m._begin_fight();a,b=m.main_fighters
  a.energy=50;m.step(Controls(pressed=['hv','ult']),NEUTRAL);self.assertEqual(a.state,'ground')
  a.energy=100;a.health-=321;hp=a.health;m.step(Controls(pressed=['hv','ult']),NEUTRAL);self.assertEqual(a.state,'pts_transform');self.assertEqual(a.energy,25)
  for _ in range(DURATION):m.step(NEUTRAL,NEUTRAL)
  self.assertEqual(a.data.rig['pts_form'],1);self.assertEqual(a.health,hp);self.assertEqual(a.state,'ground')
  a.reset_round(200,1);self.assertEqual(a.data.rig['pts_form'],0)
 def test_attacks(self):
  for form in (0,1):
   for slot,hits in (('lp',1),('hv',1),('sp',1),('sk',10),('ult',16),('sp_ult',23),('sk_ult',32),('f_hv',1),('cr_lk',1),('combo_lp_1',1)):
    for direction in (1,-1):
     with self.subTest(form=form,slot=slot,direction=direction):
      m=Match(load_character('luffy_pts'),load_character('base_goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.data=load_character('luffy_pts',form);a.x=500;b.x=500+50*direction;a.facing=direction;b.facing=-direction;a.energy=100;move=a.data.moves[slot];a._start_move(move,m,False,b)
      for _ in range(move.total+35):m.step(NEUTRAL,NEUTRAL)
      self.assertEqual(a.stats['hits'],hits)
if __name__=='__main__':unittest.main()

import unittest
from characters import load_character, playable_ids
from characters.giorno import animation
from match import Match
from inputs import NEUTRAL, Controls
class Stage: width=1280
class GiornoTests(unittest.TestCase):
 def test_forms(self):
  a,b=load_character('giorno'),load_character('giorno',1)
  self.assertIn('giorno',playable_ids());self.assertEqual(len(a.moves),47);self.assertEqual(len(b.moves),47)
  self.assertEqual(a.moves['hv_ult'].cost,75);self.assertEqual(a.max_health,b.max_health)
  self.assertNotEqual(a.moves['sp'].name,b.moves['sp'].name)
 def test_transform_and_reset(self):
  g=Match(load_character('giorno'),load_character('giorno'),Stage());g._begin_fight();a,b=g.fighters
  a.x,b.x=200,1000;a.energy=100;a.health=3000;b.health=6000
  g.step(Controls(pressed=['hv','ult']),NEUTRAL)
  for _ in range(100):g.step(NEUTRAL,NEUTRAL)
  self.assertEqual(a.data.rig['giorno_form'],1);self.assertEqual(b.data.rig['giorno_form'],0);self.assertEqual(a.health,3000);self.assertLess(a.energy,30)
  g.start_round();self.assertEqual(a.data.rig['giorno_form'],0)
 def test_combat(self):
  for form in (0,1):
   for slot in load_character('giorno',form).moves:
    for direction in (-1,1):
     with self.subTest(form=form,slot=slot,direction=direction):
      g=Match(load_character('giorno'),load_character('goku'),Stage());g._begin_fight();a,b=g.fighters;a.data=load_character('giorno',form);a.x,b.x=600,600+40*direction;a.energy,b.health=100,100000;a.facing,b.facing=direction,-direction
      if slot.startswith('air_') or slot=='d_air_hv':a.alt=b.alt=100
      a._start_move(a.data.moves[slot],g,False,b)
      for _ in range(650):
       g.step(NEUTRAL,NEUTRAL)
       if a.move is None and not g.projectiles:break
      self.assertIsNone(a.move)
      if form==0 and slot=='hv_ult':self.assertEqual(a.data.rig['giorno_form'],1)
      else:self.assertGreater(a.stats['hits'],0)
      if (form,slot) in ((0,'sp_ult'),(1,'sk_ult')):self.assertEqual(a.stats['hits'],100 if not form else 160)

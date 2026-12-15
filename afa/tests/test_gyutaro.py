import unittest
from characters import load_character, playable_ids
from characters.gyutaro import animation
from match import Match
from inputs import NEUTRAL
class Stage: width=1280
class GyutaroTests(unittest.TestCase):
 def test_forms(self):
  c=load_character('gyutaro'); self.assertIn(c.id,playable_ids()); self.assertEqual(len(c.moves),47)
  self.assertEqual(c.moves['sp_ult'].cost,75)
  self.assertEqual(animation("sp_ult",.5,c.moves["sp_ult"])["gyt_style"],"final")
 def test_combat(self):
  for slot in load_character('gyutaro').moves:
   for direction in (-1,1):
    with self.subTest(slot=slot,direction=direction):
     c=load_character('gyutaro'); g=Match(c,load_character('goku'),Stage());g._begin_fight();a,b=g.fighters;a.x,b.x=600,600+40*direction;a.energy,b.health=100,100000;a.facing,b.facing=direction,-direction
     if slot.startswith('air_') or slot=='d_air_hv':a.alt=b.alt=100
     a._start_move(c.moves[slot],g,False,b)
     for _ in range(650):
      g.step(NEUTRAL,NEUTRAL)
      if a.move is None and not g.projectiles:break
     self.assertIsNone(a.move);self.assertGreater(a.stats['hits'],0)
     if slot=='sp_ult':self.assertEqual(a.stats['hits'],25)

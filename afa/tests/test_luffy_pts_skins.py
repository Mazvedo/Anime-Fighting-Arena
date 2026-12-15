import unittest
from characters import load_character,playable_ids
from characters.roster import SKINS,SKIN_BASE
from match import Match
from inputs import Controls,NEUTRAL
from luffy_pts_evolution import DURATION
class Stage:width=1280
class PTSSkins(unittest.TestCase):
 def test_skins(self):
  for cid in SKINS['luffy_pts'][1:]:
   self.assertIn(cid,playable_ids()); self.assertEqual(SKIN_BASE[cid],'luffy_pts')
   for form in (0,1):
    a,b=load_character(cid,form),load_character('luffy_pts',form)
    self.assertEqual(a.moves,b.moves);self.assertEqual(a.poses,b.poses);self.assertEqual(a.max_health,b.max_health)
    self.assertEqual(a.rig['pts_form'],form)
   m=Match(load_character(cid),load_character('base_goku'),Stage());m._begin_fight();a,b=m.main_fighters
   a.energy=100;m.step(Controls(pressed=['hv','ult']),NEUTRAL);self.assertEqual(a.state,'pts_transform')
   for _ in range(DURATION):m.step(NEUTRAL,NEUTRAL)
   self.assertEqual(a.data.id,cid);self.assertEqual(a.data.rig['pts_form'],1)
   a.x=500;b.x=550;a.facing=1;b.facing=-1;a.energy=100;move=a.data.moves['sk'];a._start_move(move,m,False,b)
   for _ in range(move.total+35):m.step(NEUTRAL,NEUTRAL)
   self.assertEqual(a.stats['hits'],10)
   a.reset_round(200,1);self.assertEqual(a.data.id,cid);self.assertEqual(a.data.rig['pts_form'],0)
if __name__=='__main__':unittest.main()

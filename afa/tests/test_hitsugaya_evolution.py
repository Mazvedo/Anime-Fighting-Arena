import unittest
from characters import load_character,playable_ids
from match import Match
from team_match import TeamMatch
from inputs import NEUTRAL,Controls
from hitsugaya_evolution import COST,DURATIONS,stage,pose,VISUAL
from characters.hitsugaya import pose_at
class Stage:width=1280
class Evolution(unittest.TestCase):
 def check(self,m):
  m._begin_fight();f,opp=m.main_fighters[:2];hp=f.health-427;f.health=hp
  for i in range(1,4):
   f.energy=COST-1;m.step(Controls(pressed=('hv','ult')),NEUTRAL);self.assertEqual(stage(f),i-1);self.assertEqual(f.state,'ground')
   f.energy=COST;m.step(Controls(pressed=('hv','ult')),NEUTRAL);self.assertEqual(f.state,'hitsugaya_transform');self.assertTrue(f.invulnerable);self.assertAlmostEqual(f.energy,0);self.assertEqual(stage(f),i-1)
   timer=m.time_left;xy=(opp.x,opp.alt,opp.health);other=opp.data.id
   for _ in range(DURATIONS[i]):m.step(NEUTRAL,Controls(pressed=('ult',),right=True))
   self.assertEqual(stage(f),i);self.assertEqual(f.state,'ground');self.assertEqual(f.health,hp);self.assertEqual(f.data.id,'hitsugaya');self.assertEqual(m.time_left,timer);self.assertEqual((opp.x,opp.alt,opp.health),xy);self.assertEqual(opp.data.id,other)
   for slot in ('sp','sk','sp_ult','hv_ult'):
    self.assertEqual(pose_at(slot,.55,f.data.moves[slot],f.data.rig['hitsugaya_form'])['hitsugaya_form'],VISUAL[i])
  self.assertEqual(f.data.moves['sp_ult'].projectile.name,'hitsugaya_video:storm:sp_ult:2')
  f.energy=100;m.step(Controls(pressed=('hv','ult')),NEUTRAL);self.assertEqual(f.state,'attack');self.assertEqual(stage(f),3)
  m.start_round();self.assertEqual(stage(m.main_fighters[0]),0)
 def test_duel(self):self.check(Match(load_character('hitsugaya'),load_character('goku'),Stage()))
 def test_team(self):self.check(TeamMatch((('hitsugaya','goku'),('vegeta',)),Stage(),'teams_cpu_vs_cpu',99,2))
 def test_selection(self):
  self.assertEqual([x for x in playable_ids() if x.startswith('hitsugaya')],['hitsugaya'])
 def test_poses(self):
  for i in range(1,4):
   self.assertEqual(pose(i,0)['hitsugaya_form'],VISUAL[i-1]);self.assertEqual(pose(i,1)['hitsugaya_form'],VISUAL[i])
if __name__=='__main__':unittest.main()

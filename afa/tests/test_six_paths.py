import unittest
from characters import load_character,playable_ids
from match import Match
from team_match import TeamMatch
from inputs import Controls,NEUTRAL
from six_paths_evolution import COST,DURATION
from intro_profiles import PROFILES
class Stage:width=1280
class SixPaths(unittest.TestCase):
 def test_roster(self):
  self.assertIn('naruto_six_paths',playable_ids());self.assertIn('naruto_six_paths',PROFILES)
  a,b=load_character('naruto_six_paths'),load_character('naruto_six_paths',1)
  self.assertEqual(len(a.moves),47);self.assertEqual(len(b.moves),47);self.assertGreater(a.walk_speed,load_character('naruto').walk_speed);self.assertNotEqual(a.moves['sp'].name,b.moves['sp'].name)
 def check_transform(self,m):
  m._begin_fight();a,b=m.main_fighters[:2];a.health-=123;hp=a.health;a.energy=COST-1
  m.step(Controls(pressed=('hv','ult')),NEUTRAL);self.assertEqual(a.state,'ground');a.energy=COST
  m.step(Controls(pressed=('hv','ult')),NEUTRAL);self.assertEqual(a.state,'six_transform');self.assertTrue(a.invulnerable);timer=m.time_left
  for _ in range(DURATION):m.step(NEUTRAL,NEUTRAL)
  self.assertEqual(a.data.rig['six_form'],1);self.assertEqual(a.health,hp);self.assertEqual(m.time_left,timer)
  m.start_round();self.assertEqual(m.main_fighters[0].data.rig['six_form'],0)
 def test_duel(self):self.check_transform(Match(load_character('naruto_six_paths'),load_character('goku'),Stage()))
 def test_team(self):self.check_transform(TeamMatch((('naruto_six_paths','goku'),('vegeta',)),Stage(),'teams_cpu_vs_cpu',99,2))
 def test_combat(self):
  for form in (0,1):
   for slot in ('lp','hv','sp','sk','ult','sp_ult','sk_ult'):
    d=load_character('naruto_six_paths',form);m=Match(d,load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.data=d;a.x=500;b.x=570;a.energy=100;a.facing=1;b.facing=-1;hp=b.health;a._start_move(a.data.moves[slot],m,False,b)
    for _ in range(a.move.total+95):m.step(NEUTRAL,NEUTRAL)
    self.assertLess(b.health,hp,(form,slot))
if __name__=='__main__':unittest.main()

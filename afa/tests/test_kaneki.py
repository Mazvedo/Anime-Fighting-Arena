import unittest
from characters import load_character,playable_ids
from match import Match
from team_match import TeamMatch
from inputs import Controls,NEUTRAL
from kaneki_evolution import COST,DURATION,fighter_frame
from intro_profiles import PROFILES
class Stage:width=1280
class KanekiTest(unittest.TestCase):
 def test_roster(self):
  self.assertIn('kaneki',playable_ids());self.assertIn('kaneki',PROFILES)
  forms=[load_character('kaneki',i) for i in range(3)]
  for i,d in enumerate(forms):self.assertEqual(len(d.moves),47);self.assertEqual(d.rig['kaneki_form'],i)
  self.assertEqual(len({d.moves['sp'].name for d in forms}),3)
 def check_transform(self,m):
  m._begin_fight();a=m.main_fighters[0];a.health-=123;hp=a.health;a.energy=COST-1
  m.step(Controls(pressed=('hv','ult')),NEUTRAL);self.assertEqual(a.state,'ground')
  for i in (1,2):
   a.energy=COST;m.step(Controls(pressed=('hv','ult')),NEUTRAL);self.assertEqual(a.state,'kaneki_transform');self.assertTrue(a.invulnerable);timer=m.time_left
   for _ in range(DURATION):m.step(NEUTRAL,NEUTRAL)
   self.assertEqual(a.data.rig['kaneki_form'],i);self.assertEqual(a.health,hp);self.assertEqual(m.time_left,timer);self.assertEqual(a.energy,0)
  m.start_round();self.assertEqual(m.main_fighters[0].data.rig['kaneki_form'],0)
 def test_duel(self):self.check_transform(Match(load_character('kaneki'),load_character('goku'),Stage()))
 def test_team(self):self.check_transform(TeamMatch((('kaneki','goku'),('vegeta',)),Stage(),'teams_cpu_vs_cpu',99,2))
 def test_combat(self):
  for form in range(3):
   for slot in ('lp','hv','sp','sk','ult','sp_ult','sk_ult'):
    d=load_character('kaneki',form);m=Match(d,load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.data=d;a.x=500;b.x=570;a.energy=100;a.facing=1;b.facing=-1;hp=b.health;a._start_move(a.data.moves[slot],m,False,b)
    for _ in range(a.move.total+95):m.step(NEUTRAL,NEUTRAL)
    self.assertLess(b.health,hp,(form,slot))
if __name__=='__main__':unittest.main()

import unittest
from characters import load_character,playable_ids
from match import Match
from team_match import TeamMatch
from inputs import Controls,NEUTRAL
from eren_evolution import COST,DURATION
from intro_profiles import PROFILES
class Stage:width=1280
class Eren(unittest.TestCase):
 def test_roster(self):
  self.assertEqual([c for c in playable_ids() if c.startswith('eren')],['eren'])
  self.assertIn('eren',PROFILES)
  for form in (0,1):
   c=load_character('eren',form);self.assertEqual(len(c.moves),47);self.assertEqual(c.rig['eren_form'],form);self.assertNotEqual(c.moves['sp_ult'].name,'Titã Fundador')
 def check_evolution(self,m):
  m._begin_fight();a,b=m.main_fighters[:2];a.health-=150;hp=a.health;timer=m.time_left
  a.energy=COST-1;m.step(Controls(pressed=('hv','ult')),NEUTRAL);self.assertEqual(a.state,'ground');a.energy=COST
  m.step(Controls(pressed=('hv','ult')),NEUTRAL);self.assertEqual(a.state,'eren_transform');self.assertTrue(a.invulnerable)
  timer=m.time_left
  for _ in range(DURATION):m.step(NEUTRAL,Controls(pressed=('ult',),right=True))
  self.assertEqual(a.state,'ground');self.assertEqual(a.health,hp);self.assertEqual(a.data.rig['eren_form'],1);self.assertEqual(m.time_left,timer)
  a.energy=COST
  m.step(Controls(pressed=('hv','ult')),NEUTRAL)
  for _ in range(DURATION):m.step(NEUTRAL,NEUTRAL)
  self.assertEqual(a.data.rig['eren_form'],2);self.assertEqual(a.health,hp)
  self.assertEqual(set(a.data.moves),{'ult'})
 def test_duel(self):self.check_evolution(Match(load_character('eren'),load_character('goku'),Stage()))
 def test_team(self):self.check_evolution(TeamMatch((('eren','goku'),('vegeta',)),Stage(),'teams_cpu_vs_cpu',99,2))
 def test_combat(self):
  for form in (0,1):
   for slot in ('lp','hv','sp','sk','ult'):
    m=Match(load_character('eren',form),load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.data=load_character('eren',form);a.x=500;b.x=555 if not form else 590;a.energy=100;a.facing=1;b.facing=-1;hp=b.health;a._start_move(a.data.moves[slot],m,False,b)
    for _ in range(a.move.total+90):m.step(NEUTRAL,NEUTRAL)
    self.assertLess(b.health,hp,(form,slot))
if __name__=='__main__':unittest.main()

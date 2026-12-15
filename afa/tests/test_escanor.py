import unittest
from characters import load_character,playable_ids
from match import Match
from team_match import TeamMatch
from inputs import Controls,NEUTRAL
from escanor_evolution import COST,DURATION,ONE_TICKS
from intro_profiles import PROFILES
from characters.escanor import intro_pose,spec
class Stage:width=1280
class Escanor(unittest.TestCase):
 def test_roster(self):
  self.assertEqual([x for x in playable_ids() if x.startswith('escanor')],['escanor']);self.assertIn('escanor',PROFILES)
  a,b=load_character('escanor'),load_character('escanor',1);self.assertEqual(len(a.moves),47);self.assertEqual(len(b.moves),47);self.assertNotEqual(a.moves['sp'].name,b.moves['sp'].name)
 def evolution(self,m):
  m._begin_fight();a,b=m.main_fighters[:2];a.health-=123;hp=a.health;a.energy=COST-1
  m.step(Controls(pressed=('hv','ult')),NEUTRAL);self.assertEqual(a.state,'ground');a.energy=COST
  m.step(Controls(pressed=('hv','ult')),NEUTRAL);self.assertEqual(a.state,'escanor_transform');self.assertTrue(a.invulnerable);timer=m.time_left
  for _ in range(DURATION):m.step(NEUTRAL,NEUTRAL)
  self.assertEqual(a.data.rig['escanor_form'],1);self.assertEqual(a.health,hp);self.assertEqual(m.time_left,timer);self.assertEqual(a.escanor_one_ticks,ONE_TICKS)
  for _ in range(ONE_TICKS):m.step(NEUTRAL,NEUTRAL)
  self.assertEqual(a.data.rig['escanor_form'],0)
 def test_duel(self):self.evolution(Match(load_character('escanor'),load_character('goku'),Stage()))
 def test_team(self):self.evolution(TeamMatch((('escanor','goku'),('vegeta',)),Stage(),'teams_cpu_vs_cpu',99,2))
 def test_intro(self):self.assertEqual(intro_pose(.1)['escanor_form'],-1);self.assertEqual(intro_pose(.9)['escanor_form'],0)
 def test_combat(self):
  for form in (0,1):
   for slot in ('lp','hv','sp','sk','ult','sp_ult','sk_ult'):
    d=load_character('escanor',form);m=Match(d,load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.data=d;a.escanor_one_ticks=ONE_TICKS;a.x=500;b.x=560;a.energy=100;a.facing=1;b.facing=-1;hp=b.health;a._start_move(a.data.moves[slot],m,False,b)
    for _ in range(a.move.total+90):m.step(NEUTRAL,NEUTRAL)
    self.assertLess(b.health,hp,(form,slot))
 def test_solar_hits(self):
  m=Match(load_character('escanor'),load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.x=500;b.x=560;a.energy=100;a.facing=1;b.facing=-1;b.health=100000;a._start_move(a.data.moves['sp_ult'],m,False,b)
  for _ in range(a.move.total+90):m.step(NEUTRAL,NEUTRAL)
  self.assertEqual(a.stats['hits'],26)
if __name__=='__main__':unittest.main()

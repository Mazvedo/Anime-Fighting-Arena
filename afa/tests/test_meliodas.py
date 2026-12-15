import unittest
from characters import load_character,playable_ids
from match import Match
from team_match import TeamMatch
from inputs import Controls,NEUTRAL
from meliodas_evolution import COST,DURATION
from intro_profiles import PROFILES
class Stage:width=1280
class Meliodas(unittest.TestCase):
 def test_roster(self):
  self.assertEqual([x for x in playable_ids() if x.startswith('meliodas')],['meliodas','meliodas_assault'])
  for cid,form,actual in [('meliodas',0,0),('meliodas',1,1),('meliodas_assault',0,2)]:
   c=load_character(cid,form);self.assertEqual(c.rig['meliodas_form'],actual);self.assertEqual(len(c.moves),47);self.assertIn(cid,PROFILES)
  self.assertEqual(len({load_character(cid,form).moves['sp'].name for cid,form in [('meliodas',0),('meliodas',1),('meliodas_assault',0)]}),2) # dark shared by two; other slots differ
  self.assertEqual(load_character('meliodas_assault').moves['sk_ult'].projectile.rehit,2)
 def evolution(self,m):
  m._begin_fight();a,b=m.main_fighters[:2];a.health-=123;hp=a.health;a.energy=COST-1
  m.step(Controls(pressed=('hv','ult')),NEUTRAL);self.assertEqual(a.state,'ground');a.energy=COST
  m.step(Controls(pressed=('hv','ult')),NEUTRAL);self.assertEqual(a.state,'meliodas_transform');self.assertTrue(a.invulnerable);timer=m.time_left
  for _ in range(DURATION):m.step(NEUTRAL,NEUTRAL)
  self.assertEqual(a.data.rig['meliodas_form'],1);self.assertEqual(a.health,hp);self.assertEqual(m.time_left,timer);self.assertEqual(a.state,'ground');m.start_round();self.assertEqual(m.main_fighters[0].data.rig['meliodas_form'],0)
 def test_duel(self):self.evolution(Match(load_character('meliodas'),load_character('goku'),Stage()))
 def test_team(self):self.evolution(TeamMatch((('meliodas','goku'),('vegeta',)),Stage(),'teams_cpu_vs_cpu',99,2))
 def test_combat(self):
  for cid,form in [('meliodas',0),('meliodas',1),('meliodas_assault',0)]:
   for slot in ('lp','hv','sp','sk','ult','sp_ult','sk_ult'):
    a_data=load_character(cid,form);m=Match(a_data,load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.data=a_data;a.x=500;b.x=560;a.energy=100;a.facing=1;b.facing=-1;hp=b.health;a._start_move(a.data.moves[slot],m,False,b)
    for _ in range(a.move.total+90):m.step(NEUTRAL,NEUTRAL)
    self.assertLess(b.health,hp,(cid,form,slot))
 def test_assault_finale_hits(self):
  m=Match(load_character('meliodas_assault'),load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.x=500;b.x=560;a.energy=100;a.facing=1;b.facing=-1;b.health=100000;a._start_move(a.data.moves['sk_ult'],m,False,b)
  for _ in range(a.move.total+90):m.step(NEUTRAL,NEUTRAL)
  self.assertEqual(a.stats['hits'],115)
if __name__=='__main__':unittest.main()

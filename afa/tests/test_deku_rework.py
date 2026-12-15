import unittest
from characters import load_character
from match import Match
from team_match import TeamMatch
from inputs import Controls,NEUTRAL
from deku_evolution import COST,DURATION,fighter_frame
class Stage:width=1280
class DekuTest(unittest.TestCase):
 def test_forms(self):
  for i in (0,1):
   d=load_character('deku',i);self.assertEqual(len(d.moves),47);self.assertEqual(d.rig['deku_form'],i)
 def check_transform(self,m):
  m._begin_fight();a=m.main_fighters[0];a.health-=123;hp=a.health;a.energy=COST-1
  m.step(Controls(pressed=('hv','ult')),NEUTRAL);self.assertEqual(a.state,'ground')
  a.energy=COST;m.step(Controls(pressed=('hv','ult')),NEUTRAL);self.assertEqual(a.state,'deku_transform');self.assertTrue(a.invulnerable);timer=m.time_left
  for _ in range(DURATION):m.step(NEUTRAL,NEUTRAL)
  self.assertEqual(a.data.rig['deku_form'],1);self.assertEqual(a.health,hp);self.assertEqual(m.time_left,timer);self.assertEqual(a.energy,0)
  m.start_round();self.assertEqual(m.main_fighters[0].data.rig['deku_form'],0)
 def test_duel(self):self.check_transform(Match(load_character('deku'),load_character('goku'),Stage()))
 def test_team(self):self.check_transform(TeamMatch((('deku','goku'),('vegeta',)),Stage(),'teams_cpu_vs_cpu',99,2))
 def test_supers(self):
  for form,slot,count in ((0,'sp_ult',140),(1,'sp_ult',75),(1,'hv_ult',600)):
   d=load_character('deku',form);m=Match(d,load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.data=d;a.x=500;b.x=570;a.energy=100;a.facing=1;b.facing=-1;a._start_move(a.data.moves[slot],m,False,b)
   for _ in range(a.move.total+95):m.step(NEUTRAL,NEUTRAL)
   self.assertEqual(a.stats['hits'],count)
 def test_giant_fists(self):
  for slot in ('hv_ult','air_hv_ult'):
   for facing in (1,-1):
    data=load_character('deku',1);m=Match(data,load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.data=data;a.x=500;b.x=500+70*facing;a.facing=facing;b.facing=-facing;a.energy=100;hp=b.health;a._start_move(data.moves[slot],m,False,b);total=a.move.total
    heights=[]
    for _ in range(total+95):
     m.step(NEUTRAL,NEUTRAL)
     if m.projectiles:heights.append(a.alt)
    self.assertEqual(a.stats['hits'],600);self.assertEqual(hp-b.health,1810);self.assertTrue(heights);self.assertGreaterEqual(min(heights),150);self.assertEqual(a.alt,0)
if __name__=='__main__':unittest.main()

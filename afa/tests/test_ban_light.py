import unittest
from characters import load_character,playable_ids
from match import Match
from team_match import TeamMatch
from inputs import NEUTRAL
from kira_regen import mark,advance
from intro_profiles import PROFILES
class Stage:width=1280
class BanLight(unittest.TestCase):
 def make(self):
  m=Match(load_character('light_yagami'),load_character('ban'),Stage());m._begin_fight();return m
 def test_roster(self):
  for cid in ('light_yagami','ban'):
   self.assertIn(cid,playable_ids());self.assertIn(cid,PROFILES);self.assertEqual(len(load_character(cid).moves),47)
 def test_heal(self):
  m=self.make();a,b=m.main_fighters;b.health-=7;hp=b.health
  for _ in range(59):m.step(NEUTRAL,NEUTRAL)
  self.assertEqual(b.health,hp);m.step(NEUTRAL,NEUTRAL);self.assertEqual(b.health,hp+5)
  for _ in range(60):m.step(NEUTRAL,NEUTRAL)
  self.assertEqual(b.health,b.data.max_health)
 def test_countdown_combat(self):
  m=self.make();a,b=m.main_fighters;a.x=500;b.x=600;a.facing=1;b.facing=-1;a.energy=100
  a._start_move(a.data.moves['ult'],m,False,b)
  for _ in range(150):
   m.step(NEUTRAL,NEUTRAL)
   if b.kira_ticks:break
  self.assertEqual(b.kira_ticks,600)
  for _ in range(599):m.step(NEUTRAL,NEUTRAL)
  self.assertEqual(b.kira_ticks,1);self.assertGreater(b.health,0);m.step(NEUTRAL,NEUTRAL);self.assertEqual(b.health,0);self.assertEqual(m.phase,'ko')
 def test_mark_does_not_stack(self):
  m=self.make();a,b=m.main_fighters;self.assertTrue(mark(m,a,b));b.kira_ticks=300;self.assertFalse(mark(m,a,b));self.assertEqual(b.kira_ticks,300)
 def test_reset(self):
  m=self.make();a,b=m.main_fighters;mark(m,a,b);b.ban_heal_ticks=30;m.start_round();self.assertEqual(b.kira_ticks,0);self.assertEqual(b.ban_heal_ticks,0)
 def test_team(self):
  m=TeamMatch((('light_yagami','goku'),('ban','vegeta')),Stage(),'teams_cpu_vs_cpu',99,2);m._begin_fight();a,b,c,d=m.main_fighters;mark(m,a,b);b.kira_ticks=1;m.tick+=1;advance(m);self.assertEqual(b.health,0);self.assertGreater(d.health,0);self.assertEqual(m.phase,'fight')
 def test_pause_and_source_ko(self):
  m=self.make();a,b=m.main_fighters;mark(m,a,b);m.tick+=1;advance(m,True);self.assertEqual(b.kira_ticks,600);a.health=0;advance(m);self.assertEqual(b.kira_ticks,0)
if __name__=='__main__':unittest.main()

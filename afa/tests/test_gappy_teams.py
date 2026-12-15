import unittest
from characters import load_character,playable_ids
from match import Match
from team_match import TeamMatch
from inputs import NEUTRAL
from stand_motion import is_stand
class Stage:width=1280
class GappyTests(unittest.TestCase):
 def test_attacks(self):
  c=load_character('gappy');self.assertIn('gappy',playable_ids());self.assertTrue(is_stand(c.rig));self.assertEqual(len(c.moves),47)
  for slot in c.moves:
   for direction in (-1,1):
    with self.subTest(slot=slot,direction=direction):
     g=Match(load_character('gappy'),load_character('goku'),Stage());g._begin_fight();a,b=g.fighters;a.x,b.x=600,600+40*direction;a.energy,b.health=100,100000;a.facing,b.facing=direction,-direction
     if slot.startswith('air_') or slot=='d_air_hv':a.alt=b.alt=100
     a._start_move(a.data.moves[slot],g,False,b)
     for _ in range(1000):
      g.step(NEUTRAL,NEUTRAL)
      if a.move is None and not g.projectiles:break
     self.assertIsNone(a.move);self.assertGreater(a.stats['hits'],0)
class TeamsTests(unittest.TestCase):
 def make(self,teams):return TeamMatch(teams,Stage(),'teams_cpu_vs_cpu',99,1)
 def test_all_active(self):
  for sizes in ((2,2),(1,2),(2,1),(1,1)):
   m=self.make((('gappy','jolyne')[:sizes[0]],('johnny','goku')[:sizes[1]]));self.assertEqual(len(m.fighters),sum(sizes));self.assertEqual([len(m.members_of(i)) for i in (0,1)],list(sizes));m._begin_fight()
   for _ in range(20):m.step(NEUTRAL,NEUTRAL)
   self.assertEqual(m.phase,'fight')
 def test_ko_no_replacement(self):
  m=self.make((('gappy','jolyne'),('johnny',)));m._begin_fight();a,b,c=m.fighters;b.health=321;b.energy=42;a.health=0;m._end_round('ko');self.assertEqual(m.fighters,(a,b,c));self.assertEqual((b.health,b.energy),(321,42));self.assertIsNone(m.round_result);c.health=0;m._end_round('ko');self.assertEqual(m.round_result,('ko',1))
 def test_both_teams_continue(self):
  m=self.make((('gappy','jolyne'),('johnny','goku')));m.fighters[0].health=m.fighters[1].health=0;m._end_round('ko');self.assertIsNone(m.round_result);self.assertEqual(m.opponent(m.fighters[2]),m.fighters[3])
 def test_last_ko(self):
  m=self.make((('gappy','jolyne'),('johnny',)));m.fighters[0].health=m.fighters[1].health=0;m._end_round('ko');self.assertEqual(m.round_result,('ko',0))
 def test_new_round(self):
  m=self.make((('gappy','jolyne'),('johnny','goku')));m.fighters[0].health=0;m.start_round();self.assertTrue(all(f.health==f.data.max_health for f in m.fighters));self.assertEqual(len(m.fighters),4)
 def test_time(self):
  m=self.make((('gappy','jolyne'),('johnny',)));m.fighters[1].health=0.1;m._end_round('time');self.assertEqual(m.round_result,('time',0))
 def test_friendly_fire(self):
  m=self.make((('gappy','jolyne'),('johnny','goku')));m._begin_fight();a,b,c,d=m.fighters;a.x,c.x,b.x,d.x=500,520,550,590;a.facing=1;hp=c.health
  a._start_move(a.data.moves['lp'],m,False,b)
  for _ in range(40):m.step(NEUTRAL,NEUTRAL)
  self.assertEqual(c.health,hp);self.assertGreater(a.stats['hits'],0)
 def test_ai_simultaneous(self):
  from ai import BattleAI
  m=self.make((('gappy','jolyne'),('johnny','goku')));m._begin_fight();agents=[BattleAI('normal',seed=i+20) for i in range(4)]
  for _ in range(1800):
   cs=[ai.controls(f,m.opponent(f),m) for ai,f in zip(agents,m.fighters)];m.step(*cs)
   if m.phase!='fight':break
  self.assertTrue(all(f.stats['hits']>0 for f in m.fighters),[f.stats for f in m.fighters])

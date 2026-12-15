"""Headless coverage: roster, guests, first-round timings, combat unchanged."""
import sys, os
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
import unittest
from characters import load_character
from characters.roster import ROSTER
from cinematic_intros import PROFILES, MOTION, COLORS, SHOT, length, active, current
from match import Match
from team_match import TeamMatch
from inputs import NEUTRAL
from settings import INTRO_FRAMES
class Stage:width=1280
class Intros(unittest.TestCase):
 def test_roster(self):
  ids={r.id for r in ROSTER};self.assertEqual(ids,set(PROFILES));self.assertEqual(len(ids),len(ROSTER))
  for cid,(motion,motif,guests,title,desc) in PROFILES.items():
   with self.subTest(cid=cid):
    self.assertIn(motion,MOTION);self.assertIn(motif,COLORS);self.assertTrue(set(guests)<=ids);self.assertTrue(title and desc)
    self.assertEqual(load_character(cid).id,cid)
 def test_fusion_and_escort(self):
  for cid in PROFILES:
   if cid.startswith(('gogeta_','vegetto_')):self.assertEqual(PROFILES[cid][2],('base_goku','base_vegeta'))
  self.assertEqual(PROFILES['bills'][2],('whis',))
 def check_match(self,m):
  m.intro_duration=length(m);hp=[f.health for f in m.main_fighters];ki=[f.energy for f in m.main_fighters];time=m.time_left
  for t in range(m.intro_duration):
   self.assertEqual(m.phase,'intro')
   if t<SHOT*len(m.main_fighters):self.assertTrue(active(m));self.assertIs(current(m)[0],m.main_fighters[t//SHOT])
   else:self.assertFalse(active(m))
   m.step(NEUTRAL,NEUTRAL)
  self.assertEqual(m.phase,'fight');self.assertEqual(hp,[f.health for f in m.main_fighters]);self.assertEqual(ki,[f.energy for f in m.main_fighters]);self.assertEqual(time,m.time_left)
  m.start_round();m.intro_duration=length(m);self.assertEqual(m.intro_duration,INTRO_FRAMES)
 def test_duel(self):self.check_match(Match(load_character('bills'),load_character('gogeta_blue'),Stage()))
 def test_teams(self):self.check_match(TeamMatch((('renji','yhwach'),('base_goku','vegetto_base')),Stage(),'teams_cpu_vs_cpu',99,2))
 def test_training(self):
  m=Match(load_character('goku'),load_character('vegeta'),Stage(),mode='training');self.assertEqual(length(m),INTRO_FRAMES);self.assertFalse(active(m))
if __name__=='__main__':unittest.main(verbosity=2)

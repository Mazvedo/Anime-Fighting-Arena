import unittest
from characters import load_character
from match import Match
from team_match import TeamMatch
from inputs import Controls,NEUTRAL
from eren_evolution import COST,DURATION
from eren_rumbling import PREFIX,INTERVAL
class Stage:width=1280
class Rumbling(unittest.TestCase):
 def prepare(self,m):
  m._begin_fight();a,b=m.main_fighters[:2];hp=a.health
  for form in (1,2):
   a.energy=COST;m.step(Controls(pressed=('hv','ult')),NEUTRAL)
   timer=m.time_left
   for _ in range(DURATION):m.step(NEUTRAL,NEUTRAL)
   self.assertEqual(a.data.rig['eren_form'],form);self.assertEqual(a.health,hp);self.assertEqual(m.time_left,timer)
  self.assertEqual(set(a.data.moves),{'ult'});self.assertEqual(a.data.moves['ult'].cost,0)
  return a,b
 def test_distinct_moves(self):
  h,t,f=[load_character('eren',i) for i in range(3)]
  for slot in ('sk','ult','sp','sp_ult'):
   self.assertNotEqual(h.moves[slot].name,t.moves[slot].name)
  self.assertEqual(set(f.moves),{'ult'})
  for c in (h,t):self.assertFalse(any('eren_video:founder:' in m.projectile.name for m in c.moves.values() if m.projectile))
 def test_march_and_time(self):
  m=Match(load_character('eren'),load_character('goku'),Stage());a,b=self.prepare(m);x=a.x;hp=b.health
  for _ in range(10):m.step(Controls(left=True,up=True,dash=True,pressed=('lp','hv')),NEUTRAL)
  self.assertFalse(a.eren_rumbling);self.assertEqual(a.x,x)
  m.step(Controls(pressed=('ult',)),NEUTRAL)
  for _ in range(520):
   m.step(Controls(right=True,up=True,dash=True,pressed=('lp','sp','ult')),NEUTRAL)
   self.assertEqual(a.x,x);self.assertEqual(a.alt,0)
  self.assertLess(b.health,hp);self.assertTrue(a.eren_rumbling);self.assertGreaterEqual(len(m.projectiles),2)
  m.time_left=1;m.step(NEUTRAL,NEUTRAL);self.assertFalse(a.eren_rumbling);self.assertFalse(any(p.data.name.startswith(PREFIX) for p in m.projectiles))
 def test_ko_and_round_reset(self):
  m=Match(load_character('eren'),load_character('goku'),Stage());a,b=self.prepare(m);b.health=1;m.step(Controls(pressed=('ult',)),NEUTRAL)
  for _ in range(350):
   if m.phase!='fight':break
   m.step(NEUTRAL,NEUTRAL)
  self.assertLessEqual(b.health,0);self.assertEqual(m.phase,'ko');self.assertFalse(a.eren_rumbling);self.assertFalse(m.projectiles)
  m.start_round();self.assertEqual(a.data.rig['eren_form'],0)
 def test_head_only(self):
  from settings import GROUND_Y
  from attacks import ProjectileData,Projectile
  from geometry import Box
  import combat
  m=Match(load_character('eren'),load_character('goku'),Stage());a,b=self.prepare(m)
  head,=a.hurtboxes();self.assertEqual((head.x,head.y,head.w,head.h),(a.x-23,GROUND_Y-207,46,52))
  self.assertFalse(head.overlaps(Box(a.x-20,GROUND_Y-70,40,60)))
  self.assertFalse(head.overlaps(Box(a.x+100,GROUND_Y-205,40,50)))
  hp=a.health;pd=ProjectileData('head_test',80,0,(16,16),(0,0))
  m.projectiles=[Projectile(b,pd,a.x,GROUND_Y-40,1)];combat.resolve(m);self.assertEqual(a.health,hp)
  m.projectiles=[Projectile(b,pd,a.x,head.cy,1)];combat.resolve(m);self.assertLess(a.health,hp)
 def test_two_flanks(self):
  m=Match(load_character('eren'),load_character('goku'),Stage());a,b=self.prepare(m)
  m.step(Controls(pressed=('ult',)),NEUTRAL)
  ps=[p for p in m.projectiles if p.data.name.startswith(PREFIX)]
  self.assertEqual(len(ps),6);self.assertEqual(sum(p.facing==1 for p in ps),3);self.assertEqual(sum(p.facing==-1 for p in ps),3)
  positions=[p.x for p in ps];m.step(NEUTRAL,NEUTRAL)
  self.assertTrue(all((p.x-x)*p.facing>0 for p,x in zip(ps,positions)))
 def test_team(self):
  m=TeamMatch((('eren','goku'),('vegeta',)),Stage(),'teams_cpu_vs_cpu',99,2);a,b=self.prepare(m);m.step(Controls(pressed=('ult',)),NEUTRAL)
  self.assertTrue(a.eren_rumbling);self.assertTrue(m.projectiles);m.time_left=1;m.step(NEUTRAL,NEUTRAL);self.assertFalse(a.eren_rumbling);self.assertFalse(m.projectiles)
if __name__=='__main__':unittest.main()

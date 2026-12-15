import unittest
from characters import load_character
from match import Match
from team_match import TeamMatch
from settings import GROUND_Y
from inputs import NEUTRAL
from kira_assist_timing import LIFE,WINDOWS
class Stage:width=1280
class LightAssists(unittest.TestCase):
 def setup_match(self):
  m=Match(load_character('light_yagami'),load_character('ban'),Stage());m._begin_fight();return m
 def test_car_edges(self):
  for facing in (-1,1):
   m=self.setup_match();a,b=m.main_fighters;a.x=640;a.facing=facing
   d=a.data.moves['f_sp'].projectile;m.spawn_projectile(a,d);p=m.projectiles[-1]
   self.assertEqual(p.x,0 if facing>0 else m.stage.width);self.assertEqual(p.box().bottom,GROUND_Y);self.assertEqual(p.data.size,(170,82))
   start=p.x;p.update(b);self.assertGreater((p.x-start)*facing,0)
   for _ in range(round(m.stage.width/(abs(p.vx)/60))+5):p.update(b)
   self.assertGreater((p.x-start)*facing,m.stage.width);self.assertFalse(p.dead)
 def test_car_writing_before_spawn(self):
  m=self.setup_match();a,b=m.main_fighters;a.x=500;b.x=600;a.facing=1;a.energy=100;move=a.data.moves['f_sp'];a._start_move(move,m,False,b)
  for _ in range(100):
   m.step(NEUTRAL,NEUTRAL)
   if a.move_f<move.projectile_frame:self.assertFalse(m.projectiles)
   if m.projectiles:break
  self.assertGreaterEqual(a.move_f,move.projectile_frame)
  self.assertTrue(m.projectiles);self.assertLess(m.projectiles[0].x,a.x)
 def test_assist_windows(self):
  for slot,kind in [('f_sk','misa'),('sk','rem'),('sk_ult','police')]:
   m=self.setup_match();a,b=m.main_fighters;a.x=500;b.x=600;a.facing=1;m.spawn_projectile(a,a.data.moves[slot].projectile);p=m.projectiles[-1]
   self.assertEqual(p.life,LIFE[kind]);self.assertEqual(p.x,b.x)
   hits=[]
   for age in range(p.life):
    p.age=age
    if p.can_hit():hits.append(age);p.last_hit_age=age
   self.assertEqual(tuple(hits),WINDOWS[kind])
 def test_car_team(self):
  m=TeamMatch((('light_yagami','goku'),('ban','vegeta')),Stage(),'teams_cpu_vs_cpu',99,2);m._begin_fight();a=m.main_fighters[0];a.facing=-1;m.spawn_projectile(a,a.data.moves['f_sp'].projectile);self.assertEqual(m.projectiles[-1].x,m.stage.width)
if __name__=='__main__':unittest.main()

import unittest
from characters import load_character
from characters.ban_light import pose_at,spec
from player import phase_u
from match import Match
from inputs import NEUTRAL
class Stage:width=1280
class LightRework(unittest.TestCase):
 def test_slots(self):
  d=load_character('light_yagami')
  for slot,k in [('sk_ult','police'),('hv_ult','dome'),('f_sp','car'),('ult','notebook'),('sp_ult','notebook')]:
   m=d.moves[slot];self.assertEqual(spec(d.id,slot)[0],k);self.assertEqual(m.projectile_frame,m.startup);self.assertGreaterEqual(m.startup,36)
   self.assertGreater(pose_at(d.id,slot,phase_u(m,m.startup//2),m)['bl_write'],.8)
   self.assertEqual(pose_at(d.id,slot,phase_u(m,m.startup+1),m)['bl_write'],0)
 def test_no_mark_during_writing(self):
  m=Match(load_character('light_yagami'),load_character('ban'),Stage());m._begin_fight();a,b=m.main_fighters;a.x=500;b.x=600;a.facing=1;a.energy=100;a._start_move(a.data.moves['ult'],m,False,b)
  for _ in range(30):m.step(NEUTRAL,NEUTRAL);self.assertEqual(b.kira_ticks,0)
  for _ in range(120):
   m.step(NEUTRAL,NEUTRAL)
   if b.kira_ticks:break
  self.assertEqual(b.kira_ticks,600)
if __name__=='__main__':unittest.main()

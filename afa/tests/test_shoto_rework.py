import unittest
from characters import load_character
from match import Match
from inputs import NEUTRAL
from characters.todoroki import spec
class Stage:width=1280
class ShotoTest(unittest.TestCase):
 def test_kit(self):
  d=load_character('todoroki');self.assertEqual(len(d.moves),47);self.assertTrue(d.rig['shoto_new_sprite'])
  for s,m in d.moves.items():
   self.assertEqual(m.slot,s);self.assertIn(s,d.poses)
   if m.projectile:self.assertTrue(m.projectile.name.startswith('shoto_new:'))
 def test_exact_stationary_supers(self):
  for slot in ('sk','f_ult','cr_ult','sk_ult','hv_ult','ult','hv','f_sk'):
   for direction in (1,-1):
    d=load_character('todoroki');m=Match(d,load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.x=500;b.x=500+70*direction;a.facing=direction;b.facing=-direction;a.energy=100;move=a.data.moves[slot];a._start_move(move,m,False,b)
    for _ in range(move.total+100):m.step(NEUTRAL,NEUTRAL)
    self.assertEqual(a.stats['hits'],spec(slot)[2],(slot,direction))
 def test_moving_projectiles(self):
  for slot in ('sp','f_sp','cr_sp','cr_sk'):
   m=Match(load_character('todoroki'),load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.x=500;b.x=570;a.facing=1;b.facing=-1;a.energy=100;move=a.data.moves[slot];a._start_move(move,m,False,b)
   for _ in range(move.total+100):m.step(NEUTRAL,NEUTRAL)
   self.assertGreater(a.stats['hits'],0,slot)
if __name__=='__main__':unittest.main()

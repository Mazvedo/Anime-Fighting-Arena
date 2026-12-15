import unittest
from characters import load_character
from characters.ban_rework import spec, pose_at, WEAPON
from inputs import NEUTRAL
from match import Match
class Stage:width=1280
class BanRework(unittest.TestCase):
 def test_kit(self):
  d=load_character('ban');self.assertEqual(len(d.moves),47)
  for slot,m in d.moves.items():
   k,_,n=spec(slot)
   self.assertEqual(pose_at(slot,.45,m)['ban_prop'],k in WEAPON)
   self.assertTrue(pose_at(slot,.45,m)['bl_active'])
   self.assertFalse(pose_at(slot,1,m)['bl_active'])
 def test_sequences(self):
  for slot,count in [('ult',17),('sp_ult',30),('sk_ult',18)]:
   with self.subTest(slot=slot):
    m=Match(load_character('ban'),load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.x=500;b.x=550;a.facing=1;b.facing=-1;a.energy=100
    a._start_move(a.data.moves[slot],m,False,b)
    for _ in range(300):m.step(NEUTRAL,NEUTRAL)
    self.assertEqual(a.stats['hits'],count)
if __name__=='__main__':unittest.main()

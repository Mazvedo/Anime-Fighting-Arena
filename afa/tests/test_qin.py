import unittest
from characters import load_character
from characters.qin_shi_huang import spec
from match import Match
from inputs import NEUTRAL
class Stage:width=1280
class QinTest(unittest.TestCase):
 def test_kit(self):
  d=load_character('qin_shi_huang');self.assertEqual(len(d.moves),47)
  for slot,m in d.moves.items():self.assertEqual(m.slot,slot);self.assertIn(slot,d.poses)
 def test_specials(self):
  for slot in ('sp','sk','f_sp','f_sk','cr_sp','cr_sk','f_ult','ult','sp_ult','sk_ult','hv_ult'):
   for direction in (1,-1):
    with self.subTest(slot=slot,direction=direction):
     m=Match(load_character('qin_shi_huang'),load_character('base_goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.x=500;b.x=500+70*direction;a.facing=direction;b.facing=-direction;a.energy=100;move=a.data.moves[slot];a._start_move(move,m,False,b)
     for _ in range(move.total+100):m.step(NEUTRAL,NEUTRAL)
     self.assertEqual(a.stats['hits'],spec(slot)[2])
if __name__=='__main__':unittest.main()

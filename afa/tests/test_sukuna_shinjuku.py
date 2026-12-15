import unittest
from characters import load_character,playable_ids
from characters.sukuna_shinjuku import spec,SHADOW_SLOTS
from match import Match
from inputs import NEUTRAL
class Stage:width=1280
class SukunaShinjukuTest(unittest.TestCase):
 def test_kit(self):
  c=load_character('sukuna_shinjuku');self.assertIn('sukuna_shinjuku',playable_ids());self.assertEqual(len(c.moves),47)
  for slot,m in c.moves.items():self.assertEqual(m.slot,slot);self.assertIn(slot,c.poses)
 def simulate(self,slot,direction,distance):
  m=Match(load_character('sukuna_shinjuku'),load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.x=600;b.x=600+distance*direction;a.facing=direction;b.facing=-direction;a.energy=100;b.health=100000
  if slot.startswith('air_'):a.alt=b.alt=100
  mv=a.data.moves[slot];a._start_move(mv,m,False,b);initial=b.x;peak=0
  for _ in range(max(450,mv.total+100)):
   m.step(NEUTRAL,NEUTRAL);peak=max(peak,sum(p.data.megumi_divine_dog for p in m.projectiles))
  return m,a,b,initial,peak
 def test_original_specials(self):
  for slot in ('sp','sk','ult','sp_ult','sk_ult'):
   for d in (1,-1):
    with self.subTest(slot=slot,direction=d):
     m,a,b,_,_=self.simulate(slot,d,58);self.assertEqual(a.stats['hits'],spec(slot)[2])
 def test_ten_shadows(self):
  for slot in SHADOW_SLOTS:
   for d in (1,-1):
    with self.subTest(slot=slot,direction=d):
     m,a,b,initial,peak=self.simulate(slot,d,110)
     self.assertGreater(a.stats['hits'],0);self.assertLessEqual(peak,1);self.assertFalse(m.projectiles)
     if slot=='f_sk':self.assertLess(abs(b.x-initial),2)
     if slot=='f_ult':self.assertEqual(a.stats['hits'],5)
     if slot in ('hv_ult','air_hv_ult'):self.assertGreater(a.stats['hits'],1)

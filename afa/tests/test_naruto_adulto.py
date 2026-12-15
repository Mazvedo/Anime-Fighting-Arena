import unittest
from types import SimpleNamespace as NS
from characters import load_character,playable_ids
from characters.roster import SKINS,SKIN_BASE
from intro_profiles import PROFILES
from match import Match
from inputs import NEUTRAL

class AdultNarutoTests(unittest.TestCase):
 def test_skin(self):
  self.assertIn('naruto_adulto',playable_ids());self.assertEqual(SKIN_BASE['naruto_adulto'],'naruto');self.assertIn('naruto_adulto',SKINS['naruto']);self.assertEqual(PROFILES['naruto_baryon'][2],('naruto_adulto',));self.assertIn('naruto_adulto',PROFILES)
 def test_buffs(self):
  n,a=map(load_character,('naruto','naruto_adulto'));self.assertGreater(a.max_health,n.max_health);self.assertGreater(a.dash_speed,n.dash_speed);self.assertEqual(set(n.moves),set(a.moves));self.assertGreater(a.moves['sp'].damage,n.moves['sp'].damage);self.assertGreater(a.moves['sp_ult'].projectile.size[0],n.moves['sp_ult'].projectile.size[0]);self.assertEqual(a.moves['sk_ult'].clone_count,9);self.assertEqual(n.moves['sk_ult'].clone_count,4)
 def test_combat(self):
  for slot in ('sp','ult','f_sp','f_ult','sk_ult','cr_ult','sp_ult','hv'):
   with self.subTest(slot=slot):
    m=Match(load_character('naruto_adulto'),load_character('goku'),NS(width=1280));m._begin_fight();a,b=m.main_fighters;a.x=500;b.x=570;a.energy=100;a.facing=1;b.facing=-1;hp=b.health;a._start_move(a.data.moves[slot],m,False,b);self.assertEqual(len(getattr(m,'_active_clone_boxes',[])),a.move.clone_count if a.move.spawn_clone else 0)
    for _ in range(a.move.total+125):m.step(NEUTRAL,NEUTRAL)
    self.assertLess(b.health,hp)
if __name__=='__main__':unittest.main()

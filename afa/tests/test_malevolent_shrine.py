"""The two Sukuna kits share the same domain backdrop timing."""
import unittest
from types import SimpleNamespace as NS
from characters import load_character
from renders.malevolent_shrine import domain_alpha, is_shrine_move

class ShrineBackdropTest(unittest.TestCase):
    def test_both_versions_and_aerial(self):
        for cid in ('sukuna','sukuna_shinjuku'):
            c=load_character(cid)
            for slot in ('sk_ult','air_sk_ult'):
                with self.subTest(cid=cid,slot=slot):
                    move=c.moves[slot]
                    self.assertTrue(is_shrine_move(move))
                    f=NS(data=c,state='attack',move=move,move_f=0)
                    self.assertEqual(domain_alpha([f]),0)
                    f.move_f=4;self.assertEqual(domain_alpha([f]),.5)
                    f.move_f=32;self.assertEqual(domain_alpha([f]),1)
                    f.move_f=move.total-18;self.assertEqual(domain_alpha([f]),.5)
                    f.move_f=move.total;self.assertEqual(domain_alpha([f]),0)
                    f.state='idle';self.assertEqual(domain_alpha([f]),0)
                    p=NS(data=move.projectile,age=10,dead=False)
                    self.assertEqual(domain_alpha([f],[p]),1)
                    p.age=p.data.lifetime-6;self.assertEqual(domain_alpha([f],[p]),.5)
                    p.dead=True;self.assertEqual(domain_alpha([f],[p]),0)
            self.assertFalse(is_shrine_move(c.moves['sp_ult']))
            self.assertFalse(is_shrine_move(c.moves['ult']))

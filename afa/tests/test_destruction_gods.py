import unittest
from characters import load_character
from characters.roster import SKINS
from characters.destruction_gods import IDS,ANGELS
from intro_profiles import PROFILES
from match import Match
from inputs import NEUTRAL
import combat
from settings import KI_PER_BAR,GROUND_Y
from player import S_BLOCK
class Stage:width=1280
class Destruction(unittest.TestCase):
    def test_selection_and_kits(self):
        self.assertEqual(SKINS['bills'],IDS)
        base=load_character('bills')
        for cid in IDS:
            c=load_character(cid)
            self.assertEqual(PROFILES[cid][2],(ANGELS[cid],))
            self.assertEqual(c.moves['hv_ult'].cost,3*KI_PER_BAR)
            self.assertTrue(c.moves['hv_ult'].projectile.hitkill_unblocked)
            if cid!='bills':self.assertNotEqual(c.moves['sp'].projectile.name,base.moves['sp'].projectile.name)
    def test_hakai_collision(self):
        for cid in IDS:
            m=Match(load_character(cid),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
            a.x=550;b.x=650;a.facing=1;b.facing=-1;a.energy=100
            a._start_move(a.data.moves['hv_ult'],m,False,b)
            for _ in range(140):
                m.step(NEUTRAL,NEUTRAL)
                if m.phase=='ko':break
            self.assertEqual(b.health,0,cid);self.assertTrue(b.hakai_erased,cid);self.assertEqual(m.phase,'ko',cid)
            m.start_round();self.assertFalse(b.hakai_erased);self.assertGreater(b.health,0)
    def test_hakai_block(self):
        m=Match(load_character('bills'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters;b.state=S_BLOCK;b.block_crouch=False
        combat._apply(m,a,b,a.data.moves['hv_ult'].projectile,(b.x,GROUND_Y-44),1,None,False,False)
        self.assertGreater(b.health,0);self.assertFalse(b.hakai_erased)
    def test_sonic(self):
        m=Match(load_character('rumoosh'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
        combat._apply(m,a,b,a.data.moves['sp'].projectile,(b.x,GROUND_Y-44),1,None,False,False)
        self.assertGreaterEqual(b.god_paralyze_timer,90)
if __name__=='__main__':unittest.main()

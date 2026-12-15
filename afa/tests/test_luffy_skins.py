"""Luffy's alternate costumes share the complete Stardust V2 combat kit."""
import unittest
from characters import load_character, playable_ids
from characters.roster import SKINS, SKIN_BASE
from characters.luffy_base_rework import pose_at
from match import Match
from inputs import NEUTRAL

class Stage:
    width=1280

class LuffySkinTests(unittest.TestCase):
    def test_kit(self):
        base=load_character('luffy')
        self.assertEqual(len(SKINS['luffy']),4)
        for cid in SKINS['luffy'][1:]:
            self.assertIn(cid,playable_ids()); self.assertEqual(SKIN_BASE[cid],'luffy')
            d=load_character(cid)
            self.assertEqual(d.id,cid); self.assertNotEqual(d.name,base.name)
            self.assertEqual(d.moves,base.moves); self.assertEqual(d.poses,base.poses)
            self.assertEqual(d.max_health,base.max_health)
            self.assertTrue(d.rig['luffy_base_rework'])
            self.assertEqual(d.rig['luffy_costume'],cid.removeprefix('luffy_'))
            for slot,m in d.moves.items():
                for f in (0,m.startup,m.startup+m.active//2,m.total-1):
                    self.assertEqual(pose_at(d,m,f),pose_at(base,base.moves[slot],f))
    def test_supers(self):
        for cid in SKINS['luffy'][1:]:
            for slot,count in [('sp_ult',23),('sk_ult',61)]:
                for direction in (1,-1):
                    m=Match(load_character(cid),load_character('base_goku'),Stage());m._begin_fight();a,b=m.main_fighters
                    a.x=500;b.x=500+55*direction;a.facing=direction;b.facing=-direction;a.energy=100
                    move=a.data.moves[slot];a._start_move(move,m,False,b)
                    for _ in range(move.total+30):m.step(NEUTRAL,NEUTRAL)
                    self.assertEqual(a.stats['hits'],count,(cid,slot,direction)); self.assertEqual(a.data.id,cid)

if __name__=='__main__':unittest.main()

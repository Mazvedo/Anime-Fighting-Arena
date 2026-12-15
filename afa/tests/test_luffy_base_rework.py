import unittest
from characters import load_character
from characters.luffy_base_rework import SPECS, pose_at
from match import Match
from inputs import NEUTRAL
from player import Fighter, S_ATTACK

class Stage:width=1280
class LuffyBaseRework(unittest.TestCase):
    def test_kit(self):
        d=load_character('luffy')
        self.assertEqual(set(d.moves),set(SPECS))
        for slot,m in d.moves.items():
            for f in range(m.total):
                p=pose_at(d,m,f)
                self.assertFalse(p.get('luffy_gear5'))
            for direction in (1,-1):
                a=Fighter(d,0);a.x=500;a.facing=direction;a.state=S_ATTACK;a.move=m;a.move_f=m.startup
                self.assertLessEqual(a.active_hitbox().w,245)
    def test_specials_both_directions(self):
        for slot in ('sp','sk','f_sp','f_sk','cr_sp','cr_sk','ult','f_ult','sp_ult','sk_ult'):
            hits=[]
            for direction in (1,-1):
                m=Match(load_character('luffy'),load_character('base_goku'),Stage());m._begin_fight();a,b=m.main_fighters
                a.x=500;b.x=500+55*direction;a.facing=direction;b.facing=-direction;a.energy=100
                move=a.data.moves[slot];a._start_move(move,m,False,b)
                for _ in range(move.total+100):m.step(NEUTRAL,NEUTRAL)
                self.assertEqual(a.data.id,'luffy');self.assertGreater(a.stats['hits'],0);hits.append(a.stats['hits'])
            self.assertEqual(hits[0],hits[1],slot)
            if slot in ('sp_ult','sk_ult'):
                self.assertEqual(hits,[23,23] if slot=='sp_ult' else [61,61])

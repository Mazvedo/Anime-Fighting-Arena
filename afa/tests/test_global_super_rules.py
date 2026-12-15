import unittest
from dataclasses import replace
from characters import load_character
from characters.roster import ROSTER
from match import Match
from team_match import TeamMatch
from inputs import NEUTRAL, Controls
from player import S_ATTACK, S_GROUND, S_HIT, S_AIRHIT, ultimate_active
from combat import _apply, can_block, _try_throw
from settings import GUARD_RECOVERY_TICKS
class Stage: width=1280

def match():
    m=Match(load_character('goku'),load_character('vegeta'),Stage()); m._begin_fight()
    a,b=m.main_fighters; a.x=400;b.x=900;return m,a,b

class GlobalRules(unittest.TestCase):
    def test_all_roster_l_slots(self):
        m,a,b=match(); count=0
        for entry in ROSTER:
            d=load_character(entry.id)
            for slot,mv in d.moves.items():
                if 'ult' not in slot.split('_'):continue
                b.data=d;b.health=d.max_health;b.state=S_ATTACK;b.move=mv
                self.assertTrue(ultimate_active(b),(entry.id,slot,mv.slot))
                self.assertFalse(b._try_cancel(m))
                b.enter_hit(20,False);b.launch(200,200)
                self.assertIs(b.move,mv);self.assertEqual(b.state,S_ATTACK)
                count+=1
        print('Slots L verificados:',count)
        self.assertGreater(count,1000)
    def test_hit_damage_no_interrupt_and_ko(self):
        m,a,b=match(); info=a.data.moves['lp']; b.data=load_character('hinata_shoyo'); b.energy=100
        for slot in ('ult','f_ult','cr_ult','air_ult','air_d_ult','sp_ult','sk_ult','hv_ult','air_sp_ult'):
            b.reset_round(900,-1);b.health=b.data.max_health;b.state=S_ATTACK;b.move=b.data.moves[slot];b.move_f=2;b.move_t=3
            hp=b.health;_apply(m,a,b,info,(b.x,275),1,(200,200),True,True)
            self.assertLess(b.health,hp);self.assertEqual(b.state,S_ATTACK);self.assertEqual(b.move_f,2);self.assertEqual(b.move_t,3)
        b.health=1;_apply(m,a,b,info,(b.x,275),1,None,False,True)
        self.assertLessEqual(b.health,0);self.assertEqual(b.state,S_AIRHIT);self.assertIsNone(b.move)
    def test_regular_hit_and_guard_lock(self):
        m,a,b=match();info=a.data.moves['lp'];b.state=S_ATTACK;b.move=b.data.moves['sp']
        _apply(m,a,b,info,(b.x,275),1,None,False,True);self.assertEqual(b.state,S_HIT);self.assertIsNone(b.move)
        b.holding_back=True;self.assertFalse(can_block(b,info)[0]);b.hitstop=0
        while b.state==S_HIT:b.update(Controls(guard=True),a,m)
        for _ in range(GUARD_RECOVERY_TICKS):
            self.assertFalse(can_block(b,info)[0]);b.update(Controls(guard=True),a,m)
        b.update(Controls(guard=True),a,m);self.assertTrue(can_block(b,info)[0])
    def test_landing(self):
        m,a,b=match();b.state=S_ATTACK;b.move=b.data.moves['air_ult'];b._on_land(m);self.assertEqual(b.state,S_ATTACK);self.assertIsNotNone(b.move)
    def test_throw_does_not_interrupt(self):
        m,a,b=match();a.x=b.x-20;a.move=a.data.moves['throw'];a.state=S_ATTACK;b.state=S_ATTACK;b.move=b.data.moves['ult'];_try_throw(m,a,b);self.assertEqual(b.state,S_ATTACK);self.assertIsNotNone(b.move)
    def test_team_ki(self):
        m=TeamMatch((('goku','hinata_shoyo'),('vegeta','naruto_baryon')),Stage(),'teams_cpu_vs_cpu',99,2);m._begin_fight()
        for f in m.fighters:f.energy=0
        for _ in range(90):m.step(*([Controls(charge=True)]*4))
        for f in m.fighters:self.assertEqual(f.energy,25)
        for f in m.fighters:f.energy=0
        for _ in range(180):m.step(*([NEUTRAL]*4))
        for f in m.fighters:self.assertEqual(f.energy,25)
if __name__=='__main__':unittest.main()

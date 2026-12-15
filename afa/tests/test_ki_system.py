import unittest
from collections import Counter
from characters import load_character, playable_ids
from inputs import Controls, NEUTRAL, ChargeChord
from match import Match
from ki import color, move_cost, combat_gain, TAIJUTSU_ONLY, NARUTO_CHAKRA
from settings import MAX_ENERGY
from player import S_GROUND, S_ATTACK, S_HIT

class Stage: width=1280

def match(id='rengoku'):
    m=Match(load_character(id),load_character('tanjiro'),Stage(),'versus',99,2)
    m._begin_fight(); a,b=m.fighters; a.x=400; b.x=900; a.facing=1; b.facing=-1
    return m,a,b

class Ki(unittest.TestCase):
    def test_costs_roster(self):
        ids=playable_ids();self.assertIn("kisame",ids)
        for id in ids:
            d=load_character(id)
            for slot,mv in d.moves.items():
                self.assertEqual(mv.cost, move_cost(slot,mv.legacy_cost,id),(id,slot))
            for slot,cost in [('sp',25),('sk',25),('ult',50),('sp_ult',75),('sk_ult',75)]:
                self.assertEqual(d.moves[slot].cost,0 if id in TAIJUTSU_ONLY and slot in ("sp","sk") else cost,(id,slot))
        naruto = [load_character(i) for i in ids if load_character(i).anime.casefold().startswith("naruto")]
        self.assertTrue(naruto)
        self.assertTrue(all(color(d) == NARUTO_CHAKRA for d in naruto))
        self.assertEqual(color(load_character("tokito")), (153,231,222))
    def test_charge_fill_cap_release(self):
        m,a,b=match(); a.energy=0
        for _ in range(90):m.step(Controls(charge=True),NEUTRAL)
        self.assertEqual(a.energy,25);self.assertTrue(a.ki_charging);self.assertEqual(a.state,S_GROUND)
        for _ in range(270):m.step(Controls(charge=True),NEUTRAL)
        self.assertEqual(a.energy,MAX_ENERGY)
        m.step(NEUTRAL,NEUTRAL); self.assertFalse(a.ki_charging)
    def test_slow_passive_charge(self):
        m,a,b=match();a.energy=0
        for _ in range(120):m.step(NEUTRAL,NEUTRAL)
        self.assertAlmostEqual(a.energy,25*2/3)
    def test_hit_and_guard_interrupt(self):
        m,a,b=match();a.energy=0
        m.step(Controls(charge=True),NEUTRAL);self.assertTrue(a.ki_charging)
        a.enter_hit(8,False);self.assertFalse(a.ki_charging);before=a.energy
        m.step(Controls(charge=True),NEUTRAL);self.assertEqual(a.energy,before)
        for _ in range(12):m.step(NEUTRAL,NEUTRAL)
        m.step(Controls(charge=True,guard=True),NEUTRAL);self.assertFalse(a.ki_charging)
    def test_actual_commands_and_rejection(self):
        for keys,cost in [(('sp',),25),(('sk',),25),(('ult',),50),(('sp','ult'),75),(('sk','ult'),75),(('hv','ult'),75)]:
            for energy,success in [(cost-1,False),(cost,True),(100,True)]:
                m,a,b=match();a.energy=energy;m.step(Controls(pressed=keys),NEUTRAL)
                self.assertEqual(a.state==S_ATTACK,success,(keys,energy))
                self.assertAlmostEqual(a.energy,energy-cost if success else energy+25/3/60,(keys,energy))
    def test_charge_priority(self):
        m,a,b=match();a.energy=0
        m.step(Controls(charge=True,held=('lp','hv'),pressed=('lp','hv')),NEUTRAL)
        self.assertTrue(a.ki_charging);self.assertEqual(a.state,S_GROUND);self.assertFalse(a.buffer)
    def test_chord_staggered_and_release(self):
        ch=ChargeChord('X','Y');h,p,c=ch.consume({'X'},{'X'});self.assertEqual(p,set());self.assertFalse(c)
        h,p,c=ch.consume({'X','Y'},{'Y'});self.assertTrue(c);self.assertEqual(p,set());self.assertEqual(h,set())
        h,p,c=ch.consume({'Y'},set());self.assertFalse(c);self.assertFalse(p);self.assertFalse(h)
        ch.consume(set(),set());h,p,c=ch.consume({'Y'},{'Y'});self.assertFalse(p)
        h,p,c=ch.consume(set(),set());self.assertEqual(p,{'Y'})
    def test_single_attack_retained(self):
        ch=ChargeChord('lp','hv');ch.consume({'lp'},{'lp'});ch.consume({'lp'},set());h,p,c=ch.consume({'lp'},set());self.assertEqual(p,{'lp'});self.assertFalse(c)
    def test_charge_during_jump_disallowed(self):
        m,a,b=match();a.energy=0;m.step(Controls(up=True),NEUTRAL)
        m.step(Controls(charge=True),NEUTRAL);self.assertFalse(a.ki_charging);self.assertAlmostEqual(a.energy,2*25/3/60)

    def test_multihit_gain_shared_cap(self):
        for id in ('rengoku','saitama','tokito','uzui'):
            m,a,b=match(id); a.energy=b.energy=0
            for tick in range(60):
                for _ in range(100):
                    combat_gain(a,tick,500)
                    combat_gain(b,tick,500,receiving=True)
            self.assertAlmostEqual(a.energy,12.0)
            self.assertAlmostEqual(b.energy,4.0)
    def test_damage_and_guard_gain(self):
        m,a,b=match(); a.energy=b.energy=0
        self.assertAlmostEqual(combat_gain(a,0,20),1.0)
        self.assertEqual(combat_gain(a,1,500),0)
        self.assertAlmostEqual(combat_gain(a,15,500,blocked=True),.75)
        self.assertAlmostEqual(combat_gain(b,15,500,receiving=True),1.0)
        self.assertEqual(combat_gain(b,30,0),0)
        a.energy=99.99; combat_gain(a,30,500);self.assertEqual(a.energy,100)
    def test_passive_full_bar(self):
        m,a,b=match();a.energy=0
        for _ in range(180):m.step(NEUTRAL,NEUTRAL)
        self.assertAlmostEqual(a.energy,25)

if __name__=='__main__':unittest.main()

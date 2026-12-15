"""Meter plans must lead to real three-bar attacks, not just button attempts."""
import unittest
from collections import Counter
from ai import BattleAI
from characters import load_character, playable_ids
from inputs import NEUTRAL
from match import Match
from settings import KI_PER_BAR

class Stage:
    width = 1280


def setup(first='tokito', second='uzui', distance=55):
    match = Match(load_character(first), load_character(second), Stage(), mode='cpu_vs_cpu', round_time=99, rounds_to_win=1)
    match._begin_fight()
    a, b = match.fighters
    a.x = 600; b.x = a.x + distance
    a.facing = 1; b.facing = -1
    return match, a, b


class MeterStrategy(unittest.TestCase):
    def test_reserve_and_finisher_exception(self):
        m,a,b = setup(); ai = BattleAI('dificil', 1); ai._sync_round(m)
        a.energy = 50
        self.assertTrue(ai._reserving())
        for slot in ('sp','sk','ult'):
            self.assertFalse(ai._can_spend(a,b,a.data.moves[slot],55))
        self.assertTrue(ai._can_spend(a,b,a.data.moves['lp'],55))
        b.health = 1
        self.assertTrue(ai._can_spend(a,b,a.data.moves['sp'],0))
        b.health = b.data.max_health
        ai.spend_until = ai.t + 100
        self.assertTrue(ai._can_spend(a,b,a.data.moves['sp'],55))
        self.assertTrue(ai._can_spend(a,b,a.data.moves['ult'],55))

    def test_charges_toward_three_bars(self):
        m,a,b = setup(distance=280); a.energy = KI_PER_BAR * 2
        ai = BattleAI('dificil',1)
        for _ in range(90):
            c = ai.controls(a,b,m)
            self.assertTrue(c.charge)
            m.step(c,NEUTRAL)
        self.assertAlmostEqual(a.energy,75)

    def test_three_bar_move_is_reachable_independently_of_plain_ult(self):
        m,a,b = setup(); a.energy=75
        ai = BattleAI('dificil',1); ai._sync_round(m)
        old_range = ai._effective_range
        ai._effective_range = lambda fighter,mv: 0 if mv.cost == 50 else old_range(fighter,mv)
        for _ in range(10):
            c = ai.controls(a,b,m)
            if c.pressed and len(c.pressed)==2 and 'ult' in c.pressed:
                m.step(c,NEUTRAL)
                break
        self.assertEqual(a.move.cost,75)
        ai.controls(a,b,m)
        self.assertFalse(ai._reserving())

    def test_all_roster_can_select_combined(self):
        for cid in playable_ids():
            m,a,b = setup(first=cid,distance=35); a.energy=100
            ai = BattleAI('dificil',1); ai._sync_round(m)
            for _ in range(10):
                c=ai._combined_control(a,b,35,ai._diff_params())
                if c is not None:
                    m.step(c,NEUTRAL)
                    break
            self.assertIsNotNone(a.move,cid)
            self.assertGreaterEqual(a.move.cost,75,cid)

    def test_cpu_match_uses_cheap_and_combined_moves(self):
        m,a,b=setup('goku','vegeta',180)
        ais=[BattleAI('normal',1),BattleAI('dificil',2)]
        counts=Counter(); last=[(None,-1),(None,-1)]
        for _ in range(4800):
            if m.phase!='fight':break
            m.step(*[ai.controls(m.fighters[i],m.fighters[1-i],m) for i,ai in enumerate(ais)])
            for i,f in enumerate(m.fighters):
                mv=f.move if f.state=='attack' else None
                if mv is not None and (mv is not last[i][0] or f.move_f<last[i][1]):
                    counts[mv.cost]+=1
                last[i]=(mv,f.move_f)
        self.assertGreater(counts[75],0)
        self.assertGreater(counts[25]+counts[50],0)
        self.assertGreater(counts[0],0)

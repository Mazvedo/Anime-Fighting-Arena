import unittest
from ai import BattleAI
from characters import load_character, playable_ids
from match import Match
from inputs import Controls, NEUTRAL
from attacks import Projectile, ProjectileData

class Stage: width=1280

def setup(cid='tokito', distance=65, reverse=False):
    m=Match(load_character(cid),load_character('uzui'),Stage(),mode='cpu_vs_cpu',round_time=99)
    m._begin_fight(); a,b=m.fighters
    a.x=640 if reverse else 400; b.x=a.x+(-distance if reverse else distance)
    a.facing=-1 if reverse else 1; b.facing=-a.facing
    a.energy=100; b.energy=0
    return m,a,b

class ChargePressure(unittest.TestCase):
    def test_interrupts_charge_in_real_simulation(self):
        for reverse in (False,True):
            for diff in ('facil','normal','dificil'):
                m,a,b=setup(distance=65,reverse=reverse); ai=BattleAI(diff,seed=1)
                hp=b.health
                for _ in range(100):
                    c=ai.controls(a,b,m); m.step(c,Controls(charge=True))
                    if b.health<hp: break
                self.assertLess(b.health,hp,(diff,reverse))
                self.assertLess(b.energy,25,(diff,reverse))
    def test_charge_overrides_retreat_guard_and_own_charge(self):
        m,a,b=setup(distance=250); ai=BattleAI('dificil',seed=1)
        a.energy=0; b.ki_charging=True
        ai.last_round_no=m.round_no; ai.charge_hold_ticks=100; ai.charge_goal=50
        ai.retreat_ticks=30; ai.guard_until=100
        for _ in range(4): c=ai.controls(a,b,m)
        self.assertFalse(c.charge or c.guard); self.assertTrue(c.right or c.pressed)
        self.assertEqual(ai.charge_hold_ticks,0); self.assertEqual(ai.retreat_ticks,0)
    def test_projectile_still_has_priority(self):
        m,a,b=setup(distance=280); ai=BattleAI('dificil',seed=1); b.ki_charging=True
        m.projectiles.append(Projectile(b,ProjectileData('test',20,600,(30,30),(0,0)),a.x+160,275,-1))
        for _ in range(8): c=ai.controls(a,b,m)
        self.assertTrue(c.guard); self.assertFalse(c.pressed or c.charge)
    def test_all_roster_punish_lookup(self):
        for cid in playable_ids():
            m,a,b=setup(cid); b.ki_charging=True; ai=BattleAI('dificil',seed=1)
            for _ in range(4): c=ai.controls(a,b,m)
            self.assertTrue(c.pressed or c.right,cid)
            self.assertFalse(c.charge or c.guard,cid)
    def test_far_pressure(self):
        m,a,b=setup(distance=280); ai=BattleAI('dificil',seed=1); a.energy=0
        b.ki_charging=True
        for _ in range(4): c=ai.controls(a,b,m)
        self.assertTrue(c.pressed or c.right); self.assertFalse(c.charge)

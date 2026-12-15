import unittest
from types import SimpleNamespace as NS
from ai import BattleAI
from match import Match
from characters import load_character
from inputs import NEUTRAL
from attacks import Projectile, ProjectileData

class Stage: width=1280

def setup():
    m=Match(load_character('tokito'),load_character('uzui'),Stage(),mode='cpu_vs_cpu',round_time=99)
    m._begin_fight(); a,b=m.fighters; a.x=440; b.x=720; a.facing=1;b.facing=-1
    return m,a,b

class RealisticCPU(unittest.TestCase):
    def test_safe_charge_and_stop_on_approach(self):
        m,a,b=setup();a.energy=0; ai=BattleAI('dificil',seed=1)
        for _ in range(90):
            c=ai.controls(a,b,m); self.assertTrue(c.charge);m.step(c,NEUTRAL)
        self.assertAlmostEqual(a.energy,25)
        b.x=a.x+90
        self.assertFalse(ai.controls(a,b,m).charge)
    def test_guard_low_and_overhead(self):
        for level in ('low','overhead'):
            m,a,b=setup();b.x=a.x+70
            ai=BattleAI('dificil',seed=1)
            b.state='attack';b.move=NS(startup=12,active=24,level=level,hitbox=(0,0,100,60),projectile=None,teleport=None,move_vx=0,move_window=None)
            b.move_f=0; b.move_t=0;b.crouching=True
            for tick in range(10):
                b.move_f=tick;b.move_t=tick
                c=ai.controls(a,b,m)
                if tick>=3:
                    self.assertTrue(c.guard);self.assertEqual(c.down,level=='low');self.assertFalse(c.pressed)
    def test_projectile_interrupts_charging(self):
        m,a,b=setup();a.energy=0;ai=BattleAI('dificil',seed=1)
        self.assertTrue(ai.controls(a,b,m).charge)
        p=Projectile(b,ProjectileData('test',20,600,(30,30),(0,0)),a.x+160,275,-1);m.projectiles.append(p)
        for tick in range(8):
            c=ai.controls(a,b,m);self.assertFalse(c.charge)
            if tick>=3:self.assertTrue(c.guard)
    def test_cpu_matches_engage_and_charge(self):
        for ids in [('gon','killua'),('tokito','uzui'),('goku','vegeta')]:
            m=Match(*map(load_character,ids),Stage(),mode='cpu_vs_cpu',round_time=99);m._begin_fight()
            initial=sum(f.health for f in m.fighters);ai=[BattleAI('normal',1),BattleAI('dificil',2)]
            charge=guard=attack=0
            for _ in range(1800):
                if m.phase!='fight':break
                cs=[a.controls(m.fighters[j],m.fighters[1-j],m) for j,a in enumerate(ai)]
                charge+=sum(c.charge for c in cs);guard+=sum(c.guard for c in cs);attack+=sum(bool(c.pressed) for c in cs)
                m.step(*cs)
            self.assertGreater(charge,0,ids);self.assertGreater(guard,0,ids);self.assertGreater(attack,0,ids);self.assertLess(sum(f.health for f in m.fighters),initial,ids)
if __name__=='__main__':unittest.main()

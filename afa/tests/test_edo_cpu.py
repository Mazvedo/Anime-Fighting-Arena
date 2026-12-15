"""Edo Tensei uses actual AI fighters, not the old damaging animation."""
import unittest
from match import Match
from team_match import TeamMatch
from characters import load_character
from inputs import NEUTRAL
from settings import MAX_ENERGY, GROUND_Y, KI_PER_BAR
from player import S_GROUND
from combat import _apply
class Stage: width=1280

def allies(m,a): return [f for f in m.fighters if getattr(f,'edo_owner',None) is a and f.health>0]

def cast(m,a,b,slot='sp_ult'):
    a.energy=MAX_ENERGY;a.state=S_GROUND;a.lag=a.hitstop=0;a.move=None
    a._start_move(a.data.moves[slot],m,False,b)
    for _ in range(115):m.step(NEUTRAL,NEUTRAL)

class EdoCPU(unittest.TestCase):
    def make(self,side=0,mode='versus'):
        ids=['orochimaru','goku'][::1 if side==0 else -1]
        m=Match(*(load_character(c) for c in ids),Stage(),mode=mode);m._begin_fight()
        return m,m.fighters[side],m.fighters[1-side]
    def test_real_invocation_and_cpu_damage(self):
        for side in (0,1):
            m,a,b=self.make(side);cast(m,a,b)
            hs=allies(m,a);self.assertEqual([f.data.id for f in hs],['hashirama','tobirama'])
            self.assertEqual(a.stats['hits'],0);self.assertEqual(len(m.fighters),4)
            for f in hs:
                self.assertEqual(f.health,1);self.assertTrue(m.allied(a,f));self.assertFalse(m.allied(b,f));self.assertIs(m.opponent(f),b)
                self.assertEqual(set(f.data.moves),set(load_character(f.data.id).moves))
            for _ in range(400):m.step(NEUTRAL,NEUTRAL)
            self.assertGreater(sum(f.stats['hits'] for f in hs),0);self.assertLess(b.health,b.data.max_health);self.assertEqual(a.health,a.data.max_health)
    def test_one_hit_and_resummon(self):
        m,a,b=self.make();m._spawn_edo(a);h,t=allies(m,a)
        # An actual unblocked melee hit on the helper, through the ordinary collision resolver.
        b.x=600;b.facing=1;h.x=630;a.x=400;t.x=420
        b._start_move(b.data.moves['lp'],m,False,h)
        import combat
        b.move_f=b.move.startup; b.hitstop=0; h.holding_back=False; h.state=S_GROUND
        combat.resolve(m);m._cleanup_edo()
        self.assertEqual(h.health,0);self.assertTrue(h.edo_gone);self.assertEqual(t.health,1);self.assertEqual(m.phase,'fight');self.assertNotIn(h,m.opponents(b))
        m._spawn_edo(a);self.assertEqual(len(allies(m,a)),2);self.assertIn(t,allies(m,a));m._spawn_edo(a);self.assertEqual(len(allies(m,a)),2)
        m.start_round();self.assertEqual(len(m.fighters),2)
    def test_projectile_and_block(self):
        m,a,b=self.make();m._spawn_edo(a);h,t=allies(m,a)
        b.x=600;b.facing=1;h.x=630;h.facing=-1;h.state=S_GROUND;h.holding_back=True;h.lag=0
        _apply(m,b,h,b.data.moves['lp'],(h.x,GROUND_Y-40),1,None,False,True)
        self.assertEqual(h.health,1)
        h.holding_back=False;h.state=S_GROUND;h.hitstop=0;h.x=650;t.x=350;a.x=300
        from attacks import Projectile
        p=next(move.projectile for move in b.data.moves.values() if move.projectile and move.projectile.damage>0)
        p=Projectile(b,p,h.x,GROUND_Y-40,1);m.projectiles.append(p)
        import combat
        combat.resolve(m);m._cleanup_edo();self.assertEqual(h.health,0);self.assertTrue(h.edo_gone)
    def test_training_never_refills_helpers(self):
        m,a,b=self.make(mode='training');m._spawn_edo(a);h,t=allies(m,a);h.health=0
        m.training_cfg['hp']='infinite';m.step(NEUTRAL,NEUTRAL);self.assertEqual(h.health,0)
        m.reset_training();self.assertEqual(len(m.fighters),2)
    def test_team_and_owner_ko(self):
        m=TeamMatch((('orochimaru','naruto'),('goku','vegeta')),Stage(),'teams_cpu',99,2);m._begin_fight();a,b=m.fighters[:2];m._spawn_edo(a)
        self.assertEqual(len(m.fighters),6);self.assertEqual(len(m.members_of(0)),2)
        for f in allies(m,a):self.assertEqual(m.team_of(f),0);self.assertFalse(m.allied(f,b))
        for _ in range(100):m.step(NEUTRAL,NEUTRAL)
        a.health=0;m.step(NEUTRAL,NEUTRAL);self.assertEqual(allies(m,a),[]);self.assertEqual(m.phase,'fight')
        m.start_round();self.assertEqual(len(m.fighters),4)
    def test_air_aliases_and_mirror(self):
        for slot in ('air_sp_ult','air_il_ult','il_ult'):
            m,a,b=self.make();a.alt=55 if slot.startswith('air') else 0
            cast(m,a,b,slot);self.assertEqual(len(allies(m,a)),2)
        m=Match(load_character('orochimaru'),load_character('orochimaru'),Stage());m._begin_fight();a,b=m.fighters
        m._spawn_edo(a);m._spawn_edo(b)
        self.assertEqual(len(m.fighters),6)
        self.assertEqual(len(m.opponents(a)),3)
        self.assertEqual(len(m.opponents(b)),3)
        for _ in range(150):m.step(NEUTRAL,NEUTRAL)
        self.assertEqual(len(m.main_fighters),2)
    def test_single_ko(self):
        m,a,b=self.make();m._spawn_edo(a);a.health=0;m.step(NEUTRAL,NEUTRAL);self.assertEqual(m.phase,'ko');self.assertEqual(allies(m,a),[]);self.assertEqual(m.round_result,('ko',1))
if __name__=='__main__':unittest.main()

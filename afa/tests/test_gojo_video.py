"""Gojo reference-inspired moves: regression tests for both sides and aerial slots."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character,playable_ids
from characters.gojo import SPECS,ALIASES,animation,spec
from match import Match
from inputs import NEUTRAL
class Stage:width=1280

def test_gojo():
    for slot in (*SPECS,*ALIASES):
        cfg=spec(slot)
        for d in (-1,1):
            c=load_character('gojo');m=Match(c,load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
            a.x=600;b.x=600+40*d;a.energy=100;b.health=100000;a.facing=d;b.facing=-d
            if slot.startswith('air_') or slot=='d_air_hv':a.alt=b.alt=100
            a._start_move(c.moves[slot],m,False,b)
            for _ in range(1000):
                m.events.clear();m.step(NEUTRAL,NEUTRAL)
                if a.move is None and not m.projectiles:break
            expected=14 if cfg[1]=='domain' else cfg[2]
            assert a.stats['hits']==expected,(slot,d,a.stats['hits'],expected)
        for i in range(121):animation(slot,i/120,c.moves[slot])
    print('70 combat simulations; 4235 sampled poses')

if __name__=='__main__':test_gojo()

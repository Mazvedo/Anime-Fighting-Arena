"""Reference-inspired combat regression for Neji, without pygame."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character
from characters.neji import SPECS, ALIASES, animation, spec
from match import Match
from inputs import NEUTRAL
class Stage:width=1280

def test_neji():
    for slot in (*SPECS,*ALIASES):
        cfg=spec(slot)
        for direction in (-1,1):
            m=Match(load_character('neji'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
            a.x=600;b.x=600+40*direction;a.facing=direction;b.facing=-direction;a.energy=100;b.health=100000
            if slot.startswith('air_'):a.alt=b.alt=100
            a._start_move(a.data.moves[slot],m,False,b)
            for _ in range(800):
                m.events.clear();m.step(NEUTRAL,NEUTRAL)
                if a.move is None and not m.projectiles:break
            assert a.stats['hits']==cfg[2],(slot,direction,a.stats['hits'],cfg[2])
        for i in range(193):animation(slot,i/192)
    for i in range(193):animation('cr_sk',i/192)
    print('Neji: 70 attack simulations; 36 animations sampled.')
if __name__=='__main__':test_neji()

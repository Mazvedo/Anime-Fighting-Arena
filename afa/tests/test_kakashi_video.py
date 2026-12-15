"""Kakashi reference-inspired sequences: simulation without pygame."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character,playable_ids
from match import Match
from inputs import NEUTRAL
class Stage: width=1280
COUNTS={'hv':7,'sk':12,'f_sk':12,'f_hv':6,'ult':8,'f_sp':12,'f_ult':16,'cr_sp':8,'cr_ult':5,'sk_ult':8,'sp_ult':2,'air_hv':3,'air_sk':5,'air_ult':12,'air_sk_ult':8,'air_sp_ult':2}
def test_kakashi():
    assert 'kakashi' in playable_ids()
    for slot,count in COUNTS.items():
        for d in (-1,1):
            m=Match(load_character('kakashi'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
            a.x=600;b.x=600+40*d;a.facing=d;b.facing=-d;a.energy=100;b.health=100000
            if slot.startswith('air_'): a.alt=b.alt=100
            a._start_move(a.data.moves[slot],m,False,b)
            for _ in range(1300):
                m.events.clear();m.step(NEUTRAL,NEUTRAL)
                if a.move is None and not m.projectiles:break
            assert a.stats['hits']==count,(slot,d,a.stats['hits'],count)
if __name__=='__main__':test_kakashi();print('Kakashi: 32 sequencias OK')

"""Reference-inspired Hashirama: real simulation, independent of graphics backend."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character,playable_ids
from match import Match
from inputs import NEUTRAL
class Stage: width=1280
COUNTS={'hv':6,'f_hv':8,'sp':5,'sk':4,'ult':5,'f_sp':6,'f_sk':7,'f_ult':18,'cr_sp':5,'cr_ult':4,'air_sp':4,'air_sk':7,'air_ult':9,'sk_ult':22,'sp_ult':85,'air_sk_ult':22,'air_sp_ult':85,'hv_ult':22,'air_hv_ult':22}
def test_hashirama():
    assert 'hashirama' in playable_ids()
    for slot,count in COUNTS.items():
        for d in (-1,1):
            m=Match(load_character('hashirama'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
            a.x=600;b.x=600+40*d;a.facing=d;b.facing=-d;a.energy=100;b.health=100000
            if slot.startswith('air_'): a.alt=b.alt=100
            a._start_move(a.data.moves[slot],m,False,b)
            for _ in range(1500):
                m.events.clear();m.step(NEUTRAL,NEUTRAL)
                if a.move is None and not m.projectiles:break
            assert a.stats['hits']==count,(slot,d,a.stats['hits'],count)
if __name__=='__main__':test_hashirama();print('Hashirama: 38 sequencias OK')

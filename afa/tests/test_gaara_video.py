"""Gaara: special sequences from the reference; simulate both facing directions."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character
from match import Match
from inputs import NEUTRAL
class Stage: width=1280
COUNTS={'hv':12,'f_hv':9,'sp':5,'sk':3,'ult':14,'f_sp':4,'f_sk':5,'f_ult':25,'cr_sp':5,'cr_ult':2,'air_sp':4,'air_sk':4,'air_ult':11,'sk_ult':25,'sp_ult':45,'air_sk_ult':25,'air_sp_ult':45,'hv_ult':4,'air_hv_ult':25}
def test_gaara():
    for slot,count in COUNTS.items():
        for d in (-1,1):
            m=Match(load_character('gaara'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
            a.x=600;b.x=600+40*d;a.facing=d;b.facing=-d;a.energy=100;b.health=100000
            if slot.startswith('air_'): a.alt=b.alt=100
            a._start_move(a.data.moves[slot],m,False,b)
            for _ in range(1500):
                m.events.clear();m.step(NEUTRAL,NEUTRAL)
                if a.move is None and not m.projectiles:break
            assert a.stats['hits']==count,(slot,d,a.stats['hits'],count)
if __name__=='__main__':test_gaara();print('Gaara: 38 sequencias OK')

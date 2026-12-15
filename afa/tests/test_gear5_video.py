"""Gear 5 combat and impact events, both directions."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character
from match import Match
from inputs import NEUTRAL
class Stage:width=1280
COUNTS={'hv':3,'sp':2,'sk':2,'ult':3,'f_hv':4,'f_sp':2,'f_sk':2,'f_ult':14,'cr_sp':2,'cr_ult':5,'air_hv':4,'air_d_hv':2,'air_sp':2,'air_sk':2,'air_ult':3,'throw':2,'sk_ult':8,'sp_ult':6,'air_sk_ult':8,'air_sp_ult':6}
def test_reference():
    for direction in (1,-1):
        for slot,count in COUNTS.items():
            m=Match(load_character('luffy_gear5'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
            a.x=600;b.x=600+direction*40;a.facing=direction;b.facing=-direction;a.energy=100;b.health=100000
            if slot.startswith('air_'):a.alt=b.alt=100
            a._start_move(a.data.moves[slot],m,False,b);n=0
            for _ in range(1800):
                m.events.clear();m.step(NEUTRAL,NEUTRAL);n+=sum(e['type']=='baki_hit' for e in m.events)
                if a.move is None and not m.projectiles:break
            assert a.stats['hits']==n==count,(slot,direction,a.stats['hits'],n,count)
if __name__=='__main__':test_reference();print('Gear 5: 40 sequencias e impactos OK')

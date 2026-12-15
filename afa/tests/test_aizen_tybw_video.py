"""Aizen TYBW video adaptation: hit counts, both facings, and actual impact events."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character
from match import Match
from inputs import NEUTRAL
class Stage:width=1280
COUNTS={'hv':4,'sp':6,'sk':3,'ult':15,'f_hv':6,'f_sp':10,'f_sk':4,'f_ult':23,'cr_sp':3,'cr_ult':12,'air_sp':6,'air_ult':15,'throw':2,'sk_ult':16,'sp_ult':37,'air_sp_ult':37,'air_sk_ult':16}
def test_reference():
    for direction in (1,-1):
        for slot,count in COUNTS.items():
            m=Match(load_character('aizen_tybw'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
            a.x=600;b.x=600+direction*40;a.facing=direction;b.facing=-direction;a.energy=100;b.health=100000
            if slot.startswith('air_'):a.alt=b.alt=100
            a._start_move(a.data.moves[slot],m,False,b);n=0
            for _ in range(1800):
                m.events.clear();m.step(NEUTRAL,NEUTRAL);n+=sum(e['type']=='baki_hit' for e in m.events)
                if a.move is None and not m.projectiles:break
            assert a.stats['hits']==n==count,(slot,direction,a.stats['hits'],n,count)
if __name__=='__main__':test_reference();print('Aizen TYBW: 34 sequencias de combate e impactos OK')

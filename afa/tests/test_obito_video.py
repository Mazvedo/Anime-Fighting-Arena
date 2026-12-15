"""Regression tests for the reference-inspired Obito kit."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from unittest.mock import patch
from characters import load_character,playable_ids
from match import Match
from inputs import NEUTRAL
from combat import _mui_try_auto_dodge
class Stage: width=1280
COUNTS={'hv':9,'sk':3,'f_sk':5,'ult':10,'sp':1,'f_sp':5,'f_ult':50,'cr_ult':5,'air_ult':19,'sk_ult':15,'sp_ult':85,'air_sp_ult':85}
def test_obito():
    assert 'obito' in playable_ids()
    for d in (-1,1):
        for slot,count in COUNTS.items():
            m=Match(load_character('obito'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
            a.x=600;b.x=600+40*d;a.facing=d;b.facing=-d;a.energy=100;b.health=100000
            if slot.startswith('air_'):a.alt=b.alt=100
            a._start_move(a.data.moves[slot],m,False,b);n=0
            for _ in range(1600):
                m.events.clear();m.step(NEUTRAL,NEUTRAL);n+=sum(e['type']=='baki_hit' for e in m.events)
                if a.move is None and not m.projectiles:break
            assert a.stats['hits']==n==count,(slot,d,a.stats['hits'],n,count)
    m=Match(load_character('goku'),load_character('obito'),Stage());m._begin_fight();a,b=m.fighters;x=b.x
    with patch('combat.random.random',return_value=.299):assert _mui_try_auto_dodge(m,b,a,(x,200),1)
    assert b.x==x and b.invulnerable
    for _ in range(20):m.step(NEUTRAL,NEUTRAL)
    assert not b.invulnerable and b.mui_dodge_ready
    with patch('combat.random.random',return_value=.30):assert not _mui_try_auto_dodge(m,b,a,(x,200),1)
if __name__=='__main__':test_obito();print('Obito: 24 sequencias e passiva de 30% OK')

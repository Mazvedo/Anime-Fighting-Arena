"""Check Jotaro's multi-hit specials and isolated Time Stop."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character
from match import Match
from inputs import NEUTRAL
class Stage:width=1280
COUNTS={'sk':12,'f_sk':22,'f_ult':22,'cr_sk':9,'cr_ult':15,'air_sk':9,'air_ult':15,'sk_ult':48,'air_sk_ult':22,'sp':1,'f_sp':2,'ult':1}
def test_jotaro():
    for slot in (*COUNTS,'sp_ult','air_sp_ult'):
        for d in (-1,1):
            m=Match(load_character('jotaro'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
            a.x=600;b.x=600+d*40;a.facing=d;b.facing=-d;a.energy=100;b.health=100000
            if slot.startswith('air'):a.alt=b.alt=100
            a._start_move(a.data.moves[slot],m,False,b);fx=0;ts=0
            for _ in range(1500):
                m.events.clear();m.step(NEUTRAL,NEUTRAL)
                fx+=sum(e['type']=='jotaro_hit' for e in m.events);ts=max(ts,b.time_stop_timer)
                if a.move is None and not m.projectiles:break
            if slot in COUNTS:assert a.stats['hits']==fx==COUNTS[slot],(slot,d,a.stats,fx)
            else:assert ts>=299 and a.stats['hits']==0,(slot,d,ts,a.stats)
if __name__=='__main__':test_jotaro();print('Jotaro: 28 sequencias OK')

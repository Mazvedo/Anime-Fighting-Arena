"""Validate Baki's video-inspired combos without a display."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from match import Match
from inputs import NEUTRAL
from characters import load_character,playable_ids
from characters.baki import RUSHES
class Stage: width=1280

def fight(slot,d,far=False):
    m=Match(load_character('baki'),load_character('goku'),Stage());m._begin_fight()
    a,b=m.fighters;a.x=600;b.x=600+d*(400 if far else 40);a.facing=d;b.facing=-d;a.energy=100;b.health=100000
    if slot.startswith('air_'):a.alt=b.alt=100
    if slot=='cr_sk':a.energy=25
    a._start_move(a.data.moves[slot],m,False,b);events=0
    for _ in range(700):
        m.events.clear();m.step(NEUTRAL,NEUTRAL)
        events+=sum(e['type']=='baki_hit' for e in m.events)
        if a.move is None:break
    return a,events

def test_baki():
    assert 'baki' in playable_ids()
    data=load_character('baki')
    assert all(s in data.poses for s in data.moves)
    assert all(not m.projectile for m in data.moves.values())
    for d in (1,-1):
        for slot,count in RUSHES.items():
            a,n=fight(slot,d)
            assert a.stats['hits']==count==n,(d,slot,a.stats['hits'],n,count)
        a,n=fight('hv',d,True);assert a.stats['hits']==0==n
        a,n=fight('cr_sk',d);assert 6.25 <= a.energy <= 6.4 and n==0
        a,n=fight('f_sk',d);assert a.stats['hits']==n==1
    print('Baki: 26 sequências, acertos, carga, tricerátopo e golpes fora de alcance: OK.')
if __name__=='__main__':test_baki()

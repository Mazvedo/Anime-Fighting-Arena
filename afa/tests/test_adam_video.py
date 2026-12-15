"""Verifica contagem real de acertos, finalizador e eventos visuais, sem pygame."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from match import Match
from characters import load_character
from inputs import NEUTRAL
class Stage: width=1280

def simulate(slot,direction=1,miss=False):
    m=Match(load_character('adam'),load_character('goku'),Stage())
    while m.phase!='fight':m.step(NEUTRAL,NEUTRAL)
    a,b=m.fighters
    a.x,b.x=600,600+direction*(500 if miss else 40)
    a.facing,b.facing=direction,-direction
    a.energy=100;b.health=100000
    if slot.startswith('air_'):a.alt=b.alt=100;a.vy=b.vy=0
    a._start_move(a.data.moves[slot],m,False,b)
    events=[]
    for _ in range(400):
        m.events.clear();m.step(NEUTRAL,NEUTRAL)
        events.extend(e for e in m.events if e['type']=='adam_hit_impact')
        if a.move is None or a.state!='attack': break
    return a.stats['hits'],events

def test_video_combos():
    for direction in (1,-1):
        for slot,count in {'hv':15,'f_hv':7,'f_sp':17,'ult':11,'f_ult':30,'sk_ult':35,'cr_ult':3,'sk':1,'sp_ult':1,'air_hv':7,'air_sk_ult':17}.items():
            hits,events=simulate(slot,direction)
            assert hits==len(events)==count,(direction,slot,hits,len(events),count)
            assert events[-1]['final'] and not any(e['final'] for e in events[:-1]),(direction,slot,events)

def test_whiff_no_hit_fx():
    assert simulate('hv',miss=True)==(0,[])

if __name__=='__main__':
    test_video_combos();test_whiff_no_hit_fx();print('Combos e eventos de impacto: OK (ambas as direções).')

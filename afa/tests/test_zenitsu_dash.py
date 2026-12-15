"""Regression for fictional arcade dash sweeps, crossovers and VFX events."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character
from characters.zenitsu import dash_spec, animation
from match import Match
from inputs import NEUTRAL
class Stage: width=1280

def simulate(slot,direction,distance=100,air_gap=0):
    c=load_character('zenitsu');g=Match(c,load_character('goku'),Stage());g._begin_fight();a,b=g.fighters
    a.x,b.x=600,600+distance*direction;g.camera_x=280;a.energy=100;b.health=100000;a.facing=direction;b.facing=-direction
    if slot.startswith('air_'):a.alt=b.alt=100
    b.alt+=air_gap
    a._start_move(c.moves[slot],g,False,b);crosses=events=contacts=0;last=a.x-b.x
    for _ in range(1000):
        g.events.clear();g.step(NEUTRAL,NEUTRAL)
        events+=sum(e['type']=='zen_dash' for e in g.events);contacts+=sum(e['type']=='tanjiro_hit' for e in g.events)
        now=a.x-b.x;crosses+=last*now<0;last=now
        if a.move is None:break
    assert contacts==a.stats['hits'],(slot,contacts,a.stats)
    return contacts,crosses,events

def test_crosses():
    count=0
    c=load_character('zenitsu')
    for slot,m in c.moves.items():
        cfg=dash_spec(slot)
        if not cfg:continue
        for d in (-1,1):
            h,cross,ev=simulate(slot,d,50 if slot.startswith('combo_') else 100)
            assert h==cfg[2] and cross==cfg[2] and ev==cfg[2]*3,(slot,d,h,cross,ev,cfg[2])
            count+=1
        for i in range(181):assert 0<=animation(slot,i/180,m)['tan_power']<=1
    return count

def test_whiff():
    h,cross,ev=simulate('sp',1,100,air_gap=220)
    assert h==0 and ev>0

if __name__=='__main__':
    print('Crossing tests:',test_crosses());test_whiff();print('Vertical miss passed')

"""Regression checks for the neutral chains, independent of SDL rendering.
Run from the game directory: python tests/test_normal_combos.py
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
# Some character definitions import sprites solely to calculate numeric poses.
# When pygame is unavailable, allow imports but do not simulate or claim graphics.
try:
    import pygame
except ModuleNotFoundError:
    import types
    sys.modules['pygame']=types.ModuleType('pygame')
from characters import playable_ids,load_character
from inputs import Controls,NEUTRAL
from match import Match
from normal_combos import LENGTHS
from combo_flow import pose_at
from sprites import skeleton

class Stage:width=1280

def simulate(cid,btn,face=1,early=True,repeat=True):
    m=Match(load_character(cid),load_character('goku'),Stage());a,b=m.fighters
    for _ in range(1000):
        if m.phase=='fight':break
        m.step(NEUTRAL,NEUTRAL)
    assert m.phase=='fight'
    a.x=600;b.x=600+face*40;a.facing=face;b.facing=-face
    m.step(Controls(pressed=(btn,)),NEUTRAL)
    n=LENGTHS[btn] if repeat else 1
    slots=[];seen=set();height=0
    for _ in range(1000):
        if a.move is None:break
        slot=a.move.slot
        if not slots or slots[-1]!=slot:slots.append(slot)
        threshold=1 if early else a.move.startup+a.move.active-2
        tap=repeat and len(slots)<n and a.move_f>=threshold and slot not in seen
        if tap:seen.add(slot)
        m.step(Controls(pressed=(btn,) if tap else (),held=(btn,)),NEUTRAL)
        height=max(height,b.alt)
    assert slots==[f'combo_{btn}_{i}' for i in range(1,n+1)],(cid,btn,face,slots)
    assert a.stats['hits']>=n,(cid,btn,face,a.stats)
    assert a.stats['max_combo']>=n,(cid,btn,face,a.stats)
    if btn=='lk' and repeat:assert height>0,(cid,btn,face)

def test_all():
    ids=playable_ids();samples=0
    for cid in ids:
        d=load_character(cid)
        for btn,n in LENGTHS.items():
            for i in range(1,n+1):
                s=f'combo_{btn}_{i}';m=d.moves[s]
                assert m.flow_v2 and m.slot==s and m.cost==0
                for f in range(m.total):
                    skeleton(pose_at(d,m,f));samples+=1
            for face in (1,-1):simulate(cid,btn,face,early=True)
    for cid in ('goku','luffy','sanji','jotaro','power','shanks','kizaru','nikola_tesla'):
        for btn in LENGTHS:simulate(cid,btn,repeat=False)
    print(f'{len(ids)} personagens; {len(ids)*4} cadeias completas nos dois sentidos; {samples} amostras numéricas de pose; 16 testes de toque único.')

if __name__=='__main__':test_all()

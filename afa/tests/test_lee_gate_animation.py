"""Exercise every authored frame, including the L aliases and fade endpoints."""
import os, sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character
from characters.rock_lee import GUARD
from lee_supers import animation, spec

def test_all_gate_frames():
    lee=load_character('rock_lee')
    total=0
    slots=0
    for slot,move in lee.moves.items():
        if spec(slot) is None:
            continue
        n=3*max(18,min(62,move.active))+1
        slots+=1
        for i in range(n):
            u=i/(n-1)
            p=animation(slot,u,GUARD)
            power=p['lee_power']
            assert 0<=power<=1,(slot,i,power)
            expected='ult' in slot and power>0.025
            assert (p.get('lee_gate_mode')=='eight')==expected,(slot,i)
            if expected:
                assert 0<p['lee_gate_glow']<=1,(slot,i)
            total+=1
    print(f'{total} quadros de pose, {slots} comandos e aliases')

if __name__=='__main__':test_all_gate_frames()

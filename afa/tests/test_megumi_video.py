"""Simulação dos novos golpes, sem dependência gráfica."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from match import Match
from characters import load_character
from inputs import NEUTRAL
class Stage: width = 1280

def test_megumi_video():
    for direction in (1,-1):
        for slot in load_character('megumi').moves:
            m=Match(load_character('megumi'),load_character('goku'),Stage())
            m._begin_fight(); a,b=m.fighters
            a.x=600; b.x=600+direction*110; a.facing=direction; b.facing=-direction
            a.energy=100; b.health=100000
            if slot.startswith('air_'): a.alt=b.alt=100
            a._start_move(a.data.moves[slot],m,False,b)
            initial=b.x; peak=0
            for _ in range(430 if slot=='sp_ult' else 160):
                m.step(NEUTRAL,NEUTRAL)
                peak=max(peak,sum(p.data.megumi_divine_dog for p in m.projectiles))
            assert peak<=1,(slot,peak)
            if slot in ('f_sp','f_sk','f_ult','sp_ult','sk_ult','cr_ult','cr_sp','cr_sk'):
                assert a.stats['hits']>0,slot
            if slot=='f_sk': assert abs(b.x-initial)<2
            if slot=='f_ult': assert a.stats['hits']==5
            if slot=='sp_ult': assert a.stats['hits']>1 and not m.projectiles
if __name__=='__main__':
    test_megumi_video(); print('Megumi: 37 comandos, 2 direções, cão único e imobilização verificados.')

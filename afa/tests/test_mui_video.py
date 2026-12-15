"""Testa os combos do vídeo e a chance original de esquiva sem pygame."""
import os,sys
from unittest.mock import patch
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from match import Match
from characters import load_character
from characters.mui_video import RUSHES
from inputs import NEUTRAL
from combat import _mui_try_auto_dodge
class Stage:width=1280

def fight(direction):
    m=Match(load_character('mui_goku'),load_character('goku'),Stage());m._begin_fight()
    a,b=m.fighters;a.x=600;b.x=600+direction*40;a.facing=direction;b.facing=-direction;a.energy=100;b.health=100000
    return m,a,b

def test_mui_video():
    for direction in (1,-1):
        for slot,count in RUSHES.items():
            m,a,b=fight(direction)
            if slot.startswith('air_'):a.alt=b.alt=100
            a._start_move(a.data.moves[slot],m,False,b);events=[]
            for _ in range(700):
                m.events.clear();m.step(NEUTRAL,NEUTRAL)
                events.extend(e for e in m.events if e['type']=='mui_video_hit')
                if a.move is None:break
            assert a.stats['hits']==count==len(events),(direction,slot,a.stats['hits'],count,len(events))
        for slot in ('sp','cr_sp','air_sp'):
            m,a,b=fight(direction);b.x=a.x+direction*135
            if slot.startswith('air_'):a.alt=100
            a._start_move(a.data.moves[slot],m,False,b)
            for _ in range(200):m.step(NEUTRAL,NEUTRAL)
            assert a.stats['hits']>0,(direction,slot)

def test_dodge():
    m,a,b=fight(1)
    with patch('combat.random.random',return_value=.8999):assert _mui_try_auto_dodge(m,a,b,(600,220),-1)
    m,a,b=fight(1)
    with patch('combat.random.random',return_value=.90):assert not _mui_try_auto_dodge(m,a,b,(600,220),-1)

if __name__=='__main__':test_mui_video();test_dodge();print('MUI: 14 sequências, projéteis, duas direções, efeitos por acerto e esquiva de 90%: OK.')

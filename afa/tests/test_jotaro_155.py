"""The new U+L combo uses real collision hits and a separate time stop."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character
from match import Match
from inputs import Controls,NEUTRAL
class Stage:width=1280

def test_jotaro_155():
    for direction in (-1,1):
        for wall in (False,True):
            m=Match(load_character('jotaro'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
            b.x=(50 if direction<0 else 1230) if wall else 600
            a.x=b.x-direction*40;a.facing=direction;b.facing=-direction
            a.energy=100;b.health=100000
            m.camera_x=max(0,min(m.stage.width-640,(a.x+b.x)/2-320))
            m.step(Controls(pressed=('hv','ult')),NEUTRAL)
            assert a.move and a.move.slot=='hv_ult', (direction,wall,a.move)
            fx=0;ts=0;alt=0;resume=0
            for tick in range(900):
                m.events.clear();m.step(NEUTRAL,NEUTRAL)
                fx+=sum(e['type']=='jotaro_hit' for e in m.events)
                resume+=sum(e['type']=='jotaro_time_resume' for e in m.events)
                ts=max(ts,b.time_stop_timer)
                if b.time_stop_timer>0:alt=max(alt,b.alt)
                if a.move is None and not m.projectiles:break
            assert a.stats['hits']==a.stats['max_combo']==fx==155,(direction,wall,a.stats,fx)
            assert ts>=319 and resume==1 and alt>=20,(ts,resume,alt)
            assert b.time_stop_timer==0 and not b.time_stop_frozen_opp
if __name__=='__main__':test_jotaro_155();print('U+L: 4 sequencias de 155 hits OK')

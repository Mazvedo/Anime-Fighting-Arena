"""Regression: one-tail combos, approach and real impact event counts."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character
from match import Match
from inputs import NEUTRAL
from settings import INTERNAL_W
class Stage:width=1280

def run(slot,expected,direction,wall=False,gap=40):
    m=Match(load_character('naruto_one_tail'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
    b.x=(50 if direction<0 else 1230) if wall else 640
    a.x=b.x-gap*direction;a.facing=direction;b.facing=-direction
    m.camera_x=max(0,min(Stage.width-INTERNAL_W,(a.x+b.x)/2-INTERNAL_W/2))
    a.energy=100;b.health=100000;a._start_move(a.data.moves[slot],m,False,b);hits=final=0
    for _ in range(700):
        m.events.clear();m.step(NEUTRAL,NEUTRAL)
        for e in m.events:
            if e['type']=='nk1_video_hit':hits+=1;final+=bool(e.get('final'))
        if a.move is None:break
    assert a.stats['hits']==hits==expected,(slot,direction,wall,gap,a.stats['hits'],hits)
    assert final==1,(slot,final)

def test_naruto_one_tail():
    for slot,expected in [('sp_ult',56),('il_ult',56),('sk_ult',15),('hv',3),('sp',5),('sk',6),('ult',8),('f_hv',5)]:
        for direction in (-1,1):
            for wall in (False,True):run(slot,expected,direction,wall)
    for direction in (-1,1):
        for gap in (150,250,330):run('sp_ult',56,direction,gap=gap)
if __name__=='__main__':test_naruto_one_tail();print('38 testes do Naruto 1 Cauda OK')

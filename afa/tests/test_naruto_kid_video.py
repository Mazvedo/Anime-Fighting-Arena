import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character
from match import Match
from inputs import NEUTRAL
from settings import INTERNAL_W
class Stage:width=1280

def test_naruto_kid():
    for slot,expected in [('sp_ult',51),('il_ult',51),('sp',16),('sk_ult',16),('f_hv',6),('f_sk',6),('hv',4)]:
        for direction in (-1,1):
            for wall in (False,True):
                m=Match(load_character('naruto_kid'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
                b.x=(50 if direction<0 else 1230) if wall else 600
                a.x=b.x-40*direction;a.facing=direction;b.facing=-direction
                m.camera_x=max(0,min(Stage.width-INTERNAL_W,(a.x+b.x)/2-INTERNAL_W/2))
                a.energy=100;b.health=100000;a._start_move(a.data.moves[slot],m,False,b);fx=0
                for i in range(650):
                    m.events.clear();m.step(NEUTRAL,NEUTRAL);fx+=sum(e['type']=='nk_video_hit' for e in m.events)
                    if a.move is None:break
                assert a.stats['hits']==fx==expected,(slot,direction,wall,a.stats['hits'],fx)
if __name__=='__main__':test_naruto_kid();print('28 testes de combos OK')

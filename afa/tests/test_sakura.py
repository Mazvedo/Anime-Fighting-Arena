"""Sakura's multihit sequences: both directions and arena edges."""
from characters import load_character
from match import Match
from inputs import NEUTRAL
from settings import INTERNAL_W
class Stage:width=1280

def test_sakura():
    for slot,n in [('hv',5),('sk',5),('f_sk',7),('sp_ult',5),('sk_ult',6),('ult',5)]:
        for direction in (-1,1):
            for wall in (False,True):
                m=Match(load_character('sakura'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
                b.x=(50 if direction<0 else 1230) if wall else 640
                a.x=b.x-40*direction;a.facing=direction;b.facing=-direction;a.energy=100;b.health=100000
                m.camera_x=max(0,min(Stage.width-INTERNAL_W,(a.x+b.x)/2-INTERNAL_W/2))
                a._start_move(a.data.moves[slot],m,False,b);hits=0
                for i in range(600):
                    m.events.clear();m.step(NEUTRAL,NEUTRAL);hits+=sum(e['type']=='sakura_hit' for e in m.events)
                    if a.move is None:break
                assert a.stats['hits']==hits==n,(slot,direction,wall,a.stats['hits'],hits,n)
if __name__=='__main__':test_sakura();print('24 casos OK')

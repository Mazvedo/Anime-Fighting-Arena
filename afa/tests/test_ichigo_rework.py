from characters import load_character
from characters.ichigo_rework import TABLE
ROWS=[(s,*v) for s,v in TABLE.items()]
from match import Match
from inputs import NEUTRAL,Controls
from settings import INTERNAL_W
from types import SimpleNamespace
class Stage:width=1280

def test_ichigo_rework():
    count=0
    for slot,_,_,n in ROWS:
        if slot.startswith(('air','combo')) or slot=='throw':continue
        for direction in (-1,1):
            for wall in (False,True):
                m=Match(load_character('ichigo'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
                b.x=(50 if direction<0 else 1230) if wall else 640;a.x=b.x-40*direction;a.facing=direction;b.facing=-direction;a.energy=b.energy=100;b.health=100000
                m.camera_x=max(0,min(Stage.width-INTERNAL_W,(a.x+b.x)/2-INTERNAL_W/2));a._start_move(a.data.moves[slot],m,False,b)
                for i in range(650):
                    m.step(NEUTRAL,NEUTRAL)
                    if a.move is None and not m.projectiles:break
                assert a.stats['hits']==n,(slot,direction,wall,a.stats['hits'],n)
                count+=1
    print(count,'ground combat cases OK')
if __name__=='__main__':test_ichigo_rework()

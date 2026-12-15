from characters import load_character
from characters.hidan import ROWS
from match import Match
from inputs import NEUTRAL
from settings import INTERNAL_W
from combat import _hidan_heal
class Stage:width=1280

def test_hidan():
    count=0
    for slot,_,_,n in ROWS:
        if slot.startswith('air') or slot=='throw' or slot.startswith('combo'):continue
        for direction in (-1,1):
            for wall in (False,True):
                m=Match(load_character('hidan'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
                b.x=(50 if direction<0 else 1230) if wall else 640;a.x=b.x-40*direction;a.facing=direction;b.facing=-direction;a.energy=100;b.health=100000;a.health=1000
                m.camera_x=max(0,min(Stage.width-INTERNAL_W,(a.x+b.x)/2-INTERNAL_W/2))
                a._start_move(a.data.moves[slot],m,False,b)
                for i in range(600):
                    m.step(NEUTRAL,NEUTRAL)
                    if a.move is None and not m.projectiles:break
                assert a.stats['hits']==n,(slot,direction,wall,a.stats['hits'],n)
                assert a.health==1000+int((100000-b.health)*.75),(slot,a.health,b.health)
                count+=1
    a.health=1000;a.hidan_heal_fraction=0;_hidan_heal(a,100);assert a.health==1075
    a.health=a.data.max_health-5;_hidan_heal(a,100);assert a.health==a.data.max_health
    print(count,'casos OK')
if __name__=='__main__':test_hidan()

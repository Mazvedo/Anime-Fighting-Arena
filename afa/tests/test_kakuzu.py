from characters import load_character
from characters.kakuzu import ROWS,final_form,damage_multiplier
from match import Match
from inputs import NEUTRAL
from settings import INTERNAL_W
from hud import kakuzu_layers
class Stage:width=1280

def test_kakuzu():
    ncases=0
    for slot,_,_,n in ROWS:
        if slot.startswith(('air','combo')) or slot=='throw':continue
        for direction in (-1,1):
            for wall in (False,True):
                m=Match(load_character('kakuzu'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
                b.x=(50 if direction<0 else 1230) if wall else 640;a.x=b.x-40*direction;a.facing=direction;b.facing=-direction;a.energy=100;b.health=100000
                m.camera_x=max(0,min(Stage.width-INTERNAL_W,(a.x+b.x)/2-INTERNAL_W/2));a._start_move(a.data.moves[slot],m,False,b)
                for i in range(650):
                    m.step(NEUTRAL,NEUTRAL)
                    if a.move is None and not m.projectiles:break
                assert a.stats['hits']==n,(slot,direction,wall,a.stats['hits'],n)
                ncases+=1
    assert a.data.max_health==6600
    assert kakuzu_layers(1)==(1,1,1) and kakuzu_layers(2/3)==(1,1,0) and kakuzu_layers(1/3)==(1,0,0)
    a.health=2201;assert not final_form(a) and damage_multiplier(a,b)==1
    a.health=2200;assert final_form(a) and damage_multiplier(a,b)==1.25 and damage_multiplier(b,a)==1.30
    a.health=0;assert not final_form(a)
    a.reset_round(600,1);assert a.health==6600 and not final_form(a)
    print(ncases,'sequências terrestres OK; barras e forma OK')
if __name__=='__main__':test_kakuzu()

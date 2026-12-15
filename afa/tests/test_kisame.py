from characters import load_character
from characters.kisame import ROWS,SAMEHADA,ALIASES
from ki import drain_on_hit
from match import Match
from inputs import NEUTRAL,Controls
from settings import INTERNAL_W
from types import SimpleNamespace
class Stage:width=1280

def test_kisame():
    count=0
    for slot,_,_,n in ROWS:
        if slot.startswith(('air','combo')) or slot=='throw':continue
        for direction in (-1,1):
            for wall in (False,True):
                m=Match(load_character('kisame'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
                b.x=(50 if direction<0 else 1230) if wall else 640;a.x=b.x-40*direction;a.facing=direction;b.facing=-direction;a.energy=b.energy=100;b.health=100000
                m.camera_x=max(0,min(Stage.width-INTERNAL_W,(a.x+b.x)/2-INTERNAL_W/2));a._start_move(a.data.moves[slot],m,False,b)
                for i in range(650):
                    m.step(NEUTRAL,NEUTRAL)
                    if a.move is None and not m.projectiles:break
                assert a.stats['hits']==n,(slot,direction,wall,a.stats['hits'],n)
                if slot in SAMEHADA:assert b.energy<100,(slot,b.energy)
                else:assert b.energy==100,(slot,b.energy)
                count+=1
    for cid in ('neji','hinata','kisame'):
        c=load_character(cid);a=SimpleNamespace(data=c);b=SimpleNamespace(energy=100.)
        for slot,mv in c.moves.items():
            b.energy=100.;ok=drain_on_hit(a,b,mv,100)
            expected=cid!='kisame' or ALIASES.get(slot,slot) in SAMEHADA
            assert ok==expected,(cid,slot,ok)
            assert b.energy==(98.5 if expected else 100.)
            b.energy=.1;drain_on_hit(a,b,mv,10000);assert b.energy>=0
    print(count,'ground combat cases; drain classification and floor OK')
if __name__=='__main__':test_kisame()

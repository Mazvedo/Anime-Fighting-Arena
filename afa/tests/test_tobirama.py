from characters import load_character,playable_ids
from characters.tobirama import WATER
from match import Match
from inputs import NEUTRAL
class Stage: width=1280

def test_tobirama():
    assert 'tobirama' in playable_ids()
    for slot,(_,_,count,_,_,_) in WATER.items():
        for d in (-1,1):
            m=Match(load_character('tobirama'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
            a.x=600;b.x=600+55*d;a.facing=d;b.facing=-d;a.energy=100;b.health=100000
            if slot.startswith('air_'):a.alt=b.alt=100
            a._start_move(a.data.moves[slot],m,False,b)
            for _ in range(1600):
                m.events.clear();m.step(NEUTRAL,NEUTRAL)
                if a.move is None and not m.projectiles:break
            assert a.stats['hits']==count,(slot,d,a.stats['hits'],count)
if __name__=='__main__':test_tobirama();print('34 sequencias OK')

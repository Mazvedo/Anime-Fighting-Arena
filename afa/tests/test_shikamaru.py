from characters import load_character
from match import Match
from inputs import NEUTRAL
from settings import INTERNAL_W
class Stage:width=1280

def test_shikamaru():
    count=0
    for slot,n in [('hv',3),('sp',1),('sk',3),('f_sk',4),('f_hv',3),('f_sp',3),('f_ult',6),('sp_ult',42),('sk_ult',4),('ult',4),('hv_ult',7)]:
        for direction in (-1,1):
            for wall in (False,True):
                m=Match(load_character('shikamaru'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
                b.x=(50 if direction<0 else 1230) if wall else 640
                a.x=b.x-40*direction;a.facing=direction;b.facing=-direction;a.energy=100;b.health=100000
                m.camera_x=max(0,min(Stage.width-INTERNAL_W,(a.x+b.x)/2-INTERNAL_W/2))
                a._start_move(a.data.moves[slot],m,False,b)
                for i in range(600):
                    m.step(NEUTRAL,NEUTRAL)
                    if a.move is None and not m.projectiles:break
                assert a.stats['hits']==n,(slot,direction,wall,a.stats['hits'],n)
                count+=1
    print(count,'casos OK')
if __name__=='__main__':test_shikamaru()

from characters import load_character
from characters.hitsugaya import TABLE,spec
from match import Match
from inputs import NEUTRAL
class Stage:width=1280

def test_hitsugaya_ground():
 for form,cid in enumerate(('hitsugaya','hitsugaya_bankai','hitsugaya_adulto')):
  for slot in TABLE:
   if slot.startswith(('air','combo')) or slot=='throw':continue
   n=spec(slot,form)[2];m=Match(load_character(cid),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
   a.x=600;b.x=640;a.facing=1;b.facing=-1;a.energy=b.energy=100;b.health=100000
   a._start_move(a.data.moves[slot],m,False,b)
   for _ in range(550):
    m.step(NEUTRAL,NEUTRAL)
    if a.move is None and not m.projectiles:break
   assert a.stats['hits']==n,(cid,slot,n,a.stats['hits'])
if __name__=='__main__':test_hitsugaya_ground()

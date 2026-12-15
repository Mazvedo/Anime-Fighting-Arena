from characters import load_character
from characters.yamamoto import TABLE
from match import Match
from inputs import NEUTRAL
class Stage:width=1280

def test_yamamoto_ground():
 for slot,(_,_,n) in TABLE.items():
  if slot.startswith(('air','combo')) or slot=='throw':continue
  m=Match(load_character('yamamoto'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
  a.x=600;b.x=640;a.facing=1;b.facing=-1;a.energy=b.energy=100;b.health=100000
  a._start_move(a.data.moves[slot],m,False,b)
  for i in range(500):
   m.step(NEUTRAL,NEUTRAL)
   if a.move is None and not m.projectiles:break
  assert a.stats['hits']==n,(slot,n,a.stats['hits'])
if __name__=='__main__':test_yamamoto_ground()

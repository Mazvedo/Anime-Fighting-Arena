"""No-projectile L attacks and real hit counts, both directions."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character
from match import Match
from inputs import NEUTRAL
from lee_supers import SPECS
class Stage:width=1280

def test_lee_supers():
 for slot,cfg in SPECS.items():
  for direction in (-1,1):
   m=Match(load_character('rock_lee'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
   a.x=600;b.x=600+40*direction;a.facing=direction;b.facing=-direction;a.energy=100;b.health=100000
   if slot.startswith('air_'):a.alt=b.alt=100
   assert a.data.moves[slot].projectile is None
   a._start_move(a.data.moves[slot],m,False,b)
   evs=finals=0;peak=0
   for _ in range(800):
    m.events.clear();m.step(NEUTRAL,NEUTRAL)
    evs+=sum(e['type']=='lee_super_hit' for e in m.events)
    finals+=sum(e['type']=='lee_super_hit' and e['final'] for e in m.events)
    peak=max(peak,a.alt)
    assert not m.projectiles
    if a.move is None:break
   assert a.stats['hits']==cfg[2]==evs,(slot,direction,a.stats['hits'],evs,cfg[2])
   assert finals==1,(slot,direction,finals)
   if cfg[-1] in ('rise','cross','meteor','whirl'):assert peak>35,(slot,peak)
   print(slot,direction,evs,'hits; peak',round(peak))
if __name__=='__main__':test_lee_supers()

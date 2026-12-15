"""Might Guy: combat integration and frame-generation smoke test."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character
from characters.might_guy import SPECS,ALIASES,spec,animation
from match import Match
from inputs import NEUTRAL
class Stage:width=1280

def test_guy():
 for slot in (*SPECS,*ALIASES):
  cfg=spec(slot)
  for d in (-1,1):
   m=Match(load_character('might_guy'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
   a.x=600;b.x=600+40*d;a.facing=d;b.facing=-d;a.energy=100;b.health=100000
   if slot.startswith('air_'):a.alt=b.alt=100
   a._start_move(a.data.moves[slot],m,False,b)
   for _ in range(800):
    m.events.clear();m.step(NEUTRAL,NEUTRAL)
    if a.move is None and not m.projectiles:break
   assert a.stats['hits']==cfg[2],(slot,d,a.stats['hits'],cfg[2])
  for i in range(193):animation(slot,i/192)
 for i in range(193):animation('cr_sk',i/192)
 print('Might Guy: 70 combat simulations; 36 animation timelines.')
if __name__=='__main__':test_guy()

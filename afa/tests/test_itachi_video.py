from characters import load_character
from characters.itachi import ROWS,ALIASES
from match import Match
from inputs import NEUTRAL
from settings import INTERNAL_W
class Stage:width=1280
count=0;fail=[]
for slot,name,k,n in ROWS+[(dst,*next((name,k,n) for slot,name,k,n in ROWS if slot==src)) for dst,src in ALIASES.items()]:
 for direction in (-1,1):
  for wall in (False,True):
   m=Match(load_character('itachi'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters;b.x=(50 if direction<0 else 1230) if wall else 640;a.x=b.x-40*direction;a.facing=direction;b.facing=-direction;a.energy=100;b.health=100000
   m.camera_x=max(0,min(Stage.width-INTERNAL_W,(a.x+b.x)/2-INTERNAL_W/2))
   if slot.startswith('air'):a.alt=b.alt=80;a.vy=b.vy=0
   a._start_move(a.data.moves[slot],m,False,b)
   for i in range(900):
    m.step(NEUTRAL,NEUTRAL)
    if a.move is None and not m.projectiles:break
   if a.stats['hits']!=n:fail.append((slot,direction,wall,a.stats['hits'],n))
   else:count+=1
print('PASS',count,'FAIL',len(fail),fail)
assert not fail, fail

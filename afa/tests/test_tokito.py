import unittest,math
from characters import load_character,playable_ids
from characters.tokito import animation,spec
from match import Match
from inputs import NEUTRAL
from ki import color
class Stage: width=1280
class TokitoTests(unittest.TestCase):
 def test_roster_ki(self):
  c=load_character('tokito');self.assertIn('tokito',playable_ids());self.assertEqual(len(c.moves),47)
  for slot,cost in [('lp',0),('sp',25),('sk',25),('ult',50),('sp_ult',75),('sk_ult',75)]:self.assertEqual(c.moves[slot].cost,cost)
  self.assertEqual(len({color(load_character(i)) for i in playable_ids()}),len(playable_ids()))
 def test_attacks_both_directions(self):
  for slot in load_character('tokito').moves:
   for direction in (-1,1):
    with self.subTest(slot=slot,direction=direction):
     c=load_character('tokito');g=Match(c,load_character('goku'),Stage());g._begin_fight();a,b=g.fighters;a.x,b.x=600,600+40*direction;a.energy,b.health=100,100000;a.facing,b.facing=direction,-direction
     if slot.startswith('air_') or slot=='d_air_hv':a.alt=b.alt=100
     m=c.moves[slot];a._start_move(m,g,False,b);events=[]
     for _ in range(1000):
      g.events.clear();g.step(NEUTRAL,NEUTRAL);events.extend(e for e in g.events if e['type']=='tanjiro_hit' and e['style'].startswith('mist_'))
      if a.move is None and not g.projectiles:break
     self.assertIsNone(a.move);self.assertGreater(len(events),0);self.assertEqual(len(events),a.stats['hits'])
     for j in range(121):
      p=animation(slot,j/120,m);self.assertTrue(0<=p['mist_power']<=1);self.assertTrue(math.isfinite(p['sword_angle']))

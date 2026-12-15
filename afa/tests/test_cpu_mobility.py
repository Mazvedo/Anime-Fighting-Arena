"""Regression: movement actions must actually enter the engine states."""
import unittest
from collections import Counter
from ai import BattleAI
from characters import load_character
from match import Match

class Stage: width=1280

class Mobility(unittest.TestCase):
    def test_real_movement_and_variety(self):
        for ids in [('goku','vegeta'),('gon','killua'),('gappy','jolyne')]:
            with self.subTest(ids=ids):
                m=Match(*map(load_character,ids),Stage(),mode='cpu_vs_cpu',round_time=99)
                m._begin_fight()
                agents=[BattleAI('normal',1),BattleAI('dificil',2)]
                counts=Counter(); slots=set(); prev=[None,None]
                for _ in range(3600):
                    if m.phase!='fight': break
                    controls=[a.controls(m.fighters[i],m.fighters[1-i],m) for i,a in enumerate(agents)]
                    for f,c in zip(m.fighters,controls):
                        if f.state=='ground' and (c.left != c.right):
                            counts['forward' if (c.right if f.facing>0 else c.left) else 'back']+=1
                    m.step(*controls)
                    for i,f in enumerate(m.fighters):
                        if f.state!=prev[i]: counts[f.state]+=1
                        prev[i]=f.state
                        if f.state=='attack' and f.move: slots.add(f.move.slot)
                for action in ('forward','back','dash','backdash','jump'):
                    self.assertGreater(counts[action],0,(ids,action))
                self.assertGreaterEqual(len(slots),10,ids)
                self.assertTrue(any(s.startswith('air_') for s in slots),ids)
                self.assertTrue(any(s.startswith('cr_') for s in slots),ids)

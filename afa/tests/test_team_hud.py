"""Exercise actual HUD draw paths before any simulation update, without a window."""
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch
from characters import load_character
from match import Match
from team_match import TeamMatch

class Stage:
    width = 1280

class TeamHudTests(unittest.TestCase):
    def test_first_frame_and_independent_health(self):
        pg = SimpleNamespace(draw=SimpleNamespace(rect=Mock(), circle=Mock(), lines=Mock()))
        with patch.dict(sys.modules, {'pygame': pg}):
            import hud
            with patch.object(hud, 'pygame', pg), patch.object(hud.ui, 'text'):
                for n1,n2 in ((2,2),(2,1),(1,2),(1,1)):
                    for mode in ('teams_local','teams_cpu','teams_cpu_vs_cpu'):
                        with self.subTest(sizes=(n1,n2), mode=mode):
                            m = TeamMatch((('gappy','jolyne')[:n1], ('johnny','goku')[:n2]), Stage(), mode, 99, 2)
                            h = hud.Hud()
                            h.draw(None,m,m.fighter_names)
                            self.assertEqual(h.t,0)
                            self.assertEqual(len(h.shown),n1+n2)
                            for i,f in enumerate(m.fighters):
                                f.health=f.data.max_health*(i+1)/5
                            for _ in range(300):h.update(m)
                            self.assertEqual(h.shown,[(i+1)/5 for i in range(n1+n2)])
                            h.draw(None,m,m.fighter_names)
                            m.fighters[-1].health=0
                            h.update(m); h.draw(None,m,m.fighter_names)
                            m.start_round(); h.update(m); h.draw(None,m,m.fighter_names)
                            self.assertEqual(h.shown,[1.0]*(n1+n2))
                m=Match(load_character('gappy'),load_character('goku'),Stage())
                h=hud.Hud();h.draw(None,m,m.fighter_names)
                self.assertEqual(len(h.shown),2)

if __name__=='__main__':unittest.main()

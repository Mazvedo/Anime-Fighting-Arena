"""Testes sem janela: vida dupla e desenho das duas camadas do HUD."""
import unittest
import importlib
import sys
from types import SimpleNamespace
from unittest.mock import patch, Mock
from characters import load_character, playable_ids, _apply_canon_power_scale
from match import Match
from inputs import NEUTRAL

class Stage: width=1280

class DoubleHealth(unittest.TestCase):
    def test_all_roster(self):
        for cid in playable_ids():
            raw = _apply_canon_power_scale(cid, importlib.import_module('characters.'+cid).build())
            cd = load_character(cid)
            self.assertEqual(cd.max_health, 2*raw.max_health, cid)

    def test_transition_ko_and_reset(self):
        m=Match(load_character('rengoku'),load_character('tanjiro'),Stage())
        m._begin_fight(); a,b=m.fighters
        self.assertEqual(b.health,b.data.max_health)
        b.health=b.data.max_health//2
        m.step(NEUTRAL,NEUTRAL)
        self.assertEqual(m.phase,'fight')
        b.health=1; m.step(NEUTRAL,NEUTRAL)
        self.assertEqual(m.phase,'fight')
        b.health=0; m.step(NEUTRAL,NEUTRAL)
        self.assertEqual(m.round_result,('ko',0))
        m.start_round()
        self.assertEqual(b.health,b.data.max_health)

    def test_timeout_uses_total_fraction(self):
        m=Match(load_character('rengoku'),load_character('tanjiro'),Stage())
        a,b=m.fighters
        a.health=a.data.max_health//2; b.health=b.data.max_health//4
        m._end_round('time'); self.assertEqual(m.round_result,('time',0))

    def test_hud_layers_and_colors(self):
        pg=SimpleNamespace(draw=SimpleNamespace(rect=Mock()))
        with patch.dict(sys.modules,{'pygame':pg}):
            import hud
            with patch.object(hud,'pygame',pg):
                self.assertEqual(hud.health_layers(1),(1,1))
                self.assertEqual(hud.health_layers(.75),(1,.5))
                self.assertEqual(hud.health_layers(.5),(1,0))
                self.assertEqual(hud.health_layers(.25),(.5,0))
                self.assertEqual(hud.health_layers(-1),(0,0))
                h=hud.Hud()
                for mirror in (False,True):
                    for health,expected in [(200,{hud.HP_GREEN,hud.HP_ORANGE}),(101,{hud.HP_GREEN,hud.HP_ORANGE}),(100,{hud.HP_ORANGE}),(50,{hud.HP_ORANGE}),(30,{hud.HP_RED}),(0,set())]:
                        # At one point of green health, at least one pixel is drawn at normal HUD width.
                        pg.draw.rect.reset_mock(); h.shown=[health/200]*2
                        f=SimpleNamespace(health=health,data=SimpleNamespace(max_health=200))
                        h._health(None,14,14,f,0,None,mirror)
                        calls=[c.args for c in pg.draw.rect.call_args_list]
                        colors={c[1] for c in calls}&{hud.HP_GREEN,hud.HP_ORANGE,hud.HP_RED}
                        self.assertEqual(colors,expected,(health,mirror))
                        for c in calls:
                            if c[1] in (hud.HP_GREEN,hud.HP_ORANGE,hud.HP_RED):
                                x,y,w,height=c[2]
                                self.assertEqual(x,14 if mirror else 14+hud.BAR_W-w)
            sys.modules.pop('hud',None)
            sys.modules.pop('ui',None)

if __name__=='__main__': unittest.main()

"""Skin choices preserve base gameplay, per-player selection and the 24-column grid."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import pygame as pg
from characters import load_character
from characters.god_duo import DODGE
from menus import CharSelectScene, TeamSelectScene
from gamepads import MENU_EVENT

class Game:
    def __init__(self): self.screen=pg.Surface((1280,720));self.scene=None
    def set_scene(self,scene): self.scene=scene

def key(k):return SimpleNamespace(type=pg.KEYDOWN,key=k)

class SkinTests(unittest.TestCase):
    def test_shared_kit(self):
        for a,b in [('obito','tobi'),('whis','vados')]:
            x,y=map(load_character,(a,b))
            self.assertEqual(x.moves,y.moves);self.assertEqual(x.poses,y.poses);self.assertEqual(x.max_health,y.max_health)
        self.assertEqual(DODGE['tobi'],.75);self.assertEqual(DODGE['obito'],.30)
        self.assertEqual(DODGE['whis'],DODGE['vados'])
    def test_grid(self):
        s=CharSelectScene(Game(),'versus')
        self.assertNotIn('tobi',s.ids);self.assertNotIn('vados',s.ids)
        self.assertEqual(len(set(y for _,y,_,_ in s._slots[:24])),1)
        self.assertGreater(s._slots[24][1],s._slots[0][1])
        self.assertEqual(len(set(x for x,_,_,_ in s._slots[:24])),24)
        for x,y,w,h in s._slots:
            self.assertGreaterEqual(x,s.SIDE_X+s.SIDE_W)
            self.assertLessEqual(x+w,640-s.SIDE_X-s.SIDE_W)
    def test_inputs_and_confirm(self):
        s=CharSelectScene(Game(),'versus');s.cur=[s.ids.index('obito'),s.ids.index('whis')]
        s.handle_event(key(pg.K_u));s.handle_event(key(pg.K_KP4))
        self.assertEqual([s._selected_id(i) for i in (0,1)],['tobi','vados'])
        s.handle_event(SimpleNamespace(type=MENU_EVENT,player=1,action='skin'));self.assertEqual(s._selected_id(0),'obito')
        r=s._skin_rect(0);s.handle_event(SimpleNamespace(type=pg.MOUSEBUTTONDOWN,button=1,pos=((r.x+2)*2,(r.y+2)*2)))
        self.assertEqual(s._selected_id(0),'tobi')
        s.handle_event(key(pg.K_j));self.assertEqual(s.chosen[0],'tobi')
        with patch('menus.StageSelectScene',lambda *args,**kw:(args,kw)):
            s.handle_event(key(pg.K_KP1));self.assertEqual(s.game.scene[0][2],('tobi','vados'))
    def test_teams(self):
        s=TeamSelectScene(Game(),'teams_cpu');s.cur[0]=s.ids.index('whis')
        s.handle_event(key(pg.K_u));s.handle_event(key(pg.K_j));self.assertEqual(s.teams[0],['vados'])
        s.cur[0]=s.ids.index('obito');s.handle_event(key(pg.K_u));s.handle_event(key(pg.K_j));self.assertEqual(s.teams[0],['vados','tobi'])
    def test_gamepad_button_y(self):
        from gamepads import Pad
        from tests.test_gamepads import Joy
        j=Joy();p=Pad(j);p.sample(set(),0,1)
        self.assertIn((1,'skin'),p.sample({'Y'},.016,1))
        self.assertNotIn((1,'skin'),p.sample({'Y'},.016,1))
    def test_training(self):
        s=CharSelectScene(Game(),'training');s.cur[0]=s.ids.index('obito');s.handle_event(key(pg.K_u));s.handle_event(key(pg.K_j))
        s.cur[1]=s.ids.index('whis');s.handle_event(key(pg.K_u));self.assertEqual(s._selected_id(1),'vados')
        with patch('menus.StageSelectScene',lambda *args,**kw:(args,kw)):
            s.handle_event(key(pg.K_j));self.assertEqual(s.game.scene[0][2],('tobi','vados'))

if __name__=='__main__':unittest.main()

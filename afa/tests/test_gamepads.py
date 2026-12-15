"""Testes sem hardware: gamepads simulados, mapeamento e combate real."""
import os, sys, types, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    import pygame as pg
except ImportError:
    pg = types.ModuleType('pygame'); pg.USEREVENT=32866; pg.error=RuntimeError
    sys.modules['pygame']=pg
from gamepads import Pad, Gamepads, merge, mapping, DEFAULT_MAP
from inputs import Controls, NEUTRAL
from characters import load_character
from match import Match
from player import S_DASH, S_BACKDASH

class Joy:
    def __init__(self,i=1,name='Generic USB Gamepad'):
        self.i=i; self.name=name; self.buttons=set(); self.axes=[0,0,0,0,-1,-1]; self.hat=(0,0); self.vibration=[]
    def get_instance_id(self): return self.i
    def get_name(self): return self.name
    def get_numbuttons(self): return 10
    def get_button(self,i): return i in self.buttons
    def get_numaxes(self): return len(self.axes)
    def get_axis(self,i): return self.axes[i]
    def get_numhats(self): return 1
    def get_hat(self,i): return self.hat
    def rumble(self,*args): self.vibration.append(args)

class Stage: width=1280

class TestGamepad(unittest.TestCase):
    def make_pad(self):
        j=Joy(); p=Pad(j); p.sample(p.read(),0,1); return j,p
    def test_raw_combo_and_held(self):
        j,p=self.make_pad(); j.buttons={1}; j.axes[5]=1
        p.sample(p.read(),1/60,1); c=p.consume({})
        self.assertEqual(c.pressed,{'sp','ult'}); self.assertEqual(c.held,{'sp','ult'})
        self.assertEqual(p.consume({}).pressed,set())
        j.buttons.clear(); j.axes[5]=-1; p.sample(p.read(),1/60,1)
        self.assertFalse(p.consume({}).held)
    def test_ki_charge_physical_chord(self):
        j,p=self.make_pad(); j.buttons={2}; p.sample(p.read(),1/60,1)
        self.assertFalse(p.consume({}).pressed)
        j.buttons={2,3}; p.sample(p.read(),1/60,1)
        c=p.consume({}); self.assertTrue(c.charge); self.assertFalse(c.held); self.assertFalse(c.pressed)
        self.assertTrue(merge(Controls(),c).charge)
        j.buttons={3}; p.sample(p.read(),1/60,1)
        c=p.consume({});self.assertFalse(c.charge);self.assertFalse(c.pressed)
    def test_taps_before_tick(self):
        j,p=self.make_pad(); j.hat=(1,0); p.sample(p.read(),.01,1); j.hat=(0,0); p.sample(p.read(),.01,1)
        c=p.consume({}); self.assertTrue(c.right); self.assertEqual(c.taps,{'right'}); self.assertFalse(p.consume({}).right)
    def test_stick_deadzone(self):
        j,p=self.make_pad(); j.axes[0]=.25; self.assertFalse(p.read()); j.axes[0]=.7
        self.assertIn((1,'right'),p.sample(p.read(),.016,1)); j.axes[0]=.4; self.assertIn('right',p.read())
        j.axes[0]=.2; self.assertNotIn('right',p.read())
    def test_menu_repeat_and_buttons(self):
        j,p=self.make_pad(); j.hat=(0,1); self.assertEqual(p.sample(p.read(),.016,2),[(2,'up')]); self.assertEqual(p.sample(p.read(),.1,2),[])
        self.assertEqual(p.sample(p.read(),.24,2),[(2,'up')]); j.hat=(0,0); j.buttons={0,2,7}
        self.assertEqual(p.sample(p.read(),.01,2),[(2,'confirm'),(2,'pause')]); self.assertEqual(p.sample(p.read(),.01,2),[])
    def test_connect_held(self):
        j=Joy(); j.buttons={0}; p=Pad(j); self.assertEqual(p.sample(p.read(),.016,1),[]); self.assertFalse(p.consume({}).pressed)
    def test_remap(self):
        j,p=self.make_pad(); j.buttons={0}; p.sample(p.read(),.016,1)
        c=p.consume({'gamepad_map':{'lp':'A','lk':'X'}}); self.assertEqual(c.pressed,{'lp'})
        self.assertEqual(mapping({'gamepad_map':{'lp':'invalid'}}),DEFAULT_MAP)
    def test_assign_and_rumble(self):
        g=Gamepads.__new__(Gamepads); g.config={'gamepad_first_player':2}; a,b=Pad(Joy(10)),Pad(Joy(11)); g.devices={10:a,11:b}; g.assign()
        self.assertIs(g.for_player(2),a); self.assertIs(g.for_player(1),b); g.rumble(2,True); self.assertEqual(len(a.joy.vibration),1)
        g.config['gamepad_rumble']=False; g.rumble(2); self.assertEqual(len(a.joy.vibration),1)
        del g.devices[10]; g.assign(); self.assertIs(g.for_player(1),b); self.assertFalse(g.consume(2).pressed)
    def test_merge_keyboard(self):
        c=merge(Controls(left=True,pressed=['lp']),Controls(down=True,pressed=['ult'],guard=True,dash=True)); self.assertTrue(c.left and c.down and c.guard and c.dash); self.assertEqual(c.pressed,{'lp','ult'})
    def test_real_simulation_dash_guard(self):
        m=Match(load_character('tanjiro'),load_character('zenitsu'),Stage(),'versus',99,2)
        while m.phase!='fight': m.step(NEUTRAL,NEUTRAL)
        f=m.fighters[0]; m.step(Controls(dash=True),NEUTRAL); self.assertEqual(f.state,S_DASH)
        for _ in range(40): m.step(NEUTRAL,NEUTRAL)
        m.step(Controls(dash=True,left=True),NEUTRAL); self.assertEqual(f.state,S_BACKDASH)
        for _ in range(40): m.step(NEUTRAL,NEUTRAL)
        m.step(Controls(guard=True),NEUTRAL); self.assertTrue(f.holding_back)
        m.step(Controls(),NEUTRAL); self.assertFalse(f.holding_back)

if __name__=='__main__': unittest.main(verbosity=2)

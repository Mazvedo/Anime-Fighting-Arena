"""USB gamepads via SDL's standardized mapping, with raw joystick fallback."""
import pygame as pg
from types import SimpleNamespace
from inputs import Controls, BUTTONS, DIRECTIONS, ChargeChord
try:
    from pygame._sdl2 import controller as sdl
except ImportError:
    sdl = None

MENU_EVENT = pg.USEREVENT + 21
DEFAULT_MAP = dict(lp='X', lk='A', hv='Y', sp='B', sk='RB', ult='RT', guard='LB', dash='LT')
PHYSICAL = ('X','A','Y','B','RB','RT','LB','LT')
LABELS = dict(X='X / Quadrado', A='A / Cruz', Y='Y / Triangulo', B='B / Circulo',
              RB='RB / R1', RT='RT / R2', LB='LB / L1', LT='LT / L2')
SDL_BUTTONS = dict(A='A', B='B', X='X', Y='Y', LB='LEFTSHOULDER', RB='RIGHTSHOULDER',
                   start='START', back='BACK', left='DPAD_LEFT', right='DPAD_RIGHT',
                   up='DPAD_UP', down='DPAD_DOWN')

def mapping(config):
    custom = config.get('gamepad_map', {})
    return {k: custom.get(k, v) if custom.get(k, v) in PHYSICAL else v for k,v in DEFAULT_MAP.items()}

def merge(a,b):
    return Controls(left=a.left or b.left, right=a.right or b.right,
                    up=a.up or b.up, down=a.down or b.down,
                    held=a.held|b.held, pressed=a.pressed|b.pressed,
                    taps=a.taps|b.taps, guard=a.guard or b.guard, dash=a.dash or b.dash, charge=a.charge or b.charge)

class Pad:
    def __init__(self, joy, standard=None):
        self.joy, self.standard = joy, standard
        self.id = joy.get_instance_id()
        self.name = joy.get_name()
        self.current = set()
        self.pending = set()
        self.repeat = {}
        self.initialized = False
        self.slot = None
        self.chord = ChargeChord("X", "Y")
        # Common DirectInput layouts, only used if SDL has no mapping.
        ps = any(s in self.name.lower() for s in ('playstation','dualshock','dualsense','wireless controller','ps4','ps5'))
        self.raw_buttons = (dict(X=0,A=1,B=2,Y=3,LB=4,RB=5,LT=6,RT=7,back=8,start=9)
                            if ps else dict(A=0,B=1,X=2,Y=3,LB=4,RB=5,back=6,start=7))

    def read(self):
        j, c = self.joy, self.standard
        state = set()
        if c is not None:
            for name, button in SDL_BUTTONS.items():
                if c.get_button(getattr(pg, 'CONTROLLER_BUTTON_'+button)):
                    state.add(name)
            x = c.get_axis(pg.CONTROLLER_AXIS_LEFTX)/32768
            y = c.get_axis(pg.CONTROLLER_AXIS_LEFTY)/32768
            for name, axis in [('LT','TRIGGERLEFT'),('RT','TRIGGERRIGHT')]:
                if c.get_axis(getattr(pg,'CONTROLLER_AXIS_'+axis))/32767 > .40:
                    state.add(name)
        else:
            for name, idx in self.raw_buttons.items():
                if idx < j.get_numbuttons() and j.get_button(idx): state.add(name)
            x = j.get_axis(0) if j.get_numaxes()>0 else 0
            y = j.get_axis(1) if j.get_numaxes()>1 else 0
            for i in range(j.get_numhats()):
                hx,hy = j.get_hat(i)
                if hx<0: state.add('left')
                if hx>0: state.add('right')
                if hy<0: state.add('down')
                if hy>0: state.add('up')
            # SDL normally maps analog triggers. Generic six-axis Xbox-like devices
            # often expose independent triggers on axes 4 and 5, resting at -1.
            if 'LT' not in self.raw_buttons and j.get_numaxes()>=6:
                if j.get_axis(4) > .40: state.add('LT')
                if j.get_axis(5) > .40: state.add('RT')
            elif 'LT' not in self.raw_buttons:
                for name,idx in [('LT',8),('RT',9)]:
                    if idx<j.get_numbuttons() and j.get_button(idx): state.add(name)
        for name, v in [('left',-x),('right',x),('up',-y),('down',y)]:
            if v > (.32 if name in self.current else .50): state.add(name)
        # Opposing directions are neutral, even if stick and D-pad disagree.
        for a,b in [('left','right'),('up','down')]:
            if a in state and b in state: state.difference_update((a,b))
        return state

    def sample(self, state, dt, player):
        fresh = state - self.current
        if not self.initialized:
            fresh = set()  # plugging in while held must not confirm or attack
            self.initialized = True
        self.current = state
        self.pending.update(fresh)
        events=[]
        for name in DIRECTIONS:
            if name in fresh:
                self.repeat[name]=.32
                events.append((player,name))
            elif name in state and name in self.repeat:
                self.repeat[name]-=dt
                if self.repeat[name]<=0:
                    self.repeat[name]=.10
                    events.append((player,name))
            else: self.repeat.pop(name,None)
        for name, act in [('A','confirm'),('X','confirm'),('B','back'),('Y','skin'),('start','pause'),('back','back')]:
            if name in fresh:
                # Both confirm buttons pressed together still generate one action.
                if (player,act) not in events: events.append((player,act))
        return events

    def consume(self, config):
        mp=mapping(config); p=self.pending; self.pending=set()
        held, p, charge = self.chord.consume(self.current, p, bypass=bool((self.current | p) & {mp["lk"], mp["ult"]} - {"X","Y"}))
        directions=held | (p & set(DIRECTIONS))
        return Controls(**{d:d in directions for d in DIRECTIONS},
                        held=[a for a in BUTTONS if mp[a] in held],
                        pressed=[a for a in BUTTONS if mp[a] in p],
                        taps=p & set(DIRECTIONS), guard=mp['guard'] in self.current,
                        dash=mp['dash'] in p, charge=charge)

class Gamepads:
    def __init__(self, config):
        self.config=config; self.devices={}
        pg.joystick.init()
        if sdl is not None:
            try: sdl.init()
            except pg.error: pass
        self.refresh()

    def refresh(self):
        present=set()
        for idx in range(pg.joystick.get_count()):
            try:
                j=pg.joystick.Joystick(idx); j.init(); iid=j.get_instance_id(); present.add(iid)
                if iid in self.devices: continue
                c=None
                if sdl is not None:
                    try:
                        if sdl.is_controller(idx): c=sdl.Controller(idx)
                    except (pg.error, AttributeError): pass
                self.devices[iid]=Pad(j,c)
            except (pg.error, IndexError): continue
        for iid in list(self.devices):
            if iid not in present: del self.devices[iid]
        self.assign()

    def assign(self):
        first = 1 if self.config.get('gamepad_first_player',1)==1 else 2
        slots=[first,3-first]
        # Maintain player ownership after disconnection; fill a free slot on reconnect.
        for p in self.devices.values():
            if p.slot in slots: slots.remove(p.slot)
        for p in self.devices.values():
            if p.slot is None and slots: p.slot=slots.pop(0)

    def reassign(self):
        for p in self.devices.values(): p.slot=None
        self.assign(); self.clear()

    def poll(self,dt):
        events=[]
        for p in list(self.devices.values()):
            try: state=p.read()
            except (pg.error, AttributeError, IndexError): state=set()
            if p.slot is not None:
                for player,act in p.sample(state,dt,p.slot):
                    events.append(SimpleNamespace(type=MENU_EVENT, player=player, action=act))
        return events

    def for_player(self, player):
        return next((p for p in self.devices.values() if p.slot==player), None)

    def consume(self, player):
        p=self.for_player(player)
        return p.consume(self.config) if p else Controls()

    def clear(self):
        for p in self.devices.values():
            p.pending.clear(); p.repeat.clear(); p.chord.clear()

    def rumble(self, player, strong=False):
        if not self.config.get('gamepad_rumble',True): return
        p=self.for_player(player)
        if p:
            try: p.joy.rumble(.55 if strong else .18, .75 if strong else .28, 100 if strong else 40)
            except (pg.error, AttributeError, NotImplementedError): pass

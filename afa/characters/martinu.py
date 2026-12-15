from characters.whis import build as base

def build():
    c=base()
    c.id='martinu'; c.name='Martinu'; c.title='Anjo do Universo 12'
    c.rig.update(angel_hair='roll', angel_width=1.6, angel_symbols='toc', angel_staff=(30, 30, 38), scale=0.99, torso=(76, 88, 103), under=(76, 88, 103), arm_up=(76, 88, 103), arm_lo=(76, 88, 103), leg_up=(76, 88, 103), leg_lo=(76, 88, 103), belt=(76, 43, 143), canvas_w=260)
    return c

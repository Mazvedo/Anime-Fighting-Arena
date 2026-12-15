from characters.whis import build as base

def build():
    c=base()
    c.id='sour'; c.name='Sour'; c.title='Anjo do Universo 2'
    c.rig.update(angel_hair='long', angel_width=0.93, angel_symbols='cot', angel_staff=(30, 143, 77), scale=1.19, torso=(211, 205, 116), under=(211, 205, 116), arm_up=(211, 205, 116), arm_lo=(211, 205, 116), leg_up=(211, 205, 116), leg_lo=(211, 205, 116), belt=(21, 112, 113), canvas_w=260)
    return c

from characters.whis import build as base

def build():
    c=base()
    c.id='camparri'; c.name='Camparri'; c.title='Anjo do Universo 3'
    c.rig.update(angel_hair='swept', angel_width=0.95, angel_symbols='tw', angel_staff=(209, 224, 229), scale=1.03, torso=(204, 115, 52), under=(204, 115, 52), arm_up=(204, 115, 52), arm_lo=(204, 115, 52), leg_up=(204, 115, 52), leg_lo=(204, 115, 52), belt=(104, 122, 37), canvas_w=260)
    return c

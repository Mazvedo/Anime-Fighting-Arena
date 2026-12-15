from characters.whis import build as base

def build():
    c=base()
    c.id='mojito'; c.name='Mojito'; c.title='Anjo do Universo 9'
    c.rig.update(angel_hair='bob', angel_width=0.96, angel_symbols='twc', angel_staff=(210, 112, 48), scale=1.08, torso=(36, 112, 149), under=(36, 112, 149), arm_up=(36, 112, 149), arm_lo=(36, 112, 149), leg_up=(36, 112, 149), leg_lo=(36, 112, 149), belt=(130, 36, 75), canvas_w=260)
    return c

from characters.whis import build as base

def build():
    c=base()
    c.id='kusu'; c.name='Kusu'; c.title='Anjo do Universo 10'
    c.rig.update(angel_hair='braid', angel_width=0.82, angel_symbols='tww', angel_staff=(176, 36, 106), scale=0.78, torso=(107, 85, 166), under=(107, 85, 166), arm_up=(107, 85, 166), arm_lo=(107, 85, 166), leg_up=(107, 85, 166), leg_lo=(107, 85, 166), belt=(214, 91, 112), canvas_w=260)
    return c

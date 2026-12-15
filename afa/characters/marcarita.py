from characters.whis import build as base

def build():
    c=base()
    c.id='marcarita'; c.name='Marcarita'; c.title='Anjo do Universo 11'
    c.rig.update(angel_hair='twintails', angel_width=0.91, angel_symbols='cdd', angel_staff=(190, 36, 101), scale=1.04, torso=(58, 64, 153), under=(58, 64, 153), arm_up=(58, 64, 153), arm_lo=(58, 64, 153), leg_up=(58, 64, 153), leg_lo=(58, 64, 153), belt=(151, 38, 49), canvas_w=260)
    return c

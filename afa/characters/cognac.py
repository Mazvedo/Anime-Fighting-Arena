from characters.whis import build as base

def build():
    c=base()
    c.id='cognac'; c.name='Cognac'; c.title='Anjo do Universo 4'
    c.rig.update(angel_hair='pompadour', angel_width=1.06, angel_symbols='toc', angel_staff=(29, 146, 111), scale=1.08, torso=(115, 56, 28), under=(115, 56, 28), arm_up=(115, 56, 28), arm_lo=(115, 56, 28), leg_up=(115, 56, 28), leg_lo=(115, 56, 28), belt=(28, 112, 86), canvas_w=260)
    return c

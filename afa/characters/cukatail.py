from characters.whis import build as base

def build():
    c=base()
    c.id='cukatail'; c.name='Cukatail'; c.title='Anjo do Universo 5'
    c.rig.update(angel_hair='wide', angel_width=1.37, angel_symbols='oo', angel_staff=(91, 62, 159), scale=1.17, torso=(22, 90, 78), under=(22, 90, 78), arm_up=(22, 90, 78), arm_lo=(22, 90, 78), leg_up=(22, 90, 78), leg_lo=(22, 90, 78), belt=(217, 181, 32), canvas_w=260)
    return c

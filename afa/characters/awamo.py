from characters.whis import build as base

def build():
    c=base()
    c.id='awamo'; c.name='Awamo'; c.title='Anjo do Universo 1'
    c.rig.update(angel_hair='crest', angel_width=1.55, angel_symbols='d', angel_staff=(44, 146, 191), scale=0.84, torso=(206, 96, 130), under=(206, 96, 130), arm_up=(206, 96, 130), arm_lo=(206, 96, 130), leg_up=(206, 96, 130), leg_lo=(206, 96, 130), belt=(23, 144, 140), canvas_w=260)
    return c

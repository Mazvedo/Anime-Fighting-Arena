from characters.whis import build as base

def build():
    c=base()
    c.id='korn'; c.name='Korn'; c.title='Anjo do Universo 8'
    c.rig.update(angel_hair='slick', angel_width=1.05, angel_symbols='cod', angel_staff=(65, 145, 190), scale=1.18, torso=(111, 73, 47), under=(111, 73, 47), arm_up=(111, 73, 47), arm_lo=(111, 73, 47), leg_up=(111, 73, 47), leg_lo=(111, 73, 47), belt=(88, 113, 42), canvas_w=260)
    return c

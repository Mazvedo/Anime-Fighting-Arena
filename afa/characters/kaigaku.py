"""Kaigaku: the Zenitsu arcade move kit with a separate visual identity."""
from characters.zenitsu import build as zenitsu_build, GUARD, animation, spec, dash_spec

def customize(data):
    data.id='kaigaku'; data.name='Kaigaku'; data.title='Respiração do Trovão Sombrio'
    data.accent=(48,80,158)
    data.rig.update(kaigaku_sprite=True, char_id='kaigaku', skin=(219,218,193), hair=(33,34,40), eye=(79,157,106), torso=(30,31,36), under=(25,28,35), belt=(54,84,157), aura=(36,61,132))
    data.poses['intro']=[dict(GUARD,lean=-5,arm_f=(5,147),sword_angle=-140),dict(GUARD,lean=-7,arm_f=(110,155),sword_angle=-125),dict(GUARD)]
    data.poses['win']=[dict(GUARD,lean=-9,arm_f=(44,153),arm_b=(-12,10),sword_angle=-137),dict(GUARD,lean=-10,arm_f=(44,152),arm_b=(-12,10),sword_angle=-137)]
    return data

def build():
    return customize(zenitsu_build())

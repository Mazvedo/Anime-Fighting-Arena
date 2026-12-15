"""Vados: same moves, animations and base rig as Whis, distinct costume and hair."""
from characters.whis import build as whis

def build():
    data = whis()
    data.id = 'vados'
    data.name = 'Vados'
    data.title = 'Anjo do Universo 6'
    cloth = (113, 143, 63)
    data.rig.update(vados_attire=True, torso=cloth, under=cloth,
                    arm_up=cloth, arm_lo=cloth, leg_up=cloth, leg_lo=cloth,
                    belt=(157, 29, 54), hair=(233,240,247))
    return data

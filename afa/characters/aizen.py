"""Aizen clássico: mesmo kit e poses do TYBW, com traje de Hueco Mundo."""
from characters.aizen_tybw import build as build_tybw

def build():
    data=build_tybw()
    data.id='aizen'
    data.name='Aizen'
    data.title='Kyōka Suigetsu · Kurohitsugi · Last Arc'
    data.rig.update(aizen_classic_sprite=True,skin=(238,194,164),hair=(83,53,44),eye=(83,52,42),torso=(244,244,246),under=(244,244,246),belt=(161,13,108),arm_up=(238,239,242),arm_lo=(238,239,242),glove=None,leg_up=(239,239,241),leg_lo=(239,239,241),boot=(34,35,47))
    return data

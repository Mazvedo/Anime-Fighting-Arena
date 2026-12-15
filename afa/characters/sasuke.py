"""Main sasuke video-inspired moveset."""
from characters.ninja_rework import build as rebuild

def build():
    rig = dict(
        skin=(244, 196, 158),
        hair=(30, 32, 44),
        hair_style="sasuke",
        eye=(210, 42, 48),
        sasuke_attire=True,
        torso=(166, 164, 182),
        under=(166, 164, 182),
        belt=(132, 106, 168),
        arm_up=(166, 164, 182),
        arm_lo=(244, 196, 158),
        glove=None,
        leg_up=(34, 36, 48),
        leg_lo=(34, 36, 48),
        boot=(38, 40, 52),
        armor=None,
        aura=(135, 75, 225),
        canvas_w=180,
    )
    rig["sasuke_kid_head"]=True
    return rebuild("sasuke",rig)

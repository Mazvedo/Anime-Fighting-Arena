"""Tobi — masked Akatsuki variant using the Obito video-based moveset, with a higher Kamui intangibility chance."""
from characters.obito import build as build_obito


def build():
    c = build_obito()
    c.id = 'tobi'
    c.name = 'Tobi'
    c.title = 'Máscara espiral · Kamui · Akatsuki'
    c.accent = (233, 119, 44)
    c.rig.update(
        skin=(225, 182, 145),
        hair=(34, 37, 43),
        eye=(28, 28, 34),
        torso=(28, 30, 35),
        under=(28, 30, 35),
        belt=(28, 30, 35),
        arm_up=(28, 30, 35),
        arm_lo=(28, 30, 35),
        leg_up=(44, 46, 52),
        leg_lo=(44, 46, 52),
        boot=(42, 82, 168),
        aura=(204, 114, 48),
        canvas_w=190,
        obito_attire=False,
        itachi_attire=True,
        deidara_attire=False,
        tobi_mask=True,
        hair_style='tobi',
    )
    return c

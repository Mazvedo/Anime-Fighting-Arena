"""Vegetto Super Saiyajin - Fusão Potara com 3900 de vida (meio termo) e mesmo moveset completo."""
from characters.vegetto_base import build_vegetto_variant


def build():
    return build_vegetto_variant(
        char_id="vegetto_ssj",
        name="Vegetto SSJ",
        anime="Dragon Ball Z",
        title="Super Vegetto · Super Saiyajin",
        accent=(255, 218, 48),
        max_health=3900,
        dmg_mult=1.00,
        hair_color=(255, 224, 58),
        eye_color=(58, 194, 118),
        aura_color=(255, 220, 48),
    )

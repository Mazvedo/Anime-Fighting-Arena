"""Vegetto Super Saiyajin Blue - Fusão Potara com 4300 de vida (mais forte) e mesmo moveset completo."""
from characters.vegetto_base import build_vegetto_variant


def build():
    return build_vegetto_variant(
        char_id="vegetto_blue",
        name="Vegetto Blue",
        anime="Dragon Ball Super",
        title="Vegetto Blue · Super Saiyajin Deus SS",
        accent=(48, 196, 255),
        max_health=4300,
        dmg_mult=1.18,
        hair_color=(42, 202, 255),
        eye_color=(48, 215, 255),
        aura_color=(48, 196, 255),
    )

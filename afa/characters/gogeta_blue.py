"""Gogeta Super Saiyajin Blue - Mesma vida e dano do Gogeta SSJ4 e Vegetto Blue."""
from characters.gogeta_base import build_gogeta_variant


def build():
    return build_gogeta_variant(
        char_id="gogeta_blue",
        name="Gogeta Blue",
        anime="Dragon Ball Super",
        title="Gogeta Blue · Super Saiyajin Deus SS",
        accent=(48, 196, 255),
        max_health=4300,
        dmg_mult=1.18,
        hair_color=(42, 202, 255),
        eye_color=(48, 215, 255),
        aura_color=(48, 196, 255),
        is_ssj4=False,
    )

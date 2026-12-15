"""Gogeta Super Saiyajin - Mesma vida e dano do Vegetto SSJ."""
from characters.gogeta_base import build_gogeta_variant


def build():
    return build_gogeta_variant(
        char_id="gogeta_ssj",
        name="Gogeta SSJ",
        anime="Dragon Ball Super",
        title="Gogeta · Super Saiyajin",
        accent=(255, 218, 48),
        max_health=3900,
        dmg_mult=1.00,
        hair_color=(255, 224, 58),
        eye_color=(58, 194, 118),
        aura_color=(255, 220, 48),
        is_ssj4=False,
    )

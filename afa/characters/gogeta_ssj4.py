"""Gogeta Super Saiyajin 4 (Dragon Ball GT) - Mesma vida e dano do Gogeta Blue."""
from characters.gogeta_base import build_gogeta_variant


def build():
    return build_gogeta_variant(
        char_id="gogeta_ssj4",
        name="Gogeta SSJ4",
        anime="Dragon Ball GT",
        title="Gogeta SSJ4 · Fusão Definitiva",
        accent=(235, 42, 62),
        max_health=4300,
        dmg_mult=1.18,
        hair_color=(218, 36, 52),
        eye_color=(248, 215, 52),
        aura_color=(235, 48, 68),
        is_ssj4=True,
    )

"""Four segments of Ki, shared by every character and input device."""
from settings import MAX_ENERGY, KI_PER_BAR
import settings


def combat_gain(fighter, tick, damage, receiving=False, blocked=False):
    """One shared, capped award per fighter per interval, including projectile hits."""
    if damage <= 0 or fighter.energy >= MAX_ENERGY:
        return 0.0
    if tick < getattr(fighter, "ki_next_gain_tick", 0):
        return 0.0
    limit = settings.KI_HURT_MAX if receiving else settings.KI_HIT_MAX
    gain = min(limit, damage * (settings.KI_DAMAGE_RATE if receiving else settings.KI_DEALT_RATE))
    if blocked:
        gain *= 0.25
    before = fighter.energy
    fighter.energy = min(MAX_ENERGY, before + gain)
    fighter.ki_next_gain_tick = tick + settings.KI_HIT_COOLDOWN
    return fighter.energy - before



TAIJUTSU_ONLY = frozenset(("rock_lee", "might_guy"))
NARUTO_CHAKRA = (68, 163, 255)

def move_cost(slot, old=0, character_id=None):
    parts = slot.split('_')
    if character_id in TAIJUTSU_ONLY and "ult" not in parts:
        return 0.0
    if 'ult' in parts:
        return KI_PER_BAR * (3 if any(x in parts for x in ('sp','sk','hv','il')) else 2)
    if 'sp' in parts or 'sk' in parts:
        return KI_PER_BAR
    if any(x in parts for x in ('lp','lk','hv','throw')) or slot == 'air_d_ofa_punch':
        return 0.0
    return old


def apply_costs(data):
    for slot, move in data.moves.items():
        if not hasattr(move, 'legacy_cost'):
            move.legacy_cost = move.cost
        move.cost = move_cost(slot, move.legacy_cost, data.id)
    return data

# Character-specific thematic overrides where a costume accent is misleading.
COLORS = {
 'base_goku': (236,247,255), 'base_vegeta': (220,235,255),
 'goku': (255,225,65), 'vegeta': (255,221,66), 'ssj3_goku': (255,210,50),
 'god_goku': (250,76,52), 'god_vegeta': (255,65,70), 'goku_blue': (53,180,255),
 'vegeta_blue': (44,130,255), 'goku_black': (242,78,176), 'mui_goku': (209,234,255),
 'broly': (146,255,55), 'gohan_beast': (221,189,255), 'piccolo': (110,224,88),
 'muzan': (230,38,66),
 'gyutaro': (206,46,63),
 'kaigaku': (48,80,158),
 'kokushibo': (169,80,234),
 'akaza': (70,184,255),
 'douma': (134,225,255),
 'yoriichi': (255,91,28),
 'obanai': (185,100,247),
 'sanemi': (79,237,135),
 'gyomei': (239,203,96),
 'mitsuri': (255,101,177),
 'tokito': (153,231,222),
 'uzui': (255,194,83), 'rengoku': (255,108,26), 'tanjiro': (57,167,255), 'zenitsu': (255,215,45),
 'inosuke': (175,220,255), 'nezuko': (255,102,169), 'tomioka': (48,147,250),
 'shinobu': (183,112,255), 'naruto': (255,153,45), 'naruto_kid': (68,163,255),
 'naruto_sage': (255,189,75), 'sasuke': (156,96,255), 'sasuke_kid': (84,177,255), 'sasuke_cs2': (146,118,214),
 'gojo': (114,180,255), 'sukuna': (244,61,92), 'megumi': (104,104,193),
 'yuji': (90,204,242), 'killua': (116,190,255), 'gon': (109,226,87),
 'sanji': (255,143,49), 'zoro': (94,224,103), 'luffy_gear5': (239,239,255),
 'luffy': (240,79,63), 'luffy_gear4': (239,70,69), 'luffy_snakeman': (250,100,72),
 'ichigo': (255,132,57), 'ichigo_tybw': (88,196,255), 'rukia': (171,228,255),
 'aizen': (177,117,248), 'aizen_tybw': (156,102,255), 'deku': (62,239,154),
 'gogeta_blue': (62,211,255), 'gogeta_ssj': (255,231,70), 'gogeta_base': (130,198,255),
 'kid_buu': (255,114,191), 'deidara': (243,209,92),
 'todoroki': (122,211,255), 'bills': (180,79,252), 'whis': (148,219,255), 'vados': (148,219,255),
}

def color(data):
    if data.anime.casefold().startswith("naruto"):
        return NARUTO_CHAKRA
    rig = data.rig
    if rig.get('vasto_lorde') or rig.get('vasto_lorde_attire'):
        return (240,69,54)
    c = COLORS.get(data.id, rig.get('aura') or data.accent)
    if not isinstance(c,(tuple,list)) or len(c)<3: c=data.accent
    return tuple(max(0,min(255,int(v))) for v in c[:3])


def drain_on_hit(attacker, defender, info, damage):
    """Drain 1.5% of damage in Ki points, capped at 10% of one bar per hit."""
    cid=attacker.data.id
    eligible=cid in ('neji','hinata')
    if cid=='kisame':
        from characters.kisame import SAMEHADA, ALIASES
        slot=getattr(info,'slot','')
        eligible=ALIASES.get(slot,slot) in SAMEHADA
    if not eligible or damage<=0:return False
    defender.energy=max(0.,defender.energy-min(KI_PER_BAR*.10,damage*.015))
    return True

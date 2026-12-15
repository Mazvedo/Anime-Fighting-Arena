"""Registro de personagens: descobre módulos characters/<id>.py automaticamente e aplica escala de poder canônica."""
import importlib
import importlib.util

from .roster import ROSTER, Entry, SKINS

_cache = {}

# Balanceamento arcade V1: HP por barra e índice ofensivo (1.00 = 100).
# Duas barras são aplicadas ao final de load_character.
CANON_POWER_SCALE = {
    # Dragon Ball
    'whis': (2750, 1.08),
    'vados': (2750, 1.08),
    'awamo': (2750, 1.08),
    'sour': (2750, 1.08),
    'camparri': (2750, 1.08),
    'cognac': (2750, 1.08),
    'cukatail': (2750, 1.08),
    'korn': (2750, 1.08),
    'mojito': (2750, 1.08),
    'kusu': (2750, 1.08),
    'marcarita': (2750, 1.08),
    'martinu': (2750, 1.08),

    'eren': (2725, 1.04),
    'ban': (2750, 1.04),
    'light_yagami': (2400, .96),
    'subaru': (2450, 0.97),
    'escanor': (2800, 1.06),
    'meliodas': (2725, 1.04),
    'meliodas_assault': (2875, 1.07),
    'bills': (2900, 1.10),
    'iwan': (2900, 1.10),
    'helles': (2900, 1.10),
    'mosco': (2900, 1.10),
    'quitela': (2900, 1.10),
    'arak': (2900, 1.10),
    'champa': (2900, 1.10),
    'liquiir': (2900, 1.10),
    'sidra': (2900, 1.10),
    'rumoosh': (2900, 1.10),
    'belmod': (2900, 1.10),
    'giin': (2900, 1.10),
    'mui_goku': (2775, 1.07),
    'vegetto_blue': (2950, 1.11),
    'vegetto_ssj': (2900, 1.09),
    'vegetto_base': (2850, 1.08),
    'gogeta_ssj4': (2925, 1.10),
    'gogeta_blue': (2950, 1.11),
    'gogeta_ssj': (2900, 1.09),
    'gogeta_base': (2850, 1.08),
    'super_buu': (2825, 1.07),
    'kid_buu': (2825, 1.07),
    'ssj3_goku': (2825, 1.07),
    'god_goku': (2850, 1.07),
    'goku_blue': (2875, 1.09),
    'goku_black': (2850, 1.08),
    'zamasu': (2850, 1.08),
    'hit': (2850, 1.08),
    'teen_gohan': (2825, 1.07),
    'mystic_gohan': (2825, 1.07),
    'gohan_beast': (2900, 1.10),
    'final_form_frieza': (2825, 1.06),
    'golden_frieza': (2850, 1.07),
    'base_goku': (2775, 1.05),
    'goku': (2825, 1.07),
    'base_vegeta': (2775, 1.05),
    'vegeta': (2825, 1.07),
    'god_vegeta': (2850, 1.07),
    'vegeta_blue': (2875, 1.09),
    'orange_piccolo': (2875, 1.09),
    'piccolo': (2775, 1.05),
    'broly': (2900, 1.10),
    # Naruto
    'naruto_kid': (2550, 0.98),
    'naruto_one_tail': (2625, 1.01),
    'sasuke_kid': (2575, 0.99),
    'sakura': (2625, 1.00),
    'shikamaru': (2600, 1.00),
    'tsunade': (2725, 1.04),
    'sasuke_cs2': (2625, 1.01),
    'naruto_sage': (2675, 1.02),
    'naruto_baryon': (2950, 1.12),
    'naruto_six_paths': (2875, 1.09),
    'naruto': (2600, 1.00),
    'sasuke': (2625, 1.00),
    'deidara': (2575, 0.99),
    'itachi': (2650, 1.02),
    'hidan': (2575, .99),
    'kakuzu': (2200, 1.01),
    'sasori': (2650, 1.02),
    'konan': (2625, 1.01),
    'orochimaru': (2725, 1.04),
    'shisui': (2675, 1.03),
    'kisame': (2700, 1.03),
    'obito': (2675, 1.02),
    'tobi': (2675, 1.02),
    'tobi_guerra': (2675, 1.02),
    'pain': (2725, 1.04),
    'gaara': (2700, 1.03),
    'madara': (2800, 1.06),
    'hashirama': (2800, 1.06),
    'tobirama': (2750, 1.05),
    'hiruzen': (2725, 1.04),
    'minato': (2725, 1.04),
    'kakashi': (2675, 1.02),
    'neji': (2600, 1.00),
    'hinata': (2550, 0.98),
    'jiraiya': (2725, 1.04),
    'rock_lee': (2575, 0.99),
    'might_guy': (2800, 1.06),
    # One Piece
    'sanji': (2600, 1.00),
    'whitebeard': (2775, 1.05),
    'luffy_gear5': (2825, 1.06),
    'luffy_gear4': (2700, 1.03),
    'luffy_snakeman': (2725, 1.03),
    'luffy': (2650, 1.01),
    'luffy_pts': (2500, .98),
    'zoro': (2600, 1.00),
    # Bleach
    'ichigo': (2800, 1.06),
    'uryu': (2725, 1.04),
    'ichigo_tybw': (2875, 1.08),
    'rukia': (2700, 1.03),
    'ulquiorra': (2775, 1.05),
    'aizen': (2675, 1.04),
    'aizen_tybw': (2900, 1.09),
    'grimmjow': (2775, 1.05),
    'urahara': (2750, 1.05),
    'orihime': (2550, 1.00),
    'mayuri': (2725, 1.04),
    'mayuri_hat': (2725, 1.04),
    'mayuri_horns': (2725, 1.04),
    'mayuri_hood': (2725, 1.04),
    'mayuri_masked': (2725, 1.04),
    'mayuri_golden': (2725, 1.04),
    'hitsugaya': (2700, 1.03),
    'hitsugaya_bankai': (2750, 1.05),
    'hitsugaya_adulto': (2850, 1.08),
    'yamamoto': (3000, 1.12),
    'zaraki': (2900, 1.10),
    'renji': (2725, 1.04),
    'yhwach': (2800, 1.00),
    'yoruichi': (2650, 1.05),
    'byakuya': (2750, 1.04),
    # Jujutsu Kaisen
    'gol_d_roger': (2850, 1.09),
    'shanks': (2840, 1.09),
    'matsumoto': (2650, 1.02),
    'power': (2630, 1.02),
    'zeus': (2900, 1.07),
    'qin_shi_huang': (2775, 1.06),
    'nikola_tesla': (2775, 1.06),
    'kizaru': (2775, 1.06),
    'jogo': (2700, 1.04),
    'sukuna_shinjuku': (2750, 1.06),
    'sukuna': (2700, 1.03),
    'yuji': (2525, 0.98),
    'gojo': (2700, 1.03),
    'megumi': (2550, 0.98),
    # Hunter x Hunter
    'gon': (2625, 1.01),
    'killua': (2500, 0.97),
    # JoJo's Bizarre Adventure
    'jolyne': (2550, 0.99),
    'gappy': (2600, 1.00),
    'johnny': (2600, 1.00),
    'diavolo': (2700, 1.03),
    'kira': (2650, 1.01),
    'joseph': (2575, 0.99),
    'valentine': (2650, 1.01),
    'jonathan': (2550, 0.98),
    'giorno': (2675, 1.02),
    'josuke': (2625, 1.01),
    'jotaro': (2700, 1.03),
    'dio': (2700, 1.03),
    'polnareff': (2450, 0.96),
    'pucci': (2500, 0.97),
    'pucci_lua_nova': (2725, 1.04),
    # My Hero Academia
    'deku': (2600, 1.00),
    'todoroki': (2475, 0.96),
    'bakugo': (2525, 0.99),
    'all_might': (3250, 1.18),
    'dabi': (2550, 1.02),
    'kirishima': (2700, 1.03),
    'mirio': (2650, 1.02),
    'endeavor': (2800, 1.05),
    'chad': (2700, 1.03),
    'tokoyami': (2700, 1.03),
    'shigaraki': (2850, 1.07),
    'uraraka': (2425, .96),
    # One Punch Man
    'saitama': (2925, 1.12),
    # Record of Ragnarok
    'adam': (2850, 1.08),
    # Baki
    'baki': (2425, 0.95),
    # Demon Slayer
    'zenitsu': (2450, 0.96),
    'tanjiro': (2475, 0.96),
    'nezuko': (2475, 0.96),
    'inosuke': (2450, 0.95),
    'tomioka': (2525, 0.98),
    'muzan': (2675, 1.02),
    'gyutaro': (2550, 0.99),
    'kaigaku': (2500, 0.97),
    'gyokko': (2575, 0.99),
    'hantengu': (2600, 1.00),
    'akaza': (2600, 1.00),
    'douma': (2625, 1.01),
    'kokushibo': (2625, 1.01),
    'yoriichi': (2675, 1.02),
    'obanai': (2525, 0.98),
    'sanemi': (2550, 0.99),
    'gyomei': (2600, 1.00),
    'mitsuri': (2525, 0.98),
    'tokito': (2500, 0.97),
    'uzui': (2525, 0.98),
    'shinobu': (2500, 0.97),
    'rengoku': (2525, 0.98),
    # Haikyuu!!
    'hinata_shoyo': (2475, 0.99),
    # Cyberpunk
    'kaneki': (2675, 1.04),
    'david_martinez': (2575, 1.01),
    # Hajime no Ippo
    'ippo': (2400, 0.94),
}


def _apply_canon_power_scale(char_id, cd):
    from balance import balance_moves
    target_hp, tier_mult = CANON_POWER_SCALE.get(char_id, (2650, 1.0))
    cd.max_health = target_hp
    cd.moves = balance_moves(cd.moves, tier_mult)
    return cd


def is_playable(char_id):
    if char_id in ("zoro_wano", "zoro_king_skin", "gilgamesh_casual"): return True
    if char_id in SKINS["luffy"][1:] or char_id in SKINS["luffy_pts"][1:]:
        return True
    return importlib.util.find_spec("characters." + char_id) is not None


def load_character(char_id, form=0):
    """Cria uma CharacterData nova (cada lutador tem a sua cópia) com escala arcade de vida e dano."""
    if char_id == "gilgamesh_casual":
        cd = load_character("gilgamesh", form)
        cd.id, cd.name = char_id, "Gilgamesh — Marcas"
        cd.rig.update(gilgamesh_casual=True)
        return cd
    if char_id in ("zoro_wano", "zoro_king_skin"):
        cd = load_character("zoro", form)
        cd.id, cd.name = char_id, "Zoro — Zorojuro" if char_id == "zoro_wano" else "Zoro — King of Hell"
        cd.rig.update(zoro_costume="wano" if char_id == "zoro_wano" else "king")
        return cd
    if char_id in SKINS["luffy_pts"][1:]:
        cd = load_character("luffy_pts", form)
        variant = char_id.removeprefix("luffy_pts_")
        entry = next(e for e in ROSTER if e.id == char_id)
        cd.id, cd.name, cd.accent = char_id, entry.name, entry.accent
        cd.title = entry.name.split(" — ")[-1] + (" · Gear 2" if cd.rig.get("pts_form") else "")
        cd.rig.update(char_id=char_id, pts_costume=variant, luffy_costume="pts_"+variant+("_gear2" if cd.rig.get("pts_form") else ""))
        return cd
    if char_id in SKINS["luffy"][1:]:
        cd = load_character("luffy", form)
        cd.id = char_id
        cd.name = next(e.name for e in ROSTER if e.id == char_id)
        cd.rig.update(char_id=char_id, luffy_costume=char_id.removeprefix("luffy_"))
        return cd
    if char_id == "kaigaku":
        from characters.kaigaku import customize
        # Reutiliza o kit cru e aplica o balanceamento próprio uma única vez.
        from characters.zenitsu import build as build_zenitsu
        from normal_combos import install
        cd = customize(build_zenitsu())
        cd.rig.update(char_id=char_id, enhanced_sprite_pack=True, tz_style_finish=True)
        cd = install(_apply_canon_power_scale(char_id, cd))
        cd.max_health *= 2
        from combo_flow import finish
        return finish(cd)
    mod = importlib.import_module("characters." + char_id)
    if char_id in ("eren", "meliodas", "escanor", "naruto_six_paths", "kaneki", "deku", "zeus", "luffy_pts"):
        cd = mod.build(min(1,form) if char_id == "meliodas" else form)
    elif char_id == "hitsugaya":
        stage = max(0, min(3, int(form)))
        cd = mod.build(max(0, stage - 1))
        cd.id, cd.name = "hitsugaya", "Toshiro Hitsugaya"
        cd.rig["hitsugaya_stage"] = stage
    else:
        cd = mod.build(form) if char_id in ("muzan", "giorno") else mod.build()
    # Metadados de render para permitir pacotes globais de melhoria de sprite
    # sem mexer nos personagens que o usuário pediu para manter como estão.
    keep_original = {"luffy_gear5", "aizen", "aizen_tybw", "bills", "whis", "vados", 'awamo', 'sour', 'camparri', 'cognac', 'cukatail', 'korn', 'mojito', 'kusu', 'marcarita', 'martinu'}
    if getattr(cd, "rig", None) is not None:
        cd.rig["char_id"] = char_id
        cd.rig["enhanced_sprite_pack"] = char_id not in keep_original and not cd.rig.get("god_variant")
        # Pacote visual global: aproxima o acabamento de todo o elenco ao
        # padrão mais polido usado nos personagens recentes (Tanjiro/Zenitsu).
        cd.rig["tz_style_finish"] = True
    from normal_combos import install
    cd = install(_apply_canon_power_scale(char_id, cd))
    if char_id == "deku" and cd.rig.get("deku_form"):
        from characters.deku import is_giant_barrage
        for move in cd.moves.values():
            if is_giant_barrage(move):
                # Applied after generic balancing: 6 base damage per actual hit.
                move.projectile.damage = 6
    if char_id == "eren" and cd.rig.get("eren_form",0)==2:
        cd.moves["ult"].cost=0
    if char_id == "hitsugaya":
        # Stage 0 retains the existing kit; Shikai enhances it, Bankai/adult have their own kits.
        from balance import balance_moves
        stage = cd.rig["hitsugaya_stage"]
        if stage:
            cd.moves = balance_moves(cd.moves, (1.0,1.04,1.07,1.10)[stage])
    if char_id == "nezuko":
        from characters.nezuko import animation, COMBOS
        for slot in COMBOS:
            cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "tomioka":
        from characters.tomioka import animation, COMBO_SPECS
        for slot in COMBO_SPECS:
            cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "shinobu":
        from characters.shinobu import animation, COMBO_SPECS
        for slot in COMBO_SPECS:
            cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "rengoku":
        from characters.rengoku import animation, COMBO_SPECS
        for slot in COMBO_SPECS:
            cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "naruto_one_tail":
        from characters.naruto_one_tail import animation, COMBOS, spec
        for slot in COMBOS:
            if slot in cd.moves:
                cd.moves[slot].name=spec(slot)[0]
                cd.poses[slot]=[animation(slot,u,cd.moves[slot]) for u in (0,.15,.29,.34,.45,.55,.65,.8,1)]
    if char_id == "naruto_kid":
        from characters.naruto_kid import animation, COMBOS, spec
        for slot in COMBOS:
            cd.moves[slot].name=spec(slot)[0]
            cd.poses[slot]=[animation(slot,u,cd.moves[slot]) for u in (0,.15,.29,.34,.45,.55,.65,.8,1)]
    if char_id == "valentine":
        from characters.valentine import animation, COMBOS, spec
        for slot in COMBOS:
            if slot in cd.moves:
                cd.moves[slot].name=spec(slot)[0]
                cd.poses[slot]=[animation(slot,u,cd.moves[slot]) for u in (0,.22,.34,.43,.53,.63,.8,1)]
    if char_id == "johnny":
        from characters.johnny import animation, COMBOS, spec
        for slot in COMBOS:
            cd.moves[slot].name=spec(slot)[0]
            cd.poses[slot]=[animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "gappy":
        from characters.gappy import animation, COMBOS, spec
        for slot in COMBOS:
            cd.moves[slot].name=spec(slot)[0]
            cd.poses[slot]=[animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "jolyne":
        from characters.jolyne import animation, COMBOS, spec
        for slot in COMBOS:
            cd.moves[slot].name=spec(slot)[0]
            cd.poses[slot]=[animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "giorno":
        from characters.giorno import animation, COMBOS, spec
        for slot in COMBOS:
            cd.moves[slot].name=spec(slot,form)[0]
            cd.poses[slot]=[animation(slot,u,cd.moves[slot],form) for u in (0,1/3,.55,1)]
    if char_id == "muzan":
        from characters.muzan import animation, COMBOS, spec
        for slot in COMBOS:
            cd.moves[slot].name=spec(slot,form)[0]
            cd.poses[slot]=[animation(slot,u,cd.moves[slot],form) for u in (0,1/3,.55,1)]
    if char_id == "gyutaro":
        from characters.gyutaro import animation, COMBO_SPECS
        for slot in COMBO_SPECS:
            cd.moves[slot].name=COMBO_SPECS[slot][0]
            cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "gyokko":
        from characters.gyokko import animation, COMBO_SPECS
        for slot in COMBO_SPECS:
            cd.moves[slot].name=COMBO_SPECS[slot][0]
            cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "hantengu":
        from characters.hantengu import animation, COMBO_SPECS
        for slot in COMBO_SPECS:
            cd.moves[slot].name=COMBO_SPECS[slot][0]
            cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "akaza":
        from characters.akaza import animation, COMBO_SPECS
        for slot in COMBO_SPECS:
            cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "douma":
        from characters.douma import animation, COMBO_SPECS
        for slot in COMBO_SPECS:
            cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "kokushibo":
        from characters.kokushibo import animation, COMBO_SPECS
        for slot in COMBO_SPECS:
            cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "yoriichi":
        from characters.yoriichi import animation, COMBO_SPECS
        for slot in COMBO_SPECS:
            cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "obanai":
        from characters.obanai import animation, COMBO_SPECS
        for slot in COMBO_SPECS:
            cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "sanemi":
        from characters.sanemi import animation, COMBO_SPECS
        for slot in COMBO_SPECS:
            cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "gyomei":
        from characters.gyomei import animation, COMBO_SPECS
        for slot in COMBO_SPECS:
            cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "mitsuri":
        from characters.mitsuri import animation, COMBO_SPECS
        for slot in COMBO_SPECS:
            cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "tokito":
        from characters.tokito import animation, COMBO_SPECS
        for slot in COMBO_SPECS:
            if slot in cd.moves:
                cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    if char_id == "uzui":
        from characters.uzui import animation, COMBO_SPECS
        for slot in COMBO_SPECS:
            if slot in cd.moves:
                cd.poses[slot] = [animation(slot,u,cd.moves[slot]) for u in (0,1/3,.55,1)]
    # A skin uses the same full kit as its base, including neutral chains.
    # Keep distinct render/cache IDs and the separately requested passive chance.
    from .roster import SKIN_BASE
    base_id=SKIN_BASE.get(char_id,char_id)
    if base_id!=char_id and base_id!="bills":
        base=load_character(base_id)
        cd.moves=base.moves
        cd.poses=base.poses
        cd.max_health=base.max_health//2
    if char_id == "naruto_adulto":
        from characters.naruto_adulto import upgrade
        cd = upgrade(cd)
    # Duas barras de vida completas: cada uma vale a vida original do lutador.
    cd.max_health *= 3 if char_id == "kakuzu" else 2
    from combo_flow import finish
    cd = finish(cd)
    if char_id == 'luffy_pts' and cd.rig.get('pts_form'):
        for move in cd.moves.values():
            move.damage=round(move.damage*1.25)
            if move.slot.startswith('combo_'):
                move.recovery=max(5,round(move.recovery*.75))
    return cd


def playable_ids():
    return [e.id for e in ROSTER if is_playable(e.id)]

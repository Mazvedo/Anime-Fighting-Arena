"""Neutral J/K chains: one new action per tap, unique animation per step.
Directional normals and all original special slots remain unchanged.
"""
from attacks import AttackData
from combo_profiles import PROFILES as INDIVIDUAL, ALIASES, LABELS

PREFIX = 'combo_'
LENGTHS = {'lp': 4, 'lk': 3}

# Each animation is a stylized 2D rig pose, not a simulation of real combat.
POSES = {
    'jab': ('Toque rápido', dict(lean=13, arm_f=(92, 88), arm_b=(35, 145)), 60),
    'cross': ('Golpe cruzado', dict(lean=23, arm_b=(94, 90), arm_f=(28, 145), hip=(5,0)), 58),
    'hook': ('Gancho', dict(lean=16, arm_f=(65, 146), arm_b=(25, 130)), 70),
    'upper': ('Golpe ascendente', dict(lean=8, arm_b=(120, 164), arm_f=(35,125)), 76),
    'elbow': ('Impacto curto', dict(lean=27, arm_f=(94, 175), arm_b=(22,130)), 65),
    'palm': ('Palma', dict(lean=16, arm_f=(100, 91), arm_b=(35,120), fist_f=3.0), 64),
    'kick': ('Chute lateral', dict(lean=-15, leg_f=(88,90), leg_b=(-14,-6), arm_f=(44,110)), 48),
    'highkick': ('Chute alto', dict(lean=-22, leg_f=(128,122), leg_b=(-12,-5)), 68),
    'backkick': ('Chute alternado', dict(lean=-17, leg_b=(99,94), leg_f=(8,4), arm_b=(-55,30)), 50),
    'sweep': ('Varredura', dict(lean=33, hip=(3,9), leg_f=(76,76), leg_b=(-29,-8)), 35),
    'knee': ('Impacto de joelho', dict(lean=12, leg_f=(112,8), arm_f=(68,110), arm_b=(43,130)), 56),
    'slam': ('Impacto descendente', dict(lean=37, arm_f=(56,46), arm_b=(58,42), hip=(5,3)), 57),
    'slash': ('Corte horizontal', dict(lean=15, arm_f=(92,85), sword_angle=8, sword_angle_f=10, sword_angle_b=-27, sword_angle_m=0), 65),
    'riseslash': ('Corte ascendente', dict(lean=9, arm_b=(120,143), arm_f=(105,123), sword_angle=-62, sword_angle_f=-55, sword_angle_b=-45, sword_angle_m=-15), 80),
    'downslash': ('Corte descendente', dict(lean=26, arm_f=(66,54), arm_b=(70,65), sword_angle=45, sword_angle_f=38, sword_angle_b=25, sword_angle_m=10), 72),
    'thrust': ('Estocada', dict(lean=22, arm_f=(95,90), sword_angle=0, sword_angle_f=0, sword_angle_b=-20, sword_angle_m=0), 61),
}
PROFILES = {
    'martial': (('jab','cross','kick','palm'), ('knee','highkick','slam')),
    'power': (('palm','cross','elbow','kick'), ('cross','slam','upper')),
    'quick': (('jab','kick','cross','sweep'), ('elbow','highkick','upper')),
    'boxer': (('jab','cross','hook','upper'), ('hook','cross','upper')),
    'kicker': (('kick','backkick','knee','highkick'), ('sweep','backkick','highkick')),
    'sword': (('slash','thrust','riseslash','downslash'), ('downslash','riseslash','slash')),
    'rubber': (('jab','backkick','cross','kick'), ('cross','highkick','palm')),
    'stand': (('jab','cross','kick','hook'), ('cross','kick','upper')),
    'rapier': (('thrust','slash','riseslash','downslash'), ('downslash','thrust','slash')),
    'energy': (('palm','kick','cross','upper'), ('palm','highkick','slam')),
}
GROUPS = {
    'boxer': {'ippo','adam'},
    'kicker': {'sanji'},
    'sword': {'zoro','ichigo','ichigo_tybw','aizen','aizen_tybw','byakuya','rukia','whitebeard','sasuke'},
    'rapier': {'polnareff'},
    'stand': {'gappy','jolyne','johnny','giorno','jotaro','josuke','dio','pucci','pucci_lua_nova'},
    'rubber': {'luffy','luffy_gear4','luffy_snakeman','luffy_gear5'},
    'quick': {'minato','obito','tobi','killua','naruto','naruto_kid','sasuke_kid','sasuke_cs2','itachi','megumi','mui_goku','hit','yuji','kid_buu','gon'},
    'power': {'broly','saitama','orange_piccolo','super_buu','gohan_beast','piccolo','mystic_gohan','sukuna'},
    'energy': {'uryu','todoroki','gojo','zamasu','goku_black','ulquiorra','final_form_frieza','golden_frieza'},
}

def parse(slot):
    if not slot.startswith(PREFIX):
        return None
    _, btn, step = slot.split('_')
    return btn, int(step)


def slot_for(btn, current=None):
    """Continue only the current chain; J -> K is a one-way branch."""
    if btn not in LENGTHS:
        return None
    if current:
        old, index = current
        if old == btn:
            if index >= LENGTHS[btn]:
                return None
            return f'combo_{btn}_{index+1}'
        if old == 'lk' or index >= LENGTHS[old]:
            return None
    return f'combo_{btn}_1'


def _style(data):
    if data.rig.get('vasto_lorde') or data.rig.get('vasto_lorde_attire'):
        return 'power'
    return next((style for style, ids in GROUPS.items() if data.id in ids), 'martial')


def _poses(data, kind, style, heavy):
    name, strike, height = POSES[kind]
    strike = dict(strike)
    kick = kind in ('kick','backkick','highkick','sweep','knee')
    blade = style in ('sword','rapier','staff')
    arm = 'arm_b' if kind in ('cross','upper') else 'arm_f'
    prep = dict(lean=-9 if heavy else 2, arm_f=(38,135), arm_b=(-20,105), leg_f=(24,5), leg_b=(-26,-8))
    if kick:
        leg = 'leg_b' if kind == 'backkick' else 'leg_f'
        prep[leg] = (65,-24)
    else:
        prep[arm] = (-48,125) if heavy else (18,130)
    if blade:
        for key in ('sword_angle','sword_angle_f','sword_angle_b','sword_angle_m'):
            prep[key] = -105 if kind != 'riseslash' else 60
    if style == 'rubber' and not kind in ('palm','slam'):
        stretch = 'stretch_lb' if kind == 'backkick' else 'stretch_lf' if kick else 'stretch_b' if arm == 'arm_b' else 'stretch_f'
        strike[stretch] = 2.0 if heavy else 1.55
        prep[stretch] = 0.92
    if style in ('stand','rapier'):
        prefix = 'sc' if style == 'rapier' else 'ws' if data.id.startswith('pucci') else 'sp'
        flag = prefix + ('_slash' if style == 'rapier' and kind != 'thrust' else '_kick' if kick else '_punch')
        ext = prefix + ('_kick_ext' if kick and prefix in ('sp','ws') else '_ext')
        prep.update({flag:True,ext:6.0,prefix+'_hover_x':24.0,prefix+'_hover_y':-18.0})
        strike.update({flag:True,ext:30.0 if heavy else 23.0,prefix+'_hover_x':36.0,prefix+'_hover_y':-10.0 if kick else -16.0})
        if style == 'rapier':
            prep['sc_sword_angle'] = -70.0
            strike['sc_sword_angle'] = float(strike.get('sword_angle',0))
            strike['sc_slash_deg'] = float(strike.get('sword_angle',0))
        # The Stand, rather than the human, performs the hit.
        for p in (prep,strike):
            p.update(arm_f=(5,18),arm_b=(-8,12),leg_f=(21,4),leg_b=(-24,-8))
    if style == 'kicker':
        for p in (prep,strike):
            p.update(arm_f=(4,16),arm_b=(-12,8))
    if style == 'energy' and kind == 'palm':
        strike['fist_f'] = 4.5
    recover = dict(prep, lean=5, arm_f=(32,120), arm_b=(-5,85), leg_f=(22,3),leg_b=(-24,-10))
    # 4 keys: preparation, contact, hold, recovery. Keep extra attributes present for interpolation.
    for key, val in strike.items():
        if key not in prep:
            prep[key] = val if isinstance(val,bool) else (1.0 if key.startswith('stretch') else val)
        if key not in recover:
            recover[key] = prep[key]
    return [prep, strike, dict(strike), recover], name, height


def signature_poses(data, poses, action, kind, style, step, heavy):
    """Distinct windup, anticipation, contact and recovery using the existing rig.
    Values are sprite-animation parameters only; no new game mechanics are added.
    """
    char = data.id
    prep, hit, hold, recover = [dict(p) for p in poses]
    # Explicit action-dependent animation changes. Distinguish repeated base poses.
    kick = kind in ('kick','backkick','highkick','sweep','knee')
    if action in ('dodge','dodgejab','dodgekick','dodgeblade'):
        prep.update(lean=-23, hip=(-7,2), head=(-3,0))
        hit.update(hip=(5,-1), lean=8)
    if action.startswith('flash'):
        prep.update(hip=(-5,1), lean=3)
        hit.update(hip=(10,0), lean=28)
    if action in ('spin','crosskick','riseflip'):
        prep.update(lean=-19, hip=(-3,1), arm_f=(8,90), arm_b=(-28,50))
        hit.update(lean=-27 if action=='spin' else -12, hip=(5,0), leg_f=(119,104) if action!='crosskick' else (96,82))
    if action == 'step':
        prep.update(hip=(-4,2), lean=3)
        hit.update(hip=(9,0), lean=23, arm_f=(96,90), fist_f=3.0)
    if action in ('stepkick','bouncekick'):
        prep['hip']=(-4,2); hit['hip']=(9,-2 if action=='bouncekick' else 1)
    if action in ('bodyhook','dempsey','liver'):
        prep.update(lean=-17 if action=='dempsey' else 19,hip=(-5,6))
        hit.update(lean=27 if action=='dempsey' else 14,hip=(5,4),arm_f=(78,147))
        if action=='liver':hit.update(arm_b=(85,145),arm_f=(28,120))
    if action in ('claw','finger','palm','gravity','frogpalm','nenpalm','shadowpalm','palmslash'):
        hit['fist_f']=3.1 if action!='claw' else 4.4
    if action in ('casual','casualkick'):
        prep.update(lean=1,hip=(0,0)); hit.update(lean=3,hip=(1,0))
    # Anime-specific native render flags, applied to contact frames only.
    fx={}
    if char=='minato': fx.update(minato_fx='slash' if action in ('kunai','kunaisweep','riseslash') else 'flash' if action.startswith('flash') else 'none',minato_power=0.85)
    if char=='kakashi' and action in ('kunai','lightningjab'):fx['kakashi_cut']=True
    if char=='sasuke_kid' and action=='kunai':fx.update(kunai_len=17.0,kunai_angle=0.0)
    if char in ('sasuke','zoro','ichigo','ichigo_tybw','rukia','byakuya','aizen','aizen_tybw') and kind in ('slash','riseslash','downslash','thrust'):
        original = data.poses.get('lp',[])
        lengths=[p.get('sword_len',0) for p in original]
        fx.update(sword_len=max([23.0]+lengths), sword_slash_arc=tuple(data.accent), slash_radius=31.0,slash_dir_deg=float(hit.get('sword_angle',0)))
    if char in ('whis','vados'):
        prep['staff_angle']=-110.0; hit['staff_angle']=float({'stafftap':0,'staffspin':-65,'stafffall':40}.get(action,-75))
    if char=='whitebeard':
        prep['bisento_angle']=-115.0;hit['bisento_angle']=float(hit.get('sword_angle',0));
        if action=='quake':fx['gura_bubble']=11.0
    if char in ('final_form_frieza','golden_frieza') and action.startswith('tail'):
        prep['frieza_tail_swing']=-30.0;fx['frieza_tail_swing']=65.0 if action=='tail' else -75.0
    if char=='super_buu' and action.startswith('stretch'):fx['majin_stretch_f']=1.7
    if char in ('goku_black','zamasu') and kind in ('slash','riseslash','downslash','thrust'):
        pref='goku_black' if char=='goku_black' else 'zamasu';fx.update({pref+'_ki_blade':True,pref+'_blade_ang':float(hit.get('sword_angle',0)),pref+'_blade_len':28.0})
    if char.startswith('vegetto') and action=='blade':fx.update(vegetto_spirit_sword=True,vegetto_sword_len=30.0,vegetto_sword_angle=12.0)
    if char=='luffy':fx['luffy_buso_leg' if kick else 'luffy_buso_arm']=True
    if char=='luffy_gear4' and action.startswith('kong'):
        hit['fist_f']=6.5;hit['stretch_f']=1.35
    if char=='luffy_snakeman' and action.startswith('snake'):
        fx.update(sn_arm_reach=46.0+step*6.0,sn_arm_curves=float(1+step%3),sn_arm_amp=9.0+step*2,sn_arm_y_off=float((step-2)*6))
    if char=='luffy_gear5' and action.startswith(('stretch','bounce')):hit['stretch_lf' if kick else 'stretch_f']=2.25
    if char=='uryu' and action.startswith('bow'):fx['uryu_bow']=True
    if char=='sanji' and action=='flamekick':fx.update(sanji_diable_flame=True)
    if char=='killua' and action.startswith(('lightning','flash')):fx['killua_lightning']=8.0
    if char=='gon' and action.startswith('nen'):fx['nen_fist']=7.0
    if char=='megumi' and action.startswith('shadow'):fx['megumi_shadow_hand']=True
    if char=='deku' and action in ('flashjab','smashpalm','smashkick'):fx['deku_cowling']=True
    if char=='todoroki':
        if action.startswith('flame'):fx['td_fire_foot' if kick else 'td_fire_hand']=True
        if action.startswith('frost'):fx['td_ice_foot' if kick else 'td_ice_hand']=True
    if char=='hit' and action in ('flashjab','dodgejab','dodgekick'):fx['hit_purple_trail']=True
    if char=='itachi' and action.startswith('dodge'):fx['itachi_sharingan']=True
    if char=='ippo' and action=='dempsey':fx['ippo_pendulum_arc']=True
    if style in ('stand','rapier') and action=='standrush':
        if char=='polnareff':fx['sc_multi_thrust']=True
        elif char in ('jotaro','josuke','dio'):fx['ora_barrage']=True
    # Keep pose fields present on both sides of the interpolation. For effects,
    # choose false/zero only when supported; numerical angle/length values are safe.
    for key,val in fx.items():
        neutral=False if isinstance(val,bool) else 0.0 if isinstance(val,(int,float)) else False
        prep.setdefault(key,neutral);recover.setdefault(key,neutral);hit[key]=val
    # Four keys match phase_u's startup/contact/recovery mapping. The second
    # contact pose is a follow-through, rather than a repeated static image.
    hold=dict(hit)
    hold['lean']=hit.get('lean',0)*0.72
    hold['hip']=(hit.get('hip',(0,0))[0]+(2 if heavy else 1),hit.get('hip',(0,0))[1])
    # Individual forms have slightly different anticipation and silhouettes.
    if char.startswith(('goku','gogeta','vegetto','vegeta')) or char in ('base_goku','base_vegeta','god_goku','god_vegeta','ssj3_goku','mui_goku'):
        prep['lean'] += {'goku_blue':4,'vegeta_blue':7,'gogeta_blue':-4,'vegetto_blue':-7,'gogeta_ssj4':10,'mui_goku':-8,'god_goku':-5,'god_vegeta':5,'ssj3_goku':8}.get(char,0)
    prep['hip']=(prep.get('hip',(0,0))[0]-step*0.7,prep.get('hip',(0,0))[1])
    hold['lean']+=step*0.8
    # Include metadata for a separate, small animated VFX layer, not collision logic.
    for p in (prep,hit,hold,recover):
        p['combo_visual']=action; p['combo_step']=float(step); p['combo_heavy']=bool(heavy)
    return [prep,hit,hold,recover]


def install(data):
    """Install after canon scaling; never alter original attacks or special damage."""
    # Keep authored native chains instead of replacing them with generic templates.
    if all(f'combo_{btn}_{i}' in data.moves and f'combo_{btn}_{i}' in data.poses for btn,n in LENGTHS.items() for i in range(1,n+1)):
        from ki import apply_costs
        return apply_costs(data)
    style, theme, j, k = INDIVIDUAL.get(data.id, (_style(data), data.name, '', ''))
    light, heavy = (j.split(), k.split()) if j else PROFILES[style]
    if data.rig.get('vasto_lorde') or data.rig.get('vasto_lorde_attire'):
        style, theme = 'power', 'Vasto Lorde'
        light, heavy = ('claw','hook','cross','slam'), ('sweep','upper','slam')
    for btn, seq in (('lp',light),('lk',heavy)):
        base = data.moves.get(btn) or data.moves.get('lp')
        if base is None:
            continue
        is_heavy = btn == 'lk'
        light_base = max(12, min(150, data.moves.get('lp',base).damage or 30))
        damage_base = max(light_base, min(180, base.damage or light_base)) if is_heavy else light_base
        for i, action in enumerate(seq,1):
            kind = ALIASES.get(action, action)
            last = i == len(seq)
            slot = f'combo_{btn}_{i}'
            poses, name, height = _poses(data,kind,style,is_heavy)
            poses = signature_poses(data, poses, action, kind, style, i, is_heavy)
            name = LABELS.get(action, name)
            reach = 58 if style in ('sword','stand','rapier') else 54 if style=='rubber' else 40
            if is_heavy: reach += 8
            startup = (7 if is_heavy else 4) + (2 if last else 0)
            cancels = ('hv','sp','sk','ult') if last else ((btn,'lk','hv','sp','sk','ult') if btn=='lp' else (btn,'hv','sp','sk','ult'))
            data.moves[slot] = AttackData(name=f'{theme} {i}: {name}', slot=slot,
                startup=startup,active=5,recovery=(17 if is_heavy else 12) if last else 8,
                damage=round(damage_base*(1.45 if is_heavy else 0.83)*(1.3 if last else 1.0)),
                hitbox=(8,height,reach,28),level='mid', hitstun=(26 if is_heavy else 20),blockstun=14 if is_heavy else 10,
                knockback=(215 if is_heavy else 145) if last else 32,block_knockback=65 if last else 26,
                hitstop=9 if is_heavy and last else 6 if is_heavy else 4,
                launch=(150,220) if is_heavy and last else None, knockdown=is_heavy and last,
                cancels=tuple(dict.fromkeys(cancels)),max_repeat=1,move_vx=105 if is_heavy else 90,move_window=(0,startup+4),
                spark='heavy' if is_heavy and last else 'medium' if is_heavy or last else 'light',shake=.55 if is_heavy and last else .15 if is_heavy else 0)
            data.poses[slot] = poses
    from ki import apply_costs
    return apply_costs(data)

"""Hinata Shoyo (Haikyuu!!): agile volleyball fighter with Kageyama assist choreography."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from stand_motion import smooth

SLOTS = 'lp lk hv sp sk ult f_lp f_lk f_hv f_sp f_sk f_ult cr_lp cr_lk cr_hv cr_sp cr_sk cr_ult air_lp air_lk air_hv air_d_hv air_sp air_sk air_ult air_d_lp air_d_lk air_d_sp air_d_sk air_d_ult throw sp_ult sk_ult hv_ult air_sp_ult air_sk_ult air_hv_ult combo_lp_1 combo_lp_2 combo_lp_3 combo_lp_4 combo_lk_1 combo_lk_2 combo_lk_3'.split()
ALIASES = {'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
ROWS = [
 ('lp','Toque rápido','jab',1),('lk','Chute curto','kick',1),('hv','Sequência relâmpago','rush',4),('sp','Ataque rápido','quick',4),('sk','Rolling save','dive',3),('ult','Salto máximo','spike',10),
 ('f_lp','Tapinha em avanço','dash',1),('f_lk','Joelhada em avanço','kick',1),('f_hv','Finta veloz','rush',5),('f_sp','Quick com Kageyama','quick',6),('f_sk','Deslize salvador','dive',4),('f_ult','Freak quick','freak',12),
 ('cr_lp','Toque baixo','jab',1),('cr_lk','Rasteira curta','sweep',1),('cr_hv','Upper de impulso','rise',3),('cr_sp','Levantamento rasteiro','set',3),('cr_sk','Recepção de emergência','dive',4),('cr_ult','Bola de cobertura','spike',8),
 ('air_lp','Toque aéreo','jab',1),('air_lk','Chute aéreo','kick',1),('air_hv','Cortada descendente','spike',4),('air_d_hv','Mergulho do corvo','dive',4),('air_sp','Cortada no ar','quick',5),('air_sk','Salvamento giratório','dive',4),('air_ult','Boom jump spike','spike',12),
 ('air_d_lp','Tapa diagonal','jab',1),('air_d_lk','Joelhada diagonal','kick',1),('air_d_sp','Cortada diagonal','spike',5),('air_d_sk','Recepção diagonal','dive',4),('air_d_ult','Meteor spike','spike',11),('throw','Empurrão de rede','throw',1),
 ('sp_ult','Minus tempo','freak',14),('sk_ult','Bloco duplo','block',12),('hv_ult','Sequência Karasuno','barrage',33),('air_sp_ult','Quick aéreo duplo','freak',14),('air_sk_ult','Rolling thunder','dive',12),('air_hv_ult','Decoy strike','decoy',10),
 ('combo_lp_1','Tapinha um','jab',1),('combo_lp_2','Tapinha dois','cross',1),('combo_lp_3','Toque cruzado','rush',1),('combo_lp_4','Fechada rápida','dash',1),('combo_lk_1','Chute curto','kick',1),('combo_lk_2','Chute alto','rise',1),('combo_lk_3','Fechada descendente','spike',1),
]
TABLE = {r[0]:r[1:] for r in ROWS}
KINDS = {slot:kind for slot,_,kind,_ in ROWS}
HITS = {slot:h for slot,_,_,h in ROWS}
PROJ = {
    'set': dict(interval=8,size=(30,34),speed=280,color=((255,247,220),(92,149,255))),
    'quick': dict(interval=6,size=(38,38),speed=520,color=((255,248,225),(118,172,255))),
    'spike': dict(interval=6,size=(42,42),speed=620,color=((255,251,236),(255,170,66))),
    'freak': dict(interval=5,size=(44,44),speed=720,color=((255,251,236),(255,147,55))),
    'block': dict(interval=7,size=(150,118),speed=0,color=((245,248,255),(140,185,255))),
    'barrage': dict(interval=5,size=(180,140),speed=0,color=((255,247,228),(255,156,65))),
    'decoy': dict(interval=6,size=(155,130),speed=360,color=((245,247,255),(255,166,70))),
}
BASE = dict(lean=5, hip=(0,0), head=(0,0), arm_f=(34,138), arm_b=(-23,92), leg_f=(22,-8), leg_b=(-26,-10), ground=True)


def spec(slot):
    return TABLE.get(ALIASES.get(slot, slot), ('Golpe', 'jab', 1))


def pose_at(slot,u,m):
    from sprites import full,lerp_pose
    slot=ALIASES.get(slot,slot);_,kind,hits=spec(slot);u=max(0,min(1,u))
    air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d')
    idle=dict(BASE,ground=not air)
    ready=dict(idle,lean=22,hip=(0,4),arm_f=(-32,50),arm_b=(-45,42),leg_f=(46,-32),leg_b=(-31,-18))
    reach=dict(idle,lean=-10,arm_f=(145,165),arm_b=(110,151),leg_f=(25,-16),leg_b=(-28,-13))
    hit=dict(idle,lean=27,arm_f=(95,72),arm_b=(-30,35),leg_f=(43,-7),leg_b=(-40,-15))
    land=dict(idle,lean=18,hip=(0,6),arm_f=(40,90),arm_b=(-22,72),leg_f=(52,-35),leg_b=(-36,-21))
    if kind in ('quick','freak','spike','barrage','decoy'):
        # Approach, arm swing overhead, contact, then bent-knee landing.
        reach.update(lean=-15,arm_f=(-145,175),arm_b=(145,164),leg_f=(40,-55),leg_b=(-24,-45))
        hit.update(lean=31,arm_f=(135,70),arm_b=(23,45),leg_f=(40,-25),leg_b=(-40,-30))
    elif kind=='set':
        ready.update(lean=8,arm_f=(70,145),arm_b=(55,148));reach.update(arm_f=(132,169),arm_b=(112,165));hit=dict(reach,lean=-5)
    elif kind=='block':
        reach.update(arm_f=(165,175),arm_b=(155,170));hit=dict(reach,lean=0)
    elif kind in ('dive','sweep'):
        ready.update(lean=25,hip=(0,7));reach.update(lean=65,arm_f=(105,105),arm_b=(95,100),leg_f=(65,-22),leg_b=(-68,-52));hit=dict(reach,lean=79,arm_f=(100,90),arm_b=(95,90),leg_f=(-60,-65),leg_b=(-70,-70));land.update(lean=45,hip=(0,9))
    elif kind=='kick':
        reach.update(lean=-13,leg_f=(65,-35),arm_f=(22,110));hit.update(lean=-18,leg_f=(91,92),arm_f=(30,130))
    elif kind=='rise':
        hit.update(lean=-10,arm_f=(145,166),leg_f=(42,-21))
    elif kind=='cross':hit.update(arm_b=(94,90),arm_f=(24,128))
    elif kind=='throw':hit.update(arm_f=(88,93),arm_b=(79,103))
    else:reach.update(lean=12,arm_f=(48,142),arm_b=(-21,65));hit.update(arm_f=(94,89),arm_b=(-26,80))
    keys=[(0,idle),(.14,ready),(.26,reach),(.36,hit),(.61,hit),(.78,land),(1,idle)]
    for (a,p),(b,q) in zip(keys,keys[1:]):
        if u<=b:
            z=smooth((u-a)/(b-a));v=lerp_pose(full(p),full(q),z);break
    else:v=full(idle)
    if kind=='rush' and .33<=u<=.66:
        w=math.sin((u-.33)/.33*hits*math.tau);v.update(lean=21+w*4,arm_f=(78+20*w,92),arm_b=(60-35*w,105))
    if kind=='barrage' and .36<u<.66:
        w=math.sin((u-.36)/.30*hits*math.tau);v.update(lean=14+w*13,arm_f=(95+30*w,91+40*w),arm_b=(55-40*w,110))
    if kind in PROJ or kind=='dive':v['volley_open']=.08<u<.84
    if low:v.update(hip=(2,8),leg_f=(62,-36),leg_b=(34,-56))
    if air:v.update(ground=False,leg_f=(46,-31),leg_b=(-28,-44))
    # One opaque ball during anticipation, disappears on the projectile release.
    if kind in PROJ and .08<u<1/3 and kind not in ('block','barrage'):
        if kind in ('quick','freak','set','decoy'):
            z=max(0,min(1,(u-.08)/(1/3-.08)));v['volley_arc']=(-48+78*z,-83-22*math.sin(math.pi*z)+34*z)
        elif u>.20:v.update(ball_size=6.5,ball_hand='front',ball_offset=(4,-8))
    if not air and not low and kind in ('quick','freak','spike','block') and .15<u<.78:
        v['hinata_lift']=15*math.sin(math.pi*(u-.15)/.63)
    if kind in ('quick','freak','set','barrage','block','decoy') and .025<u<.93:
        v.update(kageyama_mode={'barrage':'rush','decoy':'decoy','block':'block'}.get(kind,'set'),kageyama_phase=min(1,(u-.025)*2.7) if u<.34 else .85+.15*(u-.34)/.59)
    v.update(hinata_kind=kind,hinata_phase=u)
    return full(v)


def build():
    moves, poses = {}, {}
    for slot, (name, kind, hits) in TABLE.items():
        air = slot.startswith('air')
        low = slot.startswith('cr') or slot.startswith('air_d')
        sup = 'ult' in slot
        combo = slot.startswith('combo')
        last = slot in ('combo_lp_4','combo_lk_3')
        level = 'overhead' if air else 'low' if low else 'mid'
        gap = 6 if hits > 1 else 0
        reach = 118 if kind in ('rush','dash','dive') else 100
        start = 8 if combo else 18 if sup else 6 if kind in ('jab','kick') else 10
        active = (hits-1)*gap+5 if hits > 1 else 5
        damage = 34 if hits > 1 else 42
        if kind in ('spike','freak','quick'): damage = 28 if hits > 1 else 56
        if kind == 'throw':
            m = AttackData(name, 5, 2, 40, damage=115, is_throw=True, throw_range=42, throw_release=16, launch=(230,250), spark='heavy')
        else:
            m = AttackData(name, start, active, 18 if sup else 11,
                damage=damage,
                hitbox=(-8, 84 if not low else 54, reach, 80 if not low else 52),
                level=level, hitstun=22, blockstun=13,
                knockback=34 if combo and not last else 170,
                block_knockback=9 if hits > 1 else 38, hitstop=0 if hits > 1 else 4,
                rehit=gap, move_vx=820 if kind in ('dash','rush') else 350 if kind == 'dive' else 0,
                move_window=(1, start) if kind in ('dash','rush','dive') else None,
                launch=(240,160) if sup or kind in ('rise','spike') else None,
                knockdown=sup or kind in ('spike','dive'), hover_air=air,
                shake=.55 if sup else .25, spark='ultimate' if sup else 'heavy' if hits > 1 or last else 'medium',
                scaling_floor=.58, cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ())
        if kind in PROJ and not combo:
            cfg = PROJ[kind]
            life = (hits-1) * cfg['interval'] + 6
            start_p = 42 if kind in ('barrage','block','freak') else 34 if sup else 18
            pd = ProjectileData(
                f'haikyuu:{kind}:{slot}', 68 if sup else 58, cfg['speed'], cfg['size'], (27, 49),
                lifetime=life + (80 if cfg['speed'] else 0), power=8 if sup else 4,
                colors=cfg['color'], hitstun=max(24, cfg['interval'] + 12),
                blockstun=14, knockback=0 if hits > 1 else 155, block_knockback=0,
                hitstop=0, rehit=cfg['interval'] if hits > 1 else 0,
                launch=(260,170), knockdown=True, scaling_floor=.58, spark='heavy', level=level)
            m = AttackData(name, start_p, 1, life + 32, projectile=pd, projectile_frame=start_p, hover_air=air, spark='ultimate' if sup else 'heavy')
        moves[slot] = m
        poses[slot] = [pose_at(slot, u, m) for u in (0,.16,.32,.48,.64,.82,1)]
    for dst, src in ALIASES.items():
        moves[dst] = replace(moves[src])
        poses[dst] = poses[src]
    poses['idle'] = [dict(BASE, hip=(0, .8*math.sin(i*math.tau/8)), arm_f=(34+1.5*math.sin(i*math.tau/8),138), head=(0,.4*math.sin(i*math.tau/8))) for i in range(8)]
    poses['intro'] = [dict(BASE, arm_f=(12,146), arm_b=(-6,98), ball_size=6.5,  ball_hand='back'), dict(BASE, arm_f=(56,145), arm_b=(20,95), ball_size=6.8,  ball_hand='back', kageyama_mode='set', kageyama_phase=.3), dict(BASE)]
    poses['win'] = [dict(BASE, lean=-4, arm_f=(18,42), arm_b=(68,150)), dict(BASE, lean=-4, arm_f=(18,42), arm_b=(74,152))]
    rig = dict(
        hinata_shoyo_sprite=True, char_id='hinata_shoyo', tz_style_finish=True,
        skin=(239,201,169), hair=(242,132,44), eye=(112,72,48),
        jersey=(30,36,56), jersey_alt=(244,136,38), shorts=(28,33,51),
        knee=(35,37,44), shoe=(245,245,245), sole=(198,62,48), aura=(255,146,52),
        scale=1.02, canvas_w=240)
    return CharacterData(id='hinata_shoyo', name='Hinata Shoyo', anime='Haikyuu!!', title='Pequeno Gigante', accent=(255,146,52), max_health=2450, walk_speed=178, back_speed=144, dash_speed=505, jump_velocity=580, stand_h=76, crouch_h=48, air_h=58, moves=moves, rig=rig, poses=poses)

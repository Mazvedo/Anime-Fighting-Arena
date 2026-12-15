"""Naruto (1 cauda): forma feral inspirada no vídeo de referência.
Mantém a base do Naruto criança, mas com manto da Kurama, postura baixa
sobre quatro apoios e golpes mais agressivos."""
import math
from dataclasses import replace
from attacks import AttackData
from characters.base import CharacterData
from stand_motion import smooth

# Mantém o corpo-base do Naruto criança para o sprite ficar no mesmo estilo,
# adicionando apenas as características do manto de 1 cauda.
BASE = dict(
    lean=7,
    hip=(0, 0),
    head=(0, 0),
    arm_f=(40, 128),
    arm_b=(-22, 100),
    leg_f=(24, -8),
    leg_b=(-28, -10),
    ground=True,
    n1_tail=1.0,
)

ROWS = [
    ('lp','Garra rápida','claw',1,0),('lk','Coice bestial','kick',1,0),('hv','Investida da raposa','pounce',3,7),('sp','Garra de chakra','claw',5,5),('sk','Rajada carmesim','blast',6,4),('ult','Golpe do manto','howl',8,4),
    ('f_lp','Arranhão em avanço','claw',1,0),('f_lk','Bote baixo','kick',2,6),('f_hv','Corrida da Kurama','pounce',5,6),('f_sp','Garra feroz','claw',7,4),('f_sk','Disparo carmesim','blast',8,4),('f_ult','Rugido feroz','howl',10,4),
    ('cr_lp','Garra baixa','claw',1,0),('cr_lk','Rasteira bestial','kick',1,0),('cr_hv','Salto da raposa','pounce',3,7),('cr_sp','Garra de chakra baixa','claw',4,5),('cr_sk','Rajada baixa','blast',5,4),('cr_ult','Erupção baixa','howl',8,4),
    ('air_lp','Garra aérea','claw',1,0),('air_lk','Chute aéreo','kick',1,0),('air_hv','Mergulho da raposa','pounce',2,6),('air_d_hv','Queda feroz','pounce',3,6),('air_sp','Garra aérea de chakra','claw',4,5),('air_sk','Rajada aérea','blast',5,4),('air_ult','Explosão aérea','howl',8,4),
    ('air_d_lp','Garra diagonal','claw',1,0),('air_d_lk','Coice descendente','kick',1,0),('air_d_sp','Garra diagonal de chakra','claw',4,5),('air_d_sk','Rajada diagonal','blast',5,4),('air_d_ult','Explosão diagonal','howl',8,4),('throw','Arremesso selvagem','pounce',2,8),
    ('sp_ult','Manto da Raposa: frenesi de 56 hits','frenzy',56,1),('sk_ult','Erupção carmesim','pillar',15,12),('hv_ult','Combo feroz','pounce',12,4),('air_sp_ult','Frenesi aéreo','frenzy',36,2),('air_sk_ult','Rajada aérea carmesim','blast',14,3),('air_hv_ult','Mergulho da raposa','pounce',10,4)
]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBOS={
    'combo_lp_1':('Garra curta','claw',1,0),
    'combo_lp_2':('Garra cruzada','claw',1,0),
    'combo_lp_3':('Bote da raposa','pounce',1,0),
    'combo_lp_4':('Corte do manto','claw',1,0),
    'combo_lk_1':('Coice lateral','kick',1,0),
    'combo_lk_2':('Chute reverso','kick',1,0),
    'combo_lk_3':('Patada ascendente','pounce',1,0),
}
TABLE={s:(n,k,h,g) for s,n,k,h,g in ROWS}

def spec(slot):
    return COMBOS.get(slot) or TABLE[ALIASES.get(slot, slot)]

def mix(a,b,t):
    out={}
    for key,val in a.items():
        other=b.get(key,val)
        if isinstance(val, tuple):
            out[key]=tuple(x+(y-x)*t for x,y in zip(val,other))
        elif isinstance(val,(int,float)) and not isinstance(val,bool):
            out[key]=val+(other-val)*t
        else:
            out[key]=other
    for key,val in b.items():
        out.setdefault(key,val)
    return out

def animation(slot,u,m):
    _, style, hits, gap = spec(slot)
    u=max(0.0,min(1.0,u))
    q=max(0.0,min(1.0,3*u-1))
    active=1/3 <= u < 2/3
    phase=q*max(1, getattr(m,'active',1))
    wave=math.sin(phase*math.tau/max(1,gap or 6))
    power=smooth(min(1.0,u*3,(1-u)*3))
    air=slot.startswith('air_') or slot=='d_air_hv'
    low=slot.startswith('cr_') or slot.startswith('air_d_')

    guard=dict(BASE)
    prep=dict(BASE, lean=16, hip=(0,10), head=(0,1), arm_f=(58,40), arm_b=(6,34), leg_f=(54,-48), leg_b=(-48,-50))
    hit=dict(BASE, lean=32, hip=(4,7), arm_f=(102,32), arm_b=(42,24), leg_f=(44,-18), leg_b=(-30,-36))

    if style=='kick':
        prep.update(lean=12, arm_f=(48,58), arm_b=(-4,42), leg_f=(72,-46), leg_b=(-38,-54))
        hit.update(lean=10, arm_f=(70,46), arm_b=(0,34), leg_f=(116,92), leg_b=(-16,-12))
    elif style=='pounce':
        prep.update(lean=30, hip=(-2,12), arm_f=(72,20), arm_b=(30,14), leg_f=(64,-56), leg_b=(-60,-56))
        hit.update(lean=46, hip=(8,4), arm_f=(112,18), arm_b=(88,18), leg_f=(70,-8), leg_b=(-48,-20))
    elif style in ('blast','pillar'):
        prep.update(lean=14, hip=(0,8), arm_f=(62,118), arm_b=(44,128), leg_f=(52,-30), leg_b=(-44,-36))
        hit.update(lean=26, hip=(5,6), arm_f=(94,78), arm_b=(84,88), leg_f=(48,-22), leg_b=(-36,-26))
    elif style=='howl':
        prep.update(lean=6, hip=(0,7), arm_f=(28,156), arm_b=(120,164), leg_f=(50,-26), leg_b=(-42,-32))
        hit.update(lean=18, hip=(2,6), arm_f=(42,168), arm_b=(128,170), leg_f=(44,-16), leg_b=(-36,-22))
    elif style=='frenzy':
        prep.update(lean=34, hip=(0,10), arm_f=(80,18), arm_b=(34,16), leg_f=(62,-54), leg_b=(-60,-56))
        hit.update(lean=56, hip=(12,2), arm_f=(122,8), arm_b=(98,12), leg_f=(86,8), leg_b=(-58,-18))

    if low:
        prep.update(hip=(-2,12), leg_f=(76,-54), leg_b=(-62,-58))
        hit.update(hip=(2,12), leg_f=(78,-44), leg_b=(-56,-42))
    if air:
        guard.update(ground=False, hip=(0,0), leg_f=(38,-26), leg_b=(-28,-34), arm_f=(76,52), arm_b=(28,44))
        prep.update(ground=False, hip=(0,-2), leg_f=(44,-22), leg_b=(-36,-32))
        hit.update(ground=False, hip=(6,-4), leg_f=(54,-6), leg_b=(-42,-16))
    if slot.startswith('f_'):
        guard.update(lean=30)
        prep.update(hip=(0,8)); hit.update(hip=(8,6))

    if u < 1/3:
        t = u*3
        p = mix(guard, prep, smooth(min(1.0, t*1.8))) if t < 0.58 else mix(prep, hit, smooth((t-0.58)/0.42))
    elif active:
        p = dict(hit)
        p['hip'] = (hit['hip'][0] + wave*2.5, hit['hip'][1])
        p['lean'] = hit['lean'] + wave*3.5
        if style in ('claw','frenzy'):
            if int(phase/max(1,gap or 4)) % 2 == 0:
                p['arm_f']=(104,26); p['arm_b']=(28,22)
            else:
                p['arm_f']=(72,18); p['arm_b']=(94,26)
        if style in ('blast','pillar'):
            p['arm_f']=(94,82); p['arm_b']=(84,90)
        if style=='howl':
            p['head']=(0,-1)
    else:
        p = mix(hit, guard, smooth((u-2/3)*3))

    if style=='frenzy':
        charging=dict(BASE,lean=-5,arm_f=(38,125),arm_b=(48,145),leg_f=(30,-14),leg_b=(-34,-12))
        casting=dict(BASE,lean=18,arm_f=(91,90),arm_b=(-25,75),leg_f=(36,-8),leg_b=(-38,-15))
        if u<.21:p=mix(BASE,charging,smooth(u/.1))
        elif u<1/3 and not air:p=crawl_pose((u-.21)*40)
        elif u<2/3:p=dict(casting,lean=18+1.8*math.sin(phase*.7),arm_f=(90+2*math.sin(phase*.5),90))
        else:p=mix(casting,BASE,smooth((u-2/3)*3))
        if air:p.update(ground=False,leg_f=(45,-28),leg_b=(-35,-42))
    if style=='pillar':
        casting=dict(BASE,lean=12,arm_f=(74,140),arm_b=(26,130),leg_f=(38,-22),leg_b=(-36,-18))
        p=mix(BASE,casting,smooth(min(1.,u*4,(1-u)*5)))
        if air:p['ground']=False
    p.update(n1_style=style,n1_u=u,n1_power=power,n1_phase=phase,n1_active=active,n1_tail=1.0+0.12*math.sin((u+phase*0.03)*math.tau))
    return p


def _ik(dx,dy,a,b,bend):
    dist=max(.01,min(a+b-.05,math.hypot(dx,dy)))
    theta=math.atan2(dx,dy)
    alpha=math.acos(max(-1.,min(1.,(a*a+dist*dist-b*b)/(2*a*dist))))
    angle=theta+bend*alpha
    return (math.degrees(angle),math.degrees(math.atan2(dist*math.sin(theta)-a*math.sin(angle),dist*math.cos(theta)-a*math.cos(angle))))


def crawl_pose(phase):
    # Ground contacts alternate diagonally. Swing limbs lift off the floor;
    # inverse kinematics keeps the original limb lengths and bends the joints.
    t=phase%1.; angle=math.tau*t; lean=72+3*math.sin(angle*2)
    rad=math.radians(lean); sx=21*math.sin(rad); sy=-21*math.cos(rad)
    floor=14.0+1.2*math.cos(angle*2)
    p=dict(BASE,lean=lean,hip=(0,0),head=(1,-5),n1_tail=1+.18*math.sin(angle-.9),n1_phase=t*24)
    def stride(v):
        v%=1.
        if v<.60:return 1-2*v/.60,0.
        q=(v-.60)/.40
        return -1+2*smooth(q),6*math.sin(math.pi*q)
    for key,shift in [('f',0.),('b',.5)]:
        k,lift=stride(t+shift)
        p['arm_'+key]=_ik(6+13*k,floor-sy-1-lift,13,12,-1)
        k,lift=stride(t+shift+.5)
        p['leg_'+key]=_ik(-15+15*k-(2 if key=='f' else -2),floor-3-lift,18,18,1)
    return p


def crawl_poses(n=24):
    return [crawl_pose(i/n) for i in range(n)]

def build():
    moves={}; poses={}
    for slot,name,style,hits,gap in ROWS:
        air=slot.startswith('air_')
        low=slot.startswith('cr_') or slot.startswith('air_d_')
        superm='ult' in slot
        cost=75 if slot.endswith(('sp_ult','sk_ult','hv_ult','air_sp_ult','air_sk_ult','air_hv_ult')) else 50 if superm else 25 if slot.endswith(('sp','sk')) else 0
        start=60 if style=='frenzy' and not air else 24 if style=='frenzy' else 30 if style=='pillar' else 18 if style in ('blast','howl') else 14 if style=='pounce' else 6
        active=(hits-1)*gap+1 if hits>1 else 5
        rec=26 if cost>=75 else 18 if style in ('blast','howl','pounce') else 11
        dmg=4 if hits>=56 else 10 if hits>=16 else 18 if hits>=8 else 28 if hits>1 else 50
        reach=136 if style in ('blast','howl','frenzy','pillar') else 100 if style=='pounce' else 78
        move_vx=950 if style=='frenzy' and not air else 420 if style=='pounce' and not air else 0
        move_window=(max(0,start-22),start) if style=='frenzy' and not air else (max(0,start-10),start+min(8,active//2)) if move_vx else None
        mv=AttackData(
            name,start,active,rec,
            damage=dmg,
            hitbox=(-14,80 if not low else 56,reach,88 if not low else 54),
            level='low' if low else 'overhead' if air else 'mid',
            hitstun=22,
            blockstun=14,
            knockback=300 if cost>=75 else 220 if style in ('blast','howl') else 165 if hits>1 else 110,
            block_knockback=10 if hits>1 else 50,
            hitstop=0 if hits>=36 else 1 if hits>1 else 5,
            rehit=gap if hits>1 else 0,
            move_vx=move_vx,
            move_window=move_window,
            launch=(420,260) if style=='frenzy' else (180,320) if style=='pillar' else (240,280) if style in ('pounce','howl') else (320,160) if style=='blast' else None,
            knockdown=style in ('pounce','blast','howl','frenzy','pillar'),
            hover_air=air,
            cost=cost,
            spark='ultimate' if cost>=75 else 'heavy' if hits>1 or cost else 'medium',
            shake=.5 if cost>=75 else .22 if hits>1 else .1,
            scaling_floor=.45 if cost>=75 else .58,
            cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else (),
        )
        moves[slot]=mv
        poses[slot]=[animation(slot,u,mv) for u in (0,.14,.28,.40,.52,.64,.78,.9,1)]
    for dst,src in ALIASES.items():
        moves[dst]=replace(moves[src])
        poses[dst]=[animation(dst,u,moves[dst]) for u in (0,.14,.28,.40,.52,.64,.78,.9,1)]

    poses['idle']=[
        dict(BASE, head=(0,-0.4), n1_tail=1.0),
        dict(BASE, head=(0,-0.8), arm_f=(42,126), arm_b=(-20,98), n1_tail=1.08),
        dict(BASE, head=(0,-0.3), arm_f=(39,130), arm_b=(-24,102), n1_tail=0.96),
        dict(BASE, head=(0,-0.7), arm_f=(41,127), arm_b=(-21,99), n1_tail=1.05),
    ]
    poses['intro']=[
        dict(BASE, lean=2, arm_f=(54,146), arm_b=(-6,128), leg_f=(26,-10), leg_b=(-30,-12), n1_tail=0.95),
        dict(BASE, lean=10, arm_f=(28,162), arm_b=(92,160), leg_f=(28,-8), leg_b=(-26,-12), n1_tail=1.1),
        dict(BASE, lean=7, arm_f=(40,128), arm_b=(-22,100), leg_f=(24,-8), leg_b=(-28,-10), n1_tail=1.0),
    ]
    poses['win']=[
        dict(BASE, lean=-4, arm_f=(152,174), arm_b=(-4,116), leg_f=(24,-8), leg_b=(-28,-10), n1_tail=1.15),
        dict(BASE, lean=-2, arm_f=(162,168), arm_b=(4,112), leg_f=(24,-8), leg_b=(-28,-10), n1_tail=1.05),
        dict(BASE, lean=-4, arm_f=(152,174), arm_b=(-4,116), leg_f=(24,-8), leg_b=(-28,-10), n1_tail=1.12),
    ]

    # Exactly the same costume, renderer and proportions as classic Naruto.
    from characters.naruto_kid import build as build_classic
    classic = build_classic()
    rig = dict(classic.rig, naruto_one_tail_attire=True,
               eye=(220, 24, 35), aura=(255, 64, 34), canvas_w=320)
    poses['idle'] = [dict(p, n1_tail=1+.13*math.sin(i*math.tau/len(classic.poses['idle'])))
                     for i,p in enumerate(classic.poses['idle'])]

    return CharacterData(
        id='naruto_one_tail',
        name='Naruto (1 Cauda)',
        anime='Naruto',
        title='Jinchūriki de Konoha · Manto da Kurama',
        accent=(255, 72, 42),
        moves=moves,
        rig=rig,
        poses=poses,
        stand_h=66.0,
        crouch_h=42.0,
        air_h=54.0,
        walk_speed=220,
        back_speed=174,
        dash_speed=430,
        jump_velocity=490,
        max_health=1325,
    )

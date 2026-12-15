"""Inosuke Hashibira — feral dual-blade rushdown inspired by the supplied video.
Focus: separated dual-sword silhouettes, low animalistic dashes, and jagged beast-style slashes.
"""
from attacks import AttackData
from characters.base import CharacterData
from dataclasses import replace
import math

# Neutral stance based on the supplied frame: wide knees, open arms,
# lowered blades. Arm positions are finalized by blade_layout.
GUARD=dict(lean=5.,head=(0,0),hip=(0,0),leg_f=(59,18),leg_b=(-59,-14),
           arm_f=(75,25),arm_b=(-75,-28),blade_f=82.,blade_b=54.)

SPECS={
 'lp':('Primeira Presa: Corte Raso','cut',1,4,4,34,0,0,'slash'),
 'lk':('Segunda Presa: Presas Duplas','double',2,4,6,30,0,0,'slash double'),
 'hv':('Combo Bestial de Garras','beast',5,4,8,24,0,70,'slash double fall'),
 'sp':('Terceira Presa: Devorar','double',4,5,10,38,20,120,'double slash rise'),
 'sk':('Quarta Presa: Fatiar em Oito','spin',8,4,12,28,24,130,'spin double fall'),
 'ult':('Sétima Presa: Corte Espacial','drill',2,12,18,88,55,420,'dash thrust double'),
 'f_lp':('Investida Rápida','cut',1,4,5,40,0,240,'dash slash'),
 'f_lk':('Corte Retornado','cut',1,4,7,48,0,240,'dash rise'),
 'f_hv':('Turbilhão de Presas','beast',6,4,10,26,0,300,'dash slash double fall'),
 'f_sp':('Sexta Presa: Corrida Desordenada','dash',4,6,11,42,22,520,'dash slash rise'),
 'f_sk':('Oitava Presa: Corte Explosivo','drill',5,5,12,39,28,560,'dash thrust slash'),
 'f_ult':('Décima Presa: Presas Giratórias','spin',14,4,22,24,75,320,'spin double slash fall'),
 'cr_lp':('Talho Baixo','cut',1,4,4,30,0,0,'low'),
 'cr_lk':('Mordida Rasteira','double',2,4,6,22,0,0,'low double'),
 'cr_hv':('Ascensão Selvagem','rise',3,6,9,48,0,0,'low rise'),
 'cr_sp':('Rasgo em Redemoinho','spin',5,5,11,34,20,0,'low spin fall'),
 'cr_sk':('Percepção Bestial','charge',0,1,6,0,0,0,'charge'),
 'cr_ult':('Nona Presa: Alongamento dos Braços','beast',9,4,18,36,60,80,'feral slash double'),
 'air_lp':('Corte Aéreo','cut',1,4,4,36,0,0,'slash'),
 'air_lk':('Arco Aéreo','cut',1,4,6,49,0,0,'rise'),
 'air_hv':('Dilaceração Aérea','double',4,5,8,40,0,0,'rise slash fall'),
 'air_d_hv':('Caçada Descendente','rise',2,8,10,68,0,0,'fall'),
 'air_sp':('Fera no Ar','dash',3,6,10,44,20,380,'dash slash'),
 'air_sk':('Espiral Selvagem','spin',6,5,11,40,24,0,'spin rise fall'),
 'air_ult':('Corte Espacial Aéreo','drill',2,14,16,82,55,0,'dash thrust double'),
 'air_d_lp':('Garra Descendente','cut',1,4,5,44,0,0,'fall'),
 'air_d_lk':('Tesoura Selvagem','double',2,5,7,35,0,0,'fall rise'),
 'air_d_sp':('Moinho de Presas','spin',6,5,9,38,24,0,'spin rise fall'),
 'air_d_sk':('Investida Predatória','dash',4,6,10,48,28,0,'dash slash fall'),
 'air_d_ult':('Chuva de Dilaceração','rain',12,5,16,40,65,0,'rise fall thrust'),
 'throw':('Mordida e Lacerar','cut',1,4,7,100,0,0,'feral slash'),
 'sk_ult':('Décima Primeira Presa: Golpe Circular','spin',16,4,24,28,85,150,'spin double slash fall'),
 'sp_ult':('Sétima Presa: Corte Espacial Máximo','drill',3,12,26,190,100,640,'dash thrust double fall'),
 'hv_ult':('Caçada Frenética','beast',16,4,18,28,85,240,'feral slash double fall'),
 'air_sk_ult':('Turbilhão Aéreo','spin',14,4,8,36,85,0,'spin rise fall'),
 'air_sp_ult':('Corte Espacial Aéreo Máximo','drill',3,12,12,175,100,0,'dash thrust double fall'),
 'air_hv_ult':('Dilaceração dos Céus','beast',14,4,8,28,85,0,'slash rise fall'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO_SPECS={
 'combo_lp_1':('Corte Inicial','cut',1,5,4,0,0,0,'slash'),
 'combo_lp_2':('Presa Seguinte','double',1,5,4,0,0,0,'double'),
 'combo_lp_3':('Arranhão Ascendente','rise',1,5,5,0,0,0,'rise'),
 'combo_lp_4':('Final Predatório','cut',1,5,6,0,0,0,'fall'),
 'combo_lk_1':('Fatia Rápida','cut',1,5,6,0,0,0,'slash'),
 'combo_lk_2':('Duas Presas','double',1,5,7,0,0,0,'double'),
 'combo_lk_3':('Corte Giratório','spin',1,5,8,0,0,0,'spin'),
}


def spec(slot):
    return SPECS.get(ALIASES.get(slot,slot)) or COMBO_SPECS.get(slot)

DASH_STYLES=('dash','beast','drill')
def dash_spec(slot):
    cfg=spec(slot)
    return cfg if cfg and cfg[1] in DASH_STYLES else None


def _ease(t):
    t=max(0.,min(1.,t)); return t*t*(3.-2.*t)


def _keyframe(keys,u):
    for (ta,a),(tb,b) in zip(keys,keys[1:]):
        if u<=tb:
            q=_ease((u-ta)/max(.001,tb-ta))
            return tuple(x+(y-x)*q for x,y in zip(a,b))
    return keys[-1][1]


def _stroke_clock(m,hits,gap,u):
    # The accent is on the actual in-game contact frame, not an arbitrary
    # fraction of the full clip. Return to the open stance between pulses.
    if u<1/3:
        return 0,1.5*u
    elapsed=(u-1/3)*3*m.active if u<2/3 else m.active+(u-2/3)*3*m.recovery
    i=min(hits-1,max(0,int(elapsed/max(1,gap))))
    age=elapsed-i*gap
    if i<hits-1:
        q=age/max(1,gap)
        if q<.60: return i,.5+.5*q/.60
        return i+1,.5*(q-.60)/.40
    return i,.5+.5*min(1.,age/max(3.,min(9.,m.active-(hits-1)*gap+m.recovery*.65)))

# Each tuple represents purely 2D sprite controls: horizontal offset,
# vertical offset and blade drawing angle. The inactive blade stays lowered.
_FRONT=(25.,4.,82.)
_REAR=(-28.,9.,54.)
_FRONT_KEYS={
 'slash':((26.,-2.,-70.),(34.,0.,5.),(29.,9.,74.)),
 'double':((28.,-3.,-60.),(35.,1.,24.),(29.,9.,79.)),
 'rise':((27.,9.,78.),(34.,-2.,-12.),(28.,-10.,-74.)),
 'fall':((26.,-10.,-78.),(34.,2.,24.),(28.,10.,84.)),
 'low':((25.,7.,76.),(34.,11.,10.),(31.,12.,58.)),
 'dash':((29.,-1.,-31.),(36.,1.,7.),(30.,6.,53.)),
 'thrust':((25.,0.,-13.),(39.,0.,2.),(30.,7.,52.)),
 'spin':((27.,-7.,-73.),(36.,0.,13.),(29.,10.,81.)),
 'feral':((26.,7.,80.),(35.,1.,-14.),(28.,-8.,-70.)),
}
# The rear hand has a distinct upper animation lane, separated from the
# lowered front blade. It returns through the left side of the sprite.
_REAR_ANGLES={'slash':(-61.,-9.,9.),'double':(-72.,-16.,12.),
 'rise':(-18.,-52.,-77.),'fall':(-77.,-20.,13.),'low':(-38.,0.,13.),
 'dash':(-37.,-7.,8.),'thrust':(-24.,0.,7.),'spin':(-78.,-12.,13.),
 'feral':(-23.,-46.,-73.)}
_BODY_LEAN={'slash':17.,'double':23.,'rise':-9.,'fall':31.,'low':35.,
            'dash':43.,'thrust':29.,'spin':20.,'feral':26.}


def animation(slot,u,m):
    u=max(0.,min(1.,u)); cfg=spec(slot)
    air=slot.startswith('air_') or slot=='d_air_hv'
    p=dict(GUARD,ground=not air,ino_open=True,ino_u=u)
    if not cfg:
        return dict(p,ino_style='cut',ino_phase=0.,ino_power=0.)
    _,style,hits,gap,_,_,_,_,seq=cfg
    if style=='charge':
        q=min(1.,3*u,3*(1-u))
        return dict(p,lean=5+3*q,ino_style=style,ino_phase=3*u,ino_power=q)
    beat,part=_stroke_clock(m,max(1,hits),gap,u)
    keys=seq.split(); kind=keys[beat%len(keys)]
    rear=bool(beat%2) or (hits==1 and slot in ('combo_lp_2','combo_lp_4','combo_lk_1','combo_lk_3','f_lk','air_lk','air_d_lk','cr_lk'))
    if hits>1 and beat%2==0: rear=False
    amp=math.sin(math.pi*max(0.,min(1.,part)))**.8
    p['lean']=5+(_BODY_LEAN.get(kind,17)-5)*amp
    if slot.startswith('cr_') or kind=='low':
        p['leg_f']=(59+16*amp,18-40*amp); p['leg_b']=(-59+9*amp,-14-14*amp)
    elif style in DASH_STYLES:
        p['leg_f']=(59-13*amp,18-33*amp); p['leg_b']=(-59-7*amp,-14+7*amp)
    elif air:
        p['leg_f']=(59+18*amp,18-40*amp); p['leg_b']=(-59+12*amp,-14-22*amp)
    else:
        p['leg_f']=(59+5*amp,18-12*amp); p['leg_b']=(-59+10*amp,-14-4*amp)
    p.update(ino_rear=rear,ino_part=part,ino_kind=kind,ino_style=style,
             ino_phase=beat+part,ino_power=amp,ino_stroke=amp)
    return p


def blade_layout(pose,J):
    """One shared geometry path for every frame, including idle and trails."""
    J=dict(J); x,y=J['sh']; part=max(0.,min(1.,pose.get('ino_part',0.)))
    kind=pose.get('ino_kind','slash'); front,rear=_FRONT,_REAR
    if pose.get('ino_rear'):
        a,b,c=_REAR_ANGLES.get(kind,_REAR_ANGLES['slash'])
        rear=_keyframe([(0.,_REAR),(.20,(-28.,-15.,a)),(.5,(22.,-17.,b)),
                        (.66,(23.,-17.,c)),(.82,(-28.,-15.,-38.)),(1.,_REAR)],part)
    else:
        a,b,c=_FRONT_KEYS.get(kind,_FRONT_KEYS['slash'])
        front=_keyframe([(0.,_FRONT),(.24,a),(.5,b),(.69,c),(1.,_FRONT)],part)
    fx,fy,fa=front; bx,by,ba=rear
    J['hf']=(x+fx,y+fy); J['hb']=(x+bx,y+by)
    J['ef']=(x+3+(fx-3)*.52,y+fy*.48-1.)
    J['eb']=(x-4+(bx+4)*.52,y+by*.48-2.)
    return J,fa,ba

def build():
    moves={}; poses={}
    for slot,(name,style,hits,gap,start,damage,cost,adv,seq) in SPECS.items():
        air=slot.startswith('air_'); low=slot in ('cr_lp','cr_lk','cr_sp')
        rec=20 if cost>=50 else 13 if cost else 10
        if style=='charge':
            m=AttackData(name,start,60,10)
        else:
            reach=150 if style in ('drill','dash','beast','rain') else 112 if cost else 84
            m=AttackData(name,start,(hits-1)*gap+1 if hits>1 else 5,rec,damage=damage,
                         hitbox=(-16,52 if low else 96,reach,50 if low else 96),
                         level='low' if low else 'overhead' if air else 'mid',
                         hitstun=24,blockstun=14,knockback=255 if cost else 150,
                         block_knockback=10 if hits>1 else 65,hitstop=1 if hits>1 else 6,
                         rehit=gap if hits>1 else 0,
                         move_vx=0 if style in DASH_STYLES else adv,
                         move_window=(0,start) if adv and style not in DASH_STYLES else None,
                         launch=(210,180) if cost or slot.endswith('hv') else None,
                         knockdown=bool(cost or slot.endswith('hv')),hover_air=air,cost=cost,
                         spark='heavy' if cost or hits>1 else 'medium',shake=.45 if cost>=50 else .16,
                         scaling_floor=.52,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
        moves[slot]=m; poses[slot]=[animation(slot,u,m) for u in (0,.35,.65,1)]
    for dst,src in ALIASES.items():
        moves[dst]=replace(moves[src]); poses[dst]=[animation(dst,u,moves[dst]) for u in (0,.35,.65,1)]
    poses['idle']=[dict(GUARD,ino_open=True,lean=5+i*.65,hip=(0,i*.4)) for i in (0,1,0,-1)]
    rig=dict(inosuke_sprite=True,skin=(238,211,187),hair=(176,172,164),hair_style='aizen',eye=(86,186,255),torso=(238,211,187),under=(238,211,187),belt=(166,124,82),arm_up=(238,211,187),arm_lo=(238,211,187),leg_up=(36,52,88),leg_lo=(30,42,74),boot=(28,34,52),glove=None,armor=None,aura=(192,236,255),canvas_w=204,scale=1.02)
    return CharacterData('inosuke','Inosuke Hashibira','Demon Slayer','Respiração da Besta',accent=(158,224,255),max_health=2500,walk_speed=186,dash_speed=620,jump_velocity=490,moves=moves,poses=poses,rig=rig)

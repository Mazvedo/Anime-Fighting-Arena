"""Mitsuri Kanroji — Respiração do Amor, animações de fita."""
from attacks import AttackData
from characters.base import CharacterData
from dataclasses import replace
import math

GUARD=dict(lean=3.,head=(1,0),hip=(0,0),leg_f=(23,-7),leg_b=(-23,-7),arm_f=(38,73),arm_b=(-25,65),sword_angle=12.)
POSE={
 'idle':GUARD,'guard':GUARD,
 'ready':dict(GUARD,lean=-9,arm_f=(-28,125),arm_b=(25,108),sword_angle=-160.),
 'sting':dict(GUARD,lean=28,leg_f=(46,-25),leg_b=(-48,-20),arm_f=(93,89),arm_b=(-65,-50),sword_angle=-4.),
 'rise':dict(GUARD,lean=-9,leg_f=(41,-35),leg_b=(-30,-10),arm_f=(143,163),arm_b=(-37,75),sword_angle=-105.),
 'fall':dict(GUARD,lean=28,leg_f=(48,-24),leg_b=(-38,-20),arm_f=(54,42),arm_b=(-56,-32),sword_angle=64.),
 'low':dict(GUARD,lean=36,leg_f=(68,-38),leg_b=(-48,-30),arm_f=(73,86),arm_b=(-50,-25),sword_angle=8.),
 'dash':dict(GUARD,lean=48,leg_f=(55,-30),leg_b=(-60,-26),arm_f=(88,96),arm_b=(-100,-66),sword_angle=-10.),
 'flutter':dict(GUARD,lean=-10,leg_f=(82,-36),leg_b=(-48,-44),arm_f=(124,153),arm_b=(-62,-60),sword_angle=-72.),
 'turn':dict(GUARD,lean=12,leg_f=(38,-22),leg_b=(-42,-22),arm_f=(84,72),arm_b=(-88,-65),sword_angle=15.),
 'bloom':dict(GUARD,lean=6,leg_f=(27,-12),leg_b=(-24,-10),arm_f=(45,103),arm_b=(-23,94),sword_angle=-24.),
 'charge':GUARD,
}
# Names and timings adapted for this arcade engine; mist effects are original.
SPECS={
 'lp':('Laço rápido','cut',1,4,4,33,0,0,'turn'),
 'lk':('Corte de retorno','cut',2,5,6,30,0,0,'fall rise'),
 'hv':('Laços sucessivos','dance',6,4,8,28,0,45,'turn rise fall'),
 'sp':('Primeira Forma: Calafrios do Primeiro Amor','dash',4,5,9,43,25,315,'dash turn fall'),
 'sk':('Segunda Forma: Dores do Amor','ring',6,5,10,36,25,80,'rise turn fall'),
 'ult':('Terceira Forma: Chuva de Amor Felino','storm',12,4,13,31,50,150,'flutter rise fall turn'),
 'f_lp':('Laço em avanço','cut',1,4,5,43,0,185,'dash'),
 'f_lk':('Retorno da fita','cut',2,5,6,32,0,150,'turn fall'),
 'f_hv':('Dança da lâmina flexível','dance',5,5,9,34,0,175,'dash rise turn fall'),
 'f_sp':('Quinta Forma: Amor Oscilante','dash',8,4,10,34,25,300,'dash turn flutter fall'),
 'f_sk':('Espiral de pétalas','ring',8,5,11,31,25,80,'rise turn flutter'),
 'f_ult':('Chuva de Amor: Travessia','storm',15,4,15,30,50,195,'dash turn rise fall'),
 'cr_lp':('Corte rasteiro','cut',1,4,4,34,0,0,'low'),
 'cr_lk':('Varredura de fita','cut',2,5,6,32,0,0,'low fall'),
 'cr_hv':('Laço ascendente','rise',3,6,8,45,0,0,'low rise'),
 'cr_sp':('Fita rasteira','dash',5,5,8,37,25,115,'low dash turn'),
 'cr_sk':('Flor em espiral','ring',6,5,9,35,25,0,'low turn bloom'),
 'cr_ult':('Sexta Forma: Ventos de Amor Felino','storm',12,5,12,33,50,0,'low rise turn fall'),
 'air_lp':('Corte no ar','cut',1,4,4,39,0,0,'turn'),
 'air_lk':('Fita descendente','cut',2,5,6,33,0,0,'fall rise'),
 'air_hv':('Dança aérea','dance',5,5,8,37,0,0,'flutter rise fall'),
 'air_d_hv':('Queda de pétalas','rise',2,8,10,63,0,0,'fall'),
 'air_sp':('Arcos de amor','dash',5,5,10,40,25,0,'flutter dash turn'),
 'air_sk':('Três crescentes','ring',6,5,11,34,25,0,'flutter fall rise'),
 'air_ult':('Chuva de Amor Celeste','storm',12,5,13,33,50,0,'flutter turn fall'),
 'air_d_lp':('Corte diagonal','cut',1,4,5,44,0,0,'fall'),
 'air_d_lk':('Laço duplo','dance',2,5,6,39,0,0,'fall turn'),
 'air_d_sp':('Fita em queda','dash',5,5,10,39,25,0,'fall dash'),
 'air_d_sk':('Espiral descendente','ring',6,5,11,36,25,0,'flutter turn fall'),
 'air_d_ult':('Cascata de pétalas','storm',12,5,14,36,50,0,'rise fall bloom'),
 'throw':('Giro do amor','cut',1,4,6,100,0,0,'turn'),
 'sk_ult':('Vórtice do Amor','final',18,5,24,36,75,120,'ready dash turn rise fall bloom'),
 'sp_ult':('Respiração do Amor: Turbilhão Final','final',24,4,27,32,75,165,'ready dash flutter turn rise fall'),
 'hv_ult':('Tempestade de laços','storm',18,4,18,35,75,120,'turn rise fall dash'),
 'air_sk_ult':('Vórtice Celeste','final',18,5,14,36,75,0,'bloom flutter dash fall'),
 'air_sp_ult':('Turbilhão Final Aéreo','final',20,4,14,35,75,0,'flutter dash turn fall'),
 'air_hv_ult':('Tempestade Descendente','storm',16,5,16,36,75,0,'rise fall turn'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO_SPECS={
 'combo_lp_1':('Fita horizontal','cut',1,5,4,0,0,0,'turn'),
 'combo_lp_2':('Laço reverso','cut',1,5,4,0,0,0,'fall'),
 'combo_lp_3':('Arco ascendente','rise',1,5,5,0,0,0,'rise'),
 'combo_lp_4':('Corte em avanço','dash',1,5,6,0,0,0,'dash'),
 'combo_lk_1':('Laço baixo','cut',1,5,5,0,0,0,'low'),
 'combo_lk_2':('Giro de pétalas','ring',1,5,6,0,0,0,'turn'),
 'combo_lk_3':('Crescente do amor','rise',1,5,7,0,0,0,'flutter'),
}
def spec(slot): return SPECS.get(ALIASES.get(slot,slot)) or COMBO_SPECS.get(slot)

def mix(a,b,t):
    t=max(0,min(1,t)); t=t*t*(3-2*t); o=dict(a)
    for k,v in b.items():
        x=a.get(k,v)
        if k=='sword_angle': o[k]=x+((v-x+180)%360-180)*t
        else: o[k]=tuple(i+(j-i)*t for i,j in zip(x,v)) if isinstance(v,tuple) else x+(v-x)*t if isinstance(v,(float,int)) else v
    return o
# Three authored stages per action: anticipation, contact, follow-through.
# Blade orientation is coordinated with arm movement rather than spinning in place.
WINDUP={
 'ready':GUARD, 'sting':POSE['ready'], 'dash':dict(POSE['ready'],lean=24,leg_f=(59,-32),leg_b=(-45,-18)),
 'rise':dict(POSE['low'],arm_f=(35,22),sword_angle=78.),
 'fall':dict(POSE['ready'],arm_f=(155,167),sword_angle=-105.),
 'low':dict(POSE['low'],arm_f=(-35,88),sword_angle=4.),
 'flutter':dict(POSE['ready'],lean=-13,arm_f=(64,155),sword_angle=-115.,leg_f=(68,-44),leg_b=(-48,-42)),
 'turn':dict(POSE['ready'],arm_f=(-60,140),sword_angle=-118.),
 'bloom':dict(POSE['ready'],arm_f=(28,150),sword_angle=-47.),
}
FOLLOW={
 'ready':POSE['dash'],
 'sting':dict(POSE['sting'],lean=18,arm_f=(64,103),sword_angle=4.),
 'dash':dict(POSE['dash'],lean=26,arm_f=(57,91),sword_angle=7.),
 'rise':dict(POSE['rise'],lean=-8,arm_f=(152,178),sword_angle=-122.),
 'fall':dict(POSE['fall'],lean=22,arm_f=(24,12),sword_angle=76.),
 'low':dict(POSE['low'],lean=36,arm_f=(48,86),sword_angle=18.),
 'flutter':dict(POSE['flutter'],lean=20,arm_f=(73,45),sword_angle=55.,leg_f=(34,-45),leg_b=(-60,-35)),
 'turn':dict(POSE['turn'],arm_f=(35,18),sword_angle=73.),
 'bloom':dict(POSE['bloom'],lean=8,arm_f=(38,86),sword_angle=20.),
}
def animation(slot,u,m):
    cfg=spec(slot); u=max(0.,min(1.,u)); air=slot.startswith('air_') or slot=='d_air_hv'
    if not cfg: return dict(GUARD,ground=not air,love_style='cut',love_power=0.,love_phase=0.,love_u=u)
    name,style,hits,gap,start,damage,cost,adv,seq=cfg; keys=seq.split()
    if style=='charge':
        q=min(1.,u*4,(1-u)*4); p=mix(GUARD,POSE['charge'],q); power=q; phase=u*3
    elif u<1/3:
        q=u*3; p=mix(GUARD,WINDUP[keys[0]],q/.70) if q<.70 else mix(WINDUP[keys[0]],POSE[keys[0]],(q-.70)/.30); power=max(0.,(q-.7)/.3)*.80; phase=0.
    elif u<2/3:
        q=(u-1/3)*3; f=min(m.active-1e-7,q*m.active); i=min(hits-1,int(f/max(1,gap))); key=keys[i%len(keys)]
        # Hit at the start of each rehit window. Draw the contact pose on that frame.
        frac=(f-i*gap)/max(1,gap) if hits>1 else q
        if frac<.38: p=mix(POSE[key],FOLLOW[key],frac/.38)
        elif i+1<hits:
            nxt=keys[(i+1)%len(keys)]
            if frac<.72: p=mix(FOLLOW[key],WINDUP[nxt],(frac-.38)/.34)
            else: p=mix(WINDUP[nxt],POSE[nxt],(frac-.72)/.28)
        else: p=FOLLOW[key].copy()
        power=.55+.45*(1-min(1.,frac)); phase=i+frac
        if style in ('ring','dance','storm','final','veil'):
            p['hip']=(p['hip'][0],p['hip'][1]-3*math.sin(math.pi*frac))
    else:
        q=(u-2/3)*3; last=animation(slot,2/3-1e-9,m); last={k:last[k] for k in GUARD}; p=mix(last,GUARD,q); power=max(0.,.7*(1-q*2)); phase=hits+q
        if air:
            # Last pose was already converted to the air coordinates. Undo before the common conversion.
            last['leg_f']=(last['leg_f'][0]-20,last['leg_f'][1]+28);last['leg_b']=(last['leg_b'][0]+15,last['leg_b'][1]+32);p=mix(last,GUARD,q)
    if air:
        p['leg_f']=(p['leg_f'][0]+20,p['leg_f'][1]-28);p['leg_b']=(p['leg_b'][0]-15,p['leg_b'][1]-32)
    if slot.startswith('cr_') and style!='charge': p['leg_f']=(max(42,p['leg_f'][0]),min(-25,p['leg_f'][1]));p['leg_b']=(min(-36,p['leg_b'][0]),p['leg_b'][1])
    return dict(p,ground=not air,love_style=style,love_phase=phase,love_power=power,love_u=u)

def build():
    moves={}; poses={}
    for slot,(name,style,hits,gap,start,damage,cost,adv,seq) in SPECS.items():
        air=slot.startswith('air_'); low=slot in ('cr_lp','cr_lk','cr_sp'); rec=20 if cost>=50 else 13 if cost else 10
        if style=='charge':
            m=AttackData(name,start,60,10)
        else:
            reach=155 if style in ('storm','dash','ring','final') else 118 if cost or style=='dance' else 92
            m=AttackData(name,start,(hits-1)*gap+1 if hits>1 else 5,rec,damage=damage,
                         hitbox=(-12,48 if low else 92,reach,46 if low else 92),
                         level='low' if low else 'overhead' if air else 'mid',
                         hitstun=24,blockstun=14,knockback=245 if cost else 142,
                         block_knockback=8 if hits>1 else 62,hitstop=1 if hits>1 else 5,
                         rehit=gap if hits>1 else 0,
                         move_vx=adv,move_window=(0,start) if adv else None,
                         launch=(186,170) if cost or slot.endswith('hv') else None,
                         knockdown=bool(cost or slot.endswith('hv')),hover_air=air,cost=cost,
                         spark='heavy' if cost or hits>1 else 'medium',shake=.42 if cost>=50 else .14,
                         scaling_floor=.52,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
        moves[slot]=m; poses[slot]=[animation(slot,u,m) for u in (0,.35,.65,1)]
    for dst,src in ALIASES.items():
        moves[dst]=replace(moves[src]); poses[dst]=[animation(dst,u,moves[dst]) for u in (0,.35,.65,1)]
    poses['idle']=[dict(POSE['idle'],lean=POSE['idle']['lean']+v, head=(0,-1+(i%2)), hip=(0,1+.4*v)) for i,v in enumerate((0,1,0,-1))]
    poses['intro']=[dict(GUARD,arm_f=(12,56),sword_angle=55),dict(GUARD,arm_b=(-25,140),head=(1,-2),sword_angle=30),dict(GUARD,arm_f=(100,110),sword_angle=-70),GUARD]
    poses['win']=[dict(GUARD,arm_b=(-12,148),head=(1,-1),sword_angle=58),dict(GUARD,arm_b=(-18,157),head=(1,-2),sword_angle=60),dict(GUARD,arm_b=(-12,148),head=(1,-1),sword_angle=58)]
    rig=dict(mitsuri_sprite=True,scale=1.06,canvas_w=360,skin=(240,207,185),hair=(218,114,156),hair_style='aizen',eye=(139,187,91),torso=(43,28,46),under=(30,22,35),belt=(232,229,230),arm_up=(246,241,244),arm_lo=(246,241,244),leg_up=(49,37,56),leg_lo=(144,188,78),boot=(121,166,70),aura=(255,101,177),tz_style_finish=False)
    return CharacterData('mitsuri','Mitsuri Kanroji','Demon Slayer','Respiração do Amor',accent=(255,101,177),max_health=3150,walk_speed=181,dash_speed=550,jump_velocity=530,moves=moves,poses=poses,rig=rig)

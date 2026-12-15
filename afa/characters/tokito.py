"""Muichiro Tokito — Mist Breathing arcade fighter."""
from attacks import AttackData
from characters.base import CharacterData
from dataclasses import replace
import math

GUARD=dict(lean=3.,head=(1,0),hip=(0,0),leg_f=(23,-7),leg_b=(-23,-7),arm_f=(28,122),arm_b=(-28,24),sword_angle=-48.)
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
 'lp':('Corte da névoa','cut',1,4,4,33,0,0,'turn'),
 'lk':('Corte reverso','cut',1,4,6,46,0,0,'fall'),
 'hv':('Segunda Forma: Névoa de Oito Camadas','dance',8,4,9,23,0,55,'turn rise fall dash'),
 'sp':('Primeira Forma: Nuvens Baixas','mist_dash',2,7,9,76,25,300,'dash sting'),
 'sk':('Terceira Forma: Névoa Dispersa','ring',5,5,11,36,25,50,'turn rise turn'),
 'ult':('Quinta Forma: Mar de Nuvens','storm',10,5,17,35,50,205,'dash turn rise fall'),
 'f_lp':('Corte em avanço','cut',1,4,5,40,0,210,'dash'),
 'f_lk':('Corte de retorno','cut',1,4,6,49,0,190,'turn fall'),
 'f_hv':('Quarta Forma: Corte de Fluxo','mist_dash',3,5,9,48,0,260,'dash rise fall'),
 'f_sp':('Nuvens em avanço','mist_dash',5,5,11,39,25,280,'dash sting turn'),
 'f_sk':('Passo da névoa','veil',5,6,12,36,25,225,'dash turn bloom'),
 'f_ult':('Mar de Nuvens: Travessia','storm',12,5,19,32,50,260,'dash turn fall rise'),
 'cr_lp':('Corte baixo','cut',1,4,4,31,0,0,'low'),
 'cr_lk':('Varredura de névoa','cut',1,4,6,44,0,0,'low fall'),
 'cr_hv':('Névoa ascendente','rise',3,6,8,48,0,0,'low rise'),
 'cr_sp':('Nuvem rasteira','mist_dash',4,5,10,40,25,80,'low dash'),
 'cr_sk':('Véu de névoa','veil',5,6,12,35,25,0,'bloom turn'),
 'cr_ult':('Vórtice branco','ring',10,5,18,40,50,0,'low turn rise'),
 'air_lp':('Corte aéreo','cut',1,4,4,36,0,0,'turn'),
 'air_lk':('Reverso aéreo','cut',1,4,6,48,0,0,'fall'),
 'air_hv':('Sexta Forma: Névoa Lunar','dance',5,5,9,38,0,0,'flutter rise fall'),
 'air_d_hv':('Queda nebulosa','rise',2,8,10,70,0,0,'fall'),
 'air_sp':('Corte de nuvens aéreo','mist_dash',4,5,10,43,25,0,'dash turn'),
 'air_sk':('Círculo de névoa','ring',6,5,11,33,25,0,'flutter turn rise'),
 'air_ult':('Mar de Nuvens celeste','storm',9,5,16,40,50,0,'flutter turn fall'),
 'air_d_lp':('Corte descendente','cut',1,4,5,44,0,0,'fall'),
 'air_d_lk':('Corte duplo descendente','dance',2,5,6,38,0,0,'fall turn'),
 'air_d_sp':('Névoa em queda','mist_dash',5,5,10,39,25,0,'fall dash'),
 'air_d_sk':('Espiral descendente','ring',6,5,11,36,25,0,'flutter turn fall'),
 'air_d_ult':('Cascata lunar','storm',10,5,18,39,50,0,'rise fall bloom'),
 'throw':('Desvio nebuloso','cut',1,4,6,100,0,0,'turn'),
 'sk_ult':('Sétima Forma: Neblina','veil',14,5,24,34,75,100,'bloom dash turn rise fall'),
 'sp_ult':('Névoa lunar: Clarão final','final',16,5,25,38,75,155,'ready dash turn rise fall bloom'),
 'hv_ult':('Cruz de nuvens','storm',13,5,20,34,75,120,'turn rise fall dash'),
 'air_sk_ult':('Neblina celeste','veil',13,5,15,34,75,0,'bloom flutter dash fall'),
 'air_sp_ult':('Clarão lunar aéreo','final',15,5,16,39,75,0,'flutter dash turn fall'),
 'air_hv_ult':('Cruz lunar descendente','storm',12,5,15,35,75,0,'rise fall turn'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO_SPECS={
 'combo_lp_1':('Corte horizontal','cut',1,5,4,0,0,0,'turn'),
 'combo_lp_2':('Retorno da lâmina','cut',1,5,4,0,0,0,'fall'),
 'combo_lp_3':('Corte ascendente','rise',1,5,5,0,0,0,'rise'),
 'combo_lp_4':('Clarão de névoa','mist_dash',1,5,6,0,0,0,'dash'),
 'combo_lk_1':('Corte inferior','cut',1,5,5,0,0,0,'low'),
 'combo_lk_2':('Corte circular','ring',1,5,6,0,0,0,'turn'),
 'combo_lk_3':('Corte lunar','rise',1,5,7,0,0,0,'fall'),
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
    if not cfg: return dict(GUARD,ground=not air,mist_style='cut',mist_power=0.,mist_phase=0.,mist_u=u)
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
    return dict(p,ground=not air,mist_style=style,mist_phase=phase,mist_power=power,mist_u=u)

def build():
    moves={}; poses={}
    for slot,(name,style,hits,gap,start,damage,cost,adv,seq) in SPECS.items():
        air=slot.startswith('air_'); low=slot in ('cr_lp','cr_lk','cr_sp'); rec=20 if cost>=50 else 13 if cost else 10
        if style=='charge':
            m=AttackData(name,start,60,10)
        else:
            reach=140 if style in ('storm','mist_dash','ring','veil','final') else 112 if cost else 82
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
    rig=dict(tokito_sprite=True,scale=1.0,canvas_w=216,skin=(238,211,187),hair=(23,29,40),hair_style='aizen',eye=(107,211,204),torso=(25,37,44),under=(16,23,31),belt=(225,227,230),arm_up=(29,43,49),arm_lo=(29,43,49),leg_up=(25,37,44),leg_lo=(20,31,39),boot=(34,47,57),aura=(153,231,222))
    return CharacterData('tokito','Muichiro Tokito','Demon Slayer','Respiração da Névoa',accent=(153,231,222),max_health=2900,walk_speed=184,dash_speed=560,jump_velocity=505,moves=moves,poses=poses,rig=rig)

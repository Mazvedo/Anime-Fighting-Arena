"""Gyutaro — efeitos de energia carmesim de arcade."""
from attacks import AttackData
from characters.base import CharacterData
from dataclasses import replace
import math

GUARD=dict(lean=23.,head=(1,2),hip=(0,3),leg_f=(38,-18),leg_b=(-39,-18),arm_f=(23,36),arm_b=(-39,-22),sword_angle=55.)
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
# Names and timings adapted for this arcade engine; crescent effects are original.
SPECS={
 'lp':('Crescente curto', 'cut', 1, 5, 5, 46, 0, 0, 'sting'),
 'lk':('Corte reverso', 'cut', 2, 5, 6, 38, 0, 0, 'fall turn'),
 'hv':('Foices gêmeas', 'dance', 4, 5, 8, 38, 0, 60, 'sting turn rise fall'),
 'sp':('Lâminas carmesim voadoras', 'dash', 5, 5, 9, 41, 25, 270, 'low dash turn sting fall'),
 'sk':('Arcos circulares', 'claws', 5, 5, 12, 45, 25, 0, 'sting rise fall turn'),
 'ult':('Tempestade carmesim', 'ring', 12, 4, 15, 36, 50, 40, 'turn rise fall'),
 'f_lp':('Passo demoníaco', 'dash', 1, 5, 5, 56, 0, 190, 'sting'),
 'f_lk':('Corte cruzado', 'cut', 2, 5, 7, 40, 0, 140, 'fall turn'),
 'f_hv':('Dança das foices', 'dance', 5, 5, 9, 39, 0, 160, 'dash sting rise fall turn'),
 'f_sp':('Ondas carmesim', 'rise', 7, 5, 11, 40, 25, 170, 'low rise turn'),
 'f_sk':('Espiral de energia', 'claws', 8, 4, 12, 38, 25, 105, 'sting low turn fall'),
 'f_ult':('Vórtice carmesim', 'wall', 18, 4, 17, 30, 50, 30, 'low turn rise fall'),
 'cr_lp':('Crescente rasteiro', 'cut', 1, 5, 5, 48, 0, 0, 'low'),
 'cr_lk':('Corte baixo duplo', 'cut', 2, 5, 6, 39, 0, 0, 'low fall'),
 'cr_hv':('Arco ascendente', 'rise', 3, 6, 8, 44, 0, 0, 'low rise'),
 'cr_sp':('Onda rasteira', 'dash', 5, 5, 9, 42, 25, 130, 'low dash turn'),
 'cr_sk':('Anel carmesim', 'ring', 6, 5, 10, 39, 25, 0, 'low turn bloom'),
 'cr_ult':('Erupção circular', 'wall', 13, 5, 13, 35, 50, 0, 'low rise fall'),
 'air_lp':('Corte celeste', 'cut', 1, 5, 5, 48, 0, 0, 'sting'),
 'air_lk':('Crescente em queda', 'cut', 2, 5, 6, 40, 0, 0, 'fall rise'),
 'air_hv':('Giro aéreo', 'ring', 5, 5, 9, 41, 0, 0, 'flutter rise fall'),
 'air_d_hv':('Queda dupla', 'cut', 2, 7, 8, 54, 0, 0, 'fall low'),
 'air_sp':('Rajada celeste', 'dash', 6, 5, 10, 40, 25, 0, 'flutter dash turn'),
 'air_sk':('Círculo aéreo', 'claws', 6, 5, 11, 40, 25, 0, 'flutter rise fall'),
 'air_ult':('Tempestade celeste', 'ring', 12, 5, 13, 37, 50, 0, 'flutter turn fall'),
 'air_d_lp':('Corte diagonal', 'cut', 1, 5, 5, 48, 0, 0, 'fall'),
 'air_d_lk':('Crescentes duplos', 'dance', 2, 5, 6, 43, 0, 0, 'fall turn'),
 'air_d_sp':('Mergulho carmesim', 'dash', 5, 5, 10, 40, 25, 0, 'fall dash'),
 'air_d_sk':('Espiral descendente', 'ring', 6, 5, 11, 40, 25, 0, 'flutter turn fall'),
 'air_d_ult':('Erupção descendente', 'wall', 12, 5, 14, 38, 50, 0, 'rise fall low'),
 'throw':('Desvio das foices', 'cut', 1, 5, 6, 105, 0, 0, 'turn'),
 'sk_ult':('Tempestade de círculos', 'final', 20, 4, 22, 36, 75, 100, 'ready rise turn fall bloom'),
 'sp_ult':('Lâminas carmesim: Dança circular', 'final', 25, 4, 26, 32, 75, 155, 'ready dash rise turn fall'),
 'hv_ult':('Erupção das foices', 'wall', 18, 4, 18, 36, 75, 60, 'rise turn fall low'),
 'air_sk_ult':('Tempestade aérea', 'final', 18, 5, 12, 36, 75, 0, 'flutter rise turn fall'),
 'air_sp_ult':('Dança circular celeste', 'final', 20, 4, 12, 35, 75, 0, 'flutter dash turn fall'),
 'air_hv_ult':('Erupção celeste', 'wall', 16, 5, 15, 36, 75, 0, 'rise fall turn'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO_SPECS={
 'combo_lp_1':('Corte horizontal','cut',1,5,4,0,0,0,'turn'),
 'combo_lp_2':('Corte reverso','cut',1,5,4,0,0,0,'fall'),
 'combo_lp_3':('Corte ascendente','rise',1,5,5,0,0,0,'rise'),
 'combo_lp_4':('Crescente final','dash',1,5,6,0,0,0,'dash'),
 'combo_lk_1':('Corte baixo','cut',1,5,5,0,0,0,'low'),
 'combo_lk_2':('Giro duplo','ring',1,5,6,0,0,0,'turn'),
 'combo_lk_3':('Corte descendente','claws',1,5,7,0,0,0,'fall'),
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
    if not cfg: return dict(GUARD,ground=not air,gyt_style='cut',gyt_power=0.,gyt_phase=0.,gyt_u=u)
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
        if style in ('ring','dance','claws','final','wall'):
            p['hip']=(p['hip'][0],p['hip'][1]-3*math.sin(math.pi*frac))
    else:
        q=(u-2/3)*3; last=animation(slot,2/3-1e-9,m); last={k:last[k] for k in GUARD}; p=mix(last,GUARD,q); power=max(0.,.7*(1-q*2)); phase=hits+q
        if air:
            # Last pose was already converted to the air coordinates. Undo before the common conversion.
            last['leg_f']=(last['leg_f'][0]-20,last['leg_f'][1]+28);last['leg_b']=(last['leg_b'][0]+15,last['leg_b'][1]+32);p=mix(last,GUARD,q)
    if air:
        p['leg_f']=(p['leg_f'][0]+20,p['leg_f'][1]-28);p['leg_b']=(p['leg_b'][0]-15,p['leg_b'][1]-32)
    if slot.startswith('cr_') and style!='charge': p['leg_f']=(max(42,p['leg_f'][0]),min(-25,p['leg_f'][1]));p['leg_b']=(min(-36,p['leg_b'][0]),p['leg_b'][1])
    p['lean'] += 7; p['arm_b'] = (p['arm_b'][0], p['arm_b'][1]+12)
    return dict(p,ground=not air,gyt_style=style,gyt_phase=phase,gyt_power=power,gyt_u=u)

def build():
    moves={}; poses={}
    for slot,(name,style,hits,gap,start,damage,cost,adv,seq) in SPECS.items():
        air=slot.startswith('air_'); low=slot in ('cr_lp','cr_lk','cr_sp'); rec=20 if cost>=50 else 13 if cost else 10
        if style=='charge':
            m=AttackData(name,start,60,10)
        else:
            reach=175 if style in ('wall','dash','ring','final','claws') else 135 if cost or style=='dance' else 105
            m=AttackData(name,start,(hits-1)*gap+1 if hits>1 else 5,rec,damage=damage,
                         hitbox=(-12,48 if low else 105,reach,46 if low else 105),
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
    poses['intro']=[dict(GUARD,lean=38,head=(-2,5),arm_f=(5,15),arm_b=(-15,-6),sword_angle=80.),dict(GUARD,lean=13,arm_f=(88,135),arm_b=(-75,-85),sword_angle=-80.),dict(GUARD)]
    poses['win']=[dict(GUARD,lean=28,arm_f=(12,25),arm_b=(-20,-25),sword_angle=75.,head=(2,-1)),dict(GUARD,lean=32,arm_f=(12,25),arm_b=(-20,-25),sword_angle=75.,head=(2,1))]
    rig=dict(gyutaro_sprite=True,scale=1.16,canvas_w=340,skin=(194,194,176),hair=(37,43,36),hair_style='aizen',eye=(240,196,66),torso=(184,185,165),under=(45,43,45),belt=(57,76,94),arm_up=(184,185,165),arm_lo=(184,185,165),leg_up=(39,55,73),leg_lo=(39,55,73),boot=(184,185,165),aura=(206,46,63),tz_style_finish=False)
    return CharacterData('gyutaro','Gyutaro','Demon Slayer','Arte Demoníaca Carmesim',accent=(206,46,63),max_health=3380,walk_speed=205,dash_speed=660,jump_velocity=525,stand_h=90,crouch_h=58,moves=moves,poses=poses,rig=rig)

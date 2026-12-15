"""Kokushibo — Respiração da Lua."""
from attacks import AttackData
from characters.base import CharacterData
from dataclasses import replace
import math

GUARD=dict(lean=1.,head=(0,0),hip=(0,0),leg_f=(21,-5),leg_b=(-24,-7),arm_f=(35,83),arm_b=(-10,45),sword_angle=-19.)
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
# Names and timings adapted for this arcade engine; moon effects are original.
SPECS={
 'lp':('Corte lunar','cut',1,5,4,57,0,0,'sting'),
 'lk':('Lua reversa','cut',2,5,5,42,0,0,'fall turn'),
 'hv':('Lua crescente tripla','dance',3,5,7,58,0,85,'rise fall turn'),
 'sp':('Primeira Forma: Lua Negra, Palácio Noturno','dash',5,5,8,46,25,270,'dash fall turn'),
 'sk':('Segunda Forma: Lua de Flores de Pérolas','ring',8,4,9,34,25,0,'turn rise fall'),
 'ult':('Terceira Forma: Lua Repulsiva, Correntes','flare',15,4,14,30,50,60,'rise fall turn bloom'),
 'f_lp':('Corte veloz','dash',1,5,4,60,0,240,'dash'),
 'f_lk':('Retorno da lua','cut',2,5,6,45,0,115,'turn fall'),
 'f_hv':('Luas entrelaçadas','dance',6,4,8,40,0,140,'sting rise turn fall'),
 'f_sp':('Quinta Forma: Espírito Lunar Calamitoso','ring',10,4,9,33,25,90,'dash flutter turn'),
 'f_sk':('Sexta Forma: Noite Perpétua, Lua Solitária','ray',12,4,10,32,25,80,'flutter turn rise fall'),
 'f_ult':('Sétima Forma: Espelho do Infortúnio','pillar',26,3,13,19,50,50,'rise fall bloom'),
 'cr_lp':('Corte rasteiro','cut',1,5,4,52,0,0,'low'),
 'cr_lk':('Lua rente ao chão','cut',2,5,5,39,0,0,'low turn'),
 'cr_hv':('Crescente ascendente','rise',3,5,7,45,0,0,'low rise'),
 'cr_sp':('Oitava Forma: Cauda do Dragão Lunar','ray',5,5,8,49,25,110,'low sting'),
 'cr_sk':('Nona Forma: Luas Descendentes','dance',6,5,9,40,25,150,'low dash turn'),
 'cr_ult':('Décima Forma: Hastes Perfurantes','pillar',15,4,12,30,50,0,'low rise fall'),
 'air_lp':('Corte lunar aéreo','cut',1,5,4,54,0,0,'sting'),
 'air_lk':('Corte reverso aéreo','cut',2,5,5,41,0,0,'fall turn'),
 'air_hv':('Roda lunar aérea','ring',6,4,7,34,0,0,'flutter turn fall'),
 'air_sp':('Ascensão da Lua','rise',5,5,9,43,25,0,'flutter rise fall'),
 'air_sk':('Décima Quarta Forma: Catástrofe','dragon',8,5,10,38,25,0,'flutter turn sting'),
 'air_ult':('Décima Sexta Forma: Arco Lunar','flare',16,4,12,27,50,0,'rise fall turn'),
 'air_d_lp':('Corte diagonal','cut',1,5,5,54,0,0,'fall'),
 'air_d_lk':('Luas duplas','dance',2,5,6,43,0,0,'fall rise'),
 'air_d_hv':('Lua em queda','rise',3,5,8,44,0,0,'fall low'),
 'air_d_sp':('Chuva de luas','pillar',6,5,9,40,25,0,'fall low bloom'),
 'air_d_sk':('Espiral lunar','ring',8,4,10,34,25,0,'flutter turn fall'),
 'air_d_ult':('Colapso lunar','pillar',12,5,13,33,50,0,'rise fall low'),
 'throw':('Desvio lunar','cut',1,5,5,100,0,0,'turn'),
 'sp_ult':('Noite sem fim: catástrofe lunar','final',45,3,26,12,75,0,'sting rise fall turn low dash flutter rise turn fall bloom'),
 'sk_ult':('Lua Carmesim: ondas de catástrofe','dragon',30,3,20,16,75,80,'ready turn rise fall bloom'),
 'hv_ult':('Tempestade de luas','flare',28,3,19,18,75,30,'rise turn fall bloom'),
 'air_sp_ult':('Catástrofe lunar celeste','final',30,3,12,17,75,0,'flutter rise turn fall'),
 'air_sk_ult':('Luas celestes','dragon',24,4,15,22,75,0,'flutter turn rise fall'),
 'air_hv_ult':('Chuva de crescentes','pillar',20,4,15,25,75,0,'rise fall turn'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO_SPECS={
 'combo_lp_1':('Lua curta','cut',1,5,4,0,0,0,'sting'),
 'combo_lp_2':('Lua reversa','cut',1,5,4,0,0,0,'fall'),
 'combo_lp_3':('Lua ascendente','rise',1,5,5,0,0,0,'rise'),
 'combo_lp_4':('Lua veloz','dash',1,5,6,0,0,0,'dash'),
 'combo_lk_1':('Corte baixo','cut',1,5,5,0,0,0,'low'),
 'combo_lk_2':('Lua giratória','ring',1,5,6,0,0,0,'turn'),
 'combo_lk_3':('Lua descendente','pillar',1,5,7,0,0,0,'fall'),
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
    if not cfg: return dict(GUARD,ground=not air,moon_style='cut',moon_power=0.,moon_phase=0.,moon_u=u)
    name,style,hits,gap,start,damage,cost,adv,seq=cfg; keys=seq.split()
    if style=='charge':
        q=min(1.,u*4,(1-u)*4); p=mix(GUARD,POSE['charge'],q); power=q; phase=u*3
    elif u<1/3:
        q=u*3; p=mix(GUARD,WINDUP[keys[0]],q/.70) if q<.70 else mix(WINDUP[keys[0]],POSE[keys[0]],(q-.70)/.30); power=max(0.,(q-.7)/.3)*.80; phase=0.
    elif u<2/3:
        q=(u-1/3)*3; f=min(m.active-1e-7,q*m.active); i=min(hits-1,int(f/max(1,gap))); key=keys[min(len(keys)-1,i*len(keys)//hits)] if style=='final' else keys[i%len(keys)]
        # Hit at the start of each rehit window. Draw the contact pose on that frame.
        frac=(f-i*gap)/max(1,gap) if hits>1 else q
        if frac<.38: p=mix(POSE[key],FOLLOW[key],frac/.38)
        elif i+1<hits:
            nxt=keys[min(len(keys)-1,(i+1)*len(keys)//hits)] if style=='final' else keys[(i+1)%len(keys)]
            if frac<.72: p=mix(FOLLOW[key],WINDUP[nxt],(frac-.38)/.34)
            else: p=mix(WINDUP[nxt],POSE[nxt],(frac-.72)/.28)
        else: p=FOLLOW[key].copy()
        power=.55+.45*(1-min(1.,frac)); phase=i+frac
        if style in ('ring','dance','flare','final','dragon','pillar'):
            p['hip']=(p['hip'][0],p['hip'][1]-3*math.sin(math.pi*frac))
    else:
        q=(u-2/3)*3; last=animation(slot,2/3-1e-9,m); last={k:last[k] for k in GUARD}; p=mix(last,GUARD,q); power=max(0.,.7*(1-q*2)); phase=hits+q
        if air:
            # Last pose was already converted to the air coordinates. Undo before the common conversion.
            last['leg_f']=(last['leg_f'][0]-20,last['leg_f'][1]+28);last['leg_b']=(last['leg_b'][0]+15,last['leg_b'][1]+32);p=mix(last,GUARD,q)
    if air:
        p['leg_f']=(p['leg_f'][0]+20,p['leg_f'][1]-28);p['leg_b']=(p['leg_b'][0]-15,p['leg_b'][1]-32)
    if slot.startswith('cr_') and style!='charge': p['leg_f']=(max(42,p['leg_f'][0]),min(-25,p['leg_f'][1]));p['leg_b']=(min(-36,p['leg_b'][0]),p['leg_b'][1])
    return dict(p,ground=not air,moon_style=style,moon_phase=phase,moon_power=power,moon_u=u)

def build():
    moves={}; poses={}
    for slot,(name,style,hits,gap,start,damage,cost,adv,seq) in SPECS.items():
        air=slot.startswith('air_'); low=slot in ('cr_lp','cr_lk','cr_sp'); rec=20 if cost>=50 else 13 if cost else 10
        if style=='charge':
            m=AttackData(name,start,60,10)
        else:
            reach=175 if style in ('pillar','dash','ring','final','flare','dragon','ray') else 135 if cost or style=='dance' else 105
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
    poses['intro']=[dict(GUARD,lean=-3,arm_f=(10,50),arm_b=(-10,55),sword_angle=112.,head=(0,2)),dict(GUARD,arm_f=(38,98),arm_b=(-5,80),sword_angle=63.,head=(0,1)),dict(GUARD,arm_f=(82,105),sword_angle=-12.,head=(0,-1)),dict(GUARD)]
    poses['win']=[dict(GUARD,lean=-3,arm_f=(12,52),arm_b=(-10,38),sword_angle=103.,head=(0,1)),dict(GUARD,lean=-3,arm_f=(13,55),arm_b=(-10,38),sword_angle=103.,head=(0,0))]
    rig=dict(kokushibo_sprite=True,scale=1.23,canvas_w=460,skin=(226,216,212),hair=(44,19,32),hair_style='aizen',eye=(164,42,60),torso=(111,66,175),under=(42,28,34),belt=(235,229,219),arm_up=(111,66,175),arm_lo=(226,216,212),leg_up=(43,29,36),leg_lo=(43,29,36),boot=(225,222,213),aura=(169,80,234),tz_style_finish=False)
    return CharacterData('kokushibo','Kokushibo','Demon Slayer','Respiração da Lua',accent=(169,80,234),max_health=3900,walk_speed=198,dash_speed=640,jump_velocity=535,stand_h=96,crouch_h=63,moves=moves,poses=poses,rig=rig)

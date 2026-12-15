"""Douma — Arte Demoníaca de Gelo."""
from attacks import AttackData
from characters.base import CharacterData
from dataclasses import replace
import math

GUARD=dict(lean=-2.,head=(0,0),hip=(0,0),leg_f=(15,-3),leg_b=(-19,-5),arm_f=(26,132),arm_b=(-38,-35),sword_angle=-55.)
POSE={
 'idle':GUARD,'guard':GUARD,
 'ready':dict(GUARD,lean=-7,arm_f=(-20,150),arm_b=(-50,115),sword_angle=-130.),
 'sting':dict(GUARD,lean=16,leg_f=(34,-17),leg_b=(-32,-10),arm_f=(90,88),arm_b=(-32,109),sword_angle=-10.),
 'rise':dict(GUARD,lean=-8,arm_f=(138,166),arm_b=(60,119),sword_angle=-95.),
 'fall':dict(GUARD,lean=23,arm_f=(60,38),arm_b=(90,82),sword_angle=64.),
 'low':dict(GUARD,lean=27,leg_f=(66,-32),leg_b=(-45,-26),arm_f=(62,68),arm_b=(-40,65),sword_angle=20.),
 'dash':dict(GUARD,lean=37,leg_f=(50,-22),leg_b=(-55,-25),arm_f=(94,90),arm_b=(-70,-42),sword_angle=-12.),
 'flutter':dict(GUARD,lean=-9,leg_f=(68,-40),leg_b=(-40,-38),arm_f=(124,154),arm_b=(86,106),sword_angle=-68.),
 'turn':dict(GUARD,lean=6,arm_f=(87,72),arm_b=(-85,-65),sword_angle=18.),
 'bloom':dict(GUARD,lean=-3,arm_f=(80,110),arm_b=(-64,-45),sword_angle=-35.),
 'charge':GUARD,
}
# name, visual family, hits, interval, startup, damage, cost, advance, animation sequence
SPECS={
 'lp':('Leque dourado','cut',1,5,4,54,0,0,'sting'),
 'lk':('Leque reverso','cut',2,5,5,37,0,0,'fall turn'),
 'hv':('Dança dos leques','dance',3,5,7,47,0,55,'turn rise fall'),
 'sp':('Nuvens congelantes','mist',5,6,9,39,25,0,'sting bloom'),
 'sk':('Lótus de gelo','lotus',8,4,10,29,25,0,'low rise bloom'),
 'ult':('Jardim congelado','field',22,3,15,12,50,0,'bloom turn rise'),
 'f_lp':('Passo gelado','dash',1,5,4,57,0,230,'dash'),
 'f_lk':('Leques cruzados','cut',2,5,5,40,0,115,'turn sting'),
 'f_hv':('Valsa de neve','dance',5,4,8,35,0,90,'turn rise fall'),
 'f_sp':('Estilhaços de gelo','pillar',5,6,11,45,25,30,'rise fall'),
 'f_sk':('Deslizamento congelante','dash',6,5,8,34,25,320,'dash low turn'),
 'f_ult':('Princesas do gelo','clone',11,5,14,23,50,0,'bloom turn sting'),
 'cr_lp':('Leque rasteiro','cut',1,5,4,52,0,0,'low'),
 'cr_lk':('Varredura de neve','cut',2,5,5,36,0,0,'low turn'),
 'cr_hv':('Ascensão cristalina','rise',3,5,7,44,0,0,'low rise'),
 'cr_sp':('Vinhas congeladas','field',6,5,10,34,25,0,'low bloom'),
 'cr_sk':('Lótus dispersos','lotus',8,4,10,26,25,0,'low turn bloom'),
 'cr_ult':('Erupção de cristais','pillar',12,4,13,23,50,0,'low rise fall'),
 'air_lp':('Leque aéreo','cut',1,5,4,54,0,0,'sting'),
 'air_lk':('Giro aéreo','cut',2,5,5,38,0,0,'turn fall'),
 'air_hv':('Dança aérea','dance',4,4,7,36,0,0,'flutter turn fall'),
 'air_sp':('Sopro de neve','mist',5,5,9,39,25,0,'flutter sting'),
 'air_sk':('Lótus celeste','lotus',7,5,10,30,25,0,'flutter bloom'),
 'air_ult':('Chuva de estalactites','rain',12,4,13,24,50,0,'rise fall turn'),
 'air_d_lp':('Leque diagonal','cut',1,5,5,54,0,0,'fall'),
 'air_d_lk':('Giro descendente','dance',2,5,6,40,0,0,'fall turn'),
 'air_d_hv':('Queda congelante','rise',3,5,8,42,0,0,'fall low'),
 'air_d_sp':('Granizo','rain',5,5,10,38,25,0,'fall low'),
 'air_d_sk':('Tempestade de neve','mist',8,4,10,28,25,0,'flutter turn fall'),
 'air_d_ult':('Impacto glacial','pillar',12,5,13,24,50,0,'rise fall low'),
 'throw':('Desvio de leques','cut',1,5,5,90,0,0,'turn'),
 'sp_ult':('Arte Demoníaca: Inverno eterno','final',30,4,22,11,75,0,'bloom rise fall turn sting'),
 'sk_ult':('Filhos de cristal','clone',22,4,18,15,75,0,'bloom turn rise fall'),
 'hv_ult':('Tempestade de estalactites','rain',18,4,17,19,75,0,'rise turn fall bloom'),
 'air_sp_ult':('Inverno eterno celeste','final',22,4,13,14,75,0,'flutter rise turn fall'),
 'air_sk_ult':('Duplicatas glaciais aéreas','clone',16,4,15,19,75,0,'flutter bloom rise fall'),
 'air_hv_ult':('Avalanche de gelo','rain',16,4,15,19,75,0,'rise fall turn'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO_SPECS={
 'combo_lp_1':('Leque curto','cut',1,5,4,0,0,0,'sting'),
 'combo_lp_2':('Leque reverso','cut',1,5,4,0,0,0,'fall'),
 'combo_lp_3':('Giro ascendente','rise',1,5,5,0,0,0,'rise'),
 'combo_lp_4':('Leques cruzados','dance',1,5,6,0,0,0,'turn'),
 'combo_lk_1':('Passo rasteiro','cut',1,5,5,0,0,0,'low'),
 'combo_lk_2':('Leque duplo','cut',1,5,6,0,0,0,'turn'),
 'combo_lk_3':('Cristal descendente','pillar',1,5,7,0,0,0,'fall'),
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
    if not cfg: return dict(GUARD,ground=not air,ice_style='cut',ice_power=0.,ice_phase=0.,ice_u=u)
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
        if style in ('lotus','dance','field','final','clone','pillar','rain'):
            p['hip']=(p['hip'][0],p['hip'][1]-3*math.sin(math.pi*frac))
    else:
        q=(u-2/3)*3; last=animation(slot,2/3-1e-9,m); last={k:last[k] for k in GUARD}; p=mix(last,GUARD,q); power=max(0.,.7*(1-q*2)); phase=hits+q
        if air:
            # Last pose was already converted to the air coordinates. Undo before the common conversion.
            last['leg_f']=(last['leg_f'][0]-20,last['leg_f'][1]+28);last['leg_b']=(last['leg_b'][0]+15,last['leg_b'][1]+32);p=mix(last,GUARD,q)
    if air:
        p['leg_f']=(p['leg_f'][0]+20,p['leg_f'][1]-28);p['leg_b']=(p['leg_b'][0]-15,p['leg_b'][1]-32)
    if slot.startswith('cr_') and style!='charge': p['leg_f']=(max(42,p['leg_f'][0]),min(-25,p['leg_f'][1]));p['leg_b']=(min(-36,p['leg_b'][0]),p['leg_b'][1])
    return dict(p,ground=not air,ice_style=style,ice_phase=phase,ice_power=power,ice_u=u)

def build():
    moves={}; poses={}
    for slot,(name,style,hits,gap,start,damage,cost,adv,seq) in SPECS.items():
        air=slot.startswith('air_'); low=slot in ('cr_lp','cr_lk','cr_sp'); rec=20 if cost>=50 else 13 if cost else 10
        if style=='charge':
            m=AttackData(name,start,60,10)
        else:
            reach=275 if style in ('pillar','mist','field','final','clone','rain') else 175 if style in ('dash','lotus') else 115 if style=='dance' else 90
            m=AttackData(name,start,(hits-1)*gap+1 if hits>1 else 5,rec,damage=damage,
                         hitbox=(-12,48 if low else 135 if style=='rain' else 105,reach,46 if low else 135 if style=='rain' else 105),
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
    poses['intro']=[dict(GUARD,arm_f=(12,78),arm_b=(-12,56),sword_angle=65.),dict(GUARD,head=(0,1),arm_f=(35,148),arm_b=(-35,130),sword_angle=-85.),dict(POSE['bloom']),dict(GUARD)]
    poses['win']=[dict(GUARD,head=(0,1),arm_f=(22,148),arm_b=(-55,-35),sword_angle=-100.),dict(GUARD,head=(0,-1),arm_f=(30,152),arm_b=(-60,-40),sword_angle=-95.)]
    rig=dict(douma_sprite=True,scale=1.18,canvas_w=460,skin=(237,222,207),hair=(220,210,183),hair_style='aizen',eye=(175,143,230),torso=(152,37,56),under=(37,24,43),belt=(235,229,219),arm_up=(158,37,58),arm_lo=(237,222,207),leg_up=(188,182,173),leg_lo=(188,182,173),boot=(29,27,36),aura=(134,225,255),tz_style_finish=False)
    return CharacterData('douma','Douma','Demon Slayer','Arte Demoníaca de Gelo',accent=(134,225,255),max_health=3820,walk_speed=202,dash_speed=660,jump_velocity=530,stand_h=94,crouch_h=62,moves=moves,poses=poses,rig=rig)

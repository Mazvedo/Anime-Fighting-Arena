"""Gyomei Himejima — Respiração da Pedra."""
from attacks import AttackData
from characters.base import CharacterData
from dataclasses import replace
import math

GUARD=dict(lean=1.,head=(1,0),hip=(0,0),leg_f=(28,-4),leg_b=(-30,-5),arm_f=(22,150),arm_b=(-19,145),sword_angle=35.)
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
 'lp':('Toque da corrente','cut',1,5,6,46,0,0,'turn'),
 'lk':('Impacto baixo','cut',1,5,7,52,0,0,'low'),
 'hv':('Machado da montanha','slam',2,7,10,60,0,35,'rise fall'),
 'sp':('Primeira Forma: Serpentinita Bipolar','ring',5,6,12,49,25,0,'turn rise fall'),
 'sk':('Segunda Forma: Esmagamento Superior','slam',3,9,14,65,25,50,'rise fall low'),
 'ult':('Terceira Forma: Pele de Pedra','storm',10,5,15,43,50,0,'turn rise fall'),
 'f_lp':('Investida de pedra','dash',1,5,7,53,0,180,'dash'),
 'f_lk':('Retorno do machado','cut',2,6,8,44,0,100,'fall turn'),
 'f_hv':('Giro da corrente','ring',4,6,10,51,0,105,'turn fall rise'),
 'f_sp':('Quarta Forma: Rocha Vulcânica','dash',6,6,13,46,25,245,'dash turn fall'),
 'f_sk':('Impacto de granito','slam',3,8,13,68,25,130,'rise fall low'),
 'f_ult':('Quinta Forma: Arcos da Justiça','storm',12,5,16,42,50,105,'rise turn fall dash'),
 'cr_lp':('Corrente rasteira','cut',1,5,6,46,0,0,'low'),
 'cr_lk':('Varredura de pedra','cut',2,6,7,44,0,0,'low fall'),
 'cr_hv':('Ascensão da rocha','rise',2,7,9,61,0,0,'low rise'),
 'cr_sp':('Abalo terrestre','slam',4,7,12,53,25,0,'low rise fall'),
 'cr_sk':('Círculo de proteção','ring',5,6,11,45,25,0,'bloom turn low'),
 'cr_ult':('Terremoto da montanha','slam',10,6,15,47,50,0,'rise fall low'),
 'air_lp':('Corrente aérea','cut',1,5,6,48,0,0,'turn'),
 'air_lk':('Machado aéreo','cut',2,6,7,43,0,0,'fall turn'),
 'air_hv':('Giro de pedra celeste','ring',4,6,10,50,0,0,'flutter rise fall'),
 'air_d_hv':('Queda da montanha','slam',2,8,11,68,0,0,'fall low'),
 'air_sp':('Serpentinita aérea','ring',5,6,12,47,25,0,'flutter turn rise'),
 'air_sk':('Impacto celeste','slam',4,7,13,58,25,0,'rise fall'),
 'air_ult':('Arcos celestes','storm',10,5,14,43,50,0,'flutter turn fall'),
 'air_d_lp':('Corrente diagonal','cut',1,5,6,48,0,0,'fall'),
 'air_d_lk':('Duplo arco descendente','cut',2,6,7,44,0,0,'fall turn'),
 'air_d_sp':('Rocha em queda','slam',5,6,12,50,25,0,'flutter fall low'),
 'air_d_sk':('Giro descendente','ring',6,5,12,46,25,0,'flutter turn fall'),
 'air_d_ult':('Desabamento colossal','slam',12,5,15,44,50,0,'rise fall low'),
 'throw':('Impacto circular','cut',1,5,6,105,0,0,'turn'),
 'sk_ult':('Respiração da Pedra: Círculo Dourado','final',16,5,22,44,75,75,'bloom rise turn fall low'),
 'sp_ult':('Respiração da Pedra: Arcos da Justiça Final','final',20,5,26,42,75,135,'ready dash rise turn fall low'),
 'hv_ult':('Montanha Inabalável','storm',14,6,19,46,75,80,'rise turn fall low'),
 'air_sk_ult':('Círculo Dourado Celeste','final',16,5,12,44,75,0,'flutter rise turn fall'),
 'air_sp_ult':('Arcos da Justiça Celestes','final',18,5,12,43,75,0,'flutter dash turn fall'),
 'air_hv_ult':('Colapso da Montanha','storm',14,5,16,46,75,0,'rise fall turn'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO_SPECS={
 'combo_lp_1':('Corrente horizontal','cut',1,5,4,0,0,0,'turn'),
 'combo_lp_2':('Machado reverso','cut',1,5,4,0,0,0,'fall'),
 'combo_lp_3':('Arco da pedra','rise',1,5,5,0,0,0,'rise'),
 'combo_lp_4':('Impacto final','slam',1,5,6,0,0,0,'dash'),
 'combo_lk_1':('Varredura','cut',1,5,5,0,0,0,'low'),
 'combo_lk_2':('Giro de corrente','ring',1,5,6,0,0,0,'turn'),
 'combo_lk_3':('Machado descendente','slam',1,5,7,0,0,0,'fall'),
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
    if not cfg: return dict(GUARD,ground=not air,stone_style='cut',stone_power=0.,stone_phase=0.,stone_u=u)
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
        if style in ('ring','dance','storm','final','veil','slam'):
            p['hip']=(p['hip'][0],p['hip'][1]-3*math.sin(math.pi*frac))
    else:
        q=(u-2/3)*3; last=animation(slot,2/3-1e-9,m); last={k:last[k] for k in GUARD}; p=mix(last,GUARD,q); power=max(0.,.7*(1-q*2)); phase=hits+q
        if air:
            # Last pose was already converted to the air coordinates. Undo before the common conversion.
            last['leg_f']=(last['leg_f'][0]-20,last['leg_f'][1]+28);last['leg_b']=(last['leg_b'][0]+15,last['leg_b'][1]+32);p=mix(last,GUARD,q)
    if air:
        p['leg_f']=(p['leg_f'][0]+20,p['leg_f'][1]-28);p['leg_b']=(p['leg_b'][0]-15,p['leg_b'][1]-32)
    if slot.startswith('cr_') and style!='charge': p['leg_f']=(max(42,p['leg_f'][0]),min(-25,p['leg_f'][1]));p['leg_b']=(min(-36,p['leg_b'][0]),p['leg_b'][1])
    return dict(p,ground=not air,stone_style=style,stone_phase=phase,stone_power=power,stone_u=u,prayer=1. if not air and (u<.045 or (style=='final' and u<.13) or u>.97) else 0.)

def build():
    moves={}; poses={}
    for slot,(name,style,hits,gap,start,damage,cost,adv,seq) in SPECS.items():
        air=slot.startswith('air_'); low=slot in ('cr_lp','cr_lk','cr_sp'); rec=20 if cost>=50 else 13 if cost else 10
        if style=='charge':
            m=AttackData(name,start,60,10)
        else:
            reach=175 if style in ('storm','dash','ring','final','slam') else 135 if cost or style=='dance' else 105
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
    poses['intro']=[dict(GUARD,head=(1,2),prayer=1.),dict(GUARD,head=(1,-1),prayer=1.),dict(GUARD,arm_f=(42,105),arm_b=(-36,78),sword_angle=-20.,prayer=0.),dict(GUARD,prayer=1.)]
    poses['win']=[dict(GUARD,head=(1,-1),prayer=1.),dict(GUARD,head=(1,1),prayer=1.),dict(GUARD,head=(1,0),prayer=1.)]
    for pose in poses['idle']:pose['prayer']=1.
    rig=dict(gyomei_sprite=True,scale=1.43,canvas_w=460,skin=(222,164,113),hair=(27,27,32),hair_style='aizen',eye=(249,246,240),torso=(31,32,35),under=(61,47,83),belt=(230,228,221),arm_up=(35,35,38),arm_lo=(222,164,113),leg_up=(32,32,36),leg_lo=(228,228,220),boot=(84,65,48),aura=(239,203,96),tz_style_finish=False)
    return CharacterData('gyomei','Gyomei Himejima','Demon Slayer','Respiração da Pedra',accent=(239,203,96),max_health=3700,walk_speed=150,dash_speed=445,jump_velocity=500,stand_h=114,crouch_h=74,moves=moves,poses=poses,rig=rig)

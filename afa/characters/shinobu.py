"""Shinobu Kocho — insect-breathing swordswoman with poison and butterfly effects."""
from attacks import AttackData
from characters.base import CharacterData
from dataclasses import replace
import math

GUARD=dict(lean=6,head=(0,0),hip=(0,0),leg_f=(30,-9),leg_b=(-32,-12),arm_f=(43,132),arm_b=(16,122),sword_angle=-48.)
POSE={
 'guard':GUARD, 'idle':GUARD,
 'ready':dict(GUARD,lean=-10,leg_f=(32,-18),leg_b=(-32,-5),arm_f=(-46,92),arm_b=(-48,16),sword_angle=-12.),
 'sting':dict(GUARD,lean=34,hip=(3,2),leg_f=(56,-28),leg_b=(-47,-30),arm_f=(92,91),arm_b=(-100,-60),sword_angle=-3.),
 'rise':dict(GUARD,lean=-14,leg_f=(38,-42),leg_b=(-29,-5),arm_f=(142,156),arm_b=(-70,-12),sword_angle=-75.),
 'fall':dict(GUARD,lean=30,hip=(3,4),leg_f=(46,-27),leg_b=(-39,-10),arm_f=(62,48),arm_b=(-65,-24),sword_angle=58.),
 'low':dict(GUARD,lean=51,hip=(5,6),leg_f=(78,-36),leg_b=(-48,-28),arm_f=(74,83),arm_b=(-75,-35),sword_angle=8.),
 'dash':dict(GUARD,lean=48,hip=(3,4),leg_f=(66,-32),leg_b=(-62,-27),arm_f=(94,92),arm_b=(-110,-70),sword_angle=-5.),
 'flutter':dict(GUARD,lean=-17,leg_f=(110,-23),leg_b=(-50,-62),arm_f=(139,166),arm_b=(-115,-70),sword_angle=-65.),
 'turn':dict(GUARD,lean=18,leg_f=(44,-40),leg_b=(-53,-32),arm_f=(86,68),arm_b=(-110,-95),sword_angle=20.),
 'bloom':dict(GUARD,lean=24,leg_f=(48,-28),leg_b=(-40,-20),arm_f=(103,98),arm_b=(-86,-48),sword_angle=-5.),
 'charge':dict(GUARD,lean=-5,arm_f=(36,134),arm_b=(13,145),sword_angle=-70.),
}
SPECS={
 'lp':('Agulhada curta','sting',1,4,4,32,0,0,'sting'),
 'lk':('Corte leve','cut',1,4,6,46,0,0,'fall'),
 'hv':('Dança da borboleta','dance',5,5,8,28,0,90,'sting rise fall'),
 'sp':('Respiração do Inseto: Ferrão','poison',4,6,10,38,20,145,'sting dash fall'),
 'sk':('Capricho das asas','flutter',6,5,11,30,22,155,'flutter rise fall'),
 'ult':('Dança da centopeia','poison',9,5,18,36,50,120,'dash sting rise fall'),
 'f_lp':('Estoque veloz','sting',1,4,5,40,0,220,'dash sting'),
 'f_lk':('Salto cortante','cut',1,4,6,50,0,210,'dash rise'),
 'f_hv':('Dança da libélula','dance',7,5,10,26,0,260,'sting rise fall flutter'),
 'f_sp':('Borboleta perfurante','poison',7,5,12,31,24,285,'dash sting bloom'),
 'f_sk':('Voo delicado','flutter',7,5,12,30,24,300,'flutter turn fall'),
 'f_ult':('Dança das borboletas','storm',14,4,22,26,70,260,'dash sting flutter fall'),
 'cr_lp':('Picada baixa','sting',1,4,4,30,0,0,'low'),
 'cr_lk':('Arco baixo','cut',1,4,6,43,0,0,'low fall'),
 'cr_hv':('Subida venenosa','rise',3,6,8,52,0,0,'low rise'),
 'cr_sp':('Veneno rasteiro','poison',4,6,10,41,20,110,'low sting'),
 'cr_sk':('Concentração total','charge',0,1,6,0,0,0,'charge'),
 'cr_ult':('Jardim das asas','bloom',10,5,20,38,60,0,'bloom flutter'),
 'air_lp':('Picada aérea','sting',1,4,4,36,0,0,'sting'),
 'air_lk':('Corte aéreo','cut',1,4,6,49,0,0,'rise'),
 'air_hv':('Dança aérea','dance',4,5,8,40,0,0,'rise sting fall'),
 'air_d_hv':('Mergulho perfurante','sting',2,8,10,68,0,0,'fall'),
 'air_sp':('Perfume venenoso','poison',4,6,10,41,20,0,'sting bloom'),
 'air_sk':('Voo da borboleta','flutter',5,6,10,39,22,0,'flutter turn'),
 'air_ult':('Assalto do inseto','storm',8,5,16,36,50,0,'dash sting flutter'),
 'air_d_lp':('Picada descendente','sting',1,4,5,44,0,0,'fall'),
 'air_d_lk':('Corte descendente','cut',2,5,6,35,0,0,'fall rise'),
 'air_d_sp':('Espiral de asas','flutter',6,5,9,36,24,0,'flutter turn fall'),
 'air_d_sk':('Mariposa veloz','poison',5,6,10,46,28,0,'dash sting fall'),
 'air_d_ult':('Jardim descendente','storm',12,5,16,42,65,0,'flutter bloom fall'),
 'throw':('Toque letal','sting',1,4,6,100,0,0,'sting'),
 'sk_ult':('Dança final das borboletas','storm',14,4,24,28,85,120,'flutter turn sting fall'),
 'sp_ult':('Dança da Vespa: verdadeiro ferrão','poison',20,4,26,24,100,150,'dash sting bloom flutter fall'),
 'hv_ult':('Asas fluorescentes','bloom',15,4,18,26,85,160,'bloom flutter rise fall'),
 'air_sk_ult':('Voo final','storm',12,4,8,34,85,0,'flutter sting fall'),
 'air_sp_ult':('Ferrão celeste','poison',20,4,8,22,100,0,'sting bloom flutter'),
 'air_hv_ult':('Borboletas descendentes','bloom',15,4,8,26,85,0,'bloom fall rise'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO_SPECS={
 'combo_lp_1':('Picada 1','sting',1,5,4,0,0,0,'sting'),
 'combo_lp_2':('Picada 2','sting',1,5,4,0,0,0,'rise'),
 'combo_lp_3':('Corte gracioso','cut',1,5,5,0,0,0,'fall'),
 'combo_lp_4':('Perfuração final','poison',1,5,6,0,0,0,'bloom'),
 'combo_lk_1':('Corte leve','cut',1,5,5,0,0,0,'fall'),
 'combo_lk_2':('Voo curto','flutter',1,5,6,0,0,0,'flutter'),
 'combo_lk_3':('Picada final','sting',1,5,7,0,0,0,'sting'),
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
 'sting':POSE['ready'], 'dash':dict(POSE['ready'],lean=24,leg_f=(59,-32),leg_b=(-45,-18)),
 'rise':dict(POSE['low'],arm_f=(35,22),sword_angle=78.),
 'fall':dict(POSE['ready'],arm_f=(155,167),sword_angle=-105.),
 'low':dict(POSE['low'],arm_f=(-35,88),sword_angle=4.),
 'flutter':dict(POSE['ready'],lean=-13,arm_f=(64,155),sword_angle=-115.,leg_f=(68,-44),leg_b=(-48,-42)),
 'turn':dict(POSE['ready'],arm_f=(-60,140),sword_angle=-118.),
 'bloom':dict(POSE['ready'],arm_f=(28,150),sword_angle=-47.),
}
FOLLOW={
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
    if not cfg: return dict(GUARD,ground=not air,shin_style='cut',shin_power=0.,shin_phase=0.,shin_u=u)
    name,style,hits,gap,start,damage,cost,adv,seq=cfg; keys=seq.split()
    if slot in ('sp_ult','air_sp_ult','il_ult','air_il_ult'): style='moon'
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
        if style in ('flutter','dance','storm','moon'):
            p['hip']=(p['hip'][0],p['hip'][1]-3*math.sin(math.pi*frac))
    else:
        q=(u-2/3)*3; last=animation(slot,2/3-1e-9,m); last={k:last[k] for k in GUARD}; p=mix(last,GUARD,q); power=max(0.,.7*(1-q*2)); phase=hits+q
        if air:
            # Last pose was already converted to the air coordinates. Undo before the common conversion.
            last['leg_f']=(last['leg_f'][0]-20,last['leg_f'][1]+28);last['leg_b']=(last['leg_b'][0]+15,last['leg_b'][1]+32);p=mix(last,GUARD,q)
    if air:
        p['leg_f']=(p['leg_f'][0]+20,p['leg_f'][1]-28);p['leg_b']=(p['leg_b'][0]-15,p['leg_b'][1]-32)
    if slot.startswith('cr_') and style!='charge': p['leg_f']=(max(42,p['leg_f'][0]),min(-25,p['leg_f'][1]));p['leg_b']=(min(-36,p['leg_b'][0]),p['leg_b'][1])
    return dict(p,ground=not air,shin_style=style,shin_phase=phase,shin_power=power,shin_u=u)

def build():
    moves={}; poses={}
    for slot,(name,style,hits,gap,start,damage,cost,adv,seq) in SPECS.items():
        air=slot.startswith('air_'); low=slot in ('cr_lp','cr_lk','cr_sp'); rec=20 if cost>=50 else 13 if cost else 10
        if style=='charge':
            m=AttackData(name,start,60,10)
        else:
            reach=140 if style in ('storm','poison','bloom') else 112 if cost else 82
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
    rig=dict(shinobu_sprite=True,skin=(238,221,210),hair=(30,28,54),hair_style='aizen',eye=(145,110,232),torso=(20,22,58),under=(20,22,58),belt=(216,220,226),arm_up=(238,221,210),arm_lo=(238,221,210),leg_up=(28,30,66),leg_lo=(232,236,232),boot=(72,66,138),glove=None,armor=None,aura=(190,100,255),canvas_w=220,scale=1.0)
    return CharacterData('shinobu','Shinobu Kocho','Demon Slayer','Respiração do Inseto',accent=(188,116,255),max_health=2300,walk_speed=178,dash_speed=520,jump_velocity=500,moves=moves,poses=poses,rig=rig)

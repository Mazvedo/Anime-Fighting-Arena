"""Zenitsu Agatsuma — stylized thunder-themed arcade character."""
from attacks import AttackData
from characters.base import CharacterData
from dataclasses import replace
import math

GUARD=dict(lean=5,arm_f=(32,124),arm_b=(16,139),leg_f=(28,-10),leg_b=(-29,-12),sword_angle=-108.)
POSE={
 'guard':GUARD,
 'ready':dict(GUARD,lean=-8,arm_f=(-15,145),sword_angle=-116.),
 'slash':dict(GUARD,lean=30,arm_f=(92,88),arm_b=(55,110),sword_angle=8.),
 'rise':dict(GUARD,lean=-9,arm_f=(135,163),arm_b=(82,153),sword_angle=-105.),
 'fall':dict(GUARD,lean=38,arm_f=(62,49),arm_b=(53,68),sword_angle=52.),
 'low':dict(GUARD,lean=42,hip=(4,6),leg_f=(68,-36),leg_b=(-24,-18),arm_f=(65,61),sword_angle=12.),
 'dash':dict(GUARD,lean=44,arm_f=(-32,25),arm_b=(-25,0),leg_f=(45,-25),leg_b=(-48,-17),sword_angle=-155.),
 'wheel':dict(GUARD,lean=36,arm_f=(110,140),leg_f=(97,-25),leg_b=(-46,-75),sword_angle=-80.),
 'turn':dict(GUARD,lean=-20,arm_f=(42,156),arm_b=(34,142),leg_f=(64,-35),leg_b=(-50,-22),sword_angle=-174.),
 'thrust':dict(GUARD,lean=25,arm_f=(94,94),arm_b=(52,105),sword_angle=-3.),
 'charge':dict(GUARD,lean=1,arm_f=(30,145),arm_b=(38,145),sword_angle=-75.),
}
# name, effect, hits, interval, startup, damage, energy, advance, animation keys
SPECS={
 'lp':('Clarão dourado','cut',1,4,4,33,0,0,'slash'),
 'lk':('Arco relâmpago','cut',1,4,6,47,0,0,'rise'),
 'hv':('Sequência elétrica','cross',4,5,8,30,0,100,'slash rise fall'),
 'sp':('Primeira Forma: Trovão e Relâmpago','dash',2,6,13,65,20,650,'dash slash'),
 'sk':('Seis Dobras','zigzag',6,6,13,37,25,460,'dash rise slash'),
 'ult':('Oito Dobras','zigzag',8,6,19,48,55,570,'dash slash rise fall'),
 'f_lp':('Clarão em avanço','cut',1,4,5,41,0,300,'dash slash'),
 'f_lk':('Crescente dourado','cut',1,4,6,54,0,260,'rise'),
 'f_hv':('Descarga rápida','cross',5,5,9,31,0,290,'dash slash fall'),
 'f_sp':('Velocidade Divina','dash',2,8,10,80,28,750,'dash thrust slash'),
 'f_sk':('Relâmpagos em cadeia','zigzag',7,5,12,36,30,500,'dash rise fall'),
 'f_ult':('Tempestade de trovão','zigzag',22,5,24,23,75,600,'dash thrust slash'),
 'cr_lp':('Faísca rasteira','cut',1,4,4,30,0,0,'low'),
 'cr_lk':('Arco rasteiro','cut',1,4,6,43,0,0,'low slash'),
 'cr_hv':('Clarão ascendente','pillar',3,6,9,45,0,0,'low rise'),
 'cr_sp':('Descarga terrestre','pillar',4,6,12,45,20,0,'low rise fall'),
 'cr_sk':('Concentração total','charge',0,1,6,0,0,0,'charge'),
 'cr_ult':('Coluna de trovão','pillar',9,5,20,54,60,0,'rise fall'),
 'air_lp':('Crescente aéreo','cut',1,4,4,35,0,0,'slash'),
 'air_lk':('Arco aéreo','cut',1,4,6,49,0,0,'rise'),
 'air_hv':('Cruz elétrica','cross',4,5,8,40,0,0,'rise slash fall'),
 'air_d_hv':('Raio descendente','pillar',2,8,10,69,0,0,'fall'),
 'air_sp':('Trovão aéreo','dash',3,6,10,45,20,450,'dash slash'),
 'air_sk':('Tempestade de faíscas','zigzag',5,6,11,41,25,0,'wheel rise fall'),
 'air_ult':('Tempestade dourada','zigzag',8,6,16,48,55,0,'dash slash rise fall'),
 'air_d_lp':('Faísca descendente','cut',1,4,5,43,0,0,'fall'),
 'air_d_lk':('Cruz descendente','cross',2,6,7,35,0,0,'fall rise'),
 'air_d_sp':('Raio em queda','pillar',5,5,9,39,24,0,'rise fall'),
 'air_d_sk':('Descarga aérea','pillar',5,6,10,50,28,0,'rise fall low'),
 'air_d_ult':('Queda da tempestade','pillar',12,5,16,46,65,0,'rise fall thrust'),
 'throw':('Clarão de retorno','cut',1,4,7,100,0,0,'turn slash'),
 'sk_ult':('Velocidade Divina: tempestade','zigzag',15,4,24,39,85,600,'dash slash rise fall'),
 'sp_ult':('Honoikazuchi no Kami','dragon',2,14,26,290,100,660,'dash thrust slash fall'),
 'hv_ult':('Trovão contínuo','cross',15,4,18,35,85,480,'slash rise fall'),
 'air_sk_ult':('Tempestade aérea','zigzag',13,5,8,40,85,0,'dash rise fall'),
 'air_sp_ult':('Deus do Trovão aéreo','dragon',2,14,12,260,100,0,'dash thrust slash fall'),
 'air_hv_ult':('Céu elétrico','cross',15,4,8,35,85,0,'slash rise fall'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO_SPECS={
 'combo_lp_1':('Faísca inicial','cut',1,5,4,0,0,0,'slash'),
 'combo_lp_2':('Arco ascendente','cut',1,5,4,0,0,0,'rise'),
 'combo_lp_3':('Cruz dourada','cross',1,5,4,0,0,0,'fall'),
 'combo_lp_4':('Clarão final','dash',1,5,6,0,0,0,'dash'),
 'combo_lk_1':('Arco dourado','cut',1,5,7,0,0,0,'rise'),
 'combo_lk_2':('Faísca baixa','cut',1,5,7,0,0,0,'low'),
 'combo_lk_3':('Crescente final','cross',1,5,9,0,0,0,'fall'),
}
def spec(slot):return SPECS.get(ALIASES.get(slot,slot)) or COMBO_SPECS.get(slot)
DASH_STYLES = ('dash','zigzag','dragon')
def dash_spec(slot):
    cfg=spec(slot)
    return cfg if cfg and cfg[1] in DASH_STYLES else None

# Each pulse has a short charge, a three-frame streak and a planted follow-through.
DASH_CROUCH=dict(GUARD,lean=50,hip=(3,11),leg_f=(67,-43),leg_b=(-45,-30),arm_f=(-14,55),arm_b=(-5,76),sword_angle=-168.)
DASH_STREAK=dict(GUARD,lean=62,hip=(4,9),leg_f=(77,-31),leg_b=(-65,-23),arm_f=(71,65),arm_b=(39,71),sword_angle=-9.)
DASH_END=dict(GUARD,lean=31,hip=(3,4),leg_f=(66,-25),leg_b=(-48,-25),arm_f=(52,42),arm_b=(33,65),sword_angle=23.)
def mix(a,b,t):
 t=max(0,min(1,t)); t=t*t*(3-2*t); o=dict(a)
 for k,v in b.items():
  x=a.get(k,v)
  if k=='sword_angle':o[k]=x+((v-x+180)%360-180)*t
  else:o[k]=tuple(i+(j-i)*t for i,j in zip(x,v)) if isinstance(v,tuple) else x+(v-x)*t if isinstance(v,(float,int)) else v
 return o

# Choreography in animation coordinates, with anticipation, accent and follow-through.
# These are stylized sprite poses, not physical techniques.
SWINGS={
 'slash':(-148, -8, 76), 'rise':(94,-75,-158), 'fall':(-145,32,105),
 'low':(158,10,-32), 'dash':(-166,-22,62), 'thrust':(-48,0,24),
 'turn':(-170,-5,180), 'wheel':(-145,15,215),
}
WINDUP={
 'slash':dict(GUARD,lean=-15,arm_f=(-70,160),arm_b=(12,155)),
 'rise':dict(GUARD,lean=28,arm_f=(38,28),arm_b=(25,54),leg_f=(48,-28)),
 'fall':dict(GUARD,lean=-12,arm_f=(152,180),arm_b=(138,168)),
 'low':dict(GUARD,lean=32,arm_f=(-45,-12),arm_b=(30,120),leg_f=(70,-39)),
 'thrust':dict(GUARD,lean=1,arm_f=(26,150),arm_b=(18,150)),
}
FOLLOW={
 'slash':dict(POSE['slash'],lean=22,arm_f=(48,58),arm_b=(40,80)),
 'rise':dict(POSE['rise'],arm_f=(150,205),arm_b=(105,170)),
 'fall':dict(POSE['fall'],lean=28,arm_f=(38,23),arm_b=(34,45)),
 'low':dict(POSE['low'],arm_f=(78,110)),
}

def swing_pose(key,t):
    t=max(0.,min(1.,t)); prep=dict(WINDUP.get(key,POSE['ready'])); end=dict(FOLLOW.get(key,POSE[key])); mid=dict(POSE[key])
    a,b,c=SWINGS.get(key,SWINGS['slash']); prep['sword_angle']=a;mid['sword_angle']=b;end['sword_angle']=c
    if t<.52:return mix(prep,mid,t/.52)
    return mix(mid,end,(t-.52)/.48)

def animation(slot,u,m):
    cfg=spec(slot);u=max(0.,min(1.,u));air=slot.startswith('air_') or slot=='d_air_hv'
    if not cfg:return dict(GUARD,ground=not air)
    name,style,hits,gap,start,damage,cost,adv,seq=cfg;keys=seq.split()
    if style in DASH_STYLES:
        if u<1/3:
            q=u*3; p=mix(GUARD,DASH_CROUCH,min(1.,q*1.8)); power=.18+.82*q*q; phase=0.
            if q*m.startup>=m.startup-2: p=mix(DASH_CROUCH,DASH_STREAK,(q*m.startup-m.startup+2)/2)
        elif u<2/3:
            elapsed=(u-1/3)*3*m.active
            phase=elapsed/max(1,gap); beat=elapsed%max(1,gap)
            if beat<1.1: p=DASH_STREAK.copy()
            elif beat<2.3:p=mix(DASH_STREAK,DASH_END,(beat-1.1)/1.2)
            else:p=mix(DASH_END,DASH_CROUCH,min(1.,(beat-2.3)/max(1.,gap-2.3)))
            if beat>=gap-2: p=mix(p,DASH_STREAK,(beat-gap+2)/2)
            power=1. if beat<2.3 else .65; 
        else:
            q=(u-2/3)*3;p=mix(DASH_END,GUARD,min(1.,max(0.,(q-.2)/.8)));power=max(0.,1-q*1.9);phase=hits+q
        return dict(p,ground=not air,tan_style=style,tan_phase=phase,tan_power=power,tan_u=u,tan_twohand=True)
    if style=='charge':
        q=min(1.,u*3,(1-u)*3);p=mix(GUARD,POSE['charge'],q)
        return dict(p,ground=not air,tan_style=style,tan_phase=u*3,tan_power=q,tan_u=u)
    if u<1/3:
        q=u*3; target=swing_pose(keys[0],.36)
        if style in ('dash','zigzag','dragon'): target=mix(target,POSE['low'],.75)
        if style in ('wheel','firewheel','spiral'):target['sword_angle']=-145
        p=mix(GUARD,target,q);power=max(0.,(q-.68)/.32)*.50;phase=0.
    elif u<2/3:
        q=(u-1/3)*3;f=min(m.active-1e-6,q*m.active);i=min(max(0,hits-1),int(f/max(1,gap)))
        frac=(f-i*gap)/max(1,gap) if hits>1 else q
        # Impact starts near the bright accent; animate through the rest of the arc,
        # then blend into the next accent without a discontinuous wrist snap.
        key=keys[i%len(keys)]
        if style=='final' and i>=hits-3:key='fall'
        if frac<.50 or i>=hits-1:
            p=swing_pose(key,.36+.64*min(1.,frac/.65))
        else:
            next_key=keys[(i+1)%len(keys)]
            if style=='final' and i+1>=hits-3:next_key='fall'
            p=mix(swing_pose(key,.36+.64*min(1.,frac/.65)),swing_pose(next_key,.36),(frac-.50)*2)
        if style in ('wheel','firewheel','spiral'):
            p['sword_angle']=-145+360*(q*max(1.,hits/4));p['lean']+=14*math.sin(q*math.tau*max(1.,hits/4))
        power=.78+.22*math.sin(math.pi*min(1.,frac));phase=q
    else:
        q=(u-2/3)*3;last=animation(slot,2/3-1e-7,m)
        prev={k:last[k] for k in GUARD if k in last};end=swing_pose('fall' if style=='final' else keys[(max(1,hits)-1)%len(keys)],1)
        if style in ('wheel','firewheel','spiral'):end['sword_angle']=last['sword_angle']+50
        p=mix(prev,end,q/.28) if q<.28 else mix(end,GUARD,(q-.28)/.72)
        power=max(0.,1-q*2.1);phase=1+q
    if slot.startswith('combo_'):power*=.82
    p['tan_twohand']=style not in ('cut',) or slot.startswith('combo_')
    return dict(p,ground=not air,tan_style=style,tan_phase=phase,tan_power=power,tan_u=u)

def build():
 moves={};poses={}
 for slot,(name,style,hits,gap,start,damage,cost,adv,seq) in SPECS.items():
  air=slot.startswith('air_'); low=slot in ('cr_lp','cr_lk','cr_sp');rec=20 if cost>=50 else 13 if cost else 10
  if style=='charge':m=AttackData(name,start,60,10)
  else:
   reach=145 if style in ('dragon','dash','zigzag','pillar') else 110 if cost else 82
   m=AttackData(name,start,(hits-1)*gap+1 if hits>1 else 5,rec,damage=damage,hitbox=(-14,52 if low else 96,reach,48 if low else 95),level='low' if low else 'overhead' if air else 'mid',hitstun=24,blockstun=14,knockback=250 if cost else 150,block_knockback=8 if hits>1 else 65,hitstop=1 if hits>1 else 6,rehit=gap if hits>1 else 0,move_vx=0 if style in DASH_STYLES else adv,move_window=(0,start) if adv and style not in DASH_STYLES else None,launch=(200,180) if cost or slot.endswith('hv') else None,knockdown=bool(cost or slot.endswith('hv')),hover_air=air,cost=cost,spark='heavy' if cost or hits>1 else 'medium',shake=.45 if cost>=50 else .16,scaling_floor=.52,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
  moves[slot]=m;poses[slot]=[animation(slot,u,m) for u in (0,.35,.65,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=[animation(dst,u,moves[dst]) for u in (0,.35,.65,1)]
 poses['idle']=[dict(GUARD,lean=10+i,sword_angle=-57.) for i in (0,1,0,-1)]
 rig=dict(zenitsu_sprite=True,skin=(236,190,156),hair=(251,191,50),hair_style='aizen',eye=(158,102,43),torso=(52,29,37),under=(37,25,32),belt=(225,222,215),arm_up=(247,160,38),arm_lo=(49,35,41),leg_up=(56,34,42),leg_lo=(221,220,212),boot=(98,42,47),glove=None,armor=None,aura=(255,207,48),canvas_w=200,scale=1.02)
 return CharacterData('zenitsu','Zenitsu Agatsuma','Demon Slayer','Respiração do Trovão',accent=(255,193,44),max_health=2500,walk_speed=184,dash_speed=620,jump_velocity=480,moves=moves,poses=poses,rig=rig)

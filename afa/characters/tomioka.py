"""Giyu Tomioka — water-breathing swordsman based on the supplied video."""
from attacks import AttackData
from characters.base import CharacterData
from dataclasses import replace
import math

GUARD=dict(lean=8,arm_f=(46,136),arm_b=(30,142),leg_f=(32,-8),leg_b=(-33,-12),sword_angle=-50.)
POSE={
 'guard':GUARD,
 'ready':dict(GUARD,lean=-7,arm_f=(-12,144),arm_b=(8,149),sword_angle=-118.),
 'slash':dict(GUARD,lean=28,arm_f=(88,88),arm_b=(52,108),sword_angle=6.),
 'rise':dict(GUARD,lean=-11,arm_f=(128,160),arm_b=(80,148),sword_angle=-104.),
 'fall':dict(GUARD,lean=36,arm_f=(64,50),arm_b=(56,72),sword_angle=56.),
 'low':dict(GUARD,lean=40,hip=(4,6),leg_f=(66,-36),leg_b=(-22,-16),arm_f=(64,62),arm_b=(40,94),sword_angle=10.),
 'dash':dict(GUARD,lean=42,arm_f=(-28,30),arm_b=(-20,4),leg_f=(48,-25),leg_b=(-48,-18),sword_angle=-156.),
 'wheel':dict(GUARD,lean=34,arm_f=(108,138),arm_b=(68,132),leg_f=(95,-26),leg_b=(-44,-72),sword_angle=-82.),
 'turn':dict(GUARD,lean=-19,arm_f=(38,154),arm_b=(30,142),leg_f=(62,-34),leg_b=(-48,-22),sword_angle=-174.),
 'thrust':dict(GUARD,lean=24,arm_f=(92,92),arm_b=(52,104),sword_angle=-1.),
 'charge':dict(GUARD,lean=0,arm_f=(28,144),arm_b=(36,144),sword_angle=-76.),
}
SPECS={
 'lp':('Corte calmo','cut',1,4,5,34,0,0,'slash'),
 'lk':('Corte reverso','cut',1,4,7,47,0,0,'fall'),
 'hv':('Sequência de água','water',6,5,9,28,0,85,'slash rise fall low'),
 'sp':('Respiração da Água: corrente fluida','water',5,6,11,37,20,165,'slash low rise fall'),
 'sk':('Roda d’água','wheel',5,6,10,42,22,175,'wheel turn fall'),
 'ult':('Nona Forma: Calmaria','calm',10,6,18,42,50,80,'thrust slash rise fall'),
 'f_lp':('Corte em avanço','cut',1,4,5,41,0,245,'dash slash'),
 'f_lk':('Retorno veloz','cut',1,4,7,55,0,235,'dash rise'),
 'f_hv':('Oitavo corte','water',7,5,10,31,0,275,'slash fall rise'),
 'f_sp':('Dragão d’água','stream',8,5,13,32,26,300,'dash slash rise fall'),
 'f_sk':('Maré crescente','wheel',6,6,12,44,25,250,'turn wheel fall'),
 'f_ult':('Fluxo impiedoso','torrent',16,4,22,30,70,290,'dash thrust slash fall'),
 'cr_lp':('Corte baixo','cut',1,4,5,33,0,0,'low'),
 'cr_lk':('Arco rasteiro','cut',1,4,7,45,0,0,'low slash'),
 'cr_hv':('Corte ascendente','rise',3,6,9,55,0,0,'low rise'),
 'cr_sp':('Fluxo rasteiro','water',4,6,10,46,20,145,'low slash'),
 'cr_sk':('Concentração total','charge',0,1,6,0,0,0,'charge'),
 'cr_ult':('Cachoeira cortante','falls',11,5,20,44,65,0,'rise fall'),
 'air_lp':('Corte aéreo','cut',1,4,4,38,0,0,'slash'),
 'air_lk':('Corte aéreo reverso','cut',1,4,6,51,0,0,'rise'),
 'air_hv':('Sequência aérea','water',5,5,8,42,0,0,'rise slash fall'),
 'air_d_hv':('Corte descendente','falls',2,8,10,71,0,0,'fall'),
 'air_sp':('Cruz d’água','cross',4,6,10,43,20,0,'slash fall'),
 'air_sk':('Roda d’água aérea','wheel',5,6,11,42,22,0,'wheel turn fall'),
 'air_ult':('Calmaria aérea','calm',9,6,16,40,50,0,'thrust rise fall'),
 'air_d_lp':('Pétala d’água','cut',1,4,5,44,0,0,'fall'),
 'air_d_lk':('Arco de retorno','cross',2,6,7,35,0,0,'fall rise'),
 'air_d_sp':('Moinho d’água','spiral',6,5,9,39,24,0,'wheel turn rise'),
 'air_d_sk':('Catarata descendente','falls',5,6,10,49,28,0,'rise fall low'),
 'air_d_ult':('Mar revolto descendente','torrent',12,5,16,45,65,0,'rise fall thrust'),
 'throw':('Desvio e corte','cut',1,4,7,100,0,0,'turn slash'),
 'sk_ult':('Décima Forma: fluxo contínuo','torrent',12,5,24,40,85,130,'rise slash turn fall'),
 'sp_ult':('Calmaria absoluta','calm',22,4,26,24,100,130,'thrust slash rise turn fall wheel'),
 'hv_ult':('Dança circular da água','wheel',16,4,18,27,85,155,'turn wheel slash fall'),
 'air_sk_ult':('Fluxo contínuo aéreo','torrent',12,5,8,39,85,0,'wheel rise fall'),
 'air_sp_ult':('Calmaria aérea absoluta','calm',22,4,8,23,100,0,'thrust rise turn fall wheel'),
 'air_hv_ult':('Dança circular aérea','wheel',16,4,8,27,85,0,'turn wheel slash fall'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO_SPECS={
 'combo_lp_1':('Corte inicial','cut',1,5,4,0,0,0,'slash'),
 'combo_lp_2':('Corte ascendente','cut',1,5,4,0,0,0,'rise'),
 'combo_lp_3':('Arco azul','cross',1,5,4,0,0,0,'thrust'),
 'combo_lp_4':('Corte final','water',1,5,6,0,0,0,'fall'),
 'combo_lk_1':('Corte diagonal','cut',1,5,7,0,0,0,'fall'),
 'combo_lk_2':('Arco ascendente','water',1,5,7,0,0,0,'rise'),
 'combo_lk_3':('Corte circular','wheel',1,5,9,0,0,0,'turn'),
}
def spec(slot): return SPECS.get(ALIASES.get(slot,slot)) or COMBO_SPECS.get(slot)
def mix(a,b,t):
 t=max(0,min(1,t)); t=t*t*(3-2*t); o=dict(a)
 for k,v in b.items():
  x=a.get(k,v)
  if k=='sword_angle': o[k]=x+((v-x+180)%360-180)*t
  else: o[k]=tuple(i+(j-i)*t for i,j in zip(x,v)) if isinstance(v,tuple) else x+(v-x)*t if isinstance(v,(float,int)) else v
 return o
SWINGS={
 'slash':(-148,-8,74),'rise':(94,-76,-158),'fall':(-145,34,108),
 'low':(158,10,-30),'dash':(-166,-22,60),'thrust':(-44,0,20),
 'turn':(-170,-5,180),'wheel':(-145,14,214),
}
WINDUP={
 'slash':dict(GUARD,lean=-14,arm_f=(-68,160),arm_b=(10,154)),
 'rise':dict(GUARD,lean=28,arm_f=(36,30),arm_b=(24,54),leg_f=(46,-28)),
 'fall':dict(GUARD,lean=-12,arm_f=(150,180),arm_b=(136,168)),
 'low':dict(GUARD,lean=32,arm_f=(-44,-10),arm_b=(28,118),leg_f=(68,-39)),
 'thrust':dict(GUARD,lean=0,arm_f=(24,150),arm_b=(16,149)),
}
FOLLOW={
 'slash':dict(POSE['slash'],lean=20,arm_f=(46,58),arm_b=(38,80)),
 'rise':dict(POSE['rise'],arm_f=(146,205),arm_b=(101,168)),
 'fall':dict(POSE['fall'],lean=28,arm_f=(38,24),arm_b=(34,45)),
 'low':dict(POSE['low'],arm_f=(76,108)),
}
def swing_pose(key,t):
    t=max(0.,min(1.,t)); prep=dict(WINDUP.get(key,POSE['ready'])); end=dict(FOLLOW.get(key,POSE[key])); mid=dict(POSE[key])
    a,b,c=SWINGS.get(key,SWINGS['slash']); prep['sword_angle']=a; mid['sword_angle']=b; end['sword_angle']=c
    if t<.52: return mix(prep,mid,t/.52)
    return mix(mid,end,(t-.52)/.48)

def animation(slot,u,m):
    cfg=spec(slot);u=max(0.,min(1.,u));air=slot.startswith('air_') or slot=='d_air_hv'
    if not cfg:return dict(GUARD,ground=not air)
    name,style,hits,gap,start,damage,cost,adv,seq=cfg; keys=seq.split()
    if style=='charge':
        q=min(1.,u*3,(1-u)*3); p=mix(GUARD,POSE['charge'],q)
        return dict(p,ground=not air,tomi_style=style,tomi_phase=u*3,tomi_power=q,tomi_u=u)
    if u<1/3:
        q=u*3; target=swing_pose(keys[0],.36)
        if style in ('wheel','spiral'): target['sword_angle']=-145
        p=mix(GUARD,target,q); power=max(0.,(q-.68)/.32)*.50; phase=0.
    elif u<2/3:
        q=(u-1/3)*3; f=min(m.active-1e-6,q*m.active); i=min(max(0,hits-1),int(f/max(1,gap)))
        frac=(f-i*gap)/max(1,gap) if hits>1 else q; key=keys[i%len(keys)]
        if style=='calm' and i>=hits-3: key='thrust'
        if frac<.50 or i>=hits-1: p=swing_pose(key,.36+.64*min(1.,frac/.65))
        else:
            next_key=keys[(i+1)%len(keys)]
            if style=='calm' and i+1>=hits-3: next_key='thrust'
            p=mix(swing_pose(key,.36+.64*min(1.,frac/.65)),swing_pose(next_key,.36),(frac-.50)*2)
        if style in ('wheel','spiral'):
            p['sword_angle']=-145+360*(q*max(1.,hits/4)); p['lean']+=14*math.sin(q*math.tau*max(1.,hits/4))
        power=.78+.22*math.sin(math.pi*min(1.,frac)); phase=q
    else:
        q=(u-2/3)*3; last=animation(slot,2/3-1e-7,m)
        prev={k:last[k] for k in GUARD if k in last}; end=swing_pose('thrust' if style=='calm' else 'fall' if style in ('torrent',) else keys[(max(1,hits)-1)%len(keys)],1)
        if style in ('wheel','spiral'): end['sword_angle']=last['sword_angle']+50
        p=mix(prev,end,q/.28) if q<.28 else mix(end,GUARD,(q-.28)/.72)
        power=max(0.,1-q*2.1); phase=1+q
    if slot.startswith('combo_'): power*=.82
    p['tomi_twohand']=style not in ('cut',) or slot.startswith('combo_')
    return dict(p,ground=not air,tomi_style=style,tomi_phase=phase,tomi_power=power,tomi_u=u)

def build():
 moves={}; poses={}
 for slot,(name,style,hits,gap,start,damage,cost,adv,seq) in SPECS.items():
  air=slot.startswith('air_'); low=slot in ('cr_lp','cr_lk','cr_sp'); rec=20 if cost>=50 else 13 if cost else 10
  if style=='charge': m=AttackData(name,start,60,10)
  else:
   reach=145 if style in ('torrent','calm','falls','stream') else 112 if cost else 84
   m=AttackData(name,start,(hits-1)*gap+1 if hits>1 else 5,rec,damage=damage,hitbox=(-14,52 if low else 96,reach,48 if low else 95),level='low' if low else 'overhead' if air else 'mid',hitstun=24,blockstun=14,knockback=250 if cost else 150,block_knockback=8 if hits>1 else 65,hitstop=1 if hits>1 else 6,rehit=gap if hits>1 else 0,move_vx=adv,move_window=(0,start) if adv else None,launch=(200,180) if cost or slot.endswith('hv') else None,knockdown=bool(cost or slot.endswith('hv')),hover_air=air,cost=cost,spark='heavy' if cost or hits>1 else 'medium',shake=.45 if cost>=50 else .16,scaling_floor=.52,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
  moves[slot]=m; poses[slot]=[animation(slot,u,m) for u in (0,.35,.65,1)]
 for dst,src in ALIASES.items(): moves[dst]=replace(moves[src]); poses[dst]=[animation(dst,u,moves[dst]) for u in (0,.35,.65,1)]
 poses['idle']=[dict(GUARD,lean=8+i,hip=(0,.4*math.sin(i*math.tau/6))) for i in (0,1,0,-1)]
 rig=dict(tomioka_sprite=True,skin=(233,202,177),hair=(30,42,77),hair_style='aizen',eye=(89,166,242),torso=(28,38,58),under=(23,31,49),belt=(220,223,228),arm_up=(34,66,96),arm_lo=(38,46,63),leg_up=(31,42,61),leg_lo=(224,225,228),boot=(58,72,92),glove=None,armor=None,aura=(73,187,255),canvas_w=204,scale=1.02,tz_style_finish=False)
 return CharacterData('tomioka','Giyu Tomioka','Demon Slayer','Respiração da Água',accent=(84,180,255),max_health=2600,walk_speed=165,dash_speed=482,jump_velocity=478,moves=moves,poses=poses,rig=rig)

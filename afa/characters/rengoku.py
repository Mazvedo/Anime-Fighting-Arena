"""Kyojuro Rengoku — adaptação arcade baseada no vídeo fornecido."""
from attacks import AttackData
from characters.base import CharacterData
from dataclasses import replace
import math

GUARD=dict(lean=10,arm_f=(49,139),arm_b=(35,145),leg_f=(34,-6),leg_b=(-35,-10),sword_angle=-52.)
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
 'lp':('Corte de Chama Rápido','cut',1,4,5,34,0,0,'slash'),
 'lk':('Corte Reverso Flamejante','cut',1,4,7,48,0,0,'fall'),
 'hv':('Sequência Ardente','fire',8,5,9,24,0,110,'slash rise fall low'),
 'sp':('Respiração das Chamas: Corte Fluido','fire',5,6,11,37,20,170,'slash low rise fall'),
 'sk':('Arco de Chamas','wheel',5,6,10,40,22,180,'wheel turn fall'),
 'ult':('Tigre de Chamas','firewheel',4,7,17,79,50,150,'wheel turn fall'),
 'f_lp':('Investida Flamejante','cut',1,4,5,42,0,250,'dash slash'),
 'f_lk':('Retorno Incendiário','cut',1,4,7,56,0,240,'dash rise'),
 'f_hv':('Cortes Crescentes','fire',7,5,10,30,0,290,'slash fall rise'),
 'f_sp':('Fluxo de Chamas','fireline',9,5,13,31,26,300,'dash slash rise fall'),
 'f_sk':('Dança das Chamas','fireline',6,6,12,45,25,260,'slash rise fall'),
 'f_ult':('Purgatório Flamejante','dragon',20,4,22,30,70,300,'dash thrust slash fall'),
 'cr_lp':('Corte Baixo em Brasa','cut',1,4,5,33,0,0,'low'),
 'cr_lk':('Arco Rasteiro Flamejante','cut',1,4,7,46,0,0,'low slash'),
 'cr_hv':('Corte Ascendente de Chama','rise',3,6,9,56,0,0,'low rise'),
 'cr_sp':('Fluxo Rasteiro de Fogo','fire',4,6,10,47,20,160,'low slash'),
 'cr_sk':('Postura das Chamas','charge',0,1,6,0,0,0,'charge'),
 'cr_ult':('Coluna de Fogo','falls',11,5,20,45,65,0,'rise fall'),
 'air_lp':('Corte Aéreo em Brasa','cut',1,4,4,38,0,0,'slash'),
 'air_lk':('Corte Aéreo em Brasa reverso','cut',1,4,6,52,0,0,'rise'),
 'air_hv':('Sequência Aérea Flamejante','fire',5,5,8,43,0,0,'rise slash fall'),
 'air_d_hv':('Queda Incendiária','falls',2,8,10,72,0,0,'fall'),
 'air_sp':('Arco Aéreo de Fogo','cross',4,6,10,44,20,0,'slash fall'),
 'air_sk':('Arco de Chamas aérea','wheel',5,6,11,41,22,0,'wheel turn fall'),
 'air_ult':('Roda Solar Aérea','firewheel',4,7,15,80,50,0,'wheel turn fall'),
 'air_d_lp':('Pétala de Fogo','cut',1,4,5,45,0,0,'fall'),
 'air_d_lk':('Arco de Retorno Ardente','cross',2,6,7,35,0,0,'fall rise'),
 'air_d_sp':('Moinho de Chamas','spiral',6,5,9,39,24,0,'wheel turn rise'),
 'air_d_sk':('Chama Descendente','firefall',5,6,10,50,28,0,'rise fall low'),
 'air_d_ult':('Rastro Solar Descendente','flare',12,5,16,46,65,0,'rise fall thrust'),
 'throw':('Desvio Incendiário','cut',1,4,7,100,0,0,'turn slash'),
 'sk_ult':('Respiração das Chamas: Fluxo Contínuo','dragon',13,5,24,41,85,130,'rise slash turn fall'),
 'sp_ult':('Nona Forma: Rengoku','final',40,3,26,20,100,150,'slash rise turn fall wheel'),
 'hv_ult':('Dança Circular das Chamas','firewheel',20,4,18,28,85,160,'turn wheel slash fall'),
 'air_sk_ult':('Fluxo Contínuo Aéreo','dragon',13,5,8,40,85,0,'wheel rise fall'),
 'air_sp_ult':('Técnica Suprema Aérea','final',40,3,8,19,100,0,'slash rise turn fall wheel'),
 'air_hv_ult':('Dança Solar Aérea','firewheel',20,4,8,27,85,0,'turn wheel slash fall'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO_SPECS={
 'combo_lp_1':('Corte inicial','cut',1,5,4,0,0,0,'slash'),
 'combo_lp_2':('Corte Ascendente de Chama','cut',1,5,4,0,0,0,'rise'),
 'combo_lp_3':('Clarão Flamejante','fire',1,5,4,0,0,0,'thrust'),
 'combo_lp_4':('Corte final','fire',1,5,6,0,0,0,'fall'),
 'combo_lk_1':('Corte diagonal','cut',1,5,7,0,0,0,'fall'),
 'combo_lk_2':('Arco ascendente','fire',1,5,7,0,0,0,'rise'),
 'combo_lk_3':('Corte circular','wheel',1,5,9,0,0,0,'turn'),
}
def spec(slot):return SPECS.get(ALIASES.get(slot,slot)) or COMBO_SPECS.get(slot)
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
    if style=='charge':
        q=min(1.,u*3,(1-u)*3);p=mix(GUARD,POSE['charge'],q)
        return dict(p,ground=not air,tan_style=style,tan_phase=u*3,tan_power=q,tan_u=u)
    if u<1/3:
        q=u*3; target=swing_pose(keys[0],.36)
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
   reach=145 if style in ('dragon','dragon','final','falls','fireline','fireline','flare','firefall') else 110 if cost else 82
   m=AttackData(name,start,(hits-1)*gap+1 if hits>1 else 5,rec,damage=damage,hitbox=(-14,52 if low else 96,reach,48 if low else 95),level='low' if low else 'overhead' if air else 'mid',hitstun=24,blockstun=14,knockback=250 if cost else 150,block_knockback=8 if hits>1 else 65,hitstop=1 if hits>1 else 6,rehit=gap if hits>1 else 0,move_vx=adv,move_window=(0,start) if adv else None,launch=(200,180) if cost or slot.endswith('hv') else None,knockdown=bool(cost or slot.endswith('hv')),hover_air=air,cost=cost,spark='heavy' if cost or hits>1 else 'medium',shake=.45 if cost>=50 else .16,scaling_floor=.52,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
  moves[slot]=m;poses[slot]=[animation(slot,u,m) for u in (0,.35,.65,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=[animation(dst,u,moves[dst]) for u in (0,.35,.65,1)]
 poses['idle']=[dict(GUARD,lean=10+i) for i in (0,1,0,-1)]
 rig=dict(rengoku_sprite=True,skin=(236,190,156),hair=(242,184,58),hair_style='aizen',eye=(255,170,54),torso=(52,29,37),under=(37,25,32),belt=(225,222,215),arm_up=(242,240,235),arm_lo=(68,42,32),leg_up=(56,34,42),leg_lo=(221,220,212),boot=(158,54,34),glove=None,armor=None,aura=(255,132,42),canvas_w=200,scale=1.02)
 return CharacterData('rengoku','Kyojuro Rengoku','Demon Slayer','Respiração das Chamas',accent=(255,140,48),max_health=3200,walk_speed=172,dash_speed=505,jump_velocity=500,moves=moves,poses=poses,rig=rig)

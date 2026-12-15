"""Tengen Uzui: original arcade animation, inspired by the supplied footage."""
from attacks import AttackData
from characters.base import CharacterData
from dataclasses import replace
import math

GUARD=dict(lean=6.,head=(1,0),hip=(0,0),leg_f=(30,-5),leg_b=(-31,-11),arm_f=(32,12),arm_b=(-38,-12),uz_angles=(53.,127.))
# Artwork poses. Two independent arm chains and blade rotations.
POSE={
 'slash':dict(GUARD,lean=16,arm_f=(72,112),arm_b=(-48,-12),uz_angles=(-18,126)),
 'reverse':dict(GUARD,lean=12,arm_f=(36,34),arm_b=(53,111),uz_angles=(70,-12)),
 'rise':dict(GUARD,lean=-8,arm_f=(131,156),arm_b=(-54,-24),uz_angles=(-100,132)),
 'fall':dict(GUARD,lean=31,arm_f=(57,50),arm_b=(74,108),uz_angles=(50,18)),
 'wide':dict(GUARD,lean=19,arm_f=(89,90),arm_b=(-84,-90),uz_angles=(-8,193)),
 'low':dict(GUARD,lean=34,leg_f=(65,-33),leg_b=(-35,-28),arm_f=(66,64),arm_b=(-55,-28),uz_angles=(18,150)),
 'rush':dict(GUARD,lean=41,leg_f=(46,-28),leg_b=(-64,-35),arm_f=(97,89),arm_b=(-60,-44),uz_angles=(0,170)),
 'spin':dict(GUARD,lean=22,arm_f=(83,120),arm_b=(-77,-110),leg_f=(59,-30),leg_b=(-51,-40),uz_angles=(-45,140)),
 'burst':dict(GUARD,lean=12,arm_f=(115,130),arm_b=(-65,-72),uz_angles=(-75,165)),
 'ready':dict(GUARD,lean=-12,arm_f=(120,171),arm_b=(-70,-125),uz_angles=(-130,210)),
}
# slot: display name, visual family, hits, interval, startup, damage, legacy Ki, motion, pose cycle
SPECS={
 'lp':('Corte relâmpago','flash',1,4,5,34,0,0,'slash'),
 'lk':('Corte reverso','flash',1,4,6,42,0,0,'reverse'),
 'hv':('Cadência dupla','cross',4,5,8,31,0,60,'slash reverse rise fall'),
 'sp':('Primeira Forma: Rugido','roar',4,5,11,41,25,90,'ready fall burst'),
 'sk':('Quarta Forma: Cortes Ressonantes','orbit',7,5,12,27,25,110,'wide spin reverse rise'),
 'ult':('Quinta Forma: Sinfonia de Cordas','symphony',10,5,18,34,50,220,'rush spin slash reverse fall'),
 'f_lp':('Avanço reluzente','flash',1,4,5,40,0,240,'rush'),
 'f_lk':('Retorno dourado','cross',2,5,6,29,0,190,'reverse slash'),
 'f_hv':('Ritmo acelerado','cross',5,5,10,30,0,270,'rush reverse slash rise'),
 'f_sp':('Rugido em avanço','roar',5,5,11,38,25,340,'rush fall burst'),
 'f_sk':('Roda ressonante','orbit',6,5,12,33,25,300,'spin wide rise'),
 'f_ult':('Sinfonia explosiva','symphony',12,5,20,31,50,360,'rush spin reverse slash fall'),
 'cr_lp':('Corte inferior','flash',1,4,5,32,0,0,'low'),
 'cr_lk':('Arco inferior duplo','cross',2,4,6,26,0,0,'low reverse'),
 'cr_hv':('Ascensão rítmica','rise',3,6,9,45,0,0,'low rise'),
 'cr_sp':('Rugido no chão','roar',4,6,11,39,25,0,'low fall burst'),
 'cr_sk':('Ressonância circular','orbit',5,5,11,31,25,0,'low spin wide'),
 'cr_ult':('Cascata de clarões','cascade',9,6,19,39,50,0,'rise fall burst'),
 'air_lp':('Corte aéreo','flash',1,4,4,36,0,0,'slash'),
 'air_lk':('Reverso aéreo','flash',1,4,6,46,0,0,'reverse'),
 'air_hv':('Cruz luminosa','cross',4,5,9,37,0,0,'wide rise fall'),
 'air_d_hv':('Descida sonora','roar',2,8,10,65,0,0,'fall burst'),
 'air_sp':('Rugido aéreo','roar',4,5,10,42,25,0,'rise fall burst'),
 'air_sk':('Órbita aérea','orbit',6,5,11,35,25,0,'spin wide reverse'),
 'air_ult':('Sinfonia celeste','symphony',10,5,16,36,50,0,'wide spin fall'),
 'air_d_lp':('Corte descendente','flash',1,4,5,44,0,0,'fall'),
 'air_d_lk':('Cruz descendente','cross',2,5,7,34,0,0,'fall reverse'),
 'air_d_sp':('Espiral sonora','orbit',6,5,10,34,25,0,'spin reverse fall'),
 'air_d_sk':('Estouro descendente','cascade',5,6,11,44,25,0,'fall burst'),
 'air_d_ult':('Chuva de clarões','cascade',12,5,18,38,50,0,'rise fall burst'),
 'throw':('Final de cadência','cross',1,4,7,100,0,0,'wide'),
 'sk_ult':('Partitura Musical: Ressonância','score',14,5,23,34,75,180,'wide reverse spin slash rise fall'),
 'sp_ult':('Sinfonia Final: Grande Clarão','final',16,5,25,39,75,280,'ready rush spin slash reverse burst fall'),
 'hv_ult':('Cadência extravagante','cascade',13,5,20,34,75,160,'rise reverse fall burst'),
 'air_sk_ult':('Partitura aérea','score',13,5,15,34,75,0,'spin wide reverse fall'),
 'air_sp_ult':('Grande clarão aéreo','final',15,5,16,39,75,0,'wide spin slash burst fall'),
 'air_hv_ult':('Cascata extravagante','cascade',12,5,15,34,75,0,'rise fall burst'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO_SPECS={
 'combo_lp_1':('Cadência I','flash',1,5,4,0,0,0,'slash'),
 'combo_lp_2':('Cadência II','flash',1,5,4,0,0,0,'reverse'),
 'combo_lp_3':('Cadência III','cross',1,5,5,0,0,0,'wide'),
 'combo_lp_4':('Cadência IV','roar',1,5,6,0,0,0,'fall'),
 'combo_lk_1':('Contratempo I','flash',1,5,5,0,0,0,'reverse'),
 'combo_lk_2':('Contratempo II','rise',1,5,6,0,0,0,'rise'),
 'combo_lk_3':('Contratempo III','orbit',1,5,7,0,0,0,'spin'),
}
def spec(slot):return SPECS.get(ALIASES.get(slot,slot)) or COMBO_SPECS.get(slot)
def mix(a,b,t):
 t=max(0.,min(1.,t));t=t*t*(3-2*t);p=dict(a)
 for k,v in b.items():
  z=a.get(k,v)
  if k=='uz_angles':p[k]=tuple(x+((y-x+180)%360-180)*t for x,y in zip(z,v))
  elif isinstance(v,tuple):p[k]=tuple(x+(y-x)*t for x,y in zip(z,v))
  else:p[k]=z+(v-z)*t
 return p

def animation(slot,u,m):
 u=max(0.,min(1.,u));cfg=spec(slot);air=slot.startswith('air_') or slot=='d_air_hv'
 if not cfg:return dict(GUARD,ground=not air,uz_style='flash',uz_power=0.,uz_phase=0.)
 _,style,hits,gap,_,_,_,_,seq=cfg;keys=seq.split()
 if u<1/3:
  q=u*3;target=mix(GUARD,POSE[keys[0]],.56)
  if style in ('final','roar','cascade'):target=POSE['ready']
  p=mix(GUARD,target,q);phase=0.;power=max(0.,q-.72)*1.6
 elif u<2/3:
  q=(u-1/3)*3;elapsed=min(m.active-.0001,q*m.active);i=min(hits-1,int(elapsed/gap));local=(elapsed-i*gap)/gap if hits>1 else q
  k=keys[i%len(keys)];nextk=keys[(i+1)%len(keys)]
  # A contact accent, visible follow-through, then next authored pose.
  if local<.64:p=mix(POSE[k],mix(POSE[k],GUARD,.38),local/.64)
  else:p=mix(mix(POSE[k],GUARD,.38),POSE[nextk],(local-.64)/.36)
  phase=i+local;power=.72+.28*math.cos(local*math.pi/2)**2
  if style in ('orbit','symphony','score'):
   p['uz_angles']=(-85+phase*145,95+phase*145)
   p['lean']+=7*math.sin(phase*math.pi)
 else:
  q=(u-2/3)*3;prev=animation(slot,2/3-1e-7,m)
  p=mix({k:prev[k] for k in GUARD},GUARD,q);phase=hits+q;power=max(0.,.8*(1-q*1.65))
 if slot.startswith('cr_'):
  p['leg_f']=(65,-32);p['leg_b']=(-39,-28);p['lean']+=8
 if air:p['leg_f']=(46,-40);p['leg_b']=(-36,-30)
 return dict(p,ground=not air,uz_style=style,uz_phase=phase,uz_power=power,uz_u=u)

def build():
 moves={};poses={}
 for slot,(name,style,hits,gap,start,damage,cost,adv,seq) in SPECS.items():
  air=slot.startswith('air_');low=slot in ('cr_lp','cr_lk','cr_sp')
  reach=146 if style in ('final','score','symphony','cascade') else 120 if cost else 87
  m=AttackData(name,start,(hits-1)*gap+1 if hits>1 else 5,22 if cost>=50 else 14 if cost else 9,damage=damage,hitbox=(-12,48 if low else 96,reach,46 if low else 94),level='low' if low else 'overhead' if air else 'mid',hitstun=24,blockstun=14,knockback=235 if cost else 145,block_knockback=8 if hits>1 else 60,hitstop=1 if hits>1 else 5,rehit=gap if hits>1 else 0,move_vx=adv,move_window=(0,start) if adv else None,launch=(195,175) if cost>=50 or slot.endswith('hv') else None,knockdown=cost>=50 or slot.endswith('hv'),hover_air=air,cost=cost,spark='heavy' if cost or hits>1 else 'medium',shake=.5 if cost>=50 else .16,scaling_floor=.52,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
  moves[slot]=m;poses[slot]=[animation(slot,u,m) for u in (0,1/3,.55,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=[animation(dst,u,moves[dst]) for u in (0,1/3,.55,1)]
 poses['idle']=[dict(GUARD,hip=(0,.45*math.sin(i*math.tau/6)),lean=6+math.sin(i*math.tau/6)) for i in range(6)]
 rig=dict(uzui_sprite=True,scale=1.13,canvas_w=216,skin=(235,199,167),hair=(221,226,232),hair_style='aizen',eye=(151,57,85),torso=(24,36,48),under=(15,21,33),belt=(228,230,232),arm_up=(235,199,167),arm_lo=(235,199,167),leg_up=(23,36,51),leg_lo=(113,37,67),boot=(36,40,56),aura=(255,194,83))
 return CharacterData('uzui','Tengen Uzui','Demon Slayer','Respiração do Som',accent=(255,195,90),max_health=3200,walk_speed=174,dash_speed=515,jump_velocity=490,moves=moves,poses=poses,rig=rig)

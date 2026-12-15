"""Eren: original arcade choreography based on the supplied video."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS,ALIASES
BASE=dict(lean=0,hip=(0,0),head=(0,0),arm_f=(12,17),arm_b=(-14,7),leg_f=(12,0),leg_b=(-12,-5),ground=True)
# Each row: move family, human label, Titan label, hits.
ROWS=[('jab','Soco','Punho do Titã',1),('kick','Chute','Chute gigante',1),('rush','Sequência de avanço','Sequência de punhos',5),('spark','Clarão dourado','Pressão do Titã',5),('spike','Endurecimento','Punho cristalizado',5),('burst','Explosão dourada','Erupção do Titã',12),('dash','Passo veloz','Investida gigante',1),('cross','Golpe cruzado','Golpe cruzado gigante',1),('rise','Elevação','Elevação do Titã',3),('rush','Investida dourada','Avanço de punhos',6),('slam','Impacto no chão','Pisada colossal',6),('spike','Cristais ascendentes','Muralha de cristal',14),('jab','Soco baixo','Punho baixo',1),('sweep','Rasteira','Varredura gigante',1),('rise','Golpe ascendente','Elevação gigante',3),('spark','Onda baixa','Onda de pressão',5),('spike','Cristalização baixa','Endurecimento do solo',6),('slam','Ruptura do solo','Impacto sísmico',12),('jab','Soco aéreo','Punho aéreo',1),('kick','Chute aéreo','Chute aéreo gigante',1),('rush','Combo aéreo','Combo do Titã',3),('slam','Impacto descendente','Queda colossal',4),('spark','Clarão aéreo','Pressão aérea',5),('spike','Cristais aéreos','Punho de cristal aéreo',6),('burst','Explosão aérea','Erupção aérea',12),('cross','Soco diagonal','Punho diagonal',1),('kick','Chute descendente','Chute descendente gigante',1),('spark','Rajada diagonal','Onda diagonal',5),('spike','Cristais diagonais','Cristais descendentes',6),('slam','Impacto aéreo','Pisada descendente',12),('rush','Investida curta','Impacto de perto',2),('founder','Titã Fundador','Titã Fundador',22),('burst','Transformação relâmpago','Fúria do Titã',18),('burst','Transformação','Reversão',12),('founder','Titã Fundador aéreo','Titã Fundador aéreo',22),('burst','Clarão supremo aéreo','Fúria aérea',18),('burst','Explosão aérea','Erupção final',12),('jab','Soco direto','Punho direto',1),('cross','Cruzado','Cruzado gigante',1),('kick','Chute lateral','Chute lateral gigante',1),('rise','Elevação final','Elevação final',1),('kick','Chute forte','Chute forte gigante',1),('cross','Giro de avanço','Giro gigante',1),('slam','Impacto final','Impacto final gigante',1)]
TABLE=dict(zip(SLOTS,ROWS))
# Separate choreography, not merely different damage or scale.
HUMAN={
 'sp':('spark','Clarão dourado',5),'sk':('dash','Passo de contra-ataque',2),
 'ult':('burst','Explosão dourada',12),'f_sk':('rush','Sequência veloz',6),
 'f_ult':('burst','Clarão em avanço',14),'cr_sk':('sweep','Rasteira em giro',2),
 'air_sk':('kick','Chute em rotação',2),'air_d_sk':('slam','Impacto descendente',4),
 'sp_ult':('rush','Sequência de avanço suprema',18),'air_sp_ult':('rush','Sequência aérea suprema',18),
 'sk_ult':('burst','Descarga dourada',18),'hv_ult':('burst','Liberação do Titã',12),
}
TITAN={
 'lp':('jab','Punho do Titã',1),'lk':('slam','Pisada do Titã',1),
 'hv':('rush','Barragem de punhos',7),'sp':('slam','Onda de pressão',6),
 'sk':('spike','Punho cristalizado',6),'ult':('slam','Erupção sísmica',14),
 'f_sp':('rush','Investida colossal',8),'cr_sp':('slam','Ruptura rasteira',6),
 'sp_ult':('spike','Colunas de cristal',22),'air_sp_ult':('spike','Tempestade cristalina',22),
 'sk_ult':('slam','Fúria sísmica',18),'hv_ult':('burst','Liberação do Fundador',12),
}
def form_spec(slot,form=0):
 slot=ALIASES.get(slot,slot)
 row=TABLE.get(slot,ROWS[0]);k,a,b,n=row
 if form==2:return 'rumbling','Estrondo','Estrondo',1
 if slot in (TITAN if form else HUMAN):
  k,label,n=(TITAN if form else HUMAN)[slot]
  if form:b=label
  else:a=label
 return k,a,b,n

PROJ={'spark':(112,85,0),'spike':(150,120,0),'burst':(200,170,0),'founder':(280,200,0),'slam':(125,66,0)}
def spec(slot,form=0):return form_spec(slot,form)
def pose_at(slot,u,m,form=0):
 from sprites import full,lerp_pose
 k,_,_,n=spec(slot,form);a=full(BASE);b=full(dict(BASE,lean=-15,arm_f=(-30,125),arm_b=(22,130)));c=full(dict(BASE,lean=22,arm_f=(93,90),arm_b=(-35,60),leg_f=(32,2),leg_b=(-32,-12)))
 if k=='cross':c.update(arm_f=(25,143),arm_b=(95,89),lean=29)
 if k in ('kick','sweep'):b.update(leg_f=(65,-37));c.update(lean=-17,leg_f=(100,95),arm_f=(20,135));
 if k=='sweep':c.update(hip=(0,10),leg_f=(85,80),lean=28)
 if k=='rise':b.update(hip=(0,8),arm_f=(-30,10));c.update(arm_f=(147,171),lean=-13)
 if k=='dash':b.update(lean=35,arm_f=(-40,45),leg_f=(55,-20),leg_b=(-45,-20));c.update(lean=32)
 if k=='slam':b.update(lean=-10,arm_f=(150,165),leg_f=(50,-25));c.update(lean=40,hip=(0,10),arm_f=(65,25),leg_f=(45,12))
 if k in ('spark','spike','burst','founder'):
  b.update(lean=9,arm_f=(48,142),arm_b=(35,125));c.update(lean=8,arm_f=(92,85),arm_b=(65,95))
  if k=='founder':c.update(lean=-5,arm_f=(15,155),arm_b=(-25,100))
  if k=='spike':c.update(lean=32,arm_f=(90,89),arm_b=(-30,70))
 def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
 if u<.16:p=lerp_pose(a,b,ease(u/.16))
 elif u<.33:p=lerp_pose(b,c,ease((u-.16)/.17))
 elif u<.67:
  p=dict(c)
  if k=='rush':
   z=math.sin((u-.33)/.34*math.tau*n);p.update(arm_f=(85+z*22,94+z*18),arm_b=(30-z*55,95-z*35),lean=20+z*8)
 else:p=lerp_pose(c,a,ease((u-.67)/.33))
 if slot.startswith('cr_'):p.update(hip=(0,8),leg_f=(70,-35),leg_b=(40,-60))
 if slot.startswith('air_') or slot=='d_air_hv':p.update(ground=False,leg_f=(45,-25),leg_b=(-25,-35))
 p.update(eren_form=form,coat_wind=math.sin(math.pi*u)*13,eren_hardening=(k=='spike' or form and k=='slam') and .12<u<.88)
 return p

def build(form=0):
 form=max(0,min(2,int(form)));moves={};poses={}
 if form==2:
  c=build(1);c.rig.update(eren_form=2,canvas_w=1000,scale=1.0);c.title="Titã Fundador · Estrondo"
  c.moves={"ult":AttackData("Estrondo",1,1,1,slot="ult",damage=0,hitbox=None,cost=0)};c.poses={"idle":[dict(BASE,eren_form=2)],"ult":[dict(BASE,eren_form=2)],"win":[dict(BASE,eren_form=2)]}
  c.walk_speed=c.back_speed=c.dash_speed=c.backdash_speed=c.jump_velocity=c.jump_forward=c.jump_back=0
  c.stand_h=207;c.crouch_h=207;c.air_h=207;c.pushbox_w=46
  return c
 for slot in TABLE:
  k,a,b,n=form_spec(slot,form)
  air=slot.startswith('air');low=slot.startswith('cr_') or k=='sweep';sup='ult' in slot;combo=slot.startswith('combo');last=slot in ('combo_lp_4','combo_lk_3');gap=5 if n>1 else 0;start=10 if form else 6;level='overhead' if air else 'low' if low else 'mid';reach=125 if form else 64
  m=AttackData(b if form else a,start,(n-1)*gap+5,18 if form or last else 10,damage=(82 if form else 49) if n==1 else (38 if form else 25),hitbox=(0,(100 if form else 68) if not low else 30,reach,110 if form else 65),level=level,hitstun=27,blockstun=16,knockback=25 if combo and not last or n>1 else 195,block_knockback=10,hitstop=0 if n>1 else 4,rehit=gap,move_vx=(630 if form else 840) if k in ('rush','dash') else 0,move_window=(0,start) if k in ('rush','dash') else None,hover_air=air,scaling_floor=.45,spark='heavy' if form or n>1 else 'medium',cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k in PROJ and not combo:
   w,h,speed=PROJ[k];w=round(w*(1.25 if form else 1));h=round(h*(1.15 if form else 1));gap=7 if k=='founder' else 5;life=(n-1)*gap+3;start=105 if k=='founder' else 38 if sup else 15
   pd=ProjectileData(f'eren_video:{k}:{slot}',48 if form else 39,speed,(w,h),(90 if form else 48,42),lifetime=life,power=9 if sup else 4,colors=((255,250,218),(255,185,48)),level=level,hitstun=gap+22,blockstun=14,knockback=0,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,scaling_floor=.5,spark='heavy')
   m=AttackData(b if form else a,start,1,life+24,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m,form) for u in (0,.16,.33,.48,.64,.76,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,i),eren_form=form,arm_f=(30,18) if form else (12,17),arm_b=(-24,-8) if form else (-14,7),leg_f=(16,0) if form else (12,0),leg_b=(-22,-5) if form else (-12,-5)) for i in (0,.6,0,-.6)];poses['intro']=[dict(BASE,lean=-3,arm_f=(15,22)),dict(BASE,arm_f=(48,143)),dict(BASE)];poses['win']=[dict(BASE,arm_f=(12,20)),dict(BASE,lean=-5,arm_f=(12,20))]
 rig=dict(eren_sprite=True,eren_form=form,scale=2.38 if form else 1.02,skin=(211,170,139),hair=(51,43,39),eye=(96,158,123),torso=(51,52,56),under=(172,174,174),belt=(34,37,38),arm_up=(50,51,55),arm_lo=(50,51,55),leg_up=(34,39,41),leg_lo=(30,34,36),boot=(25,27,29),armor=None,glove=None,aura=(255,191,60),canvas_w=320)
 return CharacterData(id='eren',name='Eren Yeager',anime='Attack on Titan',title='Titã de Ataque · Fundador',accent=(235,169,58),moves=moves,poses=poses,rig=rig,stand_h=195 if form else 84,crouch_h=125 if form else 48,air_h=145 if form else 60,pushbox_w=62 if form else 34,walk_speed=136 if form else 186,back_speed=105 if form else 145,dash_speed=390 if form else 580,jump_velocity=385 if form else 500)

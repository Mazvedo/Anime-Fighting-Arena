"""Gyokko — original procedural arcade fighter, pot form."""
from dataclasses import replace
from attacks import AttackData
from characters.base import CharacterData
from characters.akaza import GUARD, POSE, mix
import math
# name, visual, hits, interval, startup, damage, cost, movement, poses
DATA={
'lp':('Toque do vaso','splash',1,5,5,48,0,0,'jab'),
'lk':('Cauda ondulante','tail',1,5,6,58,0,0,'low'),
'hv':('Investida aquática','dash',3,5,8,36,0,150,'dash cross'),
'sp':('Vaso de peixes','fish',6,4,10,28,25,0,'focus palm'),
'sk':('Prisão de água','bubble',5,5,12,34,25,0,'open focus'),
'ult':('Enxame de peixes','school',13,4,15,21,50,0,'focus open palm'),
'f_lp':('Passagem pelo vaso','dash',2,5,5,39,0,180,'dash jab'),
'f_lk':('Onda da cauda','tail',2,5,6,39,0,100,'cross low'),
'f_hv':('Redemoinho do vaso','vortex',4,4,8,32,0,120,'spin open'),
'f_sp':('Peixes luminosos','school',9,4,10,23,25,0,'palm cross'),
'f_sk':('Vaso de água turquesa','wave',6,5,11,29,25,0,'focus palm'),
'f_ult':('Maré de cerâmica','wave',15,4,15,19,50,0,'rise palm open'),
'cr_lp':('Toque rente ao chão','splash',1,5,5,47,0,0,'low'),
'cr_lk':('Cauda rasteira','tail',1,5,6,57,0,0,'low cross'),
'cr_hv':('Fonte ascendente','geyser',3,5,8,37,0,0,'rise'),
'cr_sp':('Vaso submerso','geyser',5,5,10,32,25,0,'slam rise'),
'cr_sk':('Bolha espiral','bubble',6,5,11,29,25,0,'focus open'),
'cr_ult':('Fonte abissal','geyser',12,4,14,23,50,0,'focus slam'),
'air_lp':('Toque flutuante','splash',1,5,4,51,0,0,'jab'),
'air_lk':('Espiral aérea','tail',1,5,5,60,0,0,'spin'),
'air_hv':('Peixes celestes','fish',4,4,8,34,0,0,'open palm'),
'air_sp':('Maré aérea','wave',5,5,9,33,25,0,'palm cross'),
'air_sk':('Prisão flutuante','bubble',6,4,10,28,25,0,'focus open'),
'air_ult':('Cascata celeste','vortex',12,4,13,23,50,0,'open focus'),
'air_d_lp':('Mergulho no vaso','dash',1,5,5,53,0,0,'dash'),
'air_d_lk':('Cauda descendente','tail',2,5,6,38,0,0,'low'),
'air_d_hv':('Queda de água','geyser',3,5,8,40,0,0,'slam'),
'air_d_sp':('Cascata diagonal','wave',5,5,9,33,25,0,'slam palm'),
'air_d_sk':('Funil aquático','vortex',8,4,11,25,25,0,'open cross'),
'air_d_ult':('Grande fonte descendente','geyser',12,5,12,22,50,0,'slam rise'),
 'throw':('Troca de vaso','splash',1,5,5,85,0,0,'cross'),
'sp_ult':('Abismo: tempestade de peixes','final',32,4,20,10,75,0,'focus open palm cross'),
'sk_ult':('Prisão aquática colossal','bubble',22,4,16,15,75,0,'focus rise open'),
'hv_ult':('Catarata de vasos','geyser',18,4,16,18,75,0,'rise cross slam'),
'air_sp_ult':('Abismo celeste','final',24,4,12,13,75,0,'open palm rise'),
'air_sk_ult':('Prisão celeste','bubble',16,4,12,18,75,0,'focus open'),
'air_hv_ult':('Catarata celeste','wave',16,4,12,18,75,0,'rise cross'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO_SPECS={}
for btn,seq in [('lp', [('jab','splash'),('cross','fish'),('rise','geyser'),('palm','wave')]),('lk',[('low','tail'),('spin','vortex'),('open','splash')])]:
 for i,(key,fx) in enumerate(seq,1):COMBO_SPECS[f'combo_{btn}_{i}']=(f'Gyokko: sequência {btn.upper()} {i}',fx,1,5,4,0,0,0,key)
def spec(slot):return DATA.get(ALIASES.get(slot,slot)) or COMBO_SPECS.get(slot)
def animation(slot,u,m):
 u=max(0,min(1,u)); cfg=spec(slot);air=slot.startswith('air_') or slot=='d_air_hv'
 if not cfg:return dict(GUARD,ground=not air,gy_fx='splash',gy_power=0,gy_phase=0,gy_u=u)
 _,style,hits,gap,start,damage,cost,adv,seq=cfg; keys=seq.split();q=max(0,min(.999999,(u-1/3)*3));f=q*max(1,m.active)/gap;idx=min(hits-1,int(f));prep=dict(GUARD,lean=-8,arm_f=(25,145));target=POSE[keys[idx%len(keys)]]
 if u<1/3:p=mix(GUARD,prep,u*3);power=max(0,(u*3-.55)*1.4)
 elif u<2/3:
  frac=f%1 if hits>1 else q;p=mix(target,prep,frac*1.2) if frac<.5 else mix(prep,target,(frac-.5)*2);power=.65+.35*math.sin(frac*math.pi)
 else:p=mix(target,GUARD,(u-2/3)*3);power=max(0,.6*(1-(u-2/3)*6))
 return dict(p,ground=not air,gy_fx=style,gy_power=power,gy_phase=f,gy_u=u)
def build():
 moves={};poses={}
 for slot,(name,style,hits,gap,start,damage,cost,adv,seq) in DATA.items():
  air=slot.startswith('air_');low=slot in ('cr_lp','cr_lk');reach=245 if cost else 145 if hits>1 else 92
  moves[slot]=AttackData(name,start,(hits-1)*gap+1 if hits>1 else 5,20 if cost>=50 else 12,damage=damage,hitbox=(-12,48 if low else 110,reach,48 if low else 110),level='low' if low else 'overhead' if air else 'mid',hitstun=24,blockstun=14,knockback=220 if cost else 140,block_knockback=8 if hits>1 else 55,hitstop=1 if hits>1 else 5,rehit=gap if hits>1 else 0,move_vx=adv,move_window=(0,start) if adv else None,launch=(160,150) if cost else None,knockdown=bool(cost),hover_air=air,cost=cost,spark='heavy' if cost else 'medium',shake=.4 if cost>=50 else .12,scaling_floor=.52,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src])
 for slot,m in moves.items():poses[slot]=[animation(slot,u,m) for u in (0,.35,.65,1)]
 poses['idle']=[dict(GUARD,hip=(0,i),gy_u=j/4) for j,i in enumerate((0,1,0,-1))]
 poses['intro']=[dict(GUARD,gy_emerge=v,gy_u=i/4) for i,v in enumerate((.05,.45,.8,1,1))]
 poses['win']=[dict(POSE['open'],gy_u=i/4,gy_power=.3) for i in range(5)]
 rig=dict(gyokko_sprite=True,scale=1.0,canvas_w=320,skin=(233,229,210),hair=(95,54,137),eye=(255,205,59),torso=(233,229,210),under=(149,111,135),belt=(54,31,62),arm_up=(233,229,210),arm_lo=(233,229,210),leg_up=(43,29,45),leg_lo=(43,29,45),boot=(43,29,45),aura=(75,198,247),tz_style_finish=False)
 return CharacterData('gyokko','Gyokko','Demon Slayer','Lua Superior Cinco',accent=(75,198,247),max_health=3560,walk_speed=175,dash_speed=615,jump_velocity=510,stand_h=94,crouch_h=62,moves=moves,poses=poses,rig=rig)

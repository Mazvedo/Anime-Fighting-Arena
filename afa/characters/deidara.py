"""Deidara: fictional clay-creature arcade fighter, adapted from the supplied video."""
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
GUARD=dict(lean=-3,arm_f=(25,127),arm_b=(-30,46),leg_f=(20,-4),leg_b=(-24,-7))
P={
 'guard':GUARD,
 'seal':dict(GUARD,lean=3,arm_f=(42,151),arm_b=(45,144)),
 'cast':dict(GUARD,lean=12,arm_f=(93,99),arm_b=(-32,55)),
 'raise':dict(GUARD,lean=-8,arm_f=(157,172),arm_b=(24,116)),
 'low':dict(GUARD,lean=35,hip=(4,7),arm_f=(48,33),arm_b=(20,85),leg_f=(70,-45),leg_b=(-34,-30)),
 'dash':dict(GUARD,lean=43,arm_f=(-49,24),arm_b=(-59,48),leg_f=(47,-24),leg_b=(-45,-19)),
 'palm':dict(GUARD,lean=21,arm_f=(88,93),arm_b=(12,137)),
 'kick':dict(GUARD,lean=-16,leg_f=(109,100),arm_f=(40,137)),
 'aircast':dict(GUARD,ground=False,lean=10,arm_f=(65,42),arm_b=(35,120),leg_f=(65,-50),leg_b=(-40,-35)),
}
# name, visual, hit count, interval, cost, pose sequence
SPECS={
 'lp':('Palma rápida','melee',1,4,0,('palm',)), 'lk':('Chute da Akatsuki','melee',1,4,0,('kick',)),
 'hv':('Combo de argila','burst',4,5,0,('palm','cast','seal')),
 'sp':('C1: pássaro de argila','bird',2,5,20,('seal','cast')), 'sk':('C1: aranhas de argila','spiders',4,7,25,('low','seal','cast')),
 'ult':('C1: grande ave','bigbird',5,6,55,('seal','raise','cast')),
 'f_lp':('Palma em avanço','melee',1,4,0,('dash','palm')), 'f_lk':('Chute em avanço','melee',1,4,0,('dash','kick')),
 'f_hv':('Explosão de argila','burst',3,5,0,('dash','cast')), 'f_sp':('C1: ave veloz','bird',2,5,20,('dash','cast')),
 'f_sk':('C1: enxame de aves','rain',8,5,30,('seal','raise','cast')), 'f_ult':('C2: dragão de argila','dragon',20,5,75,('seal','raise','cast')),
 'cr_lp':('Palma baixa','melee',1,4,0,('low','palm')), 'cr_lk':('Varredura','melee',1,4,0,('low','kick')),
 'cr_hv':('Argila rasteira','spiders',2,6,0,('low','cast')), 'cr_sp':('C1: pequenos insetos','spiders',4,6,20,('low','seal')),
 'cr_ult':('C3: escultura de argila','statue',20,5,70,('low','seal','raise')),
 'air_lp':('Palma aérea','melee',1,4,0,('aircast',)), 'air_lk':('Chute aéreo','melee',1,4,0,('kick',)),
 'air_hv':('Explosão aérea','burst',3,5,0,('aircast','cast')), 'air_d_hv':('Argila descendente','spiders',2,5,0,('aircast',)),
 'air_sp':('Ave de argila aérea','bird',2,5,20,('aircast','cast')), 'air_sk':('Chuva de argila','rain',8,5,30,('aircast','raise')),
 'air_ult':('C3: chuva de explosões','rain',20,4,65,('aircast','raise','cast')),
 'throw':('Contra-ataque de argila','burst',2,6,0,('palm','cast')),
 'sk_ult':('C4: campo de argila','swarm',37,3,85,('seal','raise','cast')), 'sp_ult':('C2: dragão supremo','dragon',20,5,100,('seal','raise','cast')),
 'hv_ult':('Arte: grande espetáculo','finale',54,3,100,('seal','raise','cast')),
}
ALIASES={'il_ult':'sp_ult','d_air_hv':'air_d_hv','air_sk_ult':'sk_ult','air_sp_ult':'sp_ult','air_il_ult':'sp_ult','air_hv_ult':'hv_ult'}
def spec(slot):return SPECS.get(ALIASES.get(slot,slot))
def animation(slot,u):
 air=slot.startswith('air_')
 if slot=='cr_sk':return dict(P['seal'],ground=True,deidara_phase='charge',deidara_u=u)
 cfg=spec(slot);name,style,hits,gap,cost,seq=cfg
 if u<1/3:key='seal' if style!='melee' else 'guard';phase='prep'
 elif u<2/3:key=seq[min(len(seq)-1,int((u-1/3)*3*len(seq)))];phase='hit'
 else:key=seq[-1] if u<.73 else 'guard';phase='end'
 return dict(P[key],ground=not air,deidara_phase=phase,deidara_u=u,deidara_style=style)
def build():
 from characters.itachi import build as itachi
 rig=dict(itachi().rig, deidara_attire=True, hair=(229,193,70),eye=(56,112,164),hair_style='deidara',itachi_sharingan=False,canvas_w=240)
 moves={};poses={}
 for slot,(name,style,hits,gap,cost,seq) in SPECS.items():
  air=slot.startswith('air_');start=7 if cost<50 else 19;rec=15 if cost<50 else 25;active=(hits-1)*gap+5
  if style=='melee':
   moves[slot]=AttackData(name,start,5,rec,damage=45 if slot.endswith('lp') else 65,hitbox=(0,78,62,64),level='low' if slot.startswith('cr_') else 'overhead' if air else 'mid',hitstun=20,knockback=150,move_vx=160 if slot.startswith('f_') else 0,cancels=('hv','sp','sk','ult'),hover_air=air)
  else:
   size={'burst':(92,80),'bird':(68,65),'spiders':(96,55),'bigbird':(160,110),'rain':(200,140),'dragon':(255,170),'statue':(220,180),'swarm':(290,180),'finale':(430,220)}[style]
   travelling=style=='bird'
   pd=ProjectileData('deidara:'+style, 34 if cost<50 else 24 if hits>=37 else 44, 410 if travelling else 0,size,(40,44), lifetime=90 if travelling else (hits-1)*gap+2,rehit=gap,power=4 if cost<50 else 9,hitstun=max(20,gap+8),blockstun=15,knockback=0,block_knockback=0,hitstop=0,spark='heavy',shake=.32,scaling_floor=.6,homing=4.5 if travelling else 0)
   moves[slot]=AttackData(name,start,active,rec,cost=cost,projectile=pd,projectile_frame=start,hover_air=air)
  poses[slot]=[animation(slot,u) for u in (0,.4,.55,1)]
 moves['cr_sk']=AttackData('Concentrar chakra',8,60,12);poses['cr_sk']=[animation('cr_sk',u) for u in (0,.5,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=[animation(dst,u) for u in (0,.4,.55,1)]
 poses['idle']=[dict(GUARD,lean=-3+i) for i in (0,1,0,-1)]
 return CharacterData('deidara','Deidara','Naruto','Arte da Akatsuki',accent=(232,190,66),max_health=2650,walk_speed=152,dash_speed=420,jump_velocity=480,rig=rig,moves=moves,poses=poses)

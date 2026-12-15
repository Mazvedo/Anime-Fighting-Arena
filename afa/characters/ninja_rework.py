"""New arcade kits for the main Naruto and Sasuke. All choreography is original."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
SLOTS='lp lk hv sp sk ult f_lp f_lk f_hv f_sp f_sk f_ult cr_lp cr_lk cr_hv cr_sp cr_sk cr_ult air_lp air_lk air_hv air_d_hv air_sp air_sk air_ult air_d_lp air_d_lk air_d_sp air_d_sk air_d_ult throw sp_ult sk_ult hv_ult air_sp_ult air_sk_ult air_hv_ult combo_lp_1 combo_lp_2 combo_lp_3 combo_lp_4 combo_lk_1 combo_lk_2 combo_lk_3'.split()
N=[('Soco veloz','jab',1),('Chute lateral','kick',1),('Rendan dos clones','clone',4),('Rasengan','rasengan',5),('Kage Bunshin','clone',6),('Oodama Rasengan','giant',15),('Soco em avanço','dash',1),('Chute giratório','spin',1),('Clones ascendentes','lift',6),('Rasengan em corrida','rasengan',8),('Rajada dos clones','clone',10),('Rasenshuriken','shuriken',20),('Soco baixo','jab',1),('Rasteira','sweep',1),('Uppercut dos clones','lift',4),('Rasengan rasteiro','rasengan',5),('Braço de chakra','goldarm',6),('Erupção de chakra','pillar',12),('Soco aéreo','jab',1),('Chute aéreo','kick',1),('Impacto descendente','slam',2),('Mergulho dos clones','slam',3),('Rasengan aéreo','rasengan',8),('Clones aéreos','clone',6),('Oodama aéreo','giant',15),('Soco diagonal','jab',1),('Chute descendente','kick',1),('Rasenshuriken diagonal','shuriken',12),('Punho dourado descendente','goldarm',8),('Bijuu Dama aérea','bijuu',20),('Rendan de perto','dash',2),('Rasengan dos companheiros','cinema',51),('Kurama: Bijuu Dama','bijuu',35),('Kurama: tempestade dourada','kurama',25),('Rasengan dos companheiros aéreo','cinema',51),('Kurama: Bijuu Dama aérea','bijuu',35),('Kurama: impacto aéreo','kurama',25),('Soco direto','jab',1),('Soco cruzado','cross',1),('Chute rodado','spin',1),('Impacto do clone','clone',1),('Chute ascendente','lift',1),('Soco de avanço','dash',1),('Chute final','slam',1)]
S=[('Soco rápido','jab',1),('Corte lateral','sword',1),('Combo de Kusanagi','sword',5),('Chidori','chidori',5),('Katon: Goukakyuu','fire',4),('Chidori Nagashi','electric',12),('Corte em avanço','sword',1),('Chute giratório','spin',1),('Kusanagi: ascensão','liftblade',5),('Chidori Eisou','spear',6),('Amaterasu','blackfire',8),('Susanoo: flecha','arrow',12),('Soco baixo','jab',1),('Corte rasteiro','sword',1),('Corte ascendente','liftblade',4),('Katon rasteiro','fire',4),('Kagutsuchi','blackfire',10),('Susanoo: braço espectral','susanoo',12),('Soco aéreo','jab',1),('Chute aéreo','kick',1),('Corte aéreo','sword',3),('Corte descendente','liftblade',3),('Chidori aéreo','chidori',5),('Katon aéreo','fire',4),('Susanoo: corte aéreo','susanoo',12),('Soco descendente','jab',1),('Corte diagonal','sword',1),('Chidori diagonal','spear',6),('Amaterasu aéreo','blackfire',8),('Flecha de Susanoo','arrow',12),('Passagem Uchiha','dash',2),('Susanoo: descarga colossal','susanoo',26),('Indra: esfera negra e relâmpagos','indra',18),('Kirin: tempestade azul','kirin',20),('Susanoo: descarga aérea','susanoo',26),('Indra: impacto aéreo','indra',18),('Kirin aéreo','kirin',20),('Soco direto','jab',1),('Corte horizontal','sword',1),('Soco cruzado','cross',1),('Corte ascendente','liftblade',1),('Corte em giro','sword',1),('Chute giratório','spin',1),('Kusanagi final','liftblade',1)]
TABLE={'naruto':dict(zip(SLOTS,N)),'sasuke':dict(zip(SLOTS,S))}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
PROJ={'clone':(8,(140,100),0),'rasengan':(5,(84,84),0),'giant':(5,(170,160),0),'shuriken':(4,(134,132),460),'goldarm':(6,(140,90),0),'pillar':(5,(145,220),0),'cinema':(4,(220,230),0),'bijuu':(5,(210,190),0),'kurama':(5,(240,200),0),'chidori':(5,(100,100),0),'fire':(7,(96,90),490),'electric':(5,(170,145),0),'spear':(6,(175,75),0),'blackfire':(5,(145,150),0),'arrow':(5,(145,100),540),'susanoo':(5,(220,240),0),'indra':(6,(220,210),0),'kirin':(5,(155,230),0)}
BASE=dict(lean=5,hip=(0,0),head=(0,0),arm_f=(35,130),arm_b=(-24,100),leg_f=(24,-8),leg_b=(-28,-8),ground=True)
def spec(cid,slot):return TABLE[cid].get(ALIASES.get(slot,slot),('Soco','jab',1))
def count(name):
 _,cid,k,slot=name.split(':',3);return spec(cid,slot)[2]
def pose(cid,slot,u,m):
 from sprites import full,lerp_pose
 _,k,n=spec(cid,slot);u=max(0,min(1,u));a=dict(BASE);b=dict(a,lean=-9,arm_f=(24,152),arm_b=(-28,90));c=dict(a,lean=25,hip=(4,0),arm_f=(92,90),arm_b=(-42,55),leg_f=(40,4),leg_b=(-36,-14))
 if k=='cross':c.update(arm_f=(28,145),arm_b=(92,90))
 if k in ('kick','spin','sweep','slam'):
  b.update(leg_f=(70,-35));c.update(lean=-15,leg_f=(108,95),arm_f=(36,130),arm_b=(-38,65));
  if k=='spin':c.update(leg_f=(30,-10),leg_b=(106,93))
  if k=='sweep':c.update(hip=(0,10),lean=23,leg_f=(95,82))
  if k=='slam':c.update(lean=33,leg_f=(63,-22),arm_f=(64,40),arm_b=(70,45))
 if k in ('lift','liftblade'):c.update(lean=-14,arm_f=(140,156),leg_f=(58,-18))
 if k in ('rasengan','giant','shuriken','cinema','bijuu','chidori','spear','fire','arrow','indra','electric','pillar','kurama','susanoo','blackfire','goldarm'):
  b.update(lean=0,arm_f=(58,145),arm_b=(62,144));c.update(lean=23,arm_f=(94,88),arm_b=(-25,70))
  if k in ('cinema','bijuu','kurama','susanoo','indra','kirin','pillar'):c.update(lean=-4,arm_f=(142,166),arm_b=(130,160))
 if k=='clone':c.update(arm_f=(92,90),arm_b=(77,91))
 if u<1/3:p=lerp_pose(full(a),full(b),smooth(u*6)) if u<1/6 else lerp_pose(full(b),full(c),smooth(u*6-1))
 elif u<2/3:
  p=dict(c);w=math.sin((u*3-1)*max(1,n)*math.tau);p.update(lean=c['lean']+w*4,arm_f=(c['arm_f'][0]+w*13,c['arm_f'][1]+w*13))
  if k=='clone':p.update(arm_b=(90,90) if w<0 else (-35,60))
 else:p=lerp_pose(full(c),full(a),smooth((u-2/3)*3))
 if slot.startswith('cr'):p.update(hip=(2,9),leg_f=(68,-33),leg_b=(35,-60))
 if slot.startswith('air') or slot=='d_air_hv':p.update(ground=False,leg_f=(48,-32),leg_b=(-28,-45))
 if k in ('sword','liftblade') and .15<u<.80:p.update(sword_angle=-100+190*min(1,max(0,(u-.15)/.5)),sword_len=45.)
 if cid=="sasuke":p["ninja_sheathed"]=not (k in ("sword","liftblade") and .15<u<.80)
 return full(p)
def build(cid,rig):
 moves={};poses={}
 for slot,(name,k,n) in TABLE[cid].items():
  air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;combo=slot.startswith('combo');last=slot in ('combo_lp_4','combo_lk_3');level='overhead' if air else 'low' if low else 'mid'
  start=7 if not sup else 18;gap=7 if n>1 else 0;reach=115 if k in ('sword','liftblade','clone') else 102
  m=AttackData(name,start,(n-1)*gap+5,17 if last else 10,damage=42 if n==1 else 30,hitbox=(-10,85 if not low else 55,reach,80 if not low else 54),level=level,hitstun=25,blockstun=14,knockback=30 if combo and not last else 165,block_knockback=10 if n>1 else 38,hitstop=0 if n>1 else 4,rehit=gap,move_vx=800 if k=='dash' else 0,move_window=(1,start) if k=='dash' else None,hover_air=air,spark='heavy' if n>1 or last else 'medium',scaling_floor=.6,cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ())
  if k in PROJ and not combo:
   gap,size,speed=PROJ[k];life=(n-1)*gap+5;start=75 if k=='cinema' else 38 if k in ('bijuu','kurama','susanoo','indra','kirin') else 18
   pd=ProjectileData(f'ninja_video:{cid}:{k}:{slot}',65,speed,size,(48,44),lifetime=life+(90 if speed else 0),power=8 if sup else 4,colors=((238,250,255),(75,175,255)),hitstun=max(26,gap+14),blockstun=16,knockback=0,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,launch=(250,150),knockdown=True,scaling_floor=.60,spark='heavy',level=level)
   m=AttackData(name,start,1,life+36,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose(cid,slot,u,m) for u in (0,.15,.33,.5,.66,.85,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 rig.update(canvas_w=720);poses['idle']=[dict(BASE,hip=(0,i)) for i in (0,.7,0,-.6)]
 return CharacterData(id=cid,name=cid.capitalize(),anime='Naruto',title='Rasengan · Kurama' if cid=='naruto' else 'Chidori · Susanoo',accent=(255,140,40) if cid=='naruto' else (120,90,200),moves=moves,rig=rig,poses=poses,walk_speed=160,back_speed=130,dash_speed=435,jump_velocity=485)

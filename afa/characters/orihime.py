"""Orihime: Shun Shun Rikka, original arcade choreography from reference footage."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS,ALIASES
from stand_motion import smooth
ROWS=[('Palma rápida','palm',1),('Chute lateral','kick',1),('Três impactos de energia','rush',3),('Koten Zanshun','blade',1),('Santen Kesshun','shield',1),('Soten Kisshun: esfera','bubble',18),('Palma em avanço','dash',1),('Chute em giro','kick',1),('Palmas ascendentes','rise',4),('Tsubaki: lâmina dourada','blade',1),('Shiten Kosshun','reflect',5),('Onda dourada','beam',14),('Palma baixa','palm',1),('Varredura','sweep',1),('Repulsão ascendente','rise',3),('Koten Zanshun rasteiro','blade',1),('Barreira rasteira','shield',1),('Pilares dourados','pillar',14),('Palma aérea','palm',1),('Chute aéreo','kick',1),('Impacto aéreo','rise',3),('Descida espiritual','drop',3),('Tsubaki aéreo','blade',1),('Esfera azul aérea','bubble',14),('Onda dourada aérea','beam',14),('Palma diagonal','palm',1),('Chute descendente','drop',1),('Lâmina diagonal','blade',1),('Espiral verde e rosa','spiral',18),('Coluna dourada aérea','pillar',14),('Repulsão próxima','dash',2),('Shun Shun Rikka: espiral','spiral',18),('Ichigo e Orihime: luz conjunta','duo',25),('Santen Kesshun: impacto dourado','reflect',14),('Espiral aérea','spiral',18),('Ichigo e Orihime: luz conjunta aérea','duo',25),('Impacto dourado aéreo','reflect',14),('Palma curta','palm',1),('Palma cruzada','cross',1),('Chute curto','kick',1),('Repulsão de luz','rise',1),('Chute em giro','kick',1),('Palmas em avanço','dash',1),('Impacto final','drop',1)]
TABLE=dict(zip(SLOTS,ROWS))
PROJ={'blade':(0,(60,90),520),'shield':(0,(55,115),0),'bubble':(6,(135,135),0),'reflect':(6,(92,135),0),'beam':(5,(280,100),0),'pillar':(6,(150,210),0),'spiral':(5,(145,155),0),'duo':(5,(240,220),0)}
BASE=dict(lean=0,hip=(0,0),head=(0,0),arm_f=(22,115),arm_b=(-17,45),leg_f=(13,-4),leg_b=(-17,-5),ground=True,hair_wind=0.)
def spec(slot):return TABLE.get(ALIASES.get(slot,slot),ROWS[0])
def count(name):return spec(name.split(':',2)[2])[2]
def pose_at(slot,u,m):
 from sprites import full,lerp_pose
 _,k,n=spec(slot);u=max(0,min(1,u));a=dict(BASE);b=dict(a,lean=-10,arm_f=(25,150),arm_b=(-30,105));c=dict(a,lean=18,arm_f=(92,90),arm_b=(-30,40),leg_f=(31,-3),leg_b=(-30,-10))
 if k=='cross':c.update(arm_f=(25,130),arm_b=(91,96),lean=14)
 if k in ('kick','sweep','drop'):
  b.update(leg_f=(65,-35),lean=-12);c.update(leg_f=(100,80),lean=-18,arm_f=(40,125),arm_b=(-40,60))
  if k=='sweep':c.update(hip=(0,11),lean=26,leg_f=(85,70))
  if k=='drop':c.update(lean=25,leg_f=(45,15),arm_f=(85,58),arm_b=(55,80))
 if k=='rise':c.update(lean=-10,arm_f=(145,158),arm_b=(72,130))
 if k in ('rush','dash'):b.update(lean=32,leg_f=(48,-25),leg_b=(-43,-24));c.update(lean=28,arm_f=(98,90),arm_b=(67,85))
 if k in PROJ:
  b.update(lean=-4,arm_f=(45,155),arm_b=(47,148));c.update(lean=6,arm_f=(92,93),arm_b=(85,95),leg_f=(20,-5),leg_b=(-24,-8))
  if k=='blade':c.update(arm_b=(-18,55),arm_f=(106,99),lean=19)
  if k=='bubble':c.update(arm_f=(77,111),arm_b=(92,115))
  if k=='spiral':c.update(arm_f=(111,118),arm_b=(28,150),lean=12)
  if k=='duo':c.update(arm_f=(115,130),arm_b=(104,127),lean=8)
  if k=='pillar':c.update(arm_f=(138,155),arm_b=(125,145),lean=-7)
 if u<1/6:p=lerp_pose(full(a),full(b),smooth(u*6))
 elif u<1/3:p=lerp_pose(full(b),full(c),smooth(u*6-1))
 elif u<2/3:
  p=dict(c);w=math.sin((u*3-1)*math.tau*(2 if k in PROJ else max(1,n)));p.update(lean=c['lean']+w*3,arm_f=(c['arm_f'][0]+w*8,c['arm_f'][1]+w*7))
 else:p=lerp_pose(full(c),full(a),smooth((u-2/3)*3))
 if slot.startswith('cr'):p.update(hip=(0,8),leg_f=(65,-32),leg_b=(35,-56))
 if slot.startswith('air') or slot=='d_air_hv':p.update(ground=False,leg_f=(43,-28),leg_b=(-29,-42))
 p.update(hair_wind=max(0,p['lean'])*.55+math.sin(u*math.tau*3)*3,fx_phase=u)
 return full(p)
def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;combo=slot.startswith('combo');last=slot in ('combo_lp_4','combo_lk_3');level='overhead' if air else 'low' if low else 'mid';gap=6 if n>1 else 0;start=8
  m=AttackData(name,start,(n-1)*gap+5,17 if last else 10,damage=40 if n==1 else 28,hitbox=(-10,85 if not low else 55,100,70 if not low else 54),level=level,hitstun=25,blockstun=14,knockback=30 if combo and not last else 160,block_knockback=20,hitstop=0 if n>1 else 4,rehit=gap,move_vx=650 if k=='dash' else 0,move_window=(1,start) if k=='dash' else None,hover_air=air,spark='heavy' if n>1 or last else 'medium',scaling_floor=.6,cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ())
  if k in PROJ:
   gap,size,speed=PROJ[k];life=max(5,(n-1)*gap+5);start=145 if k=='duo' else 38 if k in ('spiral','beam','pillar') else 14;life=max(life,35) if k=='shield' else life
   pd=ProjectileData(f'orihime_video:{k}:{slot}',65,speed,size,(48,44),lifetime=life+(90 if speed else 0),power=9 if k in ('shield','reflect') else 7 if sup else 4,colors=((255,250,225),(255,182,46)),hitstun=max(26,gap+14),blockstun=16,knockback=0,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,launch=(220,130),knockdown=k!='shield',scaling_floor=.6,spark='heavy',level=level)
   m=AttackData(name,start,1,life+24 if speed==0 else 22,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.15,.33,.5,.66,.85,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,i),hair_wind=j) for i,j in ((0,0),(.6,1.5),(0,1),(-.5,-1))]
 rig=dict(orihime_sprite=True,skin=(246,205,176),hair=(192,105,52),eye=(85,72,55),torso=(240,240,238),under=(224,228,226),belt=(30,31,33),arm_up=(240,240,238),arm_lo=(246,205,176),glove=None,leg_up=(240,240,238),leg_lo=(240,240,238),boot=(65,65,66),armor=None,aura=(255,195,52),canvas_w=640,scale=.94)
 return CharacterData(id='orihime',name='Orihime Inoue',anime='Bleach',title='Shun Shun Rikka · Santen Kesshun',accent=(255,191,55),moves=moves,rig=rig,poses=poses,walk_speed=178,back_speed=148,dash_speed=560,jump_velocity=485)

"""Kizaru: articulated arcade character inspired by the supplied showcase."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS,ALIASES
BASE=dict(lean=0,hip=(0,0),head=(0,0),arm_f=(12,24),arm_b=(-13,25),leg_f=(11,-5),leg_b=(-15,-5),ground=True)
ROWS=[('Palma veloz','jab',1),('Chute de luz','kick',1),('Chutes relâmpago','rush',4),('Laser do dedo','laser',1),('Ama no Murakumo','sword',4),('Laser luminoso','beam',12),('Avanço de fótons','dash',1),('Chute horizontal','kick',1),('Chute ascendente','rise',2),('Yata no Kagami','mirror',5),('Corte luminoso','sword',5),('Explosão de luz','burst',14),('Palma baixa','jab',1),('Rasteira luminosa','sweep',1),('Ascensão de luz','rise',2),('Laser rasteiro','laser',1),('Clarão dourado','burst',6),('Pilar de luz','pillar',14),('Palma aérea','jab',1),('Chute aéreo','kick',1),('Chutes aéreos','rush',3),('Mergulho luminoso','drop',2),('Laser aéreo','laser',1),('Espada aérea','sword',4),('Rajada aérea','rain',12),('Palma diagonal','cross',1),('Chute diagonal','kick',1),('Laser diagonal','laser',1),('Reflexo luminoso','mirror',5),('Chuva diagonal','rain',12),('Projeção','throw',1),('Yasakani no Magatama','rain',28),('Laser de luz máxima','beam',22),('Explosão de fótons','burst',20),('Magatama aéreo','rain',28),('Laser máximo aéreo','beam',22),('Clarão aéreo','burst',20),('Palma','jab',1),('Cruzado','cross',1),('Chute luminoso','kick',1),('Chute final','rise',1),('Chute lateral','kick',1),('Giro de luz','spin',1),('Chute descendente','drop',1)]
assert len(ROWS)==len(SLOTS)
TABLE=dict(zip(SLOTS,ROWS))
PROJ={'laser':(110,14,70,65),'sword':(100,85,65,62),'mirror':(240,60,130,55),'beam':(540,110,275,65),'burst':(170,150,85,70),'pillar':(130,270,80,135),'rain':(350,285,175,140)}
def spec(slot):return TABLE.get(ALIASES.get(slot,slot),ROWS[0])
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def pose_at(slot,u,m):
 from sprites import full,lerp_pose
 _,k,n=spec(slot);a=dict(BASE);b=dict(a,lean=-10,arm_f=(35,115),arm_b=(-18,20));c=dict(a,lean=12,arm_f=(95,90),arm_b=(-15,20),leg_f=(25,-7),leg_b=(-25,-10))
 if k in ('kick','spin','sweep','rise','drop','rush'):
  b.update(lean=-12,leg_f=(65,-43),arm_f=(17,28));c.update(lean=-14,leg_f=(100,88),arm_f=(5,22),arm_b=(-20,28))
  if k=='rise':c.update(leg_f=(145,165),lean=-18)
  if k=='sweep':c.update(hip=(0,12),leg_f=(95,75),leg_b=(35,-60),lean=18)
  if k=='drop':c.update(lean=22,leg_f=(45,-45),leg_b=(-36,-21))
  if k=='spin':c.update(leg_f=(18,-10),leg_b=(100,89),lean=-20)
 if k=='cross':c.update(arm_f=(15,22),arm_b=(95,90))
 if k=='dash':b.update(lean=26,leg_f=(45,-24),leg_b=(-36,-15));c.update(lean=24)
 if k in ('laser','beam'):b.update(arm_f=(54,145),arm_b=(8,18));c.update(lean=0,arm_f=(90,90),arm_b=(-8,16))
 if k=='sword':b.update(arm_f=(140,160),arm_b=(44,130));c.update(arm_f=(91,90),arm_b=(35,128),lean=13)
 if k=='mirror':b.update(arm_f=(65,145),arm_b=(45,135));c.update(arm_f=(95,93),arm_b=(80,110),lean=24)
 if k in ('burst','pillar'):b.update(arm_f=(44,130),arm_b=(32,145));c.update(arm_f=(122,150),arm_b=(112,150),lean=-3)
 if k=='rain':b.update(arm_f=(60,135),arm_b=(40,140),leg_f=(40,-22));c.update(arm_f=(132,145),arm_b=(115,130),leg_f=(42,-25),leg_b=(-33,-22),lean=-6,ground=not slot.startswith('air'))
 if u<.16:p=lerp_pose(full(a),full(b),ease(u/.16))
 elif u<1/3:p=lerp_pose(full(b),full(c),ease((u-.16)/(1/3-.16)))
 elif u<.83:
  p=full(c); wave=math.sin((u-1/3)*math.tau*max(1,min(n,8)));p['lean']+=wave*1.5
  if k=='rush':p.update(leg_f=(100,90) if wave>0 else (54,-35),leg_b=(-23,-10) if wave>0 else (99,90))
  if k=='sword':p.update(arm_f=(95+wave*40,90+wave*40))
 else:p=lerp_pose(full(c),full(a),ease((u-.83)/.17))
 if slot.startswith('cr'):p.update(hip=(0,11),leg_b=(35,-58))
 if slot.startswith('air'):p.update(ground=False,leg_b=(-35,-28))
 p['kizaru_phase']=u*math.tau*3;p['kizaru_sword']=k=='sword' and .15<u<.88
 # Hands come out of the pockets on anticipation and return on recovery.
 p['kizaru_pockets']=0.0 if slot.startswith(('air','cr')) else max(1-ease(u/.16),ease((u-.83)/.17))
 return full(p)
def intro_pose(u):
 from sprites import full,lerp_pose
 a=dict(BASE,arm_f=(55,145),head=(0,-2));p=lerp_pose(full(a),full(BASE),ease(u));p['kizaru_phase']=u*math.tau;p['kizaru_pockets']=ease(u);return p
def run_poses():
 from sprites import full
 return [full(dict(BASE,lean=14,arm_f=(8+16*math.sin(i*math.tau/12),25),arm_b=(-8-16*math.sin(i*math.tau/12),25),leg_f=(40*math.sin(i*math.tau/12),-10+22*math.cos(i*math.tau/12)),leg_b=(-40*math.sin(i*math.tau/12),-10-22*math.cos(i*math.tau/12)),kizaru_phase=i*math.tau/12)) for i in range(12)]
def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith('cr') or k=='sweep';sup='ult' in slot;combo=slot.startswith('combo');gap=5 if n>1 else 0;start=6 if not sup else 18;moving=k in ('dash','rush');level='overhead' if air else 'low' if low else 'mid'
  m=AttackData(name,start,(n-1)*gap+4,13,damage=57 if n==1 else 35,hitbox=(-5,47 if low else 76,98 if moving else 76,45 if low else 68),level=level,hitstun=24,blockstun=13,knockback=0 if n>1 or combo else 135,block_knockback=5 if n>1 else 28,hitstop=0 if n>1 else 4,rehit=gap,move_vx=760 if moving else 0,move_window=(0,start+2) if moving else None,hover_air=air,scaling_floor=.6,spark='heavy',cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k=='throw':m=AttackData(name,5,2,35,damage=125,is_throw=True,throw_range=46,throw_release=16,launch=(230,210),spark='heavy')
  if k in PROJ:
   w,h,offset,height=PROJ[k];gap=4 if n>=20 else 6;life=52 if k=='laser' else (n-1)*gap+3;start=32 if sup else 14
   pd=ProjectileData(f'kizaru:{k}:{slot}',65 if sup else 54,1250 if k=='laser' else 0,(w,h),(offset,height),lifetime=life,power=8 if sup else 4,colors=((255,255,220),(255,194,35)),level=level,hitstun=gap+22,blockstun=14,knockback=0,block_knockback=0,hitstop=0,rehit=0 if k=='laser' else gap,scaling_floor=.58,spark='ultimate' if sup else 'heavy',shake=.16 if sup else .06)
   m=AttackData(name,start,1,life+15,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy',move_vx=780 if k=='mirror' and not air else 0,move_window=(0,start-1) if k=='mirror' and not air else None)
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.16,1/3,.48,.64,.83,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,.5*math.sin(i*math.tau/8)),kizaru_phase=i*math.tau/8,kizaru_pockets=1.0) for i in range(8)];poses['intro']=[intro_pose(i/12) for i in range(13)];poses['win']=[intro_pose(1.0)]
 rig=dict(kizaru_sprite=True,skin=(210,163,116),hair=(29,24,22),eye=(116,77,35),torso=(192,147,28),under=(25,76,78),belt=(138,99,22),arm_up=(192,147,28),arm_lo=(192,147,28),glove=(211,168,121),leg_up=(192,147,28),leg_lo=(192,147,28),boot=(228,235,224),armor=(255,221,93),aura=(255,211,38),scale=1.14,canvas_w=260)
 return CharacterData(id='kizaru',name='Kizaru',anime='One Piece',title='Almirante da Luz',accent=rig['aura'],rig=rig,moves=moves,poses=poses,walk_speed=365,back_speed=300,dash_speed=1580,dash_frames=13,backdash_speed=1450,backdash_frames=13,backdash_invuln=10,jump_velocity=530,jump_forward=270,jump_back=230,stand_h=95,crouch_h=54,air_h=70,pushbox_w=35)

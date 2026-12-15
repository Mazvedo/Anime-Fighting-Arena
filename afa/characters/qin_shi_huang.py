"""Qin Shi Huang — stylized arcade techniques inspired by the supplied gameplay."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS, ALIASES
BASE=dict(lean=0,hip=(0,0),head=(0,0),arm_f=(48,150),arm_b=(26,105),leg_f=(22,-8),leg_b=(-24,-10),ground=True,qin_sword=0.,qin_unmask=0.,qin_phase=0.)
ROWS=[('Palma imperial','palm',1),('Chute imperial','kick',1),('Forma da lança','thrust',3),('Forma da armadura: anéis','ring',4),('Forma da tartaruga','guard',3),('Forma do alabarde: arco solar','arc',10),('Passo imperial','dash',1),('Chute em giro','spin',1),('Palma ascendente','rise',2),('Forma da besta: esfera de ar','orb',2),('Onda imperial','wave',5),('Forma da lança: luz dourada','pillar',12),('Palma baixa','low',1),('Giro rasteiro','sweep',1),('Elevação imperial','rise',2),('Onda rasteira','wave',4),('Impacto da terra','earth',5),('Colunas imperiais','pillar',10),('Palma aérea','palm',1),('Chute aéreo','kick',1),('Impacto descendente','drop',2),('Queda imperial','earth',4),('Esfera aérea','orb',2),('Arco aéreo','arc',5),('Coluna aérea','pillar',10),('Palma diagonal','palm',1),('Chute diagonal','kick',1),('Onda diagonal','wave',4),('Anéis celestes','ring',5),('Impacto celestial','earth',8),('Projeção imperial','throw',1),('Chi You: forma da espada','sword',24),('Forma da armadura: força da andorinha','finale',20),('Imperador: despertar','pillar',15),('Forma da espada aérea','sword',24),('Força da andorinha aérea','finale',20),('Despertar aéreo','pillar',15),('Palma imperial','palm',1),('Giro de energia','spin',1),('Palma reversa','cross',1),('Elevação do imperador','rise',1),('Chute ascendente','kick',1),('Impacto circular','sweep',1),('Palma final','rise',1)]
TABLE=dict(zip(SLOTS,ROWS));assert len(TABLE)==len(SLOTS)
PROJ={'ring':(124,105,64,55,0),'guard':(112,118,46,60,0),'orb':(48,48,37,55,420),'arc':(168,130,84,65,0),'wave':(140,78,60,39,80),'earth':(165,145,82,60,0),'pillar':(180,280,85,130,0),'sword':(290,200,130,84,0),'finale':(300,230,135,95,0)}
def spec(slot):return TABLE.get(ALIASES.get(slot,slot),ROWS[0])
def ease(u):u=max(0,min(1,u));return u*u*(3-2*u)
def pose_at(slot,u,m=None):
 from sprites import full,lerp_pose
 _,k,n=spec(slot);a=dict(BASE);b=dict(a,lean=-12,arm_f=(38,162),arm_b=(-28,92));c=dict(a,lean=19,arm_f=(92,90),arm_b=(26,150),leg_f=(38,-10),leg_b=(-32,-12))
 if k in ('kick','spin','sweep'):
  b.update(leg_f=(67,-40),lean=-9);c.update(lean=-16,leg_f=(103,90),arm_f=(45,145),arm_b=(-33,65))
  if k=='spin':c.update(leg_b=(106,87),leg_f=(18,-8))
  if k=='sweep':c.update(hip=(0,12),lean=22,leg_f=(95,80))
 if k=='cross':c.update(arm_f=(35,150),arm_b=(92,90))
 if k=='rise':c.update(lean=-12,arm_f=(141,160),leg_f=(50,-20))
 if k in ('drop','earth','low'):c.update(lean=30,arm_f=(58,42),arm_b=(44,125),hip=(0,8),leg_f=(50,-24))
 if k in ('ring','guard'):b.update(arm_f=(68,151),arm_b=(62,145));c.update(lean=0,arm_f=(83,104),arm_b=(66,127))
 if k in ('orb','wave'):c.update(lean=12,arm_f=(90,90),arm_b=(15,120))
 if k in ('pillar','finale'):b.update(arm_f=(130,160),arm_b=(-25,70));c.update(lean=7,arm_f=(94,110),arm_b=(40,150))
 if k=='sword':b.update(arm_f=(135,160),qin_sword=1.);c.update(arm_f=(94,90),qin_sword=1.)
 if u<.16:p=lerp_pose(full(a),full(b),ease(u/.16))
 elif u<1/3:p=lerp_pose(full(b),full(c),ease((u-.16)/(1/3-.16)))
 elif u<.84:
  p=full(c);w=math.sin((u-1/3)*math.tau*min(n,8));p['lean']+=w*4
  if k in ('thrust','arc','sword','finale'):p.update(arm_f=(92+w*33,108+w*47),arm_b=(36-w*22,132-w*21))
 else:p=lerp_pose(full(c),full(a),ease((u-.84)/.16))
 if slot.startswith('cr'):p.update(hip=(0,10),leg_b=(35,-58))
 if slot.startswith('air'):p.update(ground=False,leg_b=(-35,-28))
 p.update(qin_phase=u*math.tau*3,qin_unmask=float(k in ('sword','finale') and .10<u<.94),qin_sword=float(k=='sword' and .12<u<.9),qin_angle=-100+150*math.sin(u*math.tau*3))
 return full(p)
def intro_pose(u):
 from sprites import full,lerp_pose
 p=lerp_pose(full(dict(BASE,arm_f=(130,162),arm_b=(-50,65))),full(BASE),ease(u));p['qin_phase']=u*math.tau;return p
def run_poses():
 from sprites import full
 return [full(dict(BASE,lean=16,arm_f=(58,130),arm_b=(-30,65),leg_f=(40*math.sin(i*math.tau/12),-8+23*math.cos(i*math.tau/12)),leg_b=(-40*math.sin(i*math.tau/12),-8-23*math.cos(i*math.tau/12)),qin_phase=i*math.tau/12)) for i in range(12)]
def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith('cr') or k=='sweep';sup='ult' in slot;combo=slot.startswith('combo');gap=5 if n>1 else 0;start=6 if not sup else 18;level='overhead' if air else 'low' if low else 'mid'
  m=AttackData(name,start,(n-1)*gap+4,12,damage=60 if n==1 else 35,hitbox=(-5,45 if low else 76,79,45 if low else 65),level=level,hitstun=25,blockstun=13,knockback=0 if n>1 or combo else 140,block_knockback=5 if n>1 else 26,hitstop=0 if n>1 else 4,rehit=gap,move_vx=650 if k=='dash' else 0,move_window=(0,start+2) if k=='dash' else None,hover_air=air,scaling_floor=.6,spark='heavy',cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k=='throw':m=AttackData(name,5,2,35,damage=125,is_throw=True,throw_range=46,throw_release=16,launch=(230,210),spark='heavy')
  if k in PROJ:
   w,h,ox,oy,speed=PROJ[k];gap=4 if n>=20 else 6;life=(n-1)*gap+3 if k!='orb' else 48;start=28 if sup else 14
   pd=ProjectileData(f'qin:{k}:{slot}',40 if sup else 47,speed,(w,h),(ox,oy),lifetime=life,power=8 if sup else 4,colors=((255,251,207),(246,177,42)),level=level,hitstun=gap+23,blockstun=14,knockback=0,block_knockback=0,hitstop=0,rehit=gap,scaling_floor=.58,spark='ultimate' if sup else 'heavy',shake=.12 if sup else .05)
   m=AttackData(name,start,1,(life if not speed else 12)+14,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.16,1/3,.48,.64,.84,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,.5*math.sin(i*math.tau/8)),qin_phase=i*math.tau/8) for i in range(8)];poses['intro']=[intro_pose(i/12) for i in range(13)];poses['win']=[intro_pose(1)]
 rig=dict(qin_sprite=True,skin=(218,180,163),hair=(49,32,83),eye=(143,98,205),torso=(31,25,50),under=(27,24,46),belt=(224,188,111),arm_up=(41,30,67),arm_lo=(43,34,70),glove=(192,163,100),leg_up=(193,160,104),leg_lo=(34,29,56),boot=(40,31,61),armor=(216,180,95),aura=(255,204,71),scale=1.08,canvas_w=260)
 return CharacterData(id='qin_shi_huang',name='Qin Shi Huang',anime='Record of Ragnarok',title='Primeiro Imperador',accent=rig['aura'],rig=rig,moves=moves,poses=poses,walk_speed=240,back_speed=190,dash_speed=850,dash_frames=13,backdash_speed=590,backdash_frames=12,jump_velocity=510,jump_forward=265,jump_back=220,stand_h=94,crouch_h=58,air_h=72,pushbox_w=36)

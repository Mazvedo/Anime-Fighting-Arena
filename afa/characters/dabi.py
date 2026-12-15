"""Dabi — original arcade choreography inspired by the supplied showcase."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS,ALIASES
BASE=dict(lean=2,hip=(0,0),head=(0,0),arm_f=(15,18),arm_b=(-13,-5),leg_f=(20,-7),leg_b=(-20,-9),ground=True)
ROWS=[('Palma','jab',1),('Chute lateral','kick',1),('Combo de chamas','rush',3),('Rajada azul','beam',7),('Pilar azul','pillar',7),('Onda crematoria','wave',19),('Palma em avanço','dash',1),('Chute em avanço','kick',1),('Ascensão azul','rise',3),('Jato de chamas','beam',11),('Esfera giratória','orb',13),('Parede de fogo','wall',19),('Palma baixa','jab',1),('Rasteira','sweep',1),('Corte ascendente de chamas','rise',3),('Chamas rasteiras','groundfire',5),('Erupção azul','pillar',7),('Inferno ascendente','pillar',14),('Palma aérea','jab',1),('Chute aéreo','kick',1),('Chama descendente','drop',3),('Mergulho azul','drop',3),('Jato aéreo','beam',7),('Esfera aérea','orb',10),('Onda aérea','wave',13),('Palma descendente','cross',1),('Chute descendente','kick',1),('Jato diagonal','beam',8),('Erupção descendente','pillar',7),('Parede aérea','wall',14),('Projeção','throw',1),('Rajada azul contínua','beam',19),('Vórtice crematorio','orb',31),('Inferno azul colossal','finale',31),('Rajada contínua aérea','beam',19),('Vórtice aéreo','orb',31),('Inferno colossal aéreo','finale',31),('Palma rápida','jab',1),('Cruzado','cross',1),('Ascensão','rise',1),('Palma final','dash',1),('Rasteira','sweep',1),('Chute giratório','kick',1),('Impacto final','drop',1)]
assert len(ROWS)==len(SLOTS)
TABLE=dict(zip(SLOTS,ROWS))
PROJ={'beam':(530,100),'pillar':(150,340),'wave':(390,300),'wall':(310,340),'orb':(184,184),'groundfire':(320,90),'finale':(580,350)}
def spec(slot):return TABLE.get(ALIASES.get(slot,slot),ROWS[0])
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def intro_pose(u):
 from sprites import full,lerp_pose
 a=dict(BASE,head=(0,3),arm_f=(10,10));b=dict(BASE,lean=-5,arm_f=(42,145),arm_b=(-20,12));return lerp_pose(full(a),full(b),ease(u/.48)) if u<.48 else lerp_pose(full(b),full(BASE),ease((u-.65)/.35))
def pose_at(slot,u,m):
 from sprites import full,lerp_pose
 _,k,n=spec(slot);u=max(0,min(1,u));a=dict(BASE);b=dict(a,lean=-8,arm_f=(-45,-20),arm_b=(24,125));c=dict(a,lean=15,arm_f=(94,90),arm_b=(-20,18),leg_f=(34,-5),leg_b=(-30,-14))
 if k=='cross':c.update(arm_f=(20,130),arm_b=(94,90))
 if k in ('kick','sweep','drop'):
  b.update(lean=-10,leg_f=(65,-40));c.update(lean=-12,leg_f=(100,90),arm_f=(36,120))
  if k=='sweep':c.update(hip=(0,9),leg_f=(96,83),leg_b=(41,-65))
  if k=='drop':c.update(lean=28,leg_f=(45,-50),arm_f=(58,30))
 if k=='rise':b.update(hip=(0,6),arm_f=(-25,10));c.update(lean=-10,arm_f=(150,165))
 if k in ('dash','rush'):b.update(lean=38,arm_f=(-42,20),arm_b=(-50,25),leg_f=(48,-22),leg_b=(-44,-19));c.update(lean=28)
 if k=='beam':b.update(arm_f=(35,145),arm_b=(-14,20));c.update(lean=8,arm_f=(91,90),arm_b=(-18,12))
 if k in ('pillar','groundfire'):b.update(arm_f=(45,145),hip=(0,6));c.update(lean=23,arm_f=(48,28),arm_b=(-35,32))
 if k=='orb':b.update(arm_f=(55,145),arm_b=(38,155));c.update(lean=-4,arm_f=(70,135),arm_b=(85,110))
 if k in ('wave','wall'):b.update(arm_f=(-65,-20),lean=-12);c.update(arm_f=(125,155),arm_b=(-26,24),lean=12)
 if k=='finale':b.update(lean=-12,arm_f=(-55,-35),arm_b=(48,145));c.update(lean=10,arm_f=(96,92),arm_b=(86,100))
 if u<.16:p=lerp_pose(full(a),full(b),ease(u/.16))
 elif u<1/3:p=lerp_pose(full(b),full(c),ease((u-.16)/(1/3-.16)))
 elif u<.86:
  p=full(c);w=math.sin(u*math.tau*min(n,10));p['lean']+=w*2
  if k=='rush':p.update(arm_f=(96,90) if w>0 else (34,145),arm_b=(-22,34) if w>0 else (96,90))
 else:p=lerp_pose(full(c),full(a),ease((u-.86)/.14))
 if slot.startswith('cr'):p.update(hip=(0,9),leg_f=(65,-33),leg_b=(35,-58))
 if slot.startswith('air'):p.update(ground=False,leg_f=p['leg_f'] if k in ('kick','drop') else (42,-30),leg_b=(-27,-38))
 p['dabi_phase']=u*math.tau*3;return full(p)
def run_poses():
 from sprites import full
 return [full(dict(BASE,lean=32,arm_f=(-33+22*math.sin(i*math.tau/12),22),arm_b=(-33-22*math.sin(i*math.tau/12),28),leg_f=(48*math.sin(i*math.tau/12),-12+24*math.cos(i*math.tau/12)),leg_b=(-48*math.sin(i*math.tau/12),-12-24*math.cos(i*math.tau/12)),hip=(0,1.4*math.sin(i*math.tau/6)),dabi_phase=i*math.tau/12)) for i in range(12)]
def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith(('cr','air_d')) or k=='sweep';sup='ult' in slot;combo=slot.startswith('combo');level='overhead' if air else 'low' if low else 'mid';gap=5 if n>1 else 0;start=7 if not sup else 19;moving=k in ('dash','rush');reach=112 if moving else 86
  m=AttackData(name,start,(n-1)*gap+4,13,damage=44 if n==1 else 31,hitbox=(-8,52 if low else 82,reach,52 if low else 78),level=level,hitstun=24,blockstun=14,knockback=0 if n>1 or combo else 135,block_knockback=5 if n>1 else 30,hitstop=0 if n>1 else 4,rehit=gap,move_vx=780 if moving else 0,move_window=(0,start+2) if moving else None,hover_air=air,scaling_floor=.6,spark='heavy',cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k=='throw':m=AttackData(name,5,2,35,damage=115,is_throw=True,throw_range=45,throw_release=16,launch=(230,210),spark='heavy')
  if k in PROJ:
   w,h=PROJ[k];gap=4 if n>=19 else 6;life=(n-1)*gap+2;start=44 if k=='finale' else 28 if sup else 17;offset=70 if k in ('orb','pillar') else w*.40
   pd=ProjectileData(f'dabi:{k}:{slot}',84 if k=='finale' else 64 if sup else 49,0,(w,h),(offset,42),lifetime=life,power=8 if sup else 4,colors=((225,255,255),(37,141,255)),level=level,hitstun=gap+22,blockstun=15,knockback=0,block_knockback=0,hitstop=0,rehit=gap,scaling_floor=.6,spark='heavy',shake=.18 if sup else .08)
   m=AttackData(name,start,1,life+20,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.16,1/3,.48,.64,.86,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,.5*math.sin(i*math.tau/8)),dabi_phase=i*math.tau/8) for i in range(8)];poses['intro']=[intro_pose(i/12) for i in range(13)];poses['win']=[intro_pose(.55)]
 rig=dict(dabi_sprite=True,skin=(229,186,160),hair=(24,28,38),eye=(72,193,224),torso=(29,35,48),under=(221,223,224),belt=(74,75,80),arm_up=(29,35,48),arm_lo=(99,62,91),glove=None,leg_up=(36,38,46),leg_lo=(30,33,40),boot=(23,25,32),armor=None,aura=(42,169,255),scale=1.08,canvas_w=300)
 return CharacterData(id='dabi',name='Dabi',anime='My Hero Academia',title='Chamas azuis',accent=rig['aura'],rig=rig,moves=moves,poses=poses,walk_speed=195,back_speed=158,dash_speed=690,jump_velocity=520,stand_h=84,crouch_h=49,air_h=62,pushbox_w=34)

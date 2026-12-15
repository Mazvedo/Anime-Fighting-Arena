"""All Might — arcade character based on the supplied showcase."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS,ALIASES
BASE=dict(lean=1,hip=(0,0),head=(0,0),arm_f=(-25,110),arm_b=(35,145),leg_f=(25,-9),leg_b=(-28,-12),ground=True)
ROWS=[
('Soco do símbolo','jab',1),('Chute lateral','kick',1),('Detroit combo','rush',4),('Texas Smash','wind',5),('Carolina Smash','crosswind',3),('Detroit Smash','smash',14),
('Passo heroico','dash',1),('Joelhada','knee',1),('Oklahoma ascendente','rise',3),('Missouri Smash','rushwave',8),('New Hampshire Smash','propel',6),('Oklahoma Smash','tornado',14),
('Soco baixo','jab',1),('Rasteira','sweep',1),('Smash ascendente','rise',3),('Texas baixo','windlow',5),('Impacto sísmico','quake',6),('California Smash','quake',9),
('Soco aéreo','jab',1),('Chute aéreo','kick',1),('Detroit descendente','drop',3),('Smash de mergulho','drop',4),('Texas aéreo','wind',5),('Carolina aérea','crosswind',5),('Detroit aéreo','smash',14),
('Cruzado diagonal','cross',1),('Chute diagonal','kick',1),('Vento descendente','windlow',5),('Propulsão aérea','propel',6),('California aérea','quake',9),('Projeção heroica','throw',1),
('Double Detroit — rajada dourada','barrage',20),('Oklahoma — turbilhão','tornado',14),('United States of Smash — Last Arc','finale',32),('Double Detroit aéreo','barrage',20),('Oklahoma aéreo','tornado',14),('United States of Smash aéreo','finale',32),
('Direto','jab',1),('Cruzado','cross',1),('Gancho ascendente','rise',1),('Smash final','dash',1),('Chute baixo','sweep',1),('Joelhada alta','knee',1),('Chute descendente','drop',1)]
assert len(ROWS)==len(SLOTS)
TABLE=dict(zip(SLOTS,ROWS))
PROJ={'wind':(165,100,480),'windlow':(155,85,460),'crosswind':(160,130,0),'rushwave':(210,125,0),'propel':(155,120,0),'quake':(220,145,0),'smash':(280,190,0),'tornado':(260,230,0),'barrage':(430,170,0),'finale':(640,300,0)}
def spec(slot):return TABLE.get(ALIASES.get(slot,slot),ROWS[0])
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def intro_pose(u):
 from sprites import full,lerp_pose
 a=dict(BASE,lean=25,hip=(0,9),leg_f=(64,-38),leg_b=(42,-57),arm_f=(54,100),arm_b=(-35,70));b=dict(BASE,lean=-3,arm_f=(75,175),arm_b=(-75,-175),leg_f=(18,-7),leg_b=(-21,-8));c=dict(BASE,arm_f=(15,12),arm_b=(-14,-12))
 return lerp_pose(full(a),full(b),ease(u/.32)) if u<.32 else lerp_pose(full(b),full(c),ease((u-.65)/.22)) if u<.88 else lerp_pose(full(c),full(BASE),ease((u-.88)/.12))
def pose_at(slot,u,m):
 from sprites import full,lerp_pose
 _,k,n=spec(slot);u=max(0,min(1,u));a=dict(BASE);b=dict(a,lean=-14,arm_f=(-55,-24),arm_b=(40,152),leg_f=(35,-13));c=dict(a,lean=29,hip=(5,0),arm_f=(97,90),arm_b=(-43,58),leg_f=(46,6),leg_b=(-39,-14))
 if k=='cross':c.update(arm_f=(34,145),arm_b=(97,90))
 if k in ('kick','knee','sweep','drop'):
  b.update(lean=-14,leg_f=(70,-42));c.update(lean=-16,leg_f=(105,90),arm_f=(43,141),arm_b=(-42,68))
  if k=='knee':c.update(leg_f=(95,-25),lean=9)
  if k=='sweep':c.update(hip=(0,9),leg_f=(96,83),leg_b=(41,-65),lean=24)
  if k=='drop':c.update(lean=36,leg_f=(46,-53),leg_b=(18,-34),arm_f=(52,26),arm_b=(40,70))
 if k=='rise':b.update(hip=(0,6),arm_f=(-25,10));c.update(lean=-15,arm_f=(145,169),leg_f=(55,-19))
 if k in ('dash','rush','rushwave','propel'):b.update(lean=39,arm_f=(-38,38),arm_b=(-55,32),leg_f=(52,-24),leg_b=(-44,-19));c.update(lean=34,arm_f=(96,90),arm_b=(37,138))
 if k=='crosswind':b.update(arm_f=(52,167),arm_b=(52,155));c.update(lean=19,arm_f=(94,82),arm_b=(84,103))
 if k=='quake':b.update(arm_f=(145,170),arm_b=(130,166));c.update(lean=38,hip=(0,8),arm_f=(45,22),arm_b=(52,31),leg_f=(58,-31))
 if k=='tornado':b.update(lean=-9,arm_f=(66,151),arm_b=(-65,-145));c.update(lean=21,arm_f=(96,90),arm_b=(-94,-90))
 if k=='finale':b.update(lean=-18,arm_f=(-68,-45),arm_b=(45,159),leg_f=(48,-13));c.update(lean=35,arm_f=(106,91),arm_b=(-43,71),leg_f=(51,4),leg_b=(-43,-18))
 if u<.16:p=lerp_pose(full(a),full(b),ease(u/.16))
 elif u<1/3:p=lerp_pose(full(b),full(c),ease((u-.16)/(1/3-.16)))
 elif u<.85:
  p=full(c);w=math.sin((u-1/3)*math.tau*min(15,n)*2)
  if k in ('rush','rushwave','barrage'):p.update(lean=29+7*w,arm_f=(99,91) if w>=0 else (31,147),arm_b=(-39,62) if w>=0 else (98,91))
  elif k=='tornado':p.update(lean=20*w,arm_f=(92,90) if w>=0 else (-83,-90),arm_b=(-83,-90) if w>=0 else (92,90))
  else:p['lean']+=2*w
 else:p=lerp_pose(full(c),full(a),ease((u-.85)/.15))
 if slot.startswith('cr'):p.update(hip=(1,9),leg_f=(65,-33),leg_b=(35,-58))
 if slot.startswith('air') or slot=='d_air_hv':p.update(ground=False,leg_f=p['leg_f'] if k in ('kick','drop','knee') else (48,-34),leg_b=(-27,-44))
 return full(p)
def run_poses():
 from sprites import full
 return [full(dict(BASE,lean=25,leg_f=(45*math.sin(i*math.tau/12),-12+25*math.cos(i*math.tau/12)),leg_b=(-45*math.sin(i*math.tau/12),-12-25*math.cos(i*math.tau/12)),arm_f=(35+38*math.sin(i*math.tau/12),120),arm_b=(-30-35*math.sin(i*math.tau/12),110),hip=(0,1.6*math.sin(i*math.tau/6)))) for i in range(12)]
def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith(('cr','air_d')) or k in ('sweep','windlow');sup='ult' in slot;combo=slot.startswith('combo');level='overhead' if air else 'low' if low else 'mid';gap=6 if n>1 else 0;start=7 if not sup else 19;moving=k in ('dash','rush','propel','rushwave');reach=120 if moving else 100
  m=AttackData(name,start,(n-1)*gap+4,13 if not sup else 21,damage=60 if n==1 else 42,hitbox=(-8,62 if low else 100,reach,59 if low else 96),level=level,hitstun=25,blockstun=15,knockback=0 if n>1 or combo else 160,block_knockback=5 if n>1 else 35,hitstop=0 if n>1 else 4,rehit=gap,move_vx=840 if moving else 0,move_window=(0,start+2) if moving else None,hover_air=air,scaling_floor=.62,spark='ultimate' if sup else 'heavy',cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else (),shake=.4 if sup else .18)
  if k=='throw':m=AttackData(name,5,2,35,damage=130,is_throw=True,throw_range=52,throw_release=16,launch=(230,220),spark='heavy')
  if k in PROJ and not combo:
   w,h,speed=PROJ[k];gap=4 if n>=14 else 6;life=(n-1)*gap+2;start=78 if k=='finale' else 34 if sup else 15;offset=48 if w<200 else w*.40
   # Only the travelling single-pass waves have motion; other effects stay at impact.
   if speed: speed=0 # fixed broad wind pressure zone, ensures the full reference sequence
   pd=ProjectileData(f'all_might:{k}:{slot}',100 if k=='finale' else 65 if sup else 52,speed,(w,h),(offset,50),lifetime=life,power=9 if sup else 4,colors=((255,255,242),(255,195,55)),level=level,hitstun=gap+24,blockstun=16,knockback=0,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,scaling_floor=.62,spark='heavy',shake=.3 if sup else .15)
   m=AttackData(name,start,1,life+22,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy',move_vx=680 if moving else 0,move_window=(0,9) if moving else None)
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.16,1/3,.48,.64,.85,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,.5*math.sin(i*math.tau/8))) for i in range(8)]
 poses['intro']=[intro_pose(i/12) for i in range(13)];poses['win']=[intro_pose(.55)]
 rig=dict(all_might_sprite=True,skin=(234,170,119),hair=(251,218,89),eye=(0,0,0),torso=(38,51,123),under=(16,23,49),belt=(244,202,49),arm_up=(38,51,123),arm_lo=(244,202,49),glove=None,leg_up=(38,51,123),leg_lo=(38,51,123),boot=(244,202,49),armor=None,aura=(255,205,55),scale=1.28,canvas_w=320)
 return CharacterData(id='all_might',name='All Might',anime='My Hero Academia',title='Símbolo da Paz',accent=rig['aura'],rig=rig,moves=moves,poses=poses,walk_speed=187,back_speed=150,dash_speed=730,jump_velocity=550,stand_h=101,crouch_h=62,air_h=77,pushbox_w=43)

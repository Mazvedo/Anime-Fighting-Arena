"""Ochaco: articulated arcade kit, Zero Gravity launch and release."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS, ALIASES
BASE=dict(lean=3,hip=(0,0),head=(0,0),arm_f=(34,132),arm_b=(-36,87),leg_f=(19,-7),leg_b=(-22,-7),ground=True)
ROWS=[('Toque rápido','jab',1),('Chute curto','kick',1),('Gunhead: sequência','rush',3),('Toque Zero Gravity','touch',1),('Destroços flutuantes','rocks',3),('Zero Gravity: ascensão','lift',1),('Investida curta','dash',1),('Chute giratório','spin',1),('Salto ascendente','rise',1),('Gunhead: avanço','dash_touch',1),('Chuva de destroços','rain',4),('Zero Gravity: impacto','quake',1),('Toque baixo','jab',1),('Rasteira','sweep',1),('Chute ascendente','rise',1),('Deslizamento','slide',1),('Pedras suspensas','rocks',3),('Impacto de solo','quake',1),('Toque aéreo','jab',1),('Chute aéreo','kick',1),('Giro aéreo','spin',1),('Mergulho','drop',1),('Toque flutuante','touch',1),('Destroços aéreos','rocks',3),('Ascensão aérea','lift',1),('Toque diagonal','jab',1),('Chute descendente','kick',1),('Mergulho Zero Gravity','drop',1),('Chuva aérea','rain',4),('Queda gravitacional','quake',1),('Gunhead: projeção','throw',1),('Zero Gravity: subida e queda','lift',1),('Plus Ultra: liberação gravitacional','final',1),('Gunhead: impacto gravitacional','quake',1),('Zero Gravity aéreo','lift',1),('Plus Ultra aéreo','final',1),('Impacto aéreo','quake',1),('Palma rápida','jab',1),('Palma alternada','cross',1),('Chute em giro','spin',1),('Toque de lançamento','touch',1),('Rasteira curta','sweep',1),('Chute ascendente','rise',1),('Impacto final','drop',1)]
assert len(ROWS)==len(SLOTS)
TABLE=dict(zip(SLOTS,ROWS))
def spec(slot): return TABLE.get(ALIASES.get(slot,slot),ROWS[0])
def ease(t): t=max(0,min(1,t));return t*t*(3-2*t)
def intro_pose(u):
 from sprites import full,lerp_pose
 a=dict(BASE,arm_f=(15,30),arm_b=(-15,20),lean=-4); b=dict(BASE,arm_f=(45,160),arm_b=(45,155),head=(0,-1));return lerp_pose(full(a),full(b),ease(u*2)) if u<.5 else lerp_pose(full(b),full(BASE),ease(u*2-1))
def pose_at(slot,u,m=None):
 from sprites import full,lerp_pose
 _,k,n=spec(slot);a=dict(BASE);b=dict(a,lean=-12,arm_f=(-23,45),arm_b=(35,150));c=dict(a,lean=18,arm_f=(91,90),arm_b=(-28,65),leg_f=(35,-8),leg_b=(-35,-14))
 if k=='cross':c.update(arm_b=(96,91),arm_f=(28,145))
 if k in ('kick','spin','sweep','drop','slide'):
  b.update(leg_f=(70,-35),arm_f=(45,135));c.update(lean=-14,leg_f=(100,92),arm_f=(25,140),arm_b=(-40,85))
  if k=='spin':c.update(lean=-22,leg_f=(22,-15),leg_b=(109,91))
  if k in ('sweep','slide'):c.update(lean=55 if k=='slide' else 26,hip=(0,8),leg_f=(90,90),leg_b=(54,-68),arm_f=(45,125))
  if k=='drop':c.update(lean=35,leg_f=(25,-4),leg_b=(-30,-5),arm_f=(80,40),arm_b=(30,30))
 if k in ('dash','dash_touch','rush'):b.update(lean=36,arm_f=(-35,50),arm_b=(-45,30),leg_f=(55,-40),leg_b=(-50,-22));c.update(lean=30)
 if k=='rise':c.update(lean=-15,arm_f=(145,167),leg_f=(75,-35),leg_b=(-24,-9))
 if k in ('touch','dash_touch'):c.update(arm_f=(98,90),arm_b=(20,145),lean=12,open_hand=1)
 if k in ('rocks','rain'):b.update(arm_f=(54,144),arm_b=(60,149));c.update(lean=-4,arm_f=(130,145),arm_b=(80,120),open_hand=1)
 if k in ('lift','final','quake'):b.update(hip=(0,8),lean=26,arm_f=(42,125),arm_b=(32,140));c.update(lean=-14 if k!='quake' else 30,arm_f=(145,169) if k!='quake' else (85,45),arm_b=(111,151) if k!='quake' else (55,50),open_hand=1)
 if k=='throw':c.update(lean=34,hip=(0,5),arm_f=(86,93),arm_b=(75,93),leg_f=(48,-15))
 if u<.17:p=lerp_pose(full(a),full(b),ease(u/.17))
 elif u<.34:p=lerp_pose(full(b),full(c),ease((u-.17)/.17))
 elif u<.8:
  p=full(c);w=math.sin(u*math.tau*max(1,n));p['lean']+=w*2
  if k=='rush':p.update(arm_f=(91,90) if w>0 else (25,145),arm_b=(20,130) if w>0 else (91,90))
  if k in ('lift','final') and u>.63:p.update(arm_f=(55,150),arm_b=(55,150),lean=0)
 else:p=lerp_pose(full(c),full(a),ease((u-.8)/.2))
 if slot.startswith('cr') and k not in ('sweep','slide'):p.update(hip=(0,8),leg_f=(67,-35),leg_b=(38,-59))
 if slot.startswith('air'):p.update(ground=False,leg_f=p['leg_f'] if k in ('kick','drop','spin') else (56,-37),leg_b=(-32,-43))
 return full(p)
def run_poses():
 from sprites import full
 return [full(dict(BASE,lean=30,arm_f=(20+48*math.sin(i*math.tau/12),115),arm_b=(20-48*math.sin(i*math.tau/12),105),leg_f=(58*math.sin(i*math.tau/12),-25+30*math.cos(i*math.tau/12)),leg_b=(-58*math.sin(i*math.tau/12),-25-30*math.cos(i*math.tau/12)),hip=(0,1.4*math.sin(i*math.tau/6)))) for i in range(12)]
def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith(('cr','air_d')) or k in ('sweep','slide');sup='ult' in slot;combo=slot.startswith('combo');level='overhead' if air else 'low' if low else 'mid';gap=6 if n>1 else 0;moving=k in ('dash','rush','dash_touch','slide');start=7 if not sup else 30;reach=115 if moving else 78
  launch=(130,300) if k=='rise' else (190,-260) if k=='drop' else (140,200) if k=='sweep' else None
  if k in ('touch','dash_touch'):launch=(45,390)
  if k in ('lift','final','quake'):launch=(35,600) if k=='lift' else (20,720) if k=='final' else (120,470);reach=170 if k!='final' else 250
  m=AttackData(name,start,(n-1)*gap+4,16 if not sup else 75,damage=(50 if n==1 else 33) if not sup else (335 if k=='final' else 240),hitbox=(-12,49 if low else 82,reach,49 if low else 86),level=level,hitstun=24,blockstun=14,knockback=0 if n>1 or combo else 100,block_knockback=10 if n>1 else 25,hitstop=0 if n>1 else 5,rehit=gap,move_vx=760 if moving else 0,move_window=(0,start+3) if moving else None,hover_air=air,launch=launch,knockdown=k in ('drop','quake','final','lift','sweep'),scaling_floor=.6,spark='ultimate' if sup else 'heavy',shake=.5 if sup else .08,flash=sup,cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k=='throw':m=AttackData(name,5,2,38,damage=125,is_throw=True,throw_range=49,throw_release=20,launch=(90,420),spark='heavy')
  if k in ('rocks','rain'):
   w,h,off,height=(170,110,88,52) if k=='rocks' else (230,165,130,79);gap=9;life=(n-1)*gap+3
   pd=ProjectileData(f'uraraka:{k}:{slot}',45,0,(w,h),(off,height),lifetime=life,power=3,colors=((255,244,222),(247,112,174)),level=level,hitstun=25,blockstun=15,knockback=0,block_knockback=0,hitstop=0,rehit=gap,scaling_floor=.65,spark='heavy')
   m=AttackData(name,16,1,life+15,projectile=pd,projectile_frame=16,hover_air=air,spark='heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.17,.34,.48,.64,.8,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,.6*math.sin(i*math.tau/8)),head=(0,.3*math.sin(i*math.tau/8))) for i in range(8)];poses['intro']=[intro_pose(i/12) for i in range(13)];poses['win']=[dict(BASE,arm_f=(45,164),arm_b=(30,145),smile=True)]
 rig=dict(uraraka_sprite=True,skin=(248,211,181),hair=(124,58,34),eye=(118,63,46),torso=(16,42,51),under=(40,75,85),belt=(231,160,181),arm_up=(20,50,60),arm_lo=(247,227,233),glove=(239,181,201),leg_up=(16,42,51),leg_lo=(237,204,214),boot=(245,222,231),aura=(251,135,188),scale=.98,canvas_w=280)
 return CharacterData(id='uraraka',name='Ochaco Uraraka',anime='My Hero Academia',title='Zero Gravity',accent=rig['aura'],rig=rig,moves=moves,poses=poses,walk_speed=213,back_speed=170,dash_speed=720,jump_velocity=540,stand_h=83,crouch_h=48,air_h=62,pushbox_w=32)

"""Gilgamesh: original arcade interpretation of the supplied video."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS,ALIASES
BASE=dict(lean=0,hip=(0,0),head=(0,0),arm_f=(75,140),arm_b=(-20,50),leg_f=(22,-8),leg_b=(-25,-8),ground=True,gilgamesh_blade=-155)
ROWS=[('Disparo do tesouro', 'slash', 1), ('Chute real', 'kick', 1), ('Rajada dourada', 'rush', 4), ('Gate of Babylon', 'wave', 1), ('Enkidu', 'vortex', 4), ('Ea: ruptura', 'divine', 10), ('Investida dourada', 'dash', 1), ('Giro real', 'spin', 1), ('Portal ascendente', 'rise', 3), ('Gate of Babylon: avanço', 'charge', 4), ('Portais cruzados', 'cross', 4), ('Tesouro do Rei', 'storm', 18), ('Disparo baixo', 'low', 1), ('Rasteira real', 'sweep', 1), ('Portal ascendente', 'rise', 2), ('Gate of Babylon', 'wave', 1), ('Enkidu', 'vortex', 5), ('Tesouro do Rei', 'storm', 12), ('Disparo do tesouro aéreo', 'slash', 1), ('Chute real aéreo', 'kick', 1), ('Portal ascendente aéreo', 'rise', 3), ('Portal descendente aéreo', 'drop', 3), ('Gate of Babylon aéreo', 'wave', 1), ('Enkidu aéreo', 'vortex', 5), ('Ea: ruptura aéreo', 'divine', 10), ('Disparo do tesouro aéreo', 'slash', 1), ('Chute real aéreo', 'kick', 1), ('Gate of Babylon aéreo', 'wave', 1), ('Portais cruzados aéreo', 'cross', 4), ('Tesouro do Rei aéreo', 'storm', 18), ('Projeção real', 'throw', 1), ('Enuma Elish', 'finale', 18), ('Gate of Babylon: abertura máxima', 'cyclone', 24), ('Enuma Elish', 'finale', 10), ('Enuma Elish aéreo', 'finale', 18), ('Gate of Babylon máximo aéreo', 'cyclone', 24), ('Enuma Elish aéreo', 'finale', 10), ('Disparo do tesouro', 'slash', 1), ('Disparo reverso', 'crosscut', 1), ('Portal ascendente', 'rise', 1), ('Investida dourada', 'dash', 1), ('Chute real', 'kick', 1), ('Giro real', 'spin', 1), ('Portal descendente', 'drop', 1)]
assert len(ROWS)==len(SLOTS)
TABLE=dict(zip(SLOTS,ROWS))
PROJ={'wave':(110,76,76,64),'vortex':(148,124,70,65),'divine':(355,150,170,70),'charge':(145,100,76,60),'cross':(150,115,76,63),'storm':(330,225,100,100),'cyclone':(230,240,85,105),'finale':(480,250,185,105)}
def spec(slot):return TABLE.get(ALIASES.get(slot,slot),ROWS[0])
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def pose_at(slot,u,m):
 from sprites import full,lerp_pose
 _,k,n=spec(slot);a=dict(BASE);b=dict(a,lean=-13,arm_f=(135,160),arm_b=(-36,30),gilgamesh_blade=-140);c=dict(a,lean=17,arm_f=(85,95),arm_b=(-28,38),leg_f=(37,-12),leg_b=(-38,-12),gilgamesh_blade=-14)
 if k in ('kick','spin','sweep'):
  b.update(leg_f=(65,-40),gilgamesh_blade=-100);c.update(lean=-16,leg_f=(95,92),arm_f=(65,150),gilgamesh_blade=-115)
  if k=='spin':c.update(leg_b=(95,90),leg_f=(10,-10))
  if k=='sweep':c.update(hip=(0,12),leg_f=(95,80),leg_b=(32,-60))
 if k in ('rise','drop','low','crosscut'):
  c.update(arm_f=(140,155) if k=='rise' else (70,65),gilgamesh_blade=-105 if k=='rise' else 32 if k=='drop' else 4,lean=8 if k=='rise' else 24)
 if k in ('dash','charge'):b.update(lean=28,leg_f=(40,-25));c.update(lean=26,gilgamesh_blade=4)
 if k in ('storm','divine','finale'):b.update(arm_f=(145,160),gilgamesh_blade=-135,lean=-8);c.update(arm_f=(89,95),gilgamesh_blade=-10,lean=15)
 if u<.18:p=lerp_pose(full(a),full(b),ease(u/.18))
 elif u<1/3:p=lerp_pose(full(b),full(c),ease((u-.18)/(1/3-.18)))
 elif u<.84:
  p=full(c);w=math.sin((u-1/3)*math.tau*max(1,min(n,12)))
  if k in ('rush','vortex','cyclone','cross'):p.update(arm_f=(100+w*47,110+w*45),gilgamesh_blade=-50+w*110,lean=8+w*12)
  elif k in ('storm','finale'):p.update(gilgamesh_blade=-15+w*9,lean=12+w*2)
 else:p=lerp_pose(full(c),full(a),ease((u-.84)/.16))
 if slot.startswith('cr'):p.update(hip=(0,11),leg_b=(35,-58))
 if slot.startswith('air'):p.update(ground=False,leg_b=(-35,-28))
 p['gilgamesh_phase']=u*math.tau*3;return full(p)
def intro_pose(u):
 from sprites import full,lerp_pose
 p=lerp_pose(full(dict(BASE,arm_f=(115,155),gilgamesh_blade=-145)),full(BASE),ease(u));p['gilgamesh_phase']=u*math.tau;return p
def run_poses():
 from sprites import full
 return [full(dict(BASE,lean=18,arm_f=(70,130),gilgamesh_blade=-85,leg_f=(42*math.sin(i*math.tau/12),-8+24*math.cos(i*math.tau/12)),leg_b=(-42*math.sin(i*math.tau/12),-8-24*math.cos(i*math.tau/12)),gilgamesh_phase=i*math.tau/12)) for i in range(12)]
def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith('cr') or k=='sweep';sup='ult' in slot;combo=slot.startswith('combo');gap=5 if n>1 else 0;start=6 if not sup else 18;moving=k in ('dash','rush','thrust');level='overhead' if air else 'low' if low else 'mid'
  m=AttackData(name,start,(n-1)*gap+4,13,damage=63 if n==1 else 35,hitbox=(-5,47 if low else 76,98 if moving else 76,45 if low else 68),level=level,hitstun=24,blockstun=13,knockback=0 if n>1 or combo else 135,block_knockback=5 if n>1 else 28,hitstop=0 if n>1 else 4,rehit=gap,move_vx=760 if moving else 0,move_window=(0,start+2) if moving else None,hover_air=air,scaling_floor=.6,spark='heavy',cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k=='throw':m=AttackData(name,5,2,35,damage=125,is_throw=True,throw_range=46,throw_release=16,launch=(230,210),spark='heavy')
  if k in PROJ:
   w,h,offset,height=PROJ[k];gap=4 if n>=20 else 6;life=48 if k=='wave' else (n-1)*gap+3;start=32 if sup else 14
   pd=ProjectileData(f'gilgamesh:{k}:{slot}',65 if sup else 54,520 if k=='wave' else 0,(w,h),(offset,height),lifetime=life,power=8 if sup else 4,colors=((255,247,190),(255,175,25)),level=level,hitstun=gap+22,blockstun=14,knockback=0,block_knockback=0,hitstop=0,rehit=0 if k=='wave' else gap,scaling_floor=.58,spark='ultimate' if sup else 'heavy',shake=.16 if sup else .06)
   m=AttackData(name,start,1,life+15,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy',move_vx=780 if k=='charge' and not air else 0,move_window=(0,start-1) if k=='charge' and not air else None)
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.16,1/3,.48,.64,.83,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,.45*math.sin(i*math.tau/8)),gilgamesh_phase=i*math.tau/8,gilgamesh_blade=-155) for i in range(8)];poses['intro']=[intro_pose(i/12) for i in range(13)];poses['win']=[intro_pose(1)]
 rig=dict(gilgamesh_sprite=True,skin=(224,169,113),hair=(27,20,25),eye=(40,25,24),torso=(194,91,114),under=(224,169,113),belt=(205,151,43),arm_up=(190,79,111),arm_lo=(190,79,111),glove=(224,169,113),leg_up=(226,158,43),leg_lo=(226,158,43),boot=(79,43,31),armor=(245,213,99),aura=(255,192,55),scale=1.22,canvas_w=280)
 return CharacterData(id='gilgamesh',name='Gilgamesh',anime='Fate',title='Rei dos Heróis',accent=rig['aura'],rig=rig,moves=moves,poses=poses,walk_speed=238,back_speed=182,dash_speed=890,dash_frames=13,backdash_speed=520,backdash_frames=12,backdash_invuln=7,jump_velocity=520,jump_forward=270,jump_back=220,stand_h=102,crouch_h=58,air_h=73,pushbox_w=40)

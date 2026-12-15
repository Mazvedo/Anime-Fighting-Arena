"""Mirio — original arcade choreography inspired by the supplied showcase."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS,ALIASES
BASE=dict(lean=1,hip=(0,0),head=(0,0),arm_f=(-17,-4),arm_b=(9,2),leg_f=(17,9),leg_b=(-21,-10),ground=True)
ROWS=[('Toque rápido', 'jab', 1), ('Chute de Lemillion', 'kick', 1), ('Combo veloz', 'rush', 4), ('Permeação: reaparecer', 'phase', 3), ('Phantom Menace', 'phase', 5), ('Phantom Rush', 'phantom', 8), ('Soco em avanço', 'dash', 1), ('Chute em avanço', 'kick', 1), ('Ascensão surpresa', 'rise', 3), ('Mergulho no chão', 'phase', 5), ('Impacto de retorno', 'burst', 4), ('Phantom Menace Rush', 'phantom', 8), ('Soco baixo', 'jab', 1), ('Rasteira', 'sweep', 1), ('Ascensão rápida', 'rise', 3), ('Permeação baixa', 'phase', 3), ('Impacto rasteiro', 'burst', 4), ('Erupção de Lemillion', 'burst', 4), ('Soco aéreo', 'jab', 1), ('Chute aéreo', 'kick', 1), ('Impacto descendente', 'drop', 3), ('Mergulho aéreo', 'drop', 4), ('Investida aérea', 'phase', 5), ('Esquiva de permeação', 'phase', 3), ('Phantom aéreo', 'phantom', 8), ('Soco descendente', 'cross', 1), ('Chute descendente', 'kick', 1), ('Investida diagonal', 'phase', 5), ('Impacto no solo', 'burst', 4), ('Phantom descendente', 'phantom', 8), ('Projeção', 'throw', 1), ('Phantom Menace — sequência', 'phase', 5), ('Permeação total', 'phase', 3), ('Lemillion — sequência final', 'finale', 12), ('Phantom aéreo — sequência', 'phase', 5), ('Permeação aérea', 'phase', 3), ('Lemillion final aéreo', 'finale', 12), ('Soco rápido', 'jab', 1), ('Cruzado', 'cross', 1), ('Ascensão', 'rise', 1), ('Soco final', 'dash', 1), ('Rasteira', 'sweep', 1), ('Chute giratório', 'kick', 1), ('Impacto final', 'drop', 1)]
assert len(ROWS)==len(SLOTS)
TABLE=dict(zip(SLOTS,ROWS))
PROJ={'phase':(150,108),'burst':(190,130),'phantom':(220,150),'finale':(270,190)}
def spec(slot):return TABLE.get(ALIASES.get(slot,slot),ROWS[0])
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def intro_pose(u):
 from sprites import full,lerp_pose
 a=dict(BASE,head=(0,3),arm_f=(10,10));b=dict(BASE,lean=-5,arm_f=(55,148),arm_b=(48,138));p=lerp_pose(full(a),full(b),ease(u/.48)) if u<.48 else lerp_pose(full(b),full(BASE),ease((u-.65)/.35));return p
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
 if k in ('phase','phantom'):b.update(lean=34,arm_f=(-35,40),arm_b=(38,146),leg_f=(54,-28));c.update(lean=27,arm_f=(98,90),arm_b=(32,148),leg_f=(42,-8))
 if k=='burst':b.update(arm_f=(140,170),arm_b=(130,155));c.update(lean=35,hip=(0,8),arm_f=(45,24),arm_b=(56,38),leg_f=(45,-30))
 if k=='finale':b.update(lean=-12,arm_f=(-45,-25),arm_b=(52,151));c.update(lean=30,arm_f=(96,90),arm_b=(33,144))
 if u<.16:p=lerp_pose(full(a),full(b),ease(u/.16))
 elif u<1/3:p=lerp_pose(full(b),full(c),ease((u-.16)/(1/3-.16)))
 elif u<.86:
  p=full(c);w=math.sin(u*math.tau*min(n,10));p['lean']+=w*2
  if k in ('rush','phantom','finale','phase'):p.update(arm_f=(96,90) if w>0 else (34,145),arm_b=(-22,34) if w>0 else (96,90))
 else:p=lerp_pose(full(c),full(a),ease((u-.86)/.14))
 if slot.startswith('cr'):p.update(hip=(0,9),leg_f=(65,-33),leg_b=(35,-58))
 if slot.startswith('air'):p.update(ground=False,leg_f=p['leg_f'] if k in ('kick','drop') else (42,-30),leg_b=(-27,-38))
 p['mirio_phase']=u*math.tau*3
 if k in ('phase','phantom','finale') and not slot.startswith('air'):
  # Disappear below the ground before the strike, then spring upward.
  p['sink']=max(0,1-abs(u-.19)/.14) if u<.33 else 0
 return full(p)

def run_poses():
 from sprites import full
 return [full(dict(BASE,lean=32,arm_f=(-33+22*math.sin(i*math.tau/12),22),arm_b=(-33-22*math.sin(i*math.tau/12),28),leg_f=(48*math.sin(i*math.tau/12),-12+24*math.cos(i*math.tau/12)),leg_b=(-48*math.sin(i*math.tau/12),-12-24*math.cos(i*math.tau/12)),hip=(0,1.4*math.sin(i*math.tau/6)),mirio_phase=i*math.tau/12)) for i in range(12)]
def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith(('cr','air_d')) or k=='sweep';sup='ult' in slot;combo=slot.startswith('combo');level='overhead' if air else 'low' if low else 'mid';gap=5 if n>1 else 0;start=7 if not sup else 19;moving=k in ('dash','rush');reach=112 if moving else 86
  m=AttackData(name,start,(n-1)*gap+4,13,damage=44 if n==1 else 31,hitbox=(-8,52 if low else 82,reach,52 if low else 78),level=level,hitstun=24,blockstun=14,knockback=0 if n>1 or combo else 135,block_knockback=5 if n>1 else 30,hitstop=0 if n>1 else 4,rehit=gap,move_vx=780 if moving else 0,move_window=(0,start+2) if moving else None,hover_air=air,scaling_floor=.6,spark='heavy',cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k=='throw':m=AttackData(name,5,2,35,damage=115,is_throw=True,throw_range=45,throw_release=16,launch=(230,210),spark='heavy')
  if k in PROJ:
   w,h=PROJ[k];gap=4 if n>=19 else 6;life=(n-1)*gap+2;start=44 if k=='finale' else 28 if sup else 22;offset=w*.38
   pd=ProjectileData(f'mirio:{k}:{slot}',84 if k=='finale' else 64 if sup else 49,0,(w,h),(offset,42),lifetime=life,power=8 if sup else 4,colors=((255,250,225),(145,217,250)),level=level,hitstun=gap+22,blockstun=15,knockback=0,block_knockback=0,hitstop=0,rehit=gap,scaling_floor=.6,spark='heavy',shake=.18 if sup else .08)
   m=AttackData(name,start,1,life+20,projectile=pd,projectile_frame=start,hover_air=air,move_vx=1050 if k in ('phase','phantom','finale') else 0,move_window=(max(0,start-16),start) if k in ('phase','phantom','finale') else None,invuln=(3,start-1) if k in ('phase','phantom','finale') else None,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.16,1/3,.48,.64,.86,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,.5*math.sin(i*math.tau/8)),mirio_phase=i*math.tau/8) for i in range(8)];poses['intro']=[intro_pose(i/12) for i in range(13)];poses['win']=[intro_pose(.55)]
 rig=dict(mirio_sprite=True,skin=(239,195,157),hair=(228,190,78),eye=(53,120,193),torso=(236,238,239),under=(160,180,209),belt=(20,156,120),arm_up=(236,238,239),arm_lo=(236,238,239),glove=(151,42,41),leg_up=(27,65,137),leg_lo=(25,58,125),boot=(237,240,243),armor=None,aura=(255,230,160),scale=1.10,canvas_w=300)
 return CharacterData(id='mirio',name='Mirio Togata',anime='My Hero Academia',title='Lemillion · Permeação',accent=rig['aura'],rig=rig,moves=moves,poses=poses,walk_speed=222,back_speed=180,dash_speed=820,jump_velocity=555,stand_h=85,crouch_h=49,air_h=62,pushbox_w=34)

"""Sukuna de Shinjuku — kit arcade independente."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS, ALIASES
BASE=dict(lean=2,hip=(0,0),head=(0,0),arm_f=(32,132),arm_b=(-24,95),leg_f=(24,-7),leg_b=(-29,-8),ground=True,open_hand=0)
ROWS=[('Palma veloz', 'jab', 1), ('Chute lateral', 'kick', 1), ('Sequência amaldiçoada', 'rush', 4), ('Desmantelar', 'slash', 3), ('Clivar', 'cross_slash', 5), ('Fuga: pilar de fogo', 'flame', 17), ('Avanço', 'dash', 1), ('Chute giratório', 'spin', 1), ('Golpe ascendente', 'rise', 1), ('Corte em avanço', 'dash_decay', 4), ('Ruptura carmesim', 'ground', 5), ('Fuga em avanço', 'flame', 17), ('Palma baixa', 'jab', 1), ('Rasteira', 'sweep', 1), ('Golpe ascendente baixo', 'rise', 1), ('Desmantelar rasteiro', 'ground', 3), ('Clivar rasteiro', 'cross_slash', 5), ('Erupção de fogo', 'flame', 17), ('Palma aérea', 'jab', 1), ('Chute aéreo', 'kick', 1), ('Ascensão', 'rise', 1), ('Queda', 'drop', 1), ('Desmantelar aéreo', 'slash', 3), ('Clivar aéreo', 'cross_slash', 5), ('Fuga aérea', 'flame', 17), ('Palma descendente', 'jab', 1), ('Chute descendente', 'kick', 1), ('Corte diagonal', 'slash', 3), ('Ruptura diagonal', 'ground', 5), ('Pilar aéreo', 'flame', 17), ('Projeção', 'throw', 1), ('Tempestade de cortes', 'storm', 59), ('Expansão: Santuário Malevolente', 'shrine', 42), ('Fuga: abertura máxima', 'flame', 17), ('Tempestade aérea', 'storm', 59), ('Santuário aéreo', 'shrine', 42), ('Fuga máxima aérea', 'flame', 17), ('Palma', 'jab', 1), ('Cruzado', 'cross', 1), ('Chute em avanço', 'kick', 1), ('Palma final', 'decay_end', 1), ('Chute baixo', 'sweep', 1), ('Giro', 'spin', 1), ('Golpe ascendente final', 'rise', 1)]
assert len(ROWS)==len(SLOTS)
TABLE=dict(zip(SLOTS,ROWS))
# Reuse Megumi's independent summoning data and animation poses, not his costume.
SHADOW_SLOTS={
 'f_sp':'f_sp', 'f_sk':'f_sk', 'f_ult':'f_ult',
 'cr_sp':'sp', 'cr_sk':'cr_sk', 'cr_ult':'cr_ult',
 'air_sp':'air_sp', 'air_sk':'air_sk', 'air_ult':'air_ult',
 'air_d_sp':'sp', 'air_d_sk':'air_sk',
 'hv_ult':'sp_ult', 'air_hv_ult':'sp_ult',
}
def is_shadow_slot(slot):return ALIASES.get(slot,slot) in SHADOW_SLOTS

PROJ={'slash':(210,90,85,48,0),'cross_slash':(155,110,65,48,0),'ground':(230,100,90,38,0),'flame':(350,220,135,100,0),'storm':(560,240,225,100,0),'shrine':(650,260,240,110,0)}
def spec(slot):return TABLE.get(ALIASES.get(slot,slot),ROWS[0])
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def intro_pose(u):
 from sprites import full,lerp_pose
 a=dict(BASE,lean=12,head=(-1,3),arm_f=(5,25),arm_b=(-8,10));b=dict(BASE,lean=-8,head=(0,-2),arm_f=(65,125),arm_b=(-30,35));p=lerp_pose(full(a),full(b),ease(u*2)) if u<.5 else lerp_pose(full(b),full(BASE),ease(u*2-1));p['sukuna_shinjuku_phase']=u*math.tau;return p

def pose_at(slot,u,m=None):
 from sprites import full,lerp_pose
 _,k,n=spec(slot);a=dict(BASE);b=dict(a,lean=-12,arm_f=(-36,35),arm_b=(22,125));c=dict(a,lean=24,arm_f=(94,90),arm_b=(-45,48),leg_f=(40,-12),leg_b=(-39,-10))
 if k=='cross':c.update(arm_f=(28,130),arm_b=(95,90))
 if k in ('kick','spin','sweep','drop'):
  b.update(leg_f=(65,-40),arm_f=(40,120));c.update(lean=-14,leg_f=(104,92),arm_f=(30,130))
  if k=='spin':c.update(leg_f=(22,-15),leg_b=(106,90))
  if k=='sweep':c.update(lean=38,hip=(0,9),leg_f=(94,90),leg_b=(52,-63))
  if k=='drop':c.update(lean=32,arm_f=(80,35),leg_f=(36,-8))
 if k in ('dash','dash_decay','rush','cinema'):b.update(lean=42,arm_f=(-48,32),arm_b=(-40,18),leg_f=(53,-32),leg_b=(-42,-20));c.update(lean=29)
 if k=='rise':c.update(lean=-14,arm_f=(145,166),leg_f=(67,-30))
 if k in ('ground','rock','quake','cataclysm'):
  b.update(lean=-12,arm_f=(126,155),arm_b=(38,100));c.update(lean=42,hip=(0,9),arm_f=(52,18),arm_b=(-35,28),leg_f=(52,-35),leg_b=(-40,-22))
 if k in ('slash','cross_slash','storm','shrine','flame'):b.update(lean=-13,arm_f=(40,135),arm_b=(55,150));c.update(lean=12,arm_f=(96,90),arm_b=(84,92),leg_f=(34,-9),leg_b=(-36,-12))
 if k in ('storm','shrine'):b.update(lean=0,arm_f=(58,155),arm_b=(50,150));c.update(lean=0,arm_f=(55,145),arm_b=(48,142),leg_f=(24,-8),leg_b=(-24,-8))
 if k=='flame':c.update(lean=10,arm_f=(95,90),arm_b=(88,90))
 if k=='ground':c.update(lean=36,hip=(0,8),arm_f=(60,20))
 if u<.18:p=lerp_pose(full(a),full(b),ease(u/.18))
 elif u<.34:p=lerp_pose(full(b),full(c),ease((u-.18)/.16))
 elif u<.82:
  p=full(c);w=math.sin(u*math.tau*min(n,12));p['lean']+=w*3
  if k in ('rush','cinema'):p.update(arm_f=(98,90) if w>0 else (30,145),arm_b=(32,125) if w>0 else (96,90))
  if k in ('decay','dash_decay'):p.update(arm_f=(94+w*5,90+w*8))
 else:p=lerp_pose(full(c),full(a),ease((u-.82)/.18))
 if slot.startswith('cr') and k not in ('ground','rock','quake','cataclysm','sweep'):p.update(hip=(0,8),leg_f=(66,-34),leg_b=(38,-59))
 if slot.startswith('air'):p.update(ground=False,leg_f=p['leg_f'] if k in ('kick','spin','drop') else (53,-35),leg_b=(-29,-44))
 p['sukuna_shinjuku_phase']=u*math.tau*3;p['open_hand']=0 if k in ('jab','cross','rush') else 1;return full(p)

def run_poses():
 from sprites import full
 return [full(dict(BASE,lean=34,arm_f=(-36+35*math.sin(i*math.tau/12),32),arm_b=(-36-35*math.sin(i*math.tau/12),30),leg_f=(58*math.sin(i*math.tau/12),-25+28*math.cos(i*math.tau/12)),leg_b=(-58*math.sin(i*math.tau/12),-25-28*math.cos(i*math.tau/12)),hip=(0,1.5*math.sin(i*math.tau/6)),sukuna_shinjuku_phase=i*math.tau/12)) for i in range(12)]

def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');sup='ult' in slot;combo=slot.startswith('combo');low=slot.startswith(('cr','air_d')) or k in ('sweep','ground');level='overhead' if air else 'low' if low else 'mid';gap=4 if n>=10 else 6 if n>1 else 0;start=7 if not sup else 25;moving=k in ('dash','dash_decay','rush','cinema');reach=110 if moving else 87
  launch=(125,310) if k=='rise' else (180,-240) if k=='drop' else (140,180) if k=='sweep' else None
  m=AttackData(name,start,(n-1)*gap+4,20 if not sup else 40,damage=52 if n==1 else 40 if sup else 30,hitbox=(-12,52 if low else 82,reach,52 if low else 88),level=level,hitstun=gap+25,blockstun=15,knockback=0 if n>1 or combo else 120,block_knockback=0 if n>1 else 25,hitstop=0 if n>1 else 4,rehit=gap,move_vx=710 if moving and not air else 0,move_window=(0,start+2) if moving and not air else None,hover_air=air,launch=launch,knockdown=k in ('drop','sweep'),scaling_floor=.55,spark='ultimate' if sup else 'heavy',shake=.3 if sup else .08,cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k=='throw':m=AttackData(name,5,2,35,damage=125,is_throw=True,throw_range=48,throw_release=18,launch=(180,260),spark='heavy')
  if k in PROJ:
   w,h,off,height,speed=PROJ[k];gap=4 if n>=40 else 5 if n>=10 else 8;life=(n-1)*gap+3 if not speed else 75;start=32 if sup else 17
   pd=ProjectileData(f'sukuna_shinjuku:{k}:{slot}',(15 if n>=40 else 31 if n>=10 else 53),speed,(w,h),(off,height),lifetime=life,power=7 if sup else 3,colors=((255,240,244),(205,25,55)),level=level,hitstun=gap+22,blockstun=15,knockback=0,block_knockback=0,hitstop=0,rehit=gap,scaling_floor=.6,spark='ultimate' if sup else 'heavy',shake=.22 if sup else .1)
   m=AttackData(name,start,1,life+17 if not speed else 26,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.18,.34,.43,.52,.62,.73,.82,1)]
  if k in ('cinema','decay','rush','dash_decay'):poses[slot]=[pose_at(slot,i/23,m) for i in range(24)]
 # Preserve the original ground I/O/L and the two cinematic supers.
 from characters.megumi import build as megumi_build
 from sprites import full
 shadow_kit=megumi_build()
 for dst,src in SHADOW_SLOTS.items():
  donor=shadow_kit.moves[src]
  mv=replace(donor,projectile=replace(donor.projectile) if donor.projectile else None,hover_air=dst.startswith('air_'))
  # The dog can launch from a crouch or from the air; its height follows the caster.
  if dst=='cr_sp':mv.projectile=replace(mv.projectile,spawn=(42,24),level='low')
  moves[dst]=mv
  poses[dst]=[full(dict(BASE,**{k:v for k,v in p.items() if k not in ('ground',)},ground=not dst.startswith('air_'))) for p in shadow_kit.poses[src]]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,.5*math.sin(i*math.tau/8)),sukuna_shinjuku_phase=i*math.tau/8) for i in range(8)];poses['intro']=[intro_pose(i/12) for i in range(13)];poses['win']=[dict(BASE,lean=-5,arm_f=(55,130),sukuna_shinjuku_phase=1)]
 rig=dict(sukuna_shinjuku_sprite=True,skin=(235,187,153),hair=(24,23,33),eye=(185,37,47),torso=(233,235,234),under=(32,34,40),belt=(22,22,28),arm_up=(235,187,153),arm_lo=(235,187,153),glove=(235,187,153),leg_up=(233,235,234),leg_lo=(233,235,234),boot=(230,235,233),aura=(222,34,60),scale=1.05,canvas_w=300)
 return CharacterData(id='sukuna_shinjuku',name='Sukuna (Shinjuku)',anime='Jujutsu Kaisen',title='Santuário Malevolente',accent=rig['aura'],rig=rig,moves=moves,poses=poses,walk_speed=165,back_speed=132,dash_speed=680,jump_velocity=525,stand_h=101,crouch_h=51,air_h=66,pushbox_w=41)

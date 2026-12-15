"""Yoruichi: Hakuda, Shunpo e Shunko dourado."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
from characters.ninja_rework import SLOTS,ALIASES
ROWS=[('Soco instantâneo', 'punch', 1), ('Chute lateral', 'kick', 1), ('Hakuda veloz', 'rush', 4), ('Shunkō: esfera elétrica', 'orb', 4), ('Shunpo: passagem', 'dash', 3), ('Shunkō: tempestade', 'storm', 12), ('Palma em avanço', 'punch', 1), ('Chute giratório', 'spin', 1), ('Ascensão relâmpago', 'rise', 4), ('Shunkō: rajada elétrica', 'orb', 6), ('Corrida de trovão', 'rush', 8), ('Raijin: descarga vertical', 'pillar', 16), ('Palma baixa', 'punch', 1), ('Rasteira', 'sweep', 1), ('Chute ascendente', 'rise', 3), ('Esfera rasteira', 'orb', 4), ('Anel elétrico', 'ring', 6), ('Trovão do solo', 'pillar', 12), ('Soco aéreo', 'punch', 1), ('Chute aéreo', 'kick', 1), ('Chute ascendente aéreo', 'rise', 3), ('Mergulho elétrico', 'drop', 3), ('Esfera aérea', 'orb', 5), ('Shunpo aéreo', 'dash', 5), ('Raijin aéreo', 'pillar', 12), ('Palma descendente', 'drop', 1), ('Chute descendente', 'kick', 1), ('Esfera diagonal', 'orb', 6), ('Giro elétrico', 'ring', 8), ('Tempestade aérea', 'storm', 12), ('Passagem Hakuda', 'dash', 2), ('Shunkō: sequência do trovão', 'cinema', 31), ('Raijū Senkei: tempestade felina', 'cat', 49), ('Raijū Senkei: pilares dourados', 'catpillar', 28), ('Sequência aérea do trovão', 'cinema', 31), ('Tempestade felina aérea', 'cat', 49), ('Pilares dourados aéreos', 'catpillar', 28), ('Palma direta', 'punch', 1), ('Soco cruzado', 'cross', 1), ('Chute lateral', 'kick', 1), ('Palma relâmpago', 'punch', 1), ('Chute giratório', 'spin', 1), ('Chute ascendente', 'rise', 1), ('Impacto descendente', 'drop', 1)]
TABLE=dict(zip(SLOTS,ROWS))
PROJ={'orb':(6,(100,95),530),'storm':(6,(190,170),0),'pillar':(6,(170,250),0),'ring':(6,(160,135),0),'cinema':(5,(235,200),0),'cat':(4,(245,205),0),'catpillar':(5,(215,260),0)}
BASE=dict(lean=12,hip=(0,5),head=(0,1),arm_f=(38,137),arm_b=(-15,128),leg_f=(35,-16),leg_b=(-38,-12),ground=True,hair_wind=0.)
# Lower, wider athletic guard for the lightning form.
SHUNKO_GUARD=dict(BASE,lean=22,hip=(0,8),arm_f=(70,102),arm_b=(-62,55),leg_f=(48,-25),leg_b=(-48,-18),yoruichi_form=True,hair_wind=5.)
def spec(slot):return TABLE.get(ALIASES.get(slot,slot),ROWS[0])
def count(name):return spec(name.split(':',2)[2])[2]
def pose_at(slot,u,m):
 from sprites import full,lerp_pose
 _,k,n=spec(slot);u=max(0,min(1,u));a=dict(BASE);b=dict(a,lean=-8,arm_f=(-35,125),arm_b=(15,145),hip=(0,4));c=dict(a,lean=25,hip=(3,2),arm_f=(93,90),arm_b=(-28,115),leg_f=(39,-6),leg_b=(-35,-17))
 if k=='cross':c.update(arm_f=(25,140),arm_b=(94,91))
 if k in ('kick','spin','sweep','rise','drop'):
  b.update(leg_f=(65,-45),lean=-12);c.update(leg_f=(106,91),lean=-18,arm_f=(32,135),arm_b=(-30,65))
  if k=='spin':c.update(leg_b=(102,91),leg_f=(25,-12),lean=18)
  if k=='sweep':c.update(hip=(0,12),leg_f=(90,72),lean=30)
  if k=='rise':c.update(leg_f=(142,148),lean=-25,arm_f=(40,140))
  if k=='drop':c.update(leg_f=(60,27),lean=35,arm_f=(82,28))
 if k in ('rush','dash'):
  b.update(lean=48,arm_f=(-40,32),arm_b=(-50,35),leg_f=(52,-35),leg_b=(-48,-19));c.update(lean=34,arm_f=(93,88),arm_b=(-38,45))
 if k in PROJ:
  b.update(lean=-7,arm_f=(42,155),arm_b=(36,146));c.update(lean=18,arm_f=(92,91),arm_b=(-35,83))
  if k in ('pillar','catpillar'):c.update(arm_f=(146,168),arm_b=(35,125),lean=-8)
  if k in ('storm','ring'):c.update(arm_f=(96,90),arm_b=(-95,-90),lean=0)
  if k in ('cat','cinema'):c.update(lean=40,hip=(1,9),arm_f=(68,38),arm_b=(-38,65),leg_f=(62,-35),leg_b=(-44,-25))
  if k=='cat':
   b.update({key:SHUNKO_GUARD[key] for key in ('lean','hip','arm_f','arm_b','leg_f','leg_b')})
   c.update(lean=34,arm_f=(88,86),arm_b=(-75,65),leg_f=(60,-30),leg_b=(-48,-24))
  elif k=='catpillar':
   b.update({key:SHUNKO_GUARD[key] for key in ('lean','hip','arm_f','arm_b','leg_f','leg_b')})
 if u<1/3:p=lerp_pose(full(a),full(b),smooth(u*6)) if u<1/6 else lerp_pose(full(b),full(c),smooth(u*6-1))
 elif u<2/3:
  p=dict(c);w=math.sin((u*3-1)*math.tau*max(1,n if k not in PROJ else 3));p.update(arm_f=(c['arm_f'][0]+w*15,c['arm_f'][1]+w*12),lean=c['lean']+w*7)
  if k in ('rush','dash'):p.update(arm_b=(82,91) if w<0 else (-45,55),leg_f=(36+w*32,-16),leg_b=(-36-w*32,-20))
 else:
  q=(u-2/3)*3
  if k in PROJ and q<.80:
   p=dict(c);w=math.sin(q*math.tau*max(2,n/2));p.update(lean=c['lean']+w*6,arm_f=(c['arm_f'][0]+w*12,c['arm_f'][1]+w*15))
   if k in ('cat','cinema'):p.update(arm_b=(90,90) if w<0 else (-40,55),leg_f=(55+w*20,-30),leg_b=(-42-w*20,-20))
  else:p=lerp_pose(full(c),full(a),smooth((q-.8)/.2 if k in PROJ else q))
 if slot.startswith('cr'):p.update(hip=(2,10),leg_f=(70,-35),leg_b=(35,-60))
 if slot.startswith('air') or slot=='d_air_hv':p.update(ground=False,leg_f=(48,-32),leg_b=(-30,-45))
 p.update(yoruichi_form=k in ('cat','catpillar') and .20<u<.96,hair_wind=max(0,p['lean'])*.4+math.sin(u*math.tau*4)*4,fx_phase=u)
 return full(p)
def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;combo=slot.startswith('combo');last=slot in ('combo_lp_4','combo_lk_3');level='overhead' if air else 'low' if low else 'mid';gap=6 if n>1 else 0;start=6 if k in ('rush','dash') else 4
  m=AttackData(name,start,(n-1)*gap+5,17 if last else 10,damage=45 if n==1 else 28,hitbox=(-10,85 if not low else 55,125,80 if not low else 54),level=level,hitstun=25,blockstun=14,knockback=30 if combo and not last else 170,block_knockback=10 if n>1 else 38,hitstop=0 if n>1 else 4,rehit=gap,move_vx=1300 if k in ('rush','dash') else 0,move_window=(1,start) if k in ('rush','dash') else None,hover_air=air,spark='heavy' if n>1 or last else 'medium',scaling_floor=.6,cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ())
  if k in PROJ:
   gap,size,speed=PROJ[k];life=(n-1)*gap+5;start=66 if k in ('cinema','cat','catpillar') else 24 if k in ('storm','pillar') else 12
   pd=ProjectileData(f'yoruichi_video:{k}:{slot}',65,speed,size,(48,44),lifetime=life+(90 if speed else 0),power=8 if sup else 4,colors=((255,255,221),(255,203,34)),hitstun=max(26,gap+14),blockstun=16,knockback=0,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,launch=(250,150),knockdown=True,scaling_floor=.60,spark='heavy',level=level)
   m=AttackData(name,start,1,life+36,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.15,.33,.5,.66,.85,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,BASE['hip'][1]+i),hair_wind=j) for i,j in ((0,0),(.7,2),(0,1),(-.6,-1))]
 rig=dict(yoruichi_sprite=True,skin=(172,107,76),hair=(72,36,96),eye=(255,222,83),torso=(30,35,57),under=(19,22,39),belt=(29,33,50),arm_up=(172,107,76),arm_lo=(172,107,76),glove=(24,28,46),leg_up=(30,35,57),leg_lo=(24,28,46),boot=(20,24,39),armor=None,aura=(255,211,43),canvas_w=640)
 return CharacterData(id='yoruichi',name='Yoruichi Shihoin',anime='Bleach',title='Shunpo · Shunkō · Raijū Senkei',accent=(255,208,52),moves=moves,rig=rig,poses=poses,walk_speed=225,back_speed=185,dash_speed=680,backdash_speed=510,jump_velocity=535)

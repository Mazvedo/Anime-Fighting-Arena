"""TYBW: dual Zangetsu, golden Getsuga and violet cinematic finisher."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
from characters.ninja_rework import SLOTS,ALIASES
ROWS=[('Corte duplo rápido', 'slash', 1), ('Corte reverso de Zangetsu', 'reverse', 1), ('Shunpo: sequência dupla', 'rush', 5), ('Getsuga Tenshou dourado', 'wave', 3), ('Shunpo cruzado', 'dash', 6), ('Getsuga Jujisho', 'cross', 14), ('Corte duplo em avanço', 'slash', 1), ('Corte giratório', 'reverse', 1), ('Ascensão de Zangetsu', 'rise', 5), ('Getsuga em avanço', 'wave', 11), ('Rajada de cortes dourados', 'rush', 11), ('Getsuga Jujisho ampliado', 'cross', 14), ('Corte rasteiro', 'low', 1), ('Corte reverso baixo', 'low', 1), ('Corte ascendente duplo', 'rise', 3), ('Getsuga rasteiro', 'wave', 3), ('Anel de reiatsu dourado', 'spiral', 6), ('Pilar dourado', 'pillar', 15), ('Corte aéreo', 'slash', 1), ('Corte aéreo reverso', 'reverse', 1), ('Corte aéreo duplo', 'rise', 5), ('Mergulho de Zangetsu', 'drop', 3), ('Getsuga aéreo', 'wave', 5), ('Shunpo aéreo', 'dash', 5), ('Getsuga crescente aéreo', 'burst', 5), ('Corte descendente', 'drop', 1), ('Corte diagonal', 'low', 1), ('Getsuga diagonal', 'wave', 5), ('Ruptura aérea', 'burst', 7), ('Vórtice aéreo dourado', 'spiral', 13), ('Passagem instantânea', 'dash', 2), ('Getsuga Jujisho: sequência dourada', 'cinema', 23), ('Getsuga supremo dourado', 'cross', 15), ('Reiatsu violeta: ruptura final', 'final', 23), ('Sequência dourada aérea', 'cinema', 23), ('Getsuga supremo aéreo', 'cross', 15), ('Ruptura violeta aérea', 'final', 23), ('Corte da lâmina curta', 'slash', 1), ('Corte da lâmina longa', 'reverse', 1), ('Corte cruzado baixo', 'low', 1), ('Corte duplo ascendente', 'rise', 1), ('Corte amplo', 'reverse', 1), ('Corte descendente', 'drop', 1), ('Corte final duplo', 'rise', 1)]
TABLE=dict(zip(SLOTS,ROWS))
PROJ={'wave':(6,(126,104),530),'spiral':(4,(172,186),0),'burst':(5,(190,165),0),'pillar':(5,(150,270),0),'cinema':(4,(225,240),0),'cross':(4,(240,220),0),'final':(4,(260,250),0)}
BASE=dict(lean=4,hip=(0,0),head=(0,0),arm_f=(34,27),arm_b=(-22,108),leg_f=(19,-6),leg_b=(-25,-8),ground=True,sword_angle=12.,sword_len=55.,coat_wind=0.)
def spec(slot):return TABLE.get(ALIASES.get(slot,slot),ROWS[0])
def count(name):return spec(name.split(':',2)[2])[2]
def pose_at(slot,u,m):
 from sprites import full,lerp_pose
 _,k,n=spec(slot);u=max(0,min(1,u));a=dict(BASE);b=dict(a,lean=-12,arm_f=(-68,135),arm_b=(-24,115),sword_angle=-143.,coat_wind=7.);c=dict(a,lean=25,hip=(4,0),arm_f=(95,90),arm_b=(-39,58),leg_f=(37,1),leg_b=(-32,-15),sword_angle=8.,coat_wind=15.)
 if k=='reverse':b.update(sword_angle=70.,arm_f=(20,38));c.update(sword_angle=-38.,arm_f=(108,117),lean=-9)
 if k=='low':b.update(hip=(1,10),sword_angle=151.);c.update(hip=(5,10),sword_angle=22.,arm_f=(76,55),lean=30)
 if k=='rise':b.update(sword_angle=120.,arm_f=(16,30));c.update(sword_angle=-72.,arm_f=(145,167),lean=-15)
 if k=='drop':b.update(sword_angle=-105.,arm_f=(138,165));c.update(sword_angle=55.,arm_f=(63,35),lean=35)
 if k in ('rush','dash'):b.update(lean=38,arm_f=(-42,20),sword_angle=160.,leg_f=(45,-25),leg_b=(-45,-24));c.update(lean=30,sword_angle=-22.)
 if k in ('spiral','pillar','final'):b.update(lean=-5,arm_f=(38,130),sword_angle=-90.);c.update(lean=3,arm_f=(134,157),sword_angle=-90.,coat_wind=24.)
 if k in ('cinema','cross'):b.update(lean=0,sword_angle=-95.,arm_f=(130,155));c.update(sword_angle=-25.,arm_f=(92,95),coat_wind=26.)
 if u<1/3:p=lerp_pose(full(a),full(b),smooth(u*6)) if u<1/6 else lerp_pose(full(b),full(c),smooth(u*6-1))
 elif u<2/3:
  p=dict(c);w=math.sin((u*3-1)*math.tau*max(1,n if k not in PROJ else 2));p.update(sword_angle=c['sword_angle']+w*(58 if k in ('rush','dash','cinema','cross') else 18),lean=c['lean']+w*5,arm_f=(c['arm_f'][0]+w*12,c['arm_f'][1]+w*10))
 else:p=lerp_pose(full(c),full(a),smooth((u-2/3)*3))
 if slot.startswith('cr'):p.update(hip=(2,10),leg_f=(70,-35),leg_b=(35,-60))
 if slot.startswith('air') or slot=='d_air_hv':p.update(ground=False,leg_f=(48,-32),leg_b=(-30,-45))
 p['sword_b_angle']= -p.get('sword_angle',12.)-35. if k in ('reverse','cross','cinema','rush','spiral') else p.get('sword_angle',12.)+68.
 p['coat_wind']=p.get('coat_wind',0)+math.sin(u*math.tau*3)*2
 return full(p)
def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;combo=slot.startswith('combo');last=slot in ('combo_lp_4','combo_lk_3');level='overhead' if air else 'low' if low else 'mid';gap=6 if n>1 else 0;start=9 if k in ('rush','dash') else 6
  m=AttackData(name,start,(n-1)*gap+5,17 if last else 10,damage=45 if n==1 else 28,hitbox=(-10,85 if not low else 55,125,80 if not low else 54),level=level,hitstun=25,blockstun=14,knockback=30 if combo and not last else 170,block_knockback=10 if n>1 else 38,hitstop=0 if n>1 else 4,rehit=gap,move_vx=1050 if k in ('rush','dash') else 0,move_window=(1,start) if k in ('rush','dash') else None,hover_air=air,spark='heavy' if n>1 or last else 'medium',scaling_floor=.6,cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ())
  if k in PROJ:
   gap,size,speed=PROJ[k];life=(n-1)*gap+5;start=64 if k=='final' else 46 if k in ('cinema','cross') else 20 if sup else 12
   pd=ProjectileData(f'ichigo_tybw_video:{k}:{slot}',65,speed,size,(48,44),lifetime=life+(90 if speed else 0),power=8 if sup else 4,colors=((255,248,218),(255,160,22)) if k!='final' else ((255,237,255),(180,30,255)),hitstun=max(26,gap+14),blockstun=16,knockback=0,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,launch=(250,150),knockdown=True,scaling_floor=.60,spark='heavy',level=level)
   m=AttackData(name,start,1,life+36,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.15,.33,.5,.66,.85,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,i),coat_wind=j) for i,j in ((0,0),(.7,2),(0,1),(-.6,-1))]
 rig=dict(ichigo_rework=True,ichigo_tybw_rework=True,skin=(238,188,153),hair=(247,136,29),hair_style='ichigo',eye=(108,62,39),torso=(29,29,38),under=(230,230,236),belt=(230,230,236),arm_up=(29,29,38),arm_lo=(29,29,38),glove=(20,20,27),leg_up=(29,29,38),leg_lo=(29,29,38),boot=(226,226,231),armor=None,aura=(255,179,30),canvas_w=720)
 return CharacterData(id='ichigo_tybw',name='Ichigo TYBW',anime='Bleach',title='TYBW · Zangetsu dupla',accent=(255,175,32),moves=moves,rig=rig,poses=poses,walk_speed=185,back_speed=150,dash_speed=530,jump_velocity=490)

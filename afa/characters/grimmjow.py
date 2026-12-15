"""Grimmjow: Sonído, Cero and Pantera."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
from characters.ninja_rework import SLOTS,ALIASES
ROWS=[('Soco veloz', 'punch', 1), ('Chute lateral', 'kick', 1), ('Sequência de Sonído', 'rush', 5), ('Bala azul', 'bala', 3), ('Sonído: passagem', 'dash', 3), ('Cero vermelho', 'red', 9), ('Soco em avanço', 'punch', 1), ('Corte Pantera', 'slash', 1), ('Ascensão azul', 'rise', 3), ('Cero em avanço', 'bala', 6), ('Rajada de golpes', 'rush', 10), ('Explosão de reiatsu', 'burst', 17), ('Soco baixo', 'punch', 1), ('Rasteira', 'kick', 1), ('Corte ascendente', 'rise', 3), ('Bala rasteira', 'bala', 4), ('Sonído rasteiro', 'dash', 6), ('Impacto no solo', 'ground', 16), ('Soco aéreo', 'punch', 1), ('Chute aéreo', 'kick', 1), ('Corte ascendente aéreo', 'rise', 3), ('Mergulho', 'drop', 3), ('Bala aérea', 'bala', 5), ('Sonído aéreo', 'dash', 5), ('Cero aéreo', 'red', 9), ('Soco descendente', 'drop', 1), ('Chute descendente', 'kick', 1), ('Bala diagonal', 'bala', 6), ('Garras aéreas', 'claw', 12), ('Explosão aérea', 'burst', 17), ('Passagem Sonído', 'dash', 2), ('Gran Rey Cero', 'blue', 37), ('Pantera: Desgarrón', 'cinema', 23), ('Pantera: garras de reiatsu', 'claw', 13), ('Gran Rey Cero aéreo', 'blue', 37), ('Pantera aérea', 'cinema', 23), ('Desgarrón aéreo', 'claw', 13), ('Soco direto', 'punch', 1), ('Corte diagonal', 'slash', 1), ('Chute giratório', 'kick', 1), ('Corte ascendente', 'rise', 1), ('Corte reverso', 'reverse', 1), ('Soco pesado', 'punch', 1), ('Corte descendente', 'drop', 1)]
TABLE=dict(zip(SLOTS,ROWS))
PROJ={'bala':(6,(100,74),570),'red':(6,(250,105),0),'blue':(5,(320,155),0),'burst':(6,(180,180),0),'ground':(6,(170,110),0),'claw':(6,(210,160),0),'cinema':(8,(230,220),0)}
BASE=dict(lean=4,hip=(0,0),head=(0,0),arm_f=(30,40),arm_b=(-16,25),leg_f=(19,-6),leg_b=(-25,-8),ground=True,sword_angle=18.,sword_len=45.,coat_wind=0.)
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
 if k=='punch':b.update(arm_f=(-26,105),sword_angle=95.);c.update(arm_f=(90,92),arm_b=(-25,45),lean=26)
 if k=='kick':b.update(lean=-14,leg_f=(65,-30),arm_f=(25,85));c.update(lean=-20,leg_f=(110,95),arm_f=(35,110),arm_b=(-25,62))
 if k in ('bala','red','blue','burst','ground','claw','cinema'):b.update(lean=-8,arm_f=(38,145),arm_b=(34,120),sword_angle=105.);c.update(lean=18,arm_f=(92,94),arm_b=(34,110),coat_wind=20.)
 if k=='ground':c.update(hip=(3,10),arm_f=(65,20),lean=35)
 if k in ('cinema','claw'):c.update(lean=28,arm_f=(100,105),arm_b=(80,90),leg_f=(45,-18),leg_b=(-38,-20))
 if u<1/3:p=lerp_pose(full(a),full(b),smooth(u*6)) if u<1/6 else lerp_pose(full(b),full(c),smooth(u*6-1))
 elif u<2/3:
  p=dict(c);w=math.sin((u*3-1)*math.tau*max(1,n if k not in PROJ else 2));p.update(sword_angle=c['sword_angle']+w*(58 if k in ('rush','dash','cinema','cross') else 18),lean=c['lean']+w*5,arm_f=(c['arm_f'][0]+w*12,c['arm_f'][1]+w*10))
 else:p=lerp_pose(full(c),full(a),smooth((u-2/3)*3))
 if slot.startswith('cr'):p.update(hip=(2,10),leg_f=(70,-35),leg_b=(35,-60))
 if slot.startswith('air') or slot=='d_air_hv':p.update(ground=False,leg_f=(48,-32),leg_b=(-30,-45))
 p['grimm_pantera']=k in ('cinema','claw') and .18<u<.94
 p['grimm_draw']=k in ('slash','reverse','rise','drop','rush','dash') and .10<u<.9
 p['coat_wind']=p.get('coat_wind',0)+math.sin(u*math.tau*3)*2
 return full(p)
def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;combo=slot.startswith('combo');last=slot in ('combo_lp_4','combo_lk_3');level='overhead' if air else 'low' if low else 'mid';gap=6 if n>1 else 0;start=9 if k in ('rush','dash') else 6
  m=AttackData(name,start,(n-1)*gap+5,17 if last else 10,damage=45 if n==1 else 28,hitbox=(-10,85 if not low else 55,125,80 if not low else 54),level=level,hitstun=25,blockstun=14,knockback=30 if combo and not last else 170,block_knockback=10 if n>1 else 38,hitstop=0 if n>1 else 4,rehit=gap,move_vx=1050 if k in ('rush','dash') else 0,move_window=(1,start) if k in ('rush','dash') else None,hover_air=air,spark='heavy' if n>1 or last else 'medium',scaling_floor=.6,cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ())
  if k in PROJ:
   gap,size,speed=PROJ[k];life=(n-1)*gap+5;start=100 if k=='cinema' else 54 if k=='blue' else 24 if k in ('red','burst','claw') else 12
   pd=ProjectileData(f'grimmjow_video:{k}:{slot}',65,speed,size,(48,44),lifetime=life+(90 if speed else 0),power=8 if sup else 4,colors=((255,225,230),(246,36,68)) if k=='red' else ((223,253,255),(35,132,255)),hitstun=max(26,gap+14),blockstun=16,knockback=0,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,launch=(250,150),knockdown=True,scaling_floor=.60,spark='heavy',level=level)
   m=AttackData(name,start,1,life+36,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.15,.33,.5,.66,.85,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,i),coat_wind=j) for i,j in ((0,0),(.7,2),(0,1),(-.6,-1))]
 rig=dict(grimmjow_sprite=True,skin=(237,184,145),hair=(91,181,229),eye=(53,177,225),torso=(240,243,248),under=(30,33,42),belt=(27,29,37),arm_up=(240,243,248),arm_lo=(237,184,145),glove=None,leg_up=(240,243,248),leg_lo=(240,243,248),boot=(26,29,39),armor=None,aura=(45,158,255),canvas_w=640)
 return CharacterData(id='grimmjow',name='Grimmjow Jaegerjaquez',anime='Bleach',title='Sexta Espada · Pantera',accent=(66,172,244),moves=moves,rig=rig,poses=poses,walk_speed=190,back_speed=153,dash_speed=580,jump_velocity=500)

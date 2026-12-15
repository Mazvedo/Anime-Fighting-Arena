"""Renji — original Almighty choreography."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
from characters.ninja_rework import SLOTS,ALIASES
ROWS=[('Corte de Zabimaru', 'slash', 1), ('Chute e ombro', 'kick', 1), ('Dança da lâmina', 'rush', 5), ('Hihiō: chicote segmentado', 'whip', 5), ('Hihio: punho da serpente', 'claw', 6), ('Zaga Teppō', 'burst', 14), ('Passo cortante', 'dash', 1), ('Corte reverso', 'reverse', 1), ('Elevação de Zabimaru', 'rise', 3), ('Sōō: investida vermelha', 'charge', 6), ('Hihiō: braço colossal', 'claw', 9), ('Espiral carmesim', 'spin', 15), ('Corte rasteiro', 'low', 1), ('Rasteira', 'kick', 1), ('Corte ascendente', 'rise', 3), ('Zabimaru rasteiro', 'whip', 5), ('Onda de pressão', 'wave', 6), ('Impacto do solo', 'slam', 12), ('Corte aéreo', 'slash', 1), ('Chute aéreo', 'kick', 1), ('Elevação aérea', 'rise', 3), ('Corte descendente', 'drop', 3), ('Chicote aéreo', 'whip', 5), ('Garra aérea', 'claw', 8), ('Espiral aérea', 'spin', 15), ('Corte diagonal', 'drop', 1), ('Chute descendente', 'kick', 1), ('Onda diagonal', 'wave', 5), ('Braço de Zabimaru aéreo', 'claw', 8), ('Impacto aéreo', 'slam', 14), ('Passo e impacto', 'dash', 2), ('Sōō Zabimaru: espiral carmesim', 'spin', 21), ('Zaga Teppō: final dourado', 'cinema', 24), ('Hihiō: rugido escarlate', 'burst', 21), ('Espiral carmesim aérea', 'spin', 21), ('Zaga Teppō aéreo', 'cinema', 24), ('Rugido escarlate aéreo', 'burst', 21), ('Corte curto', 'slash', 1), ('Impacto do ombro', 'reverse', 1), ('Chute em avanço', 'kick', 1), ('Corte ascendente', 'rise', 1), ('Corte amplo', 'slash', 1), ('Passo e giro', 'dash', 1), ('Corte final', 'drop', 1)]
TABLE=dict(zip(SLOTS,ROWS))
PROJ={'whip': (6, (165, 80), 0), 'claw': (7, (140, 120), 0), 'charge': (6, (120, 85), 630), 'wave': (6, (135, 80), 550), 'spin': (5, (175, 125), 0), 'slam': (6, (185, 110), 0), 'burst': (6, (200, 170), 0), 'cinema': (5, (250, 200), 0)}
BASE=dict(lean=24,hip=(0,9),head=(0,0),arm_f=(30,35),arm_b=(-22,65),leg_f=(34,-20),leg_b=(-40,-23),ground=True,sword_angle=165.,sword_len=52.,coat_wind=0.)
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
 if k in PROJ:b.update(lean=-8,arm_f=(38,145),arm_b=(34,120),sword_angle=105.);c.update(lean=18,arm_f=(92,94),arm_b=(34,110),coat_wind=20.)
 if k in ('whip','charge'):b.update(lean=12,arm_f=(-32,100),sword_angle=164.);c.update(lean=36,hip=(6,11),arm_f=(98,90),sword_angle=0.,leg_f=(60,-28),leg_b=(-44,-28))
 if k=='claw':b.update(lean=-10,arm_b=(-35,100));c.update(lean=32,arm_b=(94,93),arm_f=(30,20),sword_angle=158.)
 if k=='spin':b.update(lean=0,arm_f=(22,130),sword_angle=-110.);c.update(lean=26,arm_f=(100,95),sword_angle=20.)
 if k=='slam':b.update(lean=-8,arm_f=(140,160),sword_angle=-80.);c.update(lean=42,hip=(4,15),arm_f=(70,35),sword_angle=62.)
 if k in ('cinema','burst'):b.update(lean=6,arm_f=(50,120),arm_b=(42,120),sword_angle=-20.);c.update(lean=34,hip=(5,9),arm_f=(100,90),arm_b=(78,90),sword_angle=0.)
 if u<1/3:p=lerp_pose(full(a),full(b),smooth(u*6)) if u<1/6 else lerp_pose(full(b),full(c),smooth(u*6-1))
 elif u<2/3:
  p=dict(c);w=math.sin((u*3-1)*math.tau*max(1,n if k not in PROJ else 2));p.update(sword_angle=c['sword_angle']+w*(58 if k in ('rush','dash','cinema','cross') else 18),lean=c['lean']+w*5,arm_f=(c['arm_f'][0]+w*12,c['arm_f'][1]+w*10))
 else:
  q=(u-2/3)*3
  p=dict(c) if k in PROJ and q<.72 else lerp_pose(full(c),full(a),smooth((q-.72)/.28 if k in PROJ else q))
 if slot.startswith('cr'):p.update(hip=(2,10),leg_f=(70,-35),leg_b=(35,-60))
 if slot.startswith('air') or slot=='d_air_hv':p.update(ground=False,leg_f=(48,-32),leg_b=(-30,-45))
 p['renji_extend']=math.sin(math.pi*max(0,min(1,(u-.12)/.76))) if k=='whip' else 0.
 p['renji_claw']=math.sin(math.pi*max(0,min(1,(u-.12)/.76))) if k=='claw' else 0.
 p['renji_base']=False
 if k=='spin' and .2<u<.8:p['sword_angle']=360*(u-.2)/.6*2-120
 p['coat_wind']=p.get('coat_wind',0)+math.sin(u*math.tau*3)*2
 return full(p)
def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;combo=slot.startswith('combo');last=slot in ('combo_lp_4','combo_lk_3');level='overhead' if air else 'low' if low else 'mid';gap=6 if n>1 else 0;start=9 if k in ('rush','dash') else 6
  m=AttackData(name,start,(n-1)*gap+5,17 if last else 10,damage=45 if n==1 else 28,hitbox=(-10,85 if not low else 55,125,80 if not low else 54),level=level,hitstun=25,blockstun=14,knockback=30 if combo and not last else 170,block_knockback=10 if n>1 else 38,hitstop=0 if n>1 else 4,rehit=gap,move_vx=1050 if k in ('rush','dash') else 0,move_window=(1,start) if k in ('rush','dash') else None,hover_air=air,spark='heavy' if n>1 or last else 'medium',scaling_floor=.6,cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ())
  if k in PROJ:
   gap,size,speed=PROJ[k];life=(n-1)*gap+5;start=105 if k=='cinema' else 50 if k in ('spin','burst') and sup else 23 if k in ('slam','claw','spin','burst') else 12
   pd=ProjectileData(f'renji_video:{k}:{slot}',65,speed,size,(48,44),lifetime=life+(90 if speed else 0),power=8 if sup else 4,colors=((255,242,210),(248,55,50)),hitstun=max(26,gap+14),blockstun=16,knockback=0,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,launch=(250,150),knockdown=True,scaling_floor=.60,spark='heavy',level=level)
   m=AttackData(name,start,1,life+36,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.15,.33,.5,.66,.85,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,i),coat_wind=j) for i,j in ((0,0),(.7,2),(0,1),(-.6,-1))]
 poses['intro']=[dict(BASE,renji_base=True,lean=0,hip=(0,0),sword_angle=80.),dict(BASE,renji_base=True,lean=0,hip=(0,0),arm_f=(85,150),sword_angle=-80.),dict(BASE,renji_base=False,arm_f=(80,90)),dict(BASE,renji_base=False)]
 poses['win']=[dict(BASE,renji_base=True,lean=0,hip=(0,0),arm_f=(20,120),sword_angle=-85.),dict(BASE,renji_base=True,lean=0,hip=(0,0),arm_f=(20,120),sword_angle=-85.)]
 rig=dict(renji_sprite=True,skin=(213,169,139),hair=(161,34,49),eye=(255,239,145),torso=(30,31,43),under=(15,15,24),belt=(28,29,37),arm_up=(28,29,39),arm_lo=(213,169,139),glove=None,leg_up=(30,31,43),leg_lo=(27,28,39),boot=(180,190,199),armor=None,aura=(248,55,44),canvas_w=640,scale=1.05)
 return CharacterData(id='renji',name='Renji Abarai',anime='Bleach',title='Sōō Zabimaru · Bankai',accent=(216,49,61),moves=moves,rig=rig,poses=poses,walk_speed=190,back_speed=145,dash_speed=680,jump_velocity=505)

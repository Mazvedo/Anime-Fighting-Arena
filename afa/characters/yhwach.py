"""Yhwach — original Almighty choreography."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
from characters.ninja_rework import SLOTS,ALIASES
ROWS=[('Corte do imperador', 'slash', 1), ('Impacto da lâmina', 'reverse', 1), ('Sequência do Almighty', 'rush', 5), ('Onda de Reishi azul', 'wave', 4), ('Manto da escuridão', 'shadow', 8), ('Pilar de Reishi', 'pillar', 14), ('Corte em avanço', 'dash', 1), ('Chute imperial', 'kick', 1), ('Lâmina ascendente', 'rise', 3), ('Flecha de luz', 'arrow', 1), ('Olhos do Almighty', 'eyes', 12), ('Espadas do futuro', 'swords', 18), ('Corte baixo', 'low', 1), ('Varredura imperial', 'kick', 1), ('Ascensão sombria', 'rise', 3), ('Onda azul rasteira', 'wave', 4), ('Sombra invasora', 'shadow', 8), ('Ruptura do solo', 'pillar', 14), ('Corte aéreo', 'slash', 1), ('Chute aéreo', 'kick', 1), ('Sequência aérea', 'rise', 3), ('Corte descendente', 'drop', 3), ('Flecha aérea de Reishi', 'arrow', 1), ('Olhos da escuridão', 'eyes', 12), ('Chuva de espadas', 'swords', 18), ('Corte diagonal', 'drop', 1), ('Corte reverso aéreo', 'reverse', 1), ('Onda diagonal', 'wave', 5), ('Manto aéreo', 'shadow', 8), ('Pilar celeste', 'pillar', 16), ('Passo sombrio', 'dash', 2), ('The Almighty: futuros partidos', 'swords', 21), ('The Almighty: esfera do fim', 'void', 30), ('Absorção: explosão azul', 'burst', 24), ('Espadas celestes aéreas', 'swords', 21), ('The Almighty aéreo', 'void', 30), ('Explosão de Reishi aérea', 'burst', 24), ('Corte curto', 'slash', 1), ('Corte reverso', 'reverse', 1), ('Passo e corte', 'dash', 1), ('Corte ascendente', 'rise', 1), ('Corte amplo', 'slash', 1), ('Giro imperial', 'reverse', 1), ('Corte final', 'drop', 1)]
TABLE=dict(zip(SLOTS,ROWS))
PROJ={'wave':(6,(128,100),590),'arrow':(0,(95,44),820),'shadow':(6,(170,130),0),'eyes':(6,(160,150),0),'pillar':(6,(170,230),0),'swords':(6,(220,245),0),'void':(5,(270,240),0),'burst':(5,(210,190),0)}
BASE=dict(lean=3,hip=(0,0),head=(0,0),arm_f=(19,12),arm_b=(-15,35),leg_f=(17,-6),leg_b=(-23,-9),ground=True,sword_angle=115.,sword_len=53.,coat_wind=0.)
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
 if k in ('shadow','pillar'):c.update(hip=(3,10),arm_f=(65,20),lean=35)
 if k=='eyes':c.update(lean=-5,arm_f=(76,100),arm_b=(65,100),sword_angle=-90.)
 if k=='arrow':c.update(lean=7,arm_f=(98,94),arm_b=(12,30),sword_angle=0.)
 if k=='pillar':c.update(lean=26,hip=(0,10),arm_f=(15,12),sword_angle=85.)
 if k in ('void','burst','swords'):c.update(lean=28,arm_f=(100,105),arm_b=(80,90),leg_f=(45,-18),leg_b=(-38,-20))
 if u<1/3:p=lerp_pose(full(a),full(b),smooth(u*6)) if u<1/6 else lerp_pose(full(b),full(c),smooth(u*6-1))
 elif u<2/3:
  p=dict(c);w=math.sin((u*3-1)*math.tau*max(1,n if k not in PROJ else 2));p.update(sword_angle=c['sword_angle']+w*(58 if k in ('rush','dash','cinema','cross') else 18),lean=c['lean']+w*5,arm_f=(c['arm_f'][0]+w*12,c['arm_f'][1]+w*10))
 else:
  q=(u-2/3)*3
  p=dict(c) if k in PROJ and q<.72 else lerp_pose(full(c),full(a),smooth((q-.72)/.28 if k in PROJ else q))
 if slot.startswith('cr'):p.update(hip=(2,10),leg_f=(70,-35),leg_b=(35,-60))
 if slot.startswith('air') or slot=='d_air_hv':p.update(ground=False,leg_f=(48,-32),leg_b=(-30,-45))
 p['yhw_power']=.12<u<.88 and k in PROJ
 p['yhw_void']=k=='void' and .20<u<.94
 p['coat_wind']=p.get('coat_wind',0)+math.sin(u*math.tau*3)*2
 return full(p)
def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;combo=slot.startswith('combo');last=slot in ('combo_lp_4','combo_lk_3');level='overhead' if air else 'low' if low else 'mid';gap=6 if n>1 else 0;start=9 if k in ('rush','dash') else 6
  m=AttackData(name,start,(n-1)*gap+5,17 if last else 10,damage=45 if n==1 else 28,hitbox=(-10,85 if not low else 55,125,80 if not low else 54),level=level,hitstun=25,blockstun=14,knockback=30 if combo and not last else 170,block_knockback=10 if n>1 else 38,hitstop=0 if n>1 else 4,rehit=gap,move_vx=1050 if k in ('rush','dash') else 0,move_window=(1,start) if k in ('rush','dash') else None,hover_air=air,spark='heavy' if n>1 or last else 'medium',scaling_floor=.6,cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ())
  if k in PROJ:
   gap,size,speed=PROJ[k];life=(n-1)*gap+5;start=135 if k=='void' else 72 if k in ('swords','burst') and sup else 30 if k in ('pillar','shadow','eyes','swords','burst') else 12
   pd=ProjectileData(f'yhwach_video:{k}:{slot}',65,speed,size,(48,44),lifetime=life+(90 if speed else 0),power=8 if sup else 4,colors=((212,255,255),(35,115,255)),hitstun=max(26,gap+14),blockstun=16,knockback=0,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,launch=(250,150),knockdown=True,scaling_floor=.60,spark='heavy',level=level)
   m=AttackData(name,start,1,life+36,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.15,.33,.5,.66,.85,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,i),coat_wind=j) for i,j in ((0,0),(.7,2),(0,1),(-.6,-1))]
 rig=dict(yhwach_sprite=True,skin=(213,169,139),hair=(24,24,31),eye=(255,239,145),torso=(30,31,43),under=(15,15,24),belt=(28,29,37),arm_up=(28,29,39),arm_lo=(213,169,139),glove=None,leg_up=(30,31,43),leg_lo=(27,28,39),boot=(180,190,199),armor=None,aura=(44,124,255),canvas_w=640,scale=1.12)
 return CharacterData(id='yhwach',name='Yhwach',anime='Bleach',title='The Almighty · Rei dos Quincy',accent=(115,171,255),moves=moves,rig=rig,poses=poses,walk_speed=185,back_speed=150,dash_speed=650,jump_velocity=505)

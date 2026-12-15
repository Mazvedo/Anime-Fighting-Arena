"""Yamamoto: original poses adapted from supplied MUGEN battle footage."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
from characters.ninja_rework import SLOTS,ALIASES
ROWS=[('Corte de Ryujin Jakka', 'slash', 1), ('Corte de retorno', 'reverse', 1), ('Sequência de três cortes', 'rush', 3), ('Onda de chamas', 'wave', 4), ('Coluna escarlate', 'pillar', 8), ('Inferno de chamas', 'inferno', 18), ('Passo de fogo', 'dash', 1), ('Corte diagonal', 'reverse', 1), ('Corte ascendente', 'rise', 2), ('Rajada de fogo', 'charge', 5), ('Círculo de chamas', 'spin', 6), ('Pilar de fogo concentrado', 'pillar', 26), ('Corte rasteiro', 'low', 1), ('Rasteira', 'kick', 1), ('Corte ascendente baixo', 'rise', 2), ('Chama rasteira', 'wave', 4), ('Erupção do solo', 'slam', 6), ('Parede de fogo', 'inferno', 18), ('Corte aéreo', 'slash', 1), ('Chute aéreo', 'kick', 1), ('Corte ascendente aéreo', 'rise', 2), ('Corte descendente', 'drop', 2), ('Onda aérea de fogo', 'wave', 4), ('Giro de fogo', 'spin', 6), ('Inferno aéreo', 'inferno', 18), ('Corte descendente', 'drop', 1), ('Chute descendente', 'kick', 1), ('Onda diagonal', 'wave', 4), ('Mergulho em chamas', 'charge', 5), ('Pilar aéreo', 'pillar', 12), ('Impacto de perto', 'punch', 2), ('Zanka no Tachi: coluna rubra', 'pillar', 26), ('Zanka no Tachi: exército espectral', 'specters', 18), ('Zanka no Tachi: parede solar', 'inferno', 18), ('Coluna rubra aérea', 'pillar', 26), ('Exército espectral aéreo', 'specters', 18), ('Parede solar aérea', 'inferno', 18), ('Corte inicial', 'slash', 1), ('Corte de retorno', 'reverse', 1), ('Passo de fogo', 'dash', 1), ('Corte ascendente', 'rise', 1), ('Corte pesado', 'drop', 1), ('Corte giratório', 'reverse', 1), ('Impacto final', 'slam', 1)]
TABLE=dict(zip(SLOTS,ROWS))
PROJ={'whip': (6, (165, 80), 0), 'claw': (7, (140, 120), 0), 'charge': (6, (150, 100), 0), 'wave': (6, (160, 95), 0), 'spin': (5, (175, 125), 0), 'slam': (6, (185, 110), 0), 'burst': (6, (200, 170), 0), 'cinema': (5, (250, 200), 0), 'pillar':(5,(118,300),0), 'inferno':(6,(320,300),0), 'specters':(6,(310,145),0)}
BASE=dict(lean=2,hip=(0,0),head=(0,0),arm_f=(18,30),arm_b=(-12,18),leg_f=(22,-8),leg_b=(-24,-10),ground=True,sword_angle=30.,sword_len=65.,coat_wind=0.)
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
 if k in ('cinema','burst','pillar','inferno','specters'):b.update(lean=6,arm_f=(50,120),arm_b=(42,120),sword_angle=-20.);c.update(lean=34,hip=(5,9),arm_f=(100,90),arm_b=(78,90),sword_angle=0.)
 if u<1/3:p=lerp_pose(full(a),full(b),smooth(u*6)) if u<1/6 else lerp_pose(full(b),full(c),smooth(u*6-1))
 elif u<2/3:
  p=dict(c);w=math.sin((u*3-1)*math.tau*max(1,n if k not in PROJ else 2));p.update(sword_angle=c['sword_angle']+w*(58 if k in ('rush','dash','cinema','cross') else 18),lean=c['lean']+w*5,arm_f=(c['arm_f'][0]+w*12,c['arm_f'][1]+w*10))
 else:
  q=(u-2/3)*3
  p=dict(c) if k in PROJ and q<.72 else lerp_pose(full(c),full(a),smooth((q-.72)/.28 if k in PROJ else q))
 if slot.startswith('cr'):p.update(hip=(2,10),leg_f=(70,-35),leg_b=(35,-60))
 if slot.startswith('air') or slot=='d_air_hv':p.update(ground=False,leg_f=(48,-32),leg_b=(-30,-45))
 p['yamamoto_bankai']=('ult' in slot and .16<u<.90)
 p['yamamoto_flame']=.85 if k in PROJ and .15<u<.9 else .22
 if k=='pillar' and .25<u<.78:p.update(lean=-3,arm_f=(10,25),sword_angle=58.)
 if k=='specters' and .25<u<.82:p.update(lean=0,arm_f=(18,35),sword_angle=47.)
 if k=='spin' and .2<u<.8:p['sword_angle']=360*(u-.2)/.6*2-120
 p['coat_wind']=p.get('coat_wind',0)+math.sin(u*math.tau*3)*2
 return full(p)
def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;combo=slot.startswith('combo');last=slot in ('combo_lp_4','combo_lk_3');level='overhead' if air else 'low' if low else 'mid';gap=6 if n>1 else 0;start=9 if k in ('rush','dash') else 6
  m=AttackData(name,start,(n-1)*gap+5,17 if last else 10,damage=45 if n==1 else 28,hitbox=(-10,85 if not low else 55,125,80 if not low else 54),level=level,hitstun=25,blockstun=14,knockback=30 if combo and not last else 170,block_knockback=10 if n>1 else 38,hitstop=0 if n>1 else 4,rehit=gap,move_vx=1050 if k in ('rush','dash') else 0,move_window=(1,start) if k in ('rush','dash') else None,hover_air=air,spark='heavy' if n>1 or last else 'medium',scaling_floor=.6,cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ())
  if k in PROJ and not combo:
   gap,size,speed=PROJ[k];life=(n-1)*gap+5;start=48 if k=='specters' else 42 if k in ('pillar','inferno') and sup else 24 if k in ('slam','spin','pillar','inferno') else 12
   pd=ProjectileData(f'yamamoto_video:{k}:{slot}',65,speed,size,(48,44),lifetime=life+(90 if speed else 0),power=8 if sup else 4,colors=((255,251,199),(255,173,20)),hitstun=max(26,gap+14),blockstun=16,knockback=0,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,launch=(250,150),knockdown=True,scaling_floor=.60,spark='heavy',level=level)
   m=AttackData(name,start,1,life+36,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.15,.33,.5,.66,.85,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,i),coat_wind=j,yamamoto_flame=.28) for i,j in ((0,0),(.7,2),(0,1),(-.6,-1))]
 poses['intro']=[dict(BASE,yamamoto_flame=.25,lean=0,hip=(0,0),sword_angle=80.),dict(BASE,yamamoto_flame=.25,lean=0,hip=(0,0),arm_f=(85,150),sword_angle=-80.),dict(BASE,yamamoto_flame=.25,arm_f=(80,90)),dict(BASE,yamamoto_flame=.25)]
 poses['win']=[dict(BASE,yamamoto_flame=.25,lean=0,hip=(0,0),arm_f=(20,120),sword_angle=-85.),dict(BASE,yamamoto_flame=.25,lean=0,hip=(0,0),arm_f=(20,120),sword_angle=-85.)]
 rig=dict(yamamoto_sprite=True,skin=(213,169,139),hair=(23,25,35),eye=(255,239,145),torso=(30,31,43),under=(15,15,24),belt=(28,29,37),arm_up=(28,29,39),arm_lo=(213,169,139),glove=None,leg_up=(30,31,43),leg_lo=(27,28,39),boot=(180,190,199),armor=None,aura=(255,196,39),canvas_w=460,scale=1.16)
 return CharacterData(id='yamamoto',name='Genryusai Yamamoto',anime='Bleach',title='Ryujin Jakka · Zanka no Tachi',accent=(255,144,30),moves=moves,rig=rig,poses=poses,walk_speed=160,back_speed=145,dash_speed=570,jump_velocity=475,stand_h=94,pushbox_w=40)

def intro_pose(u):
 from sprites import full
 # The reference starts with him already standing, blade held low beside a small flame.
 return full(dict(BASE,lean=1+math.sin(u*math.pi)*2,arm_f=(18+4*math.sin(u*math.pi),30),sword_angle=30.,coat_wind=2+2*math.sin(u*math.tau*2),yamamoto_flame=.28+.22*math.sin(math.pi*u),yamamoto_bankai=False))

"""Hitsugaya: internal movesets for permanent battle evolutions."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
from characters.ninja_rework import SLOTS,ALIASES
ROWS=[('Corte Hyorinmaru', 'slash', 1), ('Corte inverso', 'reverse', 1), ('Combo de gelo', 'rush', 3), ('Onda Hyorinmaru', 'wave', 4), ('Cristais ascendentes', 'spikes', 8), ('Tempestade de gelo', 'storm', 13), ('Passo glacial', 'dash', 1), ('Corte diagonal', 'reverse', 1), ('Corte ascendente', 'rise', 2), ('Dragão de gelo', 'dragon', 7), ('Estrela congelante', 'star', 6), ('Prisão cristalina', 'pillar', 13), ('Corte baixo', 'low', 1), ('Rasteira', 'kick', 1), ('Corte ascendente baixo', 'rise', 2), ('Onda rasteira', 'wave', 4), ('Cristais do solo', 'spikes', 6), ('Pilar glacial', 'pillar', 13), ('Corte aéreo', 'slash', 1), ('Chute aéreo', 'kick', 1), ('Corte ascendente aéreo', 'rise', 2), ('Corte descendente', 'drop', 2), ('Onda aérea', 'wave', 4), ('Estrela aérea', 'star', 6), ('Tempestade aérea', 'storm', 13), ('Corte diagonal aéreo', 'drop', 1), ('Chute descendente', 'kick', 1), ('Dragão diagonal', 'dragon', 7), ('Mergulho glacial', 'charge', 8), ('Pilar aéreo', 'pillar', 13), ('Corte de perto', 'punch', 2), ('Daiguren: rajada glacial', 'dragon', 19), ('Daiguren: queda de gelo', 'pillar', 24), ('Daiguren: tempestade', 'storm', 32), ('Rajada glacial aérea', 'dragon', 19), ('Queda de gelo aérea', 'pillar', 24), ('Tempestade aérea', 'storm', 32), ('Corte inicial', 'slash', 1), ('Corte inverso', 'reverse', 1), ('Passo glacial', 'dash', 1), ('Corte ascendente', 'rise', 1), ('Corte pesado', 'drop', 1), ('Corte giratório', 'reverse', 1), ('Impacto final', 'slam', 1)]
TABLE=dict(zip(SLOTS,ROWS))
PROJ={'wave': (6, (140, 75), 0), 'spikes': (6, (160, 95), 0), 'storm': (5, (300, 205), 0), 'dragon': (5, (220, 110), 0), 'star': (6, (130, 120), 0), 'pillar': (5, (125, 280), 0), 'charge': (5, (160, 100), 0)}
BASE=dict(lean=2,hip=(0,0),head=(0,0),arm_f=(18,30),arm_b=(-12,18),leg_f=(22,-8),leg_b=(-24,-10),ground=True,sword_angle=30.,sword_len=65.,coat_wind=0.)
VARIANTS={
 1:{'sp':('Rajada de cristais','star',7),'sk':('Investida com asas','charge',13),'f_sk':('Voo glacial','charge',21),'f_ult':('Coluna Daiguren','pillar',24),'sp_ult':('Dragão de gelo alado','dragon',19)},
 2:{'sp':('Corte congelante','wave',9),'sk':('Congelamento do solo','spikes',10),'f_sp':('Estrela de gelo','star',4),'f_sk':('Campo congelado','wave',19),'f_ult':('Congelamento absoluto','pillar',24),'sp_ult':('Shikai Hyoketsu: cristais','storm',34),'sk_ult':('Muralha cristalina','storm',32)}}
def spec(slot,form=0):
 slot=ALIASES.get(slot,slot)
 return VARIANTS.get(form,{}).get(slot,TABLE.get(slot,ROWS[0]))
def count(name):
 _,_,slot,form=name.split(':');return spec(slot,int(form))[2]
def pose_at(slot,u,m,form=0):
 from sprites import full,lerp_pose
 _,k,n=spec(slot,form);u=max(0,min(1,u));a=dict(BASE);b=dict(a,lean=-12,arm_f=(-68,135),arm_b=(-24,115),sword_angle=-143.,coat_wind=7.);c=dict(a,lean=25,hip=(4,0),arm_f=(95,90),arm_b=(-39,58),leg_f=(37,1),leg_b=(-32,-15),sword_angle=8.,coat_wind=15.)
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
 if k in ('storm','pillar','spikes','dragon'):b.update(lean=6,arm_f=(50,120),arm_b=(42,120),sword_angle=-20.);c.update(lean=34,hip=(5,9),arm_f=(100,90),arm_b=(78,90),sword_angle=0.)
 if u<1/3:p=lerp_pose(full(a),full(b),smooth(u*6)) if u<1/6 else lerp_pose(full(b),full(c),smooth(u*6-1))
 elif u<2/3:
  p=dict(c);w=math.sin((u*3-1)*math.tau*max(1,n if k not in PROJ else 2));p.update(sword_angle=c['sword_angle']+w*(58 if k in ('rush','dash','cinema','cross') else 18),lean=c['lean']+w*5,arm_f=(c['arm_f'][0]+w*12,c['arm_f'][1]+w*10))
 else:
  q=(u-2/3)*3
  p=dict(c) if k in PROJ and q<.72 else lerp_pose(full(c),full(a),smooth((q-.72)/.28 if k in PROJ else q))
 if slot.startswith('cr'):p.update(hip=(2,10),leg_f=(70,-35),leg_b=(35,-60))
 if slot.startswith('air') or slot=='d_air_hv':p.update(ground=False,leg_f=(48,-32),leg_b=(-30,-45))
 p['hitsugaya_form']=form
 p['ice_power']=.85 if k in PROJ and .15<u<.9 else .22
 if k=='pillar' and .25<u<.78:p.update(lean=-3,arm_f=(10,25),sword_angle=58.)
 if k=='storm' and .25<u<.82:p.update(lean=0,arm_f=(18,35),sword_angle=47.)
 if k=='spin' and .2<u<.8:p['sword_angle']=360*(u-.2)/.6*2-120
 p['coat_wind']=p.get('coat_wind',0)+math.sin(u*math.tau*3)*2
 return full(p)
def build(form=0):
 moves={};poses={}
 for slot in TABLE:
  name,k,n=spec(slot,form)
  air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;combo=slot.startswith('combo');last=slot in ('combo_lp_4','combo_lk_3');level='overhead' if air else 'low' if low else 'mid';gap=6 if n>1 else 0;start=9 if k in ('rush','dash') else 6
  m=AttackData(name,start,(n-1)*gap+5,17 if last else 10,damage=45 if n==1 else 28,hitbox=(-10,85 if not low else 55,125,80 if not low else 54),level=level,hitstun=25,blockstun=14,knockback=30 if combo and not last else 170,block_knockback=10 if n>1 else 38,hitstop=0 if n>1 else 4,rehit=gap,move_vx=1050 if k in ('rush','dash') else 0,move_window=(1,start) if k in ('rush','dash') else None,hover_air=air,spark='heavy' if n>1 or last else 'medium',scaling_floor=.6,cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ())
  if k in PROJ and not combo:
   gap,size,speed=PROJ[k];life=(n-1)*gap+5;start=48 if k=='storm' else 42 if k in ('pillar','storm') and sup else 24 if k in ('spikes','star','pillar','storm') else 12
   pd=ProjectileData(f'hitsugaya_video:{k}:{slot}:{form}',65,speed,size,(48,44),lifetime=life+(90 if speed else 0),power=8 if sup else 4,colors=((240,255,255),(67,193,243)),hitstun=max(26,gap+14),blockstun=16,knockback=0,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,launch=(250,150),knockdown=True,scaling_floor=.60,spark='heavy',level=level)
   m=AttackData(name,start,1,life+36,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m,form) for u in (0,.15,.33,.5,.66,.85,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,i),coat_wind=j,hitsugaya_form=form,sword_angle=25.,ice_power=.2) for i,j in ((0,0),(.7,2),(0,1),(-.6,-1))]
 poses['intro']=[intro_pose(i/3,form) for i in range(4)]
 poses['win']=[dict(BASE,hitsugaya_form=form,sword_angle=65.,arm_f=(30,100))]*2
 rig=dict(hitsugaya_sprite=True,hitsugaya_form=form,skin=(226,193,158),hair=(224,241,248),eye=(46,125,139),torso=(29,34,43),under=(15,19,26),belt=(235,242,246),arm_up=(25,30,40),arm_lo=(226,193,158),glove=None,leg_up=(30,31,43),leg_lo=(27,28,39),boot=(180,190,199),armor=None,aura=(115,220,255),canvas_w=380,scale=1.0)
 ids=('hitsugaya','hitsugaya_bankai','hitsugaya_adulto');names=('Toshiro Hitsugaya','Hitsugaya Bankai','Hitsugaya Adulto')
 return CharacterData(id=ids[form],name=names[form],anime='Bleach',title='Hyorinmaru',accent=(105,216,255),moves=moves,rig=rig,poses=poses,walk_speed=180+form*5,back_speed=145,dash_speed=570+form*25,jump_velocity=475,stand_h=78+form*5,pushbox_w=34)

def intro_pose(u,form=0):
 from sprites import full,lerp_pose
 a=dict(BASE,lean=8,arm_f=(26,45),sword_angle=145.,coat_wind=2.)
 b=dict(BASE,lean=10,arm_f=(42,85),sword_angle=120.,coat_wind=15.) if form==0 else dict(BASE,lean=12,arm_f=(88,92),sword_angle=-10.,coat_wind=15.)
 q=math.sin(math.pi*u)**2
 p=lerp_pose(full(a),full(b),q)
 p.update(hitsugaya_form=form,ice_power=q,coat_wind=5+6*math.sin(u*math.tau*2))
 return p

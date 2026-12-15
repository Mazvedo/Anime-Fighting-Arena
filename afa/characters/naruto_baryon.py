"""Original arcade Baryon kit, based on the supplied reference match."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS, ALIASES
from characters.naruto_six_paths import BASE
from stand_motion import smooth
# name, animation family, number of pulses
ROWS=[('Palma Baryon','jab',1),('Chute relâmpago','kick',1),('Sequência Baryon','rush',8),('Rasengan de chakra','rasengan',4),('Caudas de chakra','tails',4),('Impacto Baryon','burst',8),
('Avanço instantâneo','dash',1),('Chute giratório','spin',1),('Investida de chakra','dashrush',5),('Onda escarlate','wave',1),('Impacto das caudas','tails',5),('Coluna de impacto','pillar',8),
('Palma baixa','jab',1),('Varredura','sweep',1),('Ascensão Baryon','rise',2),('Rasengan rasteiro','rasengan',3),('Caudas rasteiras','tails',4),('Erupção escarlate','pillar',8),
('Palma aérea','jab',1),('Chute aéreo','kick',1),('Sequência aérea','rush',4),('Impacto descendente','slam',2),('Rasengan aéreo','rasengan',4),('Investida aérea','dashrush',5),('Explosão aérea','burst',8),
('Palma diagonal','cross',1),('Chute descendente','kick',1),('Onda diagonal','wave',1),('Caudas descendentes','tails',6),('Queda de chakra','pillar',8),('Projeção de chakra','throw',1),
('Baryon: sequência relâmpago','cinema',11),('Baryon: sequência suprema — 48 acertos','finale',48),('Baryon: descarga total','burst',18),('Sequência relâmpago aérea','cinema',11),('Supremo aéreo — 48 acertos','finale',48),('Descarga aérea','burst',18),
('Palma veloz','jab',1),('Cruzado de chakra','cross',1),('Chute em giro','spin',1),('Impacto final','slam',1),('Chute ascendente','rise',1),('Chute lateral','kick',1),('Giro final','spin',1)]
assert len(ROWS)==len(SLOTS)
TABLE=dict(zip(SLOTS,ROWS))
FX={'rasengan':(6,(88,88),0),'tails':(6,(170,105),0),'wave':(0,(128,75),780),'pillar':(6,(145,230),0),'burst':(5,(190,160),0),'cinema':(5,(240,145),0),'finale':(3,(270,170),0)}
def spec(slot):return TABLE.get(ALIASES.get(slot,slot),ROWS[0])
def pose_at(slot,u,m):
 from sprites import full,lerp_pose
 _,k,n=spec(slot);u=max(0,min(1,u));a=dict(BASE);b=dict(a,lean=-9,arm_f=(28,153),arm_b=(-27,89));c=dict(a,lean=22,arm_f=(95,92),arm_b=(-34,69),leg_f=(38,0),leg_b=(-32,-12))
 if k in ('kick','spin','sweep'):
  b.update(leg_f=(70,-24),lean=-12);c.update(lean=-17,leg_f=(106,91),arm_f=(35,135),arm_b=(-42,60))
  if k=='spin':c.update(leg_b=(106,91),leg_f=(20,-8))
  if k=='sweep':c.update(hip=(0,10),lean=25)
 if k=='cross':c.update(arm_b=(96,90),arm_f=(30,145))
 if k=='rise':b.update(hip=(0,5));c.update(lean=-12,arm_f=(140,166),leg_f=(45,-18))
 if k=='slam':b.update(arm_f=(145,165));c.update(lean=38,hip=(3,8),arm_f=(42,20))
 if k in ('dash','dashrush'):b.update(lean=36,arm_f=(-42,30),leg_f=(55,-28),leg_b=(-45,-18));c.update(lean=34)
 if k=='rasengan':b.update(arm_f=(44,140),arm_b=(65,145));c.update(lean=15,arm_f=(95,90),arm_b=(38,120))
 if k=='tails':b.update(arm_f=(25,140),arm_b=(-20,100));c.update(lean=-8,arm_f=(75,145),arm_b=(52,140))
 if k in ('pillar','burst'):b.update(arm_f=(57,140),arm_b=(66,145));c.update(lean=-4,arm_f=(135,165),arm_b=(120,160))
 if k in ('cinema','finale'):b.update(lean=-4,arm_f=(42,152),arm_b=(55,142));c.update(lean=30,arm_f=(96,90),arm_b=(30,135))
 t=u*m.total;start=max(1,m.startup);end=max(start+1,m.total-m.recovery)
 if m.projectile:end=max(end,start+m.projectile.lifetime)
 if t<start:p=lerp_pose(full(a),full(b),smooth(min(1,t/start*2))) if t<start*.5 else lerp_pose(full(b),full(c),smooth((t-start*.5)/(start*.5)))
 elif t<end:
  p=dict(c);w=math.sin((t-start)*math.tau/max(3,m.rehit or (m.projectile.rehit if m.projectile else 5) or 5))
  if k in ('rush','dashrush','cinema','finale'):
   q=int((t-start)/max(3,m.rehit or (m.projectile.rehit if m.projectile else 5) or 5));p.update(lean=24+5*w,arm_f=(95,90) if q%2==0 else (32,145),arm_b=(32,145) if q%2==0 else (95,90),leg_f=(36+18*w,-4),leg_b=(-30-12*w,-12))
   if k=='finale' and t>end-12:p.update(lean=34,arm_f=(48,25),hip=(3,6))
  else:p['lean']+=w*1.3
 else:p=lerp_pose(full(c),full(a),smooth((t-end)/max(1,m.total-end)))
 if slot.startswith('cr_'):p.update(hip=(0,9),leg_f=(65,-35),leg_b=(35,-60))
 if slot.startswith('air_') or slot=='d_air_hv':p.update(ground=False,leg_f=(45,-28),leg_b=(-27,-40))
 p.update(baryon_phase=t,baryon_kind=k,baryon_power=max(0,min(1,u*8,(1-u)*8)))
 return full(p)
def build():
 from characters.naruto import build as original
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  sup='ult' in slot;air=slot.startswith('air');low=slot.startswith('cr_') or k=='sweep';combo=slot.startswith('combo');gap=4 if n>1 else 0;start=5 if not sup else 9;reach=104 if k in ('rush','dashrush') else 90
  m=AttackData(name,start,(n-1)*gap+4,9 if not sup else 15,damage=64 if n==1 else 40,hitbox=(-8,38 if low else 77,reach,50 if low else 75),level='overhead' if air else 'low' if low else 'mid',hitstun=24,blockstun=13,knockback=10 if n>1 or combo else 175,block_knockback=8,hitstop=0 if n>1 else 3,rehit=gap,move_vx=1050 if k in ('dash','dashrush') else 0,move_window=(0,start) if k in ('dash','dashrush') else None,hover_air=air,spark='heavy',scaling_floor=.65,cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k in FX:
   gap,size,speed=FX[k];life=n*gap if n>1 else 70;start=28 if sup else 10
   pd=ProjectileData(f'baryon:{k}:{slot}',65,speed,size,(60,49),lifetime=life,colors=((255,249,225),(255,58,43)),power=9 if sup else 5,level='overhead' if air else 'mid',hitstun=24,blockstun=13,knockback=0 if n>1 else 180,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,scaling_floor=.65,spark='ultimate' if sup else 'heavy')
   m=AttackData(name,start,1,life+12 if not speed else 15,projectile=pd,projectile_frame=start,hover_air=air,spark='heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.16,.33,.5,.67,.84,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,.5*math.sin(i*math.tau/12)),baryon_phase=i*4) for i in range(12)];poses['intro']=[dict(BASE,arm_f=(70,145)),dict(BASE)];poses['win']=[dict(BASE,arm_f=(38,140)),dict(BASE)]
 rig=dict(original().rig);rig.update(baryon_sprite=True,canvas_w=320,scale=1.07,hair=(255,226,87),eye=(235,71,48),aura=(255,65,48))
 return CharacterData(id='naruto_baryon',name='Naruto (Baryon)',anime='Naruto',title='Modo Baryon',accent=(255,65,48),rig=rig,moves=moves,poses=poses,stand_h=84,crouch_h=48,air_h=60,pushbox_w=34,walk_speed=305,back_speed=238,dash_speed=960,jump_velocity=600)

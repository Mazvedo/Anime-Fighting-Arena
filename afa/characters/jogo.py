"""Jogo: original arcade moves and poses inspired by the supplied showcase."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS, ALIASES
BASE=dict(lean=3,hip=(0,0),head=(1,0),arm_f=(18,135),arm_b=(-12,110),leg_f=(24,-9),leg_b=(-24,-11),ground=True)
ROWS=[('Toque incandescente', 'jab', 1), ('Chute de cinzas', 'kick', 1), ('Rajada amaldiçoada', 'rush', 4), ('Bola de fogo', 'orb', 1), ('Vulcão rasteiro', 'groundfire', 5), ('Erupção vulcânica', 'pillar', 14), ('Investida veloz', 'dash', 1), ('Chute giratório', 'spin', 1), ('Gancho de fogo', 'rise', 3), ('Disparo vulcânico', 'orb', 1), ('Insetos de brasa', 'insects', 6), ('Mar de fogo', 'wave', 16), ('Palma baixa', 'jab', 1), ('Rasteira de cinzas', 'sweep', 1), ('Impacto ascendente', 'rise', 3), ('Trilha de magma', 'groundfire', 5), ('Vulcão de pedra', 'volcano', 8), ('Grande erupção', 'inferno', 16), ('Palma aérea', 'jab', 1), ('Chute aéreo', 'kick', 1), ('Impacto aéreo', 'drop', 2), ('Mergulho incandescente', 'drop', 3), ('Esfera aérea', 'orb', 1), ('Insetos explosivos', 'insects', 6), ('Chuva de fogo', 'wave', 12), ('Palma diagonal', 'cross', 1), ('Chute descendente', 'kick', 1), ('Disparo diagonal', 'orb', 1), ('Pilar de magma', 'pillar', 7), ('Erupção aérea', 'wall', 13), ('Projeção', 'throw', 1), ('Técnica Máxima: Meteoro', 'meteor', 24), ('Expansão: Caixão da Montanha de Ferro', 'domain', 28), ('Inferno vulcânico', 'inferno', 20), ('Meteoro aéreo', 'meteor', 24), ('Domínio vulcânico aéreo', 'domain', 28), ('Inferno aéreo', 'inferno', 20), ('Palma rápida', 'jab', 1), ('Cruzado de brasa', 'cross', 1), ('Ascensão', 'rise', 1), ('Impacto incandescente', 'dash', 1), ('Chute de cinzas', 'kick', 1), ('Giro de fogo', 'spin', 1), ('Impacto final', 'drop', 1)]
assert len(ROWS)==len(SLOTS)
TABLE=dict(zip(SLOTS,ROWS))
PROJ={'orb':(65,65,45,55),'insects':(160,88,100,54),'groundfire':(230,55,120,25),'volcano':(126,180,120,85),'pillar':(180,255,90,118),'wave':(320,145,160,65),'wall':(270,240,135,105),'inferno':(330,260,155,120),'meteor':(360,300,175,145),'domain':(590,300,180,145)}
def spec(slot):return TABLE.get(ALIASES.get(slot,slot),ROWS[0])
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def intro_pose(u):
 from sprites import full,lerp_pose
 a=dict(BASE,arm_f=(58,125),arm_b=(54,145),lean=-4);b=dict(BASE,arm_f=(32,20),arm_b=(-24,15),lean=0)
 p=lerp_pose(full(a),full(b),ease(u/.55)) if u<.55 else lerp_pose(full(b),full(BASE),ease((u-.55)/.45));p['jogo_phase']=u*math.tau*3;p['jogo_heat']=.4+math.sin(math.pi*u)*.8;return p

def pose_at(slot,u,m):
 from sprites import full,lerp_pose
 _,k,n=spec(slot);u=max(0,min(1,u));a=dict(BASE);b=dict(a,lean=-12,arm_f=(-34,20),arm_b=(35,140));c=dict(a,lean=18,arm_f=(94,90),arm_b=(-28,30),leg_f=(38,-8),leg_b=(-35,-14))
 if k=='cross':c.update(arm_b=(95,90),arm_f=(20,135))
 if k in ('kick','spin','sweep','drop'):
  b.update(lean=-10,leg_f=(65,-36));c.update(lean=-14,leg_f=(103,91),arm_f=(25,125),arm_b=(-36,75))
  if k=='spin':c.update(leg_f=(20,-15),leg_b=(105,89),lean=-18)
  if k=='sweep':c.update(hip=(0,9),leg_f=(96,83),leg_b=(42,-65),lean=18)
  if k=='drop':c.update(lean=28,leg_f=(42,-46),arm_f=(62,28),arm_b=(45,25))
 if k=='rise':b.update(hip=(0,6),arm_f=(-30,12));c.update(lean=-15,arm_f=(150,164),leg_f=(56,-20))
 if k in ('dash','rush','jetdash'):b.update(lean=33,arm_f=(-35,15),arm_b=(-44,25),leg_f=(47,-24),leg_b=(-40,-20));c.update(lean=25)
 if k in ('orb','insects'):b.update(arm_f=(70,150),arm_b=(18,130));c.update(lean=10,arm_f=(93,90),arm_b=(74,105) if k=='spider' else (-16,18))
 if k=='jet':b.update(arm_f=(40,142),arm_b=(-24,28));c.update(lean=20,arm_f=(91,90))
 if k in ('pillar','groundfire','inferno','volcano'):b.update(arm_f=(70,155),arm_b=(50,135),hip=(0,6));c.update(lean=-6 if k!='groundfire' else 24,arm_f=(145,164) if k!='groundfire' else (50,30),arm_b=(116,155) if k=='inferno' else (-20,25))
 if k in ('wave','wall'):b.update(arm_f=(-50,-20),arm_b=(55,145));c.update(arm_f=(118,145),arm_b=(81,100),lean=8)
 if k in ('meteor','domain'):b.update(lean=-12,arm_f=(45,140),arm_b=(56,155));c.update(lean=5,arm_f=(96,92) if k=='meteor' else (118,141),arm_b=(86,90) if k=='meteor' else (105,130),leg_f=(33,-5),leg_b=(-38,-10))
 if u<.16:p=lerp_pose(full(a),full(b),ease(u/.16))
 elif u<1/3:p=lerp_pose(full(b),full(c),ease((u-.16)/(1/3-.16)))
 elif u<.84:
  p=full(c);w=math.sin(u*math.tau*min(n,10));p['lean']+=w*2
  if k=='rush':p.update(arm_f=(96,90) if w>0 else (30,140),arm_b=(-24,28) if w>0 else (96,90))
 else:p=lerp_pose(full(c),full(a),ease((u-.84)/.16))
 if slot.startswith('cr'):p.update(hip=(0,8),leg_f=(66,-35),leg_b=(34,-60))
 if slot.startswith('air'):p.update(ground=False,leg_f=p['leg_f'] if k in ('kick','drop') else (48,-30),leg_b=(-28,-40))
 p['jogo_phase']=u*math.tau*4;p['jogo_heat']=max(0,math.sin(math.pi*u))*(1.0 if k in PROJ else .35);return full(p)

def run_poses():
 from sprites import full
 return [full(dict(BASE,lean=29,arm_f=(-32+25*math.sin(i*math.tau/12),35),arm_b=(-32-25*math.sin(i*math.tau/12),30),leg_f=(50*math.sin(i*math.tau/12),-12+22*math.cos(i*math.tau/12)),leg_b=(-50*math.sin(i*math.tau/12),-12-22*math.cos(i*math.tau/12)),hip=(0,1.4*math.sin(i*math.tau/6)),jogo_phase=i*math.tau/12)) for i in range(12)]

def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith(('cr','air_d')) or k=='sweep';sup='ult' in slot;combo=slot.startswith('combo');level='overhead' if air else 'low' if low else 'mid';gap=5 if n>1 else 0;start=7 if not sup else 19;moving=k in ('dash','rush');reach=110 if moving else 89
  m=AttackData(name,start,(n-1)*gap+4,14,damage=53 if n==1 else 34,hitbox=(-8,52 if low else 82,reach,52 if low else 78),level=level,hitstun=24,blockstun=14,knockback=0 if n>1 or combo else 130,block_knockback=5 if n>1 else 28,hitstop=0 if n>1 else 4,rehit=gap,move_vx=730 if moving else 0,move_window=(0,start+2) if moving else None,hover_air=air,scaling_floor=.6,spark='heavy',cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k=='throw':m=AttackData(name,5,2,35,damage=125,is_throw=True,throw_range=46,throw_release=16,launch=(230,210),spark='heavy')
  if k in PROJ:
   w,h,offset,height=PROJ[k];gap=4 if n>=20 else 6;life=85 if k=='orb' else (n-1)*gap+12;start=48 if k=='domain' else 33 if k=='meteor' else 25 if sup else 17
   colors=((255,250,179),(255,107,16))
   pd=ProjectileData(f'jogo:{k}:{slot}',64 if sup else 55,410 if k=='orb' else 0,(w,h),(offset,height),lifetime=life,power=8 if sup else 4,colors=colors,level=level,hitstun=gap+22,blockstun=15,knockback=0,block_knockback=0,hitstop=0,rehit=0 if k=='orb' else gap,scaling_floor=.58,spark='ultimate' if sup else 'heavy',shake=.18 if sup else .07)
   m=AttackData(name,start,1,life+18,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy',move_vx=850 if k=='jetdash' and not air else 0,move_window=(0,start-1) if k=='jetdash' and not air else None)
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.16,1/3,.48,.64,.84,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,.5*math.sin(i*math.tau/8)),jogo_phase=i*math.tau/8) for i in range(8)];poses['intro']=[intro_pose(i/12) for i in range(13)];poses['win']=[intro_pose(.06)]
 rig=dict(jogo_sprite=True,skin=(202,216,219),hair=(100,64,43),eye=(144,39,45),torso=(42,43,58),under=(31,32,44),belt=(42,43,58),arm_up=(180,195,201),arm_lo=(202,216,219),glove=(202,216,219),leg_up=(42,43,58),leg_lo=(48,35,30),boot=(67,45,34),armor=(198,200,108),aura=(255,112,20),scale=1.01,canvas_w=240)
 return CharacterData(id='jogo',name='Jogo',anime='Jujutsu Kaisen',title='Maldição do Vulcão',accent=rig['aura'],rig=rig,moves=moves,poses=poses,walk_speed=194,back_speed=152,dash_speed=750,jump_velocity=520,stand_h=83,crouch_h=50,air_h=65,pushbox_w=35)

"""Fumikage Tokoyami — original arcade choreography inspired by reference footage."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS, ALIASES
BASE=dict(lean=1,hip=(0,0),head=(0,0),arm_f=(5,25),arm_b=(-6,18),leg_f=(9,-5),leg_b=(-12,-5),ground=True,open_hand=1)
ROWS=[('Garra rápida','jab',1),('Chute sob a capa','kick',1),('Dark Shadow: sequência','rush',5),('Dark Shadow: extensão','wave',4),('Dark Shadow: espiral','ground',6),('Dark Shadow gigante','quake',10),('Garra em avanço','dash',1),('Giro da capa','spin',1),('Garra ascendente','rise',1),('Dark Shadow: investida','dash_decay',6),('Dark Shadow: captura','rock',6),('Ragnarok: avanço','void',12),('Garra baixa','jab',1),('Rasteira da sombra','sweep',1),('Sombra ascendente','rise',1),('Dark Shadow rasteiro','ground',5),('Dark Shadow: círculo','rock',6),('Abismo de sombras','quake',10),('Garra aérea','jab',1),('Chute aéreo','kick',1),('Sombra ascendente aérea','rise',1),('Mergulho sombrio','drop',1),('Dark Shadow aéreo','wave',4),('Espiral aérea','rock',6),('Ragnarok aéreo','quake',10),('Garra descendente','jab',1),('Chute descendente','kick',1),('Sombra descendente','ground',5),('Extensão diagonal','wave',4),('Abismo aéreo','void',12),('Abraço da sombra','throw',1),('Dark Shadow: Black Ankh','cinema',20),('Ragnarok: sombra colossal','void',20),('Tempestade de sombras','cataclysm',12),('Black Ankh aéreo','cinema',20),('Ragnarok aéreo colossal','void',20),('Tempestade aérea','cataclysm',12),('Garra frontal','jab',1),('Garra alternada','cross',1),('Chute rápido','kick',1),('Dark Shadow: impacto','decay_end',1),('Rasteira','sweep',1),('Giro da sombra','spin',1),('Garra ascendente','rise',1)]
assert len(ROWS)==len(SLOTS)
TABLE=dict(zip(SLOTS,ROWS))
PROJ={'ground':(190,80,90,40,0),'rock':(165,125,95,60,0),'wave':(155,90,78,47,0),'quake':(320,210,130,95,0),'void':(430,250,175,110,0),'cataclysm':(360,190,150,85,0),'cinema':(260,160,110,75,0)}
def spec(slot):return TABLE.get(ALIASES.get(slot,slot),ROWS[0])
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def intro_pose(u):
 from sprites import full,lerp_pose
 a=dict(BASE,lean=12,head=(-1,3),arm_f=(5,25),arm_b=(-8,10));b=dict(BASE,lean=-8,head=(0,-2),arm_f=(65,125),arm_b=(-30,35));p=lerp_pose(full(a),full(b),ease(u*2)) if u<.5 else lerp_pose(full(b),full(BASE),ease(u*2-1));p['tokoyami_phase']=u*math.tau;return p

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
 if k in ('wave','void'):b.update(lean=-13,arm_f=(40,135),arm_b=(55,150));c.update(lean=12,arm_f=(96,90),arm_b=(84,92),leg_f=(34,-9),leg_b=(-36,-12))
 if u<.18:p=lerp_pose(full(a),full(b),ease(u/.18))
 elif u<.34:p=lerp_pose(full(b),full(c),ease((u-.18)/.16))
 elif u<.82:
  p=full(c);w=math.sin(u*math.tau*min(n,12));p['lean']+=w*3
  if k in ('rush','cinema'):p.update(arm_f=(98,90) if w>0 else (30,145),arm_b=(32,125) if w>0 else (96,90))
  if k in ('decay','dash_decay'):p.update(arm_f=(94+w*5,90+w*8))
 else:p=lerp_pose(full(c),full(a),ease((u-.82)/.18))
 if slot.startswith('cr') and k not in ('ground','rock','quake','cataclysm','sweep'):p.update(hip=(0,8),leg_f=(66,-34),leg_b=(38,-59))
 if slot.startswith('air'):p.update(ground=False,leg_f=p['leg_f'] if k in ('kick','spin','drop') else (53,-35),leg_b=(-29,-44))
 p['tokoyami_phase']=u*math.tau*3;p['shadow_action']=k if .24<u<.85 else '';p['shadow_amount']=max(0,min(1,(u-.16)*8,(.94-u)*8));p['open_hand']=0 if k in ('jab','cross','rush') else 1;return full(p)

def run_poses():
 from sprites import full
 return [full(dict(BASE,lean=34,arm_f=(-36+35*math.sin(i*math.tau/12),32),arm_b=(-36-35*math.sin(i*math.tau/12),30),leg_f=(58*math.sin(i*math.tau/12),-25+28*math.cos(i*math.tau/12)),leg_b=(-58*math.sin(i*math.tau/12),-25-28*math.cos(i*math.tau/12)),hip=(0,1.5*math.sin(i*math.tau/6)),tokoyami_phase=i*math.tau/12)) for i in range(12)]

def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');sup='ult' in slot;combo=slot.startswith('combo');low=slot.startswith(('cr','air_d')) or k in ('sweep','ground');level='overhead' if air else 'low' if low else 'mid';gap=4 if n>=10 else 6 if n>1 else 0;start=7 if not sup else 25;moving=k in ('dash','dash_decay','rush','cinema');reach=110 if moving else 87
  launch=(125,310) if k=='rise' else (180,-240) if k=='drop' else (140,180) if k=='sweep' else None
  m=AttackData(name,start,(n-1)*gap+4,20 if not sup else 40,damage=52 if n==1 else 40 if sup else 30,hitbox=(-12,52 if low else 82,reach,52 if low else 88),level=level,hitstun=gap+25,blockstun=15,knockback=0 if n>1 or combo else 120,block_knockback=0 if n>1 else 25,hitstop=0 if n>1 else 4,rehit=gap,move_vx=710 if moving and not air else 0,move_window=(0,start+2) if moving and not air else None,hover_air=air,launch=launch,knockdown=k in ('drop','sweep'),scaling_floor=.55,spark='ultimate' if sup else 'heavy',shake=.3 if sup else .08,cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k=='throw':m=AttackData(name,5,2,35,damage=125,is_throw=True,throw_range=48,throw_release=18,launch=(180,260),spark='heavy')
  if k in PROJ:
   w,h,off,height,speed=PROJ[k];gap=5 if n>=10 else 8;life=(n-1)*gap+3 if not speed else 75;start=32 if sup else 17
   pd=ProjectileData(f'tokoyami:{k}:{slot}',58 if sup else 53,speed,(w,h),(off,height),lifetime=life,power=7 if sup else 3,colors=((236,225,255),(85,54,150)),level=level,hitstun=gap+22,blockstun=15,knockback=0,block_knockback=0,hitstop=0,rehit=gap,scaling_floor=.6,spark='ultimate' if sup else 'heavy',shake=.22 if sup else .1)
   m=AttackData(name,start,1,life+17 if not speed else 26,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.18,.34,.43,.52,.62,.73,.82,1)]
  if k in ('cinema','decay','rush','dash_decay'):poses[slot]=[pose_at(slot,i/23,m) for i in range(24)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,.5*math.sin(i*math.tau/8)),tokoyami_phase=i*math.tau/8) for i in range(8)];poses['intro']=[intro_pose(i/12) for i in range(13)];poses['win']=[dict(BASE,lean=-5,arm_f=(55,130),tokoyami_phase=1)]
 rig=dict(tokoyami_sprite=True,skin=(20,21,33),hair=(19,20,29),eye=(181,58,50),torso=(20,21,33),under=(43,43,65),belt=(23,25,35),arm_up=(20,21,33),arm_lo=(13,14,24),glove=(36,37,48),leg_up=(30,34,48),leg_lo=(30,34,48),boot=(20,23,28),aura=(106,75,170),scale=1.0,canvas_w=300)
 return CharacterData(id='tokoyami',name='Fumikage Tokoyami',anime='My Hero Academia',title='Dark Shadow',accent=rig['aura'],rig=rig,moves=moves,poses=poses,walk_speed=170,back_speed=135,dash_speed=610,jump_velocity=525,stand_h=90,crouch_h=51,air_h=66,pushbox_w=36)

"""Nikola Tesla — original arcade adaptation of the supplied video."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS,ALIASES
BASE=dict(lean=1,hip=(0,0),head=(0,0),arm_f=(26,8),arm_b=(-30,-10),leg_f=(16,-7),leg_b=(-17,-8),ground=True)
ROWS=[('Punho de plasma','jab',1),('Chute da armadura','kick',1),('Plasma Pulse Punch: sequência','rush',3),('Plasma Pulse Punch','pulse',3),('Aceleração elétrica','charge',5),('Plasma Pulse: descarga','burst',14),('Impulso frontal','dash',1),('Chute propulsado','kick',1),('Punho ascendente','rise',3),('Tesla Step','step',5),('Plasma Pulse: avanço','charge',8),('Explosão de plasma','burst',24),('Punho baixo','jab',1),('Varredura','sweep',1),('Impulso ascendente','rise',2),('Pulso rasteiro','pulse',3),('Descarga circular','burst',8),('Pilar de plasma','pillar',14),('Punho aéreo','jab',1),('Chute aéreo','kick',1),('Punho propulsado','rush',3),('Impacto descendente','drop',3),('Pulso aéreo','pulse',3),('Aceleração aérea','charge',5),('Explosão aérea','burst',14),('Punho diagonal','cross',1),('Chute diagonal','kick',1),('Pulso diagonal','pulse',5),('Passo diagonal','step',8),('Pilar aéreo','pillar',12),('Projeção da armadura','throw',1),('Gematria Zone: Plasma Pulse Punch','grid',192),('Tesla Warp: pulso duplo','warp',32),('Plasma Pulse Punch: descarga máxima','finale',48),('Gematria Zone aérea','grid',192),('Tesla Warp aéreo','warp',32),('Descarga máxima aérea','finale',48),('Punho direto','jab',1),('Cruzado de plasma','cross',1),('Punho ascendente','rise',1),('Plasma Pulse final','dash',1),('Chute frontal','kick',1),('Chute em giro','spin',1),('Impacto propulsado','drop',1)]
TABLE=dict(zip(SLOTS,ROWS));assert len(TABLE)==len(SLOTS)
PROJ={'pulse':(120,94,65,57),'charge':(180,110,95,55),'step':(180,130,90,60),'burst':(230,180,115,75),'pillar':(135,270,70,125),'grid':(220,190,110,85),'warp':(180,160,90,70),'finale':(240,210,120,95)}
def spec(slot):return TABLE.get(ALIASES.get(slot,slot),ROWS[0])
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def pose_at(slot,u,m):
 from sprites import full,lerp_pose
 _,k,n=spec(slot);a=dict(BASE);b=dict(a,lean=-9,arm_f=(35,145),arm_b=(-25,70));c=dict(a,lean=24,arm_f=(94,90),arm_b=(-35,45),leg_f=(34,-12),leg_b=(-32,-15))
 if k in ('kick','spin','sweep','drop'):
  b.update(lean=-12,leg_f=(65,-43));c.update(lean=-14,leg_f=(105,92),arm_f=(30,125),arm_b=(-30,60))
  if k=='sweep':c.update(hip=(0,12),leg_b=(30,-55),lean=22)
  if k=='drop':c.update(lean=30,leg_f=(40,-38),leg_b=(-36,-20),arm_f=(55,35))
  if k=='spin':c.update(leg_f=(22,-12),leg_b=(105,90))
 if k=='rise':c.update(lean=-12,arm_f=(142,163),leg_f=(54,-24))
 if k=='cross':c.update(arm_f=(30,145),arm_b=(96,90))
 if k in ('dash','charge','step','warp'):b.update(lean=30,arm_f=(23,145),leg_f=(48,-22),leg_b=(-43,-18));c.update(lean=27,leg_f=(43,-24),leg_b=(-39,-18))
 if k in ('burst','pillar','finale','grid'):b.update(lean=-5,arm_f=(65,140),arm_b=(-60,-130));c.update(lean=0,arm_f=(80,90),arm_b=(-76,-90),leg_f=(20,-18),leg_b=(-20,12))
 if u<.16:p=lerp_pose(full(a),full(b),ease(u/.16))
 elif u<1/3:p=lerp_pose(full(b),full(c),ease((u-.16)/(1/3-.16)))
 elif u<.84:
  p=full(c);wave=math.sin((u-1/3)*math.tau*max(1,min(n,48)))
  if k in ('rush','grid','warp','finale','charge','step'):
   p.update(lean=16+wave*11,arm_f=(94,90) if wave>0 else (25,140),arm_b=(-20,65) if wave>0 else (93,90),leg_f=(30+wave*13,-13),leg_b=(-30-wave*9,-15))
  else:p['lean']+=wave*2
 else:p=lerp_pose(full(c),full(a),ease((u-.84)/.16))
 if slot.startswith('cr'):p.update(hip=(0,11),leg_b=(35,-58))
 if slot.startswith('air'):p.update(ground=False,leg_b=(-35,-28))
 p['tesla_phase']=u*math.tau*4;p['tesla_power']=math.sin(math.pi*u)**.7
 return full(p)
def intro_pose(u):
 from sprites import full,lerp_pose
 p=lerp_pose(full(dict(BASE,arm_f=(135,145),arm_b=(-125,-150))),full(BASE),ease(u));p['tesla_phase']=u*math.tau;p['tesla_power']=math.sin(math.pi*u);return p
def run_poses():
 from sprites import full
 return [full(dict(BASE,lean=19,hip=(0,-1),arm_f=(35,125),arm_b=(-25,65),leg_f=(28+12*math.sin(i*math.tau/12),-16),leg_b=(-30,-12),tesla_phase=i*math.tau/12,tesla_power=.6)) for i in range(12)]
def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith('cr');sup='ult' in slot;combo=slot.startswith('combo');gap=5 if n>1 else 0;start=7;moving=k=='dash';level='overhead' if air else 'low' if low else 'mid'
  m=AttackData(name,start,(n-1)*gap+4,12,damage=55 if n==1 else 32,hitbox=(-6,46 if low else 77,100,48 if low else 74),level=level,hitstun=26,blockstun=13,knockback=0 if n>1 or combo else 140,block_knockback=5 if n>1 else 25,hitstop=0 if n>1 else 4,rehit=gap,move_vx=790 if moving else 0,move_window=(0,start+2) if moving else None,hover_air=air,scaling_floor=.6,spark='heavy',cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k=='throw':m=AttackData(name,5,2,35,damage=125,is_throw=True,throw_range=46,throw_release=16,launch=(230,210),spark='heavy')
  if k in PROJ:
   w,h,ox,oy=PROJ[k];gap=2 if k=='grid' else 4 if n>=20 else 6;life=(n-1)*gap+3;start=30 if sup else 15
   pd=ProjectileData(f'tesla:{k}:{slot}',10 if k=='grid' else 26 if n>=20 else 52,0,(w,h),(ox,oy),lifetime=life,power=8 if sup else 4,colors=((225,255,255),(70,242,255)),level=level,hitstun=gap+24,blockstun=14,knockback=0,block_knockback=0,hitstop=0,rehit=gap,scaling_floor=.58,spark='ultimate' if sup else 'heavy',shake=.10 if sup else .05)
   m=AttackData(name,start,1,life+16,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy',move_vx=930 if k in ('charge','step') and not air else 0,move_window=(0,start-1) if k in ('charge','step') and not air else None)
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.16,1/3,.48,.64,.84,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,tesla_phase=i*math.tau/8,tesla_power=0.) for i in range(8)];poses['intro']=[intro_pose(i/12) for i in range(13)];poses['win']=[intro_pose(1)]
 rig=dict(tesla_sprite=True,skin=(230,189,151),hair=(109,66,51),eye=(70,112,132),torso=(211,132,42),under=(35,48,93),belt=(154,85,30),arm_up=(221,155,48),arm_lo=(194,122,36),glove=(39,65,134),leg_up=(196,133,45),leg_lo=(38,61,123),boot=(205,155,48),armor=(245,194,80),aura=(76,244,255),scale=1.16,canvas_w=260)
 return CharacterData(id='nikola_tesla',name='Nikola Tesla',anime='Record of Ragnarok',title='Super Automaton β',accent=rig['aura'],rig=rig,moves=moves,poses=poses,walk_speed=245,back_speed=190,dash_speed=850,dash_frames=13,backdash_speed=680,backdash_frames=12,jump_velocity=510,jump_forward=265,jump_back=220,stand_h=98,crouch_h=58,air_h=72,pushbox_w=39)

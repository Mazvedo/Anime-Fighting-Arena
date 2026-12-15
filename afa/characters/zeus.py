"""Zeus: muscular god and compressed Adamas form. Original arcade animation."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS, ALIASES
BASE=dict(lean=9,hip=(0,2),head=(1,3),arm_f=(37,125),arm_b=(-31,98),leg_f=(24,-9),leg_b=(-27,-9),ground=True)
NORMAL=[('Punho divino','jab',1),('Chute do trovão','kick',1),('Meteor Jab','rush',8),('Relâmpago divino','lightning',5),('Coluna esmeralda','pillar',6),('Punho que supera o tempo','time',12),('Avanço divino','dash',1),('Chute em giro','spin',1),('Elevação divina','rise',3),('Tempestade violeta','lightning',8),('Onda de impacto','wave',5),('Meteoros divinos','rush',24),('Impacto baixo','low',1),('Varredura divina','sweep',1),('Elevação do Olimpo','rise',2),('Trovão rasteiro','lightning',4),('Coluna do Olimpo','pillar',8),('Impacto celestial','burst',12),('Punho aéreo','jab',1),('Chute aéreo','kick',1),('Impacto aéreo','drop',2),('Queda celestial','drop',3),('Relâmpago aéreo','lightning',5),('Onda aérea','wave',5),('Meteor Jab aéreo','rush',15),('Punho descendente','cross',1),('Chute diagonal','spin',1),('Trovão diagonal','lightning',5),('Coluna diagonal','pillar',6),('Explosão aérea','burst',12),('Projeção divina','throw',1),('Meteor Jab máximo','rush',37),('Fulgor do tempo','time',20),('Adamas: transformação','burst',10),('Meteoros aéreos','rush',37),('Fulgor aéreo','time',20),('Explosão do Olimpo','burst',10),('Punho relâmpago','jab',1),('Chute alternado','kick',1),('Punho cruzado','cross',1),('Elevação divina','rise',1),('Giro do Olimpo','spin',1),('Impacto duplo','drop',1),('Punho ascendente','rise',1)]
ADAMAS=[('Punho Adamas','cross',1),('Chute divino','spin',1),('True God Right','rush',12),('True God Left','redrush',8),('Avanço Adamas','dash',4),('Punho além do tempo','time',20),('Passo instantâneo','dash',1),('Chute ascendente','rise',1),('Pulso divino','burst',4),('God Right: avanço','redrush',10),('Descarga azul','blue',8),('God Left: sequência','rush',33),('Punho rasteiro','low',1),('Varredura Adamas','sweep',1),('Elevação Adamas','rise',3),('Pulso vermelho','burst',6),('Coluna de energia','blue',8),('Impacto Adamas','redrush',15),('Punho aéreo Adamas','cross',1),('Chute aéreo Adamas','kick',1),('Queda divina','drop',3),('Impacto descendente','drop',4),('Descarga aérea','blue',6),('Onda rubra','wave',6),('Punhos celestiais','redrush',20),('Punho diagonal','jab',1),('Chute diagonal','spin',1),('Avanço aéreo','dash',5),('Pulso celeste','burst',10),('Ruptura celeste','blue',12),('Projeção Adamas','throw',1),('True God: tempestade de punhos','redrush',132),('Adamas: clarão divino','blue',33),('Punho que supera o tempo: final','time',24),('Tempestade aérea','redrush',72),('Clarão aéreo','blue',33),('Tempo divino aéreo','time',24),('True God Left','cross',1),('Passo divino','dash',1),('True God Right','jab',1),('Chute ascendente','rise',1),('Impacto Adamas','drop',1),('Chute giratório','spin',1),('Elevação final','rise',1)]
TABLE=[dict(zip(SLOTS,r)) for r in (NORMAL,ADAMAS)]
assert all(len(t)==len(SLOTS) for t in TABLE)
ENERGY={'lightning','pillar','wave','burst','time','blue','rush','redrush'}
def spec(slot,form=0):return TABLE[int(bool(form))].get(ALIASES.get(slot,slot),NORMAL[0])
def pose_at(slot,u,m=None,form=0):
 from sprites import full,lerp_pose
 _,k,n=spec(slot,form);a=dict(BASE,lean=1 if form else 13,head=(0,-1 if form else 4));b=dict(a,lean=-13,arm_f=(22,155),arm_b=(-42,90));c=dict(a,lean=23,arm_f=(95,90),arm_b=(25,145),leg_f=(35,-8),leg_b=(-34,-10))
 if k=='cross':c.update(arm_f=(25,140),arm_b=(95,90))
 if k in ('kick','spin','sweep'):b.update(leg_f=(65,-30));c.update(lean=-15,leg_f=(105,90),arm_f=(35,130),arm_b=(-40,70))
 if k=='spin':c.update(leg_b=(108,88),leg_f=(14,-5))
 if k=='sweep':c.update(hip=(0,10),lean=30,leg_f=(92,76))
 if k=='rise':c.update(lean=-7,arm_f=(140,155),leg_f=(55,-18))
 if k in ('drop','low'):c.update(lean=31,hip=(0,8),arm_f=(60,45),arm_b=(43,90))
 if k in ('pillar','lightning'):c.update(lean=-5,arm_f=(135,160),arm_b=(22,115))
 if k in ('burst','blue','wave'):b.update(arm_f=(55,155),arm_b=(55,145));c.update(arm_f=(90,90),arm_b=(84,96))
 if k=='time':b.update(lean=-18,arm_f=(-40,80));c.update(lean=28,arm_f=(96,88),stretch_f=1.12)
 if k=='dash':c.update(lean=32,arm_f=(85,90),leg_b=(-40,-20))
 if u<.17:p=lerp_pose(full(a),full(b),u/.17)
 elif u<.34:p=lerp_pose(full(b),full(c),(u-.17)/.17)
 elif u<.83:
  p=full(c)
  if k in ('rush','redrush'):
   z=math.sin((u-.34)*math.tau*min(n,18));p.update(arm_f=(65+z*30,125-z*35),arm_b=(65-z*30,125+z*35),lean=20+z*5)
 else:p=lerp_pose(full(c),full(a),(u-.83)/.17)
 if slot.startswith('cr'):p.update(hip=(0,9),leg_b=(35,-55))
 if slot.startswith('air'):p.update(ground=False,leg_b=(-30,-27))
 p['zeus_phase']=u*math.tau*3
 return p
def build(form=0):
 form=int(bool(form));moves={};poses={};base=dict(BASE,lean=1 if form else 13,head=(0,-1 if form else 4))
 for slot,(name,k,n) in TABLE[form].items():
  sup='ult' in slot;air=slot.startswith('air');combo=slot.startswith('combo');low=slot.startswith('cr');gap=4 if form else 6;start=5 if form else 8
  m=AttackData(name,start,max(4,(n-1)*gap+3),11,damage=54+12*form,hitbox=(-4,44 if low else 73,85,55),level='low' if low else 'overhead' if air else 'mid',hitstun=28,blockstun=13,knockback=0 if n>1 or combo else 120,block_knockback=3,hitstop=0 if n>1 else 4,rehit=gap if n>1 else 0,move_vx=850 if k=='dash' else 0,move_window=(0,start+4) if k=='dash' else None,hover_air=air,spark='heavy',cancels=('lp','lk','hv','sp','sk','ult') if combo else ())
  if k=='throw':m=AttackData(name,5,2,35,damage=125,is_throw=True,throw_range=46,throw_release=16,launch=(220,210),spark='heavy')
  if k in ENERGY and not combo:
   w,h={'pillar':(120,260),'lightning':(165,150),'wave':(170,85),'burst':(190,180),'time':(205,130),'blue':(220,175),'rush':(155,100),'redrush':(170,115)}[k];gap=2 if n>=70 else 4 if n>=20 else 6;life=(n-1)*gap+3;start=22 if sup else 10
   pd=ProjectileData(f'zeus:{k}:{slot}',12 if n>=70 else 32 if n>=20 else 46,0,(w,h),(w*.34,55),lifetime=life,power=7 if sup else 4,colors=((255,248,240),(235,75,130)),level='mid',hitstun=gap+24,blockstun=14,knockback=0,block_knockback=0,hitstop=0,rehit=gap,scaling_floor=.5,spark='ultimate' if sup else 'heavy')
   m=AttackData(name,start,1,life+12,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m,form) for u in (0,.17,.34,.5,.67,.83,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 idle=dict(base,arm_f=(23,45),arm_b=(-27,18),leg_f=(17,-4),leg_b=(-18,-4),head=(0,-2)) if form else base
 poses['idle']=[dict(idle,hip=(0,1+math.sin(i*math.tau/8)*.6),zeus_phase=i*math.tau/8) for i in range(8)];poses['intro']=[dict(base,arm_f=(100,150)),base];poses['win']=[dict(base,arm_f=(145,155))]
 rig=dict(zeus_sprite=True,zeus_form=form,scale=1.3 if form else 1.15,canvas_w=260,skin=(208,173,133),hair=(225,229,232),eye=(0,0,0),aura=(249,68,105) if form else (181,90,255),torso=(208,173,133))
 return CharacterData(id='zeus',name='Zeus (Adamas)' if form else 'Zeus',anime='Record of Ragnarok',title='Pai dos Deuses',accent=rig['aura'],rig=rig,moves=moves,poses=poses,walk_speed=340 if form else 230,back_speed=250 if form else 180,dash_speed=1200 if form else 790,dash_frames=12,backdash_speed=710,jump_velocity=515,jump_forward=260,pushbox_w=39 if form else 50,stand_h=104,crouch_h=67,air_h=80)

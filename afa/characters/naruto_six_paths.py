"""Six Paths and playable Kurama avatar; original arcade adaptation."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS, ALIASES
from stand_motion import smooth
BASE=dict(lean=5,hip=(0,0),head=(0,0),arm_f=(34,132),arm_b=(-25,70),leg_f=(22,-5),leg_b=(-24,-8),ground=True)
HUMAN='staff kick rush rasengan truth shuriken dash spin clone wind clones lava staff sweep rise truth arm pillar staff kick rush slam rasengan clone shuriken staff kick wind arm lava throw barrage multi transform barrage multi pillar jab cross spin staff kick rise slam'.split()
FOX='claw kick rush bijuu roar pillar dash spin tails wave arm beam claw sweep rise bijuu tails pillar claw kick rush slam bijuu wave beam claw kick roar arm pillar throw twin eclipse pillar twin eclipse beam jab cross spin claw kick rise slam'.split()
assert len(HUMAN)==len(FOX)==len(SLOTS)
NAMES={'staff':'Bastão de chakra','kick':'Chute de chakra','rush':'Sequência veloz','rasengan':'Rasengan dos Seis Caminhos','truth':'Gudodama','shuriken':'Rasenshuriken gigante','dash':'Avanço dourado','spin':'Giro de chakra','clone':'Clone de sombra','clones':'Enxame de clones','wind':'Rasenshuriken de vento','lava':'Rasenshuriken de lava','sweep':'Varredura','rise':'Impacto ascendente','arm':'Braço de chakra','pillar':'Coluna de chakra','slam':'Impacto descendente','throw':'Projeção de chakra','barrage':'Sequência de clones aéreos','multi':'Nove Rasenshuriken de Bijuu','transform':'Avatar de Kurama','jab':'Golpe rápido','cross':'Golpe cruzado','claw':'Garra de chakra','bijuu':'Bijuu Dama','roar':'Onda de chakra','tails':'Nove caudas','wave':'Onda dourada','beam':'Rajada de Bijuu','twin':'Bijuu Dama dupla','eclipse':'Tempestade de Bijuu'}
# size, speed, hits, interval: larger effects are balanced by Ki and startup.
FX={'rasengan':((78,78),0,5,6),'truth':((42,42),570,1,6),'shuriken':((142,142),520,8,6),'wind':((112,100),600,5,6),'lava':((140,138),490,9,6),'clone':((138,100),0,5,7),'clones':((200,125),0,10,6),'arm':((150,90),0,4,7),'pillar':((140,260),0,14,6),'barrage':((250,180),0,18,6),'multi':((270,220),0,27,5),'bijuu':((170,170),500,10,6),'roar':((190,120),480,7,6),'tails':((200,140),0,8,6),'wave':((160,95),620,6,6),'beam':((300,130),0,18,5),'twin':((330,190),0,24,5),'eclipse':((260,240),0,30,5)}
def kind(slot,form=0):return (FOX if form else HUMAN)[SLOTS.index(ALIASES.get(slot,slot))] if ALIASES.get(slot,slot) in SLOTS else 'staff'
def pose_at(slot,u,m,form=0):
 from sprites import full,lerp_pose
 k=kind(slot,form);u=max(0,min(1,u));a=dict(BASE);b=dict(a,lean=-10,arm_f=(-28,145),arm_b=(32,115));c=dict(a,lean=24,arm_f=(94,91),arm_b=(-35,62),leg_f=(36,0),leg_b=(-32,-12))
 if k in ('kick','spin','sweep'):b.update(leg_f=(68,-25));c.update(lean=-17,leg_f=(105,91),arm_f=(43,130));
 if k=='spin':c.update(leg_b=(100,91),leg_f=(20,-10))
 if k=='rise':c.update(lean=-12,arm_f=(140,166))
 if k=='slam':b.update(arm_f=(150,165));c.update(lean=40,arm_f=(40,20),hip=(3,8))
 if k=='cross':c.update(arm_b=(96,90),arm_f=(30,143))
 if k in FX or k=='transform':
  b.update(lean=0,arm_f=(57,145),arm_b=(65,140));c.update(lean=4,arm_f=(91,92),arm_b=(44,127))
  if k in ('pillar','multi','barrage','eclipse','twin','transform'):c.update(lean=-5,arm_f=(135,164),arm_b=(120,158))
 if u<.33:p=lerp_pose(full(a),full(b),smooth(u/.16)) if u<.16 else lerp_pose(full(b),full(c),smooth((u-.16)/.17))
 elif u<.67:
  p=dict(c);w=math.sin((u-.33)/.34*math.tau*(4 if k=='rush' else 2));p['lean']+=w*2
  if k=='rush':p.update(arm_f=(90+12*w,91+16*w),arm_b=(40-43*w,112-25*w))
 else:p=lerp_pose(full(c),full(a),smooth((u-.67)/.33))
 if slot.startswith('cr'):p.update(hip=(0,9),leg_f=(68,-35),leg_b=(35,-60))
 if slot.startswith('air') or slot=='d_air_hv':p.update(ground=False,leg_f=(46,-28),leg_b=(-28,-40))
 p.update(six_phase=u*m.total,six_kind=k,six_power=max(0,min(1,u*6,(1-u)*6)))
 return p

def build(form=0):
 from characters.naruto import build as original
 form=int(bool(form));moves={};poses={}
 for slot in SLOTS:
  k=kind(slot,form);sup='ult' in slot;air=slot.startswith('air');low=slot.startswith('cr') or k=='sweep';combo=slot.startswith('combo');n=4 if k=='rush' else 1;gap=5 if n>1 else 0;start=5 if combo else 7;reach=135 if form else 86
  m=AttackData(NAMES[k],start,(n-1)*gap+5,12 if not sup else 20,damage=65 if n==1 else 38,hitbox=(-8,110 if form else 72,reach,100 if form else 65),level='overhead' if air else 'low' if low else 'mid',hitstun=25,blockstun=14,knockback=18 if combo or n>1 else 180,block_knockback=12,hitstop=0 if n>1 else 4,rehit=gap,move_vx=900 if k in ('dash','rush') else 0,move_window=(0,start) if k in ('dash','rush') else None,hover_air=air,spark='heavy',scaling_floor=.6,cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k in FX and not combo:
   size,speed,n,gap=FX[k];start=36 if sup else 14;life=(n-1)*gap+5
   if speed:life=100;gap=0;n=1
   if k=='truth':life=100
   pd=ProjectileData(f'sixpaths:{k}:{slot}',58 if not sup else 65,speed,size,(66 if form else 44,80 if form else 48),lifetime=life,colors=((250,255,255),(75,190,255)),hitstun=gap+20,blockstun=14,knockback=0 if n>1 else 160,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,power=8 if sup else 4,level='mid',spark='ultimate' if sup else 'heavy',scaling_floor=.6)
   m=AttackData(NAMES[k],start,1,life+10 if not speed else 24,projectile=pd,projectile_frame=start,hover_air=air,spark='heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m,form) for u in (0,.16,.33,.5,.67,.84,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,math.sin(i*math.tau/8)*.6),six_phase=i*6) for i in range(8)];poses['intro']=[dict(BASE,arm_f=(70,145)),dict(BASE)];poses['win']=[dict(BASE,arm_f=(120,165)),dict(BASE)]
 rig=dict(original().rig);rig.update(six_paths=True,six_form=form,canvas_w=448,scale=1.06,hair=(255,239,123),eye=(255,184,31),aura=(255,205,48))
 return CharacterData(id='naruto_six_paths',name='Naruto (Seis Caminhos)',anime='Naruto',title='Avatar de Kurama' if form else 'Rikudou Sennin',accent=(255,209,52),rig=rig,moves=moves,poses=poses,stand_h=157 if form else 84,crouch_h=100 if form else 48,air_h=128 if form else 60,pushbox_w=60 if form else 34,walk_speed=220 if form else 265,back_speed=174 if form else 210,dash_speed=600 if form else 790,jump_velocity=480 if form else 570)

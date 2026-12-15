"""Deku: two complete arcade kits, normal and Full Cowl 100%."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS,ALIASES
BASE=dict(lean=7,hip=(0,0),head=(0,0),arm_f=(37,148),arm_b=(-15,112),leg_f=(25,-9),leg_b=(-28,-12),ground=True)
KITS=[
'jab kick rush airforce whip manchester dash spin rise airforce fajin detroit jab sweep rise airforce whip quake jab kick drop dive airforce whip manchester drop kick airforce dive quake throw cinematic barrage transform cinematic barrage finale jab cross kick dash sweep spin drop',
'jab kick blitz airforce whip detroit dash spin rise airforce gearshift manchester jab sweep rise airforce whip quake jab kick drop dive airforce gearshift manchester drop kick airforce dive quake throw cinematic barrage finale cinematic barrage finale jab cross blitz dash sweep spin drop']
NAMES={'jab':'Toque rápido','cross':'Cruzado','kick':'Shoot Style','rush':'Full Cowl Rush','blitz':'Full Cowl 100% Rush','airforce':'Delaware Smash Air Force','whip':'Blackwhip','manchester':'Manchester Smash','dash':'Passo Full Cowl','spin':'Shoot Style giro','rise':'Smash ascendente','fajin':'Fa Jin','detroit':'Detroit Smash','sweep':'Varredura','quake':'Impacto sísmico','drop':'Smash descendente','dive':'Mergulho Full Cowl','throw':'Projeção','cinematic':'Smash cinematográfico','barrage':'Sequência Full Cowl','transform':'Full Cowl 100%','gearshift':'Gearshift','finale':'One For All — supremo final'}
assert all(len(x.split())==len(SLOTS) for x in KITS)
TABLE=[dict(zip(SLOTS,k.split())) for k in KITS]
PROJ={'airforce':(102,66,720),'whip':(150,88,0),'manchester':(160,125,0),'detroit':(200,130,0),'quake':(185,150,0),'cinematic':(260,190,0),'barrage':(225,160,0),'finale':(300,220,0)}
def is_giant_barrage(move):
 return bool(move and move.projectile and move.projectile.name.startswith('deku_new:finale:1:'))

def barrage_height(move,t):
 # Takeoff after the cinematic preparation; land only after the last hit.
 rise=max(0,min(1,(t-12)/max(1,move.startup-12)))
 fall=max(0,min(1,(move.total-1-t)/20))
 return 154*min(rise*rise*(3-2*rise),fall*fall*(3-2*fall))

def spec(slot,form=0):
 k=TABLE[form].get(ALIASES.get(slot,slot),'jab');sup='ult' in slot
 n=1 if k in ('jab','kick','cross','dash','sweep','throw','transform') else 3 if k in ('rise','drop','dive','spin') else 5+form*2
 if k in PROJ and sup:n={'airforce':8,'whip':10,'manchester':12,'detroit':15,'quake':12,'cinematic':140 if not form else 75,'barrage':25 if not form else 45,'finale':600 if form else 40}[k]
 if k=='airforce':n=1
 if slot.startswith('combo'):n=1
 return NAMES[k],k,n

def pose_at(slot,u,m,form=0):
 from sprites import full,lerp_pose
 _,k,n=spec(slot,form);u=max(0,min(1,u));a=dict(BASE);b=dict(a,lean=-12,arm_f=(-58,-15),arm_b=(32,148),leg_f=(35,-12));c=dict(a,lean=26,hip=(4,0),arm_f=(95,90),arm_b=(-39,52),leg_f=(42,5),leg_b=(-38,-17))
 if k in ('kick','spin','sweep','manchester','dive','drop'):
  b.update(lean=-15,leg_f=(76,-42),arm_f=(40,150));c.update(lean=-20,leg_f=(106,90),arm_f=(30,120),arm_b=(-45,62))
  if k=='spin':c.update(leg_f=(30,-12),leg_b=(108,92))
  if k=='sweep':c.update(hip=(0,9),lean=24,leg_f=(96,84),leg_b=(48,-60))
  if k in ('manchester','drop','dive'):c.update(lean=32,leg_f=(44,-56),leg_b=(15,-35),arm_f=(65,38),arm_b=(45,70))
 if k=='rise':b.update(hip=(0,7),arm_f=(-30,15));c.update(lean=-10,arm_f=(150,170),leg_f=(55,-18))
 if k in ('dash','rush','blitz','gearshift','fajin'):b.update(lean=39,arm_f=(-48,32),arm_b=(-54,38),leg_f=(55,-22),leg_b=(-48,-19));c.update(lean=34,arm_f=(97,90),arm_b=(36,135))
 if k=='airforce':b.update(lean=-7,arm_f=(48,155),arm_b=(65,146));c.update(lean=15,arm_f=(95,92),arm_b=(40,148))
 if k=='whip':b.update(lean=-8,arm_f=(38,150));c.update(lean=15,arm_f=(102,90),arm_b=(-29,76))
 if k in ('cinematic','barrage','finale','quake','detroit'):b.update(lean=-18,arm_f=(-70,-28),arm_b=(40,150));c.update(lean=28,arm_f=(104,90),arm_b=(-45,55))
 if k=='cross':c.update(arm_f=(28,146),arm_b=(96,90))
 def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
 if u<.16:p=lerp_pose(full(a),full(b),ease(u/.16))
 elif u<1/3:p=lerp_pose(full(b),full(c),ease((u-.16)/(1/3-.16)))
 elif u<2/3:
  p=full(c);w=math.sin((u*3-1)*math.tau*min(24,max(1,n)))
  if k in ('rush','blitz','barrage','cinematic','finale','gearshift'):p.update(lean=26+9*w,arm_f=(98,90) if w>=0 else (26,145),arm_b=(-35,60) if w>=0 else (96,90),leg_f=(40+8*w,-5))
  else:p['lean']+=w*2
 else:p=lerp_pose(full(c),full(a),ease((u-2/3)*3))
 if slot.startswith('cr'):p.update(hip=(2,9),leg_f=(68,-34),leg_b=(35,-60))
 if slot.startswith('air') or slot=='d_air_hv':p.update(ground=False,leg_f=p['leg_f'] if k in ('kick','manchester','dive','drop') else (48,-30),leg_b=(-28,-44))
 if k=='finale' and form:
  if .16<=u<.94:
   w=math.sin(u*math.tau*36);p.update(ground=False,lean=26+8*w,arm_f=(66,40) if w>=0 else (30,145),arm_b=(30,145) if w>=0 else (72,44),leg_f=(44,-38),leg_b=(-32,-43))
 p.update(deku_kind=k,deku_phase=u*math.tau*3,deku_u=u)
 return full(p)

def build(form=0):
 form=int(bool(form));moves={};poses={}
 for slot in SLOTS:
  name,k,n=spec(slot,form);air=slot.startswith('air');low=slot.startswith(('cr','air_d')) or k=='sweep';sup='ult' in slot;combo=slot.startswith('combo');level='overhead' if air else 'low' if low else 'mid';gap=4 if n>1 else 0;start=6 if not sup else 16;moving=k in ('rush','dash','blitz','gearshift','fajin','dive')
  m=AttackData(name,start,(n-1)*gap+4,12 if not sup else 18,damage=48+form*8 if n==1 else 28+form*4,hitbox=(-8,54 if low else 82,112 if moving else 87,52 if low else 78),level=level,hitstun=24,blockstun=14,knockback=0 if n>1 or combo else 145,block_knockback=4 if n>1 else 35,hitstop=0 if n>1 else 4,rehit=gap,move_vx=(760+form*220) if moving else 0,move_window=(0,start) if moving else None,hover_air=air,scaling_floor=.58,spark='ultimate' if sup else 'heavy' if n>1 else 'medium',cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k=='throw':m=AttackData(name,5,2,35,damage=115,is_throw=True,throw_range=45,throw_release=16,launch=(230,220),spark='heavy')
  if k in PROJ and not combo:
   w,h,speed=PROJ[k];gap=1 if n>=140 else 3 if n>=25 else 5;life=(n-1)*gap+1;start=38 if sup else 15
   pd=ProjectileData(f'deku_new:{k}:{form}:{slot}',40+form*6,speed,(w,h),(48 if w<160 else 75,43),lifetime=life+(55 if speed else 1),power=8 if sup else 4,colors=((236,255,255),(50,235,182) if not form else (78,212,255)),level=level,hitstun=gap+18,blockstun=15,knockback=0,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,scaling_floor=.58,spark='light' if n>=75 else 'heavy',shake=.04 if n>=75 else .25)
   m=AttackData(name,start,1,life+20 if not speed else 19,projectile=pd,projectile_frame=start,hover_air=air or (k=='finale' and bool(form)),spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m,form) for u in (0,.16,.33,.48,.64,.82,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,.65*math.sin(i*math.tau/8)),deku_phase=i*math.tau/8) for i in range(8)]
 poses['intro']=[intro_pose(i/12) for i in range(13)];poses['win']=[dict(BASE,arm_f=(38,164))]
 rig=dict(deku_new_sprite=True,deku_form=form,skin=(235,194,162),hair=(22,86,67) if not form else (121,227,244),eye=(44,139,103),torso=(19,79,79),under=(19,30,36),belt=(163,43,38),arm_up=(19,79,79),arm_lo=(235,194,162),glove=(232,237,226),leg_up=(25,82,84),leg_lo=(25,38,45),boot=(30,33,40),armor=None,aura=(49,235,170) if not form else (89,225,255),canvas_w=300,scale=1.04)
 return CharacterData(id='deku',name='Deku',anime='My Hero Academia',title='Full Cowl 100%' if form else 'One For All',accent=rig['aura'],moves=moves,poses=poses,rig=rig,walk_speed=196+form*67,back_speed=155+form*45,dash_speed=610+form*270,jump_velocity=510+form*70,stand_h=79,pushbox_w=34)
def intro_pose(u):return dict(BASE,lean=-4+8*u,arm_f=(40,140+25*math.sin(math.pi*u)),arm_b=(25,120),deku_phase=u*math.tau)

"""Escanor: original arcade choreography based on the supplied video."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS,ALIASES
BASE=dict(lean=-2,hip=(0,0),head=(0,0),arm_f=(18,158),arm_b=(-20,58),leg_f=(19,1),leg_b=(-22,-6),ground=True,axe_angle=188.)
DAY='chop kick rush sun slash inferno dash sweep rise ray ground solar low sweep rise sun ground inferno chop kick rush drop sun slash solar drop kick ray ground meteor dash solar meteor inferno solar meteor inferno chop reverse kick rise sweep dash drop'.split()
ONE='punch kick barrage ray finger flare dash knee rise wave ground flare low sweep rise ray finger flare punch kick barrage drop ray finger flare drop kick wave ground meteor dash divine flare solar divine flare solar punch reverse knee rise sweep dash drop'.split()
LABEL={'chop':'Corte de Rhitta','kick':'Chute solar','rush':'Sequência de Rhitta','sun':'Cruel Sun','slash':'Arco dourado','inferno':'Inferno solar','dash':'Avanço solar','sweep':'Varredura','rise':'Golpe ascendente','ray':'Feixe solar','ground':'Erupção do chão','solar':'Sol colossal','low':'Golpe baixo','drop':'Impacto descendente','meteor':'Chuva solar','reverse':'Golpe reverso','punch':'Punho divino','barrage':'Sequência divina','finger':'Divine Sword Escanor','flare':'Explosão do meio-dia','knee':'Joelhada solar','wave':'Onda solar','divine':'Divine Spear Escanor'}
FX={'sun','ray','inferno','solar','ground','meteor','wave','flare'}
SIZES={'sun':(100,100),'ray':(230,52),'inferno':(300,180),'solar':(230,230),'ground':(145,110),'meteor':(280,230),'wave':(175,100),'flare':(260,210)}
assert len(DAY)==len(ONE)==len(SLOTS)
def spec(slot,form=0):
 k=(ONE if form else DAY)[SLOTS.index(ALIASES.get(slot,slot))] if ALIASES.get(slot,slot) in SLOTS else 'punch' if form else 'chop'
 n={'rush':8,'sun':5,'inferno':12,'solar':26,'ray':8,'ground':6,'meteor':6,'barrage':13,'finger':1,'flare':13,'wave':5,'divine':13}.get(k,1)
 if slot.startswith('combo'):n=1
 return k,LABEL[k],n

def pose_at(slot,u,m,form=0):
 from sprites import full,lerp_pose
 k,_,n=spec(slot,form);a=full(dict(BASE,escanor_form=form));b=dict(a,lean=-12,arm_f=(35,165),arm_b=(-30,50),axe_angle=-115.);c=dict(a,lean=26,arm_f=(92,88),arm_b=(-44,45),leg_f=(33,1),leg_b=(-35,-14),axe_angle=10.)
 if k in ('chop','reverse','rush','slash'):b.update(arm_f=(-40,140),axe_angle=-138.);c.update(axe_angle=20. if k!='reverse' else -60.)
 if k=='rise':b.update(axe_angle=120.);c.update(arm_f=(140,172),lean=-12,axe_angle=-75.)
 if k in ('drop','ground'):b.update(arm_f=(152,173),axe_angle=-80.);c.update(lean=35,arm_f=(72,38),axe_angle=68.)
 if k in ('kick','sweep','knee'):b.update(leg_f=(67,-33));c.update(lean=-18,leg_f=(106,95) if k!='knee' else (91,-70),axe_angle=170.)
 if k in ('sun','solar','meteor'):b.update(arm_b=(90,166),arm_f=(18,156),axe_angle=175.);c.update(lean=4,arm_b=(126,155),arm_f=(15,148),axe_angle=178.)
 if k in ('inferno','flare'):b.update(arm_f=(45,151),arm_b=(38,145));c.update(arm_f=(112,130),arm_b=(92,90),axe_angle=28.)
 if k in ('finger','divine','ray','wave'):c.update(arm_f=(95,90),arm_b=(-25,55),lean=18,axe_angle=0.,point=True)
 if k=='dash':b.update(lean=36,leg_f=(45,-22),arm_f=(-35,20),axe_angle=160.)
 def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
 if u<.18:p=lerp_pose(a,b,ease(u/.18))
 elif u<.34:p=lerp_pose(b,c,ease((u-.18)/.16))
 elif u<.68:
  p=dict(c);z=math.sin((u-.34)/.34*math.tau*min(n,8));p.update(lean=c['lean']+z*4)
  if k in ('rush','barrage','divine'):p.update(arm_f=(90+24*z,92+26*z),arm_b=(40-45*z,90-28*z),axe_angle=25+72*z)
 else:p=lerp_pose(c,a,ease((u-.68)/.32))
 if slot.startswith('cr_'):p.update(hip=(0,9),leg_f=(66,-35),leg_b=(37,-55))
 if slot.startswith('air_') or slot=='d_air_hv':p.update(ground=False,leg_f=(45,-27),leg_b=(-32,-40))
 p.update(escanor_form=form,point=k in ('finger','divine') and .28<u<.69,axe_angle=p.get('axe_angle',188.))
 return p

def intro_pose(u):
 from sprites import full,lerp_pose
 a=full(dict(BASE,escanor_form=-1,lean=1,arm_f=(12,10),arm_b=(-10,12),axe_angle=65.))
 b=full(dict(BASE,escanor_form=0,lean=0,arm_f=(35,165),arm_b=(-25,155),axe_angle=190.))
 p=lerp_pose(a,b,max(0,min(1,(u-.36)/.38)));p['escanor_form']=-1 if u<.48 else 0;p['axe_angle']=65 if u<.48 else 190
 return p

def build(form=0):
 form=int(bool(form));moves={};poses={}
 for slot in SLOTS:
  k,name,n=spec(slot,form);air=slot.startswith('air');low=slot.startswith('cr_') or k=='sweep';sup='ult' in slot;combo=slot.startswith('combo');gap=5 if n>1 else 0;start=7 if form else 9;level='overhead' if air else 'low' if low else 'mid'
  m=AttackData(name,start,(n-1)*gap+5,15,damage=(75 if form else 57) if n==1 else (39 if form else 31),hitbox=(-8,72 if not low else 33,104 if form else 116,84 if not low else 45),level=level,hitstun=25,blockstun=14,knockback=12 if n>1 or combo else 190,block_knockback=7,hitstop=0 if n>1 else 4,rehit=gap,move_vx=800 if k in ('dash','rush','barrage') else 0,move_window=(0,start) if k in ('dash','rush','barrage') else None,hover_air=air,scaling_floor=.45,spark='heavy' if n>1 else 'medium',cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k in FX and not combo:
   gap=3 if n>=13 else 6;life=(n-1)*gap+3;size=SIZES[k];speed=330 if k=='sun' else 0;start=26 if sup else 14
   p=ProjectileData('escanor_video:'+k+':'+slot,37 if not form else 46,speed,size,(46 if k=='sun' else 75,52),lifetime=life+(55 if speed else 0),colors=((255,250,197),(255,130,28)),hitstun=gap+22,blockstun=15,knockback=0,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,scaling_floor=.5,power=8 if sup else 3,spark='ultimate' if sup else 'heavy',level=level)
   m=AttackData(name,start,1,life+22 if not speed else 24,projectile=p,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m,form) for u in (0,.18,.34,.5,.67,.83,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,escanor_form=form,hip=(0,y),arm_f=(22,130) if form else (18,158),arm_b=(-20,58)) for y in (0,.5,0,-.5)];poses['intro']=[intro_pose(u) for u in (0,.3,.48,.8,1)];poses['win']=[dict(BASE,arm_f=(30,160)),dict(BASE,lean=-3)]
 rig=dict(escanor_sprite=True,escanor_form=form,skin=(233,181,132),hair=(174,98,45),eye=(48,107,151),torso=(233,181,132),under=(240,236,219),belt=(93,62,39),arm_up=(233,181,132),arm_lo=(233,181,132),leg_up=(67,89,42),leg_lo=(67,89,42),boot=(127,92,46),armor=None,glove=None,aura=(255,167,34),scale=1.28 if form else 1.15,canvas_w=352)
 return CharacterData(id='escanor',name='Escanor',anime='Nanatsu no Taizai',title='The One' if form else 'Sunshine',accent=(255,177,41),rig=rig,moves=moves,poses=poses,stand_h=116 if form else 104,crouch_h=61,air_h=76,walk_speed=165 if form else 180,back_speed=128,dash_speed=470 if form else 510,jump_velocity=480)

"""Ban: arcade animation kit inspired by the supplied match, not a frame copy."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.ninja_rework import SLOTS, ALIASES
from characters.base import CharacterData

# name, visual motif, planned maximum contacts (arcade simulation)
ROWS=[
 ('Soco rápido','jab',1),('Chute lateral','kick',1),('Courechouse: sequência','silver',4),('Arco escarlate','scarlet',4),('Snatch','snatch',4),('Explosão escarlate','sunburst',17),
 ('Investida rápida','dash',1),('Chute giratório','spin',1),('Arco ascendente','rise',3),('Onda escarlate','redwave',6),('Courechouse: turbilhão','whirl',8),('Sequência escarlate','sunburst',17),
 ('Soco baixo','low',1),('Varredura','sweep',1),('Arco baixo','lowarc',3),('Onda rente ao chão','redwave',4),('Snatch baixo','snatch',4),('Erupção violeta','pillar',9),
 ('Soco aéreo','jab',1),('Chute aéreo','kick',1),('Arco aéreo prateado','silver',4),('Impacto descendente','drop',3),('Corte violeta aéreo','violetarc',8),('Turbilhão aéreo','whirl',8),('Sequência aérea','airrush',17),
 ('Golpe diagonal','reverse',1),('Chute descendente','dropkick',1),('Onda violeta','violetbeam',9),('Arco descendente','downarc',4),('Erupção aérea','pillar',9),
 ('Snatch próximo','snatch',2),('Courechouse: sequência de 30 acertos','finale',30),('Ascensão violeta','airrush',18),('Tempestade violeta','storm',9),('Sequência aérea de 30 acertos','finale',30),('Ascensão aérea','airrush',18),('Clarão violeta','storm',9),
 ('Soco direto','jab',1),('Reverso','reverse',1),('Arco prateado','silver',1),('Arco final','rise',1),('Chute lateral','kick',1),('Giro','spin',1),('Queda','dropkick',1)]
TABLE=dict(zip(SLOTS,ROWS)); assert len(TABLE)==len(SLOTS)==len(ROWS)
BASE=dict(lean=0,hip=(0,0),head=(0,0),arm_f=(20,130),arm_b=(-23,50),leg_f=(20,0),leg_b=(-22,-7),ground=True)
PROJ={'redwave':((118,82),385,6),'violetbeam':((175,72),430,6),'snatch':((155,92),0,7),'pillar':((118,230),0,7),'storm':((245,170),0,7)}
WEAPON={'silver','scarlet','rise','lowarc','whirl','violetarc','downarc','finale','airrush'}
def spec(slot):
 name,k,n=TABLE[ALIASES.get(slot,slot)];return k,name,n

def pose_at(slot,u,m):
 from sprites import full,lerp_pose
 k,_,n=spec(slot);u=max(0.,min(1.,u));a=dict(BASE);b=dict(a,lean=-8,arm_f=(-24,145),arm_b=(22,90));c=dict(a,lean=18,arm_f=(89,90),arm_b=(-32,70),leg_f=(34,3),leg_b=(-30,-8));q=max(0.,min(1.,3*u-1))
 # Key poses of the on-screen sprite, rather than a simulation of weapon mechanics.
 if k in ('kick','spin','sweep','dropkick'):
  b.update(leg_f=(63,-25),lean=-12);c.update(leg_f=(98,86),arm_f=(20,120),lean=-16)
  if k=='spin':c.update(leg_b=(93,82),leg_f=(35,-5),lean=12)
  if k=='sweep':c.update(hip=(0,10),leg_f=(90,72),lean=24)
  if k=='dropkick':c.update(leg_f=(68,-12),lean=35)
 if k in ('reverse','low'):c.update(arm_b=(88,90),arm_f=(24,128),lean=12)
 if k in WEAPON:
  b.update(arm_f=(35,160),arm_b=(-26,80),lean=-11)
  c.update(arm_f=(72,110),arm_b=(-35,65),lean=19)
  if k in ('rise','airrush'):c.update(arm_f=(120,155),lean=-13,leg_f=(47,-15))
  if k in ('lowarc','downarc'):c.update(arm_f=(68,40),lean=29)
  if k=='whirl':c.update(arm_f=(70,114),arm_b=(30,132),lean=-5)
  if k=='finale':c.update(arm_f=(90,94),arm_b=(24,133),lean=15)
 if k in PROJ or k=='sunburst':
  b.update(arm_f=(48,143),arm_b=(42,132),lean=-6);c.update(arm_f=(92,89),arm_b=(25,128),lean=9)
  if k in ('pillar','storm'):c.update(arm_f=(120,165),arm_b=(85,155),lean=-8)
 if k in ('dash','drop'):c.update(lean=32,arm_f=(75,54),leg_f=(42,-7))
 def ease(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
 if u<1/6:p=lerp_pose(full(a),full(b),ease(6*u))
 elif u<1/3:p=lerp_pose(full(b),full(c),ease(6*u-1))
 elif u<2/3:
  p=full(c);z=math.sin(q*math.tau*min(n,7));p['lean']+=z*(5 if k in WEAPON else 2)
  if k in WEAPON:p['arm_f']=(c['arm_f'][0]+12*z,c['arm_f'][1]+10*z)
  if k=='finale':p['arm_b']=(48+18*z,120-15*z)
 else:p=lerp_pose(full(c),full(a),ease(3*u-2))
 if slot.startswith('cr_'):p.update(hip=(0,9),leg_f=(63,-31),leg_b=(34,-58))
 if slot.startswith('air_') or slot=='d_air_hv':
  p['ground']=False
  if k not in ('kick','spin','dropkick'):p.update(leg_f=(45,-27),leg_b=(-28,-39))
 p.update(bl_style=k,bl_phase=u,bl_active=1/3<=u<2/3,ban_prop=k in WEAPON,ban_glow=k in ('violetarc','violetbeam','pillar','storm','airrush','finale'))
 return p

def build():
 moves={};poses={}
 for slot in SLOTS:
  k,name,n=spec(slot);air=slot.startswith('air_');low=slot.startswith('cr_') or k=='sweep';combo=slot.startswith('combo');sup='ult' in slot
  level='overhead' if air else 'low' if low else 'mid';gap=5 if n>1 else 0;start=12 if k in WEAPON else 8
  if sup:start=25
  reach=120 if k in WEAPON else 82
  m=AttackData(name,start,{17:90,18:96,30:160}.get(n,(n-1)*gap+5),19 if sup else 13,damage=45 if n==1 else 24,hitbox=(-12,54 if low else 94,reach,52 if low else 90),level=level,hitstun=24,blockstun=14,knockback=0 if n>1 else 130,block_knockback=0 if n>1 else 35,hitstop=0 if n>1 else 4,rehit=gap,hover_air=air,scaling_floor=.55,spark='ultimate' if sup else 'heavy' if k in WEAPON else 'medium',move_vx=430 if k=='dash' else 0,move_window=(0,start) if k=='dash' else None,cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k in PROJ and not combo:
   size,speed,gap=PROJ[k];life=(n-1)*gap+4+(65 if speed else 0);start=25 if sup else 15
   pd=ProjectileData('banlight:ban:'+k+':'+slot,27,speed,size,(55,48),lifetime=life,colors=((255,245,255),(179,55,235) if k in ('violetbeam','pillar','storm') else (240,43,68)),hitstun=gap+20,blockstun=14,knockback=0,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,scaling_floor=.55,power=8 if sup else 3,spark='ultimate' if sup else 'heavy',level=level)
   m=AttackData(name,start,1,life+14 if not speed else 24,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.17,.33,.48,.66,.83,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,y),bl_phase=i/4) for i,y in enumerate((0,.5,0,-.5))];poses['intro']=[dict(BASE,arm_f=(20,30)),dict(BASE,arm_f=(75,150)),dict(BASE)];poses['win']=[dict(BASE,arm_f=(25,150)),dict(BASE,lean=-4)]
 cloth=(163,39,62);rig=dict(banlight_sprite='ban',skin=(239,199,164),hair=(171,227,237),eye=(171,32,66),torso=cloth,under=cloth,belt=(66,43,38),arm_up=cloth,arm_lo=cloth,leg_up=cloth,leg_lo=cloth,boot=(105,29,44),armor=None,glove=None,aura=(224,42,60),scale=1.15,canvas_w=352)
 return CharacterData(id='ban',name='Ban',anime='Nanatsu no Taizai',title='Snatch',accent=rig['aura'],rig=rig,moves=moves,poses=poses,stand_h=95,walk_speed=210,dash_speed=590)

"""Original stylized arcade adaptations of the two reference matches."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS,ALIASES
BAN='jab kick rush red snatch burst dash sweep rise violet rush pillar low sweep rise red snatch burst jab kick rush drop violet red pillar drop kick red snatch burst dash storm finale pillar storm finale pillar jab reverse kick rise reverse sweep drop'.split()
LIGHT='jab kick ryuk crescent rem notebook dash sweep rise orb misa storm low sweep ryuk crescent rem notebook jab kick ryuk drop orb rem notebook drop kick crescent misa storm dash notebook finale storm notebook finale storm jab reverse kick ryuk reverse sweep drop'.split()
# Distinct support summons, preserving the notebook slots.
for slot,kind in {'sp':'crescent','f_sp':'car','f_ult':'police','cr_sp':'car','cr_sk':'rem','air_d_sp':'car','air_d_sk':'misa','sk_ult':'police','hv_ult':'dome','air_hv_ult':'dome','air_sk_ult':'police','f_sk':'misa','air_sp':'crescent','air_d_ult':'dome','throw':'ryuk','air_sp_ult':'notebook'}.items():
 LIGHT[SLOTS.index(slot)]=kind
LABEL={'dome':'Clarão espiritual','car':'Carro de patrulha','police':'Apoio policial','jab':'Golpe rápido','kick':'Chute','rush':'Sequência de Ban','red':'Rajada escarlate','snatch':'Snatch','burst':'Explosão escarlate','dash':'Avanço','sweep':'Varredura','rise':'Golpe ascendente','violet':'Esfera violeta','pillar':'Coluna de energia','low':'Golpe baixo','drop':'Impacto descendente','storm':'Tempestade de energia','finale':'Supremo','reverse':'Golpe reverso','ryuk':'Investida de Ryuk','crescent':'Arco de Ryuk','rem':'Invocação de Rem','misa':'Assistência de Misa','orb':'Esfera espiritual','notebook':'Death Note — contador de Kira'}
FX={'dome','car','police','red','snatch','burst','violet','pillar','storm','finale','crescent','rem','misa','orb','notebook'}
assert len(BAN)==len(LIGHT)==len(SLOTS)
BASE=dict(lean=0,hip=(0,0),head=(0,0),arm_f=(20,130),arm_b=(-23,50),leg_f=(20,0),leg_b=(-22,-7),ground=True)
def spec(cid,slot):
 if cid=="ban":
  from characters.ban_rework import spec as ban_spec
  return ban_spec(slot)
 k=(BAN if cid=='ban' else LIGHT)[SLOTS.index(ALIASES.get(slot,slot))] if ALIASES.get(slot,slot) in SLOTS else 'jab'
 n={'dome':21,'car':1,'police':4,'rush':8,'red':6,'snatch':4,'burst':17,'violet':8,'pillar':11,'storm':26 if cid=='ban' else 21,'finale':30 if cid=='ban' else 18,'ryuk':4,'crescent':3,'rem':4,'misa':3,'orb':4,'notebook':1}.get(k,1)
 if slot.startswith('combo'):n=1
 return k,LABEL[k],n

def pose_at(cid,slot,u,m):
 if cid=="ban":
  from characters.ban_rework import pose_at as ban_pose
  return ban_pose(slot,u,m)
 from sprites import full,lerp_pose
 k,_,n=spec(cid,slot);a=full(BASE);b=full(dict(BASE,lean=-10,arm_f=(-30,145),arm_b=(30,120)));c=full(dict(BASE,lean=20,arm_f=(94,90),arm_b=(-30,65),leg_f=(32,3),leg_b=(-32,-12)))
 if k in ('kick','sweep'):b.update(leg_f=(62,-33));c.update(lean=-15,leg_f=(102,90))
 if k=='rise':c.update(arm_f=(143,168),lean=-10)
 if k=='drop':b.update(arm_f=(140,170));c.update(arm_f=(65,40),lean=30)
 if k=='reverse':c.update(arm_b=(96,92),arm_f=(24,125))
 if k=='dash':b.update(lean=30,leg_f=(45,-25),arm_f=(-35,25))
 if k in FX or k=='ryuk':b.update(arm_f=(45,145),arm_b=(35,140));c.update(lean=3,arm_f=(95,90),arm_b=(55,110))
 if k=='notebook':b.update(arm_b=(75,120),arm_f=(65,140));c.update(lean=-2,arm_b=(72,116),arm_f=(55,142))
 if k in ('pillar','storm','finale'):c.update(arm_f=(130,155),arm_b=(90,140),lean=-3)
 def e(x):x=max(0,min(1,x));return x*x*(3-2*x)
 if u<.17:p=lerp_pose(a,b,e(u/.17))
 elif u<.34:p=lerp_pose(b,c,e((u-.17)/.17))
 elif u<.69:
  p=dict(c);z=math.sin((u-.34)/.35*math.tau*min(n,8))
  if k=='rush':p.update(arm_f=(90+24*z,90+20*z),arm_b=(55-40*z,100-25*z),lean=20+5*z)
  else:p['lean']+=z*1.2
 else:p=lerp_pose(c,a,e((u-.69)/.31))
 if slot.startswith('cr_'):p.update(hip=(0,8),leg_f=(68,-35),leg_b=(34,-60))
 if slot.startswith('air_') or slot=='d_air_hv':p.update(ground=False,leg_f=(44,-28),leg_b=(-29,-40))
 if cid=='light_yagami' and k in ('car','police','notebook','dome'):
  # The first third of the animation is preparation, before the summon exists.
  write=max(0,min(1,u*24,(.333-u)*24))
  p.update(lean=4*write,head=(0,2*write),bl_write=write,bl_pen=math.sin(u*math.tau*28))
  if write>.05:p.update(arm_f=(48,147),arm_b=(40,133))
 p.update(bl_style=k,bl_phase=u,bl_active=.27<u<.78)
 return p

def build(cid):
 if cid=="ban":
  from characters.ban_rework import build as ban_build
  return ban_build()
 light=cid=='light_yagami';moves={};poses={}
 for slot in SLOTS:
  k,name,n=spec(cid,slot);air=slot.startswith('air');low=slot.startswith('cr_') or k=='sweep';sup='ult' in slot;combo=slot.startswith('combo');gap=5 if n>1 else 0;start=8;level='overhead' if air else 'low' if low else 'mid'
  m=AttackData(name,start,(n-1)*gap+5,13,damage=48 if n==1 else 25,hitbox=(-6,66 if not low else 31,98 if k=='ryuk' else 80,72 if not low else 40),level=level,hitstun=24,blockstun=14,knockback=15 if n>1 or combo else 155,block_knockback=9,hitstop=0 if n>1 else 4,rehit=gap,move_vx=650 if k in ('dash','rush') else 0,move_window=(0,start) if k in ('dash','rush') else None,hover_air=air,scaling_floor=.5,spark='heavy' if n>1 else 'medium',cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k in FX and not combo:
   size={'dome':(260,220),'car':(106,54),'police':(170,92),'red':(115,80),'snatch':(160,85),'burst':(205,165),'violet':(90,90),'pillar':(125,260),'storm':(270,220),'finale':(320,220),'crescent':(100,100),'rem':(155,145),'misa':(120,100),'orb':(85,85),'notebook':(160,140)}[k]
   speed=370 if k in ('red','violet','crescent','orb','notebook','car') else 0;start=30 if sup else 15;gap=3 if n>=17 else 5;life=(n-1)*gap+4+(85 if speed else 0)
   if light and k in ('car','police','notebook','dome'):start=48 if sup else 36
   if light and k=='car':
    size=(170,82);speed=650;life=300
   if light and k in ('misa','rem','police'):
    from kira_assist_timing import LIFE
    life=LIFE[k];gap=8
   col=(182,208,244) if light else (230,42,66) if k in ('red','burst','pillar') else (196,76,246)
   p=ProjectileData('banlight:'+cid+':'+k+':'+slot,0 if k=='notebook' else 27,speed,size,(65,41 if k=='car' else 46 if k=='police' else 48),lifetime=life,colors=((255,240,242),col),hitstun=22+gap,blockstun=13,knockback=0 if n>1 else 130,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,scaling_floor=.5,power=8 if sup else 3,spark='ultimate' if sup else 'heavy',level=level)
   m=AttackData(name,start,1,life+16 if not speed else 24,projectile=p,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(cid,slot,u,m) for u in (0,.17,.34,.48,.68,.84,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,y),bl_phase=i/4) for i,y in enumerate((0,.5,0,-.5))];poses['intro']=[dict(BASE,arm_f=(20,30)),dict(BASE,arm_f=(75,150)),dict(BASE)];poses['win']=[dict(BASE,arm_f=(25,150)),dict(BASE,lean=-4)]
 cloth=(179,159,125) if light else (163,39,62);skin=(239,199,164)
 rig=dict(banlight_sprite=cid,skin=skin,hair=(102,71,46) if light else (171,227,237),eye=(100,60,48) if light else (171,32,66),torso=cloth,under=cloth,belt=(66,43,38),arm_up=cloth,arm_lo=cloth,leg_up=cloth,leg_lo=cloth,boot=(45,45,47) if light else (105,29,44),armor=None,glove=None,aura=(224,42,60),scale=1.04 if light else 1.15,canvas_w=352)
 return CharacterData(id=cid,name='Light Yagami' if light else 'Ban',anime='Death Note' if light else 'Nanatsu no Taizai',title='Kira' if light else 'Snatch',accent=rig['aura'],rig=rig,moves=moves,poses=poses,stand_h=85 if light else 95,walk_speed=165 if light else 210,dash_speed=450 if light else 590)

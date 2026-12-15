"""Shoto: bespoke ice/fire arcade choreography, with video-inspired Last Arc."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS,ALIASES
BASE=dict(lean=3,hip=(0,0),head=(0,0),arm_f=(29,143),arm_b=(-12,112),leg_f=(22,-8),leg_b=(-24,-12),ground=True)
ROWS=[
('Palma de gelo','frost',1),('Chute flamejante','kickfire',1),('Combo meio-frio','dualrush',4),('Flame Burst','fireball',4),('Ice Wall','icewall',5),('Flashfreeze Heatwave','dualburst',12),
('Soco em avanço','dash',1),('Chute congelante','kickice',1),('Impacto ascendente','rise',3),('Hellfire Barrage','firewave',9),('Ice Slide','slide',4),('Flashfire Fist','firebeam',15),
('Palma baixa','frost',1),('Rasteira de gelo','sweep',1),('Pilar congelante','icepillar',4),('Chamas rasteiras','lowfire',5),('Ice Spikes','icewave',5),('Pilar de fogo','firepillar',12),
('Palma aérea','frost',1),('Chute aéreo','kickfire',1),('Descida congelante','drop',3),('Mergulho de gelo','slide',4),('Inferno aéreo','fireball',5),('Cristais aéreos','icepillar',5),('Tempestade térmica','dualburst',12),
('Soco diagonal','jab',1),('Chute diagonal','kickice',1),('Chama diagonal','lowfire',5),('Gelo descendente','icewave',5),('Erupção aérea','firepillar',12),('Projeção','throw',1),
('Flashfire — rajada','firebeam',15),('Glacier — congelamento','glacier',6),('Last Arc — 17 acertos','finale',17),('Flashfire aéreo','firebeam',15),('Glacier aéreo','glacier',6),('Last Arc aéreo','finale',17),
('Palma inicial','jab',1),('Palma fria','frost',1),('Palma quente','flame',1),('Impacto térmico','dualrush',1),('Chute baixo','sweep',1),('Chute de fogo','kickfire',1),('Chute de gelo','kickice',1)]
assert len(ROWS)==len(SLOTS)
TABLE=dict(zip(SLOTS,ROWS))
PROJ={'fireball':(95,64,510),'firewave':(145,82,420),'lowfire':(120,52,440),'icewall':(110,130,0),'icepillar':(118,175,0),'icewave':(155,105,380),'firepillar':(135,195,0),'dualburst':(220,160,0),'firebeam':(460,110,0),'glacier':(295,158,0),'finale':(640,160,0)}
def spec(slot):return TABLE.get(ALIASES.get(slot,slot),ROWS[0])
def pose_at(slot,u,m):
 from sprites import full,lerp_pose
 _,k,n=spec(slot);u=max(0,min(1,u));a=dict(BASE);b=dict(a,lean=-9,arm_f=(27,156),arm_b=(-26,94),leg_f=(30,-12));c=dict(a,lean=23,hip=(3,0),arm_f=(97,90),arm_b=(-31,75),leg_f=(39,-3),leg_b=(-32,-14))
 if k in ('flame','fireball','firewave','lowfire','firebeam','firepillar','kickfire'):
  b.update(arm_b=(-46,137),arm_f=(41,141));c.update(arm_b=(96,91),arm_f=(28,144))
 if k in ('icewall','icepillar','icewave','glacier'):
  b.update(lean=-10,arm_f=(22,164));c.update(lean=24,arm_f=(75,35),arm_b=(-35,81),leg_f=(42,-9))
 if k in ('firepillar','rise'):c.update(lean=-12,arm_b=(160,170) if k=='firepillar' else (22,138),arm_f=(32,140) if k=='firepillar' else (150,166))
 if k in ('kickfire','kickice','sweep','drop'):
  b.update(leg_f=(72,-36),lean=-8);c.update(lean=-15,leg_f=(104,90),arm_f=(34,130),arm_b=(-36,80))
  if k=='sweep':c.update(hip=(0,10),leg_f=(94,82),leg_b=(39,-60),lean=22)
  if k=='drop':c.update(lean=27,leg_f=(49,-40),arm_f=(54,28))
 if k in ('slide','dash'):b.update(lean=32,arm_f=(-32,68),arm_b=(-43,54),leg_f=(55,-15));c.update(lean=29,arm_f=(89,74),leg_f=(44,8),leg_b=(-42,-15))
 if k in ('dualburst','finale'):
  b.update(lean=-5,arm_f=(52,150),arm_b=(58,148));c.update(lean=15,arm_f=(94,86),arm_b=(91,95))
 def e(t):t=max(0,min(1,t));return t*t*(3-2*t)
 if u<.18:p=lerp_pose(full(a),full(b),e(u/.18))
 elif u<1/3:p=lerp_pose(full(b),full(c),e((u-.18)/(1/3-.18)))
 elif u<2/3:
  p=full(c);w=math.sin((u*3-1)*math.tau*min(9,n));p['lean']+=w*2
  if k=='dualrush':p.update(arm_f=(96,91) if w>=0 else (30,143),arm_b=(-30,72) if w>=0 else (96,91))
 else:p=lerp_pose(full(c),full(a),e((u-2/3)*3))
 if slot.startswith('cr'):p.update(hip=(2,8),leg_f=(68,-34),leg_b=(35,-60))
 if slot.startswith('air') or slot=='d_air_hv':p.update(ground=False,leg_f=p['leg_f'] if k in ('kickfire','kickice','drop') else (47,-31),leg_b=(-28,-44))
 p.update(shoto_kind=k,shoto_u=u)
 return full(p)
def build():
 moves={};poses={}
 for slot,(name,k,n) in TABLE.items():
  air=slot.startswith('air');low=slot.startswith(('cr','air_d')) or k in ('sweep','lowfire');sup='ult' in slot;combo=slot.startswith('combo');level='overhead' if air else 'low' if low else 'mid';gap=6 if n>1 else 0;start=6 if not sup else 18;moving=k in ('dash','slide','dualrush');reach=120 if moving else 82
  m=AttackData(name,start,(n-1)*gap+4,12 if not sup else 20,damage=47 if n==1 else 34,hitbox=(-8,54 if low else 82,reach,52 if low else 78),level=level,hitstun=24,blockstun=14,knockback=0 if n>1 or combo else 130,block_knockback=4 if n>1 else 35,hitstop=0 if n>1 else 4,rehit=gap,move_vx=680 if moving else 0,move_window=(0,start+2) if moving else None,hover_air=air,scaling_floor=.58,spark='ultimate' if sup else 'heavy' if n>1 else 'medium',cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k=='throw':m=AttackData(name,5,2,35,damage=115,is_throw=True,throw_range=45,throw_release=16,launch=(230,220),spark='heavy')
  if k in PROJ and not combo:
   w,h,speed=PROJ[k];gap=5 if n>1 else 0;life=(n-1)*gap+2;start=75 if k=='finale' else 38 if sup else 16;offset=48 if w<200 else w*.43
   pd=ProjectileData(f'shoto_new:{k}:{slot}',82 if k=='finale' else 60 if sup else 48,speed,(w,h),(offset,43),lifetime=life+(38 if speed else 0),power=9 if sup else 4,colors=((250,255,255),(255,108,33) if k.startswith(('fire','low')) or k=='finale' else (107,208,255)),level=level,hitstun=gap+22,blockstun=15,knockback=0,block_knockback=0,hitstop=0,rehit=gap,scaling_floor=.58,spark='heavy',shake=.32 if sup else .14)
   m=AttackData(name,start,1,life+20 if not speed else 19,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.16,.33,.48,.64,.82,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,.5*math.sin(i*math.tau/8))) for i in range(8)]
 poses['intro']=[dict(BASE,arm_f=(38,148),arm_b=(40,144)),dict(BASE,arm_f=(90,90),arm_b=(-50,60)),dict(BASE)]
 poses['win']=[dict(BASE,arm_f=(38,148),arm_b=(40,144))]
 rig=dict(shoto_new_sprite=True,skin=(239,201,173),hair=(222,228,234),eye=(72,144,163),torso=(34,43,89),under=(22,27,49),belt=(187,174,136),arm_up=(35,44,88),arm_lo=(239,201,173),glove=None,leg_up=(34,43,89),leg_lo=(30,39,83),boot=(226,229,224),armor=None,aura=(115,210,255),scale=1.04,canvas_w=300)
 return CharacterData(id='todoroki',name='Todoroki',anime='My Hero Academia',title='Half-Cold Half-Hot',accent=rig['aura'],rig=rig,moves=moves,poses=poses,walk_speed=172,back_speed=140,dash_speed=480,jump_velocity=500,stand_h=79)

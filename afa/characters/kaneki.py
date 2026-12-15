"""Three playable stages of Kaneki, with original arcade choreography."""
import math
from dataclasses import replace
from attacks import AttackData,ProjectileData
from characters.base import CharacterData
from characters.ninja_rework import SLOTS,ALIASES
BASE=dict(lean=2,hip=(0,0),head=(0,0),arm_f=(25,126),arm_b=(-19,75),leg_f=(23,-9),leg_b=(-26,-12),ground=True,kagune=0.,kaneki_phase=0.,kaneki_kind='idle')
# All kits follow the engine's slot order. Each stage has its own attack patterns.
KITS=[
'jab kick rush whip rise burst dash sweep rush lunge sweep spiral jab sweep rise thrust whip pillar jab kick drop dive whip lunge spiral drop kick thrust dive burst throw spiral barrage transform spiral barrage transform jab cross kick rise sweep dash drop',
'whip kick cross thrust sweep spiral lunge whip rush cross pillar barrage jab sweep rise whip cross burst whip kick drop dive thrust sweep spiral drop kick cross dive pillar throw barrage spiral transform barrage spiral transform whip cross lunge rise sweep whip drop',
'jab kick rush vortex whip barrage dash sweep rise thrust vortex spiral jab sweep rise cross pillar burst jab kick drop dive vortex lunge barrage drop kick thrust whip spiral throw vortex barrage finale spiral barrage finale jab cross whip lunge sweep rise drop']
NAMES={'jab':'Toque veloz','kick':'Chute','rush':'Sequência relâmpago','whip':'Arco de kagune','rise':'Ascensão','burst':'Explosão escarlate','dash':'Passo fantasma','sweep':'Varredura','lunge':'Investida de kagune','spiral':'Espiral de kagune','thrust':'Estocada de energia','pillar':'Coluna escarlate','drop':'Impacto descendente','dive':'Mergulho','throw':'Projeção','barrage':'Tempestade de kagune','cross':'Arco cruzado','transform':'Evolução','vortex':'Vórtice sombrio','finale':'Tempestade final'}
PROJ={'thrust':(100,62,530),'pillar':(128,180,0),'burst':(155,140,0),'spiral':(178,145,0),'barrage':(210,165,0),'vortex':(155,125,0),'finale':(245,190,0)}
assert all(len(k.split())==len(SLOTS) for k in KITS)
TABLE=[dict(zip(SLOTS,k.split())) for k in KITS]
def spec(slot,form=0):
 slot=ALIASES.get(slot,slot);k=TABLE[form].get(slot,'jab');sup='ult' in slot
 if k=='transform' and slot.startswith('air'):k='spiral' if form==0 else 'barrage'
 n=(1 if k in ('jab','kick','dash','sweep','throw','transform') else 2 if k in ('rise','drop','cross') else 4 if k in ('rush','whip','lunge','dive') else 5)
 if k in PROJ and sup:n={'thrust':8,'pillar':12,'burst':10,'spiral':15,'barrage':24,'vortex':18,'finale':32}[k]+(form*2 if k!='finale' else 0)
 if slot.startswith('combo'):n=1
 return NAMES[k],k,n

def pose_at(slot,u,m,form=0):
 from sprites import full,lerp_pose
 _,k,n=spec(slot,form);u=max(0,min(1,u));a=dict(BASE);b=dict(a,lean=-10,arm_f=(28,154),arm_b=(-36,90));c=dict(a,lean=24,hip=(4,0),arm_f=(96,92),arm_b=(-38,58),leg_f=(38,3),leg_b=(-33,-16))
 if k in ('kick','sweep'):b.update(leg_f=(72,-36),lean=-10);c.update(lean=-16,leg_f=(103,94),arm_f=(42,135),arm_b=(-39,65))
 if k=='sweep':c.update(hip=(0,10),leg_f=(95,84),leg_b=(44,-58),lean=25)
 if k=='rise':b.update(hip=(1,7),arm_f=(-35,15));c.update(lean=-11,arm_f=(142,165),leg_f=(53,-18))
 if k in ('drop','dive'):b.update(arm_f=(132,165),arm_b=(110,150),lean=-7);c.update(lean=35,hip=(4,7),arm_f=(55,30),arm_b=(66,48))
 if k in ('rush','dash','lunge'):b.update(lean=35,arm_f=(-42,25),arm_b=(-50,40),leg_f=(52,-25),leg_b=(-45,-22));c.update(lean=31,arm_f=(86,95))
 if k in ('whip','cross','thrust','spiral','barrage','vortex','pillar','burst','finale'):b.update(lean=-7,arm_f=(35,140),arm_b=(-15,105));c.update(lean=13,arm_f=(65,125),arm_b=(-30,85))
 if k in ('pillar','burst','finale'):c.update(lean=-4,arm_f=(57,160),arm_b=(-55,155),head=(0,-2))
 def ease(q):q=max(0,min(1,q));return q*q*(3-2*q)
 if u<.16:p=lerp_pose(full(a),full(b),ease(u/.16))
 elif u<1/3:p=lerp_pose(full(b),full(c),ease((u-.16)/(1/3-.16)))
 elif u<2/3:
  p=full(c);w=math.sin((u*3-1)*math.tau*max(1,n));p['lean']+=w*4
  if k=='rush':p.update(arm_f=(93,90) if w>=0 else (25,140),arm_b=(-30,70) if w>=0 else (93,90))
 else:p=lerp_pose(full(c),full(a),ease((u-2/3)*3))
 if slot.startswith('cr'):p.update(hip=(2,9),leg_f=(68,-34),leg_b=(35,-60))
 if slot.startswith('air') or slot=='d_air_hv':p.update(ground=False,leg_f=(48,-30),leg_b=(-28,-44))
 base=.72 if form else 0.;power=math.sin(math.pi*u)**.75 if k in ('whip','cross','lunge','thrust','spiral','barrage','vortex','pillar','burst','finale','dive') else base
 p.update(kagune=max(base,power),kaneki_kind=k,kaneki_phase=u*math.tau*2,kaneki_u=u)
 return full(p)

def build(form=0):
 form=max(0,min(2,int(form)));moves={};poses={}
 for slot in SLOTS:
  name,k,n=spec(slot,form);air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d') or k=='sweep';sup='ult' in slot;combo=slot.startswith('combo');level='overhead' if air else 'low' if low else 'mid';gap=5 if n>1 else 0;start=7 if not sup else 16;moving=k in ('rush','dash','lunge','dive')
  m=AttackData(name,start,(n-1)*gap+4,13 if not sup else 19,damage=(46+form*7 if n==1 else 26+form*3),hitbox=(-5,55 if low else 78,115 if k in ('whip','cross','lunge') else 88,52 if low else 76),level=level,hitstun=24,blockstun=14,knockback=0 if n>1 or combo else 145,block_knockback=5 if n>1 else 35,hitstop=0 if n>1 else 4,rehit=gap,move_vx=760+form*110 if moving else 0,move_window=(0,start) if moving else None,hover_air=air,scaling_floor=.58,spark='ultimate' if sup else 'heavy' if n>1 else 'medium',cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k=='throw':m=AttackData(name,5,2,35,damage=110,is_throw=True,throw_range=45,throw_release=16,launch=(230,220),spark='heavy')
  if k in PROJ and not combo:
   w,h,speed=PROJ[k];gap=4 if n>=12 else 6;life=(n-1)*gap+4;start=30 if sup else 14
   pd=ProjectileData(f'kaneki:{k}:{form}:{slot}',(35 if sup else 43)+form*4,speed,(w,h),(48 if w<160 else 78,43),lifetime=life+(50 if speed else 0),power=8 if sup else 4,colors=((255,236,242),(210,33,75)),level=level,hitstun=gap+20,blockstun=15,knockback=0,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,scaling_floor=.58,spark='ultimate' if sup else 'heavy')
   m=AttackData(name,start,1,life+18 if not speed else 20,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m,form) for u in (0,.16,.33,.48,.64,.82,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,.7*math.sin(i*math.tau/8)),kagune=.72 if form else 0,kaneki_phase=i*math.tau/8) for i in range(8)]
 poses['intro']=[intro_pose(i/12,form) for i in range(13)];poses['win']=[dict(BASE,arm_f=(38,163),kagune=.72 if form else 0)]
 rig=dict(kaneki_sprite=True,kaneki_form=form,skin=(229,193,167),hair=(218,226,232) if form<2 else (36,34,44),eye=(190,35,55),torso=(28,29,35),under=(30,30,38),belt=(65,66,75),arm_up=(24,25,30),arm_lo=(229,193,167),glove=None,leg_up=(212,216,217) if form==0 else (32,34,43),leg_lo=(212,216,217) if form==0 else (32,34,43),boot=(28,30,35),armor=None,aura=(220,36,70),canvas_w=320,scale=1.04)
 return CharacterData(id='kaneki',name='Ken Kaneki',anime='Tokyo Ghoul',title=('Cabelo branco','Kagune','Forma de cabelo preto')[form],accent=(218,39,75),moves=moves,poses=poses,rig=rig,walk_speed=193+form*22,back_speed=150+form*12,dash_speed=620+form*95,jump_velocity=510+form*20,stand_h=79,pushbox_w=34)
def intro_pose(u,form=0):
 return dict(BASE,arm_f=(28+15*math.sin(math.pi*u),125+42*math.sin(math.pi*u)),head=(0,-2*math.sin(math.pi*u)),kagune=max(.72 if form else 0,math.sin(math.pi*u)**2),kaneki_phase=u*math.tau,kaneki_kind='spiral')

"""Original arcade adaptation of the reference footage, three independent kits."""
import math
from dataclasses import replace
from characters.base import CharacterData
from characters.ninja_rework import SLOTS,ALIASES
from attacks import AttackData,ProjectileData
BASE=dict(lean=1,hip=(0,0),head=(0,0),arm_f=(24,117),arm_b=(-24,54),leg_f=(20,0),leg_b=(-22,-8),ground=True,sword_angle=-58.)
# 44 commands in engine order; each family has its own animation and effect.
NORMAL='slash kick rush gold blue green dash reverse rise crescent rush beam low sweep rise gold crescent pillar slash kick rush drop blue crescent pillar drop kick beam gold burst dash green beam pillar green beam burst slash reverse kick rise reverse dash drop'.split()
MARK='slash reverse rush dark red vortex dash kick rise dark red pillar low sweep rise vortex dark burst slash kick rush drop dark red vortex drop kick red dark pillar dash vortex storm burst vortex storm burst slash reverse dash rise reverse kick drop'.split()
ASSAULT='slash kick rush dark vortex storm dash reverse rise red dark pillar low sweep rise dark vortex storm slash kick rush drop red vortex storm drop kick dark red pillar dash storm finale vortex storm finale vortex slash reverse dash rise slash kick drop'.split()
LABELS={'slash':'Corte de Lostvayne','kick':'Chute giratório','rush':'Sequência veloz','gold':'Esfera dourada','blue':'Rajada azul','green':'Tempestade verde','dash':'Avanço instantâneo','reverse':'Corte reverso','rise':'Corte ascendente','crescent':'Crescente luminoso','beam':'Feixe de energia','low':'Corte rasteiro','sweep':'Varredura','pillar':'Coluna de energia','drop':'Corte descendente','burst':'Explosão de energia','dark':'Corte de escuridão','red':'Relâmpagos vermelhos','vortex':'Vórtice demoníaco','storm':'Tempestade demoníaca','finale':'Assalto final'}
EFFECTS={'gold','blue','green','crescent','beam','pillar','burst','dark','red','vortex','storm','finale'}
def spec(slot,form=0):
 slot=ALIASES.get(slot,slot); i=SLOTS.index(slot) if slot in SLOTS else 0
 k=(NORMAL,MARK,ASSAULT)[form][i]; sup='ult' in slot
 n=({'rush':5+form*3,'gold':4,'blue':9,'green':46,'crescent':3,'beam':26,'pillar':10,'burst':12,'dark':5+form*2,'red':17,'vortex':11+form*4,'storm':31 if form==1 else 49,'finale':115}.get(k,1))
 if k=='green' and not sup:n=25
 if k=='beam' and not sup:n=9
 if k=='storm' and not sup:n=19
 if slot.startswith('combo'):n=1
 return k,LABELS[k],n

def pose_at(slot,u,m,form=0):
 from sprites import full,lerp_pose
 k,_,n=spec(slot,form);a=full(BASE);b=full(dict(BASE,lean=-13,arm_f=(-30,135),arm_b=(25,120),sword_angle=-125.));c=full(dict(BASE,lean=23,arm_f=(92,91),arm_b=(-36,50),leg_f=(34,4),leg_b=(-34,-12),sword_angle=8.))
 if k=='reverse':b.update(sword_angle=65.,arm_f=(20,50));c.update(sword_angle=-60.,arm_f=(104,140),lean=-12)
 if k in ('kick','sweep'):b.update(leg_f=(65,-30));c.update(lean=-18,leg_f=(108,94),arm_f=(25,125),sword_angle=110.)
 if k=='rise':c.update(lean=-12,arm_f=(145,170),sword_angle=-87.)
 if k=='drop':b.update(arm_f=(145,170),sword_angle=-95.);c.update(lean=35,arm_f=(64,30),sword_angle=60.)
 if k=='low':c.update(hip=(0,9),arm_f=(74,58),sword_angle=25.)
 if k=='dash':b.update(lean=36,arm_f=(-40,25),leg_f=(50,-22),leg_b=(-40,-28),sword_angle=155.)
 if k in EFFECTS:
  b.update(lean=-6,arm_f=(44,143),arm_b=(42,136),sword_angle=-85.)
  c.update(lean=12,arm_f=(94,90),arm_b=(65,92),sword_angle=0.)
  if k in ('pillar','green','storm','finale'):c.update(lean=-4,arm_f=(145,165),arm_b=(118,152),sword_angle=-80.)
 def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
 if u<.16:p=lerp_pose(a,b,ease(u/.16))
 elif u<.33:p=lerp_pose(b,c,ease((u-.16)/.17))
 elif u<.67:
  p=dict(c);z=math.sin((u-.33)/.34*math.tau*max(1,min(n,8)))
  if k=='rush':p.update(arm_f=(90+22*z,95+25*z),arm_b=(35-50*z,90-30*z),sword_angle=5+75*z,lean=20+8*z)
  else:p.update(lean=c['lean']+z*2,sword_angle=c['sword_angle']+z*8)
 else:p=lerp_pose(c,a,ease((u-.67)/.33))
 if slot.startswith('cr_'):p.update(hip=(0,8),leg_f=(68,-35),leg_b=(34,-60))
 if slot.startswith('air_') or slot=='d_air_hv':p.update(ground=False,leg_f=(46,-29),leg_b=(-29,-40))
 p.update(meliodas_form=form,wing_phase=u*math.tau,draw_sword=k not in ('kick','sweep') and .12<u<.88)
 return p

def build(form=0):
 form=max(0,min(2,int(form)));moves={};poses={};cid='meliodas_assault' if form==2 else 'meliodas'
 for slot in SLOTS:
  k,name,n=spec(slot,form);air=slot.startswith('air_');low=slot.startswith('cr_') or k=='sweep';sup='ult' in slot;combo=slot.startswith('combo');gap=5 if n>1 else 0;start=7;level='overhead' if air else 'low' if low else 'mid'
  m=AttackData(name,start,(n-1)*gap+5,13,damage=48+form*9 if n==1 else 28+form*3,hitbox=(-5,60 if not low else 28,87+form*9,66 if not low else 38),level=level,hitstun=23,blockstun=13,knockback=20 if n>1 or combo else 170,block_knockback=10,hitstop=0 if n>1 else 4,rehit=gap,move_vx=850+form*90 if k in ('dash','rush') else 0,move_window=(0,start) if k in ('dash','rush') else None,hover_air=air,scaling_floor=.45,spark='heavy' if n>1 else 'medium',cancels=('lp','lk','hv','sp','sk','ult') if combo or slot in ('lp','lk') else ())
  if k in EFFECTS and not combo:
   gap=2 if k=='finale' else 3 if n>=25 else 5; life=(n-1)*gap+2
   size={'gold':(80,80),'blue':(240,65),'green':(220,240),'crescent':(75,125),'beam':(340,95),'pillar':(115,300),'burst':(175,160),'dark':(150,100),'red':(175,210),'vortex':(180,160),'storm':(250,260),'finale':(370,300)}[k]
   speed=500 if k in ('gold','crescent','dark') else 0;start=32 if sup else 13
   col={'gold':(255,203,52),'blue':(70,205,255),'green':(99,250,90),'crescent':(225,220,255),'beam':(92,188,255),'pillar':(206,125,255),'burst':(255,160,67),'dark':(106,47,170),'red':(246,52,65),'vortex':(166,42,234),'storm':(131,43,221),'finale':(244,39,78)}[k]
   p=ProjectileData('meliodas_video:'+k+':'+slot, (12 if n>=46 else 35)+form*3,speed,size,(50 if size[0]<180 else 95,48),lifetime=life+(65 if speed else 0),colors=((250,248,255),col),hitstun=gap+20,blockstun=15,knockback=0 if n>1 else 140,block_knockback=0,hitstop=0,rehit=gap if n>1 else 0,scaling_floor=.50,power=8 if sup else 3,spark='ultimate' if sup else 'heavy',level=level)
   m=AttackData(name,start,1,life+20 if not speed else 21,projectile=p,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
  moves[slot]=m;poses[slot]=[pose_at(slot,u,m,form) for u in (0,.16,.33,.48,.64,.82,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
 poses['idle']=[dict(BASE,hip=(0,y),meliodas_form=form,wing_phase=i*.7) for i,y in enumerate((0,.6,0,-.6))];poses['intro']=[dict(BASE,arm_f=(20,25)),dict(BASE,arm_f=(85,140)),dict(BASE)];poses['win']=[dict(BASE,arm_f=(10,20)),dict(BASE,lean=-4)]
 rig=dict(meliodas_sprite=True,meliodas_form=form,skin=(239,190,147),hair=(244,211,65),eye=(65,160,105),torso=(39,49,51),under=(235,235,214),belt=(111,71,38),arm_up=(235,235,214),arm_lo=(235,235,214),leg_up=(230,228,209),leg_lo=(230,228,209),boot=(32,43,42),armor=None,glove=None,aura=(180,60,241) if form else (255,212,72),scale=.91,canvas_w=320)
 return CharacterData(id=cid,name='Meliodas (Modo Assalto)' if form==2 else 'Meliodas',anime='Nanatsu no Taizai',title=('Lostvayne','Marca demoníaca','Modo Assalto')[form],accent=rig['aura'],rig=rig,moves=moves,poses=poses,stand_h=76,crouch_h=45,air_h=56,walk_speed=205+form*15,back_speed=156,dash_speed=610+form*40,jump_velocity=510)

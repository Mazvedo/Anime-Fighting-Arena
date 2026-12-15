"""Nezuko: original arcade adaptation of the supplied MUGEN footage."""
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from dataclasses import replace
import math

GUARD=dict(lean=3.,hip=(0,0),head=(1,0),arm_f=(12,105),arm_b=(-22,55),leg_f=(22,4),leg_b=(-22,-6))
def P(**kw): return {**GUARD,**kw}
# Keyframes are screen-space cartoon rig controls, independent of other fighters.
FRAMES={
 'paw':(P(lean=-7,arm_f=(-38,125),arm_b=(-20,92)),P(lean=17,arm_f=(98,90),arm_b=(-20,105)),P(lean=12,arm_f=(58,48),arm_b=(-35,85))),
 'back':(P(lean=-6,arm_f=(8,125),arm_b=(-50,140)),P(lean=18,arm_b=(91,92),arm_f=(-18,92)),P(lean=9,arm_b=(60,28),arm_f=(12,100))),
 'kick':(P(lean=-10,leg_f=(74,-78),arm_f=(18,140)),P(lean=-24,leg_f=(108,94),leg_b=(-8,-2),arm_f=(-55,82),arm_b=(22,106)),P(lean=6,leg_f=(65,-40),arm_f=(35,115))),
 'round':(P(lean=13,leg_f=(48,-65),arm_f=(65,135),arm_b=(-55,105)),P(lean=-24,leg_f=(95,90),leg_b=(-8,4),arm_f=(-75,30),arm_b=(62,105)),P(lean=20,leg_f=(54,4),arm_f=(38,110),arm_b=(-35,52))),
 'rise':(P(lean=26,leg_f=(55,-70),leg_b=(-46,-12),hip=(0,5)),P(lean=-22,leg_f=(150,156),leg_b=(-12,0),arm_f=(-35,102),arm_b=(30,110)),P(lean=-6,leg_f=(90,-36),arm_f=(24,110))),
 'low':(P(lean=35,hip=(0,7),leg_f=(77,-54),leg_b=(-38,-32)),P(lean=42,hip=(0,8),leg_f=(86,82),leg_b=(-50,-32),arm_f=(-20,40),arm_b=(-55,110)),P(lean=27,hip=(0,6),leg_f=(60,-30))),
 'drop':(P(lean=-12,leg_f=(133,156),leg_b=(-30,-48)),P(lean=35,leg_f=(12,6),leg_b=(-53,-70),arm_f=(78,92),arm_b=(-45,90)),P(lean=20,leg_f=(44,-30),leg_b=(-30,-10))),
 'run':(P(lean=42,leg_f=(60,-45),leg_b=(-52,-25),arm_f=(-45,65),arm_b=(38,100)),P(lean=49,leg_f=(84,69),leg_b=(-60,-21),arm_f=(72,95),arm_b=(-52,75)),P(lean=28,leg_f=(42,-26),leg_b=(-34,-15))),
 'cast':(P(lean=-8,arm_f=(26,152),arm_b=(10,112)),P(lean=13,arm_f=(100,96),arm_b=(-24,85)),P(lean=4,arm_f=(52,60),arm_b=(-24,55))),
 'charge':(P(lean=0,arm_f=(23,145),arm_b=(17,145)),P(lean=-4,arm_f=(54,100),arm_b=(-47,100)),P(lean=3,arm_f=(20,135),arm_b=(-18,105))),
}
# name, visual style, number of hits, hit interval, startup, damage, cost, drift, choreography
SPECS={
 'lp':('Toque demoníaco','normal',1,4,4,30,0,0,'paw'),
 'lk':('Chute rápido','normal',1,4,6,45,0,0,'kick'),
 'hv':('Chute giratório','kick',2,7,10,55,0,95,'round rise'),
 'sp':('Investida demoníaca','rush',4,7,11,36,20,240,'run paw round kick'),
 'sk':('Arte Demoníaca: explosão rosa','burst',1,5,13,120,24,0,'cast'),
 'ult':('Tempestade rosa','flare',9,5,18,40,55,0,'cast charge'),
 'f_lp':('Avanço veloz','normal',1,4,5,40,0,180,'paw'),
 'f_lk':('Chute em avanço','kick',1,5,7,57,0,200,'kick'),
 'f_hv':('Ascensão demoníaca','kick',2,7,9,57,0,120,'kick rise'),
 'f_sp':('Corrida e sequência','rush',5,6,12,32,26,275,'run back paw round kick'),
 'f_sk':('Erupção rosa','pillar',5,6,15,46,30,0,'cast'),
 'f_ult':('Explosão crescente','flare',9,5,20,43,65,0,'cast charge'),
 'cr_lp':('Ataque baixo','normal',1,4,4,29,0,0,'paw'),
 'cr_lk':('Rasteira','kick',1,4,6,44,0,0,'low'),
 'cr_hv':('Salto ascendente','kick',2,6,9,51,0,0,'low rise'),
 'cr_sp':('Giro rasteiro','kick',3,6,10,41,20,70,'low round kick'),
 'cr_sk':('Aura demoníaca','charge',0,1,6,0,0,0,'charge'),
 'cr_ult':('Pilar de energia rosa','pillar',7,6,20,46,60,0,'cast'),
 'air_lp':('Ataque aéreo','normal',1,4,4,33,0,0,'paw'),
 'air_lk':('Chute aéreo','kick',1,4,6,49,0,0,'kick'),
 'air_hv':('Giro aéreo','kick',2,7,8,52,0,0,'round drop'),
 'air_d_hv':('Queda veloz','kick',1,5,10,76,0,0,'drop'),
 'air_sp':('Rajada aérea','rush',4,6,10,34,20,0,'paw back kick drop'),
 'air_sk':('Explosão aérea','burst',1,5,10,114,24,0,'cast'),
 'air_ult':('Tempestade aérea','flare',8,5,16,44,55,0,'cast charge'),
 'air_d_lp':('Ataque descendente','normal',1,4,5,38,0,0,'back'),
 'air_d_lk':('Chute descendente','kick',1,5,7,54,0,0,'drop'),
 'air_d_sp':('Giro descendente','kick',4,6,9,35,24,0,'round drop kick'),
 'air_d_sk':('Erupção descendente','pillar',5,6,12,41,28,0,'cast'),
 'air_d_ult':('Explosão descendente','flare',9,5,17,41,65,0,'cast charge'),
 'throw':('Giro demoníaco','kick',1,4,7,100,0,0,'round'),
 'sk_ult':('Círculo de energia rosa','flare',12,5,23,34,85,0,'cast charge'),
 'sp_ult':('Despertar demoníaco','cinema',25,7,32,22,100,0,'run kick paw round back rise drop'),
 'hv_ult':('Sequência demoníaca','rush',12,6,18,32,85,190,'paw back kick round rise'),
 'air_sk_ult':('Círculo de energia aéreo','flare',12,5,12,32,85,0,'cast charge'),
 'air_sp_ult':('Despertar aéreo','cinema',25,7,25,20,100,0,'kick paw round back rise drop'),
 'air_hv_ult':('Sequência aérea','rush',12,6,9,30,85,0,'paw back kick round rise drop'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBOS={'combo_lp_1':'paw','combo_lp_2':'back','combo_lp_3':'kick','combo_lp_4':'round','combo_lk_1':'kick','combo_lk_2':'round','combo_lk_3':'rise'}
def spec(slot):
 return SPECS.get(ALIASES.get(slot,slot)) or (('Combo','kick' if COMBOS.get(slot) in ('kick','round','rise') else 'normal',1,5,4,0,0,0,COMBOS[slot]) if slot in COMBOS else None)
def mix(a,b,u):
 u=max(0,min(1,u));u=u*u*(3-2*u);p=dict(a)
 for k,v in b.items():
  x=a.get(k,v);p[k]=tuple(i+(j-i)*u for i,j in zip(x,v)) if isinstance(v,tuple) else x+(v-x)*u
 return p

def animation(slot,u,m):
 u=max(0.,min(1.,u));air=slot.startswith('air_') or slot=='d_air_hv';cfg=spec(slot)
 if not cfg:return dict(GUARD,ground=not air,nez_style='normal',nez_power=0.,nez_phase=0.)
 _,style,hits,gap,_,_,_,_,seq=cfg;keys=seq.split()
 if style=='charge':
  power=min(1,3*u,3*(1-u));p=mix(GUARD,FRAMES['charge'][1],power);phase=u*5
 elif style in ('burst','pillar','flare'):
  q=u*3;prep,accent,end=FRAMES['cast'];p=mix(GUARD,prep,q) if q<1 else mix(accent,end,q-1) if q<2 else mix(end,GUARD,q-2)
  power=min(1,max(0,(u-.18)*8),max(0,(1-u)*5));phase=u*6
 else:
  q=u*3;elapsed=max(0,(q-1)*m.active) if q<2 else m.active+(q-2)*m.recovery
  beat=min(max(0,hits-1),int(elapsed/max(1,gap)));part=(elapsed-beat*gap)/max(1,gap)
  prep,accent,end=FRAMES[keys[beat%len(keys)]]
  if q<1:p=mix(GUARD,prep,min(1,q*1.6));p=mix(p,accent,max(0,(q-.7)/.3));power=q*.6
  elif q<2:
   if part<.45:p=mix(accent,end,part/.45)
   elif beat<hits-1:p=mix(end,FRAMES[keys[(beat+1)%len(keys)]][0],(part-.45)/.55)
   else:p=mix(end,GUARD,min(1,(part-.45)/.55))
   power=.5+.5*max(0,1-part)
  else:p=mix(end,GUARD,min(1,(q-2)*1.4));power=max(0,1-(q-2)*2)
  phase=beat+part
 if slot.startswith('cr_') and style!='charge':p['hip']=(0,5);p['leg_b']=(-48,-25)
 p.update(ground=not air,nez_style=style,nez_power=power,nez_phase=phase,nez_u=u)
 return p

def build():
 moves={};poses={}
 for slot,(name,style,hits,gap,start,damage,cost,adv,seq) in SPECS.items():
  air=slot.startswith('air_');low=slot in ('cr_lp','cr_lk','cr_sp');rec=18 if cost>=50 else 12 if cost else 9
  if style=='charge':m=AttackData(name,start,66,10)
  elif style in ('burst','pillar','flare'):
   sz=(92,104) if style=='burst' else (72,166) if style=='pillar' else (146,146)
   proj=ProjectileData('nezuko:'+style,damage,330 if style=='burst' else 0,sz,(46,sz[1]*.47),lifetime=(hits-1)*gap+3 if hits>1 else 70,kind='ball',colors=((255,242,250),(246,29,115)),power=5 if cost<50 else 9,hitstun=22,blockstun=14,knockback=0 if hits>1 else 245,block_knockback=0 if hits>1 else 100,hitstop=0 if hits>1 else 7,rehit=gap if hits>1 else 0,spark='heavy',shake=.35,scaling_floor=.6,launch=None if hits>1 else (180,170))
   m=AttackData(name,start,max(5,(hits-1)*gap+1),rec,projectile=proj,projectile_frame=start,cost=cost,hover_air=air)
  else:
   reach=110 if style=='cinema' else 92 if style=='rush' else 62 if style=='kick' else 48
   m=AttackData(name,start,(hits-1)*gap+1 if hits>1 else 5,rec,damage=damage,hitbox=(-5,45 if low else 86,reach,45 if low else 82),level='low' if low else 'overhead' if air else 'mid',hitstun=22,blockstun=13,knockback=230 if cost else 150,block_knockback=0 if hits>1 else 75,hitstop=1 if hits>1 else 6,rehit=gap if hits>1 else 0,move_vx=adv,move_window=(0,start+3) if adv else None,launch=(190,190) if slot in ('hv','f_hv','cr_hv','air_d_hv') or cost>=50 else None,knockdown=cost>=50,hover_air=air,cost=cost,spark='heavy' if cost or hits>1 else 'medium',shake=.4 if cost>=50 else .15,scaling_floor=.5,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
  moves[slot]=m;poses[slot]=[animation(slot,u,m) for u in (0,1/3,.65,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=[animation(dst,u,moves[dst]) for u in (0,1/3,.65,1)]
 poses['idle']=[dict(GUARD,hip=(0,.7*math.sin(i*math.tau/8)),lean=3+math.sin(i*math.tau/8)) for i in range(8)]
 rig=dict(nezuko_sprite=True,skin=(244,216,198),hair=(39,30,37),hair_style='aizen',eye=(212,103,162),torso=(231,157,177),under=(53,39,46),belt=(155,73,94),arm_up=(53,39,46),arm_lo=(53,39,46),leg_up=(224,146,170),leg_lo=(55,43,52),boot=(229,207,198),glove=None,armor=None,aura=(255,42,119),canvas_w=204,scale=1.0,tz_style_finish=False)
 return CharacterData('nezuko','Nezuko Kamado','Demon Slayer','Arte Demoníaca',accent=(249,100,158),max_health=2500,walk_speed=182,dash_speed=490,jump_velocity=490,moves=moves,poses=poses,rig=rig)

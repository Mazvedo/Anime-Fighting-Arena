"""Akaza — original arcade animation and fictional Destructive Death effects."""
from attacks import AttackData
from characters.base import CharacterData
from dataclasses import replace
import math
GUARD=dict(lean=4.,head=(1,0),hip=(0,0),leg_f=(31,-9),leg_b=(-31,5),arm_f=(55,137),arm_b=(-33,120))
POSE={
 'jab':dict(GUARD,lean=17,arm_f=(91,93),arm_b=(-27,121)),
 'cross':dict(GUARD,lean=20,arm_b=(96,92),arm_f=(31,141)),
 'palm':dict(GUARD,lean=14,arm_f=(96,90),arm_b=(30,120)),
 'rise':dict(GUARD,lean=-12,arm_f=(123,172),arm_b=(20,127)),
 'kick':dict(GUARD,lean=-17,leg_f=(92,93),arm_f=(35,127)),
 'high':dict(GUARD,lean=-24,leg_f=(132,141),arm_b=(-52,80)),
 'spin':dict(GUARD,lean=-20,leg_b=(94,91),arm_f=(25,130)),
 'low':dict(GUARD,lean=25,leg_f=(75,60),leg_b=(-39,-12),arm_f=(25,118)),
 'dash':dict(GUARD,lean=32,leg_f=(43,-16),leg_b=(-52,-10),arm_f=(92,89),arm_b=(-60,30)),
 'slam':dict(GUARD,lean=37,leg_f=(59,-25),leg_b=(-42,-23),arm_f=(65,30),arm_b=(25,135)),
 'focus':dict(GUARD,lean=0,arm_f=(62,150),arm_b=(-58,126),leg_f=(34,-12),leg_b=(-34,12)),
 'open':dict(GUARD,lean=-5,arm_f=(66,86),arm_b=(-66,-105)),
}
# name, effects, impacts, spacing, anticipation, arcade damage, Ki, advance, pose sequence
SPECS={
 'lp':('Soco destrutivo','hit',1,5,4,54,0,0,'jab'),
 'lk':('Chute ascendente','arc',1,5,5,62,0,0,'high'),
 'hv':('Investida brutal','dash',3,5,7,39,0,200,'dash cross'),
 'sp':('Morte Destrutiva: Tipo Aéreo','wave',4,5,8,42,25,0,'palm cross'),
 'sk':('Agulha Compasso','field',4,5,10,32,25,0,'focus palm'),
 'ult':('Tipo Aniquilação','burst',12,4,14,23,50,100,'focus dash palm slam'),
 'f_lp':('Rajada curta','barrage',2,5,4,40,0,190,'jab cross'),
 'f_lk':('Chute giratório','arc',2,5,5,39,0,120,'spin kick'),
 'f_hv':('Avanço esmagador','dash',4,4,7,34,0,290,'dash slam'),
 'f_sp':('Tipo Caótico','barrage',10,3,9,20,25,80,'jab cross palm'),
 'f_sk':('Campo Compasso','field',6,5,12,28,25,0,'focus open palm'),
 'f_ult':('Tipo Destruição','ring',15,4,15,19,50,100,'dash cross high palm'),
 'cr_lp':('Toque rasteiro','hit',1,5,4,51,0,0,'jab'),
 'cr_lk':('Varredura','arc',1,5,5,60,0,0,'low'),
 'cr_hv':('Impacto ascendente','arc',3,5,7,40,0,0,'rise'),
 'cr_sp':('Tipo Esmagador','burst',5,5,10,33,25,0,'slam palm'),
 'cr_sk':('Fluxo giratório','ring',7,4,10,26,25,0,'spin low'),
 'cr_ult':('Impacto das Oito Camadas','burst',12,4,13,23,50,0,'focus slam'),
 'air_lp':('Soco aéreo','hit',1,5,4,55,0,0,'jab'),
 'air_lk':('Chute aéreo','arc',1,5,5,64,0,0,'kick'),
 'air_hv':('Rajada celeste','barrage',4,4,7,35,0,0,'cross jab'),
 'air_sp':('Tipo Aéreo: Rajada','wave',5,5,9,34,25,0,'palm cross'),
 'air_sk':('Tipo Pernas: Coroa','ring',7,4,10,26,25,0,'high spin'),
 'air_ult':('Coroa Celeste','ring',12,4,13,24,50,0,'rise kick palm'),
 'air_d_lp':('Impacto diagonal','hit',1,5,5,54,0,0,'slam'),
 'air_d_lk':('Chute descendente','arc',2,5,6,39,0,0,'kick low'),
 'air_d_hv':('Queda de energia','burst',3,5,8,42,0,0,'slam'),
 'air_d_sp':('Onda descendente','wave',5,5,10,35,25,0,'slam palm'),
 'air_d_sk':('Roda azul','ring',8,4,10,26,25,0,'spin kick'),
 'air_d_ult':('Aniquilação descendente','burst',12,5,13,23,50,0,'slam palm'),
 'throw':('Desvio','hit',1,5,5,90,0,0,'cross'),
 'sp_ult':('Morte Destrutiva: Brilho Azul Prateado','final',30,4,22,11,75,0,'focus jab cross palm high slam'),
 'sk_ult':('Compasso: Tempestade Azul','field',22,4,18,15,75,0,'focus open palm cross'),
 'hv_ult':('Aniquilação: Onda Final','burst',18,4,17,19,75,0,'focus dash slam palm'),
 'air_sp_ult':('Brilho Azul Prateado Celeste','final',22,4,13,14,75,0,'focus cross high palm'),
 'air_sk_ult':('Compasso Celeste','field',16,4,15,19,75,0,'focus palm spin'),
 'air_hv_ult':('Onda Final Celeste','burst',16,4,15,19,75,0,'slam cross palm'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBO_SPECS={}
for slot,seq in [('lp','jab cross rise palm'),('lk','low spin high')]:
 for i,key in enumerate(seq.split(),1):
  COMBO_SPECS[f'combo_{slot}_{i}']=(f'Encadeamento {i}', 'arc' if slot=='lk' or key=='rise' else 'hit',1,5,4,0,0,0,key)
def spec(slot):return SPECS.get(ALIASES.get(slot,slot)) or COMBO_SPECS.get(slot)
def mix(a,b,t):
 t=max(0,min(1,t));t=t*t*(3-2*t);return {k:tuple(x+(y-x)*t for x,y in zip(v,b[k])) if isinstance(v,tuple) else v+(b[k]-v)*t for k,v in a.items()}
def animation(slot,u,m):
 cfg=spec(slot);u=max(0.,min(1.,u));air=slot.startswith('air_') or slot=='d_air_hv'
 if not cfg:return dict(GUARD,ground=not air,ak_style='hit',ak_power=0.,ak_phase=0.,ak_u=u)
 _,style,hits,gap,start,damage,cost,adv,seq=cfg;keys=seq.split();prep=dict(GUARD,lean=-10,arm_f=(14,145),arm_b=(-45,110))
 if style in ('field','final'):prep=POSE['focus']
 if u<1/3:
  q=u*3;p=mix(GUARD,prep,min(1,q*1.5)) if q<.67 else mix(prep,POSE[keys[0]],(q-.67)/.33);power=max(0,(q-.65)/.35)*.45;phase=0.
 elif u<2/3:
  q=(u-1/3)*3;f=min(m.active-1e-7,q*m.active);i=min(hits-1,int(f/max(1,gap)));key=keys[min(len(keys)-1,i*len(keys)//hits)] if style=='final' else keys[i%len(keys)];frac=(f-i*gap)/max(1,gap) if hits>1 else q;frac=max(0,min(1,frac));nxt=keys[(i+1)%len(keys)] if i+1<hits else key
  p=mix(POSE[key],prep,frac*2) if frac<.5 else mix(prep,POSE[nxt],(frac-.5)*2);power=.5+.5*(1-frac);phase=i+frac
 else:
  q=(u-2/3)*3;last=animation(slot,2/3-1e-8,m);last={k:last[k] for k in GUARD};
  if air:last['leg_f']=(last['leg_f'][0]-12,last['leg_f'][1]+22);last['leg_b']=(last['leg_b'][0]+10,last['leg_b'][1]+25)
  p=mix(last,GUARD,q);power=max(0,.6*(1-q*2));phase=hits+q
 if air:p['leg_f']=(p['leg_f'][0]+12,p['leg_f'][1]-22);p['leg_b']=(p['leg_b'][0]-10,p['leg_b'][1]-25)
 if slot.startswith('cr_'):p['leg_f']=(max(48,p['leg_f'][0]),min(-20,p['leg_f'][1]));p['leg_b']=(min(-38,p['leg_b'][0]),p['leg_b'][1])
 return dict(p,ground=not air,ak_style=style,ak_power=power,ak_phase=phase,ak_u=u)
def build():
    moves={}; poses={}
    for slot,(name,style,hits,gap,start,damage,cost,adv,seq) in SPECS.items():
        air=slot.startswith('air_'); low=slot in ('cr_lp','cr_lk','cr_sp'); rec=20 if cost>=50 else 13 if cost else 10
        if style=='charge':
            m=AttackData(name,start,60,10)
        else:
            reach=245 if style in ('wave','rain','final','field') else 170 if style in ('dash','ring','burst') else 110 if style=='barrage' else 88
            m=AttackData(name,start,(hits-1)*gap+1 if hits>1 else 5,rec,damage=damage,
                         hitbox=(-12,48 if low else 145 if style=='rain' else 105,reach,46 if low else 145 if style=='rain' else 105),
                         level='low' if low else 'overhead' if air else 'mid',
                         hitstun=24,blockstun=14,knockback=245 if cost else 142,
                         block_knockback=8 if hits>1 else 62,hitstop=1 if hits>1 else 5,
                         rehit=gap if hits>1 else 0,
                         move_vx=adv,move_window=(0,start) if adv else None,
                         launch=(186,170) if cost or slot.endswith('hv') else None,
                         knockdown=bool(cost or slot.endswith('hv')),hover_air=air,cost=cost,
                         spark='heavy' if cost or hits>1 else 'medium',shake=.42 if cost>=50 else .14,
                         scaling_floor=.52,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
        moves[slot]=m; poses[slot]=[animation(slot,u,m) for u in (0,.35,.65,1)]
    for dst,src in ALIASES.items():
        moves[dst]=replace(moves[src]); poses[dst]=[animation(dst,u,moves[dst]) for u in (0,.35,.65,1)]
    poses['idle']=[dict(GUARD,lean=4+i,head=(1,0),hip=(0,i*.4)) for i in (0,1,0,-1)]
    poses['intro']=[dict(POSE['open']),dict(POSE['focus']),dict(GUARD)]
    poses['win']=[dict(POSE['open'],head=(1,-1)),dict(POSE['open'],head=(1,0),lean=-3)]
    rig=dict(akaza_sprite=True,scale=1.22,canvas_w=270,skin=(221,224,207),hair=(211,66,111),hair_style='aizen',eye=(255,197,56),torso=(204,218,200),under=(204,218,200),belt=(37,132,123),arm_up=(221,224,207),arm_lo=(221,224,207),leg_up=(224,224,234),leg_lo=(224,224,234),boot=(221,224,207),aura=(70,184,255),tz_style_finish=False)
    return CharacterData('akaza','Akaza','Demon Slayer','Morte Destrutiva',accent=(70,184,255),max_health=3750,walk_speed=218,dash_speed=710,jump_velocity=540,stand_h=94,crouch_h=62,moves=moves,poses=poses,rig=rig)

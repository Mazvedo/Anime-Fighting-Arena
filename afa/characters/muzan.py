"""Muzan: two persistent round forms, original arcade animations."""
import math
from dataclasses import replace
from attacks import AttackData
from characters.base import CharacterData
from characters.gyutaro import mix

GUARD=dict(lean=0.,head=(1,0),hip=(0,0),leg_f=(17,-4),leg_b=(-20,-7),arm_f=(24,118),arm_b=(-14,7))
FINAL=dict(GUARD,lean=14.,leg_f=(33,-20),leg_b=(-32,-15),arm_f=(40,85),arm_b=(-40,-20))
POSE={
 'palm':dict(lean=14,arm_f=(95,88),arm_b=(-25,30)),
 'sweep':dict(lean=23,arm_f=(65,25),arm_b=(-75,100),hip=(3,4)),
 'rise':dict(lean=-8,arm_f=(142,165),arm_b=(20,100),leg_f=(25,-7)),
 'dash':dict(lean=39,arm_f=(92,94),arm_b=(-80,-45),leg_f=(47,-25),leg_b=(-52,-22)),
 'wave':dict(lean=7,arm_f=(84,91),arm_b=(50,115)),
 'burst':dict(lean=-9,arm_f=(57,105),arm_b=(-65,-105),leg_f=(28,-10),leg_b=(-30,-10)),
 'low':dict(lean=32,hip=(2,9),leg_f=(64,-30),leg_b=(-42,-25),arm_f=(65,75)),
 'whip':dict(lean=18,arm_f=(87,70),arm_b=(-65,-40)),
 'net':dict(lean=1,arm_f=(92,120),arm_b=(-84,-112),leg_f=(39,-18),leg_b=(-36,-18)),
 'pillar':dict(lean=10,arm_f=(135,165),arm_b=(-42,15)),
 'storm':dict(lean=5,arm_f=(100,105),arm_b=(-92,-120)),
 'transform':dict(lean=-12,arm_f=(52,68),arm_b=(-52,-68),leg_f=(28,-10),leg_b=(-30,-10)),
}
# slot, human name, human style, hit count, final name, final style, hit count
ROWS=[
('lp','Toque carmesim','palm',1,'Extensão curta','whip',1),('lk','Corte de energia','sweep',1,'Crescente demoníaco','whip',2),('hv','Impacto ascendente','rise',2,'Extensões cruzadas','net',4),('sp','Avanço relâmpago','dash',3,'Chicotes carmesim','whip',5),('sk','Pulso carmesim','wave',4,'Rede de energia','net',6),('ult','Explosão demoníaca','burst',8,'Tempestade carmesim','storm',12),
('f_lp','Passo veloz','dash',1,'Investida sombria','dash',2),('f_lk','Corte reverso','sweep',2,'Arco duplo','whip',3),('f_hv','Sequência veloz','dash',4,'Extensões em sequência','net',5),('f_sp','Clarão avançado','wave',5,'Rajada de extensões','whip',7),('f_sk','Onda de pressão','burst',5,'Cerco carmesim','net',8),('f_ult','Erupção vermelha','pillar',10,'Pilares demoníacos','pillar',15),
('cr_lp','Toque baixo','low',1,'Arco rasteiro','low',1),('cr_lk','Varredura de aura','sweep',2,'Extensão rasteira','whip',2),('cr_hv','Clarão ascendente','rise',3,'Ascensão carmesim','pillar',4),('cr_sp','Onda rasteira','wave',4,'Rede rasteira','net',5),('cr_sk','Pulso circular','burst',5,'Círculo de extensões','net',7),('cr_ult','Coluna de energia','pillar',9,'Erupção do abismo','pillar',12),
('air_lp','Toque aéreo','palm',1,'Extensão aérea','whip',1),('air_lk','Corte aéreo','sweep',2,'Crescente aéreo','whip',2),('air_hv','Impacto celeste','rise',3,'Rede celeste','net',5),('air_d_hv','Queda carmesim','low',2,'Queda de energia','pillar',4),('air_sp','Avanço celeste','dash',4,'Extensão celeste','whip',6),('air_sk','Pulso no ar','wave',5,'Cerco aéreo','net',7),('air_ult','Explosão celeste','burst',9,'Tempestade celeste','storm',12),
('air_d_lp','Toque descendente','palm',1,'Extensão diagonal','whip',1),('air_d_lk','Corte descendente','sweep',2,'Arco descendente','whip',3),('air_d_sp','Mergulho carmesim','dash',4,'Mergulho demoníaco','dash',6),('air_d_sk','Onda descendente','wave',5,'Rede descendente','net',7),('air_d_ult','Erupção descendente','pillar',10,'Cataclismo descendente','pillar',12),('throw','Desvio de energia','sweep',1,'Desvio carmesim','whip',1),
('sk_ult','Domínio carmesim','storm',18,'Abismo carmesim','net',26),('sp_ult','Sequência do rei demônio','storm',24,'Catástrofe demoníaca','storm',32),('hv_ult','Transformação demoníaca','transform',1,'Erupção final','pillar',22),('air_sk_ult','Domínio celeste','storm',14,'Abismo celeste','net',22),('air_sp_ult','Sequência celeste','storm',18,'Catástrofe celeste','storm',24),('air_hv_ult','Clarão final aéreo','pillar',12,'Erupção final aérea','pillar',18)]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBOS={'combo_lp_1':('Toque rápido','palm','Extensão curta','whip'),'combo_lp_2':('Reverso','sweep','Extensão reversa','net'),'combo_lp_3':('Clarão ascendente','rise','Arco ascendente','pillar'),'combo_lp_4':('Avanço final','dash','Extensão final','whip'),'combo_lk_1':('Onda curta','wave','Crescente baixo','low'),'combo_lk_2':('Giro de energia','sweep','Círculo carmesim','net'),'combo_lk_3':('Pulso final','burst','Erupção curta','pillar')}
TABLE={r[0]:r for r in ROWS}
def spec(slot,form=0):
 slot=ALIASES.get(slot,slot)
 if slot in COMBOS:
  v=COMBOS[slot];return v[form*2],v[form*2+1],1
 r=TABLE.get(slot)
 return tuple(r[1+form*3:4+form*3]) if r else ('Energia','palm',1)

def animation(slot,u,m,form=0):
 name,style,hits=spec(slot,form);g=FINAL if form else GUARD;u=max(0,min(1,u));air=slot.startswith('air_') or slot=='d_air_hv'
 keys={'storm':('net','wave','pillar','burst'),'net':('whip','net','rise'),'whip':('whip','sweep','rise'),'dash':('dash','palm'),'transform':('transform',)}.get(style,(style,))
 def target(key):return dict(g,**POSE[key])
 if u<1/3:
  q=u*3;p=mix(g,target(keys[0]),q);power=max(0,q-.48)*1.3;phase=0
 elif u<2/3:
  q=(u-1/3)*3;f=min(m.active-1e-6,q*m.active);gap=max(1,m.rehit or m.active);i=int(f/gap);frac=(f%gap)/gap;phase=i+frac
  a=target(keys[i%len(keys)]);b=target(keys[(i+1)%len(keys)]);p=mix(a,b,frac*.6);power=.72+.28*math.cos(frac*math.pi/2)
 else:
  q=(u-2/3)*3;p=mix(target(keys[-1]),g,q);power=max(0,.65*(1-q*1.5));phase=hits+q
 if air:p['leg_f']=(p['leg_f'][0]+20,p['leg_f'][1]-28);p['leg_b']=(p['leg_b'][0]-15,p['leg_b'][1]-32)
 if slot.startswith('cr_'):p['hip']=(2,8);p['leg_f']=(max(44,p['leg_f'][0]),-28);p['leg_b']=(-40,-25)
 return dict(p,ground=not air,muzan_style=style,muzan_power=power,muzan_phase=phase,muzan_u=u)

def build(form=0):
 moves={};poses={};g=FINAL if form else GUARD
 for r in ROWS:
  slot=r[0];name,style,hits=spec(slot,form);air=slot.startswith('air_');low=slot.startswith('cr_') and slot.endswith(('lp','lk','sp'));cost=75 if slot.endswith(('sp_ult','sk_ult','hv_ult')) else 50 if slot.endswith('ult') else 25 if slot.endswith(('sp','sk')) else 0
  gap=4 if hits>8 else 5;start=8 if cost>=50 else 6 if cost else 5;rec=20 if cost>=50 else 13 if cost else 10
  reach=(195 if style in ('net','storm','pillar','whip') and form else 155 if cost or style=='dash' else 105);adv=230 if style=='dash' and not air else 0
  damage=round((52 if hits==1 else 38 if hits<7 else 28)*(1.12 if form else 1));active=(hits-1)*gap+1 if hits>1 else 5
  if style=='transform':start,active,rec,reach,damage=24,5,22,115,65
  m=AttackData(name,start,active,rec,damage=damage,hitbox=(-25 if style in ('burst','transform','net','storm') else -8,48 if low else 110,reach,46 if low else 110),level='low' if low else 'overhead' if air else 'mid',hitstun=24,blockstun=14,knockback=235 if cost else 140,block_knockback=8 if hits>1 else 60,hitstop=1 if hits>1 else 5,rehit=gap if hits>1 else 0,move_vx=adv,move_window=(0,start) if adv else None,launch=(155,170) if cost and style!='transform' else None,knockdown=bool(cost),hover_air=air,cost=cost,spark='heavy' if cost or hits>1 else 'medium',shake=.4 if cost>=50 else .12,scaling_floor=.50,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
  moves[slot]=m;poses[slot]=[animation(slot,u,m,form) for u in (0,1/3,.55,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=[animation(dst,u,moves[dst],form) for u in (0,1/3,.55,1)]
 poses['idle']=[dict(g,head=(1,v),hip=(0,.3*v)) for v in (0,-1,0,1)]
 poses['intro']=[dict(g,head=(0,2),arm_f=(0,10)),dict(g,arm_f=(65,135)),dict(g)]
 poses['win']=[dict(g,lean=-3,arm_f=(65,140),head=(1,-1)),dict(g,lean=-2,arm_f=(65,135),head=(1,0))]
 rig=dict(muzan_sprite=True,muzan_form=form,scale=1.17,canvas_w=380,skin=(235,217,204),hair=(38,31,40) if not form else (227,232,233),hair_style='aizen',eye=(223,57,79),torso=(220,215,226),under=(42,34,46),belt=(58,42,55),arm_up=(222,215,226),arm_lo=(222,215,226),leg_up=(213,209,225),leg_lo=(213,209,225),boot=(100,64,45),aura=(230,38,66))
 return CharacterData('muzan','Muzan Kibutsuji','Demon Slayer','Forma final' if form else 'Rei dos Demônios',accent=(230,38,66),max_health=4100,walk_speed=225 if form else 184,dash_speed=660 if form else 520,jump_velocity=525,stand_h=91,crouch_h=58,moves=moves,poses=poses,rig=rig)

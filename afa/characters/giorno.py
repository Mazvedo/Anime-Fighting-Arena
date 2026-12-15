"""Giorno and two persistent Stand forms. Original procedural arcade moves."""
import math
from dataclasses import replace
from attacks import AttackData
from characters.base import CharacterData
from characters.gyutaro import mix
GUARD=dict(lean=-6,head=(0,0),hip=(0,0),leg_f=(22,-4),leg_b=(-25,-6),arm_f=(36,65),arm_b=(-12,10))
# Each row: command, base name/style/hits, Requiem name/style/hits.
ROWS=[
('lp','Toque dourado','punch',1,'Requiem: toque','palm',1),('lk','Chute do Stand','kick',1,'Requiem: arco','kick',2),('hv','MUDA ascendente','rise',2,'Pulso ascendente','pulse',3),('sp','Semente da vida','life',3,'Raio de luz','beam',5),('sk','MUDA MUDA','rush',9,'Requiem: sequência','rush',12),('ult','Explosão de vida','garden',12,'Retorno a Zero','zero',8),
('f_lp','Passo dourado','dash',1,'Passo Requiem','dash',2),('f_lk','Chute reverso','kick',2,'Arco de luz','pulse',3),('f_hv','Investida MUDA','rush',4,'Avanço Requiem','dash',5),('f_sp','Crescimento veloz','life',5,'Onda dourada','beam',6),('f_sk','Rajada dourada','rush',12,'Cerco de luz','orbit',14),('f_ult','Jardim luminoso','garden',16,'Vórtice Requiem','orbit',20),
('cr_lp','Toque baixo','punch',1,'Pulso baixo','palm',1),('cr_lk','Varredura dourada','kick',1,'Arco rasteiro','kick',2),('cr_hv','Ascensão dourada','rise',3,'Pilar Requiem','pillar',4),('cr_sp','Raízes da vida','life',4,'Raio rasteiro','beam',5),('cr_sk','Restauração','garden',3,'Anel de retorno','zero',5),('cr_ult','Floresta dourada','garden',12,'Colunas de luz','pillar',15),
('air_lp','Toque no ar','punch',1,'Requiem aéreo','palm',1),('air_lk','Chute aéreo','kick',1,'Arco aéreo','kick',2),('air_hv','MUDA celeste','rise',3,'Ascensão celeste','pulse',4),('air_d_hv','Queda dourada','slam',2,'Queda Requiem','pillar',4),('air_sp','Sementes celestes','life',3,'Raio celeste','beam',6),('air_sk','MUDA aéreo','rush',8,'Órbita celeste','orbit',12),('air_ult','Aurora da vida','garden',12,'Zero celeste','zero',10),
('air_d_lp','Toque diagonal','punch',1,'Pulso diagonal','palm',2),('air_d_lk','Chute descendente','kick',2,'Arco descendente','kick',3),('air_d_sp','Vida descendente','life',4,'Raio descendente','beam',6),('air_d_sk','MUDA descendente','rush',9,'Cerco descendente','orbit',12),('air_d_ult','Jardim descendente','garden',12,'Pilar descendente','pillar',16),('throw','Reversão dourada','palm',1,'Reversão Requiem','zero',2),
('sp_ult','MUDA: tempestade dourada','superrush',100,'Retorno a Zero: infinito','zero',24),('sk_ult','Criação da vida','garden',24,'Requiem: tempestade luminosa','superrush',160),('hv_ult','Flecha: transformação Requiem','transform',1,'Requiem: destino absoluto','orbit',32),('air_sp_ult','MUDA: tempestade celeste','superrush',48,'Retorno celeste','zero',20),('air_sk_ult','Jardim celeste','garden',20,'Tempestade Requiem aérea','superrush',80),('air_hv_ult','Impacto dourado celeste','pillar',16,'Destino celeste','orbit',24)]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBOS={
'combo_lp_1':('Toque Gold Experience','punch','Toque Requiem','palm'), 'combo_lp_2':('MUDA cruzado','punch','Pulso cruzado','pulse'), 'combo_lp_3':('MUDA rápido','rush','Requiem rápido','rush'), 'combo_lp_4':('Ascensão da vida','rise','Ascensão Requiem','pillar'), 'combo_lk_1':('Chute dourado','kick','Chute Requiem','kick'), 'combo_lk_2':('Chute reverso','kick','Arco de luz','pulse'), 'combo_lk_3':('MUDA final','slam','Pulso final','zero')}
TABLE={r[0]:r for r in ROWS}
def spec(slot,form=0):
 slot=ALIASES.get(slot,slot)
 if slot in COMBOS:
  v=COMBOS[slot];return v[2*form],v[2*form+1],1
 return tuple(TABLE[slot][1+3*form:4+3*form])
def animation(slot,u,m,form=0):
 _,style,hits=spec(slot,form);u=max(0.,min(1.,u));air=slot.startswith('air_') or slot=='d_air_hv';low=slot.startswith(('cr_','air_d_'))
 active=1/3<=u<2/3; q=max(0.,min(1.,(u-1/3)*3)); strength=max(0.,min(1.,u*5,(1-u)*5)); phase=q*max(1,m.active); rush=style in ('rush','superrush'); kick=style=='kick'; stationary=style in ('zero','transform','garden','orbit')
 p=dict(GUARD,ground=not air,lean=(12 if style=='dash' else -7 if stationary else 5)*strength,hip=(2*strength,0),arm_f=(28,45),arm_b=(-15,20),sp_hover_x=26+15*strength,sp_hover_y=-18+ (10 if low else 0),sp_punch=active and not kick and not stationary,sp_kick=active and kick,ora_barrage=active and rush,sp_ext=18+12*strength,sp_kick_ext=22*strength,ora_phase=phase*.65,g_power=strength,g_style=style,g_phase=phase,g_active=active,g_u=u,g_form=form)
 if low:p.update(hip=(2,7),leg_f=(58,-32),leg_b=(-36,-25))
 if air:p.update(leg_f=(45,-35),leg_b=(-28,-50))
 if style in ('rise','pillar'):p.update(sp_hover_y=-29,arm_f=(65,135),lean=-7)
 if style=='slam':p.update(sp_hover_y=-4,lean=20,arm_f=(55,45))
 if stationary:p.update(arm_f=(54,150),arm_b=(-17,45),sp_hover_x=28)
 if style=='transform':p.update(arm_f=(65,160),lean=-9,sp_hover_y=-24)
 return p

def build(form=0):
 moves={};poses={}
 for r in ROWS:
  slot=r[0];name,style,hits=spec(slot,form);air=slot.startswith('air_');low=slot.startswith('cr_') and slot.endswith(('lp','lk','sp'));cost=75 if slot.endswith(('sp_ult','sk_ult','hv_ult')) else 50 if slot.endswith('ult') else 25 if slot.endswith(('sp','sk')) else 0
  gap=2 if hits>=48 else 4 if hits>=8 else 5;start=10 if cost>=50 else 7 if cost else 5;rec=23 if cost>=50 else 14 if cost else 9;active=(hits-1)*gap+1 if hits>1 else 5
  reach=155 if cost else 105; reach=230 if style in ('beam','garden','orbit','zero','pillar') else reach
  damage=3 if hits>=80 else 5 if hits>=48 else 20 if hits>=12 else 37 if hits>1 else 56
  if form:damage=round(damage*1.18)
  adv=240 if style=='dash' and not air else 0
  if style=='transform':start,active,rec,damage,reach=24,5,25,0,0
  m=AttackData(name,start,active,rec,damage=damage,hitbox=None if style=='transform' else (-18,48 if low else 112,reach,48 if low else 112),level='low' if low else 'overhead' if air else 'mid',hitstun=24,blockstun=14,knockback=220 if cost else 135,block_knockback=8 if hits>1 else 55,hitstop=0 if hits>=48 else 1 if hits>1 else 5,rehit=gap if hits>1 else 0,move_vx=adv,move_window=(0,start) if adv else None,launch=(150,160) if cost and style!='transform' else None,knockdown=bool(cost and style!='transform'),hover_air=air,cost=cost,spark='ultimate' if cost>=75 else 'heavy' if cost else 'medium',shake=.4 if cost>=50 else .12,scaling_floor=.48,invuln=(0,start+active-1) if style=='zero' else (0,12) if style=='transform' else None,life_drain=.45 if not form and slot=='cr_sk' else 0.,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
  moves[slot]=m;poses[slot]=[animation(slot,u,m,form) for u in (0,1/3,.55,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=[animation(dst,u,moves[dst],form) for u in (0,1/3,.55,1)]
 poses['idle']=[GUARD,dict(GUARD,head=(0,-1),arm_f=(37,66))]
 poses['intro']=[dict(GUARD,arm_f=(15,15)),dict(GUARD,arm_f=(75,145),lean=-10),GUARD]
 poses['win']=[dict(GUARD,arm_f=(62,150),lean=-9),dict(GUARD,arm_f=(60,148),lean=-8)]
 rig=dict(giorno_stand=True,giorno_form=form,scale=1.08,canvas_w=320,skin=(238,193,158),hair=(239,192,58),hair_style='giorno',eye=(56,159,115),torso=(157,65,154),under=(105,37,111),belt=(212,159,49),arm_up=(157,65,154),arm_lo=(157,65,154),leg_up=(124,48,138),leg_lo=(124,48,138),boot=(60,24,71),aura=(255,209,78))
 return CharacterData('giorno','Giorno Giovanna',"JoJo's Bizarre Adventure",'Gold Experience Requiem' if form else 'Gold Experience',accent=(245,199,68),max_health=2300,walk_speed=160 if not form else 182,back_speed=126,dash_speed=420 if not form else 480,jump_velocity=475,moves=moves,poses=poses,rig=rig)

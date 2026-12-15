"""Josuke Higashikata (Gappy) / Soft & Wet, original procedural arcade moves."""
import math
from dataclasses import replace
from attacks import AttackData
from characters.base import CharacterData
GUARD=dict(lean=-4,head=(0,0),hip=(0,0),leg_f=(24,-6),leg_b=(-25,-7),arm_f=(22,125),arm_b=(-22,110))
ROWS=[
('lp','Toque de Soft & Wet','punch',1),('lk','Chute de Soft & Wet','kick',1),('hv','Ascensão de bolhas','rise',2),('sp','Bolha ascendente','thread',2),('sk','ORA ORA: rajada','rush',10),('ult','Bolha de plunder','web',14),
('f_lp','Passo de bolha','dash',1),('f_lk','Arco giratório','kick',2),('f_hv','Investida de Soft & Wet','dash',4),('f_sp','Bolhas em avanço','thread',3),('f_sk','ORA em avanço','rush',12),('f_ult','Mar de bolhas','web',18),
('cr_lp','Toque baixo','punch',1),('cr_lk','Varredura','kick',1),('cr_hv','Pilar de bolhas','rise',3),('cr_sp','Bolha rasteira','thread',2),('cr_sk','Espiral de bolhas','orbit',6),('cr_ult','Coluna de Soft & Wet','pillar',16),
('air_lp','Toque aéreo','punch',1),('air_lk','Chute aéreo','kick',1),('air_hv','Ascensão celeste','rise',3),('air_d_hv','Queda de Soft & Wet','slam',3),('air_sp','Bolha celeste','thread',2),('air_sk','ORA aéreo','rush',9),('air_ult','Rede celeste','web',15),
('air_d_lp','Toque diagonal','punch',1),('air_d_lk','Arco descendente','kick',2),('air_d_sp','Bolhas descendentes','thread',3),('air_d_sk','ORA descendente','rush',10),('air_d_ult','Coluna descendente','pillar',16),('throw','Reversão de bolha','orbit',2),
('sp_ult','ORA ORA: sequência de bolhas','superrush',40),('sk_ult','Soft & Wet: Go Beyond','superweb',24),('hv_ult','Soft & Wet: Pilar de luz','pillar',12),('air_sp_ult','ORA celeste','superrush',40),('air_sk_ult','Trama celeste','superweb',60),('air_hv_ult','Turbilhão celeste','orbit',24)]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBOS={'combo_lp_1':('Soft & Wet: toque','punch',1),'combo_lp_2':('Soft & Wet: cruzado','punch',1),'combo_lp_3':('Soft & Wet: ORA','rush',1),'combo_lp_4':('Soft & Wet: ascensão','rise',1),'combo_lk_1':('Chute lateral','kick',1),'combo_lk_2':('Arco reverso','kick',1),'combo_lk_3':('Soft & Wet: impacto','slam',1)}
TABLE={r[0]:r[1:] for r in ROWS}
def spec(slot):return COMBOS[slot] if slot in COMBOS else TABLE[ALIASES.get(slot,slot)]
def animation(slot,u,m):
 _,style,hits=spec(slot);u=max(0.,min(1.,u));air=slot.startswith('air_') or slot=='d_air_hv';low=slot.startswith(('cr_','air_d_'))
 active=1/3<=u<2/3;q=max(0.,min(1.,(u-1/3)*3));power=max(0.,min(1.,u*6,(1-u)*6));phase=q*max(1,m.active);rush=style in ('rush','superrush','superweb');kick=style=='kick';stationary=style in ('web','orbit','pillar');
 p=dict(GUARD,ground=not air,lean=(17 if style=='dash' else -7 if stationary else 5)*power,hip=(2*power,0),arm_f=(28+20*power,125),arm_b=(-20,110),sp_hover_x=25+14*power,sp_hover_y=-18,sp_punch=active and not kick and not stationary,sp_kick=active and kick,ora_barrage=active and rush,sp_ext=18+10*power,sp_kick_ext=20*power,ora_phase=phase*.8,j_power=power,j_style=style,j_phase=phase,j_active=active,j_u=u,stand_u=u)
 if low:p.update(hip=(2,7),leg_f=(58,-32),leg_b=(-36,-25),sp_hover_y=-9)
 if air:p.update(leg_f=(45,-35),leg_b=(-28,-50))
 if style in ('rise','pillar'):p.update(sp_hover_y=-27,arm_f=(65,150),lean=-8)
 if style=='slam':p.update(sp_hover_y=-4,lean=19,arm_f=(55,45))
 if style in ('web','superweb','orbit'):p.update(arm_f=(74,95),arm_b=(-30,135),sp_hover_x=35)
 if style=='thread':p.update(arm_f=(83,88),arm_b=(-25,110))
 return p

def build():
 moves={};poses={}
 for slot,name,style,hits in ROWS:
  air=slot.startswith('air_');low=slot.startswith('cr_') and slot.endswith(('lp','lk','sp'));cost=75 if slot.endswith(('sp_ult','sk_ult','hv_ult')) else 50 if slot.endswith('ult') else 25 if slot.endswith(('sp','sk')) else 0
  gap=2 if hits>=40 else 4 if hits>=8 else 5;start=10 if cost>=50 else 7 if cost else 5;rec=23 if cost>=50 else 14 if cost else 9;active=(hits-1)*gap+1 if hits>1 else 5
  reach=175 if cost else 108;reach=235 if style in ('thread','web','superweb','pillar','orbit') else reach
  damage=4 if hits>=100 else 8 if hits>=40 else 18 if hits>=12 else 31 if hits>1 else 60
  adv=260 if style=='dash' and not air else 0
  m=AttackData(name,start,active,rec,damage=damage,hitbox=(-18,48 if low else 112,reach,48 if low else 112),level='low' if low else 'overhead' if air else 'mid',hitstun=24,blockstun=14,knockback=220 if cost else 135,block_knockback=8 if hits>1 else 55,hitstop=0 if hits>=40 else 1 if hits>1 else 5,rehit=gap if hits>1 else 0,move_vx=adv,move_window=(0,start) if adv else None,launch=(150,160) if cost else None,knockdown=bool(cost),hover_air=air,cost=cost,spark='ultimate' if cost>=75 else 'heavy' if cost else 'medium',shake=.4 if cost>=50 else .12,scaling_floor=.48,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
  moves[slot]=m;poses[slot]=[animation(slot,u,m) for u in (0,1/3,.55,1)]
 for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=[animation(dst,u,moves[dst]) for u in (0,1/3,.55,1)]
 poses['idle']=[GUARD,dict(GUARD,head=(0,-1),arm_f=(24,126))]
 poses['intro']=[dict(GUARD,arm_f=(5,20),lean=-8),dict(GUARD,arm_f=(75,150),arm_b=(-15,25)),GUARD]
 poses['win']=[dict(GUARD,arm_f=(15,150),arm_b=(-20,20),lean=-10),dict(GUARD,arm_f=(18,148),lean=-9)]
 rig=dict(gappy_stand=True,scale=1.04,canvas_w=320,skin=(231,186,143),hair=(31,36,42),hair_style='gappy',eye=(74,153,91),torso=(236,239,244),under=(28,90,160),belt=(191,143,68),arm_up=(231,186,143),arm_lo=(231,186,143),leg_up=(224,231,239),leg_lo=(224,231,239),boot=(32,132,65),aura=(65,170,255))
 return CharacterData('gappy','Josuke Higashikata (Gappy)',"JoJo's Bizarre Adventure",'Soft & Wet',accent=(63,195,255),max_health=2200,walk_speed=166,back_speed=132,dash_speed=435,jump_velocity=490,moves=moves,poses=poses,rig=rig)

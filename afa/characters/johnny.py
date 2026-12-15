"""Johnny Joestar / Tusk Act 4, seated Stand fighter."""
import math
from dataclasses import replace
from attacks import AttackData
from characters.base import CharacterData

# Johnny permanece sentado no sprite, mas a hitbox segue padrão de personagem em pé.
GUARD=dict(lean=-11,head=(0,0),hip=(-4,7),leg_f=(78,20),leg_b=(-62,28),arm_f=(42,112),arm_b=(-22,86))
ROWS=[
('lp','Toque de unha','punch',1),('lk','Chute curto sentado','kick',1),('hv','Ascensão giratória','rise',2),('sp','Nail Shot','thread',3),('sk','Tusk Rush','rush',9),('ult','Golden Spin','web',14),
('f_lp','Arraste frontal','dash',1),('f_lk','Chute rasteiro','kick',2),('f_hv','Investida de Tusk','dash',4),('f_sp','Nail Burst','thread',5),('f_sk','Tusk em avanço','rush',12),('f_ult','Arco dourado','web',18),
('cr_lp','Toque baixo','punch',1),('cr_lk','Varrida sentada','kick',1),('cr_hv','Pilar espiral','rise',3),('cr_sp','Nail baixo','thread',4),('cr_sk','Órbita de rotação','orbit',6),('cr_ult','Coluna de rotação','pillar',16),
('air_lp','Toque aéreo','punch',1),('air_lk','Chute aéreo','kick',1),('air_hv','Subida espiral','rise',3),('air_d_hv','Queda giratória','slam',3),('air_sp','Nail Shot aéreo','thread',4),('air_sk','Tusk Rush aéreo','rush',9),('air_ult','Spin aéreo','web',15),
('air_d_lp','Toque diagonal','punch',1),('air_d_lk','Arco descendente','kick',2),('air_d_sp','Nail descendente','thread',5),('air_d_sk','Rush descendente','rush',10),('air_d_ult','Coluna descendente','pillar',16),('throw','Giro de lançamento','orbit',2),
('sp_ult','Tusk Act 4: sequência infinita','superrush',55),('sk_ult','Tusk Act 4: rotação eterna','superweb',165),('hv_ult','Tusk Act 4: clarão espiral','pillar',30),('air_sp_ult','Rajada celeste','superrush',40),('air_sk_ult','Rotação celeste','superweb',60),('air_hv_ult','Turbilhão celeste','orbit',24)]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COMBOS={'combo_lp_1':('Tusk: toque','punch',1),'combo_lp_2':('Tusk: cruzado','punch',1),'combo_lp_3':('Tusk: rush','rush',1),'combo_lp_4':('Tusk: ascensão','rise',1),'combo_lk_1':('Chute curto','kick',1),'combo_lk_2':('Arco reverso','kick',1),'combo_lk_3':('Tusk: impacto','slam',1)}
TABLE={r[0]:r[1:] for r in ROWS}
def spec(slot):return COMBOS[slot] if slot in COMBOS else TABLE[ALIASES.get(slot,slot)]

def animation(slot,u,m):
 _,style,hits=spec(slot);u=max(0.,min(1.,u));air=slot.startswith('air_') or slot=='d_air_hv';low=slot.startswith(('cr_','air_d_'))
 active=1/3<=u<2/3;q=max(0.,min(1.,(u-1/3)*3));power=max(0.,min(1.,u*6,(1-u)*6));phase=q*max(1,m.active);rush=style in ('rush','superrush','superweb');kick=style=='kick';stationary=style in ('web','orbit','pillar')
 p=dict(GUARD,ground=not air,lean=(11 if style=='dash' else -12 if stationary else -4)*power-11,hip=(-4+2*power,7),arm_f=(42+18*power,112),arm_b=(-22,86),sp_hover_x=26+12*power,sp_hover_y=-18,sp_punch=active and not kick and not stationary,sp_kick=active and kick,ora_barrage=active and rush,sp_ext=17+11*power,sp_kick_ext=18*power,ora_phase=phase*.8,jn_power=power,jn_style=style,jn_phase=phase,jn_active=active,jn_u=u,stand_u=u)
 if low:p.update(hip=(-6,9),leg_f=(82,26),leg_b=(-64,34),sp_hover_y=-10)
 if air:p.update(leg_f=(50,-20),leg_b=(-36,-34),hip=(0,0))
 if style in ('rise','pillar'):p.update(sp_hover_y=-28,arm_f=(64,138),lean=-14)
 if style=='slam':p.update(sp_hover_y=-5,lean=12,arm_f=(58,44))
 if style in ('web','superweb','orbit'):p.update(arm_f=(74,86),arm_b=(-26,96),sp_hover_x=36)
 if style=='thread':p.update(arm_f=(88,82),arm_b=(-18,92))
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
 poses['idle']=[GUARD,dict(GUARD,head=(0,-1),arm_f=(44,113),arm_b=(-20,87))]
 poses['intro']=[dict(GUARD,arm_f=(15,30),lean=-16),dict(GUARD,arm_f=(78,122),arm_b=(-14,40)),GUARD]
 poses['win']=[dict(GUARD,arm_f=(18,118),arm_b=(-18,34),lean=-15),dict(GUARD,arm_f=(20,116),lean=-14)]
 rig=dict(johnny_stand=True,scale=1.02,canvas_w=340,skin=(235,201,171),hair=(228,205,96),hair_style='johnny',eye=(75,147,214),torso=(228,231,236),under=(63,102,212),belt=(191,143,68),arm_up=(235,201,171),arm_lo=(235,201,171),leg_up=(55,96,205),leg_lo=(55,96,205),boot=(36,55,110),aura=(255,170,64),nose=False)
 return CharacterData('johnny','Johnny Joestar',"JoJo's Bizarre Adventure",'Tusk Act 4',accent=(255,170,64),max_health=2200,walk_speed=160,back_speed=130,dash_speed=415,jump_velocity=480,moves=moves,poses=poses,rig=rig)


def crawl_poses(n=24):
    """Distance-driven loop; player.anim_info reverses phase when backing up."""
    return [dict(GUARD, jn_crawl=True, jn_crawl_phase=i/n) for i in range(n)]


def crawl_hand(phase, side):
    """Alternating support and recovery. Coordinates relative to the floor."""
    t=(phase + (0.5 if side < 0 else 0.0)) % 1.0
    support=0.58
    if t < support:
        return (34.0 - 34.0*t/support - (4 if side < 0 else 0), -3.0)
    u=(t-support)/(1.0-support)
    return (34.0*u - (4 if side < 0 else 0), -3.0-12.0*math.sin(math.pi*u))

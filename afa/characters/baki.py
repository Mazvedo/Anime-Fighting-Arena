"""Baki Hanma — recriação estilizada do vídeo de referência (87,9 s)."""
from attacks import AttackData
from characters.base import CharacterData
from dataclasses import replace

GUARD=dict(lean=12, arm_f=(47,144), arm_b=(-35,155),leg_f=(31,-9),leg_b=(-33,-12))
POSE={
 'guard':GUARD,
 'jab':dict(GUARD,lean=21,arm_f=(91,91),arm_b=(30,150)),
 'cross':dict(GUARD,lean=27,arm_f=(30,141),arm_b=(92,90)),
 'hook':dict(GUARD,lean=19,arm_f=(77,128),arm_b=(-20,145)),
 'kick':dict(GUARD,lean=-19,leg_f=(99,101),arm_f=(34,110)),
 'high':dict(GUARD,lean=-26,leg_f=(133,133),arm_b=(-44,100)),
 'rise':dict(GUARD,lean=-7,arm_b=(150,164),leg_f=(42,-11)),
 'knee':dict(GUARD,lean=15,leg_f=(113,7),arm_f=(49,138)),
 'low':dict(GUARD,lean=42,hip=(5,9),leg_f=(75,-34),leg_b=(-49,-22),arm_f=(93,85)),
 'dash':dict(GUARD,lean=48,hip=(6,5),leg_f=(54,-25),leg_b=(-51,-22),arm_f=(10,40),arm_b=(-50,25)),
 'slam':dict(GUARD,lean=44,arm_f=(64,45),arm_b=(61,56),leg_f=(42,-12)),
 'dodge':dict(GUARD,lean=-38,hip=(-3,5),arm_f=(20,148),arm_b=(-30,130)),
 'sweep':dict(GUARD,lean=38,hip=(4,9),leg_f=(77,77),leg_b=(-32,-16)),
 'charge':dict(GUARD,lean=1,arm_f=(62,147),arm_b=(-40,90),leg_f=(42,-18),leg_b=(-42,-16)),
 'beast':dict(GUARD,lean=54,hip=(7,5),arm_f=(83,85),arm_b=(78,82),leg_f=(53,-14),leg_b=(-49,-21)),
}
# Counts visible on the HUD: 2, 5, 4, 36, 3, 43. Other slots are adaptations.
RUSHES={'hv':5,'sp':2,'f_hv':4,'f_sp':2,'f_ult':36,'cr_ult':3,'air_hv':4,'air_sk':3,'air_ult':5,'sk_ult':36,'sp_ult':43,'air_sk_ult':36,'air_sp_ult':43}

def build():
    moves={}; poses={}
    def add(slot,name,seq,count=1,gap=5,damage=65,cost=0,start=6,recovery=13,advance=0,launch=None,low=False,air=False,reach=80,invuln=None):
        active=(count-1)*gap+ (1 if count>1 else 5)
        moves[slot]=AttackData(name=name,startup=start,active=active,recovery=recovery,damage=damage,
            hitbox=(-8,88 if not low else 49,reach,73 if not low else 43),level='low' if low else 'overhead' if air else 'mid',
            hitstun=23,blockstun=14,knockback=270 if launch else 155,block_knockback=20 if count>1 else 90,
            hitstop=2 if count>1 else 7,rehit=gap if count>1 else 0,move_vx=advance,move_window=(0,start+2) if advance else None,
            launch=launch,knockdown=bool(launch),cost=cost,hover_air=air,invuln=invuln,
            spark='heavy' if launch or damage>100 else 'medium',shake=.55 if launch else .18,
            cancels=('hv','sp','sk','ult') if slot in ('lp','lk','f_lp','f_lk','cr_lp','cr_lk') else (),scaling_floor=.68)
        poses[slot]=[dict(POSE[k],ground=not air) for k in ['guard']+seq+['guard']]
    add('lp','Toque rápido',['jab'],damage=40,start=4,reach=53)
    add('lk','Chute curto',['kick'],damage=67,start=7,reach=65)
    add('hv','Sequência de cinco golpes',['jab','cross','kick','hook','rise'],5,6,38,launch=(260,180))
    add('sp','Investida relâmpago',['dash','cross'],2,8,74,20,advance=570,reach=85,launch=(330,145))
    add('sk','Esquiva e retorno',['dodge','hook'],damage=95,cost=20,start=11,invuln=(0,10),launch=(280,140))
    add('ult','Impacto cinematográfico',['charge','slam'],damage=235,cost=65,start=15,launch=(430,205))
    add('f_lp','Entrada veloz',['dash','jab'],damage=45,start=5,advance=380,reach=65)
    add('f_lk','Chute em avanço',['dash','kick'],damage=74,advance=260)
    add('f_hv','Sequência ascendente de quatro',['cross','knee','hook','rise'],4,6,43,advance=140,launch=(170,400))
    add('f_sp','Arrancada de dois acertos',['dash','cross'],2,7,83,24,advance=570,launch=(360,170))
    add('f_sk','Tricerátopo — investida',['charge','beast'],damage=235,cost=35,start=17,advance=380,reach=128,launch=(490,215))
    add('f_ult','Barragem de 36 acertos',['jab','cross','hook','jab','kick','rise'],36,3,19,75,start=8,advance=180,reach=100,launch=(350,235))
    add('cr_lp','Ataque baixo',['low'],damage=38,start=4,low=True,reach=56)
    add('cr_lk','Varredura',['sweep'],damage=61,low=True,launch=(140,100))
    add('cr_hv','Salto ascendente',['low','rise'],damage=91,launch=(130,390))
    add('cr_sp','Avanço rente ao chão',['low','dash','cross'],damage=110,cost=20,advance=550,launch=(280,150))
    # A referência mostra a barra subindo enquanto Baki permanece em postura.
    moves['cr_sk']=AttackData(name='Concentração',startup=5,active=60,recovery=8,damage=0,hitbox=None,cost=0,spark='light')
    poses['cr_sk']=[dict(GUARD),dict(POSE['charge']),dict(POSE['charge']),dict(GUARD)]
    add('cr_ult','Sequência de três impactos',['cross','knee','rise'],3,12,92,65,start=12,launch=(245,425))
    add('air_lp','Toque aéreo',['jab'],damage=42,start=4,air=True)
    add('air_lk','Chute aéreo',['kick'],damage=62,air=True)
    add('air_hv','Sequência aérea de quatro',['jab','cross','knee','kick'],4,5,42,air=True,launch=(210,90))
    add('air_d_hv','Impacto descendente',['slam'],damage=105,air=True,launch=(120,100))
    add('air_sp','Investida aérea',['dash','cross'],damage=110,cost=20,air=True,advance=280,launch=(280,120))
    add('air_sk','Três golpes no ar',['jab','kick','slam'],3,6,55,20,air=True,launch=(230,80))
    add('air_ult','Cinco impactos aéreos',['jab','cross','kick','hook','slam'],5,6,53,65,air=True,launch=(300,120))
    add('throw','Reflexo cinematográfico',['dodge','cross'],damage=110,start=8,invuln=(0,7),launch=(290,180))
    add('sk_ult','Rajada de 36 golpes',['jab','cross','hook','jab','kick','rise'],36,3,20,85,start=12,reach=112,advance=160,launch=(390,210))
    add('sp_ult','Last Arc — 43 acertos',['jab','cross','hook','jab','cross','rise'],43,3,23,100,start=21,recovery=24,reach=116,advance=100,launch=(210,495))
    add('air_sk_ult','Rajada aérea de 36',['jab','cross','hook','kick','rise'],36,3,19,85,air=True,reach=108,launch=(330,120))
    add('air_sp_ult','Last Arc aéreo — 43 acertos',['jab','cross','hook','kick','slam'],43,3,22,100,start=8,air=True,reach=116,launch=(280,130))
    for dst,src in [('il_ult','sp_ult'),('air_il_ult','air_sp_ult'),('d_air_hv','air_d_hv')]:
        moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    skin=(221,160,118)
    rig=dict(baki_attire=True,skin=skin,hair=(48,31,29),hair_style='baki',eye=(38,27,24),torso=skin,under=skin,belt=(226,224,213),arm_up=skin,arm_lo=skin,glove=None,leg_up=skin,leg_lo=skin,boot=skin,armor=None,aura=(227,65,42),canvas_w=200)
    return CharacterData(id='baki',name='Baki Hanma',anime='Baki',title='Baki Hanma',accent=(198,43,58),max_health=2100,walk_speed=173,back_speed=142,dash_speed=470,jump_velocity=510,jump_forward=205,jump_back=175,stand_h=83,crouch_h=51,moves=moves,rig=rig,poses=poses)

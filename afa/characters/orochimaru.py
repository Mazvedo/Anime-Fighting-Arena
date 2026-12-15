"""Orochimaru — original procedural adaptation of the reference gameplay."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
BASE=dict(lean=-2,hip=(0,0),head=(0,0),arm_f=(22,140),arm_b=(-20,130),leg_f=(17,-2),leg_b=(-20,-7),ground=True)
ROWS=[
('lp','Palma serpentina','palm',1),('lk','Chute curto','kick',1),('hv','Sequência das serpentes','snakes',6),('sp','Mãos de serpentes ocultas','snakes',3),('sk','Investida rasteira','rush',2),('ult','Kusanagi: extensão','sword',12),
('f_lp','Palma em avanço','cross',1),('f_lk','Chute em avanço','kick',1),('f_hv','Investida serpentina','rush',3),('f_sp','Serpentes rasteiras','crawl',5),('f_sk','Substituição em fumaça','smoke',5),('f_ult','Rashōmon: portão colossal','gate',5),
('cr_lp','Palma baixa','palm',1),('cr_lk','Rasteira','sweep',1),('cr_hv','Ascensão serpentina','rise',2),('cr_sp','Serpente rasteira','crawl',3),('cr_sk','Corte ascendente','sword',4),('cr_ult','Invocação das serpentes','giant',12),
('air_lp','Palma aérea','palm',1),('air_lk','Chute aéreo','kick',1),('air_hv','Giro de Kusanagi','sword',3),('air_d_hv','Queda serpentina','drop',2),('air_sp','Serpentes aéreas','snakes',3),('air_sk','Investida aérea','rush',2),('air_ult','Serpente colossal aérea','giant',12),
('air_d_lp','Palma descendente','palm',1),('air_d_lk','Chute descendente','sweep',1),('air_d_sp','Serpentes diagonais','snakes',5),('air_d_sk','Nuvem de substituição','smoke',5),('air_d_ult','Rashōmon aéreo','gate',5),('throw','Passagem serpentina','cross',1),
('sp_ult','Edo Tensei: invocação dos Hokages','edo',0),('sk_ult','Manda: invocação colossal','giant',12),('hv_ult','Rashōmon e serpentes','gate',12),('air_sp_ult','Edo Tensei aéreo','edo',0),('air_sk_ult','Manda aéreo','giant',12),('air_hv_ult','Rashōmon aéreo supremo','gate',12),
('combo_lp_1','Palma curta','palm',1),('combo_lp_2','Palma cruzada','cross',1),('combo_lp_3','Palma ascendente','rise',1),('combo_lp_4','Investida curta','cross',1),('combo_lk_1','Chute lateral','kick',1),('combo_lk_2','Rasteira','sweep',1),('combo_lk_3','Chute ascendente','rise',1)]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
TABLE={s:(n,k,h) for s,n,k,h in ROWS}
PROJECTILES={'snakes':(7,(144,88),480),'crawl':(8,(140,76),440),'sword':(6,(155,90),0),'smoke':(7,(130,100),0),'gate':(10,(180,265),0),'giant':(6,(260,145),0),'edo':(6,(250,160),0)}
TECH={s:(k,h,*PROJECTILES[k]) for s,_,k,h in ROWS if k in PROJECTILES}
def style(slot):return TABLE.get(ALIASES.get(slot,slot),('', 'palm',1))[1]
def pose_at(slot,u,m):
    from sprites import full,lerp_pose
    k=style(slot);u=max(0,min(1,u));air=slot.startswith('air') or slot=='d_air_hv';low=slot.startswith('cr')
    g=dict(BASE,ground=not air);prep=dict(g,lean=-7,arm_f=(24,156),arm_b=(-44,130));hit=dict(g,lean=5,arm_f=(76,120),arm_b=(35,150))
    if k in ('kick','sweep'):
        prep.update(leg_f=(70,-40));hit.update(lean=-13,leg_f=(103,93),arm_f=(35,130))
        if k=='sweep':hit.update(lean=24,hip=(0,8),leg_f=(86,80),leg_b=(-38,-35))
    elif k=='rise':hit.update(arm_f=(105,164),lean=-10)
    elif k=='drop':hit.update(arm_f=(65,35),lean=22)
    elif k=='cross':hit.update(arm_f=(42,145),arm_b=(84,100))
    elif k=='rush':prep.update(lean=32,arm_f=(-42,25),arm_b=(-35,18),leg_f=(48,-24),leg_b=(-47,-18));hit.update(lean=25,arm_f=(90,98),arm_b=(-30,70))
    if k in PROJECTILES:
        prep.update(lean=-5,arm_f=(38,162),arm_b=(-35,152));hit.update(lean=3,arm_f=(88,118),arm_b=(-38,116))
        if k in ('snakes','sword'):hit.update(lean=12,arm_f=(91,89),arm_b=(-20,126))
        if k=='crawl':hit.update(lean=40,hip=(4,10),arm_f=(84,85),arm_b=(-45,25),leg_f=(50,-30))
        if k in ('edo','gate','giant'):hit.update(arm_f=(48,155),arm_b=(40,146),lean=3)
    if low:prep.update(hip=(0,8),leg_f=(65,-42),leg_b=(35,-60));hit.update(hip=(2,8),leg_b=(35,-60))
    if u<1/3:
        q=u*3;p=lerp_pose(full(g),full(prep),smooth(min(1,q*1.6))) if q<.65 else lerp_pose(full(prep),full(hit),smooth((q-.65)/.35))
    elif u<2/3:
        p=dict(hit);w=math.sin((u*3-1)*math.tau*2);p.update(arm_f=(hit['arm_f'][0]+5*w,hit['arm_f'][1]+7*w),arm_b=(hit['arm_b'][0]-6*w,hit['arm_b'][1]+5*w))
    else:
        q=u*3-2;hold=.82 if m.projectile else 0;p=full(hit) if q<hold else lerp_pose(full(hit),full(g),smooth((q-hold)/max(.001,1-hold)))
    p=full(p);p.update(orochimaru_u=u,orochimaru_style=k);return p

def build():
    moves={};poses={}
    for slot,name,k,h in ROWS:
        air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;gap=7 if h>1 else 0
        start=20 if k=='rush' else 13 if k=='unused' else 6; rush=k=='rush'; combo=slot.startswith('combo_');last=slot in ('combo_lp_4','combo_lk_3')
        cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ()
        m=AttackData(name,start,(h-1)*gap+3 if h>1 else 5,12 if not last else 17,damage=42 if h==1 else 28,hitbox=(-8,85 if not low else 55,108,78 if not low else 50),level='overhead' if air else 'low' if low else 'mid',hitstun=23,blockstun=13,knockback=165 if not combo or last else 25,block_knockback=12 if h>1 else 40,hitstop=0 if h>1 else 5,rehit=gap,move_vx=1200 if rush else 0,move_window=(3,start) if rush else None,teleport=(start-2,38) if k=='unused' else None,hover_air=air,spark='heavy' if h>1 else 'medium',shake=.30,scaling_floor=.6,cancels=cancels)
        if k in PROJECTILES:
            interval,size,speed=PROJECTILES[k];life=(h-1)*interval+3 if h>1 else 3;start=32 if k in ('edo','gate','giant') else 18
            # Travel time is excluded from the hit budget and capped on contact.
            pd=ProjectileData(f'orochimaru:{k}:{slot}',65,speed,size,(50,44),lifetime=life+(90 if speed else 0),power=7 if sup else 4,colors=((246,249,255),(88,151,236)),hitstun=max(24,interval+10),blockstun=14,knockback=0,block_knockback=10,hitstop=0,rehit=interval if h>1 else 0,launch=(210,160),knockdown=True,scaling_floor=.60,spark='heavy',level='overhead' if air else 'low' if low else 'mid')
            m=AttackData(name,start,1,life+32,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
        if k=='edo':
            m=replace(m,recovery=30,projectile=replace(m.projectile,damage=0,rehit=0,lifetime=1))
        moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.15,.3,.4,.5,.6,.75,1)]
    for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(BASE,hip=(0,i)) for i in (0,.8,0,-.6)]
    rig=dict(orochimaru_sprite=True,skin=(230,222,194),hair=(31,32,32),eye=(210,184,65),torso=(197,190,151),under=(45,48,37),belt=(145,119,166),arm_up=(197,190,151),arm_lo=(45,48,37),glove=None,leg_up=(64,66,57),leg_lo=(235,234,218),boot=(48,53,37),armor=None,aura=(129,110,220),canvas_w=440)
    return CharacterData(id='orochimaru',name='Orochimaru',anime='Naruto',title='Sannin · Serpentes · Edo Tensei',accent=(153,122,191),moves=moves,rig=rig,poses=poses,walk_speed=151,back_speed=126,dash_speed=420,jump_velocity=480,max_health=2725)

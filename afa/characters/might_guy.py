"""Might Guy — animated arcade adaptation of the supplied MUGEN demonstration."""
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
import math
GUARD=dict(lean=4,arm_f=(62,151),arm_b=(-38,139),leg_f=(27,-8),leg_b=(-34,-12))
K={
 'guard':GUARD,'charge':dict(GUARD,lean=-5,arm_f=(35,158),arm_b=(-45,155)),
 'dash':dict(GUARD,lean=48,arm_f=(-60,35),arm_b=(-45,22),leg_f=(49,-32),leg_b=(-50,-24)),
 'jab':dict(GUARD,lean=23,arm_f=(92,92),arm_b=(-24,149)),
 'cross':dict(GUARD,lean=28,arm_f=(35,142),arm_b=(95,91)),
 'kick':dict(GUARD,lean=-24,leg_f=(112,95),arm_f=(39,145)),
 'backkick':dict(GUARD,lean=22,leg_b=(112,93),leg_f=(-18,-6)),
 'spin':dict(GUARD,lean=-28,leg_f=(126,113),arm_f=(48,105),arm_b=(-74,93)),
 'low':dict(GUARD,lean=42,hip=(4,8),leg_f=(88,77),leg_b=(-28,-12)),
 'lift':dict(GUARD,lean=-26,leg_f=(147,160),arm_f=(58,128)),
 'tuck':dict(GUARD,lean=25,leg_f=(100,-73),leg_b=(65,-64)),
 'drop':dict(GUARD,lean=49,arm_f=(77,29),arm_b=(38,72),leg_f=(28,16)),
 'double':dict(GUARD,lean=21,arm_f=(94,88),arm_b=(91,93)),
 'seal':dict(GUARD,lean=-3,arm_f=(38,155),arm_b=(44,145)),
 'night':dict(GUARD,lean=66,leg_f=(105,86),leg_b=(-53,-27),arm_f=(-65,48),arm_b=(-70,35)),
}
# name, startup, hits, interval, damage, cost, recovery, movement style, sequence, visual
SPECS={
 'lp':('Soco rápido',4,1,4,45,0,8,'normal',('jab',),'wind'),
 'lk':('Chute lateral',6,1,4,64,0,10,'normal',('kick',),'wind'),
 'hv':('Combo da Folha',7,12,3,23,0,15,'wheel',('jab','cross','kick','backkick','spin'),'wind'),
 'sp':('Dynamic Entry',9,3,5,47,20,15,'dash',('dash','kick','backkick'),'wind'),
 'sk':('Konoha Senpu',8,7,4,33,24,15,'wheel',('kick','spin','backkick'),'wind'),
 'ult':('Asakujaku — Pavão Matinal',18,12,4,34,60,24,'fire',('jab','cross','jab','cross'),'fire'),
 'f_lp':('Soco em avanço',5,1,4,48,0,9,'dash',('dash','jab'),'wind'),
 'f_lk':('Chute em avanço',7,1,4,70,0,10,'dash',('dash','kick'),'wind'),
 'f_hv':('Vendaval da Folha',8,5,5,43,0,15,'dash',('kick','spin','backkick'),'wind'),
 'f_sp':('Impacto de pressão',11,3,6,55,24,16,'pressure',('seal','double'),'pressure'),
 'f_sk':('Investida ascendente',9,6,4,43,25,18,'rise',('dash','lift','jab','kick'),'wind'),
 'f_ult':('Hirudora — Tigre Diurno',22,8,5,55,75,26,'tiger',('seal','double'),'tiger'),
 'cr_lp':('Soco baixo',4,1,4,36,0,9,'normal',('low',),'wind'),
 'cr_lk':('Varredura',6,1,4,55,0,10,'sweep',('low','spin'),'wind'),
 'cr_hv':('Chute ascendente',8,3,5,48,0,14,'rise',('low','lift'),'wind'),
 'cr_sp':('Rasteira em avanço',7,4,4,39,20,15,'dash',('low','spin','kick'),'wind'),
 'cr_ult':('Sekizo — Elefante do Entardecer',17,5,12,92,75,24,'pressure',('double','cross','jab'),'pressure'),
 'air_lp':('Soco aéreo',4,1,4,43,0,9,'normal',('jab',),'wind'),
 'air_lk':('Chute aéreo',5,1,4,57,0,10,'normal',('kick',),'wind'),
 'air_hv':('Turbilhão aéreo',7,5,4,39,0,15,'airwheel',('spin','backkick','kick'),'wind'),
 'air_d_hv':('Impacto descendente',8,1,4,105,0,16,'fall',('tuck','drop'),'wind'),
 'air_sp':('Dynamic Entry aéreo',7,3,5,48,20,15,'aircross',('kick','backkick','drop'),'wind'),
 'air_sk':('Chutes giratórios',8,6,4,38,25,17,'airwheel',('spin','kick','backkick'),'wind'),
 'air_ult':('Pavão Matinal aéreo',12,12,4,30,60,24,'fire',('jab','cross'),'fire'),
 'throw':('Contra-ataque da Folha',7,1,4,115,0,18,'normal',('kick',),'wind'),
 'sk_ult':('Oitavo Portão — investida',18,18,3,31,85,25,'cross',('dash','jab','cross','kick','lift','drop'),'redrush'),
 'sp_ult':('Night Guy',26,2,8,325,100,30,'dash',('night','kick'),'dragon'),
 'hv_ult':('Sekizo — pressão máxima',20,22,3,29,90,24,'pressure',('double','jab','cross'),'pressure'),
}
ALIASES={'il_ult':'sp_ult','d_air_hv':'air_d_hv','air_sk_ult':'sk_ult','air_sp_ult':'sp_ult','air_il_ult':'sp_ult','air_hv_ult':'hv_ult'}
def spec(slot):
    cfg=SPECS.get(ALIASES.get(slot,slot))
    if cfg and slot.startswith("air_") and cfg[7] in ("cross","dash"):
        cfg=cfg[:7]+("aircross",)+cfg[8:]
    return cfg
def animation(slot,u):
    air=slot.startswith('air_');cfg=spec(slot)
    if slot=='cr_sk':return dict(K['charge'],ground=not air,guy_gate='green',guy_phase='prep',guy_power=math.sin(math.pi*u),guy_u=u,guy_visual='charge')
    name,start,hits,gap,dmg,cost,rec,style,seq,visual=cfg
    if u<1/3:
        q=u*3;phase='prep';idx=0;power=math.sin(q*math.pi/2);key='seal' if visual in ('tiger','pressure') else 'charge' if cost>=55 and q<.65 else 'dash' if style in ('dash','cross') and q>.45 else 'guard'
    elif u<2/3:
        q=(u-1/3)*3;phase='hit';idx=min(hits-1,int(q*hits));power=1.;key=seq[idx%len(seq)] if hits>1 else seq[-1]
        if visual=='dragon':key='night'
    else:
        q=(u-2/3)*3;phase='end';idx=hits-1;power=max(0,1-q*2);key=seq[-1] if q<.15 else 'guard'
    gate=('red' if visual in ('dragon','redrush') or (visual=='pressure' and cost>=75) else 'green' if visual in ('fire','tiger') else '') if power>.025 else ''
    return dict(K[key],ground=not air,guy_gate=gate,guy_phase=phase,guy_power=power,guy_u=u,guy_visual=visual,guy_idx=idx,guy_foot=key in ('kick','backkick','spin','lift','drop','night'))
def build():
    moves={};poses={}
    for slot,cfg in SPECS.items():
        name,start,hits,gap,dmg,cost,rec,style,seq,visual=cfg;air=slot.startswith('air_');low=slot in ('cr_lp','cr_lk','cr_sp')
        if style in ('fire','pressure','tiger'):
            size={'fire':(245,110),'pressure':(240 if cost>=55 else 112,115 if cost>=55 else 70),'tiger':(270,170)}[style]
            # Stationary multi-hit pressure front; follows the attack's world position at launch.
            pd=ProjectileData(name='guy:'+style,damage=dmg,speed=0,size=size,spawn=(size[0]*.48+18,58),lifetime=(hits-1)*gap+2,rehit=gap,power=9 if cost>=55 else 4,colors=((255,255,255),(120,204,255)),hitstun=max(25,gap+6),blockstun=15,knockback=0,block_knockback=0,hitstop=0,spark='heavy',shake=.16,scaling_floor=.65)
            moves[slot]=AttackData(name,start,(hits-1)*gap+2,rec,cost=cost,projectile=pd,projectile_frame=start,hover_air=air)
        else:
            moves[slot]=AttackData(name,start,(hits-1)*gap+1 if hits>1 else 5,rec,damage=dmg,hitbox=(-6,104,120 if visual=='dragon' else 104,100),level='low' if low else 'overhead' if air else 'mid',cost=cost,rehit=gap if hits>1 else 0,hitstop=1 if hits>1 else 6,hitstun=25,blockstun=14,knockback=450 if visual=='dragon' else 270,block_knockback=12,launch=(360,145) if visual=='dragon' else (235,185) if cost or slot.endswith('hv') else None,knockdown=bool(cost or slot.endswith('hv')),hover_air=True,spark='heavy',shake=.6,scaling_floor=.65,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
        poses[slot]=[animation(slot,u) for u in (0,.5,1)]
    moves['cr_sk']=AttackData('Abrir os Portões',8,65,12);poses['cr_sk']=[animation('cr_sk',u) for u in (0,.5,1)]
    for dst,src in ALIASES.items():
        m=moves[src];start=min(8,m.startup) if dst.startswith("air_") else m.startup
        moves[dst]=replace(m,startup=start,projectile_frame=start if m.projectile else m.projectile_frame);poses[dst]=[animation(dst,u) for u in (0,.5,1)]
    poses['idle']=[dict(GUARD,lean=4+i) for i in (0,1,0,-1)]
    rig=dict(guy_sprite=True,skin=(226,183,145),hair=(23,22,26),hair_style='rocklee',eye=(28,25,23),torso=(114,139,101),under=(43,100,76),belt=(75,90,65),arm_up=(43,100,76),arm_lo=(43,100,76),leg_up=(43,100,76),leg_lo=(43,100,76),boot=(221,157,74),glove=None,armor=None,aura=(237,42,44),canvas_w=280,scale=1.12)
    return CharacterData('might_guy','Might Guy','Naruto','A Besta Verde de Konoha',accent=(90,165,100),max_health=3500,walk_speed=182,dash_speed=540,jump_velocity=525,moves=moves,rig=rig,poses=poses)

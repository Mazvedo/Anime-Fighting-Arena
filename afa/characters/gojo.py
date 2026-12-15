"""Gojo Shinjuku: new stylized fantasy game moves, based on the video."""
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from dataclasses import replace
import math

GUARD=dict(lean=-4,arm_f=(24,145),arm_b=(-16,65),leg_f=(18,3),leg_b=(-27,-8))
POSE={
 'guard':GUARD,
 'jab':dict(GUARD,lean=22,arm_f=(91,91),arm_b=(20,150)),
 'reverse':dict(GUARD,lean=29,arm_f=(22,145),arm_b=(91,90)),
 'kick':dict(GUARD,lean=-18,leg_f=(104,96),arm_f=(20,115)),
 'rise':dict(GUARD,lean=-8,arm_f=(140,170),arm_b=(30,130)),
 'dash':dict(GUARD,lean=40,arm_f=(-30,30),arm_b=(-55,5),leg_f=(44,-20),leg_b=(-46,-20)),
 'seal':dict(GUARD,lean=0,arm_f=(40,170),arm_b=(48,155)),
 'point':dict(GUARD,lean=4,arm_f=(91,92),arm_b=(-10,10),fist_f=2.4),
 'open':dict(GUARD,lean=-5,arm_f=(70,142),arm_b=(-55,-85)),
 'up':dict(GUARD,lean=-5,arm_f=(130,170),arm_b=(35,140)),
 'low':dict(GUARD,lean=33,leg_f=(73,-45),leg_b=(-37,-25),arm_f=(79,97)),
 'red_ready':dict(GUARD,lean=-9,arm_f=(50,155),arm_b=(-28,110),fist_f=2.2),
 'blue_hold':dict(GUARD,lean=0,arm_f=(75,155),arm_b=(-15,12),fist_f=2.5),
 'merge':dict(GUARD,lean=-3,arm_f=(135,155),arm_b=(105,162),leg_f=(10,-6),leg_b=(-12,-8),fist_f=2.2),
 'domain_seal':dict(GUARD,lean=0,arm_f=(38,176),arm_b=(-12,16),fist_f=2.1),
 'drop':dict(GUARD,lean=42,arm_f=(48,26),arm_b=(60,55),leg_f=(44,-22)),
}

# Key poses specific to the video-inspired Shinjuku choreography.
POSE.update({
 'step':dict(GUARD,lean=18,hip=(3,1),leg_f=(37,-11),leg_b=(-38,-15),arm_f=(53,143),arm_b=(-19,120)),
 'cross':dict(GUARD,lean=32,hip=(4,1),arm_b=(96,89),arm_f=(34,135),leg_f=(29,-8),leg_b=(-36,-12)),
 'palm':dict(GUARD,lean=16,arm_f=(100,90),arm_b=(-12,28),fist_f=2.8),
 'spin':dict(GUARD,lean=-19,arm_f=(50,130),arm_b=(-45,90),leg_b=(105,92),leg_f=(7,-5)),
 'knee':dict(GUARD,lean=14,arm_f=(60,148),arm_b=(25,120),leg_f=(105,10),leg_b=(-24,-9)),
 'sweep':dict(GUARD,lean=31,hip=(2,9),leg_f=(80,77),leg_b=(-32,-14),arm_f=(42,136)),
 'blue_point':dict(GUARD,lean=1,arm_f=(97,91),arm_b=(-14,8),fist_f=2.3),
 'blue_overhead':dict(GUARD,lean=-6,arm_f=(152,174),arm_b=(-15,5),fist_f=2.3),
 'red_finger':dict(GUARD,lean=-7,arm_f=(52,156),arm_b=(-12,10),fist_f=2.1),
 'red_release':dict(GUARD,lean=13,arm_f=(95,88),arm_b=(-24,18),fist_f=2.1),
 'float_open':dict(GUARD,lean=-2,arm_f=(93,99),arm_b=(-75,-100),leg_f=(7,-4),leg_b=(-12,-4)),
 'float_merge':dict(GUARD,lean=-5,arm_f=(152,169),arm_b=(120,170),leg_f=(7,-3),leg_b=(-9,-3)),
 'domain_sign':dict(GUARD,lean=0,arm_f=(34,175),arm_b=(-14,12),fist_f=2.1),
 'brace':dict(GUARD,lean=-13,arm_f=(70,147),arm_b=(36,150),leg_f=(31,-8),leg_b=(-37,-13)),
})
CHOREO={
 'lp':'step palm', 'lk':'knee kick', 'hv':'palm cross knee kick reverse rise spin',
 'sp':'blue_overhead blue_point', 'sk':'brace open', 'ult':'red_finger red_release',
 'f_lp':'dash cross', 'f_lk':'step spin', 'f_hv':'dash palm knee cross rise',
 'f_sp':'blue_overhead blue_point', 'f_sk':'red_finger red_release', 'f_ult':'float_open float_merge point',
 'cr_lp':'low palm', 'cr_lk':'low sweep', 'cr_hv':'low rise', 'cr_sp':'low blue_point',
 'cr_sk':'seal brace', 'cr_ult':'blue_overhead float_open blue_point',
 'air_lp':'palm reverse', 'air_lk':'knee spin', 'air_hv':'palm spin cross knee drop', 'air_d_hv':'brace drop',
 'air_sp':'blue_overhead drop', 'air_sk':'red_finger drop', 'air_ult':'float_open float_merge drop',
 'throw':'open cross', 'sk_ult':'domain_sign', 'sp_ult':'float_open float_merge point',
 'hv_ult':'dash palm cross knee spin rise reverse drop', 'air_sk_ult':'domain_sign',
 'air_sp_ult':'float_open float_merge drop', 'air_hv_ult':'palm cross spin knee reverse drop',
}

SPECS = {
 'lp': ('Toque azul','quick',1,4,4,38,0,0,'jab'),
 'lk': ('Arco rápido','arc',1,4,6,52,0,0,'kick'),
 'hv': ('Sequência azul','rush',11,4,8,25,0,130,'jab reverse kick rise jab reverse kick'),
 'sp': ('Azul: núcleo orbital','blue',1,4,17,108,20,0,'up point'),
 'sk': ('Infinito: distorção','barrier',1,4,7,82,20,0,'seal open'),
 'ult': ('Vermelho: repulsão','red',1,4,20,220,50,0,'seal point'),
 'f_lp': ('Passo azul','quick',1,4,5,46,0,260,'dash jab'),
 'f_lk': ('Arco em avanço','arc',1,4,7,62,0,230,'dash kick'),
 'f_hv': ('Deslocamento azul','dash',4,6,9,55,0,370,'jab kick reverse rise'),
 'f_sp': ('Azul: atração orbital','blue_pull',5,7,20,28,27,0,'up open'),
 'f_sk': ('Vermelho: onda curta','red_wave',1,4,11,145,25,0,'point open'),
 'f_ult': ('Roxo: disparo','purple',1,4,42,380,70,0,'seal up point'),
 'cr_lp': ('Toque baixo','quick',1,4,4,34,0,0,'low'),
 'cr_lk': ('Arco rasteiro','arc',1,4,6,49,0,0,'low kick'),
 'cr_hv': ('Distorção ascendente','rise',2,8,9,70,0,0,'low rise'),
 'cr_sp': ('Azul: vórtice rasteiro','blue_pull',4,8,15,32,20,0,'low point'),
 'cr_sk': ('Concentração de energia','charge',0,1,6,0,0,0,'seal'),
 'cr_ult': ('Azul: potência máxima','blue_max',43,3,31,12,65,0,'up open'),
 'air_lp': ('Toque aéreo','quick',1,4,4,39,0,0,'jab'),
 'air_lk': ('Arco aéreo','arc',1,4,6,55,0,0,'kick'),
 'air_hv': ('Sequência aérea','rush',5,5,7,43,0,0,'reverse kick jab rise drop'),
 'air_d_hv': ('Descida azul','ground',1,4,10,100,0,0,'drop'),
 'air_sp': ('Azul descendente','blue',1,4,14,110,20,0,'up drop'),
 'air_sk': ('Vermelho descendente','red_wave',1,4,12,145,25,0,'drop'),
 'air_ult': ('Roxo aéreo','purple',1,4,34,340,65,0,'seal point'),
 'throw': ('Desvio ilimitado','quick',1,4,7,95,0,0,'open reverse'),
 'sk_ult': ('Vazio Ilimitado','domain',1,4,30,6,90,0,'seal'),
 'sp_ult': ('Roxo: fusão máxima','fusion',25,3,72,24,100,0,'open up seal point'),
 'hv_ult': ('Sequência de distorções','flash',30,3,16,18,85,350,'jab reverse kick rise dash jab reverse drop'),
 'air_sk_ult': ('Vazio Ilimitado aéreo','domain',1,4,24,6,90,0,'seal'),
 'air_sp_ult': ('Roxo: fusão aérea','fusion',25,3,62,24,100,0,'open up seal drop'),
 'air_hv_ult': ('Sequência aérea de distorções','flash',30,3,12,18,85,0,'jab reverse kick rise drop'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
COLORS={'blue':((215,253,255),(30,144,255)), 'red':((255,244,224),(252,38,79)), 'purple':((255,239,255),(188,49,255))}

def spec(slot):return SPECS.get(ALIASES.get(slot,slot))
def visual_style(slot):
    cfg=spec(slot)
    return cfg[1] if cfg else 'quick' if slot.startswith('combo_lp') else 'arc' if slot.startswith('combo_lk') else 'normal'

def _blend(a,b,q):
    q=max(0.,min(1.,q));q=q*q*(3-2*q);out=dict(a)
    for k,v in b.items():
        old=a.get(k,v)
        if isinstance(v,tuple) and isinstance(old,tuple) and len(v)==len(old):out[k]=tuple(i+(j-i)*q for i,j in zip(old,v))
        elif isinstance(v,(int,float)) and isinstance(old,(int,float)):out[k]=old+(v-old)*q
        else:out[k]=v
    return out

def _path(keys,q):
    q=max(0.,min(1.,q));i=min(len(keys)-2,int(q*(len(keys)-1))) if len(keys)>1 else 0
    return _blend(POSE[keys[i]],POSE[keys[min(i+1,len(keys)-1)]],q*(len(keys)-1)-i)

def animation(slot,u,m):
    slot=ALIASES.get(slot,slot);cfg=spec(slot);u=max(0.,min(1.,u));air=slot.startswith('air_')
    if not cfg:return dict(GUARD,ground=not air)
    name,style,hits,gap,start,damage,cost,advance,seq=cfg
    keys=CHOREO.get(slot,seq).split()
    if u<1/3:
        q=u*3
        if style in ('purple','fusion'):path=['guard','seal','float_open','float_merge','float_merge','point']
        elif style.startswith('blue'):path=['guard','low' if slot.startswith('cr_') and style!='blue_max' else 'blue_overhead','blue_overhead','blue_point']
        elif style.startswith('red'):path=['guard','red_finger','red_finger','red_release']
        elif style=='domain':path=['guard','step','domain_sign','domain_sign']
        elif style=='charge':path=['guard','seal','brace']
        elif style in ('rush','flash','dash'):path=['guard','step','dash',keys[0]]
        else:path=['guard','brace',keys[0]]
        pose=_path(path,q)
    elif u<2/3:
        q=(u-1/3)*3
        if style in ('purple','fusion','red','red_wave','blue','blue_pull','blue_max','domain','charge','barrier'):pose=_path(keys,q)
        elif hits>1:
            f=min(m.active-1,int(q*m.active));idx=f//max(1,m.rehit);p=(f%max(1,m.rehit))/max(1,m.rehit)
            a=keys[min(len(keys)-1,idx)] if hits<=len(keys) else keys[idx%len(keys)]
            if idx>=hits-1:a=keys[-1]
            pose=_blend(POSE[a],POSE['brace'],max(0,p-.42)/.58)
        else:pose=_path(keys,q)
    else:
        q=(u-2/3)*3;pose=_path([keys[-1], 'domain_sign' if style=='domain' else 'brace','guard'],q)
    return dict(pose,ground=not air)

def build():
    moves={};poses={}
    for slot,(name,style,hits,gap,start,damage,cost,adv,seq) in SPECS.items():
        air=slot.startswith('air_');low=slot.startswith('cr_') and slot in ('cr_lp','cr_lk');rec=22 if cost>=50 else 14 if cost else 10
        if style=='charge':m=AttackData(name,start,60,10)
        elif style in ('blue','blue_pull','blue_max','red','red_wave','purple','fusion','domain'):
            typ='blue' if style.startswith('blue') else 'red' if style.startswith('red') else 'purple' if style!='domain' else 'domain'
            size={'blue':(46,46),'blue_pull':(82,82),'blue_max':(150,150),'red':(50,50),'red_wave':(74,74),'purple':(130,130),'fusion':(200,200),'domain':(2600,400)}[style]
            speed={'blue':390,'blue_pull':100,'blue_max':75,'red':980,'red_wave':710,'purple':530,'fusion':430,'domain':0}[style]
            pd=ProjectileData('gojo:'+style,damage,speed,size,(45,54),lifetime=360 if style=='domain' else 105 if hits==1 else hits*gap+90,vy=140 if air and style!='domain' else 0,power=9 if cost>=50 else 5,colors=COLORS.get(typ,COLORS['blue']),hitstun=26,blockstun=16,knockback=320 if hits==1 else 0,hitstop=8 if hits==1 else 0,rehit=gap if hits>1 else 0,launch=(250,175) if style!='domain' else None,knockdown=style!='domain',spark='heavy',shake=.4,gojo_blue=typ=='blue',gojo_red=typ=='red',gojo_purple=typ=='purple',gojo_domain=typ=='domain',pull_strength=0)
            m=AttackData(name,start,1,rec,cost=cost,projectile=pd,projectile_frame=start,hover_air=air)
        else:
            m=AttackData(name,start,(hits-1)*gap+1 if hits>1 else 5,rec,damage=damage,hitbox=(-35,104,110,101) if style=='barrier' else (-6,48 if low else 96,100 if cost else 85,44 if low else 88),level='low' if low else 'overhead' if air else 'mid',hitstun=24,blockstun=14,knockback=270 if cost else 160,block_knockback=8 if hits>1 else 85,hitstop=1 if hits>1 else 6,rehit=gap if hits>1 else 0,move_vx=adv,move_window=(0,start) if adv else None,launch=(220,190) if cost or slot.endswith('hv') else None,knockdown=bool(cost or slot.endswith('hv')),hover_air=air,cost=cost,spark='heavy' if cost or hits>1 else 'medium',shake=.35,scaling_floor=.55,invuln=(0,start+3) if style=='barrier' else None,cancels=('hv','sp','sk','ult') if slot.endswith(('lp','lk')) else ())
        moves[slot]=m;poses[slot]=[animation(slot,u,m) for u in (0,.35,.65,1)]
    for dst,src in ALIASES.items():
        moves[dst]=replace(moves[src]);poses[dst]=[animation(dst,u,moves[dst]) for u in (0,.35,.65,1)]
    poses['idle']=[dict(GUARD,lean=-4+i) for i in (0,1,0,-1)]
    rig = dict(
        skin=(244, 198, 164),
        hair=(238, 242, 250),
        hair_style="gojo",
        eye=(75, 175, 235),
        gojo_attire=True,
        gojo_shinjuku=True,
        torso=(34, 36, 46),
        under=(34, 36, 46),
        belt=(226, 228, 234),
        arm_up=(34, 36, 46),
        arm_lo=(244, 198, 164),
        glove=None,
        leg_up=(226, 228, 234),
        leg_lo=(226, 228, 234),
        boot=(34, 36, 46),
        armor=None,
        aura=(110, 200, 255),
        canvas_w=220,
    )

    return CharacterData(
        id="gojo",
        name="Gojo",
        anime="Jujutsu Kaisen",
        title="Feiticeiro Mais Forte",
        accent=(90, 170, 255),
        moves=moves,
        rig=rig,
        poses=poses,
        walk_speed=166,
        back_speed=116,
        dash_speed=460,
        jump_velocity=465,
    )


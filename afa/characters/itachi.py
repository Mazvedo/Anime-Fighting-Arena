"""Itachi: all attack definitions rebuilt from the reference gameplay."""
import math
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData
from stand_motion import smooth
BASE=dict(lean=-2,hip=(0,0),head=(0,0),arm_f=(8,105),arm_b=(-18,34),leg_f=(17,0),leg_b=(-19,-5),ground=True,itachi_sharingan=True)
# Hit counts are authored per move: the video's counter is cumulative.
ROWS=[
('lp','Toque Uchiha','palm',1),('lk','Chute de passagem','kick',1),('hv','Passo de corvos','crowdash',3),('sp','Katon: rajada contínua','fire',6),('sk','Corvos: dissolução','crows',4),('ult','Amaterasu: campo de chamas','black',12),
('f_lp','Palma em avanço','cross',1),('f_lk','Chute com giro','spin',1),('f_hv','Desaparecer e reaparecer','teleport',3),('f_sp','Katon: esfera incandescente','orb',3),('f_sk','Clarão azul de ilusão','flash',7),('f_ult','Susanoo: três tomoe','tomoe',9),
('cr_lp','Palma baixa','palm',1),('cr_lk','Rasteira da Akatsuki','sweep',1),('cr_hv','Corvos ascendentes','rise',2),('cr_sp','Katon rasteiro','fire',5),('cr_sk','Nuvem de corvos','crows',6),('cr_ult','Amaterasu: erupção','black',18),
('air_lp','Palma aérea','cross',1),('air_lk','Chute aéreo','kick',1),('air_hv','Investida em queda','crowdash',3),('air_d_hv','Queda em corvos','drop',2),('air_sp','Katon aéreo','orb',4),('air_sk','Enxame descendente','crows',5),('air_ult','Amaterasu aéreo','black',14),
('air_d_lp','Palma descendente','palm',1),('air_d_lk','Chute descendente','sweep',1),('air_d_sp','Rajada de fogo diagonal','fire',6),('air_d_sk','Clarão ilusório','flash',6),('air_d_ult','Susanoo: tomoe descendentes','tomoe',9),('throw','Substituição por corvos','teleport',2),
('sp_ult','Tsukuyomi: lua carmesim','moon',1),('sk_ult','Mangekyō: mar de chamas negras','inferno',52),('hv_ult','Susanoo: espada e escudo','susanoo',7),('air_sp_ult','Tsukuyomi aéreo','moon',1),('air_sk_ult','Amaterasu: tempestade negra','inferno',52),('air_hv_ult','Susanoo: corte luminoso','susanoo',7),
('combo_lp_1','Palma breve','palm',1),('combo_lp_2','Palma cruzada','cross',1),('combo_lp_3','Passagem veloz','crowdash',1),('combo_lp_4','Impacto de corvos','rise',1),('combo_lk_1','Chute circular','spin',1),('combo_lk_2','Rasteira curta','sweep',1),('combo_lk_3','Chute ascendente','rise',1)]
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv'}
TABLE={s:(name,k,h) for s,name,k,h in ROWS}
PROJECTILES={'fire':(8,(118,75),530),'orb':(8,(75,75),440),'crows':(7,(130,100),0),'flash':(5,(125,105),0),'black':(5,(155,135),0),'inferno':(4,(240,190),0),'tomoe':(8,(150,105),560),'moon':(1,(180,130),0),'susanoo':(12,(170,130),0)}
TECH={s:(k,h,*PROJECTILES[k]) for s,_,k,h in ROWS if k in PROJECTILES}
def style(slot):return TABLE.get(ALIASES.get(slot,slot),('', 'palm',1))[1]
def pose_at(slot,u,m):
    from sprites import full,lerp_pose
    k=style(slot);u=max(0,min(1,u));air=slot.startswith('air') or slot=='d_air_hv';low=slot.startswith('cr')
    g=dict(BASE,ground=not air); prep=dict(g,lean=-5,arm_f=(-26,118),arm_b=(23,130)); hit=dict(g,lean=17,arm_f=(90,88),arm_b=(-23,99),hip=(3,0))
    if k=='cross':hit.update(arm_f=(32,137),arm_b=(93,89))
    if k in ('kick','spin','sweep'):
        prep.update(lean=-10,leg_f=(72,-40),arm_f=(38,118));hit.update(lean=-13,leg_f=(110,95),arm_f=(38,142),arm_b=(-34,55))
        if k=='sweep':hit.update(lean=22,hip=(0,8),leg_f=(88,83),leg_b=(-40,-35))
        if k=='spin':hit.update(leg_b=(106,91),leg_f=(24,-10),arm_f=(-20,80))
    elif k in ('crowdash','teleport'):
        prep.update(lean=32,arm_f=(-54,15),arm_b=(-46,20),leg_f=(48,-24),leg_b=(-47,-18));hit.update(lean=22,arm_f=(93,90),arm_b=(20,130))
    elif k in ('rise','drop'):
        prep.update(hip=(0,6),arm_f=(24,36));hit.update(lean=-10 if k=='rise' else 32,arm_f=(145,166) if k=='rise' else (35,18),leg_f=(54,-28))
    elif k in PROJECTILES:
        prep.update(lean=3,arm_f=(43,151),arm_b=(54,143));hit.update(lean=7,arm_f=(63,148),arm_b=(42,147))
        if k in ('fire','orb'):hit.update(lean=16,arm_f=(60,151),arm_b=(45,141),head=(2,-1))
        elif k in ('black','inferno','moon'):hit.update(lean=0,arm_f=(38,165),arm_b=(-14,35),head=(0,-1))
        elif k in ('tomoe','susanoo'):hit.update(lean=3,arm_f=(90,96),arm_b=(20,125))
        elif k=='crows':hit.update(arm_f=(12,105),arm_b=(-16,34))
    if low:
        prep.update(hip=(0,8),leg_f=(70,-48),leg_b=(38,-60));hit.update(hip=(1,8),leg_b=(38,-60))
    if u<1/3:
        q=u*3;p=lerp_pose(full(g),full(prep),smooth(min(1,q*1.6))) if q<.65 else lerp_pose(full(prep),full(hit),smooth((q-.65)/.35))
        if k=='crowdash' and q>.3:
            w=math.sin(q*math.tau*3);p.update(leg_f=(30+42*w,-15+20*w),leg_b=(30-42*w,-15-20*w))
    elif u<2/3:
        p=dict(hit);q=u*3-1;w=math.sin(q*m.active/max(1,m.rehit or m.active)*math.tau)
        if k in ('crowdash','teleport'):p.update(arm_f=(90+5*w,88),arm_b=(25+20*w,125),lean=20+4*w)
    else:
        q=u*3-2; hold=.80 if m.projectile else 0
        p=full(hit) if q<hold else lerp_pose(full(hit),full(g),smooth((q-hold)/max(.001,1-hold)))
    return full(p)

def build():
    moves={};poses={}
    for slot,name,k,h in ROWS:
        air=slot.startswith('air');low=slot.startswith('cr') or slot.startswith('air_d');sup='ult' in slot;gap=7 if h>1 else 0
        start=20 if k=='crowdash' else 13 if k=='teleport' else 6; rush=k=='crowdash'; combo=slot.startswith('combo_');last=slot in ('combo_lp_4','combo_lk_3')
        cancels=('hv','sp','sk','ult') if last else ('lp','lk','hv','sp','sk','ult') if combo or slot.endswith(('lp','lk')) else ()
        m=AttackData(name,start,(h-1)*gap+3 if h>1 else 5,12 if not last else 17,damage=42 if h==1 else 28,hitbox=(-8,85 if not low else 55,88,78 if not low else 50),level='overhead' if air else 'low' if low else 'mid',hitstun=23,blockstun=13,knockback=165 if not combo or last else 25,block_knockback=12 if h>1 else 40,hitstop=0 if h>1 else 5,rehit=gap,move_vx=1200 if rush else 0,move_window=(3,start) if rush else None,teleport=(start-2,38) if k=='teleport' else None,hover_air=air,spark='heavy' if h>1 else 'medium',shake=.30,scaling_floor=.6,cancels=cancels)
        if k in PROJECTILES:
            interval,size,speed=PROJECTILES[k];life=(h-1)*interval+3 if h>1 else 3;start=32 if k in ('moon','inferno','susanoo','tomoe') else 18
            # Travel time is excluded from the hit budget and capped on contact.
            pd=ProjectileData(f'itachi_video:{k}:{slot}',65,speed,size,(50,44),lifetime=life+(90 if speed else 0),power=7 if sup else 4,colors=((255,231,160),(235,60,26)),hitstun=210 if k=='moon' else max(24,interval+10),blockstun=14,knockback=0,block_knockback=10,hitstop=0,rehit=interval if h>1 else 0,launch=None if k=='moon' else (210,160),knockdown=k!='moon',scaling_floor=.60,spark='heavy',level='overhead' if air else 'low' if low else 'mid')
            m=AttackData(name,start,1,225 if k=='moon' else life+30,projectile=pd,projectile_frame=start,hover_air=air,spark='ultimate' if sup else 'heavy')
        moves[slot]=m;poses[slot]=[pose_at(slot,u,m) for u in (0,.15,.3,.4,.5,.6,.75,1)]
    for dst,src in ALIASES.items():moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    poses['idle']=[dict(BASE,hip=(0,i)) for i in (0,.8,0,-.6)]
    rig = dict(
        skin=(242, 194, 156),
        hair=(20, 20, 28),
        hair_style="itachi",
        eye=(215, 24, 42),
        itachi_attire=True,
        itachi_sharingan=True,
        torso=(26, 28, 32),
        under=(26, 28, 32),
        belt=(26, 28, 32),
        arm_up=(26, 28, 32),
        arm_lo=(26, 28, 32),
        glove=None,
        leg_up=(42, 44, 52),
        leg_lo=(42, 44, 52),
        boot=(42, 82, 168),
        armor=None,
        aura=(215, 32, 48),
        canvas_w=176,
    )

    rig['canvas_w']=440
    return CharacterData(id='itachi',name='Itachi Uchiha',anime='Naruto',title='Mangekyō Sharingan · Akatsuki',accent=(215,32,48),moves=moves,rig=rig,poses=poses,walk_speed=148,back_speed=122,dash_speed=395,jump_velocity=470,max_health=1740)

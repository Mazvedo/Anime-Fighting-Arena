"""Tobirama, shared Senju armor rig with independent Suiton techniques."""
from dataclasses import replace
from characters.hashirama import build as senju, P, GUARD
from attacks import AttackData, ProjectileData
import math

# Counts are gameplay targets; effects are original procedural recreations.
WATER={
 'sp':('jet','Suiton: jato de água',4,6,(140,75),520),
 'sk':('wave','Suiton: onda crescente',5,6,(170,105),0),
 'ult':('pillar','Suiton: coluna de água',14,4,(185,220),0),
 'f_sp':('jet','Suiton: lança de água',5,5,(185,70),650),
 'f_sk':('dragon','Suiton: dragão de água',7,6,(240,135),0),
 'f_ult':('vortex','Suiton: turbilhão',21,4,(310,210),0),
 'cr_sp':('wave','Suiton: onda rasteira',5,6,(175,80),0),
 'cr_ult':('pillar','Suiton: erupção de água',14,4,(235,210),0),
 'air_sp':('jet','Jato de água aéreo',4,6,(160,90),0),
 'air_sk':('dragon','Dragão de água aéreo',7,6,(220,180),0),
 'air_ult':('vortex','Turbilhão aéreo',14,4,(255,210),0),
 'sp_ult':('flash','Hiraishin: sequência luminosa',14,5,(330,245),0),
 'sk_ult':('cinema','Suiton: supremo do Segundo Hokage',76,3,(470,330),0),
 'hv_ult':('vortex','Turbilhão Senju',21,4,(350,230),0),
 'air_sp_ult':('flash','Hiraishin aéreo',14,5,(330,245),0),
 'air_sk_ult':('cinema','Supremo Suiton aéreo',76,3,(470,330),0),
 'air_hv_ult':('vortex','Turbilhão Senju aéreo',21,4,(350,230),0),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv','air_d_sp':'air_sp','air_d_sk':'air_sk','air_d_ult':'air_ult','air_d_lp':'air_lp','air_d_lk':'air_lk'}

def build():
    c=senju();c.id='tobirama';c.name='Tobirama Senju';c.title='Segundo Hokage · Suiton e Hiraishin';c.accent=(62,147,217);c.max_health=3350;c.walk_speed=165;c.back_speed=134;c.dash_speed=465
    c.rig.pop('hashirama_hair',None)
    c.rig.update(tobirama_attire=True,hair=(222,227,231),hair_style='madara',skin=(235,204,173),eye=(169,43,43),aura=(65,174,255),canvas_w=320)
    for slot,(kind,label,hits,gap,size,speed) in WATER.items():
        old=c.moves[slot];air=slot.startswith('air_');startup=24 if kind=='cinema' else 17 if kind in ('flash','dragon','vortex','pillar') else 11
        life=(hits-1)*gap+3
        # Fixed fields begin at the target; jets travel across the arena.
        # Moving jets have extra lifespan to reach a distant opponent.
        proj=ProjectileData(name=f'tobirama:{kind}:{slot}',damage=10 if hits>=70 else 27 if hits>=14 else 40,speed=speed,size=size,spawn=(45,44),lifetime=life+(40 if speed else 0),power=8 if hits>=14 else 5,colors=((240,252,255),(55,160,255)),hitstun=24,blockstun=15,knockback=0,block_knockback=0,hitstop=0 if hits>10 else 1,rehit=gap,launch=(240,190),knockdown=True,spark='ultimate' if 'ult' in slot else 'heavy',shake=.12,scaling_floor=.45)
        c.moves[slot]=AttackData(label,startup,1,life+12,cost=old.cost,projectile=proj,projectile_frame=startup,hover_air=air,spark='heavy')
        seq=('guard','seal','seal','summon','palm','palm','seal','guard') if kind in ('cinema','flash','vortex','dragon','pillar') else ('guard','seal','seal','palm','palm','guard')
        c.poses[slot]=[dict(P[k],ground=not air) for k in seq]
    for slot in ('hv','f_hv','f_lp','f_lk','air_hv','air_d_hv'):
        c.moves[slot]=replace(c.moves[slot],name={'hv':'Sequência Senju','f_hv':'Investida veloz Senju','f_lp':'Palma veloz','f_lk':'Chute em avanço','air_hv':'Sequência aérea','air_d_hv':'Impacto descendente'}[slot])
    c.moves['throw']=replace(c.moves['throw'],name='Contra-ataque do Segundo Hokage')
    for dst,src in ALIASES.items():
        c.moves[dst]=replace(c.moves[src]);c.poses[dst]=[dict(p) for p in c.poses[src]]
    c.poses['idle']=[dict(GUARD,lean=2+i,arm_f=(18,163),arm_b=(-15,65),leg_f=(25,-7),leg_b=(-29,-12)) for i in (0,1,0,-1)]
    c.poses['intro']=[dict(P[k]) for k in ('guard','seal','summon','guard')]
    c.poses['win']=[dict(P[k]) for k in ('seal','guard')]
    return c

def style(slot):
    return WATER.get(ALIASES.get(slot,slot),('melee',))[0]

"""Hiruzen Sarutobi, original procedural adaptation of the reference match."""
from dataclasses import replace
from characters.hashirama import build as base, P, GUARD
from attacks import AttackData, ProjectileData

# kind, name, count, interval, size, travelling speed
TECH={
 'sp':('staff','Enma: bastão extensível',4,7,(160,85),0),
 'sk':('wind','Fūton: turbilhão',7,5,(130,145),0),
 'ult':('lightning','Raiton: descarga luminosa',11,5,(220,165),0),
 'f_sp':('fire','Katon: rajada de fogo',5,6,(120,80),520),
 'f_sk':('earth','Doton: muralha de terra',6,6,(175,125),0),
 'f_ult':('elements','Cinco naturezas de chakra',21,4,(350,220),0),
 'cr_sp':('earth','Doton: rochas ascendentes',4,6,(150,125),0),
 'cr_ult':('water','Suiton: onda ascendente',10,5,(205,150),0),
 'air_sp':('staff','Enma: bastão aéreo',4,7,(160,110),0),
 'air_sk':('fire','Katon aéreo',5,6,(140,105),0),
 'air_ult':('lightning','Raiton aéreo',11,5,(240,190),0),
 'sp_ult':('elements','Hiruzen: cinco elementos',30,4,(420,250),0),
 'sk_ult':('specter','Shiki Fūjin: invocação espectral',24,5,(330,300),0),
 'hv_ult':('staff','Enma: sequência do Terceiro Hokage',14,5,(240,150),0),
 'air_sp_ult':('elements','Cinco elementos aéreos',30,4,(420,250),0),
 'air_sk_ult':('specter','Invocação espectral aérea',24,5,(330,300),0),
 'air_hv_ult':('staff','Enma: sequência aérea',14,5,(240,150),0),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult','d_air_hv':'air_d_hv','air_d_sp':'air_sp','air_d_sk':'air_sk','air_d_ult':'air_ult','air_d_lp':'air_lp','air_d_lk':'air_lk'}
G=dict(GUARD,lean=13,arm_f=(45,155),arm_b=(26,144),leg_f=(38,-16),leg_b=(-38,-18))
def build():
 c=base();c.id='hiruzen';c.name='Hiruzen Sarutobi';c.title='Terceiro Hokage · Enma e cinco naturezas';c.accent=(155,164,112);c.max_health=3250;c.walk_speed=149;c.back_speed=123;c.dash_speed=420
 c.rig=dict(c.rig);c.rig.pop('madara_attire',None);c.rig.pop('hashirama_hair',None);c.rig.update(hiruzen_sprite=True,skin=(223,181,135),hair=(218,219,209),hair_style='hiruzen',torso=(59,63,43),under=(42,45,32),arm_up=(59,63,43),arm_lo=(59,63,43),leg_up=(59,63,43),leg_lo=(50,53,36),boot=(33,36,27),aura=(78,177,255),canvas_w=320,scale=.93,char_id='hiruzen')
 for slot,(kind,name,n,gap,size,speed) in TECH.items():
  old=c.moves[slot]; air=slot.startswith('air');start=24 if kind in ('elements','specter') else 14 if kind in ('earth','lightning','wind','water') else 9;life=(n-1)*gap+3
  proj=ProjectileData(name=f'hiruzen:{kind}:{slot}',damage=15 if n>=24 else 27 if n>=10 else 42,speed=speed,size=size,spawn=(45,44),lifetime=life+(40 if speed else 0),power=9 if 'ult' in slot else 5,colors=((244,252,255),(62,162,249)),hitstun=24,blockstun=14,knockback=0,block_knockback=0,hitstop=0,rehit=gap,launch=(220,160),knockdown=True,spark='ultimate' if 'ult' in slot else 'heavy',shake=.12,scaling_floor=.45)
  c.moves[slot]=AttackData(name,start,1,life+12,cost=old.cost,projectile=proj,projectile_frame=start,hover_air=air,spark='heavy')
  seq=['guard','seal','seal','summon','palm','palm','guard'] if kind!='staff' else ['guard','dash','palm','cross','rise','guard']
  c.poses[slot]=[dict(P[k],ground=not air) for k in seq]
 for slot in ('lp','lk','hv','f_lp','f_lk','f_hv','cr_lp','cr_lk','cr_hv','air_lp','air_lk','air_hv','air_d_hv','throw'):
  c.moves[slot]=replace(c.moves[slot],name='Hiruzen: '+{'lp':'palma','lk':'chute','hv':'combo do Hokage','f_lp':'palma em avanço','f_lk':'chute em avanço','f_hv':'sequência do Hokage','cr_lp':'palma baixa','cr_lk':'rasteira','cr_hv':'golpe ascendente','air_lp':'palma aérea','air_lk':'chute aéreo','air_hv':'combo aéreo','air_d_hv':'impacto descendente','throw':'contra-ataque'}[slot])
 for dst,src in ALIASES.items():c.moves[dst]=replace(c.moves[src]);c.poses[dst]=[dict(p) for p in c.poses[src]]
 c.poses['idle']=[dict(G,lean=13+i,hip=(0,i*.25)) for i in (0,1,0,-1)]
 c.poses['intro']=[dict(P[k]) for k in ('guard','seal','summon','guard')];c.poses['win']=[dict(P[k]) for k in ('seal','guard')]
 return c

def style(slot):return TECH.get(ALIASES.get(slot,slot),('melee',))[0]

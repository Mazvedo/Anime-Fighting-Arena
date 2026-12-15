"""Rock Lee: reference-inspired game animation timelines for L commands."""
from attacks import AttackData
from dataclasses import replace
import math

# title, startup, number of hits, interval, damage, energy, recovery, effect
SPECS={
 'sp':('Dynamic Entry Rush',6,4,4,58,20,14,'dash'),
 'sk':('Leaf Rising Storm',7,4,5,48,20,15,'rise'),
 'f_sp':('Front Lotus Rush',7,6,4,46,24,16,'cross'),
 'f_sk':('Primary Lotus',9,14,2,18,38,17,'whirl'),
 'cr_sp':('Rasteira Furacão',7,4,4,38,20,15,'sweep'),
 'air_sp':('Dynamic Entry aéreo',5,5,4,34,20,15,'aircross'),
 'air_sk':('Lotus aéreo',5,6,4,34,20,17,'fall'),
 'ult':('Vento da Folha: sequência',12,6,5,49,55,20,'wheel'),
 'f_ult':('Investida dos Portões',14,20,3,24,80,22,'dash'),
 'cr_ult':('Lótus: espiral ascendente',13,6,5,55,68,22,'rise'),
 'air_ult':('Lótus aéreo: queda',9,4,7,72,65,24,'fall'),
 'sk_ult':('Quinto Portão: turbilhão',17,20,3,28,85,24,'whirl'),
 'sp_ult':('Lótus Reversa',21,27,3,27,100,27,'cross'),
 'hv_ult':('Impacto meteórico',15,8,5,52,85,24,'meteor'),
 'air_sk_ult':('Turbilhão aéreo',11,16,3,30,85,24,'airwheel'),
 'air_sp_ult':('Lótus Reversa aérea',14,27,3,25,100,28,'aircross'),
 'air_hv_ult':('Meteoro aéreo',10,8,5,46,85,24,'airmeteor'),
}
ALIASES={'il_ult':'sp_ult','air_il_ult':'air_sp_ult'}

def install(moves, poses, guard):
    for slot,(name,start,hits,gap,dmg,cost,rec,style) in SPECS.items():
        air=slot.startswith('air_')
        moves[slot]=AttackData(name=name,startup=start,active=(hits-1)*gap+1,recovery=rec,
            damage=dmg,hitbox=(-4,104,106,104),level='overhead' if air else 'low' if style=='sweep' else 'mid',
            cost=cost,rehit=gap,hitstop=1,hitstun=27,blockstun=15,knockback=340,
            block_knockback=12,launch=(230,210),knockdown=True,hover_air=True,
            spark='heavy',shake=.5,scaling_floor=.65,invuln=(0,min(start,8)))
        poses[slot]=[dict(guard,ground=not air),dict(guard,ground=not air)]
    for dst,src in ALIASES.items():
        moves[dst]=replace(moves[src]);poses[dst]=poses[src]

def spec(slot): return SPECS.get(ALIASES.get(slot,slot))

def animation(slot,u,guard):
    """Keyframes authored in the engine's startup/active/recovery space."""
    name,start,hits,gap,dmg,cost,rec,style=spec(slot)
    air=slot.startswith('air_'); p=dict(guard,ground=not air,rocklee_aura='none',headband=None)
    # Distinct silhouette keyframes, using the engine's articulated sprite.
    keys={
      'coil':dict(lean=29,leg_f=(66,-42),leg_b=(37,-63),arm_f=(48,145),arm_b=(-28,132)),
      'charge':dict(lean=-5,leg_f=(26,-8),leg_b=(-30,-12),arm_f=(-40,-12),arm_b=(47,35)),
      'dash':dict(lean=55,leg_f=(45,-35),leg_b=(-56,-30),arm_f=(-64,-40),arm_b=(-80,-55)),
      'dash2':dict(lean=52,leg_f=(-48,-32),leg_b=(62,-34),arm_f=(-58,-42),arm_b=(-72,-48)),
      'arc':dict(lean=-25,leg_f=(112,92),leg_b=(-14,2),arm_f=(35,138),arm_b=(-56,65)),
      'arc2':dict(lean=18,leg_f=(9,-12),leg_b=(106,82),arm_f=(65,130),arm_b=(-20,148)),
      'lift':dict(lean=-35,leg_f=(145,170),leg_b=(-12,3),arm_f=(65,105),arm_b=(-58,100)),
      'tuck':dict(lean=12,leg_f=(110,-62),leg_b=(65,-76),arm_f=(55,148),arm_b=(-35,158)),
      'spin':dict(lean=72,leg_f=(80,80),leg_b=(-60,-70),arm_f=(108,85),arm_b=(-88,-55)),
      'spin2':dict(lean=-65,leg_f=(120,110),leg_b=(-22,-18),arm_f=(38,100),arm_b=(-65,82)),
      'jab':dict(lean=23,arm_f=(91,90),arm_b=(38,145),leg_f=(32,-12),leg_b=(-28,-8)),
      'cross':dict(lean=25,arm_b=(90,91),arm_f=(32,145),leg_f=(24,-8),leg_b=(-28,-12)),
      'drop':dict(lean=65,leg_f=(40,20),leg_b=(-48,-16),arm_f=(72,22),arm_b=(-18,44)),
      'land':dict(lean=45,leg_f=(77,-56),leg_b=(55,-70),arm_f=(42,120),arm_b=(-45,117)),
    }
    sequences={
     'sweep':('coil','arc2','spin','arc'),
     'wheel':('arc','jab','arc2','cross','arc','lift'),
     'dash':('dash','jab','dash2','cross','arc','jab','lift'),
     'rise':('coil','lift','arc2','lift','spin','drop'),
     'fall':('tuck','spin','spin2','drop'),
     'whirl':('arc','spin','arc2','spin2','lift','arc'),
     'cross':('dash','lift','jab','arc','cross','spin','arc2','spin2','drop'),
     'meteor':('dash','lift','tuck','spin','drop'),
     'airwheel':('arc','spin','arc2','spin2','arc'),
     'aircross':('jab','spin','arc','cross','spin2','drop'),
     'airmeteor':('tuck','arc','spin2','drop'),
    }
    if u<1/3:
        q=u*3
        k='tuck' if air else 'charge' if style in ('cross','whirl','dash') and q<.6 else 'coil' if q<.55 or style=='sweep' else 'dash'
        p.update(keys[k]);p['lee_phase']='prep';p['lee_power']=math.sin(q*math.pi/2)
    elif u<2/3:
        q=(u-1/3)*3; seq=sequences[style]
        idx=min(hits-1,int(q*((hits-1)*gap+1)/gap))
        k=seq[idx%len(seq)] if idx<hits-1 else seq[-1]
        p.update(keys[k]);p['lee_phase']='hit';p['lee_power']=.8+.2*math.sin(q*math.tau*hits)**2
        if style in ('rise','cross','meteor','fall','aircross','airmeteor','airwheel','whirl') and (air or q>.18):p['ground']=False
        p['lee_last']=idx==hits-1
        p['lee_limb']='foot' if k in ('arc','arc2','lift','spin','spin2','drop') else 'hand'
    else:
        q=(u-2/3)*3;p.update(keys['land'] if q<.5 else guard)
        p['lee_phase']='end';p['lee_power']=max(0,1-q*1.7);p['lee_last']=True
    # Todos os golpes ligados ao botão L entram no modo Oito Portões: aura verde intensa,
    # olhos brilhando e expressão mais agressiva, inspirados na referência enviada.
    power = p['lee_power']
    if 'ult' in slot and power > 0.025:
        p['lee_gate_mode']='eight'
        p['lee_gate_glow']=min(1.0, 0.45 + power * 0.85)
    p['lee_style']=style;p['lee_u']=u
    return p

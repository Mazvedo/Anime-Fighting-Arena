"""Original pixel-art adaptations of the supplied Bills and Whis game footage."""
from dataclasses import replace
from attacks import AttackData, ProjectileData
from characters.base import CharacterData

DODGE={'bills':.50,'whis':.95,'vados':.95,'mui_goku':.90,'obito':.30,'tobi':.75,'tobi_guerra':.30,'awamo':.95,'sour':.95,'camparri':.95,'cognac':.95,'cukatail':.95,'korn':.95,'mojito':.95,'kusu':.95,'marcarita':.95,'martinu':.95}
PURPLE=((255,235,255),(195,24,235)); BLUE=((250,255,255),(75,192,255)); SUN=((255,245,161),(255,91,20))

def build(cid):
    whis=cid=='whis'; colors=BLUE if whis else PURPLE
    guard=dict(lean=-5,arm_f=(25,150),arm_b=(-20,15),leg_f=(18,1),leg_b=(-23,-5)) if not whis else dict(lean=-4,arm_f=(22,65),arm_b=(-16,18),leg_f=(12,2),leg_b=(-17,-5))
    poses={}; moves={}
    P={ 'guard':guard,'jab':dict(guard,lean=18,arm_f=(92,89)), 'cross':dict(guard,lean=22,arm_b=(92,90)), 'kick':dict(guard,lean=-17,leg_f=(105,103)), 'rise':dict(guard,lean=-9,arm_f=(135,172)), 'slam':dict(guard,lean=35,arm_f=(68,45)), 'dash':dict(guard,lean=30,arm_f=(65,82),leg_f=(35,-12)), 'low':dict(guard,lean=25,hip=(2,8),leg_f=(70,65)), 'cast':dict(guard,lean=4,arm_f=(95,91)), 'up':dict(guard,arm_f=(165,169)), 'charge':dict(guard,arm_f=(45,145),arm_b=(-42,130)), 'dodge':dict(guard,lean=-32,arm_f=(12,24)), 'staff':dict(guard,lean=10,arm_f=(91,83),staff_angle=-35), 'staff_up':dict(guard,arm_f=(130,152),staff_angle=-70), 'staff_down':dict(guard,lean=24,arm_f=(70,60),staff_angle=25)}
    def keys(slot, seq):
        poses[slot]=[dict(P[k],ground=not slot.startswith('air_')) for k in ['guard']+seq+['guard']]
    def melee(slot,name,seq,count=1,gap=4,damage=75,cost=0,reach=86,dash=0,start=5,launch=None,low=False):
        air=slot.startswith('air_'); active=(count-1)*gap+1 if count>1 else 5
        moves[slot]=AttackData(name=name,startup=start,active=active,recovery=13,damage=damage,hitbox=(-9,86 if not low else 48,reach,80 if not low else 42),level='overhead' if air else 'low' if low else 'mid',hitstun=22,blockstun=13,knockback=290,block_knockback=20 if count>1 else 90,hitstop=1 if count>1 else 6,rehit=gap if count>1 else 0,move_vx=dash,move_window=(0,start+1) if dash else None,hover_air=air,launch=launch,knockdown=bool(launch),cost=cost,spark='heavy' if launch else 'medium',shake=.3,scaling_floor=.30)
        keys(slot,seq)
    def energy(slot,name,style,size,life,gap,damage,cost=20,speed=0,homing=0,seq=None,start=12):
        # Prefix identifies the custom procedural effect, not a generic projectile skin.
        col=SUN if style=='sun' else colors
        p=ProjectileData(name=f'duo:{style}:{name}',damage=damage,speed=speed,size=size,spawn=(34,50),lifetime=life,power=12 if cost>=60 else 5,kind='beam' if style=='beam' else 'ball',colors=col,rehit=gap,hitstop=1,hitstun=20,knockback=3 if gap else 200,block_knockback=4,homing=homing,extend_speed=76800 if style=='beam' else 0,spark='heavy' if cost>=60 else 'medium',shake=.2,scaling_floor=.30)
        moves[slot]=AttackData(name=name,startup=start,active=1,recovery=life+5 if speed==0 else 19,damage=0,hitbox=None,projectile=p,projectile_frame=start,cost=cost,hover_air=slot.startswith('air_'),spark='heavy')
        keys(slot,seq or ['up' if style in ('pillar','sun','rain') else 'cast','cast'])
    seq=['staff','staff_up','staff_down','kick'] if whis else ['jab','cross','kick','rise']
    melee('lp','Toque do cajado' if whis else 'Toque veloz',[seq[0]],damage=40)
    melee('lk','Impacto forte',[seq[2]],damage=65)
    melee('f_lp','Avanço instantâneo',['dash',seq[0]],dash=400,damage=45)
    melee('f_lk','Chute em avanço',['dash','kick'],dash=300,damage=70)
    melee('cr_lp','Ataque baixo',['low'],low=True,damage=38)
    melee('cr_lk','Varredura',['low','kick'],low=True,damage=60)
    melee('cr_hv','Elevação',['rise'],launch=(130,370))
    melee('air_lp','Toque aéreo',[seq[0]],damage=42)
    melee('air_lk','Chute aéreo',['kick'],damage=65)
    melee('air_d_hv','Impacto descendente',['slam'],launch=(170,-150))
    melee('throw','Desvio e impacto',['dodge',seq[0]],damage=105,launch=(300,140))
    moves['cr_sk']=AttackData(name='Carregamento divino',startup=4,active=60,recovery=8,damage=0,hitbox=None,spark='light');keys('cr_sk',['charge','charge'])
    if whis:
        melee('hv','Rajada angelical',seq,94,1,9,15,reach=112)
        melee('sk','Passo instantâneo e cajado',['dodge','dash','staff'],5,4,55,15,dash=520,launch=(260,130))
        melee('f_hv','Sequência aérea do cajado',seq,51,1,12,20,reach=108,launch=(140,300))
        melee('f_sp','Deslocamento e golpe',['dash','staff'],5,4,45,20,dash=550)
        melee('f_sk','Reflexos angelicais',seq,91,1,9,25,reach=110,dash=320)
        melee('f_ult','Rajada de 250 acertos',seq,250,1,5,75,reach=122,launch=(320,190))
        melee('air_hv','Sequência aérea',seq,51,1,10,15,reach=105)
        melee('air_sk','Cajado instantâneo',['dash','staff_down'],5,4,50,20,dash=450)
        energy('sp','Pilar de luz azul','pillar',(95,300),48,2,30)
        energy('ult','Esfera e pilar celeste','pillar',(155,330),88,2,28,65)
        energy('cr_sp','Onda de luz','orb',(80,80),75,0,130,speed=480,homing=3)
        energy('cr_ult','Coluna de luz','pillar',(175,340),48,2,45,65)
        energy('air_sp','Esfera branca','orb',(95,95),85,0,140,speed=420,homing=4)
        energy('air_ult','Queda de luz','pillar',(120,330),88,2,25,65)
        energy('sk_ult','Explosão azul e rosa','burst',(270,270),120,1,16,85)
        energy('sp_ult','Sequência celestial — até 999 acertos','final',(320,340),1000,1,5,100,start=18)
        energy('air_sk_ult','Pilares celestes','pillar',(190,340),88,2,35,85)
        energy('air_sp_ult','Sequência celestial aérea','final',(320,340),1000,1,5,100,start=18)
    else:
        melee('hv','Sequência de quatro golpes',seq,4,5,45,launch=(230,160))
        melee('sk','Investida e impacto',['dash','slam'],2,7,80,20,dash=500,launch=(330,130))
        melee('f_hv','Combo de onze acertos',seq,11,4,27,10,reach=98)
        melee('f_sp','Rajada de 24 acertos',seq,24,3,20,25,reach=110,dash=350)
        melee('f_sk','Golpes e chute descendente',['jab','cross','kick','slam'],12,4,30,25,reach=110,launch=(300,110))
        melee('f_ult','Combo de 30 golpes',seq,30,3,23,65,reach=120,launch=(350,200))
        melee('air_hv','Sequência aérea',seq,12,4,27,reach=110,launch=(220,-140))
        melee('air_sk','Impacto descendente',['dash','slam'],4,5,55,20,dash=280,launch=(250,-180))
        energy('sp','Esfera roxa','orb',(38,38),95,0,110,speed=520)
        energy('ult','Chuva de esferas magenta','rain',(210,250),75,3,35,60)
        energy('cr_sp','Esfera de destruição','orb',(95,95),100,3,40,speed=270,homing=3)
        energy('cr_ult','Rajada magenta — 98 acertos','beam',(1280,120),99,1,14,70)
        energy('air_sp','Esfera aérea','orb',(58,58),90,0,125,speed=420,homing=3)
        energy('air_ult','Vórtice magenta','vortex',(170,170),64,3,40,65)
        energy('sk_ult','Explosão de destruição','burst',(230,230),51,3,55,85)
        energy('sp_ult','Esfera colossal laranja','sun',(540,540),92,1,19,100,start=25)
        energy('air_sk_ult','Vórtice de destruição','vortex',(225,225),84,3,42,80)
        energy('air_sp_ult','Esfera colossal aérea','sun',(540,540),92,1,19,100,start=25)
    for dst,src in [('il_ult','sp_ult'),('air_il_ult','air_sp_ult'),('d_air_hv','air_d_hv')]:
        moves[dst]=replace(moves[src]);poses[dst]=poses[src]
    skin=(124,177,214) if whis else (146,105,172)
    cloth=(118,20,76) if whis else (36,157,222)
    rig=dict(god_duo=cid,skin=skin,hair=(233,240,247) if whis else skin,hair_style='aizen',eye=(47,53,76) if whis else (247,211,60),torso=cloth if whis else skin,under=cloth,belt=(24,108,155),arm_up=cloth if whis else skin,arm_lo=cloth if whis else skin,glove=None,leg_up=cloth,leg_lo=cloth,boot=(239,242,248) if whis else (94,77,69),armor=None,aura=colors[1],canvas_w=192,scale=1.10 if whis else 1.0)
    return CharacterData(id=cid,name='Whis' if whis else 'Bills',anime='Dragon Ball Super',title='Anjo' if whis else 'Deus da Destruição',accent=colors[1],max_health=16000 if whis else 13000,walk_speed=205 if whis else 190,dash_speed=560 if whis else 490,stand_h=95 if whis else 85,moves=moves,rig=rig,poses=poses)

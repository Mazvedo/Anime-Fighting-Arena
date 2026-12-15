"""Cosmetic selection family with independent fictional arcade kits."""
from dataclasses import replace
from attacks import AttackData,ProjectileData
# id, name, angel, skin, trousers, sash, collar, scale, width, speed, VFX, accent, attack name
ROWS=[
('iwan','Iwan','awamo',(43,43,41),(82,183,204),(23,117,112),(51,119,144),.83,1.18,225,'blade',(96,222,255),'Cortes de energia'),
('helles','Helles','sour',(207,155,115),(242,239,225),(28,144,146),(47,159,160),1.06,.90,196,'arrow',(247,205,86),'Arco divino'),
('mosco','Mosco','camparri',(151,194,77),(135,176,69),(65,83,60),(75,146,39),1.19,1.55,150,'laser',(139,252,91),'Laser de Mosco'),
('quitela','Quitela','cognac',(225,203,81),(100,169,49),(25,99,75),(64,142,54),.84,.9,248,'dash',(238,224,88),'Investida furtiva'),
('arak','Arak','cukatail',(181,160,134),(233,201,48),(114,99,27),(224,181,39),1.02,.86,187,'electric',(136,198,255),'Feixes elétricos'),
('champa','Champa','vados',(148,94,154),(204,43,69),(142,19,31),(182,41,61),1.02,1.38,164,'impact',(240,72,166),'Impacto colossal'),
('liquiir','Liquiir','korn',(235,164,39),(153,27,42),(107,43,125),(132,43,48),1.10,1.02,222,'tails',(255,171,62),'Rajadas das caudas'),
('sidra','Sidra','mojito',(130,166,96),(136,91,175),(76,39,115),(141,90,174),.94,1.35,164,'shield',(134,214,150),'Barreira destrutiva'),
('rumoosh','Rumoosh','kusu',(224,126,151),(235,101,30),(65,57,153),(210,107,34),1.13,1.14,182,'sonic',(255,146,194),'Rugido sônico'),
('belmod','Belmod','marcarita',(173,221,222),(42,131,207),(211,104,32),(207,69,103),1.06,.97,198,'cards',(255,108,184),'Cartas de ki'),
('giin','Giin','martinu',(107,175,172),(111,85,163),(37,35,103),(101,67,155),1.10,1.05,230,'rush',(90,224,212),'Sequência divina'),
]
GODS={r[0]:r for r in ROWS}
IDS=('bills',*GODS)
ANGELS={'bills':'whis',**{r[0]:r[2] for r in ROWS}}

def add_hakai(c):
    # Existing U+L slot, 3 KI bars through the shared cost system.
    for slot in ('hv_ult','air_hv_ult'):
        p=ProjectileData('duo:hakai:Hakai',100,380,(55,58),(39,54),lifetime=65,power=20,colors=((249,223,255),(172,42,246)),hitstun=32,blockstun=18,hitstop=8,hitkill_unblocked=True,spark='ultimate')
        c.moves[slot]=AttackData(name='Hakai',startup=32,active=1,recovery=30,projectile=p,projectile_frame=32,cost=75,hover_air=slot.startswith('air'),spark='ultimate')
        c.poses[slot]=[dict(pose) for pose in c.poses['sp']]
    c.moves['hv_ult'].slot='hv_ult';c.moves['air_hv_ult'].slot='air_hv_ult'
    return c

def build(cid):
    from characters.god_duo import build as base
    c=base('bills');add_hakai(c)
    if cid=='bills':return c
    _,name,angel,skin,pants,belt,collar,scale,width,speed,style,col,label=GODS[cid]
    c.id=cid;c.name=name;c.title='Deus da Destruição';c.accent=col;c.walk_speed=speed;c.dash_speed=speed*2.6;c.stand_h=round(85*scale);c.pushbox_w=round(34*width)
    torso=(239,238,223) if cid in ('iwan','sidra') else skin
    c.rig.update(god_variant=cid,skin=skin,torso=torso,under=skin,arm_up=skin,arm_lo=skin,leg_up=pants,leg_lo=pants,belt=belt,god_collar=collar,aura=col,scale=scale,angel_width=width,canvas_w=256)
    # Primary projectile variants; other Bills moves retain the common framework.
    for slot in ('sp','cr_sp','air_sp'):
        old=c.moves[slot];p=old.projectile
        size,speed2,gap,life=(100,65),540,0,72
        if style=='shield':size,speed2,gap,life=(100,110),0,6,42
        elif style=='sonic':size,speed2,gap,life=(190,130),0,0,25
        elif style in ('electric','tails','cards'):size,speed2,gap,life=(145,100),440,5,50
        elif style in ('laser','arrow'):size,speed2=(145,24),740
        elif style in ('impact','dash','rush'):size,speed2,gap,life=(100,90),470,3,40
        proj=replace(p,name='duo:'+style+':'+label,colors=((255,250,240),col),size=size,speed=speed2,rehit=gap,lifetime=life,homing=0,hitstun=26)
        if style=='sonic':proj.god_paralyze_ticks=90
        c.moves[slot]=replace(old,name=label,projectile=proj,startup=9 if style in ('dash','rush','blade') else 16,projectile_frame=9 if style in ('dash','rush','blade') else 16,recovery=24)
    for slot in ('ult','sk_ult','air_sk_ult'):
        old=c.moves[slot];p=old.projectile
        c.moves[slot]=replace(old,name=label+' — supremo',projectile=replace(p,name='duo:'+style+':'+label,colors=((255,250,240),col),kind='ball',extend_speed=0))
    for slot in ('hv','f_hv','sk','f_sk'):
        m=c.moves[slot];c.moves[slot]=replace(m,name=label+' — combo',startup=max(4,m.startup+(4 if cid in ('mosco','champa') else -1 if cid in ('quitela','liquiir','giin') else 0)),damage=round(m.damage*(1.25 if cid in ('mosco','champa','rumoosh') else 1)),move_vx=m.move_vx*(1.25 if cid in ('quitela','liquiir','giin') else 1))
    if cid=='champa':
        for slot,m in c.moves.items():
            if 'ult' in slot and 'hv_ult' not in slot:m.recovery+=16
    if cid=='rumoosh':c.moves['sp'].projectile.god_paralyze_ticks=90
    return c

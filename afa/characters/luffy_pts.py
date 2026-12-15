"""Luffy before the timeskip, Enies Lobby. Two round-local forms; no Haki."""
import math
from attacks import AttackData
from characters.base import CharacterData
from characters.luffy_base_rework import keys as stardust_keys, SPECS as ORIGINAL

# slot: normal name, Gear 2 name, template, range, hit count
TABLE = {
'lp':('Pistol','Jet Pistol','lp',100,1),'lk':('Whip','Jet Whip','lk',104,1),
'hv':('Bazooka','Jet Bazooka','hv',125,1),'sp':('Rifle','Jet Rifle','cr_sk',155,1),
'sk':('Gatling','Jet Gatling','sk',137,10),'ult':('Storm','Jet Storm','sk',155,16),
'f_lp':('Bullet','Jet Bullet','lp',115,1),'f_lk':('Stamp','Jet Stamp','f_lk',120,1),
'f_hv':('Cannon','Jet Cannon','hv',145,1),'f_sp':('Twin Pistol','Twin Jet Pistol','hv',150,2),
'f_sk':('Axe','Jet Axe','f_sk',118,1),'f_ult':('Cannon: impacto máximo','Jet Bazooka máxima','hv',180,1),
'cr_lp':('Gatling baixo','Jet Gatling baixo','cr_lp',100,5),'cr_lk':('Sweep','Jet Sweep','cr_lk',112,1),
'cr_hv':('Bell','Jet Bell','cr_hv',70,1),'cr_sp':('Bullet rasteiro','Jet Bullet rasteiro','cr_sk',126,1),
'cr_sk':('Rifle baixo','Jet Rifle baixo','cr_sk',150,1),'cr_ult':('Stamp duplo','Jet Stamp duplo','cr_ult',140,2),
'air_lp':('Pistol aéreo','Jet Pistol aéreo','air_lp',100,1),'air_lk':('Axe aéreo','Jet Axe aéreo','air_lk',100,1),
'air_hv':('Bazooka aérea','Jet Bazooka aérea','hv',140,1),'air_d_hv':('Stamp descendente','Jet Stamp descendente','air_d_hv',95,1),
'air_sp':('Gatling aéreo','Jet Gatling aéreo','air_sp',138,8),'air_sk':('Rifle aéreo','Jet Rifle aéreo','air_lp',155,1),
'air_ult':('Storm aéreo','Jet Storm aéreo','air_sp',155,18),'throw':('Rocket: arremesso','Jet Rocket: arremesso','hv',46,1),
'sp_ult':('Gatling: força total','Jet Gatling: Enies Lobby','sk',176,23),'sk_ult':('Storm: tempestade elástica','Jet Gatling final','sk',185,32),
'air_sk_ult':('Gatling aéreo máximo','Jet Gatling aéreo máximo','air_sp',175,20),'air_sp_ult':('Bazooka descendente','Jet Bazooka descendente','hv',175,1),
'hv_ult':('Gear 2','Jet Bazooka: final','hv',165,1),
'combo_lp_1':('Pistol curto','Jet Pistol curto','combo_lp_1',60,1),'combo_lp_2':('Retorno elástico','Retorno Jet','combo_lp_2',65,1),
'combo_lp_3':('Stamp curto','Jet Stamp curto','combo_lp_3',65,1),'combo_lp_4':('Elevação elástica','Jet Upper','combo_lp_4',70,1),
'combo_lk_1':('Whip','Jet Whip','combo_lk_1',78,1),'combo_lk_2':('Bazooka curta','Jet Bazooka curta','combo_lk_2',82,1),
'combo_lk_3':('Chute ascendente','Jet chute ascendente','combo_lk_3',85,1),
}
KICKS={'kick','sweep','axe','highkick'}
RUSH={'rush','lowrush'}
IDLE=dict(lean=5,hip=(0,0),head=(1,0),arm_f=(35,110),arm_b=(-18,95),leg_f=(24,-10),leg_b=(-24,-12))

def clean(p):
    return {k:v for k,v in p.items() if not k.startswith(('luffy_','lf_'))}

def make_keys(slot):
    _,_,template,reach,_=TABLE[slot]
    kind=ORIGINAL[template][1];ps=[clean(p) for p in stardust_keys(template)]
    for p in ps:
        if slot.startswith('air_'):p.update(ground=False)
        if slot.startswith('cr_'):p.update(hip=(0,4),leg_b=(48,-70))
    for p in ps[1:3]:
        if kind in KICKS:p['stretch_lf']=max(1.,(reach-10)/36.)
        elif kind not in ('head','upper'):
            p['stretch_b' if kind=='back' else 'stretch_f']=max(1.,(reach-18)/25.)
            if kind=='double':p['stretch_b']=p['stretch_f']*.94
        for k in ('fist_f','fist_b'):p[k]=min(5.8,p.get(k,3.8))
    return ps

def build(form=0):
    g=int(bool(form));moves={};poses={}
    for slot,(base,jet,template,reach,hits) in TABLE.items():
        _,kind,_,st,ac,rc,_=ORIGINAL[template]
        sup='ult' in slot; air=slot.startswith('air_');chain=slot.startswith('combo_'); low=slot.startswith('cr_')
        gap=3 if g else 5
        st=max(2,round(st*(.70 if g else 1)))+ (8 if sup else 0)
        ac=(hits-1)*gap+2 if hits>1 else max(3,round(ac*(.8 if g else 1)))
        rc=max(5,round(rc*(.70 if g else 1)))
        if sup:rc+=6
        y=44 if kind=='sweep' or low else 89 if kind in ('upper','highkick') else 76
        box=(5,y,reach,53 if air or hits>1 else 34)
        m=AttackData('Gomu Gomu no '+(jet if g else base),st,ac,rc,damage=34 if hits>1 else 55 if chain else 110,hitbox=box,level='low' if kind=='sweep' else 'overhead' if air else 'mid',hitstun=24 if hits>1 or chain else 25,blockstun=12,knockback=115 if hits>1 else 135,block_knockback=55,hitstop=0 if hits>1 else 5,rehit=gap if hits>1 else 0,move_vx=(240 if g else 140) if slot.startswith('f_') else 0,move_window=(0,st) if slot.startswith('f_') else None,spark='ultimate' if sup else 'heavy' if not chain else 'medium',shake=.75 if sup else .23,hover_air=air and hits>1,cancels=('lp','lk','hv','sp','sk','ult') if chain or slot in ('lp','lk','hv') else ())
        if slot=='throw':m=AttackData('Gomu Gomu no '+(jet if g else base),5,2,24,damage=115,is_throw=True,throw_range=46,throw_release=15,launch=(160,170),spark='heavy')
        if kind in ('upper','highkick','axe') or sup:m.launch=(145,180);m.knockdown=True
        if slot=='hv_ult' and not g:m.name='Gear 2';m.damage=0;m.hitbox=None;m.launch=None;m.knockdown=False
        moves[slot]=m;poses[slot]=make_keys(slot)
    poses['idle']=[dict(IDLE,hip=(0,math.sin(i*math.tau/8)*.6),arm_f=(35+2*math.sin(i*math.tau/8),110)) for i in range(8)]
    poses['intro']=[dict(IDLE,arm_f=(125,155),head=(1,-1)),dict(IDLE,arm_f=(80,140)),IDLE]
    poses['win']=[dict(IDLE,arm_f=(150,160)),dict(IDLE,arm_f=(140,165))]
    rig=dict(luffy_classic_sprite=True,luffy_costume='pts_gear2' if g else 'pts',luffy_pts=True,pts_form=g,canvas_w=480,skin=(244,149,155) if g else (237,180,137),hair=(24,22,30),eye=(20,20,28),torso=(199,42,49),arm_up=(237,180,137),arm_lo=(237,180,137),leg_up=(38,38,46),leg_lo=(237,180,137),aura=(255,222,220) if g else (238,204,171))
    return CharacterData(id='luffy_pts',name='Luffy (PTS)',anime='One Piece',title='Enies Lobby · Gear 2' if g else 'Enies Lobby',accent=(220,50,53),rig=rig,moves=moves,poses=poses,walk_speed=205 if g else 150,back_speed=166 if g else 120,dash_speed=585 if g else 395,dash_frames=12 if g else 15,backdash_speed=475 if g else 330,jump_velocity=500 if g else 475,jump_forward=180 if g else 135)

def pose_at(data,move,f,entry=None,distance=None):
    from combo_flow import blend,ease
    from sprites import full
    _,_,template,reach,hits=TABLE[move.slot]; kind=ORIGINAL[template][1];g=data.rig['pts_form']
    prep,hit,follow,neutral=[full(p) for p in data.poses[move.slot]]
    f=max(0,float(f)); q=(f-move.startup)/max(1,move.active);active=0<=q<1
    if f<move.startup:
        z=f/max(1,move.startup);p=blend(full(entry or neutral),prep,ease(min(1,z*1.75)))
        if z>.6:p=blend(p,hit,ease((z-.6)/.4)*.85)
        strength=max(0,(z-.7)*.9)
    elif active:
        p=blend(hit,follow,ease(q));strength=1-.2*q
    else:
        z=min(1.,(f-move.startup-move.active)/max(1,move.recovery));p=blend(follow,neutral,ease(z));strength=(1-z)*.45
    if active and hits>1 and kind in RUSH:
        j=(f-move.startup)/max(1,move.rehit);beat=int(j);sub=j-beat;front=beat%2==0
        length=max(1.,(min(reach,distance+12) if distance is not None else reach)-12)/25.
        travel=.35+.65*math.sin(math.pi*(.15+.8*sub));back=.12+.18*(1-sub);wave=(beat%5-2)*7
        p.update(stretch_f=1+(length-1)*(travel if front else back),stretch_b=1+(length-1)*(back if front else travel),arm_f=(90+wave,90+wave*.5) if front else (50,120),arm_b=(90-wave,90-wave*.5) if not front else (-45,100),lean=30 if g else 24,lf_beat=beat)
    if kind=='axe' and active:p.update(leg_f=(150-108*ease(q),150-108*ease(q)))
    p.update(pts_fx=kind,pts_power=strength,pts_phase=f*.7,pts_gear=float(g),pts_super=float('ult' in move.slot))
    return p

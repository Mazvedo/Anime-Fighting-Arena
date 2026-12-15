"""Base Luffy arcade kit; no gear transformations. Authored pose keys and effects."""
from copy import copy
import math

# slot: technique, motion, reach in pixels, startup, active, recovery, hits
SPECS={
'lp':('Pistol','pistol',105,5,6,10,1),'lk':('Whip','kick',112,7,6,11,1),
'hv':('Bazooka','double',125,10,7,16,1),'sp':('Red Hawk','fire',195,10,8,17,1),
'sk':('Gatling','rush',138,8,30,16,10),'ult':('Red Roc','roc',210,18,10,24,1),
'f_lp':('Jet Pistol','pistol',150,5,6,11,1),'f_lk':('Stamp','kick',135,7,7,12,1),
'f_hv':('Elephant Gun','big',178,12,8,19,1),'f_sp':('Hawk Rifle','fire',180,11,9,17,1),
'f_sk':('Gigant Axe','axe',118,16,10,19,1),'f_ult':('Roc Gun','roc',230,18,10,22,1),
'cr_lp':('Gatling baixo','lowrush',105,5,15,10,5),'cr_lk':('Sweep','sweep',125,7,7,12,1),
'cr_hv':('Bell','head',78,9,7,15,1),'cr_sp':('Hawk Gatling','firerush',145,9,30,17,10),
'cr_sk':('Rifle','pistol',165,10,8,16,1),'cr_ult':('Gigant Stamp','axe',140,17,12,22,1),
'air_lp':('Pistol aéreo','pistol',100,5,7,10,1),'air_lk':('Axe aéreo','axe',96,8,8,12,1),
'air_hv':('Elephant Gun aéreo','big',160,10,8,16,1),'air_d_hv':('Stamp descendente','axe',100,10,10,15,1),
'air_sp':('Gatling aéreo','rush',140,8,30,15,10),'air_sk':('Hawk Gatling aéreo','firerush',150,10,33,18,11),
'air_ult':('Roc Gun aéreo','roc',200,15,10,20,1),'throw':('Haki da Observação','counter',86,5,7,13,1),
'sk_ult':('Elephant Gatling','bigrush',225,36,183,30,61),'sp_ult':('Gatling: Haki do Rei','rush',205,24,69,23,23),
'air_sk_ult':('Elephant Gatling aéreo','bigrush',185,13,45,22,15),'air_sp_ult':('Red Roc descendente','roc',215,18,12,22,1),
'combo_lp_1':('Pistol curto','pistol',60,4,5,8,1),'combo_lp_2':('Retorno elástico','back',65,5,5,8,1),
'combo_lp_3':('Stamp curto','kick',65,5,5,9,1),'combo_lp_4':('Elevação elástica','upper',70,6,6,13,1),
'combo_lk_1':('Whip','sweep',78,7,6,9,1),'combo_lk_2':('Bazooka curta','double',82,8,6,10,1),
'combo_lk_3':('Chute ascendente','highkick',85,9,7,16,1),
}
KICKS={'kick','sweep','axe','highkick'}
RUSH={'rush','lowrush','firerush','bigrush'}

def keys(slot):
    name,k,reach,st,ac,rc,hits=SPECS[slot]
    air=slot.startswith('air_'); low=slot.startswith('cr_'); chain=slot.startswith('combo_')
    neutral=dict(lean=6,hip=(0,0),arm_f=(32,108),arm_b=(-18,92),leg_f=(18,-8),leg_b=(-20,-10),ground=not air,head=(1,0),stretch_f=1.,stretch_b=1.,stretch_lf=1.,stretch_lb=1.,fist_f=3.8,fist_b=3.8)
    if low:neutral.update(lean=18,leg_f=(65,-50),leg_b=(45,-75))
    if air:neutral.update(leg_f=(35,-45),leg_b=(-22,-50))
    prep=neutral|dict(lean=-12,arm_f=(-55,120),arm_b=(-30,90),hip=(-3,0))
    hit=neutral|dict(lean=19,hip=(3,0),arm_f=(90,90),arm_b=(-25,112))
    ext=max(1.0,(reach-18)/25.0); foot=max(1.,(reach-10)/36.)
    hit.update(stretch_f=ext)
    if k in KICKS:
        prep=neutral|dict(lean=-16,leg_f=(45,-58),arm_f=(48,120),arm_b=(-36,80))
        hit=neutral|dict(lean=-12,arm_f=(42,125),arm_b=(-38,75),leg_f=(88,88),stretch_lf=foot,hip=(1,0))
        if k=='sweep':hit.update(lean=25,leg_f=(96,96),leg_b=(48,-70),hip=(3,2))
        if k=='highkick':hit.update(leg_f=(132,132),lean=-24)
        if k=='axe':prep.update(leg_f=(165,165),stretch_lf=foot,lean=-8);hit.update(leg_f=(65,65) if not air else (38,38),lean=21,ground=False if air else True)
    elif k=='double':prep.update(arm_f=(-78,-65),arm_b=(-65,-75));hit.update(arm_b=(86,94),stretch_b=ext*.94,fist_f=5.4,fist_b=5.4)
    elif k=='back':prep.update(arm_b=(-70,-60),arm_f=(36,120));hit.update(arm_f=(40,130),arm_b=(90,90),stretch_b=ext,stretch_f=1.)
    elif k=='upper':prep.update(lean=25,leg_f=(65,-40),arm_f=(12,15));hit.update(arm_f=(146,148),stretch_f=1.75,lean=9)
    elif k=='head':prep.update(lean=-25,head=(-5,0));hit.update(lean=54,head=(16,2),arm_f=(-30,110),stretch_f=1.)
    elif k=='counter':prep.update(lean=-25,head=(-4,0));hit.update(lean=14,stretch_f=ext)
    elif k in ('big','roc','bigrush'):prep.update(fist_f=6.0);hit.update(fist_f=15. if k=='big' else 21. if k=='roc' else 10.)
    elif k in ('fire','firerush'):hit.update(fist_f=5.7)
    if air and k not in KICKS:hit.update(arm_f=(112,112))
    if k=='lowrush':hit.update(lean=30,arm_f=(75,75),leg_f=(65,-50),leg_b=(45,-75))
    flags={'lf_fx':k,'lf_power':0.,'lf_phase':0.}
    # Only the limb used by the technique is coated; no character form switches.
    if k in KICKS:flags['luffy_buso_leg']=slot not in ('lk','combo_lk_1','combo_lp_3','air_lk')
    elif k not in ('head','back'):flags['luffy_buso_arm']=slot not in ('lp','combo_lp_1','air_lp')
    if k=='double':flags['luffy_buso_both_arms']=True
    if k=='back':flags['lf_haki_back']=True
    for p,power,phase in [(prep,0.,0.),(hit,1.,1.)]:p.update(flags,lf_power=power,lf_phase=phase)
    follow=hit|dict(lean=hit['lean']*.8,lf_power=.8,lf_phase=2.)
    recover=neutral|flags|dict(lf_power=0.,lf_phase=3.)
    return [prep,hit,follow,recover]

def revise(data):
    data.rig.update(luffy_attire=False,luffy_base_rework=True,canvas_w=820)
    for slot,(name,k,reach,st,ac,rc,hits) in SPECS.items():
        chain=slot.startswith('combo_'); m=data.moves.get(slot)
        if m is None:m=copy(data.moves['lk' if 'combo_lk' in slot else 'lp']);data.moves[slot]=m
        m.slot=slot;m.name='Gomu Gomu no '+name;m.startup=st;m.active=ac;m.recovery=rc
        m.projectile=None;m.projectile_frame=0;m.rehit=ac//hits if hits>1 else 0
        m.move_vx=100 if chain else 160 if slot.startswith('f_') else 0;m.move_window=(0,st) if m.move_vx else None
        m.hitbox=(8,88 if k=='upper' else 42 if k=='sweep' else 78,reach,48 if k in RUSH or k=='roc' else 34)
        if slot.startswith('air_'):m.hitbox=(5,62,reach,80 if k in ('axe','roc') else 55)
        if slot.startswith('cr_'):m.hitbox=(6,52,reach,35 if k not in RUSH else 46)
        m.damage=(40 if chain else 34 if hits>1 else 120 if 'ult' not in slot else 330)
        if k=='roc':m.damage=390
        if slot in ('sk_ult','sp_ult'):
            m.damage=28 if slot=='sk_ult' else 35
            m.knockback=0;m.block_knockback=0;m.flash=False
            m.hitstop=0;m.hitstun=25;m.shake=.12
            m.luffy_haoshoku=False
        m.hitstop=0 if slot in ('sk_ult','sp_ult') else 3 if hits>1 else 5 if chain else 10
        m.hitstun=25 if hits>1 or chain else 30;m.blockstun=12
        m.knockback=0 if slot in ('sk_ult','sp_ult') else 10 if hits>1 or chain else 165;m.knockdown=False;m.launch=None
        if k in ('upper','highkick','axe','roc','big') or slot in ('sk_ult','sp_ult','air_sk_ult'):
            m.launch=(150,210);m.knockdown=True
        m.luffy_buso_arm=k not in KICKS and k not in ('head','back') and slot not in ('lp','combo_lp_1','air_lp');m.luffy_buso_leg=k in KICKS
        m.luffy_fire_fist=k in ('fire','firerush','roc');m.luffy_haoshoku=k=='roc' or slot in ('sk_ult','sp_ult');m.luffy_kenbunshoku=k=='counter'
        m.spark='ultimate' if 'ult' in slot else 'medium' if hits>1 or chain else 'heavy';m.flash='ult' in slot and slot not in ('sk_ult','sp_ult');m.shake=.2 if chain else .55 if 'ult' not in slot else 1.0
        m.cancels=('lp','lk','hv','sp','sk','ult') if chain else m.cancels
        data.poses[slot]=keys(slot)
        if slot in ('sp_ult','sk_ult'):
            m.block_knockback=0;m.shake=.12;m.hitstop=0;m.cost=75
            m.hover_air=False;m.knockback=145
    return data

def pose_at(data,move,f,entry=None,distance=None):
    from combo_flow import blend, ease
    from player import phase_u
    slot=move.slot;k=SPECS[slot][1];neutral=keys(slot)[3];prep,hit,follow,_=data.poses[slot]
    f=max(0.,float(f)); active=move.startup<=f<move.startup+move.active
    q=(f-move.startup)/max(1,move.active)
    # Continuous windup, strike, follow-through and recoil. No gear switches.
    if f<move.startup:
        z=f/max(1,move.startup);p=blend(entry if entry is not None else neutral,prep,ease(min(1,z*1.8)))
        if z>.58 and slot not in ('sk_ult','sp_ult'):p=blend(p,hit,ease((z-.58)/.42)*.8)
        p['lf_power']=max(0.,(z-.7)*1.1)
    elif active:
        p=blend(hit,follow,ease(q));p['lf_power']=1.-.2*q
    else:
        z=min(1.,(f-move.startup-move.active)/max(1,move.recovery));p=blend(follow,neutral,ease(z));p['lf_power']=(1-z)*.55
    p['lf_phase']=f*.65;p['lf_fx']=k;p['lf_slot']=slot
    super_rush=slot in ('sp_ult','sk_ult')
    big=slot=='sk_ult'
    if super_rush:
        p['lf_super']=2 if big else 1
        if f<move.startup:
            z=f/max(1,move.startup);g=ease(z)
            p.update(lean=-8,arm_f=(-83,-72),arm_b=(-100,-85),stretch_f=1.+.75*g if big else 1.,stretch_b=1.+.35*g if big else 1.,fist_f=4.+29*g if big else 4.,fist_b=4.+23*g if big else 4.,lf_power=0.,lf_charge=z,luffy_buso_arm=True,luffy_buso_both_arms=big,leg_f=(28,-12),leg_b=(-38,-12))
            if big and z>.45:p.update(arm_b=(66,78),stretch_b=1.65)
    if k in RUSH and active:
        j=(f-move.startup)/max(1,move.rehit); beat=int(j);sub=j-beat
        # Alternating distinct hands; the next punch is already travelling while the other retracts.
        travel=.58+.42*math.sin(math.pi*(.28+.72*sub));back=.15+.3*(1-sub)
        length=max(1.,(SPECS[slot][2]-18)/25.)
        if distance is not None:
            length=max(1.1,min(length,(max(35.,distance)-(20 if big else 8))/25.))
        front=(beat%2==0); wave=(beat%5-2)*7
        p.update(stretch_f=1.+(length-1.)*(travel if front else back),stretch_b=1.+(length-1.)*(back if front else travel),arm_f=(90+wave,90+wave*.55) if front else (52,125),arm_b=(90-wave,90-wave*.55) if not front else (-62,100),luffy_buso_arm=big or slot not in ('sk','cr_lp','air_sp'),luffy_buso_both_arms=big or slot not in ('sk','cr_lp','air_sp'),lf_power=1.,lean=43 if super_rush else 27,leg_f=(55,-24),leg_b=(-58,-15),hip=(4,0),lf_beat=beat,lf_sub=sub)
        if big:
            last=f>=move.startup+move.active-move.rehit
            p.update(fist_f=34 if front else 20,fist_b=20 if front else 34)
            if last:p.update(stretch_f=length,stretch_b=1.,arm_f=(90,90),fist_f=44,fist_b=4.,lf_final=True)
        elif super_rush:p.update(fist_f=5.,fist_b=5.)
    if active and k in ('pistol','fire','big','roc','double','back') and distance is not None:
        cap=max(1.,(distance-(25 if k in ('big','roc') else 5))/25.)
        for side in ('f','b'):
            p['stretch_'+side]=min(p.get('stretch_'+side,1.),cap)
    if k=='axe' and active:
        p.update(leg_f=(150-108*ease(q),150-108*ease(q)),stretch_lf=hit.get('stretch_lf',1.),lean=-10+34*q)
    return p

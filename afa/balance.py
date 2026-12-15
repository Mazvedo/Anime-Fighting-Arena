"""Balanceamento arcade: normaliza por ação, não por hit individual.
Estimativas são baseadas nos frames ativos e na vida do projétil.
Não altera hitboxes, rehit, poses, custos de Ki ou VFX.
"""
import copy, math, statistics
from settings import COMBO_SCALE

BUDGETS = {'lp': 82, 'lk': 112, 'hv': 185, 'sp': 310, 'sk': 310,
           'ult': 620, 'super': 870, 'throw': 170, 'other': 185}

def category(slot):
    parts=slot.split('_')
    if 'ult' in parts:
        return 'super' if any(x in parts for x in ('sp','sk','hv','il')) else 'ult'
    for key in ('throw','lp','lk','hv','sp','sk'):
        if key in parts:return key
    return 'other'

def hit_count(obj, frames):
    gap=getattr(obj,'rehit',0) or 0
    return max(1, math.ceil(max(1,frames)/gap)) if gap>0 else 1

def hit_weight(obj,n):
    # Lower bound on assumed scaling prevents long combos with intermittent
    # hitstun from having excessive damage if the scaling resets.
    floor=getattr(obj,'scaling_floor',.3)
    return max(.60*n, sum(max(floor,COMBO_SCALE[min(i,len(COMBO_SCALE)-1)]) for i in range(n)))

def components(m):
    out=[]
    if getattr(m,'damage',0)>0:
        n=hit_count(m,m.active);out.append((m,'damage',n,hit_weight(m,n)))
    p=getattr(m,'projectile',None)
    if p is not None and p.damage>0:
        n=hit_count(p,p.lifetime)
        if p.name.startswith(('ichigo_video:','ichigo_tybw_video:')):
            from characters.ichigo_tybw import count as tybw_count
            from characters.ichigo_rework import count
            n=(tybw_count if p.name.startswith('ichigo_tybw_video:') else count)(p.name)
        if p.name.startswith('yamamoto_video:'):
            from characters.yamamoto import count
            n=count(p.name)
        if p.name.startswith('zaraki_video:'):
            from characters.zaraki import count
            n=count(p.name)
        if p.name.startswith('renji_video:'):
            from characters.renji import count
            n=count(p.name)
        if p.name.startswith('yhwach_video:'):
            from characters.yhwach import count
            n=count(p.name)
        if p.name.startswith('orihime_video:'):
            from characters.orihime import count
            n=count(p.name)
        if p.name.startswith('urahara_video:'):
            from characters.urahara import count
            n=count(p.name)
        if p.name.startswith('yoruichi_video:'):
            from characters.yoruichi import count
            n=count(p.name)
        if p.name.startswith('grimmjow_video:'):
            from characters.grimmjow import count
            n=count(p.name)
        if p.name.startswith('byakuya_video:'):
            from characters.byakuya import count
            n=count(p.name)
        if p.name.startswith('ninja_video:'):
            from characters.ninja_rework import count
            n=count(p.name)
        if p.name.startswith('shisui:'):
            from characters.shisui import TECH
            n=TECH[p.name.split(':',2)[2]][1]
        if p.name.startswith('orochimaru:'):
            from characters.orochimaru import TECH
            n=TECH[p.name.split(':',2)[2]][1]
        if p.name.startswith('kisame:'):
            from characters.kisame import TECH
            n=TECH[p.name.split(':',2)[2]][1]
        if p.name.startswith('kakuzu:'):
            from characters.kakuzu import TECH
            n=TECH[p.name.split(':',2)[2]][1]
        if p.name.startswith('hidan:'):
            from characters.hidan import TECH
            n=TECH[p.name.split(':',2)[2]][1]
        if p.name.startswith('itachi_video:'):
            from characters.itachi import TECH
            n=TECH[p.name.split(':',2)[2]][1]
        if p.name.startswith('shikamaru:'):
            from characters.shikamaru import TECH
            n=TECH[p.name.split(':',2)[2]][1]
        if p.name.startswith('tsunade:'):
            # Travel time is not extra damage: collision caps these techniques.
            from characters.tsunade import TECH
            n=TECH[p.name.split(':',2)[2]][1]
        out.append((p,'damage',n,hit_weight(p,n)))
    if p is not None and getattr(p,'chibaku_tensei',False) and p.chibaku_explode_damage>0:
        out.append((p,'chibaku_explode_damage',1,1))
    return out

def estimated_total(m):
    return round(sum(getattr(obj,attr)*weight for obj,attr,n,weight in components(m)))

def balance_moves(moves, index):
    raw={slot:estimated_total(m) for slot,m in moves.items()}
    medians={}
    for cat in BUDGETS:
        values=[v for slot,v in raw.items() if category(slot)==cat and v>0 and v<9000]
        medians[cat]=statistics.median(values) if values else BUDGETS[cat]
    result={}
    for slot,orig in moves.items():
        m=copy.copy(orig)
        # Rebuilt moves and aliases may not have passed through CharacterData.__post_init__.
        m.slot=slot
        if orig.projectile is not None:m.projectile=copy.copy(orig.projectile)
        cat=category(slot);v=raw[slot]
        if v>0:
            relative=max(.80,min(1.20,math.sqrt(v/max(1,medians[cat]))))
            target=BUDGETS[cat]*index*relative
            # Keep the original distribution between melee, projectile and finisher.
            factor=target/v
            for obj,attr,n,weight in components(m):
                setattr(obj,attr,max(1,round(getattr(obj,attr)*factor)))
        result[slot]=m
    return result

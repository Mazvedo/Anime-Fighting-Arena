"""Neutral chain presentation: continuous pose transitions on the game rig.
No changes to directional attacks, supers, or costume art.
"""
from copy import copy
import math

LENGTHS={'lp':4,'lk':3}
# Explicit arcade choreography for recent fighters. Uses the existing character
# renderers, retaining costume, sword and energy-specific channels.
FEATURED={
 'gol_d_roger': ('sword','Rei dos Piratas','slash crosskick riseslash downslash','thrust spin riseslash'),
 'shanks': ('sword','Gryphon','thrust slash kick riseslash','downslash slash riseslash'),
 'matsumoto': ('sword','Haineko','slash backkick thrust riseslash','spin downslash riseslash'),
 'power': ('power','Power','jab kick hook upper','sweep slam upper'),
 'kizaru': ('kicker','Luz','kick backkick flashkick highkick','spin crosskick highkick'),
 'nikola_tesla': ('energy','Super Automaton','palm cross step upper','knee smashpalm upper'),
 'jogo': ('energy','Brasa amaldiçoada','palm flamejab knee upper','flamekick slam upper'),
 'dabi': ('energy','Chama azul','flamejab palm elbow upper','sweep flamekick slam'),
 'mirio': ('quick','Permeação','dodgejab cross step upper','dodgekick knee slam'),
 'kirishima': ('power','Red Riot','elbow jab cross slam','knee hook upper'),
 'chad': ('power','Braço do Gigante','cross elbow kick palm','sweep cross upper'),
 'tokoyami': ('quick','Dark Shadow','claw cross shadowkick shadowpalm','shadowkick sweep upper'),
 'shigaraki': ('energy','Decaimento','claw step kick palm','sweep palm upper'),
 'uraraka': ('quick','Gravidade Zero','palm dodgejab spin upper','sweep knee gravity'),
 'bakugo': ('energy','Explosão','palm cross flamejab upper','stepkick knee slam'),
 'all_might': ('power','Símbolo da Paz','cross hook upper slam','knee highkick palm'),
 'endeavor': ('energy','Hellflame','flamejab cross flamekick upper','knee flamekick slam'),
 'kaigaku': ('sword','Trovão sombrio','thrust downslash slash riseslash','lightningkick slash riseslash'),

}
# Every new motion is assembled from stylized rig poses, not from real combat footage.
# The remaining original character-specific chains keep their authored keyframes.

def ease(x):
    x=max(0.,min(1.,x)); return x*x*(3-2*x)

def blend(a,b,t):
    """Interpolate numeric rig channels without dropping a channel on entry."""
    out={}
    for k in a.keys()|b.keys():
        x=a.get(k,b.get(k)); y=b.get(k,x)
        if isinstance(x,bool) or isinstance(y,bool): out[k]=y if t>=.5 else x
        elif isinstance(x,(int,float)) and isinstance(y,(int,float)): out[k]=x+(y-x)*t
        elif isinstance(x,tuple) and isinstance(y,tuple) and len(x)==len(y) and all(isinstance(v,(int,float)) for v in x+y):out[k]=tuple(v+(w-v)*t for v,w in zip(x,y))
        else:out[k]=y if t>=.5 else x
    return out

def sample(keys,u):
    if len(keys)==1:return dict(keys[0])
    u=max(0.,min(1.,u)); q=u*(len(keys)-1); i=min(len(keys)-2,int(q))
    return blend(keys[i],keys[i+1],ease(q-i))

def featured(data):
    from normal_combos import _poses,signature_poses,POSES
    from combo_profiles import ALIASES,LABELS
    if data.id not in FEATURED:return
    style,theme,j,k=FEATURED[data.id]
    for btn,seq in (('lp',j.split()),('lk',k.split())):
        for i,act in enumerate(seq,1):
            slot=f'combo_{btn}_{i}'; m=data.moves[slot]
            kind=ALIASES.get(act,act)
            ps,_,_= _poses(data,kind,style,btn=='lk')
            ps=signature_poses(data,ps,act,kind,style,i,btn=='lk')
            idle=dict(data.poses.get('idle',[{}])[0])
            # Retain each native rig's animation channels, then overlay the new
            # articulated motion. Native special slots are never touched.
            original=data.poses.get(slot,[idle])
            ps=[dict(idle,**sample(original,n/3))|p for n,p in enumerate(ps)]
            for n,p in enumerate(ps):
                q=n/3
                prefix={'gol_d_roger':'roger','nikola_tesla':'tesla'}.get(data.id,data.id)
                p[prefix+'_phase']=q*math.tau
                blade={'gol_d_roger':'roger_blade','shanks':'shanks_blade','matsumoto':'matsumoto_blade'}.get(data.id)
                if blade:
                    angles={'slash':(-125,12,35,-65),'thrust':(-35,0,8,-45),'riseslash':(62,-105,-135,-70),'downslash':(-150,48,64,-40)}
                    p[blade]=angles.get(kind,(-100,-75,-65,-95))[n]
                    if data.id=='shanks':p['arm_b']=idle.get('arm_b',(-20,50))
                    if data.id=='matsumoto':p['sword_len']=46.
                if data.id=='power':
                    p['power_weapon']=float(btn=='lk' and i==2 and n in (1,2)); p['power_blade']=(-130,28,54,-45)[n]
                if data.id=='matsumoto':p['matsumoto_ash']=float(btn=='lk' and i==3 and n in (1,2))
                if data.id=='kizaru':
                    p['kizaru_pockets']=.65 if n in (0,3) else .15
                if data.id=='nikola_tesla':p['tesla_power']=(.15,1.,.8,.2)[n]
            # Explicit startup/contact/follow-through/recovery rather than a held sprite.
            data.poses[slot]=ps
            m.name=f'{theme} {i}: {LABELS.get(act,POSES[kind][0])}'
            if data.id=='power' and btn=='lk' and i==2:m.name='Power 2: Martelo carmesim'
            if data.id=='matsumoto' and btn=='lk' and i==3:m.name='Haineko 3: Cinzas ascendentes'
            m.startup=5+(btn=='lk')*3+(i==LENGTHS[btn]);m.active=5;m.recovery=10 if i<LENGTHS[btn] else 15
            m.hitbox=(-4,76,72 if style=='sword' else 66,56)
            m.projectile=None;m.projectile_frame=0;m.rehit=0;m.move_vx=0;m.move_window=None
            m.damage=max(12,m.damage)

def finish(data):
    """Normalize only J/K chain slots, after character/form construction."""
    # Repeated calls (form changes) are safe. Never mutate shared move objects.
    if any(f'combo_{b}_{i}' not in data.moves or f'combo_{b}_{i}' not in data.poses for b,n in LENGTHS.items() for i in range(1,n+1)):
        return data
    if all(getattr(data.moves[f'combo_{b}_{i}'],'flow_v2',False) for b,n in LENGTHS.items() for i in range(1,n+1)):return data
    data.moves=dict(data.moves);data.poses=dict(data.poses)
    for b,n in LENGTHS.items():
        for i in range(1,n+1):
            s=f'combo_{b}_{i}';data.moves[s]=copy(data.moves[s]);data.moves[s].slot=s
    # Several legacy characters have an authored COMBOS table but previously
    # used the generic pose fallback. Sample their own animation instead.
    if data.id in ('diavolo','kira','joseph','jonathan','zenitsu','kaigaku','tanjiro','inosuke'):
        from importlib import import_module
        mod=import_module('characters.'+('zenitsu' if data.id=='kaigaku' else data.id))
        table=getattr(mod,'COMBOS',getattr(mod,'COMBO_SPECS',{}))
        for b,n in LENGTHS.items():
            for i in range(1,n+1):
                slot=f'combo_{b}_{i}'
                if slot in table and callable(getattr(mod,'animation',None)):
                    m=data.moves[slot]
                    data.poses[slot]=[mod.animation(slot,u,m) for u in (0,1/6,1/3,.5,2/3,5/6,1)]
                    m.name=table[slot][0]
    featured(data)
    for b,n in LENGTHS.items():
        for i in range(1,n+1):
            s=f'combo_{b}_{i}';m=data.moves[s];last=i==n
            m.flow_v2=True
            m.cost=0;m.max_repeat=1
            m.cancels=('hv','sp','sk','ult') if last else ((b,'lk','hv','sp','sk','ult') if b=='lp' else (b,'hv','sp','sk','ult'))
            m.cancels=tuple(dict.fromkeys(m.cancels))
            # Arcade chain stages retain their original timing/hit count. Only
            # the final stage launches; middle stages keep the target in the scene.
            if m.projectile is None:
                if not last:
                    m.launch=None;m.knockdown=False;m.knockback=min(m.knockback,24);m.hitstun=max(m.hitstun,28)
                elif b=='lk':
                    # Different end reactions for upward arcs, downward
                    # impacts and lateral finishing animations.
                    name=m.name.casefold()
                    if any(x in name for x in ('descendente','rasteira','varredura','queda','sweep','drop','slam')):
                        m.launch=(115,95)
                    elif any(x in name for x in ('ascendente','upper','elevação','rising','lançamento')):
                        m.launch=(85,275)
                    else:m.launch=(155,185)
                    m.knockdown=True;m.knockback=105;m.hitstop=max(m.hitstop,6)
                elif any(x in m.name.casefold() for x in ('ascendente','upper','elevação','rising','lançamento')):
                    m.launch=(90,180);m.knockdown=False;m.knockback=80
            m.recovery=max(m.recovery,9 if not last else 13)
    return data

def pose_at(data,move,f,entry=None):
    from player import phase_u
    import sprites
    keys=[sprites.full(p) for p in data.poses[move.slot]]
    u=phase_u(move,max(0,f))
    p=sample(keys,u)
    # A new chain stage inherits the actual last pose of the previous stage.
    # Smoothly blend only through the anticipation, never over the contact key.
    if entry is not None and f<move.startup:
        p=blend(entry,p,ease(max(0,f)/max(1,move.startup)))
    elif entry is None and f<min(3,move.startup):
        idle=sprites.full(data.poses.get('idle',[{}])[0]);p=blend(idle,p,ease(max(0,f)/max(1,min(3,move.startup))))
    if f>=move.startup+move.active:
        idle=sprites.full(data.poses.get('idle',[{}])[0])
        q=(f-move.startup-move.active)/max(1,move.recovery-1)
        p=blend(p,idle,ease(q))
    p['stand_u']=u
    if p.get('ora_barrage'):p['ora_phase']=u*3.;p['sp_ext']=12+14*abs(math.sin(u*math.tau))
    if p.get('sc_multi_thrust'):p['sc_phase']=u*3.;p['sc_ext']=14+14*abs(math.sin(u*math.tau))
    return p

def frame(fighter):
    import pygame,sprites
    from player import phase_u
    from combo_visuals import decorate
    m=fighter.move; f=max(0,fighter.move_f)
    entry=getattr(fighter,'_combo_entry_pose',None)
    key=(id(fighter.data),id(m),id(entry),f,fighter.facing)
    cached=getattr(fighter,'_combo_frame_cache',None)
    if cached and cached[0]==key:return cached[1]
    p=pose_at(fighter.data,m,f,entry)
    rig=fighter.data.rig;cw=sprites.clip_canvas_width(rig)
    fr=sprites.render_pose(rig,p,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
    fr=decorate(fr,fighter.data,p,phase_u(m,f))
    fr=pygame.transform.flip(fr,True,False) if fighter.facing<0 else fr
    fighter._combo_frame_cache=(key,fr)
    return fr

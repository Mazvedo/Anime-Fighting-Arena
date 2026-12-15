"""Round-local Gear 2 transformation; activated with U + L."""
import math
from settings import KI_PER_BAR
COST=3*KI_PER_BAR
DURATION=56

def begin(f):
    f.energy-=COST;f.pts_transform_t=0;f.state='pts_transform';f.state_t=0;f.vx=f.vy=f.push=0.;f.move=None;f.move_f=-1;f.move_t=0;f.crouching=False;f.ki_charging=False;f.buffer.clear();f.dash_req=None

def advance(f):
    f.pts_transform_t+=1;f.state_t+=1
    if f.pts_transform_t>=DURATION:
        from characters import load_character
        f.data=load_character(f.data.id,1);f.state='ground';f.state_t=0;f.buffer.clear();f.dash_req=None;f.vx=f.vy=f.push=0.

def fighter_frame(f):
    import sprites,pygame
    from characters.luffy_pts import IDLE,pose_at
    rig=f.data.rig;cw=sprites.clip_canvas_width(rig)
    if f.state=='pts_transform':
        u=min(1.,f.pts_transform_t/DURATION);q=math.sin(math.pi*min(1.,u*1.45))
        p=dict(IDLE,lean=25*q,hip=(0,10*q),leg_f=(65*q+20,-50*q-8),leg_b=(40*q-20,-65*q-8),arm_f=(15,18+35*(1-q)),arm_b=(-35,70),head=(2,3*q),pts_gear=float(u>=.48),pts_phase=f.pts_transform_t*.32,pts_transform=u)
        if u>=.48:rig=dict(rig,luffy_costume=rig['luffy_costume'].removesuffix('_gear2')+'_gear2',pts_form=1)
    else:
        name,t,u=f.anim_info()
        if f.state=='attack' and f.move:
            target=getattr(f,'pts_target',None);p=pose_at(f.data,f.move,f.move_f,getattr(f,'_combo_entry_pose',None),abs(target.x-f.x) if target is not None else None)
        elif getattr(f,'ki_charging',False):p=dict(IDLE,lean=13,arm_f=(25,18),arm_b=(-30,28),leg_f=(40,-20),leg_b=(-35,-20))
        elif name=='idle':p=sprites.character_idle_poses(f.data,12)[(t//5)%12]
        elif name in ('walk_f','walk_b'):p=sprites.sample(sprites._walk_poses(),max(0,min(1,u)))
        elif name=='getup':p=sprites.sample(sprites.GETUP,u)
        elif name in ('intro','win'):p=sprites.sample(f.data.poses[name],u if name=='intro' else min(1,t/40))
        else:p=sprites.full(sprites.STATIC.get(name,{}))
        p=dict(p,pts_gear=float(rig['pts_form']),pts_phase=(t*.2 if f.state!='attack' else p.get('pts_phase',t*.2)),pts_dash=float(name in ('dash','backdash')))
    fr=sprites.render_pose(rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
    return pygame.transform.flip(fr,True,False) if f.facing<0 else fr

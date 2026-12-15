"""Three permanent releases of a single Hitsugaya; simulation and actual renderer.
The two Bankai sequences follow the reference at 69–73 and 142–145 s.
The first release is an adaptation of the blue charge seen around 14–17 s.
"""
import math
from settings import KI_PER_BAR, GROUND_Y
COST=3*KI_PER_BAR
DURATIONS={1:132,2:216,3:168}
VISUAL=(0,0,1,2)

def stage(f):return f.data.rig.get('hitsugaya_stage',0)
def begin(f):
    assert f.data.id=='hitsugaya' and stage(f)<3 and f.energy>=COST
    f.energy-=COST
    f.hitsugaya_transform_to=stage(f)+1
    f.hitsugaya_transform_t=0
    f.state='hitsugaya_transform';f.state_t=0
    f.vx=f.vy=f.push=0.;f.move=None;f.move_f=-1;f.move_t=0
    f.crouching=False;f.ki_charging=False;f.buffer.clear();f.dash_req=None

def advance(f):
    target=f.hitsugaya_transform_to
    f.hitsugaya_transform_t+=1;f.state_t+=1
    if f.hitsugaya_transform_t>=DURATIONS[target]:
        from characters import load_character
        f.data=load_character('hitsugaya',form=target)
        f.state='ground';f.state_t=0;f.hitsugaya_transform_to=0
        f.hitsugaya_transform_t=0;f.buffer.clear();f.dash_req=None
        f.vx=f.vy=f.push=0.

def smooth(x):x=max(0.,min(1.,x));return x*x*(3-2*x)
def pulse(u,a,b,fade=.08):return smooth((u-a)/fade)*(1-smooth((u-b)/fade))
def progress(f):return f.hitsugaya_transform_to,max(0,min(1,f.hitsugaya_transform_t/DURATIONS[f.hitsugaya_transform_to]))

def pose(target,u):
    from characters.hitsugaya import BASE
    from sprites import full,lerp_pose
    start=dict(BASE);lift=dict(BASE,lean=-6,head=(0,-1),arm_f=(150,170),arm_b=(27,100),sword_angle=-90.,coat_wind=9.)
    low=dict(BASE,lean=21,hip=(0,9),arm_f=(34,76),arm_b=(25,110),sword_angle=150.,coat_wind=12.)
    reveal=dict(BASE,lean=-3,arm_f=(75,105),arm_b=(-56,95),sword_angle=36.,coat_wind=17.)
    cut={1:.54,2:.44,3:.56}[target]
    if target==1:
        p=lerp_pose(full(start),full(low),smooth(u/.22)) if u<.45 else lerp_pose(full(low),full(reveal),smooth((u-.45)/.26))
        if u>.77:p=lerp_pose(p,full(start),smooth((u-.77)/.23))
    elif target==2:
        if u<.44:p=lerp_pose(full(start),full(lift),smooth(u/.15))
        elif u<.82:p=lerp_pose(full(lift),full(reveal),smooth((u-.44)/.12))
        else:p=lerp_pose(full(reveal),full(start),smooth((u-.82)/.18))
    else:
        if u<.36:p=lerp_pose(full(reveal),full(lift),smooth(u/.20))
        elif u<.67:p=lerp_pose(full(lift),full(low),smooth((u-.36)/.31))
        else:p=lerp_pose(full(low),full(start),smooth((u-.67)/.22))
    p.update(hitsugaya_form=VISUAL[target if u>=cut else target-1],shikai_active=target>1 or u>=cut,
             wing_spread=(smooth((u-.44)/.08)*(1-smooth((u-.82)/.18)) if target==2 else (1-smooth(u/.35) if target==3 else 0)),ice_power=math.sin(math.pi*u),coat_wind=12*math.sin(math.pi*u))
    return p

def fighter_frame(f):
    import pygame,sprites
    from characters.hitsugaya import pose_at
    rig=f.data.rig;cw=sprites.clip_canvas_width(rig)
    if f.state=='hitsugaya_transform':
        target,u=progress(f);p=pose(target,u)
    else:
        name,t,u=f.anim_info()
        if f.state=='attack' and f.move:p=pose_at(f.move.slot,u,f.move,rig['hitsugaya_form'])
        elif name=='idle':p=sprites.character_idle_poses(f.data)[(t//5)%12]
        elif name in ('walk_f','walk_b'):p=sprites.sample(sprites._walk_poses(),max(0,min(1,u)))
        elif name=='getup':p=sprites.sample(sprites.GETUP,u)
        elif name=='win':p=sprites.character_win_poses(f.data)[(t//8)%8]
        elif name=='intro':p=sprites.sample(f.data.poses['intro'],u)
        else:p=sprites.full(sprites.STATIC.get(name,{}))
        p['hitsugaya_form']=rig['hitsugaya_form']
    im=sprites.render_pose(rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
    return pygame.transform.flip(im,True,False) if f.facing<0 else im

def backdrop(s,f,cam):
    import pygame
    target,u=progress(f);w,h=s.get_size();a=round(190*pulse(u,0,.88,.1))
    l=pygame.Surface((w,h),pygame.SRCALPHA);l.fill((1,5,17,a));s.blit(l,(0,0))

def foreground(s,f,cam):
    import pygame
    from renders.hitsugaya_render import snow,shard,star,ellipse,line,poly,CYAN,WHITE,BLUE,DEEP
    target,u=progress(f);x=f.x-cam;y=GROUND_Y-f.alt;w,h=s.get_size();t=f.hitsugaya_transform_t
    l=pygame.Surface((w,h),pygame.SRCALPHA)
    q=pulse(u,0,.80,.12)
    # Rotating cyan rings around the blade and body, then the luminous ground shock.
    if u<.35:
        for k in range(3):
            pts=[];r=(24+12*k)*smooth(u/.12)
            for j in range(41):
                a=j*math.tau/40+t*.08;xx=math.cos(a)*r;yy=math.sin(a)*r*.36;rot=k*1.05+t*.018
                pts.append((x+xx*math.cos(rot)-yy*math.sin(rot),y-47+xx*math.sin(rot)+yy*math.cos(rot)))
            if r>0:pygame.draw.lines(l,CYAN,False,[(round(a),round(b)) for a,b in pts],2)
    if target==1:
        e=pulse(u,.14,.58,.14)
        if e:
            for j in range(11):
                xx=x+(j-5)*7;hh=(45+40*abs(math.sin(j*2+t*.11)))*e
                poly(l,(36,173,245,155),[(xx-5,y),(xx-8,y-hh*.35),(xx+3,y-hh),(xx+7,y-hh*.28),(xx+7,y)])
            snow(l,x,y,96,125,t,30)
            ellipse(l,CYAN,x,y-1,48*e,10,3)
    else:
        # Vertical white/cyan beam exactly at the reveal beat; Bankai opens its wings,
        # mature form shatters them and a wide blue vortex takes their place.
        beam=pulse(u,.26 if target==2 else .26,.44 if target==2 else .39,.035)
        if beam:
            for c,scale in (((24,129,233,140),1.5),((68,203,255,215),1),((168,246,255,240),.66),(WHITE,.40)):
                r=beam*58*scale;poly(l,c,[(x-r,y),(x-r*.8,0),(x+r*.8,0),(x+r,y)])
            for j in range(9):
                a=(j-4)*.30;line(l,CYAN,(x,y-4),(x+math.sin(a)*155*beam,y-math.cos(a)*115*beam),3)
            ellipse(l,WHITE,x,y-2,64*beam,12*beam,3)
        ring=pulse(u,.46,.74,.07)
        if ring:
            for j in range(4):
                rad=(35+j*17+80*max(0,u-.46))*ring
                ellipse(l,(42,181,255,210),x,y-4-j*3,rad,8+j*5,3)
            if target==3:
                for j in range(18):
                    a=j*2.4+t*.09;rr=(18+min(1,(u-.45)*3)*98)*(.6+j%4*.16)
                    xx=x+math.cos(a)*rr;yy=y-35+math.sin(a)*rr*.37
                    shard(l,xx,yy,7+j%4*2,11+j%5*4,math.sin(a)*10)
                # Blue rotating vortex at the adult reveal.
                for j in range(3):
                    pts=[(x+math.cos(k*.17+t*.16+j*2)*((k+8)*2.8),y-35+math.sin(k*.17+t*.16+j*2)*((k+8)*1.05)) for k in range(30)]
                    pygame.draw.lines(l,CYAN,False,[(round(a),round(b)) for a,b in pts],3)
        if target==2 and .48<u<.91:
            # Purple ice petals over the head, as visible in the reference.
            for j in range(3):
                xx=x+(j-1)*17;yy=y-125+abs(j-1)*7
                pts=[(xx+math.cos(k*math.pi/4)*(7 if k%2==0 else 2),yy+math.sin(k*math.pi/4)*(7 if k%2==0 else 2)) for k in range(8)]
                poly(l,(176,91,245),pts);poly(l,(247,211,255),[(xx,yy-4),(xx+3,yy),(xx,yy+4),(xx-3,yy)])
    if q>.02:snow(l,x,y,145*q,150*q,t,24)
    s.blit(l,(0,0))

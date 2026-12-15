"""Stylized 2D effects for classic Sasuke; original artwork and phase-driven animation."""
import math
import pygame
from settings import GROUND_Y
from renders.naruto_kid_render import line,circle,ellipse,smoke
from stand_motion import smooth

FIRE={'ult','f_sk','cr_ult','air_sk','sp_ult'}
ELECTRIC={'sk_ult','f_ult','air_sk_ult'}
THROW={'sp','f_sp','cr_sp','air_sp','air_sp_ult'}

def style(slot):
    if slot in FIRE:return 'fire'
    if slot in ELECTRIC:return 'electric'
    if slot in THROW:return 'star'
    if slot=='throw':return 'counter'
    if slot=='cr_sk':return 'dash'
    if slot=='sk' or slot=='f_hv':return 'rush'
    if slot in ('hv','f_lp','cr_hv','air_hv','combo_lp_2'):return 'slash'
    return 'impact'

def pose_at(data,slot,u,running=None):
    import sprites
    keys=data.poses.get(slot) or data.poses.get('idle') or [{}]
    k=style(slot); q=max(0,min(1,3*u-1)); p=sprites.sample(keys,max(0,min(1,u)))
    # Use original poses for all variants, but interpolate wind-up, active and recovery separately.
    if len(keys)>=3:
        prep=sprites.full(keys[0]); hit=sprites.full(keys[1]); end=sprites.full(keys[-1])
        if u<1/3:p=sprites.lerp_pose(prep,hit,smooth(u*3))
        elif u<2/3:
            if len(keys)>3:p=sprites.sample(keys[1:-1],q)
            else:p=hit.copy()
        else:p=sprites.lerp_pose(sprites.full(keys[-2]),end,smooth((u-2/3)*3))
    if slot=='sk_ult':
        base=sprites.full(keys[0]); charge=dict(base,lean=12,arm_f=(25,140),arm_b=(45,148),leg_f=(25,-12),leg_b=(-27,-9))
        dash=dict(base,lean=31,arm_f=(94,90),arm_b=(-38,50),leg_f=(48,-12),leg_b=(-39,-12))
        start=data.moves[slot].startup
        tick=u*3*start
        lo,hi=data.moves[slot].move_window or (12,start)
        if u<1/3:
            if tick<lo:
                p=sprites.lerp_pose(base,charge,smooth(tick/max(1,lo)))
            elif running is not False:
                # Alternating planted and lifted feet at a rapid cadence.
                wave=math.sin((tick-lo)*math.tau/8)
                p=dict(dash,lean=38,hip=(2,1.8*abs(wave)),arm_f=(68,76),arm_b=(-65,-12),leg_f=(38+60*wave,-12+28*wave),leg_b=(38-60*wave,-12-28*wave))
            else:
                p=dict(dash,lean=24,leg_f=(30,-8),leg_b=(-30,-8))
        elif u<2/3:
            p=dict(dash);wave=math.sin(q*math.tau*12);p.update(lean=27+2*wave,arm_f=(94+3*wave,90),leg_f=(30,-8),leg_b=(-32,-10))
        else:p=sprites.lerp_pose(dash,sprites.full(keys[-1]),smooth((u-2/3)*3))
    if k=='rush' and 1/3<=u<2/3 and len(keys)>3:
        p=sprites.sample(keys[1:-1],q)
    # Keep the original head/garment renderer; replace its static attack overlays.
    for key in ('hand_chidori','slash_arc','hand_seals'):p.pop(key,None)
    return p

def lightning(s,x,y,r,t,sc=1):
    if r<1:return
    for rr,c in ((1.9,(22,68,255,35)),(1.45,(25,126,255,85)),(1.05,(35,172,255,185)),(.69,(119,229,255,255)),(.40,(255,255,255,255))):circle(s,c,(x,y),r*rr)
    for i in range(12):
        a=i*math.tau/12+t*.12; pts=[]
        for j in range(5):
            rad=r*(.4+j*.47); a2=a+math.sin(i*7+j*4+t*.45)*.42
            pts.append((round(x+math.cos(a2)*rad),round(y+math.sin(a2)*rad)))
        pygame.draw.lines(s,(25,114,255,150),False,pts,max(1,round(4*sc)))
        pygame.draw.lines(s,(156,231,255,240),False,pts,max(1,round(1.5*sc)))
        pygame.draw.lines(s,(248,253,255,240),False,pts,max(1,round(.65*sc)))

def streaks(s,x,y,p,t,sc=1,blue=False):
    for i in range(12):
        yy=y+(i-5)*4*sc; L=(18+(i*17+t*5)%52)*sc*p
        line(s,(40,147,255,125) if blue else (151,42,247,145),(x-L,yy),(x+5*sc,yy),3*sc)
        line(s,(224,251,255,225) if blue else (250,208,255,215),(x-L*.65,yy),(x,yy),sc)

def flame(s,x,y,r,t,d=1):
    if r<1:return
    for i in range(17):
        a=i*math.tau/17; rr=r*(.85+.22*math.sin(i*4+t*4));cx=x+math.cos(a)*rr*.7;cy=y+math.sin(a)*rr*.7
        circle(s,(255,60,6,150),(cx,cy),r*.62)
        circle(s,(255,132,9,235),(cx+d*r*.06,cy),r*.44)
    for rr,c in ((.86,(255,102,6,255)),(.65,(255,185,14,255)),(.43,(255,232,66,255)),(.22,(255,252,184,255))):circle(s,c,(x,y),r*rr)
    for i in range(11):
        dy=math.sin(i*2.4+t*3)*r; dx=(.8+(i%4)*.34)*r
        pygame.draw.polygon(s,(255,78+i%3*45,9,185),[(round(x-d*dx),round(y+dy)),(round(x-d*r*.2),round(y+dy-r*.23)),(round(x-d*r*.4),round(y+dy+r*.25))])

def impact(s,x,y,age,life,heavy,direction,k,final=False):
    q=min(1,age/max(.001,life));a=round(255*(1-q));r=(35 if heavy or final else 20)*(.35+.9*q)
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if k=='fire':flame(layer,x,y,r*.77*(1-q*.7),age*30,direction)
    elif k=='electric':lightning(layer,x,y,r*.65*(1-q*.75),age*90,1)
    else:
        for i in range(10):
            ang=i*math.tau/10+age*4;dx=math.cos(ang);dy=math.sin(ang);L=r*(1.45 if i%2==0 else .7)
            pygame.draw.polygon(layer,(145,42,242,a),[(round(x+dx*L),round(y+dy*L)),(round(x-dy*r*.22),round(y+dx*r*.22)),(round(x+dy*r*.22),round(y-dx*r*.22))])
            line(layer,(252,220,255,a),(x,y),(x+dx*L*.82,y+dy*L*.82),2)
        circle(layer,(255,255,255,a),(x,y),r*.25*(1-q))
    for i in range(8):
        ang=i*2.4;rr=r*(.5+q);p=(x+math.cos(ang)*rr,y+math.sin(ang)*rr)
        circle(layer,(255,221,125,a) if k=='fire' else (207,183,255,a),p,1.5)
    s.blit(layer,(0,0))

def frame(data,slot,u,scale=1,running=None):
    import sprites
    k=style(slot);p=pose_at(data,slot,u,running);cw=max(240,sprites.clip_canvas_width(data.rig));H=sprites.CH;G=sprites.GY;C=cw//2
    out=sprites.render_pose(data.rig,p,scale=scale,canvas=(cw,H),anchor=(C,G))
    j=sprites.skeleton(p);b=data.rig.get('scale',.86);dy=G-sprites._extent(j)*b if p['ground'] else G-36
    def T(pt):return ((C+pt[0]*b)*scale,(dy+pt[1]*b)*scale)
    x,y=T(j['hf']);cx,cy=T(j['chest']);head=T(j['head']);q=max(0,min(1,3*u-1));t=u*data.moves[slot].total;power=smooth(min(u*3,(1-u)*3,1));layer=pygame.Surface(out.get_size(),pygame.SRCALPHA)
    if slot=='sk_ult':
        m=data.moves[slot]
        t=u*3*m.startup if u<1/3 else m.startup+q*m.active if u<2/3 else m.startup+m.active+(u-2/3)*3*m.recovery
    if k=='electric' and power>.03:
        lightning(layer,x,y,(11 if slot=='sk_ult' else 8)*power*scale,t,scale)
        if 1/3<=u<2/3 or (slot=='sk_ult' and .105<=u<1/3 and running is not False):streaks(layer,x,y,power,t,scale,True)
    elif k=='fire' and .24<u<.69:
        # Brief flash at mouth; the traveling fireball is drawn separately.
        if u<.44:flame(layer,head[0]+9*scale,head[1]+5*scale,(4+6*math.sin(math.pi*(u-.24)/.20))*scale,t*.15)
    elif k in ('slash','star','rush','impact') and 1/3<=u<2/3:
        if k=='slash':
            r=22*scale;ang=q*2.8-1.5;pts=[(round(x+math.cos(ang+i*.12)*r),round(y+math.sin(ang+i*.12)*r)) for i in range(15)]
            pygame.draw.lines(layer,(154,58,240,150),False,pts,max(1,round(5*scale)));pygame.draw.lines(layer,(245,224,255,255),False,pts,max(1,round(2*scale)))
        elif k=='star':
            for i in range(4):
                a=t*.3+i*math.pi/2;line(layer,(245,246,255,210),(x,y),(x+math.cos(a)*13*scale,y+math.sin(a)*13*scale),scale)
        else:streaks(layer,x,y,.45,t,scale)
    elif k=='counter' and power>.1:
        ellipse(layer,(185,75,252,180),(cx,cy),25*power*scale,34*power*scale,scale)
    if (k in ('rush','dash','electric') and 1/3<=u<2/3) or (slot=='sk_ult' and .105<=u<1/3 and running is not False):smoke(layer,(C-12)*scale,(G-5)*scale,(t/8)%1,scale*.7)
    out.blit(layer,(0,0));return out

def backdrop_frame(s,u,t):
    w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA);fade=smooth(min(1,u*12,(1-u)*12));l.fill((3,1,12,round(240*fade)))
    for i in range(28):
        x=(i*83-t*6)%w;y=(i*49)%h;line(l,(95,25,156,round(90*fade)),(x,y),(x+30+i%4*16,y),1)
    for yy in (h*.13,h*.86):
        for width,col in ((16,(81,15,152,100)),(9,(170,30,244,180)),(4,(230,96,255,240)),(1,(255,210,255,255))):line(l,(*col[:3],round(col[3]*fade)),(0,yy),(w,yy),width)
    s.blit(l,(0,0))

def backdrop(s,fighters,cam):
    from player import phase_u
    for f in fighters:
        if f.data.id=='sasuke_kid' and f.state=='attack' and f.move and f.move.slot=='sk_ult':backdrop_frame(s,phase_u(f.move,f.move_f),f.move_f)

def projectile(s,p,cam,t):
    if p.owner.data.id!='sasuke_kid':return False
    d=p.data;x=p.x-cam;y=p.y;layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if d.fire_blast:flame(layer,x,y,min(d.size)*.49,t*7,p.facing)
    elif d.shuriken or d.giant_shuriken:
        r=min(d.size)*.47;a=t*17;pts=[]
        for i in range(8):
            ang=a+i*math.pi/4;rr=r if i%2==0 else r*.27;pts.append((round(x+math.cos(ang)*rr),round(y+math.sin(ang)*rr)))
        pygame.draw.polygon(layer,(190,211,242,255),pts);pygame.draw.lines(layer,(46,52,73,255),True,pts,1);circle(layer,(29,36,54,255),(x,y),r*.15)
        line(layer,(201,170,255,120),(x-p.facing*r*2,y),(x,y),2)
    else:return False
    s.blit(layer,(0,0));return True

"""Render/VFX do Sasuke (CS2)."""
import math
import pygame
from stand_motion import smooth
from renders.naruto_kid_render import line, circle, ellipse, smoke

FIRE={'ult','f_sk','cr_ult','air_sk','sp_ult'}
ELECTRIC={'sk_ult','f_ult','air_sk_ult'}
THROW={'sp','f_sp','cr_sp','air_sp','air_sp_ult'}


def style(slot):
    if slot in FIRE: return 'fire'
    if slot in ELECTRIC: return 'electric'
    if slot in THROW: return 'star'
    if slot=='throw': return 'counter'
    if slot=='cr_sk': return 'dash'
    if slot=='sk' or slot=='f_hv': return 'rush'
    if slot in ('hv','f_lp','cr_hv','air_hv','combo_lp_2'): return 'slash'
    return 'impact'


def pose_at(data, slot, u, running=None):
    import sprites
    keys=data.poses.get(slot) or data.poses.get('idle') or [{}]
    k=style(slot); q=max(0,min(1,3*u-1)); p=sprites.sample(keys,max(0,min(1,u)))
    if len(keys)>=3:
        prep=sprites.full(keys[0]); hit=sprites.full(keys[1]); end=sprites.full(keys[-1])
        if u<1/3: p=sprites.lerp_pose(prep,hit,smooth(u*3))
        elif u<2/3:
            if len(keys)>3: p=sprites.sample(keys[1:-1],q)
            else: p=hit.copy()
        else: p=sprites.lerp_pose(sprites.full(keys[-2]),end,smooth((u-2/3)*3))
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
                wave=math.sin((tick-lo)*math.tau/8)
                p=dict(dash,lean=40,arm_f=(68,76),arm_b=(-65,-12),leg_f=(38+60*wave,-12+28*wave),leg_b=(38-60*wave,-12-28*wave))
            else:
                p=dict(dash,lean=24,leg_f=(30,-8),leg_b=(-30,-8))
        elif u<2/3:
            p=dict(dash); wave=math.sin(q*math.tau*12); p.update(lean=29+2*wave,arm_f=(94+3*wave,90),leg_f=(30,-8),leg_b=(-32,-10))
        else: p=sprites.lerp_pose(dash,sprites.full(keys[-1]),smooth((u-2/3)*3))
    if k=='rush' and 1/3<=u<2/3 and len(keys)>3:
        p=sprites.sample(keys[1:-1],q)
    for key in ('hand_chidori','slash_arc','hand_seals'): p.pop(key,None)
    p['cs2_aura'] = max(float(p.get('cs2_aura',0.0)), 0.18 if slot in ('idle','walk','back') else 0.32)
    return p


def lightning(s,x,y,r,t,sc=1):
    if r<1:return
    for rr,c in ((2.0,(60,18,130,34)),(1.55,(78,56,218,82)),(1.12,(88,136,255,160)),(.70,(172,222,255,245)),(.38,(255,255,255,255))):
        circle(s,c,(x,y),r*rr)
    for i in range(12):
        a=i*math.tau/12+t*.12; pts=[]
        for j in range(5):
            rad=r*(.4+j*.47); a2=a+math.sin(i*7+j*4+t*.45)*.42
            pts.append((round(x+math.cos(a2)*rad),round(y+math.sin(a2)*rad)))
        pygame.draw.lines(s,(74,126,255,170),False,pts,max(1,round(4*sc)))
        pygame.draw.lines(s,(184,228,255,245),False,pts,max(1,round(1.6*sc)))


def streaks(s,x,y,p,t,sc=1,blue=False):
    for i in range(12):
        yy=y+(i-5)*4*sc; L=(18+(i*17+t*5)%52)*sc*p
        line(s,(90,64,176,135) if not blue else (44,136,255,150),(x-L,yy),(x+5*sc,yy),3*sc)
        line(s,(246,230,255,220) if not blue else (230,248,255,225),(x-L*.65,yy),(x,yy),sc)


def flame(s,x,y,r,t,d=1):
    if r<1:return
    for i in range(17):
        a=i*math.tau/17; rr=r*(.85+.22*math.sin(i*4+t*4));cx=x+math.cos(a)*rr*.7;cy=y+math.sin(a)*rr*.7
        circle(s,(82,34,142,110),(cx,cy),r*.64)
        circle(s,(123,70,212,180),(cx+d*r*.06,cy),r*.46)
    for rr,c in ((.86,(126,76,230,230)),(.65,(78,148,255,255)),(.43,(196,234,255,255)),(.22,(255,255,255,255))):
        circle(s,c,(x,y),r*rr)


def aura(layer,cx,cy,scale,t,power):
    if power<=0:return
    for i in range(11):
        a=t*.18+i*math.tau/11
        rr=(18+4*math.sin(a*2.2))*scale*power
        px=cx+math.cos(a)*rr*.85
        py=cy+math.sin(a)*rr*1.2
        circle(layer,(104,78,178,42),(px,py),7*scale*power)
    ellipse(layer,(95,62,168,90),(cx,cy+6*scale),18*scale*power,26*scale*power,2)


def impact(s,x,y,age,life,heavy,direction,k,final=False):
    q=min(1,age/max(.001,life));a=round(255*(1-q));r=(35 if heavy or final else 20)*(.35+.9*q)
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if k=='fire': flame(layer,x,y,r*.77*(1-q*.7),age*30,direction)
    elif k=='electric': lightning(layer,x,y,r*.65*(1-q*.75),age*90,1)
    else:
        for i in range(10):
            ang=i*math.tau/10+age*4;dx=math.cos(ang);dy=math.sin(ang);L=r*(1.45 if i%2==0 else .7)
            pygame.draw.polygon(layer,(148,88,238,a),[(round(x+dx*L),round(y+dy*L)),(round(x-dy*r*.22),round(y+dx*r*.22)),(round(x+dy*r*.22),round(y-dx*r*.22))])
            line(layer,(252,236,255,a),(x,y),(x+dx*L*.82,y+dy*L*.82),2)
        circle(layer,(255,255,255,a),(x,y),r*.25*(1-q))
    s.blit(layer,(0,0))


def frame(data,slot,u,scale=1,running=None):
    import sprites
    k=style(slot); p=pose_at(data,slot,u,running); cw=max(260,sprites.clip_canvas_width(data.rig)); H=sprites.CH; G=sprites.GY; C=cw//2
    out=sprites.render_pose(data.rig,p,scale=scale,canvas=(cw,H),anchor=(C,G))
    j=sprites.skeleton(p); b=data.rig.get('scale',.86); dy=G-sprites._extent(j)*b if p['ground'] else G-36
    def T(pt): return ((C+pt[0]*b)*scale,(dy+pt[1]*b)*scale)
    x,y=T(j['hf']); cx,cy=T(j['chest']); head=T(j['head']); q=max(0,min(1,3*u-1)); t=u*data.moves[slot].total; power=smooth(min(u*3,(1-u)*3,1))
    layer_back=pygame.Surface(out.get_size(),pygame.SRCALPHA)
    layer=pygame.Surface(out.get_size(),pygame.SRCALPHA)
    aura(layer_back,cx,cy,scale,t,max(.2,float(p.get('cs2_aura',0.0))*power if k not in ('impact','slash') else float(p.get('cs2_aura',0.0))*0.75))
    if slot=='sk_ult':
        m=data.moves[slot]
        t=u*3*m.startup if u<1/3 else m.startup+q*m.active if u<2/3 else m.startup+m.active+(u-2/3)*3*m.recovery
    if k=='electric' and power>.03:
        lightning(layer,x,y,(11 if slot=='sk_ult' else 8)*power*scale,t,scale)
        if 1/3<=u<2/3 or (slot=='sk_ult' and .105<=u<1/3 and running is not False): streaks(layer,x,y,power,t,scale,True)
    elif k=='fire' and .22<u<.70:
        if u<.46: flame(layer,head[0]+9*scale,head[1]+5*scale,(4+6*math.sin(math.pi*(u-.22)/.24))*scale,t*.15)
    elif k in ('slash','star','rush','impact') and 1/3<=u<2/3:
        if k=='slash':
            r=24*scale; ang=q*2.8-1.5; pts=[(round(x+math.cos(ang+i*.12)*r),round(y+math.sin(ang+i*.12)*r)) for i in range(15)]
            pygame.draw.lines(layer,(138,72,218,150),False,pts,max(1,round(5*scale))); pygame.draw.lines(layer,(245,232,255,255),False,pts,max(1,round(2*scale)))
        elif k=='star':
            for i in range(4):
                a=t*.3+i*math.pi/2; line(layer,(245,246,255,210),(x,y),(x+math.cos(a)*13*scale,y+math.sin(a)*13*scale),scale)
        else:
            streaks(layer,x,y,.45,t,scale)
    elif k=='counter' and power>.1:
        ellipse(layer,(165,96,242,180),(cx,cy),25*power*scale,34*power*scale,scale)
    if (k in ('rush','dash','electric') and 1/3<=u<2/3) or (slot=='sk_ult' and .105<=u<1/3 and running is not False):
        smoke(layer_back,(C-12)*scale,(G-5)*scale,(t/8)%1,scale*.7)
    out.blit(layer_back,(0,0))
    out.blit(layer,(0,0))
    return out


def backdrop_frame(s,u,t):
    w,h=s.get_size(); l=pygame.Surface((w,h),pygame.SRCALPHA); fade=smooth(min(1,u*12,(1-u)*12)); l.fill((5,2,16,round(240*fade)))
    for i in range(28):
        x=(i*83-t*6)%w; y=(i*49)%h; line(l,(95,25,156,round(90*fade)),(x,y),(x+30+i%4*16,y),1)
    for yy in (h*.13,h*.86):
        for width,col in ((16,(56,18,120,110)),(9,(118,66,225,180)),(4,(214,160,255,240)),(1,(255,240,255,255))):
            line(l,(*col[:3],round(col[3]*fade)),(0,yy),(w,yy),width)
    s.blit(l,(0,0))


def backdrop(s,fighters,cam):
    from player import phase_u
    for f in fighters:
        if f.data.id=='sasuke_cs2' and f.state=='attack' and f.move and f.move.slot=='sk_ult':
            backdrop_frame(s,phase_u(f.move,f.move_f),f.move_f)


def projectile(s,p,cam,t):
    if p.owner.data.id!='sasuke_cs2': return False
    d=p.data; x=p.x-cam; y=p.y; layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if d.fire_blast: flame(layer,x,y,min(d.size)*.49,t*7,p.facing)
    elif d.shuriken or d.giant_shuriken:
        r=min(d.size)*.47; a=t*17; pts=[]
        for i in range(8):
            ang=a+i*math.pi/4; rr=r if i%2==0 else r*.27; pts.append((round(x+math.cos(ang)*rr),round(y+math.sin(ang)*rr)))
        pygame.draw.polygon(layer,(198,206,232,255),pts); pygame.draw.lines(layer,(56,58,88,255),True,pts,1); circle(layer,(34,36,58,255),(x,y),r*.15)
        line(layer,(198,154,255,120),(x-p.facing*r*2,y),(x,y),2)
    else: return False
    s.blit(layer,(0,0)); return True

# Video-inspired effects; keep the original appearance and render via the same rig.
_old_pose = pose_at
_old_impact = impact
_old_style = style

def style(slot):
    if slot=='sp_ult': return 'inferno'
    if slot in ('sk_ult','air_sk_ult'): return 'black'
    if slot in ('sk','f_hv','f_ult'): return 'wingrush'
    return _old_style(slot)

def pose_at(data,slot,u,running=None):
    import sprites
    k=style(slot); q=max(0,min(1,3*u-1)); a=max(0,min(1,u*3)); rec=max(0,min(1,3*u-2))
    idle=sprites.full((data.poses.get('idle') or [{}])[0]); p=_old_pose(data,slot,u,running)
    if k in ('inferno','black','wingrush'):
        charge=dict(idle,lean=8,arm_f=(45,140),arm_b=(25,145),leg_f=(34,-12),leg_b=(-34,-12))
        if k=='inferno':
            strike=dict(idle,lean=25,arm_f=(58,151),arm_b=(-35,30),leg_f=(48,-12),leg_b=(-50,-14))
        elif k=='black':
            strike=dict(idle,lean=40,arm_f=(98,65),arm_b=(-48,-20),leg_f=(45,-25),leg_b=(-48,-25))
        else:
            wave=math.sin(q*math.tau*max(1,data.moves[slot].active/14))
            strike=dict(idle,lean=28+wave*7,arm_f=(75+wave*24,65+wave*30),arm_b=(-40,50),leg_f=(38+wave*35,-12),leg_b=(-35-wave*25,-12))
        if u<1/3:
            p=sprites.lerp_pose(idle,charge,smooth(min(1,a*2)))
            if a>.48:
                p=sprites.lerp_pose(charge,strike,smooth((a-.48)/.52))
                if k!='inferno' and running is not False:
                    w=math.sin(a*math.tau*3);p.update(lean=38,leg_f=(40+50*w,-18+20*w),leg_b=(40-50*w,-18-20*w))
        elif u<2/3:
            p=strike
            if k=='black':
                p.update(lean=35+10*math.sin(q*math.pi),head=(1,-2),arm_f=(90,65))
        else:p=sprites.lerp_pose(strike,idle,smooth(rec))
        if slot.startswith('air_'):p['ground']=False
    p['cs2_wing_spread']=(.30 if running and u<1/3 else .76+.36*math.sin(math.pi*max(0,min(1,u))))
    if k=='wingrush' and 1/3<=u<2/3:p['cs2_wing_spread']=.65+.48*abs(math.sin(q*math.tau*3))
    p['cs2_wing_sweep']=.20 if running and u<1/3 else -.16*math.sin(q*math.pi)
    return p

def fireball(s,x,y,r,t,d=1):
    if r<1:return
    for i in range(24):
        ang=i*math.tau/24; w=.86+.19*math.sin(t*.35+i*2.8); xx=x+math.cos(ang)*r*w*.75; yy=y+math.sin(ang)*r*w*.75
        circle(s,(255,67,14,100),(xx,yy),r*.58)
        circle(s,(255,131,25,180),(xx,yy),r*.42)
    for f,c in ((.83,(255,155,27,245)),(.65,(255,218,70,255)),(.42,(255,247,163,255)),(.22,(255,255,244,255))):circle(s,c,(x,y),r*f)

def fire_stream(s,x,y,length,t,scale=1):
    for i in range(28):
        q=i/27; xx=x+length*q; yy=y+12*scale*q+math.sin(t*.3+i*.7)*7*scale*q; rr=(5+32*q)*scale
        fireball(s,xx,yy,rr,t+i)
    fireball(s,x+length,y+12*scale,48*scale,t)

def black_energy(s,x,y,r,t):
    if r<1:return
    pts=[]
    for i in range(40):
        a=i*math.tau/40; rr=r*(.78+.23*math.sin(i*1.7+t*.31)+.12*math.sin(i*3.3-t*.4));pts.append((round(x+math.cos(a)*rr),round(y+math.sin(a)*rr*.9)))
    pygame.draw.polygon(s,(10,8,18,248),pts); pygame.draw.lines(s,(255,255,255,255),True,pts,3)
    for i in range(10):
        a=i*math.tau/10+t*.07; points=[]
        for j in range(6):
            rr=r*(.16+j*.24); aa=a+math.sin(j*4+i+t*.23)*.4;points.append((round(x+math.cos(aa)*rr),round(y+math.sin(aa)*rr)))
        pygame.draw.lines(s,(15,12,22,255),False,points,7);pygame.draw.lines(s,(255,255,255,255),False,points,2)
    circle(s,(255,255,255,255),(x,y),r*.15)

def frame(data,slot,u,scale=1,running=None):
    import sprites
    p=pose_at(data,slot,u,running); cw=sprites.clip_canvas_width(data.rig);H=sprites.CH;G=sprites.GY;C=cw//2
    out=sprites.render_pose(data.rig,p,scale=scale,canvas=(cw,H),anchor=(C,G)); j=sprites.skeleton(p);b=data.rig.get('scale',.84);dy=G-sprites._extent(j)*b if p['ground'] else G-36
    def T(pt):return ((C+pt[0]*b)*scale,(dy+pt[1]*b)*scale)
    x,y=T(j['hf']);cx,cy=T(j['chest']);hx,hy=T(j['head']); k=style(slot); m=data.moves[slot];q=max(0,min(1,3*u-1)); t=u*3*m.startup if u<1/3 else m.startup+q*m.active if u<2/3 else m.startup+m.active+(u-2/3)*3*m.recovery
    layer=pygame.Surface(out.get_size(),pygame.SRCALPHA); power=smooth(max(0,min(1,u*3,(1-u)*3)))
    if 'ult' in slot and .12<u<.30:
        a=1-abs(u-.21)/.09;circle(layer,(255,255,255,round(200*max(0,a))),(cx,cy),35*scale*(.5+a),2*scale)
    if k=='inferno':
        if .20<u<1/3:fireball(layer,hx+9*scale,hy+3*scale,9*scale*power,t)
        elif 1/3<=u<.72:
            extent= min(325,325*max(.12,min(1,q*8)))*scale
            fire_stream(layer,hx+10*scale,hy+6*scale,extent,t,scale)
    elif k=='black':
        if .13<u<1/3:black_energy(layer,x,y,12*scale*power,t)
        elif 1/3<=u<.74:
            black_energy(layer,x+24*scale,y+8*scale,(24+45*math.sin(math.pi*min(1,q)))*scale,t)
    elif k=='electric' and power>.03:lightning(layer,x,y,10*scale*power,t,scale)
    elif k=='fire' and .20<u<.55:fireball(layer,hx+14*scale,hy+4*scale,12*scale*power,t)
    elif k=='star' and 1/3<=u<2/3:
        for i in range(4):
            aa=t*.3+i*math.pi/2;line(layer,(244,246,255,255),(x,y),(x+math.cos(aa)*13*scale,y+math.sin(aa)*13*scale),2*scale)
    elif 1/3<=u<2/3:
        radius=(36 if k=='wingrush' else 22)*scale; aa=-1.7+q*2.6
        pts=[(round(x+math.cos(aa+i*.11)*radius),round(y+math.sin(aa+i*.11)*radius)) for i in range(17)]
        pygame.draw.lines(layer,(136,120,169,160),False,pts,max(1,round(5*scale)));pygame.draw.lines(layer,(255,255,255,245),False,pts,max(1,round(2*scale)))
    if (k in ('black','wingrush','rush','dash')) and .16<u<.48:
        for i in range(6):
            yy=cy+(i-2)*7*scale;line(layer,(255,255,255,145),(cx-58*scale,yy),(cx-18*scale,yy),scale)
        smoke(layer,(C-22)*scale,(G-5)*scale,(t/8)%1,scale*.8)
    out.blit(layer,(0,0));return out

def impact(s,x,y,age,life,heavy,direction,k,final=False):
    if k not in ('inferno','black','wingrush','fire'):return _old_impact(s,x,y,age,life,heavy,direction,k,final)
    q=min(1,age/max(.001,life));layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if k in ('inferno','fire'):fireball(layer,x,y,(22 if not final else 35)*(1-q*.8),age*80)
    elif k=='black':black_energy(layer,x,y,(30 if not final else 52)*(1-q*.75),age*70)
    else:
        for i in range(9):
            a=i*math.tau/9;line(layer,(255,255,255,round(255*(1-q))),(x,y),(x+math.cos(a)*28*(.5+q),y+math.sin(a)*25*(.5+q)),2)
    s.blit(layer,(0,0))

# Only a short activation dim, rather than the classic Sasuke's purple cinema.
def backdrop(s,fighters,cam):
    from player import phase_u
    for f in fighters:
        if f.data.id=='sasuke_cs2' and f.state=='attack' and f.move and f.move.slot in ('sp_ult','sk_ult','air_sk_ult'):
            u=phase_u(f.move,f.move_f)
            if .07<u<.28:
                layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);layer.fill((18,10,4,round(100*math.sin(math.pi*(u-.07)/.21))));s.blit(layer,(0,0))

# Use orange fire instead of the earlier purple projectile effect.
flame=fireball

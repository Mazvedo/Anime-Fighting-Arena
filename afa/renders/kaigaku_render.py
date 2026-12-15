"""Independent black and navy lightning palette for Kaigaku."""
import math, random
import pygame
from renders.zenitsu_render import off, lerp

# Layered, non-graphic arcade lightning, crescents and contact flashes.
def bolt(l,a,b,rng,width=3,alpha=255,steps=9,blue=None):
    pts=[a];dx=b[0]-a[0];dy=b[1]-a[1];length=max(1,math.hypot(dx,dy));nx=-dy/length;ny=dx/length
    for i in range(1,steps):
        q=i/steps;j=rng.uniform(-12,12)*math.sin(math.pi*q)
        pts.append((a[0]+dx*q+nx*j,a[1]+dy*q+ny*j))
    pts.append(b);pts=[(round(x),round(y)) for x,y in pts]
    if blue is None:blue=rng.random()<.5
    colors=((9,20,68),(19,37,108),(39,64,153),(69,96,181)) if blue else ((35,44,76),(15,17,28),(7,8,14),(2,3,8))
    for c,w in zip(colors,(width+5,width+2,width,max(1,width-1))):
        pygame.draw.lines(l,c+(alpha,),False,pts,w)

def crescent(l,x,y,d,rx,ry,angle,length,power):
    outer=[];inner=[];center=[]
    for i in range(35):
        q=i/34;a=angle+q*length;w=power*(1+8*math.sin(math.pi*q)**.7)
        outer.append((round(x+d*(rx+w)*math.cos(a)),round(y+(ry+w)*math.sin(a))))
        inner.append((round(x+d*(rx-w)*math.cos(a)),round(y+(ry-w)*math.sin(a))))
        center.append((round(x+d*rx*math.cos(a)),round(y+ry*math.sin(a))))
    pygame.draw.polygon(l,(12,13,24,round(220*power)),outer+inner[::-1]);pygame.draw.lines(l,(43,67,155,round(185*power)),False,outer,max(1,round(2*power)));pygame.draw.lines(l,(4,5,12,round(245*power)),False,center,max(1,round(5*power)));pygame.draw.lines(l,(0,0,5,round(255*power)),False,center,max(1,round(2*power)))

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
    t=max(0,min(1,age/max(.01,life)));p=1-t
    if p<=0:return
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);rng=random.Random(seed+109);r=(39 if heavy else 23)*(.8+t*.85)
    for scale,c in [(1.35,(15,30,98)),(1.12,(36,62,149)),(1,(13,14,23)),(.63,(5,6,12)),(.34,(1,2,6))]:
        pts=[]
        for j in range(20):
            a=j*math.tau/20+seed*.23;v=r*scale*(1 if j%2==0 else .19)
            pts.append((round(x+math.cos(a)*v),round(y+math.sin(a)*v)))
        pygame.draw.polygon(layer,c+(round(255*p),),pts)
    for j in range(7 if heavy else 4):
        a=j*math.tau/(7 if heavy else 4)+seed*.1;rr=r*(1.1+t*.9)
        bolt(layer,(x+math.cos(a)*r*.35,y+math.sin(a)*r*.35),(x+math.cos(a)*rr,y+math.sin(a)*rr),rng,2,round(230*p),5)
    if style in ('kai_zigzag','kai_dragon'):
        # Crossed golden streaks behind a cyan-white contact burst.
        for k in (-1,1):
            a=(x-r*1.9,y-k*r*1.15);b=(x+r*1.9,y+k*r*1.15)
            pygame.draw.line(layer,(13,15,27,round(165*p)),a,b,max(1,round(9*p)))
            pygame.draw.line(layer,(3,4,11,round(245*p)),a,b,max(1,round(3*p)))
        pygame.draw.circle(layer,(44,70,159,round(245*p)),(round(x),round(y)),max(1,round(r*.32)),2)
        pygame.draw.circle(layer,(70,92,166,round(255*p)),(round(x),round(y)),max(1,round(r*.18)))
    s.blit(layer,(0,0))

def dash_path(s,x0,x1,y,age,life,style,seed):
    style=style.removeprefix('kai_')
    t=min(1.,age/max(.001,life));p=1-t
    if p<=0:return
    rng=random.Random(seed*911+42);layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    span=abs(x1-x0);direction=1 if x1>=x0 else -1
    # Flat luminous ribbon, pointed ends, blue branching bolts and thin gold lines.
    a=x0-direction*min(32,span*.6);b=x1+direction*min(38,span*.7);mid=(a+b)/2
    w=max(2.,(12 if style=='dragon' else 7)*p)
    for scale,c,opacity in ((2.7,(19,36,103),.25),(1.8,(14,15,28),.5),(1.,(6,8,15),.93),(.32,(0,1,5),1.)):
        pts=[(a,y),(mid,y-w*scale),(b,y),(mid,y+w*scale)]
        pygame.draw.polygon(layer,c+(round(255*p*opacity),),pts)
    for j in range(5 if style=='dragon' else 3):
        yy=y+(j-1.5)*7
        bolt(layer,(a,yy),(b,yy+rng.uniform(-15,15)),rng,2,round(230*p),max(5,min(13,int(span/10)+3)),blue=j%2==0)
    for j in range(10):
        yy=y+rng.uniform(-23,23);end=rng.uniform(min(a,b),max(a,b));start=end-direction*rng.uniform(8,45)
        col=(36,62,151) if j%3==0 else (7,8,15)
        pygame.draw.line(layer,col+(round(220*p),),(start,yy),(end,yy),1 if j%2 else 2)
    s.blit(layer,(0,0))

def blade_trail(s,f,m,u,x,y):
    from characters.zenitsu import animation
    from sprites import skeleton,full,_extent
    if not .29 < u < .86:return
    current=animation(m.slot,u,m)
    if current['tan_style']=='charge':return
    strength=current['tan_power']; fire=current['tan_style'] in ('fire','firewheel','dragon','final','firefall','fireline','flare')
    if strength<.05:return
    b=f.data.rig.get('scale',1.0);d=f.facing
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    def endpoints(t):
        pose=full(animation(m.slot,t,m)); J=skeleton(pose)
        offy=-_extent(J)*b if pose['ground'] else -36
        hand=J['hf']; ang=math.radians(pose.get('sword_angle',-52));vx,vy=math.cos(ang),math.sin(ang)
        def T(q):return (round(x+q[0]*b*d),round(y+offy+q[1]*b))
        return T(off(hand,vx*9,vy*9)),T(off(hand,vx*44,vy*44))
    step=.025 if m.active<20 else min(.013,.7/max(1,m.active))
    samples=[endpoints(max(.29,u-step*i)) for i in range(10,-1,-1)]
    dark,light=(22,28,51),(3,4,11)
    if current['tan_style'] in ('dash','zigzag','dragon'):
        dark,light=(18,37,108),(50,75,169)
    for j in range(len(samples)-1):
        a,b0=samples[j];c,d0=samples[j+1];fade=(j+1)/len(samples)*strength
        # Skip discontinuities at a change of animation pose.
        if math.dist(b0,d0)>75:continue
        pygame.draw.polygon(layer,dark+(round(140*fade),),[a,b0,d0,c])
        pygame.draw.polygon(layer,light+(round(200*fade),),[lerp(a,b0,.65),b0,d0,lerp(c,d0,.65)])
        pygame.draw.line(layer,(0,1,5,round(225*fade)),b0,d0,max(1,round(2*fade)))
    s.blit(layer,(0,0))

def fighter_layer(s,f,frame,cam,gy):
    if f.data.id!='kaigaku':return False
    from characters.zenitsu import animation,spec
    from player import phase_u
    from settings import GROUND_Y
    x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;m=f.move if f.state=='attack' else None
    if m and spec(m.slot):
        u=phase_u(m,max(0,f.move_f));pose=animation(m.slot,u,m);style=pose['tan_style'];p=pose['tan_power'];phase=pose['tan_phase'];rng=random.Random(17+f.move_f//2)
        if style in ('dash','zigzag','dragon'):
            from sprites import render_pose,full,clip_canvas_width,CH
            cw=clip_canvas_width(f.data.rig)
            frame=render_pose(f.data.rig,full(pose),canvas=(cw,CH),anchor=(cw//2,gy))
            if d<0:frame=pygame.transform.flip(frame,True,False)
        layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        if p>.025:
            alpha=round(240*p)
            if style=='charge' or (u<1/3 and style in ('dash','zigzag','dragon')):
                for i in range(5):
                    a=i*math.tau/5+phase*2;bolt(layer,(x+math.cos(a)*12,y-38+math.sin(a)*20),(x+math.cos(a+.4)*34,y-38+math.sin(a+.4)*45),rng,2,alpha,6,blue=i%2==0)
                pygame.draw.ellipse(layer,(7,9,18,alpha),(round(x-30),round(y-8),60,12),2)
            if style in ('dash','zigzag','dragon') and (u>=1/3 or f.move_f>=m.startup-2) and u<.73:
                # Golden dash ribbons and layered afterimages, like the supplied video.
                for j in range(4,0,-1):
                    ghost=frame.copy();ghost.set_alpha(round(p*(78-j*12)));s.blit(ghost,(round(x-frame.get_width()/2-d*j*18),round(y-gy)))
                for j in range(10):
                    yy=y-28-rng.uniform(-15,23);end=x+d*rng.uniform(20,85);start=end-d*rng.uniform(48,126)
                    col=(29,54,136) if j%3==0 else (8,10+rng.randrange(9),23)
                    pygame.draw.line(layer,col+(alpha,),(round(start),round(yy)),(round(end),round(yy)),rng.randint(1,3))
                for j in range(3 if style!='dragon' else 6):
                    yy=y-32+j*4;bolt(layer,(x-d*85,yy),(x+d*(75 if style!='dragon' else 140),yy+rng.uniform(-25,10)),rng,3 if style=='dragon' else 2,alpha,11,blue=j%2==0)
            if style=='pillar' and u>=1/3:
                for j in range(4):bolt(layer,(x+d*(35+j*8),y-4),(x+d*(27+j*8),y-128+rng.randrange(22)),rng,3,alpha,12)
                pygame.draw.ellipse(layer,(9,11,22,alpha),(round(x+d*48-40),round(y-10),80,16),2)
            if style not in ('charge','dash','zigzag','dragon') and u>=.28:
                angle=-1.85+math.sin(phase*math.tau*2)*.6
                crescent(layer,x+d*16,y-42,d,43,34,angle,2.65,p)
                if style in ('cross','zigzag','dragon'):crescent(layer,x+d*23,y-40,d,51,38,.7,-2.85,p*.8)
            s.blit(layer,(0,0))
            if style not in ('dash','zigzag','dragon'):
                blade_trail(s,f,m,u,x,y)
    s.blit(frame,(round(x-frame.get_width()/2),round(y-gy)))
    return True

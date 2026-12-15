"""Original procedural blue chakra, shadow clones and cinematic speed lines."""
import math
from functools import lru_cache
import pygame
from stand_motion import smooth
from characters.naruto_kid import animation, spec, BASE

def line(s,c,a,b,w=1):pygame.draw.line(s,c,tuple(map(round,a)),tuple(map(round,b)),max(1,round(w)))
def circle(s,c,p,r,w=0):pygame.draw.circle(s,c,tuple(map(round,p)),max(1,round(r)),max(0,round(w)))
def ellipse(s,c,p,rx,ry,w=0):pygame.draw.ellipse(s,c,(round(p[0]-rx),round(p[1]-ry),max(1,round(2*rx)),max(1,round(2*ry))),max(0,round(w)))
def smoke(s,x,y,q,sc=1):
    if not 0<=q<1:return
    a=round(245*(1-q)**.65)
    for i in range(12):
        angle=i*2.39996; rr=(4+q*23)*(0.6+i%4*.16)*sc
        p=(x+math.cos(angle)*rr,y+math.sin(angle)*rr*.78-q*10*sc)
        r=(8+i%3*2+q*5)*sc
        circle(s,(164,205,230,a),p,r)
        circle(s,(248,252,255,a),(p[0]-sc,p[1]-sc*2),r*.85)

def orb(s,x,y,r,t,alpha=255):
    if r<1:return
    circle(s,(25,98,255,round(alpha*.17)),(x,y),r*1.75)
    circle(s,(43,158,255,round(alpha*.5)),(x,y),r*1.32)
    circle(s,(41,155,255,alpha),(x,y),r)
    circle(s,(157,237,255,alpha),(x,y),r*.85)
    circle(s,(240,254,255,alpha),(x,y),r*.60)
    for i in range(5):
        pts=[]
        for j in range(17):
            a=t*.24+i*math.tau/5+j*.16;rad=r*(.32+.045*j)
            pts.append((round(x+math.cos(a)*rad),round(y+math.sin(a)*rad*.82)))
        pygame.draw.lines(s,(255,255,255,alpha),False,pts,2)
    for i in range(8):
        a=i*math.tau/8+t*.16;line(s,(117,224,255,round(alpha*.75)),(x+math.cos(a)*r,y+math.sin(a)*r),(x+math.cos(a+.24)*r*1.62,y+math.sin(a+.24)*r*1.62),1)

def frame(data,slot,u,scale=1):
    import sprites
    mv=data.moves[slot];p=animation(slot,u,mv);k=p['nk_style'];phase=p['nk_phase'];power=p['nk_power'];q=max(0,min(1,3*u-1));active=p['nk_active']
    cw=sprites.clip_canvas_width(data.rig); H=sprites.CH; G=sprites.GY; C=cw//2
    out=pygame.Surface((round(cw*scale),round(H*scale)),pygame.SRCALPHA)
    def draw_body(pose,ox=0,oy=0):
        fr=sprites.render_pose(data.rig,sprites.full(pose),scale=scale,canvas=(cw,H),anchor=(C,G))
        out.blit(fr,(round(ox*scale),round(oy*scale)))
    clone_style=k in ('clone','lift','rasengan','cinematic')
    # Clones are independently animated, with a common timeline for smoke and contact.
    if clone_style and .07<u<.73:
        count=3 if k=='lift' else 2 if k=='clone' else 1
        for i in range(count):
            intro=.07+i*.045;end=.68+i*.012
            if not intro<=u<end:continue
            progress=smooth((u-intro)/.20);away=smooth((u-.60)/.08)
            if k in ('rasengan','cinematic'):
                ox=-25+12*progress;oy=0; cp=dict(BASE,lean=17,arm_f=(78,95),arm_b=(85,104))
                # The assistant clone vanishes once the chakra sphere is formed.
                end=.34
                if u>=end:continue
            else:
                ox=(24+i*23)*progress; lift=math.sin(math.pi*min(1,q)) if k=='lift' else 0
                oy=-(10+i*20)*lift;cp=dict(BASE,lean=24 if i%2 else -12,arm_f=(91,90),arm_b=(-32,88),leg_f=(98,90) if (int(phase/7)+i)%2 else (35,-8),leg_b=(-28,-10))
                if k=='lift':cp.update(arm_f=(140,155),leg_f=(47,-31),ground=True)
            draw_body(cp,ox,oy)
            fx=pygame.Surface(out.get_size(),pygame.SRCALPHA)
            smoke(fx,(C+ox)*scale,(G+oy-30)*scale,(u-intro)/.12,scale)
            smoke(fx,(C+ox)*scale,(G+oy-30)*scale,(u-(end-.09))/.11,scale)
            out.blit(fx,(0,0))
        if k in ('rasengan','cinematic') and .34<=u<.44:
            fx=pygame.Surface(out.get_size(),pygame.SRCALPHA);smoke(fx,(C-13)*scale,(G-30)*scale,(u-.34)/.10,scale);out.blit(fx,(0,0))
    draw_body(p)
    layer=pygame.Surface(out.get_size(),pygame.SRCALPHA)
    if k in ('rasengan','cinematic') and power>0:
        J=sprites.skeleton(sprites.full(p));B=data.rig.get('scale',.84);dy=G-sprites._extent(J)*B if p['ground'] else G-36
        hf=J['hf'];x=(C+hf[0]*B+3)*scale;y=(dy+hf[1]*B-3)*scale
        r=(15 if k=='cinematic' else 11)*power*scale
        orb(layer,x,y,r,phase+u*75,round(255*min(1,power*2)))
        if active:
            for i in range(9):
                yy=y+(i-4)*4*scale;length=(14+(i*17+phase*3)%42)*scale
                line(layer,(88,184,255,130),(x-length,yy),(x-4*scale,yy),2*scale)
            ellipse(layer,(222,249,255,170),(x-7*scale,y),r*1.3,r*.72,2*scale)
    elif active:
        x=(C+38)*scale;y=(G-(22 if slot.startswith('cr_') else 42))*scale
        for i in range(8):
            a=i*math.tau/8+.25;line(layer,(255,213,124,180),(x+math.cos(a)*4*scale,y+math.sin(a)*4*scale),(x+math.cos(a)*15*scale,y+math.sin(a)*15*scale),1*scale)
    if k in ('dash','rasengan','cinematic') and .25<u<.67:
        for i in range(7):
            x=(C-15-i*6)*scale;y=(G-4-i%3*3)*scale
            ellipse(layer,(226,246,255,140),(x,y),(8+i%3)*scale,3*scale)
    out.blit(layer,(0,0));return out

def backdrop_frame(s,u,phase):
    w,h=s.get_size();alpha=round(255*smooth(min(1,u*12,(1-u)*8)))
    if not alpha:return
    layer=pygame.Surface((w,h),pygame.SRCALPHA);layer.fill((2,3,22,alpha))
    for i in range(22):
        y=(i*31)%h; x=(i*123-int(phase*13))%(w+140)-100
        line(layer,(14,40,182,round(alpha*.68)),(x,y),(x+110+i%4*80,y),1+i%2)
    for i in range(8):
        y=h-48+i*6;line(layer,(22,90,255,alpha),(0,y),(w,y),3);line(layer,(177,242,255,alpha),(0,y),(w,y),1)
    s.blit(layer,(0,0))

def backdrop(s,fighters,cam):
    from player import phase_u
    for f in fighters:
        if f.data.id=='naruto_kid' and f.state=='attack' and f.move and spec(f.move.slot)[1]=='cinematic':
            backdrop_frame(s,phase_u(f.move,f.move_f),f.move_f)

def impact(s,x,y,age,life,heavy,direction,style='clone',final=False):
    q=min(1,age/max(.001,life));a=round(255*(1-q));layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    blue=style in ('rasengan','cinematic') and not final; color=(66,182,255) if blue else (255,138,38);r=(26 if blue else 19)*(1+q*.35)
    for i in range(12):
        ang=i*math.tau/12+q*.8;rr=r*(.75+(i%3)*.25)
        line(layer,(*color,a),(x+math.cos(ang)*4,y+math.sin(ang)*4),(x+math.cos(ang)*rr,y+math.sin(ang)*rr),3 if blue else 2)
        line(layer,(241,253,255,a),(x,y),(x+math.cos(ang)*rr*.8,y+math.sin(ang)*rr*.8),1)
    circle(layer,(*color,round(a*.6)),(x,y),r*.46);circle(layer,(255,255,255,a),(x,y),r*.27)
    if final:
        for i in range(3):ellipse(layer,(245,250,255,a),(x+direction*i*14,y),8+q*12,27+q*14,2)
    s.blit(layer,(0,0))

def charge(s,f,cam,t):
    if f.data.id!='naruto_kid' or not getattr(f,'ki_charging',False):return
    from settings import GROUND_Y
    x=f.x-cam;y=GROUND_Y-f.alt;layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    for i in range(12):
        a=i*2.399+t*7;xx=x+math.cos(a)*(18+i%3*5);yy=y-8-(i*11+t*110)%65
        pygame.draw.polygon(layer,(39,120,255,115),[(round(xx-4),round(yy+14)),(round(xx+6),round(yy+5)),(round(xx+3),round(yy-10)),(round(xx-1),round(yy-2))])
        line(layer,(190,243,255,170),(xx,yy+6),(xx+2,yy-7),2)
    for i in range(3):ellipse(layer,(139,225,255,155-i*40),(x,y-4),25+i*8,5+i*2,2)
    for side in (-1,1):
        for i in range(4):
            q=(t*2+i*.25)%1;circle(layer,(237,250,255,round(190*(1-q))),(x+side*(14+q*36),y-3-q*4),5+q*8)
    s.blit(layer,(0,0))

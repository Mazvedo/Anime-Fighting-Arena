"""Original Pain VFX: layered translucent pressure, violet chakra and summons."""
import math
import random
import pygame
from settings import GROUND_Y

TAU=math.tau
PURPLE=(142,25,242)

def pt(x,y): return int(x),int(y)
def circ(s,c,x,y,r,w=0):
    r=max(1,int(r));pygame.draw.circle(s,c,pt(x,y),r,min(r,max(0,int(w))))
def ell(s,c,x,y,rx,ry,w=0):
    pygame.draw.ellipse(s,c,(int(x-rx),int(y-ry),max(1,int(rx*2)),max(1,int(ry*2))),max(0,int(w)))
def line(s,c,a,b,w=1):pygame.draw.line(s,c,pt(*a),pt(*b),max(1,int(w)))
def poly(s,c,pts):pygame.draw.polygon(s,c,[pt(*p) for p in pts])
def layer(s):return pygame.Surface(s.get_size(),pygame.SRCALPHA)
def clamp(x):return max(0.,min(1.,x))
def opacity(c,a):return (*c,max(0,min(255,int(a))))

def glow(s,x,y,r,c,a=115):
    # Soft edge via nested alpha bands, not a solid colored ball.
    for i in range(9,0,-1):
        circ(s,opacity(c,a*(1-i/10)**1.5),x,y,r*i/9)

def arc(s,c,x,y,r,start,length,w=1,flatten=1):
    pp=[pt(x+math.cos(start+length*j/26)*r,y+math.sin(start+length*j/26)*r*flatten) for j in range(27)]
    pygame.draw.lines(s,c,False,pp,max(1,int(w)))

def star(s,x,y,r,t,c=(255,248,222)):
    pts=[]
    for j in range(16):
        a=j*TAU/16+t*.16;rr=r*(1 if j%2==0 else .17)
        pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
    poly(s,c,pts)

def dust(s,x,y,r,t,a=150):
    rng=random.Random(41)
    for i in range(15):
        dx=rng.uniform(-1,1);dy=rng.uniform(0,1);rr=rng.uniform(.09,.23)*r
        xx=x+dx*r;yy=y-dy*r*.25-math.sin(t*.09+i)*5
        circ(s,(116,101,91,int(a*.65)),xx,yy,rr+3)
        circ(s,(215,203,183,int(a)),xx,yy-2,rr)

def aura(s,x,y,t,power=1.):
    glow(s,x,y-48,52*power,(101,0,201),120)
    for i in range(8):
        u=(i*.171+t*.031)%1; xx=x+math.sin(i*2.1+t*.12)*22*power
        yy=y-u*100;rr=(7+10*math.sin(u*math.pi))*power
        poly(s,(112,0,224,int(180*(1-u))),[(xx-rr,yy+12),(xx-rr*.6,yy-12),(xx+math.sin(t*.3+i)*10,yy-rr*2.8),(xx+rr*.7,yy-2),(xx+rr,yy+12)])
        poly(s,(219,21,255,int(195*(1-u))),[(xx-rr*.42,yy+10),(xx-rr*.25,yy-6),(xx+2,yy-rr*1.7),(xx+rr*.38,yy+8)])
    ell(s,(110,0,225,130),x,y,37*power,7);ell(s,(238,83,255,205),x,y,24*power,4,2)
    for i in range(10):
        yy=y-(t*3+i*13)%106;xx=x+math.sin(i*2.4+t*.07)*30*power
        line(s,(243,135,255,185),(xx,yy),(xx+2,yy-4),1)

def pressure(s,x,y,r,t,fade):
    # Clear bubble, rippling white shell and refracted streaks.
    circ(s,(203,222,242,int(29*fade)),x,y,r)
    for i in range(4):
        rr=r-i*2.4
        if rr>2:circ(s,(226,239,253,int((170-i*24)*fade)),x,y,rr,2)
    for i in range(8):
        a=i*TAU/8+t*.09;arc(s,(255,255,255,int(230*fade)),x,y,r*.91,a,.48,2)
        p=(x+math.cos(a)*r*.55,y+math.sin(a)*r*.55)
        q=(x+math.cos(a+.12)*r*1.15,y+math.sin(a+.12)*r*1.15)
        line(s,(238,250,255,int(150*fade)),p,q,1)
    ell(s,(255,255,255,int(125*fade)),x,y+r*.67,r*.65,r*.16,2)

def orb(s,x,y,r,t,fade=1.):
    glow(s,x,y,r*1.6,(132,0,255),160*fade)
    circ(s,(47,4,84,int(230*fade)),x,y,r)
    for i in range(12):
        a=i*TAU/12+t*.09;arc(s,(167,29,255,int(205*fade)),x,y,r*.95,a,.35,3)
        line(s,(211,86,255,int(155*fade)),(x+math.cos(a)*r*.62,y+math.sin(a)*r*.62),(x+math.cos(a+.07)*r,y+math.sin(a+.07)*r),1)
    circ(s,(225,123,255,int(235*fade)),x,y,r,2)
    for i in range(3):arc(s,(240,163,255,int(190*fade)),x,y,r*(.28+i*.18),t*.11+i,1.5,1)

def eye(s,x,y,r,t):
    glow(s,x,y,r*2,(167,0,255),175)
    poly(s,(175,39,255),[(x-r*1.55,y),(x-r*.65,y-r*.72),(x+r*.65,y-r*.72),(x+r*1.55,y),(x+r*.55,y+r*.67),(x-r*.55,y+r*.67)])
    circ(s,(250,218,255),x,y,r*.72)
    for rr in (.59,.40,.21):circ(s,(134,32,220),x,y,r*rr,2)
    circ(s,(71,10,102),x,y,r*.10)

def king(s,x,y,t,vis=1.):
    # Naraka Path apparition: white mask, dark facial plates, red hood,
    # horn-like side extensions and violet smoke. Coordinates follow the owner.
    v=clamp(vis);g=layer(s);b=y+36*(1-v)
    def p(dx,dy):return x+dx,b+dy
    def pp(c,pts):poly(g,c,[p(*q) for q in pts])
    ell(g,(79,18,44),x,b-88,104,111)
    ell(g,(138,35,67),x,b-88,96,104)
    for sign in (-1,1):
        pp((85,26,45),[(sign*82,-43),(sign*48,-145),(sign*35,-187),(sign*86,-153),(sign*104,-93)])
        pp((214,208,179),[(sign*18,-105),(sign*42,-153),(sign*72,-218),(sign*83,-216),(sign*64,-166),(sign*48,-91)])
        pp((100,98,96),[(sign*38,-130),(sign*72,-212),(sign*70,-180),(sign*53,-124)])
    pp((34,31,42),[(-45,-169),(-32,-200),(0,-212),(33,-200),(45,-169),(31,-149),(-31,-149)])
    pp((233,225,195),[(-40,-163),(-24,-178),(0,-161),(24,-178),(40,-163),(51,-120),(35,-73),(0,-50),(-35,-73),(-51,-120)])
    pp((101,92,100),[(-40,-159),(-20,-147),(-10,-121),(-34,-99),(-47,-121)])
    pp((39,29,48),[(40,-159),(20,-147),(10,-121),(34,-99),(47,-121)])
    for sign in (-1,1):
        pp((22,19,29),[(sign*7,-143),(sign*37,-159),(sign*31,-137),(sign*14,-128)])
        line(g,(230,211,162),p(sign*12,-141),p(sign*31,-148),2)
    pp((44,36,46),[(-8,-133),(0,-151),(9,-133),(3,-117),(-4,-117)])
    ell(g,(30,22,37),x,b-91,28,29);ell(g,(187,182,170),x,b-94,24,23,3)
    for i in range(-3,4):line(g,(224,218,193),p(i*6,-111),p(i*6,-103),4)
    line(g,(205,188,101),p(-11,-193),p(11,-193),3);line(g,(205,188,101),p(0,-200),p(0,-180),3);line(g,(205,188,101),p(-9,-181),p(9,-181),3)
    for i in range(18):
        a=i*2.399;xx=x+math.cos(a)*99;yy=b-10-abs(math.sin(a+t*.055))*24
        glow(g,xx,yy,18+5*math.sin(i+t*.12),(166,8,255),135)
        ell(g,(179,42,245,85),xx,yy,20,8)
    g.set_alpha(int(255*v));s.blit(g,(0,0))

def rocks(s,x,y,r,t,u,white=False):
    rng=random.Random(702)
    for i in range(25):
        a=rng.uniform(0,TAU);rr=rng.uniform(.32,1.3)*r;sz=rng.uniform(4,16)
        if white:rr*=.5+u*2.8
        else:rr*=max(.25,1.35-u)
        xx=x+math.cos(a+t*.008)*rr;yy=y+math.sin(a+t*.008)*rr
        points=[(xx+math.cos(a+j*TAU/6)*sz*(.7+rng.random()*.5),yy+math.sin(a+j*TAU/6)*sz) for j in range(6)]
        poly(s,(64,61,67),points);poly(s,(132,125,121),[points[0],points[1],points[2],(xx,yy)])

def style(p):
    n=p.data.name
    if n=='Gedo Statue Descent':return 'king'
    if getattr(p.data,'chibaku_tensei',False):return 'shared_chibaku'
    if 'Receiver' in n:return 'rod'
    if 'Bansho' in n:return 'pull'
    if 'Shinra' in n:return 'push'
    if 'Crush' in n:return 'crush'
    return 'orb'

def projectile(s,p,cam,t):
    if getattr(p.owner.data,'id','')!='pain' or getattr(p.data,'chibaku_tensei',False):return False
    a=p.age;u=clamp(a/max(1,p.data.lifetime));fade=clamp(min(1,(a+2)/5,p.life/7));x=p.x-cam;y=p.y;ox=p.owner.x-cam;oy=GROUND_Y-p.owner.alt-53;d=p.facing
    g=layer(s);kind=style(p)
    if kind=='rod':
        length=p.data.size[0]*.9
        line(g,(31,24,42,80),(x-d*(length+24),y),(x+d*length*.5,y),5)
        poly(g,(19,17,28),[(x-d*length/2,y-3),(x+d*length/2,y-3),(x+d*(length/2+6),y),(x+d*length/2,y+3),(x-d*length/2,y+3)])
        line(g,(161,141,180),(x-d*length/2,y-2),(x+d*length/2,y-2),1)
        for i in range(3):line(g,(155,85,242,100),(x-d*(length+i*9),y+i*4-4),(x-d*8,y+i*4-4),1)
    elif kind in ('push','crush'):
        r=p.data.size[0]*.53*(.25+.75*clamp(a/8));pressure(g,x,y,r,a,fade)
        if kind=='crush':
            for j in range(3):pressure(g,x,y,r*(.55+j*.19),a+j*3,fade*.6)
        dust(g,x,GROUND_Y-2,r,a,95*fade)
    elif kind=='pull':
        r=p.data.size[0]*.48;orb(g,x,y,r,a,fade)
        for j in range(12):
            angle=j*TAU/12+a*.10;rr=r*(1.35+.35*((j+a*.05)%1));arc(g,(194,104,255,int(180*fade)),x,y,rr,angle,.36,2)
        line(g,(196,82,255,130),(ox,oy),(x,y),1)
    elif kind=='orb':orb(g,x,y,p.data.size[0]*.46,a,fade)
    elif kind=='king':
        # The apparition itself is in the rear layer. A fiery hit is in front.
        r=18+65*clamp(a/13);glow(g,x,y,r,(242,84,15),165*fade)
        star(g,x,y,r,a,(255,172,44,190));star(g,x,y,r*.55,a,(255,249,210,235));dust(g,x,GROUND_Y-4,r,a,125*fade)
    elif kind=='rock':
        r=p.data.size[0]*.46
        if u<.26:orb(g,x,y,11+a*.2,a,fade)
        else:
            circ(g,(52,47,48),x,y,r);circ(g,(104,98,92),x,y,r*.87)
        rocks(g,x,y,r,a,u)
        if p.life<13:star(g,x,y,r*1.5,a,(255,249,233,220))
    elif kind=='final':
        w,h=s.get_size()
        if u<.35:
            glow(g,ox,oy-68,130,(238,219,255),200);pressure(g,ox,oy-68,30+u*140,a,.75)
        else:
            # Broad whiteout with a purple border, shattered terrain silhouettes.
            q=clamp((u-.35)/.09)*clamp((1-u)/.13)
            g.fill((249,247,255,int(222*q)))
            rocks(g,w/2,h*.55,180,a,(u-.35)/.65,True)
            for i in range(6):
                yy=(i*73+a*7)%h;line(g,(225,207,255,int(150*q)),(0,yy),(w,yy+13),2)
    s.blit(g,(0,0));return True

def backdrop(s,fighters,projectiles,cam):
    for f in fighters:
        if f.data.id!='pain':continue
        m=f.move if f.state=='attack' else None
        ps=[p for p in projectiles if p.owner is f]
        final=False  # Chibaku usa o renderizador compartilhado, sem bordas roxas.
        summoning=bool(m and m.slot in ('f_ult','sk_ult','air_sk_ult'))
        if final or summoning:
            w,h=s.get_size();g=layer(s);g.fill((15,1,34,155 if final else 100))
            for i in range(13,0,-1):pygame.draw.rect(g,(100+i*8,12,218,30+i*8),(i,i,max(1,w-i*2),max(1,h-i*2)),2)
            if final:
                t=f.move_f if m else max((p.age for p in ps),default=0)
                eye(g,w*.43,66,15,t);eye(g,w*.57,66,15,t)
                for i in range(7):line(g,(134,22,237,90),(0,(i*45+t*4)%h),(w,(i*45+t*4)%h),1)
            s.blit(g,(0,0))
        if summoning or any(style(p)=='king' for p in ps):
            a=f.move_f if summoning else max((p.age for p in ps if style(p)=='king'),default=0)
            v=clamp((a+1)/9)
            if summoning:v*=clamp((m.total-a)/8)
            king(s,f.x-cam-f.facing*55,GROUND_Y,a,v)

def fighter_layer(s,f,frame,cam,gy):
    if f.data.id!='pain':return False
    x=f.x-cam;y=GROUND_Y-f.alt;t=f.t;m=f.move if f.state=='attack' else None;g=layer(s)
    if m and not getattr(m.projectile,'chibaku_tensei',False) and (m.slot in ('sp','sk','ult','f_sp','f_sk','f_ult','cr_sp','cr_sk','cr_ult','air_sp','air_sk','air_ult','sk_ult','sp_ult','air_sk_ult','air_sp_ult')) and f.move_f<=m.startup:
        a=f.move_f
        if m.slot in ('sp_ult','air_sp_ult','f_ult','sk_ult','air_sk_ult','cr_sk'):aura(g,x,y,a,1.)
        else:glow(g,x+f.facing*22,y-51,22,(161,14,248),150);orb(g,x+f.facing*23,y-51,5+7*clamp(a/max(1,m.startup)),a,.8)
    if getattr(f,'ai_charging_ki',False):aura(g,x,y,t)
    if m and m.slot in ('hv','f_hv','air_hv','air_d_hv') and m.startup<=f.move_f<m.startup+m.active:
        for i in range(3):
            yy=y-40+i*8;line(g,(161,66,249,140),(x-f.facing*(28+i*12),yy),(x+f.facing*13,yy-4),2)
    s.blit(g,(0,0));s.blit(frame,(int(x)-frame.get_width()//2,int(y)-gy));return True

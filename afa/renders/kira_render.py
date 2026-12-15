"""Procedural Kira / Killer Queen sprites and supernatural arcade VFX."""
import math
import pygame
from renders import jojo_gojo_style as gs
from stand_motion import position
OUT=(24,16,30)

def burst(s,x,y,phase,strength=1.,large=False):
    r=(36 if large else 20)*(.8+.2*math.sin(phase*2))*strength
    for col,f in (((183,45,219,100),1.3),((229,63,37,210),1),((255,143,35,240),.75),((255,235,130,245),.5),((255,255,243,255),.24)):
        pts=[]
        for i in range(24):
            a=i*math.tau/24+phase*.13; rr=r*f*(.95 if i%2==0 else .35)
            pts.append((round(x+math.cos(a)*rr),round(y+math.sin(a)*rr)))
        pygame.draw.polygon(s,col,pts)
    pygame.draw.circle(s,(255,223,148,150),(round(x),round(y)),max(1,round(r*1.08)),1)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA);B=rig.get('scale',1.04);dx=anchor[0];dy=anchor[1]-extent(J)*B if pose.get('ground',True) else anchor[1]-36
    def T(p):return round((dx+p[0]*B)*scale),round((dy+p[1]*B)*scale)
    def off(p,x,y):return p[0]+x,p[1]+y
    def P(p,pts,c,edge=True):gs.polygon(s,[T(off(p,*v)) for v in pts],c,edge,scale)
    def poly(pts,c,edge=True):gs.polygon(s,[T(v) for v in pts],c,edge,scale)
    def L(a,b,c,w=1):pygame.draw.line(s,c,T(a),T(b),max(1,round(w*scale)))
    def D(p,r,c,w=0):gs.disc(s,T(p),max(1,round(r*B*scale)),c,max(1,round(w*scale)) if w else 0)
    def limb(a,b,wa,wb,c,hi):gs.limb(s,T,a,b,wa,wb,c,hi,scale)
    hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];u=pose.get('kira_u',0.);k=pose.get('kira_style','idle');pow=pose.get('kira_power',0.);active=pose.get('kira_active',False);ph=pose.get('kira_phase',0.);pulse=pose.get('kira_pulse',.5)
    pink=(197,127,220);hi=(227,170,242);dark=(110,61,142);skin=(239,201,169);gold=(225,193,88);shirt=(50,166,193);tie=(46,35,77)
    # Stand body behind user at rest and in front during the attack.
    sx,sy=position(pose,-33,43,-6,-8);sp=off(hip,sx,sy);sc=off(sp,0,-25);hh=off(sc,1,-14);sf=off(sc,9,0);sb=off(sc,-9,0)
    white=(222,185,213);light=(250,229,243);shadow=(143,99,139);purple=(49,25,63);purplehi=(91,55,113)
    if pow>0:
        a=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        for i in range(13):
            xx,yy=T(off(sp,(i-6)*4,27));r=(32+12*math.sin(i*2.3+ph*.21))*pow*scale
            pygame.draw.polygon(a,(160,29,245,round(105*pow)),[(xx-5,yy),(xx-8,yy-r*.5),(xx,yy-r),(xx+6,yy-r*.45),(xx+5,yy)])
        s.blit(a,(0,0))
    def queen():
        for i in (-1,1):
            knee=off(sp,i*10,13);foot=off(sp,i*14,29)
            if active and k=='kick' and i==1:knee=off(sp,15,4);foot=off(sp,30,-3)
            limb(off(sp,i*4,0),knee,6,4.5,white,light);limb(knee,foot,4.6,3.6,shadow,light)
            P(knee,[(-4,-3),(3,-4),(4,0),(0,5),(-4,2)],white);P(knee,[(-2,-1),(2,-2),(2,1),(0,3)],light,False)
            P(foot,[(-4,-5),(3,-5),(5,0),(8,3),(6,6),(-4,5)],purple);D(off(foot,0,-2),1.6,gold)
            for v in (.3,.55,.8):
                pt=(knee[0]+(foot[0]-knee[0])*v,knee[1]+(foot[1]-knee[1])*v);L(off(pt,-3,0),off(pt,3,-1),shadow)
        def arm(root,target):
            e=off(root,(target[0]-root[0])*.47,(target[1]-root[1])*.47+2)
            limb(root,e,5.4,4.4,white,light);limb(e,target,4.4,3.5,purple,purplehi)
            for v in (.3,.65):
                p=(e[0]+(target[0]-e[0])*v,e[1]+(target[1]-e[1])*v);D(p,.9,light)
            P(target,[(-4,-3),(3,-4),(6,-1),(4,4),(-3,4)],purple);D(target,2,gold)
        arm(sb,off(sb,-7,14));P(sc,[(-11,-5),(10,-5),(12,4),(6,15),(5,24),(-6,24),(-9,12),(-12,3)],white)
        P(sc,[(-9,-3),(-2,-4),(-1,3),(-6,8),(-10,4)],light);P(sc,[(1,-4),(8,-3),(10,4),(4,8),(1,4)],light)
        for yy in (9,14,19):
            P(off(sc,0,yy),[(-5,-2),(-1,-2),(0,2),(-4,2)],light,False);P(off(sc,1,yy),[(0,-2),(4,-2),(4,2),(0,2)],light,False)
        P(sp,[(-8,-2),(8,-2),(10,7),(1,13),(-10,7)],purple);D(off(sp,1,5),4,gold);D(off(sp,1,5),2,(130,88,50));L(off(sp,-8,-2),off(sp,8,-2),gold,2)
        for r in (sb,sf):
            D(r,5.7,white);D(r,2.3,gold);D(r,1,(120,78,55))
        P(hh,[(-7,-3),(-8,-12),(-2,-8),(4,-9),(8,-13),(9,-3),(8,5),(3,9),(-4,7)],white)
        P(hh,[(-5,-7),(-5,-10),(-1,-7)],purple,False);P(hh,[(5,-7),(8,-10),(8,-6)],purple,False)
        P(hh,[(1,-1),(6,-3),(8,0),(5,2),(2,1)],purple);D(off(hh,5,0),1.2,(221,59,103));L(off(hh,3,5),off(hh,7,4),shadow)
        reach=12+13*pulse; target=off(sf,7,13)
        if active and k in ('jab','cross','rush','burst','rise','slam','lastarc'):target=off(sf,reach,-9 if k=='rise' else 10 if k=='slam' else 1)
        arm(sf,target)
        if active and k=='rush':
            a=pygame.Surface(s.get_size(),pygame.SRCALPHA)
            for i in range(5):
                p=off(sf,12+18*abs(math.sin(ph*.6+i*1.7)),(i-2)*7);xx,yy=T(p)
                pygame.draw.line(a,(221,86,255,155),(xx-20,yy),(xx+3,yy),max(1,round(3*scale)));pygame.draw.circle(a,(247,217,242,185),(xx,yy),max(2,round(4*scale)))
            s.blit(a,(0,0))
    if sx<0:queen()
    for key in ('b','f'):
        knee,ankle,foot=J['k'+key],J['a'+key],J['toe'+key]
        limb(J['hj'+key],knee,5.5,4.5,pink,hi);limb(knee,ankle,4.8,3.7,dark if key=='b' else pink,hi);P(foot,[(-5,-3),(4,-4),(8,0),(8,4),(-5,4)],(135,90,46));L(off(foot,0,1),off(foot,5,0),gold)
    # suit jacket, lapels and patterned tie
    poly([off(sh,-9,-4),off(sh,9,-4),off(hip,9,15),off(hip,0,13),off(hip,-11,15)],pink)
    poly([off(ch,-5,-5),off(ch,6,-5),off(hip,4,0),off(hip,-4,0)],shirt)
    for xx in (-3,0,3):L(off(ch,xx,-4),off(hip,xx,0),(116,221,234))
    poly([off(ch,0,-4),off(ch,3,-2),off(hip,2,1),off(hip,-2,-2)],tie)
    for yy in (0,6,12):D(off(ch,1,yy),1,gold)
    P(sh,[(-9,-4),(-4,-7),(0,0),(-5,6),(-2,12),(-8,8)],hi);P(sh,[(8,-4),(4,-7),(1,0),(5,6),(3,14),(9,7)],dark)
    for yy in (4,9):D(off(hip,3,yy),.8,gold)
    for key in ('b','f'):
        root=off(sh,-5 if key=='b' else 5,0);e=J['e'+key];hand=J['h'+key];limb(root,e,4.7,3.8,pink,hi);limb(e,hand,3.8,3.2,pink,hi);P(hand,[(-3,-3),(3,-3),(4,1),(1,4),(-3,3)],skin)
    P(h,[(-7,-7),(2,-8),(7,-5),(8,0),(6,6),(2,9),(-4,7),(-7,2)],skin);P(h,[(1,-5),(6,-3),(6,4),(2,7),(-1,3)],(255,225,192),False)
    # Lower crown and hairline, preserving the original face and eye.
    hh_kira=off(h,0,2)
    blond=(198,164,74); blond_light=(249,225,139); blond_mid=(225,192,99); blond_dark=(129,101,45)
    P(hh_kira,[(-8,2),(-10,-2),(-11,-7),(-10,-11),(-7,-14),(-3,-16),(1,-16),(4,-15),(7,-13),(9,-10),(10,-7),(9,-4),(7,-3),(6,-6),(4,-8),(2,-8),(0,-6),(-2,-4),(-4,-5),(-6,-3),(-7,1)],blond)
    # Left/back sweep, each lock stays within the hair silhouette.
    P(hh_kira,[(-9,-7),(-8,-11),(-5,-14),(-2,-15),(1,-15),(-3,-12),(-6,-10),(-8,-6)],blond_light,False)
    P(hh_kira,[(-9,-3),(-8,-7),(-5,-10),(-1,-12),(3,-14),(1,-11),(-2,-9),(-5,-7),(-7,-4),(-8,0)],blond_mid,False)
    P(hh_kira,[(-7,-4),(-5,-8),(-2,-10),(2,-12),(4,-13),(3,-10),(0,-8),(-3,-6),(-5,-5)],blond_light,False)
    # Side part and shorter right sweep over the temple.
    P(hh_kira,[(3,-14),(5,-13),(7,-11),(9,-8),(9,-5),(7,-6),(5,-9),(3,-10)],blond_mid,False)
    P(hh_kira,[(5,-12),(7,-11),(9,-8),(9,-7),(7,-8),(5,-10)],blond_light,False)
    # Curved ridges (segmented pixel lines) rather than straight spikes.
    for lock in (
        [(-9,-7),(-7,-11),(-4,-13),(-1,-14)],
        [(-8,-3),(-7,-7),(-4,-10),(0,-12),(3,-14)],
        [(-5,-5),(-3,-8),(0,-10),(3,-12)],
        [(3,-13),(4,-10),(6,-8),(8,-5)],
        [(5,-14),(7,-12),(9,-9)],
    ):
        for a,b in zip(lock,lock[1:]):L(off(hh_kira,*a),off(hh_kira,*b),blond_dark)
    # Neat front wave and a small curled temple lock, clear of the eye.
    P(hh_kira,[(-4,-5),(-2,-8),(0,-10),(3,-10),(5,-8),(6,-5),(4,-6),(2,-7),(0,-6),(-2,-4),(-4,-3)],blond_mid,False)
    L(off(hh_kira,-3,-5),off(hh_kira,0,-8),blond_light)
    L(off(hh_kira,0,-8),off(hh_kira,3,-9),blond_light)
    L(off(hh_kira,3,-9),off(hh_kira,5,-7),blond_light)
    # Two swept frontal locks curve down towards the temples, with a small
    # central opening above the brow. Keep the eye pixels unobstructed.
    P(h,[(-5,-6),(-3,-8),(0,-9),(2,-8),(1,-6),(-2,-5),(-4,-3),(-5,-1),(-7,-2),(-6,-4)],blond)
    P(h,[(-5,-5),(-3,-7),(0,-8),(1,-7),(-2,-6),(-4,-4),(-5,-2)],blond_light,False)
    L(off(h,-5,-2),off(h,-4,-4),blond_dark)
    P(h,[(2,-8),(5,-8),(8,-6),(9,-3),(9,-1),(8,1),(7,0),(8,-2),(7,-4),(5,-5),(3,-5)],blond)
    P(h,[(3,-7),(5,-7),(7,-6),(8,-4),(8,-2),(7,-4),(5,-5)],blond_light,False)
    L(off(h,2,-1),off(h,7,-2),OUT);P(h,[(2,0),(6,-1),(7,1),(3,2)],(245,240,233),False);D(off(h,5,0),.8,(79,127,153));L(off(h,3,5),off(h,6,4),(135,82,74))
    if sx>=0:queen()
    if active and k in ('jab','cross','kick','rise','rush'):
        a=pygame.Surface(s.get_size(),pygame.SRCALPHA);x,y=T(off(sp,36,-4 if k=='kick' else -33 if k=='rise' else -23));burst(a,x,y,ph,scale*(.32+.22*pulse),False);s.blit(a,(0,0))
    if active and k in ('burst','lastarc','slam'):
        a=pygame.Surface(s.get_size(),pygame.SRCALPHA);x,y=T(off(sp,28,-20));burst(a,x,y,ph,scale*(.75+.25*pulse),k=='lastarc');s.blit(a,(0,0))
    if active and k=='orb':
        a=pygame.Surface(s.get_size(),pygame.SRCALPHA);orb(a,*T(off(sp,30,10)),ph,scale);s.blit(a,(0,0))
    return s

def orb(s,x,y,t,scale=1):
    r=max(4,round(12*scale));x,y=round(x),round(y)
    pygame.draw.circle(s,(190,45,255,85),(x,y),r+5);pygame.draw.circle(s,(47,35,90),(x,y),r);pygame.draw.circle(s,(175,123,219),(x,y),r,2)
    for i in (-1,1):pygame.draw.circle(s,(255,67,122),(x+i*r//3,y-2),max(1,r//5))
    pygame.draw.circle(s,(242,222,250),(x,y+3),max(1,r//4),1)
def projectile(s,p,cam,t):
    if getattr(getattr(p.owner,'data',None),'id','')!='kira':return False
    a=pygame.Surface(s.get_size(),pygame.SRCALPHA);orb(a,p.x-cam,p.y,t);s.blit(a,(0,0));return True

def impact(s,x,y,age,life,heavy,direction):
    a=pygame.Surface(s.get_size(),pygame.SRCALPHA);q=min(1.,age/max(.001,life));burst(a,x,y,q*6,max(.05,1-q),heavy);s.blit(a,(0,0))

def backdrop(s,fighters,cam):
    for f in fighters:
        if f.data.id!='kira' or f.state!='attack' or not f.move or f.move.cost<75:continue
        frame=f.move_f-f.move.startup;w,h=s.get_size();a=pygame.Surface((w,h),pygame.SRCALPHA)
        last='Last Arc' in f.move.name and frame>=f.move.active-6
        a.fill((184,15,35,120) if last else (65,9,103,85));s.blit(a,(0,0))

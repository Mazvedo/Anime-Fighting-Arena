"""Native pixel-art renderer for Giorno and Gold Experience. No external assets."""
import math
import pygame
from renders import jojo_gojo_style as gs
from stand_motion import position
OUT=(19,17,27)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
    B=rig.get('scale',1.08); dx=anchor[0]; dy=anchor[1]-extent(J)*B if pose['ground'] else anchor[1]-36
    def T(p):return (round((dx+p[0]*B)*scale),round((dy+p[1]*B)*scale))
    def off(p,x,y):return (p[0]+x,p[1]+y)
    def poly(pts,c,edge=True):
        gs.polygon(s,[T(v) for v in pts],c,edge,scale)
    def P(p,coords,c,edge=True):poly([off(p,*v) for v in coords],c,edge)
    def line(a,b,c,w=1):pygame.draw.line(s,c,T(a),T(b),max(1,round(w*scale)))
    def limb(a,b,wa,wb,c,hi):
        gs.limb(s,T,a,b,wa,wb,c,hi,scale)
    def disc(p,r,c,w=0):gs.disc(s,T(p),max(1,round(r*B*scale)),c,max(1,round(w*scale)) if w else 0)
    h,ch,sh,hip=J['head'],J['chest'],J['sh'],J['hip']
    phase=float(pose.get('ora_phase',0.)); form=rig.get('giorno_form',0)
    coat=(148,58,151); lit=(203,102,189); shadow=(70,27,89); gold=(232,175,47); skin=(232,187,155); skinhi=(255,218,184)
    # Tailored purple suit, narrow trousers and gold trim.
    flow=max(-8,min(10,float(pose.get('lean',0))*.34));hem=hip[1]+9
    poly([off(sh,-8,-3),off(ch,-10,3),(hip[0]-12-flow,hem+3),(hip[0]-3,hem+2),off(hip,5,0)],shadow)
    for k in ('b','f'):
        a,b=J['k'+k],J['a'+k];limb(J['hj'+k],a,5.3,4.4,coat,shadow if k=='b' else lit);limb(a,b,4.3,3.3,coat,lit)
        P(b,[(-4,-3),(3,-3),(7,1),(7,4),(-4,4)],(63,25,76));line(off(b,-2,2),off(b,5,2),(138,68,147))
    poly([off(sh,-9,-4),off(sh,9,-4),off(hip,7,1),off(hip,-7,1)],coat)
    poly([off(sh,-8,-3),off(ch,-4,-1),off(hip,-4,1),off(hip,-7,1)],lit,False)
    P(sh,[(-8,-5),(-5,-10),(-1,-4),(-4,1)],gold);P(sh,[(4,-10),(8,-6),(6,1),(2,-4)],gold)
    # Heart-shaped opening, gold edge and ladybug badges.
    P(ch,[(-7,-4),(-4,-6),(-1,-4),(2,-6),(6,-5),(8,-2),(6,3),(1,9),(-5,4)],gold)
    P(ch,[(-5,-3),(-3,-4),(0,-2),(3,-4),(5,-3),(5,1),(1,6),(-4,2)],skin,False)
    line(off(ch,1,9),off(hip,1,-1),gold)
    for q in (off(ch,-7,4),off(ch,7,4),off(hip,1,0)):
        disc(q,3.2,gold);disc(q,2.5,(50,102,171));disc(off(q,-1,-1),.8,OUT);disc(off(q,1,1),.8,OUT);line(off(q,0,-2),off(q,0,2),OUT)
    for key,shoff,hh,c1,c2 in (('b',-4,J['hb'],shadow,coat),('f',5,J['hf'],coat,lit)):
        e=J['e'+key];root=off(sh,shoff,0);limb(root,e,4.4,3.8,c1,c2);limb(e,hh,3.7,3.1,c1,c2);line(off(hh,-2,-3),off(hh,2,-3),gold,2);P(hh,[(-3,-3),(3,-3),(4,1),(1,4),(-3,3)],skin)
    # Braided ponytail behind the neck; one visible eye in profile.
    for i in range(5):
        q=off(h,-9-i*1.3,1+i*3);P(q,[(-3,-2),(1,-3),(3,0),(1,3),(-3,2)],(190,126,32));line(off(q,-2,-1),off(q,1,1),(255,220,103))
    P(h,[(-6,-7),(3,-8),(7,-5),(7,-1),(7,3),(7,6),(3,9),(-4,7),(-7,2)],skin)
    P(h,[(0,-5),(5,-4),(5,0),(6,2),(5,6),(2,8),(-1,4)],skinhi,False)
    # Three distinctive golden curls with dark centers; swept hair and crown.
    P(h,[(-8,2),(-11,-5),(-10,-13),(-6,-16),(-3,-14),(0,-19),(3,-15),(7,-18),(8,-13),(12,-15),(12,-8),(8,-4),(2,-4),(-4,-4),(-6,2)],(222,164,43))
    P(h,[(-9,-10),(-5,-14),(-3,-11),(0,-17),(3,-12),(7,-15),(9,-10),(4,-8),(-4,-7)],(255,222,100),False)
    for ox,oy,r in [(-5,-7,3),(1,-8,3.5),(7,-7,3.2)]:
        q=off(h,ox,oy);disc(q,r,(124,79,25));disc(q,r-0.8,(247,196,58));disc(off(q,.4,.3),1.2,(111,69,28));line(off(q,-1,-2),off(q,1,-2),(255,242,155))
    P(h,[(-8,-2),(-5,-3),(-4,1),(-6,4),(-8,3)],skin);disc(off(h,-6,4),.8,(69,130,192))
    line(off(h,2,-1),off(h,7,-2),OUT,2);P(h,[(2,0),(6,-1),(7,1),(3,2)],(250,244,232),False);disc(off(h,5,0),1,(50,135,103));line(off(h,3,5),off(h,7,4),(113,64,65))
    # Stand is always present, even in guard, intro and victory.
    rush=bool(pose.get('ora_barrage')); kick=bool(pose.get('sp_kick')); punch=bool(pose.get('sp_punch'))
    combo=pose.get('combo_visual','')
    if combo and not (rush or kick or punch):
        kick=combo in ('standkick','kick','sweep','highkick','backkick','knee');punch=not kick
    ext=float(pose.get('sp_ext',16 if punch else 0)); ke=float(pose.get('sp_kick_ext',16 if kick else 0)); finger=float(pose.get('star_finger_len',0))
    # Continuous travel: same path on startup and recovery, independent of punch flags.
    front=min(39.0, (canvas[0]/2-28)/B-max(0,ext*.5+finger*.35))
    sx,sy=position(pose,-34.0,front,float(pose.get('sp_hover_y',-17)))
    sp=off(hip,sx,sy); chest=off(sp,3,-23); head=off(chest,2,-11); sf=off(chest,9,1); sb=off(chest,-8,1)
    pink=(215,173,57) if not form else (242,215,108);phi=(255,233,132) if not form else (255,249,189);deep=(103,76,30);navy=(176,119,35) if not form else (167,143,61);sg=(133,68,182);sg2=(218,157,246);cloth=(160,102,43)
    # Segmented gold armour with purple knee guards.
    for k in (-1,1):
        knee=off(sp,k*10,10 if k<0 else 7);foot=off(sp,k*13 if k<0 else 7,23)
        if k==1 and kick:knee=off(sp,13+ke*.4,1);foot=off(sp,23+ke*.75,-5)
        limb(off(sp,k*4,1),knee,5.3,4.1,pink,deep if k<0 else phi);limb(knee,foot,4.3,3.4,pink,phi)
        disc(knee,3.2,sg);disc(off(knee,-.7,-.9),1.5,sg2);P(foot,[(-4,-4),(3,-4),(7,0),(5,4),(-3,4)],pink)
        if form:
            for i in range(3):line(off(knee,-2,4+i*4),off(knee,2,4+i*4),(205,93,28),2)
    eb=off(sb,-5,10);hb=off(sb,5,14);limb(sb,eb,4.6,3.7,deep,pink);limb(eb,hb,3.8,3.5,pink,phi)
    P(chest,[(-10,-5),(8,-5),(12,3),(8,12),(5,22),(-6,22),(-9,12),(-13,3)],pink)
    P(chest,[(-10,-3),(-2,-4),(-1,5),(-7,8),(-10,3)],phi,False);P(chest,[(1,-4),(8,-4),(10,5),(3,8),(1,4)],phi,False)
    line(off(chest,0,6),off(chest,0,21),deep,2);P(sp,[(-7,-2),(8,-2),(8,3),(-7,3)],sg if form else navy)
    for q in (sb,sf):
        disc(q,5,pink);disc(off(q,0,-1),3,phi)
        if not form:P(q,[(-3,-3),(0,-10),(3,-3)],(210,221,226))
        else:
            for i in range(3):line(off(q,-3+i*3,-2),off(q,-2+i*3,0),(225,102,29),2)
    if form:
        P(off(chest,0,7),[(-5,-1),(0,-8),(5,-1),(4,5),(-4,5)],sg);line(off(chest,0,1),off(chest,2,8),sg2,2)
        for ox,oy in [(-6,-1),(6,-1),(-6,8),(6,8)]:disc(off(chest,ox,oy),2.3,(197,77,25))
        P(head,[(-6,-6),(5,-6),(8,-1),(6,6),(0,9),(-5,6)],pink)
        P(head,[(-9,-1),(-11,-12),(-9,-20),(-5,-9),(-4,-17),(0,-25),(5,-17),(6,-9),(10,-20),(11,-8),(8,0),(4,-3),(-4,-3)],phi)
        for ox,oy,r in [(0,-16,2.8),(-4,-8,2),(4,-8,2)]:disc(off(head,ox,oy),r,(207,86,22))
        P(head,[(-3,-5),(0,-11),(4,-5),(2,0),(-2,0)],sg)
        line(off(head,-4,0),off(head,6,-1),OUT,2);disc(off(head,4,-1),1,(250,94,93));line(off(head,1,5),off(head,5,4),deep)
    else:
        for q in [off(chest,-6,3),off(chest,6,3),off(sp,0,2)]:disc(q,2.8,sg);disc(off(q,-1,-1),1,sg2)
        P(head,[(-6,-6),(5,-6),(8,-1),(6,6),(0,9),(-5,6)],pink)
        P(head,[(-8,-4),(-8,-11),(-4,-15),(4,-15),(9,-10),(8,-3),(5,0),(-5,0)],phi)
        P(head,[(-4,-11),(0,-13),(4,-10),(4,-4),(-4,-4)],pink)
        for ox in (-4,4):line(off(head,ox,-11),off(head,ox+1,-7),deep)
        P(head,[(-6,-3),(7,-3),(6,1),(0,2),(-5,0)],sg);line(off(head,2,-1),off(head,6,-1),phi);line(off(head,1,5),off(head,5,4),deep)
    def fist(root,target):
        e=off(root,(target[0]-root[0])*.52,(target[1]-root[1])*.52+1)
        limb(root,e,5,4.3,pink,phi);limb(e,target,4.3,3.7,navy,deep)
        line(off(e,-1,0),off(e,2,0),sg,1); line(off(e,-1,2),off(e,2,2),sg2,1)
        P(target,[(-3,-4),(3,-4),(6,-1),(5,3),(1,4),(-4,2)],pink);P(target,[(0,-3),(3,-3),(4,0),(0,1)],phi,False);line(off(target,-4,-1),off(target,-4,2),sg,2)
    if rush:
        for j in range(4):
            dd=(j-1.5)*9.4+math.sin(phase*1.7+j)*4
            ln=11+27*abs(math.sin(phase*1.8+j*1.55))
            tx=sp[0]+23+ln
            ty=sp[1]-11+dd
            qf=(tx,ty-2)
            qb=(tx-3,ty+3)
            for root,target in ((sb,qb),(sf,qf)):
                fist(root,target)
                trail_col=(255,190,86,155)
                for k in range(3):
                    a=pygame.Surface(s.get_size(),pygame.SRCALPHA)
                    p1=T((target[0]-(18+k*6),target[1]+k-1)); p2=T((target[0]-2,target[1]+k-1))
                    pygame.draw.line(a,(trail_col[0],trail_col[1],trail_col[2],trail_col[3]-k*35),p1,p2,max(1,round((4-k)*scale)))
                    s.blit(a,(0,0))
    elif finger>0:
        base=off(sf,15,2)
        tip=off(base,finger+15,0)
        fist(sf,base)
        a=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        for yy in (-4,4):
            pygame.draw.line(a,(237,179,46,220),T(off(base,-4,yy)),T(off(tip,0,yy)),7)
            pygame.draw.line(a,(255,244,197,200),T(off(base,-2,yy)),T(off(tip,-2,yy)),3)
        s.blit(a,(0,0))
    elif kick:
        knee=off(sp,13+ke*.35,2);foot=off(sp,24+ke*.74,-5); limb(off(sp,4,1),knee,5.5,4.6,pink,phi); limb(knee,foot,4.8,4.0,navy,pink); P(foot,[(-4,-4),(4,-4),(7,0),(6,4),(-4,4)],navy)
        fist(sb,off(sb,-12,12))
    elif punch:
        tar=off(sf,19+ext,0); fist(sf,tar); fist(sb,off(sb,-8,12))
    else:
        fist(sf,off(sf,6,13)); fist(sb,off(sb,-12,12))
    return s


def fx(s,x,y,d,pose):
    """Arena-local animated effects: gold impacts, green growth, Requiem rings."""
    k=pose.get('g_power',0.);phase=pose.get('g_phase',0.);u=pose.get('g_u',0.);style=pose.get('g_style','punch');form=pose.get('g_form',0)
    if k<=0:return
    active=pose.get('g_active'); cx=x+d*64;cy=y-57
    def ring(center,rx,ry,col,w=2):
        pygame.draw.ellipse(s,col,(round(center[0]-rx),round(center[1]-ry),max(1,round(2*rx)),max(1,round(2*ry))),w)
    def star(px,py,r,col):
        pts=[]
        for i in range(16):
            a=i*math.tau/16+.1; rr=r*(1 if i%2==0 else .19)
            pts.append((px+math.cos(a)*rr,py+math.sin(a)*rr))
        pygame.draw.polygon(s,col,pts)
    gold=(255,177,26); cream=(255,248,190); green=(92,238,116); purple=(184,113,245)
    # Golden aura, fading in and out with the move.
    if style in ('transform','superrush','zero','orbit','garden'):
        for i in range(12):
            xx=x+(i-5.5)*5;h=(30+31*(.5+.5*math.sin(i*1.8+phase*.3)))*k
            pygame.draw.polygon(s,(*gold,round(100*k)),[(xx-7,y-2),(xx-9,y-14),(xx,y-h),(xx+4,y-h*.5),(xx+6,y-2)])
        ring((x,y-2),35+8*k,9,(*cream,round(170*k)),2)
    if style=='transform':
        for i in range(5):
            r=12+i*9+u*25;ring((x,y-58),r,r*.85,(*cream,round(k*(190-i*22))),2)
        # stylized arrow of light, distinct from a physical weapon.
        px=x+d*17;py=y-93
        pygame.draw.polygon(s,(*gold,round(255*k)),[(px,py-14),(px+5,py),(px,py+12),(px-5,py)])
        star(px,py,18*k,(*cream,round(220*k)))
        return
    if not active:return
    if style in ('rush','superrush'):
        for j in range(8 if style=='rush' else 13):
            xx=cx+d*(25+18*math.sin(phase*.7+j*2));yy=cy+(j%7-3)*7
            pygame.draw.line(s,(*gold,round(185*k)),(xx-d*42,yy),(xx,yy),4)
            pygame.draw.line(s,(*cream,round(245*k)),(xx-d*22,yy),(xx+3*d,yy),2)
            star(xx,yy,9+5*math.sin(phase+j),(*cream,round(170*k)))
        star(cx+d*43,cy,35+15*math.sin(phase*.6),(*gold,round(190*k)));star(cx+d*43,cy,17,(*cream,round(240*k)))
    elif style in ('life','garden'):
        # Sprouts, leaves, blossoms and green concentric restoration rings.
        n=7 if style=='garden' else 4
        for j in range(n):
            px=x+d*(30+j*24);h=22+15*math.sin(j*2+phase*.23);py=y-h
            pygame.draw.line(s,(56,159,66,220),(px,y),(px,py),3)
            for side in (-1,1):pygame.draw.polygon(s,(102,235,99,225),[(px,py+8),(px+side*12,py-2),(px+side*12,py+8),(px,py+12)])
            for a in range(5):
                t=a*math.tau/5;pygame.draw.circle(s,(255,231,109,230),(round(px+5*math.cos(t)),round(py+5*math.sin(t))),4)
            pygame.draw.circle(s,(247,158,44,255),(round(px),round(py)),3)
        for j in range(3):ring((cx,y-20),24+j*22+(phase%5),9+j*7,(*green,round((190-j*35)*k)),2)
    elif style in ('zero','orbit'):
        for j in range(5):
            r=20+j*19+phase%12;ring((cx,cy),r,r*.7,(*(purple if j%2 else gold),round((175-j*22)*k)),2)
        for j in range(12):
            a=j*math.tau/12+phase*.055;px=cx+math.cos(a)*75;py=cy+math.sin(a)*45
            star(px,py,6+(j%3)*3,(*cream,round(200*k)))
        if style=='zero':
            ring((x,y-53),32,46,(*cream,round(245*k)),3);ring((x,y-53),40,53,(*purple,round(155*k)),2)
        star(cx,cy,24,(*cream,round(190*k)))
    elif style=='beam':
        for j in range(4):
            yy=cy+(j-1.5)*8;pygame.draw.line(s,(*gold,round(180*k)),(cx,yy),(cx+d*145,yy),5);pygame.draw.line(s,(*cream,round(240*k)),(cx,yy),(cx+d*137,yy),2)
        for j in range(3):ring((cx+d*(25+j*41),cy),10,25,(*cream,180),2)
    elif style in ('pillar','slam','rise'):
        for j in range(4):
            px=cx+d*j*18;h=45+(j%3)*22
            pygame.draw.polygon(s,(*gold,round(190*k)),[(px-12,y),(px-5,y-h*.7),(px+1,y-h),(px+6,y-h*.5),(px+12,y)])
            pygame.draw.polygon(s,(*cream,round(235*k)),[(px-4,y),(px+1,y-h*.8),(px+5,y)])
        star(cx,cy,22,(*cream,round(220*k)))
    elif style=='kick':
        for j in range(3):ring((cx,cy+14),30+j*5,17+j*3,(*gold,round((185-j*35)*k)),2)
        star(cx+d*24,cy+12,19,(*cream,round(220*k)))
    else:
        star(cx,cy,23,(*gold,round(205*k)));star(cx,cy,12,(*cream,round(245*k)))
    for j in range(9):
        a=j*2.4+phase*.1;r=16+j*5;px=cx+math.cos(a)*r;py=cy+math.sin(a)*r*.65
        pygame.draw.line(s,(*cream,round(170*k)),(px,py),(px+d*(3+j%5),py-2),1)


def fighter_layer(s,f,frame,cam,gy):
    if f.data.id!='giorno':return False
    from settings import GROUND_Y
    from characters.giorno import animation
    from player import phase_u
    x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;pos=(round(x-frame.get_width()/2),round(y-gy));m=f.move if f.state=='attack' else None
    if not m:s.blit(frame,pos);return True
    u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m,f.data.rig.get('giorno_form',0));layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if m.cost>=75:
        layer.fill((45,27,5,round(105*min(1,u*7,(1-u)*7))));s.blit(layer,(0,0));layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if p['g_style']=='dash':
        for i in (3,2,1):
            ghost=frame.copy();ghost.set_alpha(round(p['g_power']*(85-i*18)));s.blit(ghost,(pos[0]-d*i*12,pos[1]))
    fx(layer,x,y,d,p);s.blit(layer,(0,0));s.blit(frame,pos)
    return True

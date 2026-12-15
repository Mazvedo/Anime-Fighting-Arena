"""Native pixel-art renderer for Gappy and Soft & Wet. No external assets."""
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
    phase=float(pose.get('ora_phase',0.)); skin=(224,177,139); skinhi=(255,220,184); white=(231,237,246); shade=(142,156,181); blue=(29,103,177); navy=(25,48,82); gold=(233,181,54); green=(40,143,66)
    for k in ('b','f'):
        a,b=J['k'+k],J['a'+k]; limb(J['hj'+k],a,5.4,4.8,shade,white);limb(a,b,4.7,4.5,shade,white)
        line(off(a,-2,0),off(a,2,2),(185,197,213)); P(b,[(-5,-5),(3,-5),(5,-1),(8,1),(8,4),(-5,4)],green)
        P(b,[(4,0),(8,1),(8,4),(3,4)],white);line(off(b,-3,0),off(b,3,0),gold,2)
    def sleeve(k,side):
        a=off(sh,side,0);e,hand=J['e'+k],J['h'+k];limb(a,e,4.8,3.9,shade,white);limb(e,hand,3.8,3.1,shade,white)
        for t in (.64,.83):
            q=off(e,(hand[0]-e[0])*t,(hand[1]-e[1])*t);line(off(q,-3,0),off(q,3,0),blue,2)
        P(hand,[(-3,-3),(2,-3),(4,0),(2,4),(-3,2)],skin)
    sleeve('b',-5)
    P(hip,[(-7,-3),(7,-3),(7,3),(-7,3)],green);P(hip,[(-2,-3),(3,-3),(3,0),(-2,0)],gold)
    poly([off(sh,-9,-4),off(sh,9,-4),off(ch,10,9),off(hip,8,-3),off(hip,-8,-3),off(ch,-10,9)],white)
    P(ch,[(-9,1),(-5,6),(-5,14),(-8,13)],shade,False);P(ch,[(7,2),(9,6),(8,14),(4,13)],shade,False)
    P(sh,[(-9,-4),(-5,-7),(0,-3),(5,-7),(9,-4),(5,3),(0,8),(-6,3)],blue)
    line(off(sh,-7,-3),off(sh,0,5),white);line(off(sh,0,5),off(sh,7,-3),white)
    P(ch,[(-3,3),(0,1),(3,3),(5,9),(-4,9)],blue);disc(off(ch,0,3),1.5,gold)
    disc(off(ch,6,9),3.5,green);disc(off(ch,6,9),2.1,gold)
    line(off(ch,-5,7),off(ch,-5,13),(133,69,181),2);line(off(ch,-8,11),off(ch,-3,11),(133,69,181),2)
    sleeve('f',5)
    P(h,[(-6,-7),(4,-8),(7,-4),(7,1),(6,6),(2,9),(-4,7),(-7,2)],skin);P(h,[(0,-5),(5,-4),(6,1),(5,5),(2,8),(-1,4)],skinhi,False)
    P(h,[(-8,1),(-9,-7),(-5,-10),(5,-9),(7,-5),(3,-4),(-4,-5),(-5,3)],(27,31,42))
    P(h,[(-10,-10),(-12,-14),(-6,-19),(6,-18),(12,-14),(9,-9),(4,-7),(-6,-8)],white)
    P(h,[(-9,-13),(-5,-17),(6,-16),(9,-14),(0,-12)],(255,255,255),False)
    line(off(h,-9,-10),off(h,9,-10),blue,2);line(off(h,-7,-8),off(h,7,-8),navy,2)
    line(off(h,1,-1),off(h,6,-2),OUT);P(h,[(1,0),(5,-1),(6,1),(2,2)],(252,250,240),False);disc(off(h,4,0),1,(60,160,216));line(off(h,2,5),off(h,6,5),(65,136,47),2)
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
    pink=(191,198,218);phi=(244,247,253);deep=(83,72,122);navy=(142,149,175);sg=(111,70,169);sg2=(215,193,249)
    for k in (-1,1):
        knee=off(sp,k*10,10 if k<0 else 7);foot=off(sp,k*13 if k<0 else 7,23)
        if k==1 and kick:knee=off(sp,13+ke*.4,1);foot=off(sp,23+ke*.75,-5)
        limb(off(sp,k*4,1),knee,5.1,4.0,pink,phi);disc(knee,3.5,sg);limb(knee,foot,4.3,3.1,navy,phi);P(foot,[(-4,-4),(4,-4),(7,0),(6,4),(-4,4)],pink)
    if not rush:
        eb=off(sb,-5,10);hb=off(sb,5,14);limb(sb,eb,4.5,3.5,deep,pink);limb(eb,hb,3.5,3.5,navy,phi)
    P(chest,[(-10,-5),(8,-5),(12,3),(8,12),(5,22),(-6,22),(-9,12),(-13,3)],pink)
    P(chest,[(-10,-3),(-2,-4),(0,6),(-7,8),(-10,3)],phi,False);P(chest,[(1,-4),(8,-4),(10,5),(3,8),(1,4)],phi,False)
    # Purple zipper and anchor emblem on the chest.
    line(off(chest,0,-4),off(chest,0,19),sg,2)
    for yy in range(-3,20,3):line(off(chest,-1,yy),off(chest,1,yy),deep)
    disc(off(chest,0,3),3,deep);disc(off(chest,0,3),2,phi)
    line(off(chest,-6,10),off(chest,-5,14),deep,2);line(off(chest,-5,14),off(chest,0,17),deep,2);line(off(chest,0,17),off(chest,5,14),deep,2);line(off(chest,5,14),off(chest,6,10),deep,2)
    for q in (sb,sf):
        P(q,[(-7,0),(-5,-6),(1,-8),(7,-4),(9,2),(4,5),(-4,4)],pink);P(q,[(-5,-3),(1,-6),(5,-4),(3,0)],phi,False);line(off(q,3,-3),off(q,6,0),(232,185,63),2)
    P(sp,[(-7,-2),(8,-2),(7,4),(0,8),(-6,4)],navy);disc(off(sp,0,2),3,sg)
    P(head,[(-7,-6),(-5,-14),(1,-17),(6,-15),(8,-10),(8,2),(4,9),(-2,10),(-6,5)],pink)
    P(head,[(-5,-11),(0,-15),(4,-14),(2,-4),(-2,4),(-5,1)],phi,False)
    P(head,[(-6,-8),(-13,-5),(-6,-3)],pink);P(head,[(7,-8),(14,-5),(7,-3)],pink)
    line(off(head,0,-13),off(head,1,8),sg,2)
    for yy in range(-10,7,3):line(off(head,0,yy),off(head,2,yy),deep)
    for xx in (-4,5):P(off(head,xx,-4),[(-1,-2),(1,-2),(1,2),(-1,2)],deep)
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
                for k in range(3):
                    a=pygame.Surface(s.get_size(),pygame.SRCALPHA)
                    p1=T((target[0]-(18+k*6),target[1]+k-1)); p2=T((target[0]-2,target[1]+k-1))
                    pygame.draw.line(a,(85,220,255,155-k*35),p1,p2,max(1,round((4-k)*scale)))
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


def fx(s,x,y,d,p):
    k=p.get('j_power',0.); t=p.get('j_phase',0.); style=p.get('j_style','punch')
    if k<=0:return
    blue=(37,125,255); pale=(225,250,255); cyan=(83,216,255)
    def bubble(px,py,r):
        center=(round(px),round(py));r=max(2,round(r))
        pygame.draw.circle(s,(43,164,235,45),center,r);pygame.draw.circle(s,(*cyan,220),center,r,2)
        pygame.draw.arc(s,(*pale,240),(center[0]-r+2,center[1]-r+2,2*r-4,2*r-4),.7,2.3,2) if r>3 else None
        pygame.draw.circle(s,(*pale,230),(round(px-r*.34),round(py-r*.44)),max(1,r//5))
    for i in range(11):
        xx=x+d*(i*5-18);h=(28+28*math.sin(i*1.7+t*.23)**2)*k
        pygame.draw.polygon(s,(*blue,round(110*k)),[(xx-5,y),(xx-7,y-h*.5),(xx,y-h),(xx+6,y-h*.45),(xx+5,y)])
    if not p.get('j_active'):return
    cx=x+d*83;cy=y-57
    if style in ('thread','web','superweb','orbit'):
        n=8 if style!='superweb' else 14
        for i in range(n):
            q=(t*.07+i/n)%1;px=x+d*(24+q*185);py=cy+math.sin(i*2.3+t*.1)*24
            bubble(px,py,5+(i%4)*3)
        if style=='superweb':
            bubble(cx+d*42,cy,30);pygame.draw.circle(s,(*pale,235),(round(cx+d*42),round(cy)),9,2)
    elif style=='pillar':
        px=round(cx+d*25);width=36+round(12*math.sin(t*.2)**2)
        pygame.draw.rect(s,(*blue,160),(px-width,0,width*2,round(y)));pygame.draw.rect(s,(*cyan,220),(px-width//2,0,width,round(y)));pygame.draw.rect(s,(*pale,255),(px-width//3,0,width*2//3,round(y)))
    elif style in ('rush','superrush'):
        for i in range(8):
            xx=cx+d*(20+18*math.sin(t*.8+i*2));yy=cy+(i-3.5)*6
            pygame.draw.line(s,(*cyan,190),(xx-d*40,yy),(xx,yy),3);pygame.draw.line(s,(*pale,230),(xx-d*22,yy),(xx,yy),1)
    else:bubble(cx,cy,14)
    if style in ('rush','superrush','punch','kick','dash','rise','slam'):
        pts=[]
        for i in range(16):
            a=i*math.tau/16; r=(21 if i%2==0 else 5);pts.append((cx+d*20+math.cos(a)*r,cy+math.sin(a)*r))
        pygame.draw.polygon(s,(255,138,47,235),pts);pygame.draw.circle(s,(*pale,255),(round(cx+d*20),round(cy)),6)

def fighter_layer(s,f,frame,cam,gy):
    if f.data.id!='gappy':return False
    from settings import GROUND_Y
    from characters.gappy import animation
    from player import phase_u
    x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;pos=(round(x-frame.get_width()/2),round(y-gy));m=f.move if f.state=='attack' else None
    if not m:s.blit(frame,pos);return True
    u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if m.cost>=75:
        layer.fill((3,14,38,round(100*min(1,u*7,(1-u)*7))));s.blit(layer,(0,0));layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if p['j_style']=='dash':
        for i in (3,2,1):
            ghost=frame.copy();ghost.set_alpha(round(p['j_power']*(85-i*18)));s.blit(ghost,(pos[0]-d*i*12,pos[1]))
    fx(layer,x,y,d,p);s.blit(layer,(0,0));s.blit(frame,pos)
    return True

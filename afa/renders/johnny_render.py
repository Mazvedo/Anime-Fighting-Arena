"""Johnny kneeling + Tusk Act 4; procedural, native pixel coordinates."""
import math
import pygame
from renders import jojo_gojo_style as gs
from stand_motion import position, travel
OUT=(25,19,38)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
    B=rig.get('scale',1.02); ox,oy=anchor
    warp=None
    def T(p):
        if warp is not None:p=warp(p)
        return (round((ox+p[0]*B)*scale),round((oy+p[1]*B)*scale))
    def off(p,x,y):return (p[0]+x,p[1]+y)
    def poly(p,c,edge=True):
        gs.polygon(s,[T(v) for v in p],c,edge,scale)
    def P(o,p,c,edge=True):poly([off(o,*a) for a in p],c,edge)
    def L(a,b,c,w=1):pygame.draw.line(s,c,T(a),T(b),max(1,round(w*scale)))
    def dot(p,r,c):gs.disc(s,T(p),max(1,round(r*B*scale)),c)
    def limb(a,b,w,v,c,hi):
        gs.limb(s,T,a,b,w,v,c,hi,scale)
    def star(o,r,c):
        P(o,[(math.cos(-math.pi/2+i*math.pi/5)*r*(1 if i%2==0 else .44),math.sin(-math.pi/2+i*math.pi/5)*r*(1 if i%2==0 else .44)) for i in range(10)],c,False)
    u=float(pose.get('stand_u',pose.get('jn_u',0.)));w=travel(u)
    power=float(pose.get('jn_power',0));style=pose.get('jn_style','');phase=float(pose.get('jn_phase',0));active=bool(pose.get('jn_active'))
    body_x=round(max(-3,min(4,float(pose.get('lean',-11))*.16+2)))
    bob=round(float(pose.get('head',(0,0))[1])); dip=2 if style=='slam' and active else 0
    crawling=bool(pose.get('jn_crawl',False))
    cycle=float(pose.get('jn_crawl_phase',0.0))
    sway=math.sin(4*math.pi*cycle)
    if crawling:body_x=round(2*sway);bob=0
    # Coordinates relative to the ground: no leg extension even during jump or dash.
    def johnny():
        nonlocal warp
        skin=(222,168,130); lit=(250,211,170); shade=(163,111,99)
        blue=(50,87,167); bright=(80,125,210); dark=(26,39,90); deep=(35,55,120)
        white=(211,221,231); hi=(246,247,239); grey=(137,158,184); gold=(228,169,62); blond=(227,193,95); hairsh=(151,111,54); hairhi=(255,232,153); red=(188,64,102)
        o=(body_x,0); h=off(o,0,-54+bob+dip)
        if crawling:
            # Knees remain folded and low, with a small trailing motion in the boots.
            def drag(p):
                x,y=p; weight=max(0.,min(1.,(body_x-x)/32.))
                return x+weight*3*math.sin(4*math.pi*cycle-.8), min(0.,y+weight*math.sin(4*math.pi*cycle))
            warp=drag
        # Both legs folded under the torso; rear shin and boot travel backwards.
        P(o,[(-7,-25),(3,-23),(9,-11),(5,-5),(-17,-5),(-24,-1),(-32,-2),(-33,-7),(-23,-10),(-12,-12)],deep)
        P(o,[(-28,-6),(-23,-9),(-13,-9),(-10,-6),(-25,-4)],blue,False)
        P(o,[(-33,-8),(-29,-8),(-28,-3),(-31,-1),(-38,-1),(-39,-4)],dark)
        L(off(o,-38,-2),off(o,-31,-2),grey)
        P(o,[(-7,-25),(8,-25),(14,-18),(15,-9),(11,-2),(4,0),(-4,-3),(-15,-4),(-22,-1),(-29,-2),(-28,-8),(-16,-10),(-5,-12),(-9,-17)],blue)
        P(o,[(4,-24),(10,-20),(12,-11),(9,-5),(4,-5),(1,-13)],bright,False)
        P(o,[(-4,-9),(-12,-6),(-23,-5),(-24,-7),(-12,-10)],bright,False)
        L(off(o,0,-18),off(o,3,-7),dark);L(off(o,5,-3),off(o,11,-4),deep)
        P(o,[(-25,-8),(-21,-7),(-22,-2),(-30,-1),(-35,-2),(-35,-6),(-31,-8)],dark)
        P(o,[(-33,-5),(-29,-6),(-25,-5),(-29,-3),(-34,-3)],blue,False)
        warp=None
        def lean_crawl(p):
            x,y=p; a=max(0.,min(1.3,(-y-20)/34.))
            return x+(18+2*sway)*a, y+(16+1.7*math.cos(4*math.pi*cycle))*a
        head_target=lean_crawl(h)
        def head_crawl(p):return off(p,head_target[0]-h[0],head_target[1]-h[1])
        if crawling:warp=head_crawl
        # Neck and back hair behind the shirt.
        P(h,[(-9,-8),(-12,0),(-10,8),(-13,14),(-8,12),(-6,17),(-2,11),(4,12),(5,6),(3,-7)],hairsh)
        P(h,[(-9,-1),(-6,3),(-8,9),(-10,11),(-6,10),(-4,14),(-3,9)],blond,False)
        if crawling:warp=lean_crawl
        P(o,[(-4,-48),(4,-48),(5,-42),(1,-38),(-6,-42)],skin)
        # Fitted striped hooded shirt, collar and shoulder seam.
        P(o,[(-8,-43),(4,-44),(10,-40),(11,-33),(8,-27),(9,-23),(3,-21),(-7,-23),(-10,-30),(-11,-39)],white)
        P(o,[(-9,-41),(-6,-45),(0,-42),(5,-44),(9,-41),(6,-37),(-4,-37)],grey)
        P(o,[(-7,-39),(-3,-41),(1,-38),(6,-40),(8,-38),(4,-35),(-4,-35)],hi,False)
        for y in (-34,-27):
            P(o,[(-8,y),(8,y-1),(8,y+2),(-7,y+3)],deep,False)
            L(off(o,-6,y),off(o,5,y-1),blue)
        P(o,[(-7,-24),(8,-24),(7,-21),(-6,-21)],grey,False)
        # Distant arm planted on the lap, near arm gestures forward during Nail Shot.
        if crawling:
            from characters.johnny import crawl_hand
            warp=None
            # The two hands alternate planting on the floor and reaching forward.
            # Draw the far arm first, then the near arm, with bent elbows.
            for side in (-1,1):
                a=lean_crawl(off(o,8 if side>0 else -9,-38 if side>0 else -39))
                hand=crawl_hand(cycle,side)
                # Bend the elbow, keeping the arm segments readable.
                e=((a[0]+hand[0])*.5-4+side*1.5,(a[1]+hand[1])*.5-2)
                limb(a,e,3.7,2.8,skin,lit)
                limb(e,hand,2.8,2.5,blue if side>0 else skin,white if side>0 else lit)
                if side>0:
                    for t in (.3,.7):
                        q=(e[0]+(hand[0]-e[0])*t,e[1]+(hand[1]-e[1])*t)
                        dx,dy=hand[0]-e[0],hand[1]-e[1];ll=max(1,math.hypot(dx,dy))
                        L(off(q,-dy/ll*2,dx/ll*2),off(q,dy/ll*2,-dx/ll*2),red,2)
                P(a,[(-4,-3),(3,-4),(6,0),(4,4),(-3,5)],white)
                if side>0:P(a,[(-2,-3),(2,-3),(4,0),(1,3),(-3,1)],(66,153,208))
                L(off(a,-3,5),off(a,4,4),red,2)
                P(hand,[(-3,-2),(2,-2),(5,0),(5,2),(-3,2)],lit)
                L(off(hand,2,0),off(hand,4,0),shade)
            warp=lean_crawl
        else:
            a=off(o,-9,-39);e=off(o,-11,-29);hand=off(o,-3,-19)
            limb(a,e,3.7,2.8,skin,lit);limb(e,hand,2.8,2.3,skin,lit)
            P(a,[(-4,-2),(3,-3),(5,2),(3,5),(-4,5)],white);L(off(a,-3,5),off(a,3,5),red,2)
            P(hand,[(-3,-2),(2,-2),(3,1),(0,3),(-3,2)],skin)
            a=off(o,8,-38);e=off(o,12+round(power*3),-28)
            hand=off(o,4,-17)
            if style=='thread':
                e=off(o,12+9*power,-29-5*power);hand=off(o,5+24*power,-18-17*power)
            elif style in ('rise','pillar','web','superweb'):
                e=off(o,12+4*power,-29-10*power);hand=off(o,4+9*power,-17-32*power)
            elif power:
                hand=off(o,4+6*power,-17-7*power)
            limb(a,e,3.9,3,skin,lit);limb(e,hand,3,2.6,blue,white)
            for t in (.3,.7):
                q=(e[0]+(hand[0]-e[0])*t,e[1]+(hand[1]-e[1])*t);dx,dy=hand[0]-e[0],hand[1]-e[1];ll=max(1,math.hypot(dx,dy));L(off(q,-dy/ll*2,dx/ll*2),off(q,dy/ll*2,-dx/ll*2),red,2)
            P(a,[(-4,-3),(3,-4),(6,0),(4,4),(-3,5)],white);P(a,[(-2,-3),(2,-3),(4,0),(1,3),(-3,1)],(66,153,208));L(off(a,-3,5),off(a,4,4),red,2)
            P(hand,[(-3,-3),(2,-3),(4,0),(2,3),(-2,2)],lit)
        if crawling:warp=head_crawl
        # Head in side view, cap curved around the forehead (no nose line).
        P(h,[(-7,-8),(4,-9),(7,-5),(7,1),(9,3),(7,7),(3,10),(-3,8),(-7,5),(-9,-1)],skin)
        P(h,[(-3,-6),(5,-5),(6,0),(7,3),(5,7),(2,8),(-2,5)],lit,False)
        P(h,[(-8,-8),(-4,-9),(-3,-4),(-6,3),(-5,8),(-9,11),(-9,4),(-11,-1)],blond)
        L(off(h,-7,-4),off(h,-8,6),hairhi);P(h,[(-4,-10),(3,-10),(6,-6),(3,-3),(1,-5)],blond)
        # Beanie: crown, blue star motifs, gold horseshoe and hair tufts.
        P(h,[(-10,-8),(-10,-13),(-6,-17),(1,-18),(7,-15),(9,-10),(7,-6),(0,-7),(-5,-6)],white)
        P(h,[(-8,-13),(-4,-16),(1,-17),(5,-15),(2,-14),(-4,-12)],hi,False)
        P(h,[(-10,-9),(-6,-10),(-3,-8),(1,-9),(5,-8),(9,-10),(8,-6),(1,-5),(-5,-6),(-9,-5)],grey)
        for x,y in [(-7,-12),(-3,-15),(3,-14),(6,-11),(-5,-8)]:star(off(h,x,y),1.8,(36,107,181))
        P(h,[(-9,-12),(-14,-17),(-11,-16),(-7,-13)],gold);P(h,[(5,-15),(8,-20),(8,-16),(7,-13)],gold)
        L(off(h,0,-12),off(h,0,-8),gold,2);L(off(h,0,-8),off(h,3,-7),gold,2);L(off(h,3,-7),off(h,5,-9),gold,2);L(off(h,5,-9),off(h,5,-12),gold,2)
        # One clear visible eye in profile, with a small blue iris; closed blue lips.
        L(off(h,1,-2),off(h,7,-3),OUT);P(h,[(1,-1),(6,-2),(7,0),(3,1)],hi,False);dot(off(h,5,0),.8,(44,108,170));L(off(h,1,-3),off(h,5,-4),hairsh)
        L(off(h,4,5),off(h,7,5),(54,131,170));L(off(h,4,6),off(h,6,6),(34,84,132))
        warp=None
    def tusk():
        sx,sy=position(pose,-37,43,-7.,-6.);sy+=1.5*math.sin(phase*.12) if active else bob*.5
        if crawling:
            sx+=1.5*math.sin(2*math.pi*cycle);sy+=1.8*math.cos(4*math.pi*cycle)
        o=(sx,sy);pink=(190,57,127);mid=(227,94,160);light=(255,161,207);pale=(255,204,232);sh=(103,35,88);deep=(54,25,69);blue=(51,76,139);bl=(100,145,202);gold=(238,193,73)
        def q(x,y):return off(o,x,y)
        # Legs first: thick armor beneath the suspended plate skirt.
        for side in (-1,1):
            hip=q(side*8,-40);k=q(side*11,-22);f=q(side*10+3,-5)
            if active and pose.get('sp_kick') and side==1:k=q(24,-29);f=q(40,-29)
            limb(hip,k,7,6,sh,mid);limb(k,f,6,4.6,pink,light)
            P(k,[(-4,-4),(3,-5),(5,0),(1,5),(-4,2)],mid);star(off(k,0,-1),2.6,gold)
            P(f,[(-5,-4),(4,-4),(8,0),(7,4),(-5,4)],blue);P(f,[(-3,-3),(3,-3),(6,0),(1,1),(-3,0)],bl,False)
        # Huge curved shell torso and its shadow recess.
        P(o,[(-24,-77),(-16,-86),(-5,-87),(7,-82),(21,-85),(28,-76),(24,-59),(15,-47),(10,-39),(-13,-39),(-23,-51)],pink)
        P(o,[(-22,-74),(-15,-81),(-6,-78),(-8,-53),(-16,-47),(-22,-53)],sh,False)
        P(o,[(6,-79),(18,-80),(23,-73),(18,-57),(10,-48),(4,-53)],mid,False)
        P(o,[(-3,-72),(6,-73),(11,-66),(9,-54),(2,-49),(-5,-55)],light)
        for x,y in [(-14,-64),(-15,-57),(14,-66),(12,-60),(5,-56)]:dot(q(x,y),.8,sh)
        # Head tucked between the oversized shoulder plates; pink mask, horseshoe, stars.
        P(o,[(-10,-79),(-3,-83),(7,-82),(12,-76),(12,-65),(6,-59),(-2,-61),(-10,-67)],deep)
        P(o,[(-8,-78),(-1,-81),(6,-80),(10,-75),(10,-65),(5,-61),(-1,-64),(-8,-68)],mid)
        P(o,[(-6,-77),(-2,-79),(3,-78),(3,-69),(-2,-65),(-6,-68)],light,False)
        L(q(-4,-77),q(-4,-70),pale,2);L(q(-4,-70),q(0,-68),pale,2);L(q(0,-68),q(4,-70),pale,2);L(q(4,-70),q(4,-77),pale,2)
        star(q(7,-68),2.7,deep);star(q(-5,-67),1.8,deep)
        for x in (-2,4):dot(q(x,-65),.8,deep)
        L(q(0,-62),q(6,-63),sh)
        # Skirt of separate hanging plates with gold joints and alternating highlights.
        for row in range(5):
            for col in range(6):
                x=-19+col*7+(row%2)*2+(col-2.5)*row*.55
                y=-47+row*7+abs(col-2.5)*1.4
                if row==4 and col in (2,3):continue
                x+=math.sin(phase*.1+col+row*.4)*min(2,abs(power)*row*.6)
                p=q(x,y);dot(off(p,0,-4),1,gold)
                P(p,[(-3,-4),(2,-4),(3,-1),(3,3),(1,5),(-2,3),(-3,0)],mid if (col+row)%2 else pink)
                P(p,[(-2,-3),(0,-3),(1,1),(0,3),(-2,1)],light,False)
                if row==4: P(off(p,0,5),[(-2,0),(2,0),(1,3),(-1,3)],sh)
        # Arms and broad armor shoulders. The fist tracks the actual attack phase.
        def arm(side,root,target):
            e=(root[0]+(target[0]-root[0])*.52+side*2,root[1]+(target[1]-root[1])*.52+2)
            limb(root,e,6.8,5.6,pink,light);limb(e,target,5.5,4.5,mid,light)
            star(off(e,0,1),2.5,gold)
            P(target,[(-4,-4),(3,-4),(6,-1),(6,3),(2,5),(-4,3)],blue);P(target,[(-2,-3),(3,-3),(4,0),(0,1)],bl,False);L(off(target,1,1),off(target,4,2),deep);star(off(target,-1,-1),2,gold)
        back=q(-21,-77);front=q(21,-77)
        if active and pose.get('ora_barrage'):
            for i in range(4):
                a=phase*.72+i*1.38
                reach=27+21*abs(math.sin(a))
                ty=-58+(i-1.5)*10+math.sin(a*1.6)*3
                front_target=q(26+reach,ty-2)
                back_target=q(22+reach,ty+3)
                arm(-1,back,back_target)
                arm(1,front,front_target)
        else:
            arm(-1,back,q(-28,-48))
            if active and pose.get('sp_punch'):
                arm(1,front,q(32+18*math.sin(math.pi*min(1,max(0,(u-1/3)*3))),-63))
            else:arm(1,front,q(30,-48-4*w))
        for root in (back,front):
            P(root,[(-12,1),(-11,-7),(-5,-12),(4,-12),(11,-6),(13,1),(8,6),(-3,7)],pink)
            P(root,[(-10,-3),(-5,-10),(3,-10),(10,-5),(6,-2),(-1,-4),(-7,1)],light,False)
            P(root,[(-9,2),(-1,-3),(6,0),(10,-2),(8,4),(-2,5)],sh,False)
            star(off(root,-5,2),2.5,gold);star(off(root,4,3),2,gold)
    # Maintain layer ordering as Tusk crosses Johnny's position.
    if w<.47:tusk();johnny()
    else:johnny();tusk()
    return s

def fx(s,x,y,d,p):
    k=p.get('jn_power',0.); phase=p.get('jn_phase',0.); style=p.get('jn_style','punch')
    if k<=0:return
    cx=x+d*77;cy=y-55; gold=(255,167,66); pale=(255,244,210); blue=(91,156,255); mag=(220,92,179)
    def line(a,b,col,w=1):pygame.draw.line(s,col,a,b,w)
    def ring(px,py,rx,ry,col,w=1):pygame.draw.ellipse(s,col,(round(px-rx),round(py-ry),max(1,round(rx*2)),max(1,round(ry*2))),w)
    def star(px,py,r,col):
        pygame.draw.polygon(s,col,[(px+math.cos(i*math.tau/18)*r*(1 if i%2==0 else .23),py+math.sin(i*math.tau/18)*r*(1 if i%2==0 else .23)) for i in range(18)])
    if style in ('superrush','superweb','web','pillar','orbit','dash'):
        for j in range(12):
            xx=x+(j-6)*5;h=(34+22*math.sin(j*1.9+phase*.34)**2)*k
            pygame.draw.polygon(s,(*gold,round(150*k)),[(xx-6,y),(xx-9,y-16),(xx,y-h),(xx+6,y-15),(xx+7,y)])
            pygame.draw.polygon(s,(*pale,round(130*k)),[(xx-3,y),(xx-4,y-15),(xx,y-h*.65),(xx+3,y)])
        ring(x,y-2,39,8,(*blue,round(170*k)),2)
    if not p.get('jn_active'):return
    if style in ('web','superweb'):
        rx=30 if style=='web' else 48; ry=44 if style=='web' else 65; px=cx+d*36
        for j in range(5):ring(px,cy,rx*(j+1)/5,ry*(j+1)/5,(*gold,200),1)
        for j in range(16):
            a=j*math.tau/16+phase*.035;line((px,cy),(px+rx*math.cos(a),cy+ry*math.sin(a)),(*pale,205))
        star(px+d*rx*.7,cy,25+10*math.sin(phase*.4)**2,(*mag,210));star(px+d*rx*.7,cy,12,(*pale,245))
    elif style in ('rush','superrush'):
        for j in range(9):
            xx=cx+d*(20+22*math.sin(phase*.8+j*2));yy=cy+(j-4)*6;line((xx-d*48,yy),(xx,yy),(*gold,160),4);line((xx-d*28,yy),(xx,yy),(*blue,230),2)
        star(cx+d*43,cy,34,(*mag,210));star(cx+d*43,cy,17,(*pale,245))
    elif style=='thread':
        for j in range(7):
            pts=[(x+d*(18+i*18),cy+(j-3)*5+math.sin(i*.75+j+phase*.2)*12*math.sin(i*math.pi/10)) for i in range(11)]
            pygame.draw.lines(s,(*gold,160),False,pts,3);pygame.draw.lines(s,(*pale,235),False,pts,1)
        star(cx+d*105,cy,18,(*mag,230))
    elif style=='pillar':
        for j in range(5):
            xx=cx+d*j*18; h=70+25*math.sin(j+phase*.2)**2
            pygame.draw.polygon(s,(*gold,200),[(xx-12,y),(xx-6,y-h*.65),(xx+2,y-h),(xx+6,y-h*.3),(xx+13,y)])
            pygame.draw.polygon(s,(*pale,230),[(xx-3,y),(xx+2,y-h),(xx+5,y)])
    elif style in ('orbit','kick','rise','slam'):
        for j in range(4):ring(cx,cy,23+j*7,13+j*6,(*blue,190-j*24),2)
        star(cx+d*25,cy,24,(*mag,210));star(cx+d*25,cy,10,(*pale,240))
    else:star(cx,cy,24,(*mag,220));star(cx,cy,12,(*pale,240))

def fighter_layer(s,f,frame,cam,gy):
    if f.data.id!='johnny':return False
    from settings import GROUND_Y
    from characters.johnny import animation
    from player import phase_u
    x=f.x-cam;y=GROUND_Y-f.alt;pos=(round(x-frame.get_width()/2),round(y-gy));m=f.move if f.state=='attack' else None
    if not m:s.blit(frame,pos);return True
    u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if m.cost>=75:
        layer.fill((30,18,10,round(95*min(1,u*7,(1-u)*7))));s.blit(layer,(0,0));layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if p['jn_style']=='dash':
        for i in (3,2,1):
            ghost=frame.copy();ghost.set_alpha(round(p['jn_power']*(85-i*18)));s.blit(ghost,(pos[0]-f.facing*i*12,pos[1]))
    fx(layer,x,y,f.facing,p);s.blit(layer,(0,0));s.blit(frame,pos)
    return True

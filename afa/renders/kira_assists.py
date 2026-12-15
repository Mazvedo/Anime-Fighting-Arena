"""Original non-graphic arcade sprites for Light's support effects."""
import math
import pygame
INK=(24,22,34)

def draw(s,kind,x,y,phase=0,direction=1,scale=1):
    # Origin: center of feet (or wheels). Same artwork in battle and PNG export.
    d=1 if direction>=0 else -1
    def T(a,b):return round(x+a*scale*d),round(y+b*scale)
    def P(pts,c,edge=True):
        q=[T(*p) for p in pts];pygame.draw.polygon(s,c,q)
        if edge:pygame.draw.lines(s,INK,True,q,max(1,round(scale)))
    def L(a,b,c,w=1):pygame.draw.line(s,c,T(*a),T(*b),max(1,round(w*scale)))
    def C(a,b,r,c,edge=True):
        if edge:pygame.draw.circle(s,INK,T(a,b),max(1,round((r+1)*scale)))
        pygame.draw.circle(s,c,T(a,b),max(1,round(r*scale)))
    def limb(a,b,w1,w2,c,sh):
        vx,vy=b[0]-a[0],b[1]-a[1];l=max(1,math.hypot(vx,vy));nx,ny=-vy/l,vx/l
        q=[(a[0]+nx*w1,a[1]+ny*w1),(b[0]+nx*w2,b[1]+ny*w2),(b[0]-nx*w2,b[1]-ny*w2),(a[0]-nx*w1,a[1]-ny*w1)];P(q,c);P([q[0],q[1],b,a],sh,False)
    from kira_assist_timing import progress, active_window
    bob=math.sin(phase*.18)*1.5
    action=math.sin(math.pi*progress(phase,16,48))
    if kind=='misa':
        y+=bob*.55
    elif kind=='rem':
        y-=4+math.sin(phase*.13)*3

    if kind=='misa':
        skin=(240,200,168);gold=(221,180,65);hi=(255,234,154);black=(32,29,47);lit=(66,59,81)
        # Twin ponytails, gothic dress, opaque tights and boots.
        for a in (-10,7):
            sway=math.sin(phase*.24+a*.12)*3
            P([(a,-69),(a-5,-76),(a-10,-73),(a-11+sway,-59),(a-7+sway,-43),(a-1+sway*.5,-50),(a+1,-65)],gold);L((a-6,-70),(a-5+sway,-53),hi)
            C(a,-68,2,(119,74,45))
        for a in (-5,5):
            walking=1-progress(phase,6,16)+progress(phase,51,62)
            step=math.sin(phase*.48)*5*walking*(1 if a>0 else -1); foot=a+step
            limb((a,-33),(a+step*.6,-15),3.5,3,black,lit);limb((a+step*.6,-15),(foot,0),3,2.5,black,lit);P([(foot-4,-9),(foot+3,-9),(foot+3,-4),(foot+7,-2),(foot+7,0),(foot-4,0)],(23,24,32))
        P([(-8,-55),(7,-55),(9,-46),(5,-40),(11,-28),(5,-25),(-10,-25),(-13,-29),(-6,-40),(-10,-46)],black)
        P([(-6,-54),(-1,-50),(0,-37),(-7,-29),(-10,-29),(-4,-40)],lit,False);L((-9,-29),(8,-29),(157,151,174));L((-3,-43),(4,-43),(103,96,120),2)
        hand=(12+4*action,-43-7*action+bob)
        limb((7,-52),(11,-43),3,2.5,black,lit);limb((11,-43),hand,2.5,2,black,lit);C(*hand,2.4,skin)
        bx,by=hand; opened=progress(phase,12,20)*(1-progress(phase,48,58))
        P([(bx-2-5*opened,by-8),(bx+9,by-8),(bx+9,by+5),(bx-2-5*opened,by+5)],(23,23,32))
        if opened>.2:
            P([(bx-5,by-7),(bx+2,by-6),(bx+8,by-7),(bx+8,by+3),(bx+2,by+4),(bx-5,by+3)],(231,222,201));L((bx+2,by-6),(bx+2,by+3),lit)
        pen=(bx+math.sin(phase*.65)*3,by-1) if opened>.2 else (-9,-34)
        limb((-7,-52),(-9,-42),3,2.5,black,lit);limb((-9,-42),pen,2.5,2,black,lit);C(*pen,2,skin)
        if opened>.2:L((pen[0]-2,pen[1]-4),(pen[0]+3,pen[1]+2),INK)
        P([(-3,-62),(3,-62),(3,-54),(-3,-54)],skin);L((-3,-56),(3,-56),black,2)
        P([(-8,-69),(-4,-75),(5,-73),(9,-68),(9,-63),(11,-61),(7,-58),(2,-56),(-6,-60)],skin)
        P([(-9,-61),(-11,-70),(-7,-77),(2,-80),(9,-76),(11,-69),(8,-65),(5,-72),(2,-66),(-1,-73),(-4,-66),(-6,-63)],gold);P([(-7,-73),(-2,-77),(5,-77),(0,-73),(-4,-69)],hi,False)
        L((4,-66),(8,-66),INK);L((6,-65),(7,-65),(104,67,43));L((5,-60),(8,-61),(173,79,87))
    elif kind=='rem':
        pale=(190,202,211);white=(230,235,235);shadow=(93,110,132);hair=(150,154,185)
        for a in (-8,8):
            limb((a,-55),(a*1.5,-30),5.7,4.6,pale,shadow);limb((a*1.5,-30),(a*1.5,-3),4.4,3.2,pale,shadow);P([(a*1.5-4,-6),(a*1.5+3,-6),(a*1.5+11,0),(a*1.5-5,0)],shadow)
        P([(-13,-105),(13,-105),(18,-94),(9,-75),(10,-57),(0,-51),(-10,-57),(-8,-75),(-18,-94)],shadow)
        for i in range(5):
            yy=-100+i*7;P([(-13+i,yy-2),(0,yy+5),(13-i,yy-2),(10-i,yy+4),(0,yy+9),(-10+i,yy+4)],pale);L((-10+i,yy),(0,yy+6),white)
        for a in (-1,1):
            P([(a*7,-106),(a*25,-116),(a*20,-102),(a*30,-100),(a*17,-94),(a*9,-96)],pale)
            raise_arm=action if a>0 else action*.25
            e=(a*(19+13*raise_arm),-77-15*raise_arm);h=(a*(22+27*raise_arm),-53-45*raise_arm+bob);limb((a*13,-98),e,5,4,pale,shadow);limb(e,h,4,3,pale,shadow)
            for t in (.25,.5,.75):
                xx=e[0]+(h[0]-e[0])*t;yy=e[1]+(h[1]-e[1])*t;L((xx-3,yy),(xx+3,yy+1),shadow)
            P([(h[0]-4,h[1]-2),(h[0]+3,h[1]-2),(h[0]+5,h[1]+9),(h[0]+1,h[1]+12),(h[0]-5,h[1]+8)],white)
        P([(-4,-113),(4,-113),(5,-103),(-5,-103)],shadow);P([(-9,-123),(3,-128),(10,-121),(10,-114),(5,-108),(-2,-108),(-8,-114)],white)
        P([(-9,-115),(-12,-124),(-7,-132),(1,-134),(8,-130),(8,-125),(4,-127),(1,-116),(-3,-110),(-6,-114)],hair);L((-6,-129),(-3,-116),shadow);L((1,-131),(0,-119),white);L((4,-121),(9,-121),INK);C(7,-120,1.1,(244,190,65),False);L((3,-112),(7,-113),shadow)
    elif kind=='police':
        navy=(37,53,79);hi=(75,97,126);skin=(231,194,164)
        for a in (-5,5):
            limb((a,-31),(a+1,-15),4.5,3.6,navy,hi);limb((a+1,-15),(a,0),3.6,2.8,navy,hi);P([(a-4,-5),(a+4,-5),(a+8,-2),(a+7,0),(a-4,0)],(25,27,35))
        P([(-10,-59),(9,-59),(12,-48),(7,-31),(-8,-31),(-11,-47)],navy);P([(-7,-57),(-3,-56),(-2,-35),(-8,-36)],hi,False);L((-8,-34),(8,-34),(22,26,35),3);C(4,-51,1.6,(222,192,85),False)
        limb((-8,-55),(-13,-42),4,3,navy,hi);limb((-13,-42),(-7,-33),3,2.5,navy,hi);C(-7,-33,2.4,skin)
        raise_arm=progress(phase,10,20)*(1-progress(phase,57,67));flash=active_window('police',phase)>=0
        hand=(17+7*raise_arm,-49-3*raise_arm+bob);el=(13+3*raise_arm,-43-7*raise_arm)
        limb((8,-55),el,4,3,navy,hi);limb(el,hand,3,2.5,navy,hi);C(*hand,2.4,skin)
        if raise_arm>.25:
            hx,hy=hand;P([(hx-2,hy-4),(hx+8,hy-4),(hx+8,hy),(hx+2,hy),(hx+1,hy+3),(hx-2,hy+3)],(38,42,54));L((hx,hy-3),(hx+6,hy-3),hi)
            if flash:
                P([(hx+8,hy-2),(hx+13,hy-7),(hx+14,hy-3),(hx+19,hy-2),(hx+14,hy+1),(hx+13,hy+4)],(255,224,127),False);C(hx+10,hy-2,2,(255,255,234),False)
        P([(-4,-62),(4,-62),(4,-56),(-4,-56)],skin);P([(-7,-69),(5,-71),(8,-65),(9,-62),(5,-58),(-3,-58),(-7,-63)],skin);L((3,-65),(7,-66),INK)
        P([(-9,-69),(-10,-76),(2,-79),(10,-74),(8,-69),(13,-67),(3,-67),(-6,-69)],navy);L((-8,-71),(8,-71),hi,2);C(3,-74,1.5,(232,204,95),False)
    elif kind=='car':
        body=(218,224,232);shade=(110,129,150);glass=(48,79,108);dark=(34,44,60)
        P([(-48,-10),(-49,-24),(-40,-30),(-28,-32),(-17,-46),(17,-46),(31,-31),(46,-27),(51,-19),(48,-10)],body)
        P([(-23,-33),(-14,-43),(-2,-43),(-2,-32)],glass);P([(2,-43),(15,-43),(26,-32),(2,-32)],glass);L((-15,-40),(-5,-40),(145,192,214));L((5,-40),(13,-40),(145,192,214))
        P([(-47,-19),(48,-19),(48,-11),(-46,-11)],dark);L((-38,-28),(39,-28),shade,2);L((-3,-31),(-3,-20),shade);L((26,-31),(28,-20),shade);L((8,-26),(14,-26),dark)
        P([(-47,-24),(-41,-24),(-40,-20),(-48,-20)],(207,70,80));P([(41,-25),(49,-23),(49,-19),(40,-19)],(255,245,184));P([(-8,-48),(9,-48),(9,-45),(-8,-45)],dark)
        P([(-8,-48),(0,-48),(0,-45),(-8,-45)],(250,58,76) if int(phase/5)%2==0 else (135,32,55),False);P([(0,-48),(9,-48),(9,-45),(0,-45)],(65,170,255) if int(phase/5)%2 else (37,81,160),False)
        for a in (-31,32):
            C(a,-9,10,dark);C(a,-9,5,(169,181,192))
            for i in range(4):
                th=phase*.32+i*math.pi/2;L((a,-9),(a+4*math.cos(th),-9+4*math.sin(th)),(80,92,110),1)

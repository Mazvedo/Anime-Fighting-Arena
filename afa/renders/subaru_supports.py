"""Original articulated arcade sprites for the six Re:Zero assists.
Coordinates are local to the feet; costume layers and face details follow the animation.
"""
import math
import pygame
INK=(30,25,39)

def draw(s,kind,x,y,phase=0,direction=1,scale=1.0,motion="attack"):
    d=1 if direction>=0 else -1
    zscale=scale*(.83 if kind=='beatrice' else 1.06 if kind=='reinhard' else 1.)
    bob=math.sin(phase*.19)*1.1
    a=math.sin(phase*.23)*.5+.5
    # Entry, casting and recovery poses; hair and hems follow motion.
    act=min(1,max(0,phase/7))*max(0,min(1,(65-phase)/12))
    flow=math.sin(phase*.21)*1.6
    if motion!="attack":
        act=0.;flow=4*math.sin(phase*math.pi) if motion=="jump" else 0.;a=0.
    y+=bob if motion=="attack" else 0.
    def T(p):
        px,py=p
        if motion=="jump":
            k=max(0,1-abs(phase-.5)*2)
            if py>-35:
                px+=(-9 if px<0 else 6)*k*(1+py/35)
                py-=15*k*(1+py/35)
            px+=-py*.12*k
        elif motion=="land":
            py*=1-.13*math.sin(math.pi*phase)
        return round(x+px*zscale*d),round(y+py*zscale)
    def P(pts,c,edge=True):
        q=[T(p) for p in pts];pygame.draw.polygon(s,c,q)
        if edge:pygame.draw.lines(s,INK,True,q,max(1,round(zscale)))
    def L(p,q,c,w=1):pygame.draw.line(s,c,T(p),T(q),max(1,round(w*zscale)))
    def C(p,r,c,edge=False):
        if edge:pygame.draw.circle(s,INK,T(p),max(1,round((r+.6)*zscale)))
        pygame.draw.circle(s,c,T(p),max(1,round(r*zscale)))
    def off(p,x,y):return p[0]+x,p[1]+y
    def limb(p,q,w1,w2,col,sh,hi):
        dx,dy=q[0]-p[0],q[1]-p[1];le=max(.01,math.hypot(dx,dy));nx,ny=-dy/le,dx/le
        def v(p,r):return off(p,nx*r,ny*r)
        P([v(p,w1),v(q,w2),v(q,-w2),v(p,-w1)],col)
        P([v(p,w1),v(q,w2),v(q,w2*.22),v(p,w1*.22)],sh,False)
        L(v(p,-w1*.55),v(q,-w2*.55),hi,.7)
    def hand(p):
        P([off(p,-3,-2),off(p,0,-3),off(p,3,-2),off(p,5,0),off(p,3,3),off(p,-2,3)],skin)
        L(off(p,1,0),off(p,3,1),shade,.65)
    skin=(244,211,188);shade=(191,147,145);pale=(255,236,217)
    black=(46,43,56);dark=(28,26,39);gray=(82,78,100)
    white=(243,241,247);ws=(174,178,200);wh=(255,255,253)
    lil=(155,130,201);ld=(94,76,148);gold=(223,184,88)
    if kind in ('rem','ram'):
        hair,hs,hh,eye=((123,175,230),(65,111,174),(198,230,253),(52,122,187)) if kind=='rem' else ((237,142,180),(162,75,125),(255,201,222),(166,65,106))
        # Purple ribbons behind the layered maid skirt.
        P([(-8,-48),(-16,-36),(-12,-18),(-5,-32)],ld);P([(4,-46),(14,-35),(11,-18),(3,-32)],lil)
        for i in (-1,1):
            step=i*act*math.sin(phase*.3)*2; px=i*5+step
            limb((i*5,-32),(px,-16),3.5,2.9,white,ws,wh);limb((px,-16),(px+i,-3),2.9,2.3,white,ws,wh)
            P([(px+i-3,-5),(px+i+2,-5),(px+i+4,-2),(px+i+7,0),(px+i+6,2),(px+i-4,2)],dark);L((px+i-2,-2),(px+i+3,-2),gray,.8)
        # Far arm, ruffled cuff and black flared dress.
        e=(-11,-47+act*3);h=(-15,-37+act*4);limb((-7,-60),e,4,3,black,dark,gray);limb(e,h,3,3,black,dark,gray);P([off(h,-4,-3),off(h,3,-3),off(h,4,1),off(h,-4,1)],white);hand(off(h,0,3))
        P([(-7,-61),(6,-61),(9,-52),(5,-45),(7,-40),(13+flow,-28),(7,-25),(-10,-25),(-15+flow,-29),(-8,-42),(-6,-47),(-10,-53)],black)
        P([(-7,-43),(-3,-43),(-4,-32),(-10,-29),(-12,-30)],gray,False);P([(5,-43),(9,-35),(11,-29),(6,-28),(4,-34)],dark,False)
        P([(-14+flow,-29),(-10,-28),(-5,-29),(0,-27),(5,-29),(12+flow,-29),(12,-25),(8,-24),(4,-25),(0,-23),(-4,-25),(-8,-24),(-14,-26)],white)
        P([(-5,-44),(5,-44),(6,-38),(7,-33),(4,-30),(-2,-30),(-7,-33)],white);P([(-5,-43),(-2,-42),(-3,-33),(1,-30),(-4,-31),(-7,-34)],ws,False)
        L((-5,-42),(5,-42),gray,.9);L((-7,-34),(-3,-32),wh,.9)
        # White bib, sleeves, lace shoulder trim and bow.
        P([(-8,-61),(-3,-64),(0,-59),(4,-63),(9,-61),(7,-55),(4,-52),(-4,-52),(-8,-56)],white)
        P([(-10,-59),(-12,-56),(-10,-54),(-7,-57),(-6,-61)],white);P([(7,-61),(11,-58),(11,-54),(8,-55),(6,-58)],white)
        P([(-5,-53),(5,-53),(4,-45),(-4,-45)],dark);L((-3,-52),(-2,-46),ws,.8);L((3,-52),(2,-46),ws,.8)
        for yy in (-50,-47):C((0,yy),.7,white)
        P([(-4,-60),(0,-58),(4,-60),(3,-56),(0,-57),(-3,-56)],dark);L((0,-57),(-2,-53),dark);L((0,-57),(2,-53),dark)
        # Moving foreground arm and flared white cuff.
        el=(12+act*4,-50-act*5);p=(17+act*11,-38-act*12+2*a);limb((7,-58),el,4,3.2,black,dark,gray);limb(el,p,3,3.6,black,dark,gray)
        P([off(p,-4,-4),off(p,4,-4),off(p,5,0),off(p,2,2),off(p,-4,1)],white);hand(off(p,2,1))
        # Bob haircut with a single partly covered eye and lace headband.
        face(hair,hs,hh,eye,P,L,C,skin,shade,pale,head_y=-74,mode=kind,flow=flow)
        for i in range(5):
            xx=-9+i*3; yy=-83-2*math.sin(i*math.pi/4);C((xx,yy),1.65,white,True)
        L((-8,-83),(3,-85),white,1.1)
        if kind=='rem':
            L((-6,-77),(-1,-80),lil,1.2);L((-6,-80),(-1,-77),white,.8)
        else:
            L((-5,-80),(0,-77),white,1);L((-5,-77),(0,-80),lil,.8)
        if kind=='rem' and motion=="attack" and phase>0 and act>.15:
            # Stylized magical accessory retained in the assist's animation.
            q=off(p,10+8*a,-15+5*math.sin(phase*.3));L(off(p,2,1),q,(163,181,204),1);C(q,5,(101,119,148),True);C(off(q,-1,-2),2,(208,224,239));
            for i in range(5):
                th=i*math.tau/5+phase*.2;C(off(q,5*math.cos(th),5*math.sin(th)),1.3,(213,229,245),True)
        return
    if kind=='emilia':
        hair=(231,229,243);hs=(159,159,190);hh=(255,255,255)
        # Long layered silver hair and flowing violet-lined mantle.
        P([(-10,-79),(-12,-61),(-17+flow,-38),(-12+flow,-23),(-6,-35),(-2,-63),(6,-77)],hs)
        P([(-9,-76),(-8,-57),(-12+flow,-32),(-9+flow,-26),(-6,-53),(-3,-76)],hair,False)
        P([(-9,-62),(-14,-53),(-18+flow,-16),(-10,-5),(-5,-27),(2,-50),(8,-64)],white);P([(-14,-51),(-17+flow,-17),(-11,-7),(-9,-28)],lil,False)
        for i in (-1,1):
            p=i*5+act*math.sin(phase*.22)*i*1.8;limb((i*5,-37),(p,-18),3.6,3,white,ws,wh);limb((p,-18),(p+i,-2),2.9,2.3,white,ws,wh)
            P([(p+i-3,-4),(p+i+2,-4),(p+i+5,1),(p+i-4,1)],white);L((p+i-3,-2),(p+i+2,-2),ld,.8)
        # Frilled skirt and fitted white/lavender jacket.
        P([(-7,-62),(7,-62),(9,-51),(6,-43),(13,-32),(7,-28),(-10,-28),(-13,-32),(-6,-43),(-9,-52)],white)
        P([(-10,-40),(-5,-39),(-3,-31),(-10,-30),(-13,-32)],ws,False)
        for j in range(2):
            yy=-37+j*5;P([(-11,yy),(-6,yy+2),(-2,yy),(2,yy+2),(7,yy),(12,yy+2),(11,yy+4),(-10,yy+4)],white);L((-10,yy+3),(11,yy+3),lil,.8)
        P([(-5,-57),(0,-54),(5,-57),(5,-43),(-5,-43)],white);L((-5,-57),(-5,-44),lil,1.5);L((5,-57),(5,-44),ld,1.3)
        for yy in (-53,-49,-45):C((1,yy),.75,lil)
        P([(-7,-62),(-3,-65),(0,-61),(4,-65),(8,-62),(4,-58),(0,-59),(-4,-58)],white);C((1,-61),1.5,(65,151,130),True)
        # Wide sleeves with violet trim.
        e=(-11,-49);p=(-14,-34+act*4);limb((-7,-59),e,4.5,4,white,ws,wh);limb(e,p,4,5,white,ws,wh);L(off(p,-4,0),off(p,4,0),lil,2);hand(off(p,0,3))
        e=(13+act*4,-52-act*5);p=(19+act*8,-41-act*10);limb((7,-59),e,4,3.5,white,ws,wh);limb(e,p,3.5,5,white,ws,wh);L(off(p,-4,0),off(p,4,0),lil,2);hand(off(p,1,1))
        face(hair,hs,hh,(132,99,183),P,L,C,skin,shade,pale,-76,'emilia',flow)
        for i in range(5):
            th=i*math.tau/5;C((-8+2*math.cos(th),-82+2*math.sin(th)),1.4,white,True)
        C((-8,-82),.9,lil)
        return
    if kind=='beatrice':
        hair=(233,199,110);hs=(171,133,70);hh=(255,237,169);pink=(188,47,105);ps=(111,36,78);ph=(236,109,160);rose=(249,186,214)
        # Twin drill curls, drawn in overlapping tapered bands.
        for side in (-1,1):
            xx=side*12;P([(xx-4,-89),(xx+4,-91),(xx+8,-83),(xx+7,-64),(xx+2+flow,-52),(xx-4,-58),(xx-5,-75)],hair)
            for j in range(7):
                yy=-84+j*4;ww=5-j*.35;shift=flow*j/9
                P([(xx-ww+shift,yy-2),(xx+ww+shift,yy),(xx+ww-1+shift,yy+3),(xx-ww+1+shift,yy+2)],hair);L((xx-ww+1+shift,yy-1),(xx+ww-1+shift,yy+1),hh,.9);L((xx-ww+1+shift,yy+2),(xx+ww-1+shift,yy+3),hs,.8)
        for i in (-1,1):
            p=i*5;limb((p,-32),(p,-16),3.8,3.2,rose,ps,white);limb((p,-16),(p+i,0),3.2,2.6,rose,ps,white)
            for yy in (-28,-18,-8):L((p-2,yy),(p+2,yy),ps,3)
            P([(p+i-4,-5),(p+i+3,-5),(p+i+6,0),(p+i+4,2),(p+i-4,2)],pink);L((p+i-2,-3),(p+i+3,-3),gold,.9)
        # Ball dress: asymmetric side panels, tiers of scalloped frills.
        P([(-8,-66),(8,-66),(10,-53),(5,-45),(13,-36),(22+flow,-15),(12,-11),(4,-14),(-6,-13),(-18+flow,-15),(-13,-35),(-6,-46),(-10,-55)],pink)
        P([(-8,-44),(-4,-39),(-3,-16),(-13,-15),(-18,-15),(-12,-33)],ps,False);P([(5,-44),(9,-36),(19+flow,-16),(11,-13),(8,-24)],ph,False)
        for j in range(3):
            yy=-37+j*9;w=7+j*4
            P([(-w,yy),(-w+4,yy+2),(-3,yy),(1,yy+2),(5,yy),(w,yy+2),(w+2,yy+7),(w-3,yy+6),(3,yy+8),(-3,yy+6),(-w+2,yy+8),(-w-2,yy+5)],rose)
            L((-w+1,yy+4),(w,yy+5),white,1)
        P([(-5,-58),(5,-58),(4,-45),(-5,-45)],pink);L((-3,-57),(-3,-46),rose,1);L((3,-57),(3,-46),rose,1)
        P([(-10,-65),(-4,-68),(0,-64),(4,-68),(10,-65),(7,-60),(2,-59),(-3,-60),(-8,-59)],white)
        C((0,-63),1.6,gold,True)
        el=(-13,-49);p=(-16,-39);limb((-8,-62),el,5,4,pink,ps,ph);limb(el,p,4,5,pink,ps,ph);L(off(p,-4,0),off(p,4,0),rose,2);hand(off(p,0,2))
        el=(13+act*5,-55-act*4);p=(18+act*9,-47-act*10);limb((8,-62),el,5,4,pink,ps,ph);limb(el,p,4,5,pink,ps,ph);L(off(p,-4,0),off(p,4,0),rose,2);hand(off(p,0,1))
        face(hair,hs,hh,(58,130,177),P,L,C,skin,shade,pale,-78,'beatrice',flow)
        for side in (-1,1):
            xx=side*11;P([(xx-5,-89),(xx,-86),(xx+5,-90),(xx+5,-81),(xx,-84),(xx-5,-81)],rose);C((xx,-85),1.5,gold,True)
        return
    if kind=='reinhard':
        hair=(197,64,56);hs=(121,34,41);hh=(247,121,98);blue=(111,118,166);bd=(71,74,119)
        # Tailcoat lining behind both legs.
        P([(-9,-51),(9,-51),(14+flow,-11),(5,-3),(0,-26),(-5,-3),(-13+flow,-11)],blue)
        for i in (-1,1):
            p=i*6+act*math.sin(phase*.22)*i*3;limb((i*5,-36),(p,-18),4.6,3.8,white,ws,wh);limb((p,-18),(p+i,-3),3.8,3,white,ws,wh)
            P([(p+i-4,-6),(p+i+4,-6),(p+i+4,-1),(p+i+9,0),(p+i+8,3),(p+i-4,3)],bd);L((p+i-3,0),(p+i+7,1),blue,1)
        e=(-11,-51);p=(-12,-40);limb((-8,-67),e,4.6,3.6,white,ws,wh);limb(e,p,3.7,3,white,ws,wh);L(off(p,-3,0),off(p,3,0),blue,2);hand(p)
        P([(-10,-68),(-5,-72),(5,-72),(10,-68),(12,-59),(7,-48),(9,-39),(5,-35),(-8,-36),(-8,-48),(-12,-58)],white)
        P([(-8,-65),(-4,-57),(-6,-40),(-8,-36),(-8,-48),(-12,-58)],ws,False)
        P([(-5,-72),(4,-72),(4,-54),(-2,-51),(-6,-61)],dark);P([(-10,-67),(-5,-71),(0,-58),(-5,-55),(-10,-61)],blue);P([(5,-71),(10,-66),(11,-61),(1,-52),(0,-57)],white);L((5,-70),(1,-57),blue,1.4)
        P([(-8,-48),(8,-48),(8,-45),(-8,-45)],gold);C((1,-46),1.9,bd,True)
        P([(-6,-43),(4,-43),(5,-31),(-6,-31)],white);L((-6,-43),(-6,-31),blue,1.6);L((4,-43),(5,-31),blue,1.5)
        e=(12+act*4,-58-act*6);p=(20+act*8,-44-act*12);limb((8,-65),e,4.5,3.5,white,ws,wh);limb(e,p,3.5,3,white,ws,wh);L(off(p,-3,0),off(p,3,0),blue,2);hand(p)
        # Decorative scabbard at the hip.
        P([(-10,-50),(-6,-51),(-17+flow,-15),(-20+flow,-14)],bd);L((-9,-48),(-18+flow,-16),gold,1)
        face(hair,hs,hh,(80,137,186),P,L,C,skin,shade,pale,-81,'reinhard',flow)
        if phase>0 and act>.15:
            # Fantasy sword silhouette, purely a game sprite accent.
            q=off(p,23+8*a,-21-6*a);P([off(p,-1,2),off(p,-3,-2),off(q,-1,-2),q,off(q,0,3)],(210,223,238));L(off(p,-1,-1),q,wh,1);L(off(p,-4,-4),off(p,5,4),gold,2)
        return
    if kind=='echidna':
        hair=(236,235,245);hs=(157,159,184);hh=(255,255,255);dress=(57,54,61);ds=(33,31,40);dh=(90,88,98)
        # Full-length flowing hair behind the black dress.
        P([(-10,-91),(-14,-69),(-16+flow,-37),(-12+flow,-19),(-6,-33),(-2,-65),(8,-89)],hs)
        P([(-10,-87),(-10,-65),(-13+flow,-39),(-9+flow,-24),(-6,-48),(-3,-88)],hair,False);L((-8,-86),(-10+flow,-35),hh,.9)
        P([(-7,-74),(7,-74),(10,-62),(6,-44),(9,-22),(14+flow,-5),(22+flow,0),(11,4),(-9,4),(-20+flow,0),(-11,-12),(-8,-34),(-6,-44),(-10,-61)],dress)
        P([(-7,-44),(-4,-43),(-6,-17),(-13,1),(-19,0),(-11,-12)],ds,False);P([(5,-44),(7,-25),(14+flow,-5),(20+flow,0),(11,2),(6,-13)],dh,False)
        P([(-19+flow,0),(-9,1),(0,2),(11,1),(21+flow,0),(19,3),(9,5),(-11,5),(-20,3)],white)
        for j in range(4):
            xx=-5+j*3;L((xx,-38),(xx*1.6+flow*.6,1),ws,.7)
        P([(-11,-72),(-4,-75),(0,-70),(5,-75),(11,-72),(14,-58),(6,-59),(0,-64),(-6,-59),(-14,-58)],ds)
        P([(-4,-70),(0,-66),(4,-70),(4,-64),(0,-61),(-4,-64)],dh);C((0,-67),1.4,white,True)
        for i in (-1,1):
            el=(i*(13+act*4),-60-act*2);p=(i*(19+act*8),-42-act*10+2*a);limb((i*8,-69),el,4.7,3.4,dress,ds,dh);limb(el,p,3.4,4.5,dress,ds,dh);L(off(p,-4,-1),off(p,3,1),white,1);hand(off(p,0,2))
        face(hair,hs,hh,(75,66,83),P,L,C,skin,shade,pale,-84,'echidna',flow)
        # Butterfly-shaped turquoise hairpin.
        P([(-9,-88),(-14,-91),(-13,-86),(-9,-84),(-12,-80),(-8,-82)],(31,72,76));L((-12,-88),(-10,-85),(104,212,183),1)
        return

def face(hair,hs,hh,eye,P,L,C,skin,shade,pale,head_y,mode,flow):
    def Q(pts,c,edge=True):P([(x,y+head_y) for x,y in pts],c,edge)
    def A(p,q,c,w=1):L((p[0],p[1]+head_y),(q[0],q[1]+head_y),c,w)
    # A turned head: narrow far cheek, forehead, visible eye, chin and neck.
    Q([(-4,4),(4,4),(4,11),(-4,11)],skin)
    Q([(-9,-6),(-6,-11),(3,-12),(8,-8),(9,-3),(10,0),(8,2),(7,6),(2,9),(-5,7),(-9,1)],skin)
    Q([(-9,-5),(-6,-3),(-5,4),(2,9),(-5,7),(-9,1)],shade,False)
    Q([(3,-6),(7,-4),(8,0),(7,3),(4,1)],pale,False)
    if mode=='reinhard':
        Q([(-9,2),(-11,-5),(-13,-10),(-8,-10),(-10,-15),(-5,-14),(-3,-18),(0,-15),(4,-18),(6,-13),(11,-15),(10,-10),(13,-8),(9,-4),(6,-7),(4,-5),(1,-9),(-2,-5),(-4,-8),(-7,0)],hair)
        Q([(-10,-9),(-5,-14),(-3,-16),(0,-13),(4,-16),(6,-12),(8,-12),(4,-9),(-1,-10),(-5,-7)],hh,False)
        A((-7,-11),(-3,-7),hs,.8);A((3,-13),(6,-8),hs,.8)
    elif mode in ('emilia','echidna'):
        Q([(-10,4),(-12,-4),(-11,-11),(-6,-16),(1,-18),(8,-15),(11,-9),(10,-4),(7,-8),(4,-4),(1,-10),(-1,-4),(-4,-8),(-6,-1),(-6,10),(-9+flow*.3,20),(-10,6)],hair)
        Q([(-9,-10),(-5,-15),(2,-16),(7,-14),(8,-10),(4,-13),(-1,-12),(-5,-8)],hh,False)
        A((-8,-8),(-8+flow*.3,16),hs,.8);A((2,-14),(5,-6),hs,.7)
        Q([(8,-7),(10,-4),(9,8),(6+flow*.4,16),(6,5)],hair)
        A((8,-4),(7+flow*.4,13),hh,.8)
    else:
        # Maid bangs deliberately cover the far eye. Beatrice has a central part.
        Q([(-10,3),(-12,-4),(-11,-11),(-7,-16),(0,-18),(7,-16),(11,-10),(10,-4),(7,-6),(5,-9),(3,-3),(0,-8),(-2,0),(-5,4),(-8,5)],hair)
        Q([(-10,-10),(-6,-15),(0,-16),(6,-14),(7,-11),(2,-13),(-3,-10),(-6,-6)],hh,False)
        A((-6,-12),(-5,0),hs,.75);A((0,-14),(-2,-5),hs,.75);A((6,-13),(7,-8),hs,.7)
        if mode=='ram':
            Q([(-10,-11),(-5,-15),(0,-13),(5,-8),(3,1),(0,-3),(-2,4),(-7,5)],hair);A((-5,-12),(1,-3),hs,.75)
        if mode=='beatrice':Q([(-6,-7),(-3,-5),(-3,0),(-6,3),(-7,-1)],skin,False)
    Q([(2,-3),(7,-4),(7,-1),(4,0)],(255,250,245),False);A((2,-4),(8,-5),INK,1);A((5,-3),(5,-1),eye,1)
    A((3,5),(7,4),(147,94,103),.75)

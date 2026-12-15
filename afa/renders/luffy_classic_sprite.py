"""Post-timeskip Luffy outfit. Parts follow the existing articulated skeleton."""
import math

INK=(32,22,29); SKIN=(237,180,137); SHADE=(177,110,81); LIGHT=(255,211,166)
RED=(184,37,51); RSH=(108,22,38); RH=(229,68,76)
BLUE=(40,105,195); BSH=(24,56,119); BH=(65,151,229)
GOLD=(239,192,57); GSH=(165,108,29); GH=(255,228,112)

def axis(a,b):
    x,y=b[0]-a[0],b[1]-a[1]; n=max(.01,math.hypot(x,y))
    return lambda t,w:(a[0]+x*t-y/n*w,a[1]+y*t+x/n*w)

def draw_part(surf,T,S,J,pose,part,key='f',dark=False,costume='base'):
    RED,RSH,RH = {'dressrosa':((27,30,57),(15,17,36),(52,57,91)), 'wano':((203,58,35),(120,31,27),(242,95,57)), 'onigashima':((161,38,48),(95,25,36),(213,66,73))}.get(costume,((184,37,51),(108,22,38),(229,68,76)))
    BLUE,BSH,BH = ((199,139,65),(115,73,36),(233,177,93)) if costume=='onigashima' else ((44,83,159),(24,47,105),(75,116,195)) if costume=='dressrosa' else ((40,105,195),(24,56,119),(65,151,229))
    GOLD,GSH,GH = ((117,77,167),(70,42,109),(164,120,212)) if costume=='onigashima' else ((239,192,57),(165,108,29),(255,228,112))

    pts=costume.startswith('pts')
    pts_style=costume.removesuffix('_gear2')
    no_hat=pts_style in ('pts_sabaody','pts_marineford')
    closed=pts_style in ('pts_romance_dawn','pts_marineford')
    SKIN,SHADE,LIGHT=((244,151,155),(186,89,105),(255,195,188)) if pts and costume.endswith('_gear2') else ((237,180,137),(177,110,81),(255,211,166))
    if pts:
        BLUE,BSH,BH=(40,40,49),(22,22,30),(68,69,82)
        RED,RSH,RH=(199,38,46),(123,24,37),(239,67,71)
        if pts_style=='pts_sabaody':
            RED,RSH,RH=(29,80,158),(18,43,96),(60,126,207)
        elif pts_style=='pts_romance_dawn':
            BLUE,BSH,BH=(37,94,183),(22,49,110),(73,148,231)
        elif pts_style=='pts_marineford':
            RED,RSH,RH=(241,186,46),(155,95,24),(255,224,105)
            BLUE,BSH,BH=(187,39,49),(110,23,35),(235,75,79)
    import pygame
    d=pygame.draw
    def p(pts,c,edge=True):
        q=[T(v) for v in pts]; d.polygon(surf,c,q)
        if edge:d.lines(surf,INK,True,q,max(1,round(S)))
    def l(a,b,c,w=1):d.line(surf,c,T(a),T(b),max(1,round(S*w)))
    def dot(a,r,c):d.circle(surf,c,T(a),max(1,round(S*r)))
    def seg(a,b,w0,w1,c,sh,hi):
        f=axis(a,b)
        p([f(0,-w0),f(.3,-w0),f(.8,-w1),f(1,-w1),f(1,w1),f(.6,w1),f(0,w0)],c)
        p([f(.06,w0*.25),f(.32,w0*.8),f(.85,w1*.8),f(.96,w1*.32),f(.58,0)],sh,False)
        p([f(.1,-w0*.67),f(.36,-w0*.65),f(.8,-w1*.62),f(.61,-w1*.2),f(.25,-w0*.17)],hi,False)
        return f
    def flower(c,r):
        x,y=c
        for i in range(8):
            t=i*math.tau/8;dot((x+math.cos(t)*r*.76,y+math.sin(t)*r*.76),r*.43,(250,211,66))
        dot(c,r*.76,(222,121,37))
        l((x-r*.44,y-r*.44),(x+r*.44,y+r*.44),(111,63,39),.7)
        l((x+r*.44,y-r*.44),(x-r*.44,y+r*.44),(111,63,39),.7)
    def blue_patch(pts,c,r):
        p(pts,(139,200,216))
        dot(c,r,(31,122,175))
        for i in range(5):
            t=i*math.tau/5;dot((c[0]+math.cos(t)*r*1.65,c[1]+math.sin(t)*r*1.25),.75,(35,116,157))
    if part=='backdrop':
        hip=J['hip'];sh=J['sh'];tx,ty=J['tdir']
        if costume=='onigashima':
            flutter=math.sin(float(pose.get('lf_phase',0))*.17+float(pose.get('lean',0))*.085)*3
            reach=18+min(16,abs(float(pose.get('lean',0)))*.4)
            x,y=sh;hx,hy=hip
            p([(x+5,y-7),(x-5,y-10),(x-13,y-5),(hx-reach*.85,hy+4),(hx-reach-9,hy+27+flutter),(hx-reach*.5,hy+31),(hx+3,hy+25),(x+7,y+3)],(25,24,33))
            p([(x-7,y-3),(hx-reach*.5,hy+12),(hx-reach-5,hy+24+flutter),(hx-reach*.52,hy+28),(hx-3,hy+22)],(43,44,59),False)
            p([(x-9,y),(hx-reach*.65,hy+13),(hx-reach-5,hy+24+flutter),(hx-reach*.75,hy+14)],(64,64,80),False)
            l((x-5,y-4),(hx-reach*.72,hy+23), (15,15,22))
        elif costume=='wano':
            # Straw hat tied on the back rather than on the head.
            x,y=sh; c=(x-10,y+5)
            dot(c,10,INK);dot(c,9,(193,145,76));dot(c,6,(235,193,110));dot(c,4,(218,170,87))
            for i in range(7):
                a=i*math.tau/7;l((c[0]+6*math.cos(a),c[1]+6*math.sin(a)),(c[0]+8*math.cos(a),c[1]+8*math.sin(a)),(139,96,54))
            l((c[0]-4,c[1]+4),(c[0]+5,c[1]+4),(155,40,47),2)
        return
    if part=='arm':
        a=J['sh']; e=J['e'+key]; h=J['h'+key]
        coated=not pts and ((pose.get('luffy_buso_arm') and (key=='f' or pose.get('luffy_buso_both_arms'))) or (key=='b' and pose.get('lf_haki_back')))
        skin=SHADE if dark else SKIN
        black=(19,17,25); crimson=(136,27,49); shine=(232,139,158)
        # Sleeve ends at a fixed distance from the shoulder, even with extended limbs.
        length=math.hypot(e[0]-a[0],e[1]-a[1]); t=min(1.,(8.5 if costume=='dressrosa' else 12)/max(.01,length))
        sleeve_end=(a[0]+(e[0]-a[0])*t,a[1]+(e[1]-a[1])*t)
        if pts:seg(a,e,3.5,3.1,skin,SHADE,LIGHT)
        elif t<.999:seg(sleeve_end,e,3.2,3.0,black if coated else skin,crimson if coated else SHADE,shine if coated else LIGHT)
        f=seg(e,h,3.2,2.4,black if coated else skin,crimson if coated else SHADE,shine if coated else LIGHT)
        if not pts:
            g=seg(a,sleeve_end,4.4,4.0,RSH if dark else RED,RSH,RH)
            l(g(.78,-3.4),g(.78,3.4),RH if not dark else RED)
        if costume=='dressrosa':
            flower(g(.40,0),2.3)
        if costume=='wano':
            p([g(.43,-3.7),g(.96,-5.6),g(1,5.6),g(.43,3.7)],RED)
            blue_patch([g(.72,-3.1),g(.98,-4.1),g(.98,4.1),g(.72,3.1)],g(.85,0),1.35)
        if not pts and t>=.999 and costume not in ('dressrosa','wano'):
            p([f(0,-3.7),f(.15,-4.0),f(.24,-4.6),f(.24,4.6),f(.15,3.8),f(0,3.7)],RSH if dark else RED)
        r=max(2.5,float(pose.get('fist_'+key,3.8)))
        # Articulated fist: distinct knuckles instead of a solid round ball.
        u=axis(e,h)
        dx,dy=h[0]-e[0],h[1]-e[1]; n=max(.01,math.hypot(dx,dy));dx/=n;dy/=n
        def F(x,y):return(h[0]+r*(dx*x-dy*y),h[1]+r*(dy*x+dx*y))
        p([F(-.85,-.64),F(-.25,-.94),F(.55,-.93),F(1.0,-.45),F(.95,.50),F(.40,.90),F(-.45,.78),F(-.88,.40)],black if coated else skin)
        p([F(-.65,-.50),F(-.15,-.81),F(.54,-.71),F(.60,-.30),F(-.13,-.10)],crimson if coated else LIGHT,False)
        if coated:
            l(F(-.25,-.76),F(.24,-.71),shine)
            if r>=18:
                outline=(75,88,105); highlight=(120,140,157)
                p([F(-.86,-.55),F(-.55,-.82),F(-.18,-.91),F(.35,-.86),F(.69,-.68),F(.88,-.39),F(.86,.48),F(.48,.78),F(-.42,.76),F(-.85,.38)],(17,23,32),False)
                l(F(-.82,-.55),F(-.52,-.82),outline,2);l(F(-.52,-.82),F(.30,-.86),outline,2)
                l(F(-.78,.48),F(.40,.79),outline,2)
                p([F(-.48,-.68),F(-.20,-.76),F(.02,-.58),F(-.10,-.42),F(-.38,-.40)],(73,96,119),False)
                p([F(-.40,-.66),F(-.20,-.70),F(-.13,-.58),F(-.29,-.53)],highlight,False)
                for v in (-.57,-.18,.21,.56):
                    p([F(.38,v-.14),F(.73,v-.15),F(.91,v-.05),F(.90,v+.13),F(.57,v+.16),F(.37,v+.06)],(27,35,45),False)
                    l(F(.40,v-.12),F(.73,v-.13),outline);l(F(.73,v-.13),F(.89,v-.03),outline)
                l(F(-.40,.36),F(-.09,.19),outline,2);l(F(-.09,.19),F(.26,.38),outline,2)
            if r>=10:
                l(F(-.72,-.47),F(-.32,-.76),(91,94,110),2)
                for v in (-.55,-.1,.35):
                    l(F(.15,v),F(.64,v-.08),(76,77,91),1.5)
                    l(F(.65,v-.08),F(.82,v+.10),(115,112,128))
        if r<18:
            for v in (-.35,.03,.40):l(F(.50,v),F(.85,v),crimson if coated else SHADE)
    elif part=='leg':
        a,n,z,toe=[J[k+key] for k in ('hj','k','a','toe')]
        length=math.hypot(n[0]-a[0],n[1]-a[1]);t=min(1.,17/max(.01,length)); cuff=(a[0]+(n[0]-a[0])*t,a[1]+(n[1]-a[1])*t)
        coated=not pts and key=='f' and pose.get('luffy_buso_leg'); base=(19,17,25) if coated else SHADE if dark else SKIN; sh=(125,25,48) if coated else SHADE; hi=(215,100,127) if coated else LIGHT
        if t<.999:seg(cuff,n,3.6,3.1,base,sh,hi)
        f=seg(a,cuff,5.2,4.5,BSH if dark else BLUE,BSH,BH)
        seg(n,z,3.3,2.1,base,sh,hi)
        if costume=='wano':
            # Two articulated panels follow each leg; the lower hem stays above the sandal.
            a2=axis(n,z); t2=min(1.,14/max(.01,math.dist(n,z))); end=a2(t2,0)
            upper=axis(a,n); lower=axis(n,end)
            p([upper(-.02,-5),upper(.25,-6.2),upper(.95,-7),upper(1,7),upper(.3,6.3),upper(-.02,5)],RSH if dark else RED)
            p([lower(-.12,-6.7),lower(.70,-7.6),lower(1,-7.7),lower(1,7.7),lower(.65,7.6),lower(-.12,6.8)],RSH if dark else RED)
            l(lower(.03,-3.5),lower(.91,-4.8),RH)
            l(upper(.15,3.2),upper(.93,4.7),RSH)
            blue_patch([lower(.29,-5.4),lower(.90,-5.8),lower(.95,3.2),lower(.33,3.6)],lower(.64,-.8),2.5)
        else:
            for i in range(5):
                q=f(.98,(i-2)*2);dot(q,2.1,(150,158,169));dot((q[0]-.3,q[1]-.6),1.6,(244,242,230))
        g=axis(z,toe)
        p([g(-.28,-2.4),g(.65,-2.3),g(1.15,-1.4),g(1.28,1.3),g(.65,2.4),g(-.3,1.8)],(164,119,66))
        p([g(-.16,-1.6),g(.65,-1.8),g(1.1,-.7),g(.98,1),g(.1,1.2)],base,False)
        l(g(.25,-1.9),g(.55,0),INK,1.4);l(g(.55,0),g(.15,1.9),INK,1.4)
        l(g(.6,-1),g(.93,-.5),SHADE)
    elif part=='torso':
        hip=J['hip']; tx,ty=J['tdir']
        def B(x,y):return (hip[0]-ty*x-tx*y,hip[1]+tx*x-ty*y)
        def q(pts,c,edge=True):p([B(*v) for v in pts],c,edge)
        q([(-6,-2),(-9,-13),(-9,-21),(-5,-25),(4,-25),(9,-20),(8,-12),(6,-2)],SKIN)
        q([(-8,-21),(-3,-23),(-1,-17),(-5,-13),(-8,-14)],SHADE,False)
        q([(1,-22),(6,-22),(8,-18),(5,-15),(1,-17)],LIGHT,False)
        for y in (-12,-8,-4):
            l(B(-1,y),B(5,y+1),SHADE);l(B(1,y-1),B(5,y-1),LIGHT)
        if pts:
            # Closed sleeveless vests: full fabric panels, collar, seam and buttons.
            if closed:
                q([(-8,-22),(-5,-25),(-1,-24),(1,-20),(4,-24),(8,-22),(8,-17),(7,-11),(7,-3),(8,0),(-7,0),(-9,-1),(-10,-12)],RED)
                q([(-8,-20),(-5,-20),(-6,-9),(-7,-2),(-8,-5)],RH,False)
                q([(5,-20),(7,-18),(6,-10),(7,-1),(4,-1),(4,-12)],RSH,False)
                l(B(1,-19),B(0,-1),RSH)
                l(B(-6,-1),B(6,-1),RSH)
                for y in (-17,-12,-7,-3):dot(B(1.6,y),.85,(246,211,93) if pts_style!='pts_marineford' else (165,99,32))
                q([(-7,-2),(7,-2),(7,2),(-7,2)],BLUE)
                l(B(-5,0),B(5,0),BH)
                return
            # Short sleeveless vest, clean pre-timeskip chest, no sash.
            q([(-8,-22),(-5,-25),(-1,-24),(-2,-16),(-3,-4),(-5,0),(-9,-1),(-10,-12)],RED)
            q([(-8,-19),(-6,-19),(-7,-8),(-8,-3),(-9,-6)],RH,False)
            q([(4,-24),(8,-22),(8,-17),(6,-12),(6,-5),(8,0),(4,0),(3,-12)],RED)
            for y in (-18,-13,-8,-3):dot(B(-3.8,y),.8,(246,200,68))
            q([(-7,-2),(7,-2),(7,2),(-7,2)],BLUE)
            l(B(-5,0),B(5,0),BH)
            return
        l(B(-3,-20),B(5,-13),(164,83,74),2);l(B(5,-20),B(-2,-13),(164,83,74),2)
        q([(-9,-22),(-5,-25),(-1,-24),(-3,-17),(-4,-9),(-4,1),(-10,4),(-11,-4),(-10,-13)],RED)
        q([(-9,-20),(-7,-20),(-8,-8),(-9,0),(-10,-4)],RH,False)
        q([(4,-24),(8,-23),(10,-20),(10,-13),(9,-4),(11,3),(5,1),(4,-9),(6,-18)],RED)
        if costume=='dressrosa':
            for x,y,r in ((-7,-19,2.1),(-7,-10,2.2),(-8,-2,2.1),(7,-17,1.9),(7,-7,2.1)):
                flower(B(x,y),r)
        elif costume=='wano':
            l(B(-7,-22),B(-2,-8),RH,1.5);l(B(7,-20),B(1,-3),RSH,1.5)
            blue_patch([B(-10,-12),B(-5,-11),B(-5,-5),B(-10,-3)],B(-7,-8),1.5)
            l(B(-5,-22),B(-3,-24),(216,171,88))
        else:
            for y in (-18,-13,-8,-3):dot(B(-4.7,y),.85,(245,204,82) if costume=="onigashima" else GOLD)
        if costume=='onigashima':
            # Raised dark collar over the back shoulder, clear of the face.
            q([(-11,-21),(-12,-30),(-8,-29),(-3,-24),(-4,-18),(-8,-17)],(39,40,54))
            q([(-11,-29),(-8,-27),(-5,-23),(-6,-19),(-8,-20)],(69,70,87),False)
            q([(6,-24),(9,-29),(11,-28),(12,-21),(9,-18),(7,-20)],(30,30,42))

        q([(-8,-3),(7,-3),(8,2),(-7,3)],GOLD)
        l(B(-7,-2),B(6,-1),GH);l(B(-6,1),B(7,0),GSH)
        if costume=='onigashima':
            q([(-7,0),(-13,6),(-16,20),(-20,29),(-13,31),(-7,25),(-3,7),(-3,0)],GOLD)
            l(B(-9,5),B(-15,26),GH);l(B(-6,5),B(-10,27),GSH)
        elif costume=='wano':
            # Obi and a small decorative wrapped scabbard, kept sheathed.
            q([(-7,0),(-11,4),(-16,15),(-13,17),(-6,5)],GOLD)
            l(B(-6,-2),B(-8,2),GH)
            l(B(-10,-7),B(-17,21),INK,3.0);l(B(-10,-7),B(-17,21),(139,92,172),2.1)
            for j in range(6):l(B(-10-j*.9,-7+j*4),B(-8-j*.9,-5+j*4),(205,175,223))
            l(B(-13,-1),B(-7,1),(186,181,161),2.1)
        else:
            q([(-6,0),(-14,4),(-20,3),(-21,7),(-14,9),(-6,4)],GOLD)
            l(B(-19,5),B(-11,6),GH)
    else:
        h=J['head']
        def q(pts,c,edge=True):p([(h[0]+x,h[1]+y) for x,y in pts],c,edge)
        def ll(a,b,c,w=1):l((h[0]+a[0],h[1]+a[1]),(h[0]+b[0],h[1]+b[1]),c,w)
        q([(-4,5),(4,5),(5,10),(-3,10)],SHADE)
        q([(-7,-6),(-4,-9),(3,-9),(7,-6),(7,-2),(10,1),(7,2),(7,5),(4,8),(-1,9),(-6,5),(-8,0)],SKIN)
        q([(-7,0),(-4,-2),(-2,1),(-4,4),(-6,3)],SHADE,False)
        q([(-8,2),(-10,-3),(-8,-7),(-11,-8),(-6,-10),(-4,-13),(0,-10),(4,-12),(6,-9),(9,-8),(7,-5),(4,-6),(2,-4),(0,-6),(-3,-3),(-5,2)],(23,22,28))
        q([(-7,-7),(-3,-9),(2,-8),(-1,-6)],(59,56,62),False)
        q([(1,-3),(6,-3),(7,-1),(6,1),(2,1)],INK,False)
        q([(2,-2),(6,-2),(6,0),(3,0)],(254,250,238),False)
        ll((5,-2),(5,0),INK);ll((1,-4),(6,-4),INK);ll((2,2),(5,2),(146,80,65));ll((3,2),(3,3),(146,80,65))
        q([(1,4),(6,3),(7,4),(5,6),(2,6)],INK,False)
        ll((2,4),(6,4),(254,246,229))
        if costume=='wano':
            q([(-9,-8),(-13,-12),(-10,-11),(-8,-17),(-5,-11),(-2,-15),(0,-9)],(23,22,28))
            dot((h[0]-9,h[1]-7),3.3,(23,22,28))
            return
        if no_hat:
            return
        # Rounded straw crown, red ribbon and broad brim.
        q([(-9,-8),(-8,-12),(-5,-15),(-1,-16),(4,-15),(7,-12),(8,-8)],(222,178,101))
        q([(-7,-12),(-4,-14),(1,-15),(4,-14),(4,-11),(-4,-11)],(250,216,143),False)
        for x,y in ((-5,-13),(-2,-14),(2,-13),(5,-11)):
            ll((x,y),(x+.6,y+1),(174,124,68))
        q([(-9,-10),(8,-10),(9,-7),(-9,-7)],(184,37,51))
        ll((-7,-9),(6,-9),(229,68,76))
        q([(-13,-8),(-8,-7),(8,-7),(13,-5),(11,-4),(-12,-5)],(221,179,105))
        ll((-11,-7),(10,-5),(255,225,151))


def attack_fx(surf,T,S,J,pose):
    """Animated arcade streaks, wind rings, flame ribbons and Haki sparks."""
    import pygame
    k=pose.get('lf_fx'); a=float(pose.get('lf_power',0)); ph=float(pose.get('lf_phase',0))
    if not k or a<.06:return
    d=pygame.draw; fx=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
    def line(pts,c,w=1):d.lines(fx,c,False,[T(pt) for pt in pts],max(1,round(w*S)))
    def poly(pts,c):d.polygon(fx,c,[T(pt) for pt in pts])
    def circle(pt,r,c,w=0):d.circle(fx,c,T(pt),max(1,round(r*S)),max(1,round(w*S)) if w else 0)
    tip=J['toef'] if k in ('kick','sweep','axe','highkick') else J['hb'] if k=='back' else J['head'] if k=='head' else J['hf']
    if k in ('rush','lowrush','firerush','bigrush') and int(pose.get('lf_beat',0))%2:tip=J['hb']
    origin=J['hjf'] if k in ('kick','sweep','axe','highkick') else J['sh']; dx,dy=tip[0]-origin[0],tip[1]-origin[1]; length=max(1,math.hypot(dx,dy));ux,uy=dx/length,dy/length
    def pt(x,y):return(tip[0]+ux*x-uy*y,tip[1]+uy*x+ux*y)
    power=min(1.,a); al=round(220*power)
    for i in range(7):
        q=(i-3)*3.8; r=14+((i*7+ph*4)%25);line([pt(-r-6,q),pt(3+5*math.sin(ph+i),q*.65)],(255,245,218,al),1)
    if k in ('kick','sweep','axe','highkick','double','big','roc','head'):
        for i in range(2):
            radius=(12+i*7+ph%5)*power
            pts=[pt(math.cos(t)*radius*.5,math.sin(t)*radius) for t in [(-1.3+j*2.6/16) for j in range(17)]]
            line(pts,(255,250,235,al//(i+1)),2 if i==0 else 1)
    if k in ('fire','firerush','roc'):
        radius=float(pose.get('fist_f',5.5))+5
        for i in range(16):
            q=(i-7.5)*radius/7.5; wav=math.sin(ph+i*1.7);tail=12+(i%5)*6+7*wav
            poly([pt(-4,q),pt(-tail,q+wav*5),pt(-tail*.48,q*.65-3),pt(6,q*.56)],(250,72+7*(i%5),22,al))
            poly([pt(-2,q*.6),pt(-tail*.68,q*.55),pt(4,q*.25)],(255,203,65,al))
        for i in range(14):
            back=(i*11+ph*7)%55; q=math.sin(i*2.1+ph)*radius*1.8
            circle(pt(-back,q),1+(i%3==0),(255,232,130,max(20,al-int(back*2))))
    if k=='roc':
        for i in range(7):
            ang=i*math.tau/7+ph*.2;r=25+7*math.sin(ph+i);pts=[(tip[0]+math.cos(ang+j*.2*(-1 if j%2 else 1))*(r+j*7),tip[1]+math.sin(ang+j*.2*(-1 if j%2 else 1))*(r+j*7)) for j in range(5)]
            line(pts,(238,29,54,al),4);line(pts,(23,14,23,al),2)
    if k in ('rush','lowrush','firerush','bigrush'):
        supermode=pose.get('lf_super',0); giant=supermode==2; count=15 if supermode else 7
        beat=int(pose.get('lf_beat',0)); sub=float(pose.get('lf_sub',0))
        # Multiple residual silhouettes, fan-shaped not parallel straight lines.
        for i in range(5 if supermode else 3):
            u=(i*.19+sub*.4)%1.; yy=(i-2)* (15 if giant else 8)
            x=origin[0]+(tip[0]-origin[0])*(.30+.62*u);y=origin[1]+(tip[1]-origin[1])*u+yy
            r=(18 if giant else 5.6)*(1-.35*u)
            p0=(x-r*1.1,y-r*.65);p1=(x+r*.66,y-r*.74);p2=(x+r,y);p3=(x+r*.65,y+r*.60);p4=(x-r*.72,y+r*.54)
            poly([p0,p1,p2,p3,p4],(23,33,47,int(al*.32)) if giant else (223,164,143,int(al*.43)))
            line([p0,p1,p2,p3],(124,146,167,int(al*.65)) if giant else (255,213,191,int(al*.74)),1)
            for j in range(3):line([(x-r-24-j*8,y+(j-1)*3),(x-r*.4,y+(j-1)*3)],(255,247,240,int(al*.55)),1)
        # Dense torn vapor trails, distinct pointed curls and feathered ribbons.
        for i in range(count):
            u=(i*.161+ph*.032)%1.; side=math.sin(i*2.35+ph*.18)
            x=origin[0]+(tip[0]-origin[0])*(.20+.94*u);y=origin[1]+(tip[1]-origin[1])*u+side*(28 if giant else 20 if supermode else 11)
            wide=(7+9*u if giant else 4+6*u if supermode else 2+3*u)*power
            tail=(30+35*u if giant else 18+28*u if supermode else 13+12*u)
            # Long jagged profile with swept spikes; no uniform circle cloud.
            poly([(x+wide,y),(x-wide*.5,y-wide),(x-tail*.42,y-wide*.82),(x-tail*.8,y-wide*1.8),(x-tail*.54,y-2),(x-tail,y+wide*.5),(x-tail*.35,y+wide*.35),(x-wide*.25,y+wide*.78)],(255,251,244,int(al*(.9 if supermode else .64))))
            if supermode:
                pts=[(x-wide*.8+math.cos(j*.35+ph*.12)*wide*1.4,y+math.sin(j*.35+ph*.12)*wide) for j in range(13)]
                line(pts,(255,255,252,int(al*.86)),2)
        if supermode:
            for i in range(10):
                yy=origin[1]+(i-4.5)*4;xx=origin[0]-8-(i*7+beat*11)%25
                poly([(xx-40,yy),(xx+24,yy-1),(xx+16,yy+2)],(241,22,36,int(al*.9)))
                if i%2:line([(xx-10,yy+1),(xx+28,yy)],(255,224,207,al),1)
        if pose.get('lf_final'):
            for i in range(12):
                ang=i*math.tau/12;ux2=math.cos(ang);uy2=math.sin(ang)
                poly([(tip[0]+ux2*8,tip[1]+uy2*8),(tip[0]+ux2*59,tip[1]+uy2*59),(tip[0]+ux2*15-uy2*4,tip[1]+uy2*15+ux2*4)],(255,155,43,al))
    if pose.get('lf_super')==2:
        # Keep the giant black fists readable: the white wake trails behind the body.
        fx.blit(surf,(0,0));surf.fill((0,0,0,0));surf.blit(fx,(0,0))
    else:surf.blit(fx,(0,0))

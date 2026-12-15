"""Original pixel geometry and stylized red temporal VFX for Diavolo."""
import math
import pygame
from renders import jojo_gojo_style as gs
from stand_motion import position,smooth
OUT=(24,16,30)
def star(s,x,y,r,phase=0):
    for c,f in (((177,19,49,150),1.2),((242,63,34,230),1),((255,158,54,255),.75),((255,233,145,255),.45),((255,255,235,255),.22)):
        pts=[]
        for i in range(20):
            a=i*math.tau/20+phase*.1;rr=r*f*(1 if i%2==0 else .26);pts.append((round(x+math.cos(a)*rr),round(y+math.sin(a)*rr)))
        pygame.draw.polygon(s,c,pts)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA);B=rig.get('scale',1.06);dx=anchor[0];dy=anchor[1]-extent(J)*B if pose.get('ground',True) else anchor[1]-36
    def T(p):return round((dx+p[0]*B)*scale),round((dy+p[1]*B)*scale)
    def O(p,x,y):return p[0]+x,p[1]+y
    def P(p,pts,c,edge=True):gs.polygon(s,[T(O(p,*v)) for v in pts],c,edge,scale)
    def poly(pts,c,edge=True):gs.polygon(s,[T(v) for v in pts],c,edge,scale)
    def L(a,b,c,w=1):pygame.draw.line(s,c,T(a),T(b),max(1,round(w*scale)))
    def D(p,r,c,w=0):gs.disc(s,T(p),max(1,round(r*B*scale)),c,max(1,round(w*scale)) if w else 0)
    def limb(a,b,wa,wb,c,hi):gs.limb(s,T,a,b,wa,wb,c,hi,scale)
    hip,ch,sh,h=(J[x] for x in ('hip','chest','sh','head'));u=pose.get('diav_u',0.);k=pose.get('diav_style','idle');p=pose.get('diav_power',0.);active=pose.get('diav_active',False);ph=pose.get('diav_phase',0.);wave=pose.get('diav_wave',0.)
    skin=(233,187,155);skinhi=(255,222,188);hair=(211,91,144);hairhi=(249,153,190);hairdk=(119,40,82);spots=(35,50,45);cloth=(36,26,40);violet=(83,70,151);vhi=(140,129,200);vdk=(48,38,91);gold=(221,188,77)
    sx,sy=position(pose,-34,42,-5,-9);root=O(hip,sx,sy);c=O(root,0,-26);head=O(c,1,-15);sf=O(c,9,0);sb=O(c,-9,0)
    red=(190,38,61);rhi=(245,91,109);rdk=(101,22,42);ivory=(235,222,216);ih=(255,244,232);idk=(142,129,137)
    if p>0:
        a=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        for i in range(15):
            xx,yy=T(O(root,(i-7)*4,31));r=(25+17*(.5+.5*math.sin(i*2+ph*.23)))*p*scale
            pygame.draw.polygon(a,(227,20,63,round(90*p)),[(xx-5,yy),(xx-8,yy-r*.45),(xx,yy-r),(xx+6,yy-r*.4),(xx+4,yy)])
        if k in ('epitaph','erase','skip','barrage'):
            cx,cy=T(O(hip,0,-18));rr=round((27+3*math.sin(u*20))*scale)
            pygame.draw.circle(a,(255,36,83,round(135*p)),(cx,cy),max(1,rr),max(1,round(scale)))
            pygame.draw.ellipse(a,(247,45,83,round(155*p)),(cx-rr,cy+rr//2,rr*2,max(4,rr//3)),max(1,round(scale)))
        s.blit(a,(0,0))
    def lattice(a,b,wa,wb):
        # White diagonal straps follow the limb itself, with inset ends.
        vx,vy=b[0]-a[0],b[1]-a[1];length=max(.1,math.hypot(vx,vy));nx,ny=-vy/length,vx/length
        def q(t,d):
            r=wa+(wb-wa)*t
            return O(a,vx*t+nx*d*r,vy*t+ny*d*r)
        for start,end in ((.09,.49),(.49,.91)):
            for sign in (-1,1):
                x,y=q(start,sign*.76),q(end,-sign*.76)
                L(x,y,rdk,2.1);L(x,y,ivory,1.05)
    def armor_limb(a,b,wa,wb):
        limb(a,b,wa,wb,red,rhi);lattice(a,b,wa,wb)
    def king():
        for i in (-1,1):
            knee=O(root,i*10,15);foot=O(root,i*14,30)
            if active and k=='kick' and i==1:knee=O(root,13,1);foot=O(root,29,-2)
            if active and k=='rise' and i==1:knee=O(root,11,8);foot=O(root,17,27)
            armor_limb(O(root,i*4,0),knee,5.9,4.8);armor_limb(knee,foot,4.6,3.5)
            P(knee,[(-4,-4),(3,-4),(4,0),(0,5),(-4,1)],idk)
            P(knee,[(-3,-3),(2,-3),(2,0),(-1,2)],ivory,False)
            P(foot,[(-4,-5),(3,-5),(5,-1),(8,3),(7,5),(-4,5)],ivory)
            P(foot,[(-4,-5),(3,-5),(4,-1),(1,1),(-3,-1)],idk)
            L(O(foot,-3,4),O(foot,7,4),(80,126,47),1.3);D(O(foot,2,-2),1.2,(111,184,75))
        def arm(r,t):
            e=O(r,(t[0]-r[0])*.47,(t[1]-r[1])*.47+2)
            armor_limb(r,e,5.0,4.2);armor_limb(e,t,4.1,3.3)
            P(e,[(-3,-2),(0,-3),(3,-1),(2,2),(-1,3)],idk)
            P(t,[(-4,-3),(2,-4),(5,-2),(5,2),(2,4),(-3,4)],ivory)
            P(t,[(-4,-3),(0,-4),(1,-1),(-2,1),(-4,0)],idk,False)
            for xx in (0,2,4):D(O(t,xx,-1),.7,(104,172,70))
            L(O(t,2,1),O(t,2,3),idk)
        front=O(sf,7,13);back=O(sb,-7,13)
        if active:
            ext=14+8*(.5+.5*wave)
            if k in ('rush','barrage','cross','jab','erase','skip'):front=O(sf,ext,1+3*wave);back=O(sb,12+7*(.5-.5*wave),7-4*wave)
            elif k=='rise':front=O(sf,10,-19)
            elif k in ('chop','slam'):front=O(sf,15,12 if u>.49 else -15)
        arm(sb,back)
        P(c,[(-12,-5),(-7,-9),(7,-9),(12,-4),(10,7),(6,14),(5,25),(-6,25),(-9,13),(-12,5)],red)
        # Crimson pectorals with white diamond borders, not white chest plates.
        for side in (-1,1):
            P(c,[(side*x,y) for x,y in ((1,-6),(7,-6),(10,0),(6,6),(0,3))],red,False)
            L(O(c,side*2,-7),O(c,side*10,1),ivory,1.3)
            L(O(c,side*10,1),O(c,side*3,7),ivory,1.3)
        L(O(c,-5,-5),O(c,5,6),ivory,1.15);L(O(c,5,-5),O(c,-5,6),ivory,1.15)
        P(c,[(-3,-9),(3,-9),(4,-5),(0,-2),(-4,-5)],idk)
        # Layered abdominal plates and sculpted dark sides.
        P(c,[(-7,8),(-4,5),(4,5),(7,9),(6,20),(4,25),(-4,25),(-7,19)],idk)
        for yy,w in ((9,5),(14,4.6),(19,4.1)):
            P(O(c,0,yy),[(-w,1),(-w,-2),(-2,-4),(2,-4),(w,-2),(w,1),(2,3),(-2,3)],ivory)
            P(O(c,0,yy),[(-2,-2),(2,-3),(3,0),(1,1),(-2,0)],ih,False)
        P(root,[(-9,-4),(-5,-6),(0,-2),(5,-6),(9,-4),(8,3),(2,9),(-3,8),(-8,3)],idk)
        P(root,[(-6,-3),(0,1),(6,-3),(4,3),(0,6),(-4,3)],(79,69,88),False)
        # Rounded ivory shoulder armor and raised collar.
        for xx in (-9,9):
            z=O(c,xx,-2)
            P(z,[(-5,1),(-6,-3),(-4,-6),(0,-7),(4,-5),(6,-1),(5,3),(2,5),(-2,3)],ivory)
            P(z,[(-4,-3),(-1,-5),(2,-4),(3,-1),(-1,-2)],ih,False)
            P(z,[(-4,1),(0,2),(3,4),(1,5),(-3,3)],idk,False)
            D(O(z,3 if xx<0 else -3,0),1.4,rdk)
        P(c,[(-8,-8),(-6,-13),(-3,-13),(-2,-8),(-4,-4),(-7,-5)],ivory)
        P(c,[(3,-8),(5,-13),(8,-12),(9,-8),(6,-4),(4,-5)],ivory)
        # Helmet: red lattice, pale face, elongated Epitaph on forehead.
        P(head,[(-8,-4),(-8,-12),(-5,-15),(4,-15),(8,-12),(9,-4),(8,5),(3,10),(-4,8),(-7,3)],red)
        L(O(head,-7,-13),O(head,7,-4),ivory,1.2);L(O(head,7,-13),O(head,-6,-3),ivory,1.2)
        P(head,[(-4,-5),(0,-7),(4,-5),(7,-5),(8,0),(7,5),(3,9),(-1,7),(-4,3)],ivory)
        P(head,[(-4,-4),(-1,-5),(1,-1),(-1,4),(-3,2)],idk,False)
        P(head,[(0,-2),(7,-4),(7,0),(4,2),(1,1)],OUT)
        P(head,[(1,-1),(6,-2),(5,0),(3,1)],(161,220,108),False);D(O(head,4,-.5),.7,(37,80,49))
        L(O(head,4,2),O(head,5,3),idk);L(O(head,2,5),O(head,6,5),OUT);L(O(head,3,6),O(head,5,6),ih)
        P(head,[(-1,-14),(3,-14),(5,-12),(5,-9),(3,-6),(1,-5),(-1,-8),(-2,-11)],(230,176,199))
        L(O(head,0,-11),O(head,1,-10),OUT);L(O(head,3,-11),O(head,4,-10),OUT)
        D(O(head,2,-8),.7,rdk);L(O(head,1,-7),O(head,3,-7),OUT)
        arm(sf,front)
        if active and k in ('rush','barrage','cross'):
            a=pygame.Surface(s.get_size(),pygame.SRCALPHA)
            for i in range(5):
                zz=O(sf,12+17*abs(math.sin(ph*.6+i*1.7)),(i-2)*6);x,y=T(zz);pygame.draw.line(a,(235,36,73,145),(x-round(19*scale),y),(x,y),max(1,round(3*scale)));pygame.draw.circle(a,(255,200,194,175),(x,y),max(1,round(3*scale)))
            s.blit(a,(0,0))
    if sx<0:king()
    # Long pink hair in distinct tapered locks behind the entire torso.
    swing=2.2*math.sin(u*math.tau+ph*.08)*p
    P(h,[(-8,-8),(-12,-3),(-13,8),(-16,18),(-19+swing,31),(-18+swing,40),(-12+swing,36),(-7+swing,31),(-3,23),(2,16),(4,-8)],hairdk)
    for pts in (
      [(-10,-4),(-12,9),(-16,21),(-18+swing,38),(-13+swing,32),(-10,20),(-7,8)],
      [(-6,-7),(-8,6),(-10,19),(-12+swing,34),(-7+swing,29),(-3,18),(-2,4)],
      [(0,-7),(-1,8),(-4,20),(-6+swing,29),(-1+swing,23),(3,13),(4,0)]):
        P(h,pts,hair)
    for pts in ([(-10,0),(-11,10),(-15,23),(-17+swing,35)],[(-6,0),(-7,13),(-10,24),(-11+swing,31)],[(-1,3),(-2,13),(-4,24)]):
        for a,b in zip(pts,pts[1:]):L(O(h,*a),O(h,*b),hairhi,.85)
    for xx,yy in ((-11,5),(-12,13),(-14,22),(-15,30),(-8,10),(-8,22),(-5,17),(-3,8)):
        P(O(h,xx,yy),[(-.8,-2),(1,-2),(1.4,0),(-.3,2),(-1,0)],spots,False)
    # Tail-like checked fabric behind the belt.
    P(hip,[(-7,0),(-11,6),(-19,18),(-23,30),(-15,23),(-9,13),(-3,5)],vdk)
    for i in range(3):
        x=-10-i*3.4;y=7+i*6
        P(hip,[(x-2,y),(x+2,y+1),(x-1,y+5),(x-5,y+4)],vhi,False)
    for key in ('b','f'):
        knee,ankle,foot=J['k'+key],J['a'+key],J['toe'+key]
        limb(J['hj'+key],knee,5.7,4.6,violet,vhi);limb(knee,ankle,4.7,3.8,vdk if key=='b' else violet,vhi)
        L(O(knee,-1,1),O(ankle,-1,-2),vdk)
        P(ankle,[(-4,-5),(3,-5),(4,2),(1,4),(-4,1)],violet)
        for xx,yy in ((-2,-3),(2,-2),(-2,0),(2,1)):D(O(ankle,xx,yy),.65,gold)
        P(foot,[(-5,-4),(4,-4),(8,0),(8,3),(5,5),(-5,4)],violet)
        P(foot,[(-2,-2),(3,-3),(7,0),(6,2),(0,1)],vhi,False);L(O(foot,-4,3),O(foot,7,3),vdk)
    # Skin under black harness / fine shoulder mesh. Chest straps follow torso.
    poly([O(sh,-10,-4),O(sh,10,-4),O(ch,10,1),O(hip,6,1),O(hip,-7,1),O(ch,-10,1)],skin)
    poly([O(sh,-7,-3),O(ch,-5,-1),O(hip,-5,0),O(hip,-1,1),O(ch,-1,-2),O(sh,0,-3)],skinhi,False)
    # Use interpolation along the body so straps remain attached when leaning.
    def body(t,x):return O(sh,(hip[0]-sh[0])*t+x,(hip[1]-sh[1])*t)
    for side in (-1,1):
        L(body(.03,side*4),body(.47,side*7),cloth,1.1)
        L(body(.47,side*7),body(.76,side*2),cloth,1.1)
        L(body(.12,side*1.5),body(.58,side*2.5),cloth,.9)
        L(body(.76,side*2),body(.98,side*4),cloth,.8)
    L(body(.32,-8),body(.32,8),cloth,.85);L(body(.53,-7),body(.53,7),cloth,.9)
    P(sh,[(-6,-5),(-3,-5),(0,-2),(3,-5),(6,-5),(4,-1),(0,1),(-4,-1)],cloth)
    P(sh,[(-4,-5),(0,-2),(4,-5),(3,-2),(0,0),(-3,-2)],skinhi,False)
    P(hip,[(-8,-2),(8,-2),(8,4),(-8,4)],vdk)
    P(hip,[(-7,-1),(7,-1),(7,2),(-7,2)],(56,139,98),False);D(O(hip,2,.5),1.3,gold)
    for xx in (-5,5):
        for ax,ay in ((-1,3),(1,3),(0,5)):D(O(hip,xx+ax,ay),.65,gold)
    for key in ('b','f'):
        r=O(sh,-5 if key=='b' else 5,0);e,hand=J['e'+key],J['h'+key]
        limb(r,e,4.8,3.8,skin,skinhi)
        vx,vy=e[0]-r[0],e[1]-r[1];le=max(.1,math.hypot(vx,vy));nx,ny=-vy/le,vx/le
        def armq(t,d):return O(r,vx*t+nx*d,vy*t+ny*d)
        # Mesh only over upper shoulder, leaving lower arm skin visible.
        for i in range(3):
            t=.02+i*.16
            L(armq(t,-3.1),armq(t+.24,3.1),cloth,.7);L(armq(t,3.1),armq(t+.24,-3.1),cloth,.7)
        L(armq(.51,-3.3),armq(.51,3.3),cloth,1)
        limb(e,hand,3.9,3.1,skin,skinhi)
        vx,vy=hand[0]-e[0],hand[1]-e[1];z=O(e,vx*.45,vy*.45);q=O(e,vx*.77,vy*.77)
        limb(z,q,3.5,3.3,(46,119,79),(90,179,117))
        P(hand,[(-3,-3),(3,-3),(5,0),(2,4),(-3,3)],skin)
        L(O(hand,2,-1),O(hand,3,1),(164,111,91))
    # Face, lowered hairline and pointed fringe over forehead.
    P(h,[(-7,-7),(2,-8),(7,-5),(8,0),(6,6),(2,9),(-4,7),(-7,2)],skin)
    P(h,[(1,-5),(6,-3),(6,4),(2,7),(-1,3)],skinhi,False)
    P(h,[(-9,5),(-11,-1),(-11,-7),(-9,-12),(-5,-15),(1,-16),(6,-13),(9,-9),(10,-5),(8,-3),(6,-5),(3,-6),(0,-7),(-3,-4),(-5,1),(-5,9),(-8,12)],hair)
    # Separate asymmetric front locks taper towards eyebrows, not across the eye.
    for pts in ([(-4,-12),(0,-14),(3,-10),(2,-5),(0,-1),(-1,-5),(-3,-8)],[(2,-13),(6,-12),(8,-8),(8,-4),(6,-1),(6,-5),(4,-8)],[(-8,-10),(-4,-10),(-3,-6),(-4,-1),(-6,4),(-7,10),(-8,4),(-7,-3)]):
        P(h,pts,hair)
    for lock in ([(-9,-6),(-8,-11),(-4,-14),(0,-15)],[(-4,-11),(-1,-9),(0,-5)],[(3,-12),(6,-9),(6,-4)],[(-8,-7),(-6,-3),(-7,5)]):
        for a,b in zip(lock,lock[1:]):L(O(h,*a),O(h,*b),hairhi,.9)
    L(O(h,-3,-14),O(h,2,-12),hairdk,.8);L(O(h,2,-12),O(h,-1,-10),hairhi,.8)
    for xx,yy in ((-8,-7),(-5,-12),(0,-12),(5,-10),(-6,-3),(-7,6),(1,-7),(7,-6)):
        P(O(h,xx,yy),[(-.7,-1.6),(.8,-1.4),(1.2,0),(-.2,1.5)],spots,False)
    L(O(h,2,-1),O(h,7,-2),OUT);P(h,[(2,0),(6,-1),(7,1),(3,2)],(248,243,230),False);D(O(h,5,0),.8,(102,188,107))
    L(O(h,3,5),O(h,6,4),(102,38,93));L(O(h,3,6),O(h,5,5),hairdk)
    if sx>=0:king()
    if active and k not in ('epitaph',):
        a=pygame.Surface(s.get_size(),pygame.SRCALPHA);x,y=T(O(root,33,-10 if k=='kick' else -43 if k=='rise' else -24));star(a,x,y,(12 if k in ('jab','kick','rush','cross') else 22)*scale*(.85+.15*wave),ph);s.blit(a,(0,0))
    if k in ('skip','erase') and p>0 and not active:
        a=pygame.Surface(s.get_size(),pygame.SRCALPHA);x,y=T(O(hip,0,-20));
        for i in range(13):
            yy=y+round((i-6)*5*scale);xx=x+round(math.sin(i*2+u*22)*12*scale);pygame.draw.line(a,(237,24,70,round(105*p)),(xx-round(33*scale),yy),(xx+round(35*scale),yy),max(1,round((1+i%3)*scale)))
        s.blit(a,(0,0))
    return s

def impact(s,x,y,age,life,heavy,direction):
    a=pygame.Surface(s.get_size(),pygame.SRCALPHA);q=min(1.,age/max(.001,life));star(a,x,y,(30 if heavy else 19)*max(.06,1-q),q*4);s.blit(a,(0,0))
def backdrop_frame(s,k,u,phase):
    w,h=s.get_size();a=pygame.Surface((w,h),pygame.SRCALPHA)
    if k in ('erase','skip') and u<1/3:
        a.fill((4,7,28,250) if k=='erase' else (24,6,31,165))
        for i in range(85):
            x=(i*127+31)%w;y=(i*73+19)%h;pygame.draw.circle(a,(70+i%4*22,100+i%3*25,206,120+i%3*40),(x,y),1+i%2)
        for i in range(8):
            x=(i*173+int(phase*1.2))%w;y=(i*97+38)%h;r=9+i%3*7
            pygame.draw.polygon(a,(57,66,105,200),[(x-r,y),(x-r//2,y-r),(x+r//2,y-r//2),(x+r,y+4),(x,y+r)])
    else:a.fill((22,4,19,120))
    for i in range(8):
        rr=8-i;pygame.draw.rect(a,(230,18,58,35+i*13),(i,i,w-2*i,h-2*i),rr)
    for i in range(14):
        y=(i*31+int(phase*2))%h;x=(i*131+int(phase*11))%w;pygame.draw.line(a,(226,30,67,95),(x,y),(min(w,x+90+i*7),y),1+i%3)
    s.blit(a,(0,0))
def backdrop(s,fighters,cam):
    from characters.diavolo import spec
    from player import phase_u
    for f in fighters:
        if f.data.id!='diavolo' or f.state!='attack' or not f.move:continue
        _,k,_=spec(f.move.slot)
        if k in ('erase','skip','barrage'):
            backdrop_frame(s,k,phase_u(f.move,f.move_f),f.move_f)

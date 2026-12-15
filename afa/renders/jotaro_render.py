"""Native pixel-art renderer for Jotaro and Star Platinum. No external assets."""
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
    phase=float(pose.get('ora_phase',pose.get('jo_phase',0.0))); power=float(pose.get('jo_power',0))
    coat=(12,12,16); lit=(35,35,41); shadow=(7,7,10); gold=(221,174,55); cream=(202,204,161); skin=(222,180,145); skinhi=(247,213,175)
    # No body aura: keep the Stand and the fighter visible during all poses.
    # long coat tails behind legs, follow lean and hip
    flow=max(-10,min(17,float(pose.get('lean',0))*.53)); hem=hip[1]+24
    poly([off(sh,-8,-3),off(ch,-10,2), (hip[0]-15-flow,hem+4),(hip[0]-3-flow*.45,hem+1),off(hip,3,1),off(ch,4,0)],coat)
    poly([off(ch,-6,3),(hip[0]-13-flow,hem+2),(hip[0]-6-flow*.4,hem),off(hip,-1,0)],cream,False)
    for k in ('b','f'):
        a,b,t=J['k'+k],J['a'+k],J['toe'+k]
        limb(J['hj'+k],a,5.8,5.0,coat,shadow if k=='b' else lit)
        limb(a,b,4.8,3.8,coat,lit)
        P(b,[(-4,-3),(3,-3),(6,1),(7,4),(-4,4)],shadow);line(off(b,-2,2),off(b,5,2),lit)
    for key in ('b',):
        e,hb=J['e'+key],J['h'+key]
        limb(off(sh,-4,0),e,5,4,coat,shadow);limb(e,hb,4,3.6,coat,lit);P(hb,[(-3,-3),(3,-3),(4,1),(1,4),(-3,3)],skin)
    if pose.get('jo_back'):
        poly([off(sh,-9,-4),off(sh,10,-4),off(hip,9,1),off(hip,-9,1)],coat)
        poly([off(sh,-8,-4),off(ch,-2,-1),off(hip,-4,1),off(hip,-9,2)],lit,False)
        poly([off(sh,7,-4),off(ch,4,-1),off(hip,5,0),(hip[0]+9-flow*.2,hem-3),(hip[0]+2-flow*.24,hem-1)],coat)
        poly([off(ch,-3,2),off(ch,4,2),off(hip,3,0),off(hip,-3,0)],shadow,False)
        for yy in (-2,2):
            line(off(hip,-6,yy),off(hip,6,yy),gold,2)
        P(sh,[(-10,-6),(-4,-11),(-2,-3),(-7,3)],coat);P(sh,[(4,-10),(10,-6),(7,4),(3,-1)],lit)
        # both arms rest near the coat when Jotaro turns his back
        limb(off(sh,5,0),off(sh,10,9),5,4.6,coat,lit); limb(off(sh,10,9),off(hip,7,1),4.1,3.4,coat,lit)
        P(off(hip,7,1),[(-3,-3),(3,-3),(4,0),(2,4),(-3,3)],skin)
        limb(off(sh,-4,0),off(sh,-10,8),5,4,coat,shadow); limb(off(sh,-10,8),off(hip,-7,1),4,3.6,coat,lit)
        P(off(hip,-7,1),[(-3,-3),(3,-3),(4,1),(1,4),(-3,3)],skin)
        # back of head, cap and hair mass
        P(h,[(-5,-6),(4,-7),(8,-3),(8,2),(5,7),(0,9),(-5,7),(-7,2)],skin)
        P(h,[(-9,2),(-12,-3),(-9,-9),(-4,-13),(4,-13),(8,-10),(9,-4),(11,-1),(6,1),(3,6),(-5,6)],coat)
        P(h,[(-8,-8),(-3,-11),(4,-10),(7,-7),(-4,-7)],lit,False)
        P(h,[(-10,-2),(-14,-7),(-10,-12),(-5,-16),(2,-14),(7,-18),(9,-12),(13,-10),(10,-4),(7,-3),(4,1),(-2,2),(-7,1)],coat)
        line(off(h,-3,-10),off(h,5,-9),shadow,2)
    else:
        poly([off(sh,-9,-3),off(sh,9,-3),off(hip,8,1),off(hip,-8,1)],coat)
        poly([off(ch,-4,-3),off(ch,5,-3),off(hip,5,-2),off(hip,-4,-2)],(83,100,66))
        poly([off(sh,-9,-4),off(ch,-4,-1),off(hip,-4,1),off(hip,-9,3)],lit,False)
        poly([off(sh,7,-3),off(ch,4,-1),off(hip,5,0), (hip[0]+9-flow*.25,hem-3),(hip[0]+2-flow*.3,hem-1)],coat)
        poly([off(ch,5,1),off(hip,7,1),(hip[0]+8-flow*.25,hem-4),(hip[0]+4-flow*.3,hem-2)],cream,False)
        # Black lapels over the olive shirt, with neutral charcoal highlights.
        P(sh,[(-9,-5),(-4,-8),(-2,-2),(-5,6),(-8,9),(-7,1)],coat)
        P(sh,[(5,-8),(10,-5),(9,5),(6,10),(3,5),(5,0)],coat)
        line(off(sh,-8,-3),off(sh,-5,2),lit,1)
        line(off(sh,8,-3),off(sh,6,5),lit,1)
        for yy in (-3,2):
            line(off(hip,-7,yy),off(hip,8,yy+1),gold,4)
            for n in range(5):
                x=-7+n*3
                P(hip,[(x,yy-1),(x+3,yy-1),(x+1.5,yy+2)],(54,135,101) if n%2==0 else (170,68,48),False)
            P(off(hip,3,yy),[(-2,-1),(2,-1),(2,1),(-2,1)],(250,223,116))
        P(sh,[(-10,-5),(-4,-10),(-2,-3),(-6,3)],coat);P(sh,[(4,-10),(9,-6),(7,4),(3,-1)],lit)
        for j in range(5):
            q=off(sh,8-j*.6,-4+j*4.5)
            P(q,[(-2,-3),(1,-4),(3,-2),(2,3),(-1,4),(-3,2)],(110,79,24))
            P(q,[(-2,-3),(1,-3),(2,-1),(1,3),(-1,3),(-2,1)],gold,False)
            P(q,[(-1,-1),(1,-1),(0,2),(-1,2)],coat,False)
            line(off(q,-1,-3),off(q,1,-2),(255,230,119))
        # Jotaro's pose is relaxed; pointing on time stop, otherwise arms near the coat.
        e,hf=J['ef'],J['hf']
        if not pose.get('jo_point'):
            e=off(sh,10,10);hf=off(hip,7,0)
        limb(off(sh,5,0),e,5,4.6,coat,lit);limb(e,hf,4.1,3.4,coat,lit)
        P(hf,[(-3,-3),(3,-3),(4,0),(2,4),(-3,3)],skin)
        P(h,[(-6,-6),(3,-8),(7,-4),(7,1),(5,6),(1,8),(-4,7),(-6,3)],skin)
        P(h,[(0,-5),(5,-3),(6,2),(3,6),(0,4)],skinhi,False)
        P(h,[(-8,1),(-11,-4),(-8,-10),(-4,-13),(5,-12),(8,-9),(8,-4),(11,-2),(4,-1),(-4,-3),(-6,4)],coat)
        P(h,[(-7,-9),(-4,-11),(5,-10),(7,-7),(-5,-7)],lit,False)
        P(h,[(0,-4),(8,-4),(11,-2),(3,-2)],shadow)
        disc(off(h,3,-7),1.5,gold);P(h,[(-4,-8),(-1,-8),(-1,-5),(-4,-5)],gold,False)
        line(off(h,2,0),off(h,6,-.6),OUT);line(off(h,4,.6),off(h,5,.6),(60,144,106));line(off(h,4,4),off(h,6,4),(113,77,63))
        line(off(h,1,-2),off(h,5,-2),(37,44,58),1);line(off(h,3,2),off(h,6,1),(60,144,106));line(off(h,3,5),off(h,6,5),(113,77,63))
    if pose.get('jo_hide_stand'):return s
    # Star Platinum: original articulated purple sprite, explicit facial and armor features.
    rush=bool(pose.get('ora_barrage')); kick=bool(pose.get('sp_kick')); punch=bool(pose.get('sp_punch'))
    combo=pose.get('combo_visual','');
    if combo and not (rush or kick or punch):
        kick=combo in ('standkick','kick','sweep','highkick','backkick','knee');punch=not kick
    ext=float(pose.get('sp_ext',16 if punch else 0)); ke=float(pose.get('sp_kick_ext',16 if kick else 0)); finger=float(pose.get('star_finger_len',0))
    # Continuous travel: same path on startup and recovery, independent of punch flags.
    front=min(34.0, (canvas[0]/2-28)/B-max(0,ext*.5+finger*.35))
    sx,sy=position(pose,-38.0,front,float(pose.get('sp_hover_y',-17)))
    sp=off(hip,sx,sy); chest=off(sp,3,-23); head=off(chest,2,-11); sf=off(chest,9,1); sb=off(chest,-8,1)
    purple=(111,77,171); phi=(170,132,219); deep=(59,39,102); navy=(38,30,65); sg=(222,176,60); sg2=(255,225,118); cloth=(222,221,224)
    # Stand legs and boots
    for k in (-1,1):
        knee=off(sp,k*10,10 if k<0 else 7); foot=off(sp,k*13 if k<0 else 7,23)
        if k==1 and kick:knee=off(sp,13+ke*.4,1);foot=off(sp,23+ke*.75,-5)
        limb(off(sp,k*4,1),knee,6,5,purple,deep if k<0 else phi);limb(knee,foot,5,4,deep,purple)
        disc(knee,3.5,sg);disc(knee,2.3,(215,215,222));P(foot,[(-4,-4),(4,-4),(7,0),(6,4),(-4,4)],navy)
    # rear arm, torso and shoulder plates
    eb=off(sb,-5,10);hb=off(sb,5,14);limb(sb,eb,5,4,deep,purple);limb(eb,hb,4,4,navy,purple)
    P(chest,[(-10,-5),(8,-5),(12,3),(8,12),(5,22),(-6,22),(-9,12),(-13,3)],purple)
    P(chest,[(-10,-3),(-2,-3),(-2,6),(-8,7),(-10,2)],phi,False);P(chest,[(1,-3),(8,-3),(9,5),(2,7)],phi,False)
    for yy in (9,13,17):line(off(chest,-4,yy),off(chest,6,yy),deep)
    line(off(chest,-6,4),off(chest,7,4),(204,223,255),1); line(off(chest,-5,20),off(chest,4,20),deep,2)
    P(sp,[(-7,-2),(8,-2),(8,3),(-7,3)],sg);P(sp,[(-5,3),(6,3),(8,13),(-4,11)],cloth);line(off(sp,0,4),off(sp,2,11),(145,147,167))
    line(off(sp,-2,6),off(sp,5,6),(235,236,243),1); line(off(sp,-1,9),off(sp,4,9),(172,176,192),1)
    for q in (sb,sf):
        P(q,[(-6,-4),(4,-5),(7,0),(5,5),(-5,5)],sg);line(off(q,-4,-1),off(q,5,-1),sg2,2)
    P(chest,[(-9,-6),(8,-6),(9,-1),(-9,0)],(153,55,57));line(off(chest,-7,-3),off(chest,7,-3),(238,110,77),2)
    P(head,[(-6,-6),(5,-6),(8,-1),(6,6),(0,9),(-5,6)],purple);P(head,[(0,-3),(6,-1),(5,4),(1,6)],phi,False)
    P(head,[(-8,2),(-13,-3),(-9,-7),(-14,-12),(-7,-11),(-8,-18),(-2,-14),(1,-20),(4,-13),(10,-17),(9,-10),(13,-9),(8,-4),(5,-3),(-3,-5)],navy)
    line(off(head,-8,-10),off(head,-2,-13),(83,64,133),2);line(off(head,1,-13),off(head,6,-9),(83,64,133),2)
    P(head,[(-7,-4),(7,-4),(7,-1),(-6,-1)],sg);disc(off(head,2,-3),1.5,sg2);line(off(head,2,1),off(head,6,0),(253,246,207));line(off(head,2,5),off(head,5,4),deep)
    line(off(head,-1,1),off(head,1,1),(250,248,220),1); line(off(head,1,3),off(head,5,3),deep,1); disc(off(head,-2,0),1,(250,248,220))
    P(off(chest,-1,0),[(-3,-2),(3,-2),(2,2),(-2,2)],(184,58,77),False)
    def fist(root,target):
        e=off(root,(target[0]-root[0])*.52,(target[1]-root[1])*.52+1)
        limb(root,e,5,4.3,purple,phi);limb(e,target,4.3,3.7,navy,(78,61,118));
        line(off(e,-1,0),off(e,2,0),sg,1); line(off(e,-1,2),off(e,2,2),sg2,1)
        P(target,[(-3,-4),(3,-4),(6,-1),(5,3),(1,4),(-4,2)],purple);P(target,[(0,-3),(3,-3),(4,0),(0,1)],phi,False);line(off(target,-4,-1),off(target,-4,2),sg,2)
    if rush:
        # Barragem com os dois braços indo juntos para a frente, lado a lado.
        for j in range(7):
            u=(phase*.85+j*.173)%1.
            base_y=-12+j*4.0+math.sin(phase*5+j)*2+float(pose.get("jo_y",0))
            reach=12+23*math.sin(math.pi*u)
            qf=off(sf,reach,base_y-2.0)
            qb=off(sb,reach-2.5,base_y+2.0)
            for q,trail_shift in ((qb,24),(qf,20)):
                line(off(q,-trail_shift,0),off(q,-5,0),(191,109,41),3)
                line(off(q,-trail_shift-3,-1),off(q,-7,-1),(255,222,92),1)
            fist(sb,qb)
            fist(sf,qf)
    elif punch or finger:
        y=float(pose.get('jo_y',0));q=off(sf,13+ext*.72,y);fist(sf,q)
        if finger:
            for yy in (-2,2):line(off(q,3,yy),off(q,3+finger,yy),deep,4);line(off(q,3,yy),off(q,3+finger,yy),phi,2)
    else:fist(sf,off(sf,9,11))
    return s

def impact(s,x,y,age,life,heavy,direction):
    q=max(0,min(1,age/life));r=(38 if heavy else 23)*(0.62+.55*math.sin(math.pi*q));alpha=round(255*(1-q)); layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    for col,fac in [((225,47,12,alpha),1.0),((255,130,34,alpha),.75),((255,246,204,alpha),.47),((255,255,255,alpha),.25)]:
        pts=[]
        for i in range(20):
            a=i*math.tau/20+direction*.16; k=(.82+.18*math.sin(i*3.3)) if i%2==0 else .18
            pts.append((x+math.cos(a)*r*fac*k,y+math.sin(a)*r*fac*k))
        pygame.draw.polygon(layer,col,pts)
    for i in range(7):
        a=i*math.tau/7+.4; rr=r*(.45+q*.8);pygame.draw.line(layer,(255,194,65,alpha),(x+math.cos(a)*rr,y+math.sin(a)*rr),(x+math.cos(a)*(rr+10),y+math.sin(a)*(rr+10)),2)
    s.blit(layer,(0,0))


def projectile(s,p,cam,t):
    if getattr(getattr(p.owner,'data',None),'id','')!='jotaro':return False
    if getattr(p.data,'time_stop',False):return True
    if 'Finger' not in p.data.name:return False
    x,y=p.x-cam,p.y; d=p.facing; age=p.age
    a=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    for i in range(5):
        yy=y-6+i*3;pygame.draw.line(a,(255,205,70,180),(x-d*(35+i*7),yy),(x+d*10,yy),2)
    for yy in (-4,4):
        pygame.draw.line(a,(64,39,109),(x-d*34,y+yy),(x+d*31,y+yy),7)
        pygame.draw.line(a,(186,143,235),(x-d*34,y+yy),(x+d*31,y+yy),4)
        pygame.draw.line(a,(245,224,255),(x-d*20,y+yy-1),(x+d*28,y+yy-1),1)
    s.blit(a,(0,0));return True


def time_stop_visual(s, x, y, elapsed, remaining):
    """Expanding chromatic waves from the Stand; original procedural recreation."""
    w,h=s.get_size()
    center=(round(x),round(y))
    fade=max(0.,min(1.,remaining/.25))
    # Keep the arena visible. A subdued grayscale wash follows the expansion.
    gray=getattr(pygame.transform,'grayscale',None)
    if gray is not None:
        mono=gray(s)
        mono.set_alpha(round(175*fade*min(1.,elapsed/.20)))
        s.blit(mono,(0,0))
    veil=pygame.Surface((w,h),pygame.SRCALPHA)
    veil.fill((22,24,34,round(22*fade)))
    s.blit(veil,(0,0))
    # Four waves follow one another, rather than a static orb or flame aura.
    # Each has a transparent interior and a broad, softly layered rim.
    waves=((0.,(190,210,255),(245,251,255),.91),
           (.105,(111,12,232),(219,96,255),.94),
           (.235,(238,59,145),(255,177,91),.90),
           (.345,(32,229,142),(203,255,218),.91))
    reach=math.hypot(max(abs(x),abs(w-x)),max(abs(y),abs(h-y)))+30
    for delay, color, bright, duration in waves:
        u=(elapsed-delay)/duration
        if not 0 <= u <= 1:continue
        r=max(3,round(12+reach*u**1.16))
        strength=min(1.,u/.08+.2)*min(1.,(1-u)/.20)*fade
        layer=pygame.Surface((w,h),pygame.SRCALPHA)
        # Interior color is deliberately translucent; scenery is never hidden by a solid disc.
        pygame.draw.circle(layer,(*color,round(42*strength)),center,r)
        thickness=max(3,round(8+r*.065))
        for fac,alpha,col in ((1.9,18,color),(1.45,36,color),(1.0,92,color),(.62,155,bright),(.25,205,bright)):
            pygame.draw.circle(layer,(*col,round(alpha*strength)),center,r,max(1,min(r,round(thickness*fac))))
        s.blit(layer,(0,0))
    # Light at the origin fades quickly, not a persistent aura.
    if .20<elapsed<.66:
        u=(elapsed-.20)/.46; k=math.sin(math.pi*u)*fade
        glow=pygame.Surface((w,h),pygame.SRCALPHA)
        for rad,alpha,col in ((54,20,(194,95,255)),(34,42,(255,148,179)),(19,95,(255,243,216)),(8,175,(255,255,255))):
            pygame.draw.circle(glow,(*col,round(alpha*k)),center,max(1,round(rad*(.65+.65*u))))
        s.blit(glow,(0,0))
    # In the frozen phase: subtle horizontal golden bands, as in the reference.
    band=pygame.Surface((w,h),pygame.SRCALPHA)
    for i in range(7):
        yy=round((i*53+elapsed*11)%h); xx=round((i*139+elapsed*120)%w)
        pygame.draw.line(band,(255,198,89,round(45*fade)),(max(0,xx-100),yy),(min(w,xx+120),yy),3)
        pygame.draw.line(band,(255,250,206,round(80*fade)),(max(0,xx-65),yy),(min(w,xx+55),yy),1)
    s.blit(band,(0,0))

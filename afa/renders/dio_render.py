"""DIO and The World procedural pixel-art renderer."""
import math
import pygame
from renders import jojo_gojo_style as gs
from stand_motion import position
OUT=(19,17,27)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
    if pose.get("dio_roller_hide"):return s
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
    phase=float(pose.get('ora_phase',0.0)); power=float(pose.get('jo_power',0))
    yellow=(222,160,40); light=(255,215,85); dark=(124,79,27); black=(30,29,34); green=(68,127,53); skin=(234,186,137)
    # Short golden aura streaks and sparks, drawn behind the fighter.
    if power>0 and not pose.get('dio_hide_stand'):
        for j in range(7):
            z=(phase*.13+j*.19)%1
            x=hip[0]+(-1 if j%2 else 1)*(12+5*z)
            y=hip[1]+17-z*57
            line((x,y+8),(x-2*math.sin(j),y),(225,125,19),2)
            line((x,y+4),(x,y-3),(255,233,98),1)
    # golden trousers, green heart knee guards and dark boots
    for k in ('b','f'):
        knee,ank,toe=J['k'+k],J['a'+k],J['toe'+k]
        limb(J['hj'+k],knee,6,5.4,yellow,dark if k=='b' else light)
        limb(knee,ank,5.3,3.7,yellow,dark if k=='b' else light)
        P(knee,[(-4,-3),(-1,-5),(1,-3),(4,-5),(5,-1),(0,5),(-4,1)],green)
        P(ank,[(-4,-6),(4,-6),(4,-1),(8,2),(8,4),(-5,4)],black)
        line(off(ank,-3,-4),off(ank,3,-4),light,2)
    eb,hb=J['eb'],J['hb'];ef,hf=J['ef'],J['hf']
    limb(off(sh,-5,0),eb,5.8,4.8,yellow,dark);limb(eb,hb,4.8,3.5,yellow,light)
    P(hb,[(-3,-3),(3,-3),(4,1),(1,4),(-3,3)],skin)
    P(ch,[(-10,-5),(9,-5),(11,5),(7,14),(-7,14),(-11,5)],black)
    poly([off(sh,-10,-4),off(sh,-3,-4),off(ch,-3,4),off(hip,-5,0),off(hip,-9,0)],yellow)
    poly([off(sh,3,-4),off(sh,10,-4),off(ch,9,6),off(hip,8,0),off(hip,4,0),off(ch,3,3)],yellow)
    line(off(sh,-8,-2),off(ch,-5,9),light,2);line(off(sh,7,-2),off(ch,6,8),light,2)
    P(hip,[(-9,-4),(9,-4),(9,3),(-9,3)],dark)
    P(hip,[(-5,-3),(-2,-5),(0,-3),(3,-5),(6,-3),(5,1),(0,5),(-5,0)],green)
    limb(off(sh,5,0),ef,5.8,4.6,yellow,light);limb(ef,hf,4.7,3.6,yellow,dark)
    line(off(hf,-3,-2),off(hf,3,-2),green,2)
    P(hf,[(-3,-3),(3,-3),(5,0),(3,4),(-3,3)],skin)
    P(h,[(-7,-7),(3,-9),(8,-4),(8,2),(5,7),(0,9),(-5,6),(-7,1)],skin)
    P(h,[(0,-6),(5,-4),(6,2),(2,6),(0,3)],(255,218,172),False)
    P(h,[(-8,3),(-12,-3),(-12,-9),(-8,-13),(-9,-16),(-3,-14),(0,-19),(4,-14),(9,-17),(8,-11),(13,-12),(9,-7),(11,-4),(5,-4),(1,-7),(-1,-2),(-5,-4)],yellow)
    P(h,[(-8,-10),(-4,-14),(0,-12),(-3,-7)],light,False);P(h,[(3,-13),(7,-12),(5,-6),(2,-8)],light,False)
    P(h,[(-7,-5),(7,-6),(8,-3),(-7,-2)],green)
    P(h,[(-1,-5),(1,-7),(3,-5),(5,-7),(7,-5),(3,-1)],(109,166,69))
    line(off(h,2,0),off(h,6,-1),OUT);line(off(h,4,1),off(h,5,1),(187,78,39));line(off(h,3,5),off(h,6,5),(102,52,40))
    if pose.get('dio_hide_stand'):return s
    # The World: articulated gold and silver Stand.
    rush=bool(pose.get('ora_barrage')); kick=bool(pose.get('sp_kick')); punch=bool(pose.get('sp_punch'))
    combo=pose.get('combo_visual','');
    if combo and not (rush or kick or punch):
        kick=combo in ('standkick','kick','sweep','highkick','backkick','knee');punch=not kick
    ext=float(pose.get('sp_ext',16 if punch else 0)); ke=float(pose.get('sp_kick_ext',16 if kick else 0)); finger=float(pose.get('star_finger_len',0))
    # Continuous travel: same path on startup and recovery, independent of punch flags.
    front=min(34.0, (canvas[0]/2-28)/B-max(0,ext*.5+finger*.35))
    sx,sy=position(pose,-32.0,front,float(pose.get('sp_hover_y',-17)))
    sp=off(hip,sx,sy); chest=off(sp,3,-23); head=off(chest,2,-11); sf=off(chest,9,1); sb=off(chest,-8,1)
    # The World's distinct sculpted gold helmet, padded harness and silver body.
    gold=(208,151,39); light=(250,210,89); shine=(255,241,169)
    bronze=(142,80,24); dark=(73,47,27); steel=(163,173,153)
    silver=(221,226,199); shade=(89,103,91); black=(38,43,38)
    lime=(112,185,40); lime_hi=(195,239,94); lime_dark=(49,96,31)
    def heart(q,r=1):
        coords=[(-5,-2),(-5,-4),(-3,-6),(0,-4),(3,-6),(5,-4),(5,-1),(0,5),(-3,2)]
        P(q,[(x*r,y*r) for x,y in coords],lime_dark)
        P(q,[(x*r,y*r) for x,y in [(-4,-3),(-2,-5),(0,-3),(3,-5),(4,-3),(3,0),(0,4),(-3,0)]],lime,False)
        line(off(q,-3*r,-3*r),off(q,-1*r,-3*r),lime_hi)
    def segmented(a,b,w1,w2,n=4):
        limb(a,b,w1,w2,gold,light)
        vx,vy=b[0]-a[0],b[1]-a[1]; length=max(.01,math.hypot(vx,vy)); nx,ny=-vy/length,vx/length
        for k in range(1,n):
            u=k/n; q=off(a,vx*u,vy*u); w=w1+(w2-w1)*u
            line(off(q,nx*w,ny*w),off(q,-nx*w,-ny*w),bronze)
            line(off(q,-nx*w*.76+vx*.025,-ny*w*.76+vy*.025),off(q,nx*w*.35+vx*.025,ny*w*.35+vy*.025),shine)
    # Sculpted legs, heart-shaped knees, ribbed tall golden boots.
    for k in (-1,1):
        knee=off(sp,k*10,12 if k<0 else 8); foot=off(sp,k*13 if k<0 else 8,25)
        if k==1 and kick:knee=off(sp,13+ke*.4,1);foot=off(sp,23+ke*.75,-5)
        start=off(sp,k*5,1)
        limb(start,knee,7,5.5,gold,bronze if k<0 else light)
        segmented(knee,foot,5.3,3.9,5)
        P(foot,[(-4,-4),(4,-4),(8,0),(7,4),(-5,4)],gold)
        P(foot,[(-3,-3),(3,-3),(6,0),(-2,1)],light,False)
        line(off(foot,-4,3),off(foot,7,3),dark)
        heart(knee,.85)
    # Back arm with pale exposed upper arm and heavy bronze/gold gauntlet.
    eb=off(sb,-6,11);hb=off(sb,4,15)
    limb(sb,eb,6,4.9,steel,shade);segmented(eb,hb,5.2,4.1,3)
    P(hb,[(-4,-3),(3,-4),(5,0),(3,4),(-4,3)],steel)
    # Silver muscular torso with dark recessed abdominal/rib planes.
    P(chest,[(-11,-5),(9,-5),(14,2),(11,10),(7,15),(5,23),(-6,23),(-9,15),(-13,7)],steel)
    P(chest,[(-10,-3),(-3,-3),(-1,5),(-8,7),(-11,3)],silver,False)
    P(chest,[(1,-3),(10,-3),(11,4),(7,7),(1,5)],silver,False)
    P(chest,[(-8,8),(-2,7),(-1,21),(-5,21)],shade,False)
    P(chest,[(2,8),(8,7),(6,20),(2,22)],shade,False)
    for yy in (10,14,18):
        P(chest,[(-4,yy),(-1,yy-1),(3,yy),(3,yy+2),(-4,yy+2)],steel,False)
        line(off(chest,-4,yy+2),off(chest,3,yy+2),black)
    # Gold chest plate and inflated ribbed harness, not a scarf or headband.
    P(chest,[(-6,2),(7,1),(9,5),(6,10),(-4,10),(-8,6)],gold)
    P(chest,[(-5,3),(6,2),(7,5),(3,7),(-4,7)],light,False)
    for side in (-1,1):
        pts=[off(chest,side*10,-5),off(chest,side*11,1),off(chest,side*10,8),off(chest,side*7,15),off(chest,side*4,22)]
        for i in range(len(pts)-1):segmented(pts[i],pts[i+1],3.8 if i<2 else 3.1,3.3 if i<2 else 2.5,2)
    P(sp,[(-9,-3),(9,-3),(10,3),(6,5),(-7,5),(-10,2)],bronze)
    line(off(sp,-8,-2),off(sp,8,-2),light,2)
    for xx in (-9,9):
        P(off(sp,xx,2),[(-4,-3),(3,-4),(5,0),(3,6),(-3,5)],gold)
        line(off(sp,xx-2,0),off(sp,xx+2,0),shine)
        line(off(sp,xx-3,3),off(sp,xx+3,3),bronze)
    heart(off(sp,1,3),1.05)
    # Rounded shoulder armor with bright upper edge and copper underside.
    for q in (sb,sf):
        P(q,[(-6,3),(-7,-2),(-4,-6),(1,-8),(6,-6),(8,-2),(6,3),(1,6)],bronze)
        P(q,[(-5,1),(-5,-3),(-2,-6),(2,-6),(6,-3),(6,0),(1,3)],gold,False)
        P(q,[(-4,-3),(-1,-6),(3,-5),(4,-3),(-1,-2)],light,False)
    # Side-profile silver face that matches the body's 3/4 angle.
    P(head,[(-6,-5),(4,-6),(8,-1),(8,5),(3,9),(-4,8),(-7,2)],steel)
    P(head,[(-3,-2),(3,-3),(6,0),(6,4),(2,7),(-3,5),(-4,1)],silver,False)
    # The World helmet: angled, side-facing wedge with a sharp brow and cleaner eye opening.
    P(head,[(-9,-13),(-4,-17),(3,-19),(8,-18),(11,-10),(10,-4),(7,2),(2,7),(-4,5),(-8,0)],bronze)
    P(head,[(-8,-12),(-4,-15),(2,-17),(7,-17),(9,-10),(8,-5),(5,0),(1,4),(-4,3),(-6,-1)],gold,False)
    P(head,[(-6,-12),(-2,-14),(3,-16),(7,-16),(7,-11),(5,-8),(1,-5),(-3,-4)],light,False)
    line(off(head,-6,-12),off(head,-2,-6),shine)
    line(off(head,-1,-6),off(head,4,-3),shine)
    # Black face opening and a single visible eye to reinforce the side view.
    P(head,[(-3,-2),(2,-2),(7,-4),(8,-1),(6,3),(1,4),(-2,2)],black)
    P(head,[(3,-1),(6,-2),(5,0),(3,1)],(255,255,230),False)
    # Ear/side plates and jaw piece.
    P(head,[(-7,-4),(-5,-5),(-3,2),(-5,5),(-7,2)],gold)
    P(head,[(7,-5),(9,-3),(8,2),(5,5),(4,2)],gold)
    P(head,[(-1,4),(2,4),(5,3),(4,7),(1,8),(-1,6)],steel,False)
    line(off(head,1,6),off(head,4,6),shade)
    heart(off(chest,1,-5),.43)
    def fist(root,target):
        e=off(root,(target[0]-root[0])*.52,(target[1]-root[1])*.52+1)
        limb(root,e,5.9,4.9,steel,silver);segmented(e,target,5.3,4.2,3)
        P(target,[(-4,-4),(2,-5),(6,-2),(6,2),(2,5),(-4,3)],gold)
        P(target,[(0,-4),(4,-3),(5,0),(1,1),(-1,-1)],silver,False)
        for yy in (-2,0,2):line(off(target,3,yy),off(target,5,yy),shade)
        line(off(target,-4,-2),off(target,-4,2),light,2)
    deep=bronze; phi=light
    if rush:
        # Barragem com os dois braços juntos para a frente, lado a lado.
        for j in range(5):
            u=(phase*.85+j*.173)%1.
            base_y=(-14+j*7.0)+math.sin(phase*5+j)*2+float(pose.get("jo_y",0))
            reach=11+29*math.sin(math.pi*u)
            qf=off(sf,reach,base_y-2.0)
            qb=off(sb,reach-3.0,base_y+2.5)
            for q,trail_shift in ((qb,22),(qf,20)):
                line(off(q,-trail_shift,0),off(q,-5,0),(222,112,18),3)
                line(off(q,-trail_shift-3,-1),off(q,-7,-1),(255,242,134),1)
            fist(sb,qb)
            fist(sf,qf)
    elif punch or finger:
        y=float(pose.get('jo_y',0));q=off(sf,13+ext*.72,y);fist(sf,q)
        if finger:
            for yy in (-2,2):line(off(q,3,yy),off(q,3+finger,yy),deep,4);line(off(q,3,yy),off(q,3+finger,yy),phi,2)
    else:fist(sf,off(sf,9,11))
    return s


def road_roller(s,x,y,age,face=1):
    # Visible industrial silhouette for the fictional super; no generic orb.
    fall=max(0,1-min(1,age/18)); y=y-390*fall**1.5
    def pt(a,b):return (round(x+face*a),round(y+b))
    def poly(points,c):
        q=[pt(*v) for v in points];pygame.draw.polygon(s,c,q);pygame.draw.lines(s,(65,46,27),True,q,2)
    def wheel(cx,cy,r):
        pygame.draw.circle(s,(58,60,65),pt(cx,cy),r+2)
        pygame.draw.circle(s,(151,151,143),pt(cx,cy),r)
        pygame.draw.circle(s,(193,151,53),pt(cx,cy),int(r*.46))
        pygame.draw.circle(s,(93,75,45),pt(cx,cy),int(r*.19))
        pygame.draw.circle(s,(216,211,186),pt(cx,cy),r,2)
    wheel(-70,24,27);wheel(57,19,41)
    poly([(-102,-22),(-80,-53),(-31,-56),(-16,-31),(41,-36),(90,-22),(108,2),(105,15),(88,20),(81,-7),(38,-10),(20,18),(-47,18),(-55,-5),(-101,2)],(220,157,31))
    poly([(-79,-53),(-31,-56),(-16,-31),(-60,-29),(-102,-22)],(255,215,79))
    poly([(20,-35),(41,-36),(90,-22),(102,-6),(56,-16),(20,-16)],(255,210,67))
    poly([(-55,-54),(-55,-83),(-11,-83),(1,-54)],(117,111,97))
    poly([(-49,-77),(-18,-77),(-8,-55),(-49,-55)],(73,87,96))
    for n in range(5):pygame.draw.line(s,(132,92,30),pt(-37+n*7,-13),pt(-37+n*7,8),2)
    for n in range(6 if age>18 else 0):
        a=(n*17+age*4)%100-50; col=(255,203,57) if n%2 else (255,100,31)
        pygame.draw.line(s,col,pt(a,-28),pt(a+face*15,-43),2)

def projectile(s,p,cam,t):
    if not p.data.name.startswith('dio:roller'):return False
    road_roller(s,p.x-cam,p.y,p.age,p.facing)
    import sprites
    pose=sprites.full(dict(ground=True,lean=(-10 if p.age<=18 else 24 if p.age%4<2 else 36),arm_f=(60,115) if p.age<=18 else (90,55),arm_b=(15,120) if p.age<=18 else (65,45),leg_f=(65,-22),leg_b=(-44,-30),dio_hide_stand=True))
    fr=sprites.render_pose(p.owner.data.rig,pose,canvas=(240,sprites.CH),anchor=(120,sprites.GY))
    if p.facing<0:fr=pygame.transform.flip(fr,True,False)
    fall=max(0,1-min(1,p.age/18))**1.5
    s.blit(fr,(round(p.x-cam-120+p.facing*30),round(p.y-390*fall-35-sprites.GY)))
    return True


def time_stop_visual(s,elapsed,remaining,x=None,y=None):
    # Same expanding color sequence as Jotaro, centered on DIO's Stand.
    from renders.jotaro_render import time_stop_visual as chromatic_waves
    w,h=s.get_size()
    chromatic_waves(s,w/2 if x is None else x,h/2 if y is None else y,elapsed,remaining)

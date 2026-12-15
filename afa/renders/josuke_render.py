"""Native pixel-art renderer for Josuke and Crazy Diamond. No external assets."""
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
    # Animation phase supplied by sprites.build_clips; idle poses safely default to zero.
    phase = float(pose.get('ora_phase', 0.0))
    coat=(19,23,61); lit=(56,66,133); shadow=(10,12,34); gold=(220,184,72); blue=(60,95,185); skin=(232,189,158); skinhi=(248,218,187)
    flow=max(-8,min(10,float(pose.get('lean',0))*.34)); hem=hip[1]+18
    poly([off(sh,-8,-2),off(ch,-11,4),(hip[0]-12-flow,hem+6),(hip[0]-3,hem+4),off(hip,4,0)],coat)
    # uniform legs
    for k in ('b','f'):
        a,b,t=J['k'+k],J['a'+k],J['toe'+k]
        limb(J['hj'+k],a,5.6,4.8,coat,shadow if k=='b' else lit)
        limb(a,b,4.6,3.7,coat,lit)
        P(b,[(-4,-3),(3,-3),(6,1),(7,4),(-4,4)],(77,48,112));line(off(b,-2,2),off(b,5,2),(133,94,165))
    # short school jacket body
    poly([off(sh,-8,-3),off(sh,8,-3),off(hip,7,1),off(hip,-8,1)],coat)
    poly([off(ch,-4,-3),off(ch,5,-3),off(hip,5,-2),off(hip,-4,-2)],(220,174,61))
    poly([off(sh,-8,-4),off(ch,-4,-1),off(hip,-4,1),off(hip,-8,3)],lit,False)
    poly([off(sh,6,-3),off(ch,4,-1),off(hip,5,0),(hip[0]+8-flow*.2,hem-3),(hip[0]+2-flow*.3,hem-1)],coat)
    # collar / peace-like pins
    P(sh,[(-8,-6),(-4,-9),(-2,-2),(-5,5),(-7,7),(-7,1)],coat)
    P(sh,[(4,-9),(9,-5),(8,4),(5,8),(3,3),(4,-1)],coat)
    P(off(sh,1,-1),[(-4,-1),(0,-3),(4,-1),(1,2),(-2,2)],gold,False)
    # anchor emblems
    for sy in (-1,4):
        P(off(hip,-3,sy),[(-3,0),(0,-3),(3,0),(0,3)],gold,False)
        P(off(hip,-3,sy),[(-1,2),(1,2),(1,5),(-1,5)],gold,False)
    # arms close to body (Crazy Diamond attacks)
    for key,shoff,hh,c1,c2 in (('b',-4,J['hb'],shadow,lit),('f',5,J['hf'],coat,lit)):
        e=J['e'+key]; root=off(sh,shoff,0)
        limb(root,e,4.8,4.0,c1,c2); limb(e,hh,3.8,3.4,c1,c2)
        P(hh,[(-3,-3),(3,-3),(4,1),(1,4),(-3,3)],skin)
    # Lateral profile: a single visible eye, swept pompadour and ear.
    P(h,[(-6,-7),(3,-8),(7,-5),(7,-1),(7,3),(7,6),(3,9),(-4,7),(-7,2)],skin)
    P(h,[(0,-5),(5,-4),(5,0),(6,2),(5,6),(2,8),(-1,4)],skinhi,False)
    P(h,[(-9,1),(-12,-4),(-12,-10),(-8,-14),(0,-16),(10,-17),(14,-14),(15,-10),(11,-6),(5,-4),(-2,-4),(-5,2)],(15,16,35))
    P(h,[(-10,-9),(-6,-13),(1,-14),(10,-15),(13,-12),(10,-10),(2,-8),(-5,-8)],(47,53,106),False)
    for i in range(4):line(off(h,-8+i*5,-13-i*.5),off(h,-5+i*5,-9-i*.5),(81,94,153))
    P(h,[(-8,-2),(-5,-3),(-4,1),(-6,4),(-8,3)],skin)
    disc(off(h,-6,4),.8,(168,105,201));line(off(h,2,-1),off(h,7,-2),OUT,2)
    P(h,[(2,0),(6,-1),(7,1),(3,2)],(242,239,235),False);disc(off(h,5,0),1,(71,136,152));line(off(h,3,5),off(h,7,4),(111,64,68))
    for i in range(4):disc(off(hip,3,-11+i*5),1,gold)
    # golden heart pin at chest
    P(off(ch, -1,1),[(-4,-2),(-2,-4),(0,-2),(2,-4),(4,-2),(4,1),(0,5),(-4,1)],gold,False)
    # stand hide for some poses
    if pose.get('jo_hide_stand'):return s
    rush=bool(pose.get('ora_barrage')); kick=bool(pose.get('sp_kick')); punch=bool(pose.get('sp_punch'))
    combo=pose.get('combo_visual','')
    if combo and not (rush or kick or punch):
        kick=combo in ('standkick','kick','sweep','highkick','backkick','knee');punch=not kick
    ext=float(pose.get('sp_ext',16 if punch else 0)); ke=float(pose.get('sp_kick_ext',16 if kick else 0)); finger=float(pose.get('star_finger_len',0))
    # Continuous travel: same path on startup and recovery, independent of punch flags.
    front=min(39.0, (canvas[0]/2-28)/B-max(0,ext*.5+finger*.35))
    sx,sy=position(pose,-34.0,front,float(pose.get('sp_hover_y',-17)))
    sp=off(hip,sx,sy); chest=off(sp,3,-23); head=off(chest,2,-11); sf=off(chest,9,1); sb=off(chest,-8,1)
    pink=(194,58,91); phi=(240,118,143); deep=(101,34,61); navy=(70,148,183); sg=(134,205,229); sg2=(214,246,255); cloth=(126,194,219)
    # legs
    for k in (-1,1):
        knee=off(sp,k*10,10 if k<0 else 7); foot=off(sp,k*13 if k<0 else 7,23)
        if k==1 and kick:knee=off(sp,13+ke*.4,1);foot=off(sp,23+ke*.75,-5)
        limb(off(sp,k*4,1),knee,6,5,pink,deep if k<0 else phi);limb(knee,foot,5,4,navy,pink)
        disc(knee,3.5,sg);disc(knee,2.3,(230,240,255));P(foot,[(-4,-4),(4,-4),(7,0),(6,4),(-4,4)],navy)
    # rear arm/torso
    eb=off(sb,-5,10);hb=off(sb,5,14);limb(sb,eb,5,4,deep,pink);limb(eb,hb,4,4,navy,pink)
    P(chest,[(-10,-5),(8,-5),(12,3),(8,12),(5,22),(-6,22),(-9,12),(-13,3)],pink)
    P(chest,[(-10,-3),(-2,-4),(-1,5),(-7,8),(-10,3)],sg);P(chest,[(1,-4),(8,-4),(10,5),(3,8),(1,4)],sg);line(off(chest,2,-3),off(chest,7,-2),sg2,2)
    for yy in (9,13,17):line(off(chest,-4,yy),off(chest,6,yy),deep)
    line(off(chest,-6,4),off(chest,7,4),(220,236,255),1); line(off(chest,-5,20),off(chest,4,20),deep,2)
    P(sp,[(-7,-2),(8,-2),(8,3),(-7,3)],sg);P(sp,[(-5,3),(6,3),(8,13),(-4,11)],cloth);line(off(sp,0,4),off(sp,2,11),(145,147,167))
    for q in (sb,sf):
        P(q,[(-6,-4),(4,-5),(7,0),(5,5),(-5,5)],sg);line(off(q,-4,-1),off(q,5,-1),sg2,2);P(q,[(-2,-4),(0,-10),(3,-4)],(185,190,205))
    # heart chestplate and face mask vibe
    P(off(chest,1,11),[(-5,-2),(-2,-4),(0,-2),(3,-4),(6,-2),(5,1),(0,6),(-4,2)],sg);P(off(sp,0,1),[(-4,-2),(-2,-3),(0,-1),(2,-3),(4,-2),(0,4)],(218,231,239))
    P(head,[(-6,-6),(5,-6),(8,-1),(6,6),(0,9),(-5,6)],pink);P(head,[(0,-3),(6,-1),(5,4),(1,6)],phi,False)
    P(head,[(-8,-4),(-8,-13),(-3,-16),(1,-14),(6,-16),(9,-13),(8,-3),(6,1),(4,-4),(-2,-5),(-5,3)],sg);P(head,[(-7,-13),(-3,-15),(1,-13),(6,-15),(8,-12),(1,-9)],sg2,False)
    P(head,[(-5,-4),(7,-4),(7,0),(2,3),(-4,0)],OUT);line(off(head,2,-2),off(head,6,-2),(242,235,241));disc(off(head,5,-2),.8,(236,88,117))
    P(head,[(-4,0),(2,2),(7,-1),(6,2),(2,4),(-4,2)],(166,179,198),False);line(off(head,2,5),off(head,5,4),deep)
    def fist(root,target):
        e=off(root,(target[0]-root[0])*.52,(target[1]-root[1])*.52+1)
        limb(root,e,5,4.3,pink,phi);limb(e,target,4.3,3.7,navy,(74,90,138))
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
                    pygame.draw.line(a,(255,190,86,155-k*35),p1,p2,max(1,round((4-k)*scale)))
                    s.blit(a,(0,0))
    elif finger>0:
        base=off(sf,15,2)
        tip=off(base,finger+15,0)
        fist(sf,base)
        a=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        for yy in (-4,4):
            pygame.draw.line(a,(82,161,225,220),T(off(base,-4,yy)),T(off(tip,0,yy)),7)
            pygame.draw.line(a,(223,243,255,200),T(off(base,-2,yy)),T(off(tip,-2,yy)),3)
        s.blit(a,(0,0))
    elif kick:
        knee=off(sp,13+ke*.35,2);foot=off(sp,24+ke*.74,-5); limb(off(sp,4,1),knee,5.5,4.6,pink,phi); limb(knee,foot,4.8,4.0,navy,pink); P(foot,[(-4,-4),(4,-4),(7,0),(6,4),(-4,4)],navy)
        fist(sb,off(sb,-12,12))
    elif punch:
        tar=off(sf,19+ext,0); fist(sf,tar); fist(sb,off(sb,-8,12))
    else:
        fist(sf,off(sf,6,13)); fist(sb,off(sb,-12,12))
    return s


def impact(s,x,y,age,life,heavy,direction):
    q=max(0,min(1,age/life));r=(38 if heavy else 23)*(0.62+.55*math.sin(math.pi*q));alpha=round(255*(1-q)); layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    for col,fac in [((219,48,30,alpha),1.0),((255,140,32,alpha),.75),((255,224,95,alpha),.47),((255,255,255,alpha),.25)]:
        pts=[]
        for i in range(20):
            a=i*math.tau/20+direction*.16; k=(.82+.18*math.sin(i*3.3)) if i%2==0 else .18
            pts.append((x+math.cos(a)*r*fac*k,y+math.sin(a)*r*fac*k))
        pygame.draw.polygon(layer,col,pts)
    s.blit(layer,(0,0))


def projectile(s,p,cam,t):
    if getattr(getattr(p.owner,'data',None),'id','')!='josuke':return False
    if not p.data.name.startswith("Crazy Diamond:"):return False
    x,y=p.x-cam,p.y; d=p.facing
    a=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if 'Fragmento' in p.data.name:
        for i in range(6):
            xx=x-d*(i*7);yy=y+math.sin(t*11+i*2)*9
            pygame.draw.line(a,(173,65,252,140),(xx-d*22,yy),(xx,yy),3)
            pygame.draw.polygon(a,(219,205,181),[(xx-4,yy-3),(xx+4,yy-5),(xx+7,yy+2),(xx,yy+5)])
            pygame.draw.line(a,(255,242,205),(xx-3,yy-3),(xx+4,yy-5),1)
    else:
        for rad,col,a0 in ((34,(255,190,226),80),(22,(146,226,255),110),(10,(255,255,255),180)):
            pygame.draw.circle(a,(*col,a0),(round(x),round(y)),rad)
    s.blit(a,(0,0));return True


def fx(s,x,y,d,pose):
    k=pose.get('jo_power',0.);u=pose.get('jo_u',0.);style=pose.get('jo_style','punch');phase=pose.get('jo_phase',0.)
    if k<=0:return
    # Violet, tapering aura around the Stand/user; warm impact flares in active phase.
    for i in range(14):
        xx=x+d*(12+i*3-20);base=y-5-abs(i-6)*.9;h=(45+27*(.5+.5*math.sin(i*2.2+phase*.35)))*k
        pygame.draw.polygon(s,(108,22,222,round(95*k)),[(xx-6,base),(xx-9,base-h*.45),(xx-3,base-h),(xx+3,base-h*.55),(xx+8,base)])
        pygame.draw.polygon(s,(208,62,255,round(115*k)),[(xx-3,base),(xx-4,base-h*.44),(xx,base-h*.78),(xx+4,base)])
    if not pose.get('jo_active'):return
    if style in ('rush','superrush'):
        for j in range(9):
            xx=x+d*(49+17*math.sin(phase*.8+j*2)); yy=y-61+(j-4)*5
            pygame.draw.line(s,(166,60,246,round(170*k)),(xx-d*31,yy),(xx,yy),3)
            pygame.draw.line(s,(255,220,148,round(215*k)),(xx-d*17,yy),(xx+4*d,yy),1)
        impact(s,x+d*85,y-58,(phase%5)/50,.14,style=='superrush',d)
    elif 'restore' in style:
        cx=x+d*66;cy=y-55
        for j in range(3):
            r=10+j*9+(phase%8);pygame.draw.circle(s,(186,83,251,round((150-j*35)*k)),(round(cx),round(cy)),round(r),2)
        for j in range(8):
            a=j*math.tau/8+phase*.14;px=cx+math.cos(a)*30;py=cy+math.sin(a)*22
            pygame.draw.polygon(s,(240,214,172,210),[(px-3,py-3),(px+4,py-2),(px+2,py+4)])
        impact(s,cx,cy,(phase%6)/60,.15,style.startswith('super'),d)
    else:impact(s,x+d*68,y-(30 if style=='slam' else 58),(phase%6)/60,.15,style in ('slam','dash'),d)

def fighter_layer(s,f,frame,cam,gy):
    if f.data.id!='josuke':return False
    from settings import GROUND_Y
    from characters.josuke import animation
    from player import phase_u
    x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;pos=(round(x-frame.get_width()/2),round(y-gy));m=f.move if f.state=='attack' else None
    if not m:s.blit(frame,pos);return True
    u=phase_u(m,max(0,f.move_f));p=animation(m.slot,u,m);layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if m.cost>=75:
        layer.fill((25,4,47,round(110*min(1,u*7,(1-u)*7))));s.blit(layer,(0,0));layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if p['jo_style']=='dash' or (m.slot=='hv_ult' and u<1/3):
        for i in (3,2,1):
            ghost=frame.copy();ghost.set_alpha(round(p['jo_power']*(85-i*18)));s.blit(ghost,(pos[0]-d*i*12,pos[1]))
    fx(layer,x,y,d,p);s.blit(layer,(0,0));s.blit(frame,pos)
    if m.slot in ('hv_ult','sk_ult') and f.move_f>=m.startup+m.active-2 and getattr(f,'last_hit_f',-999)>=m.startup+m.active-2:
        fade=max(0.,1-(f.move_f-m.startup-m.active+2)/12)
        if fade>0:
            flare=pygame.Surface(s.get_size(),pygame.SRCALPHA)
            cx=x+d*85;cy=y-55;radius=90+55*(1-fade)
            for j in range(12):
                a=j*math.tau/12;da=.09
                pygame.draw.polygon(flare,(255,172,37,round(180*fade)),[(cx,cy),(cx+math.cos(a-da)*radius,cy+math.sin(a-da)*radius),(cx+math.cos(a+da)*radius,cy+math.sin(a+da)*radius)])
            pygame.draw.circle(flare,(255,246,179,round(225*fade)),(round(cx),round(cy)),round(18+fade*27))
            s.blit(flare,(0,0))
    return True

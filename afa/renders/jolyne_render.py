"""Native pixel-art renderer for Jolyne and Stone Free. No external assets."""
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
    phase=float(pose.get('ora_phase',0.)); skin=(229,180,137); skinhi=(255,219,173); dark=(19,48,47); green=(32,78,73); light=(55,110,98); grid=(139,151,116); gold=(212,155,74)
    def textile(a,b,wa,wb):
        limb(a,b,wa,wb,green,light)
        vx,vy=b[0]-a[0],b[1]-a[1]; ln=max(.1,math.hypot(vx,vy));nx,ny=-vy/ln,vx/ln
        for t in (.26,.60):
            q=off(a,vx*t,vy*t);w=wa+(wb-wa)*t-1
            line(off(q,nx*w,ny*w),off(q,-nx*w,-ny*w),grid)
        line(off(a,-nx*wa*.32,-ny*wa*.32),off(b,-nx*wb*.32,-ny*wb*.32),grid)
    for k in ('b','f'):
        a,b=J['k'+k],J['a'+k];textile(J['hj'+k],a,5.0,4.2);textile(a,b,4.2,3.2)
        for yy in (-3,4):P(off(a,0,yy),[(-3,-2),(2,-3),(3,2),(-2,3)],gold)
        P(b,[(-4,-4),(3,-4),(7,1),(6,4),(-4,4)],dark);line(off(b,-3,3),off(b,6,3),gold)
    for k,side in [('b',-5),('f',5)]:
        if k=='f':continue
        e,hand=J['e'+k],J['h'+k];limb(off(sh,side,0),e,3.3,2.5,skin,skinhi);limb(e,hand,2.6,2.1,skin,skinhi);P(hand,[(-2,-3),(2,-3),(3,1),(1,3),(-2,2)],skin)
    poly([off(sh,-7,-2),off(sh,7,-2),off(ch,7,7),off(hip,5,1),off(hip,-5,1),off(ch,-7,7)],skin)
    poly([off(sh,-7,-3),off(sh,-3,-3),off(ch,-2,-1),off(sh,3,-3),off(sh,7,-3),off(ch,7,13),off(ch,1,8),off(ch,-6,14)],green)
    P(ch,[(-6,-1),(1,4),(6,-1),(4,5),(1,8),(-5,5)],light,False)
    for a,b in [((-6,-1),(6,6)),((6,-1),(-5,7)),((-6,3),(6,3)),((0,-2),(0,8)),((-6,6),(-4,12)),((6,6),(5,11))]:line(off(ch,*a),off(ch,*b),grid)
    P(ch,[(-3,-3),(-1,-4),(1,-2),(3,-4),(5,-2),(4,1),(1,5),(-3,1)],(71,126,201));line(off(ch,-1,-2),off(ch,3,2),(184,109,220));line(off(ch,3,-2),off(ch,-1,2),(184,109,220))
    P(hip,[(-6,-3),(6,-3),(7,2),(-6,2)],dark);P(hip,[(-2,-3),(3,-3),(3,0),(-2,0)],gold)
    e,hand=J['ef'],J['hf'];limb(off(sh,5,0),e,3.4,2.5,skin,skinhi);limb(e,hand,2.6,2.1,skin,skinhi);P(hand,[(-2,-3),(2,-3),(3,1),(1,3),(-2,2)],skin);line(off(hand,-2,-3),off(hand,2,-3),(75,164,194),2)
    # Two buns, blonde braids and side-facing facial detail.
    for i in range(4):
        q=off(h,-9-i*2,2+i*.8+math.sin(phase*.15+i)*.7);P(q,[(-3,-2),(1,-3),(3,0),(1,3),(-3,2)],(197,156,49));line(off(q,-2,-1),off(q,1,1),(255,225,103))
    for q in (off(h,-7,-11),off(h,4,-13)):
        disc(q,5,dark);disc(off(q,-1,-1),3,green);line(off(q,-3,1),off(q,1,-3),light);line(off(q,1,3),off(q,4,0),gold,2)
    P(h,[(-6,-7),(3,-8),(6,-5),(6,-1),(6,3),(6,6),(2,9),(-4,7),(-7,2)],skin)
    P(h,[(0,-5),(5,-4),(5,0),(6,2),(5,6),(2,8),(-1,4)],skinhi,False)
    P(h,[(-8,3),(-9,-6),(-6,-12),(1,-13),(7,-9),(8,-5),(3,-4),(-1,-7),(-5,-1)],dark)
    P(h,[(-7,-7),(-3,-12),(2,-11),(-1,-6),(-5,1),(-7,3)],(227,184,60));P(h,[(-5,-8),(-3,-11),(-1,-11),(-4,-3)],(255,229,114),False)
    P(h,[(0,-11),(3,-11),(7,-6),(7,-2),(4,-5)],(237,193,69));line(off(h,1,-1),off(h,6,-2),OUT);P(h,[(1,0),(5,-1),(6,1),(2,2)],(250,244,230),False);disc(off(h,4,0),1,(62,143,83));line(off(h,2,5),off(h,6,5),(56,119,75))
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
    pink=(85,178,206);phi=(156,227,238);deep=(38,82,119);navy=(61,126,165);sg=(114,116,153);sg2=(202,214,229)
    for k in (-1,1):
        knee=off(sp,k*10,10 if k<0 else 7);foot=off(sp,k*13 if k<0 else 7,23)
        if k==1 and kick:knee=off(sp,13+ke*.4,1);foot=off(sp,23+ke*.75,-5)
        limb(off(sp,k*4,1),knee,5.1,4.0,pink,deep if k<0 else phi);limb(knee,foot,4.2,3.5,navy,phi)
        P(knee,[(-3,-4),(2,-4),(4,0),(1,4),(-3,2)],phi);P(foot,[(-4,-4),(4,-4),(7,0),(6,4),(-4,4)],pink)
        for j in range(3):line(off(knee,-2,5+j*3),off(knee,2,5+j*3),deep)
    eb=off(sb,-5,10);hb=off(sb,5,14);limb(sb,eb,4.5,3.5,deep,pink);limb(eb,hb,3.5,3.5,navy,phi)
    P(chest,[(-10,-5),(8,-5),(12,3),(8,12),(5,22),(-6,22),(-9,12),(-13,3)],pink)
    P(chest,[(-10,-3),(-2,-4),(0,5),(-7,8),(-10,3)],phi,False);P(chest,[(1,-4),(8,-4),(10,5),(3,8),(1,4)],phi,False)
    P(chest,[(-5,10),(5,10),(5,20),(0,23),(-5,20)],navy);line(off(chest,0,10),off(chest,0,21),phi)
    for q in (sb,sf):
        disc(q,6,sg);disc(off(q,-1,-1),4,(151,150,180));
        for ox,oy in [(-2,-2),(2,-1),(0,3)]:P(off(q,ox,oy),[(-1,-1),(1,-1),(1,1),(-1,1)],deep,False)
    P(sp,[(-7,-2),(8,-2),(7,4),(0,8),(-6,4)],pink)
    P(head,[(-7,-6),(5,-7),(8,-1),(6,6),(1,10),(-5,6)],pink)
    P(head,[(-8,-3),(-7,-12),(-3,-15),(4,-15),(8,-10),(9,-3),(4,-1),(-4,-2)],navy)
    P(head,[(-4,-13),(4,-13),(6,-5),(-5,-5)],phi)
    for ox,oy in [(-3,-11),(2,-11),(-2,-7),(3,-7),(-4,4),(4,4)]:disc(off(head,ox,oy),.65,deep)
    P(head,[(-7,-4),(7,-5),(8,-1),(4,2),(1,1),(-4,2),(-7,0)],(30,82,56));P(head,[(-6,-3),(-1,-3),(-1,0),(-5,0)],(110,222,91),False);P(head,[(1,-3),(6,-4),(6,-1),(2,0)],(142,247,99),False);line(off(head,1,5),off(head,5,4),deep)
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
    k=p.get('j_power',0.); phase=p.get('j_phase',0.); u=p.get('j_u',0.); style=p.get('j_style','punch')
    if k<=0:return
    cx=x+d*77;cy=y-55; blue=(22,116,242); cyan=(70,226,255); pale=(223,251,255); orange=(255,124,38)
    def line(a,b,col,w=1):pygame.draw.line(s,col,a,b,w)
    def ring(px,py,rx,ry,col,w=1):pygame.draw.ellipse(s,col,(round(px-rx),round(py-ry),max(1,round(rx*2)),max(1,round(ry*2))),w)
    def star(px,py,r,col):
        pygame.draw.polygon(s,col,[(px+math.cos(i*math.tau/18)*r*(1 if i%2==0 else .23),py+math.sin(i*math.tau/18)*r*(1 if i%2==0 else .23)) for i in range(18)])
    if style in ('superrush','superweb','web','pillar','orbit','dash'):
        for j in range(13):
            xx=x+(j-6)*5;h=(35+25*math.sin(j*1.9+phase*.34)**2)*k
            pygame.draw.polygon(s,(*blue,round(135*k)),[(xx-6,y),(xx-9,y-16),(xx,y-h),(xx+6,y-15),(xx+7,y)])
            pygame.draw.polygon(s,(*cyan,round(130*k)),[(xx-3,y),(xx-4,y-15),(xx,y-h*.65),(xx+3,y)])
        ring(x,y-2,39,8,(*cyan,round(190*k)),2)
    if not p.get('j_active'):return
    if style in ('web','superweb'):
        rx=30 if style=='web' else 48; ry=44 if style=='web' else 65; px=cx+d*36
        for j in range(5):ring(px,cy,rx*(j+1)/5,ry*(j+1)/5,(*cyan,220),1)
        for j in range(16):
            a=j*math.tau/16+phase*.035;line((px,cy),(px+rx*math.cos(a),cy+ry*math.sin(a)),(*pale,205))
        for j in range(8):
            t=j*math.tau/8+phase*.09;line((x+d*30,y-65),(px+rx*math.cos(t),cy+ry*math.sin(t)),(*cyan,150),1)
        star(px+d*rx*.7,cy,25+10*math.sin(phase*.4)**2,(*orange,210));star(px+d*rx*.7,cy,12,(*pale,245))
    elif style in ('rush','superrush'):
        for j in range(9):
            xx=cx+d*(20+22*math.sin(phase*.8+j*2));yy=cy+(j-4)*6;line((xx-d*48,yy),(xx,yy),(*blue,160),4);line((xx-d*28,yy),(xx,yy),(*cyan,230),2)
        star(cx+d*43,cy,34,(*orange,210));star(cx+d*43,cy,17,(*pale,245))
    elif style=='thread':
        for j in range(7):
            pts=[(x+d*(18+i*18),cy+(j-3)*5+math.sin(i*.75+j+phase*.2)*12*math.sin(i*math.pi/10)) for i in range(11)]
            pygame.draw.lines(s,(*blue,160),False,pts,3);pygame.draw.lines(s,(*pale,235),False,pts,1)
        star(cx+d*105,cy,18,(*orange,230))
    elif style=='pillar':
        for j in range(5):
            xx=cx+d*j*18; h=70+25*math.sin(j+phase*.2)**2
            pygame.draw.polygon(s,(*blue,200),[(xx-12,y),(xx-6,y-h*.65),(xx+2,y-h),(xx+6,y-h*.3),(xx+13,y)])
            pygame.draw.polygon(s,(*pale,230),[(xx-3,y),(xx+2,y-h),(xx+5,y)])
    elif style in ('orbit','kick','rise','slam'):
        for j in range(4):ring(cx,cy,23+j*7,13+j*6,(*cyan,190-j*24),2)
        star(cx+d*25,cy,24,(*orange,210));star(cx+d*25,cy,10,(*pale,240))
    else:star(cx,cy,24,(*orange,220));star(cx,cy,12,(*pale,240))
    for j in range(8):
        a=j*2.4+phase*.16;r=18+j*6;xx=cx+math.cos(a)*r;yy=cy+math.sin(a)*r*.75;line((xx,yy),(xx+d*7,yy-2),(*cyan,185))


def fighter_layer(s,f,frame,cam,gy):
    if f.data.id!='jolyne':return False
    from settings import GROUND_Y
    from characters.jolyne import animation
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

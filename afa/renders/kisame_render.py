"""Procedural Kisame sprites and stylized water effects."""
import math,pygame
from characters.kisame import pose_at,style
from renders.sakura_render import line,poly,circle,ellipse
INK=(20,27,39); WHITE=(239,253,255); BLUE=(64,161,239); PALE=(151,216,243)

def head(s,c,T,S,rig,pose):
    def at(p):return tuple(round(v) for v in T((c[0]+p[0],c[1]+p[1])))
    def shape(pts,col,edge=False):
        q=[at(p) for p in pts];pygame.draw.polygon(s,col,q)
        if edge:pygame.draw.lines(s,INK,True,q,max(1,round(S)))
    def stroke(pts,col,w=1):pygame.draw.lines(s,col,False,[at(p) for p in pts],max(1,round(w*S)))
    skin=rig['skin']; fusion=rig.get('kisame_fusion')
    if fusion:
        shape([(-10,4),(-13,-5),(-10,-13),(-5,-19),(0,-15),(5,-9),(10,-5),(14,0),(11,6),(5,10),(-4,8)],(151,174,193),True)
        shape([(-10,-4),(-5,-18),(-2,-8),(3,-5),(-3,4),(-6,8)],(88,111,139))
        shape([(0,0),(7,-2),(12,0),(10,5),(5,8),(0,6)],(196,212,222))
    else:
        shape([(-10,4),(-13,-4),(-11,-9),(-15,-13),(-8,-13),(-9,-18),(-3,-15),(1,-21),(4,-16),(10,-19),(8,-13),(13,-14),(10,-8),(13,-6),(8,2),(4,7),(-5,9)],(35,57,83),True)
        shape([(-11,-7),(-8,-13),(-3,-12),(1,-17),(2,-12),(8,-15),(5,-10),(-1,-8)],(66,94,122))
        shape([(-7,-7),(3,-9),(8,-5),(10,-1),(11,2),(8,6),(4,10),(-2,10),(-7,5)],skin,True)
        shape([(-7,-2),(-3,-1),(-2,5),(2,9),(-2,10),(-7,5)],(77,121,152))
        shape([(-9,-8),(-4,-10),(5,-9),(10,-6),(9,-3),(3,-5),(-8,-4)],(38,51,72),True)
        shape([(-3,-9),(5,-8),(9,-6),(8,-4),(-3,-6)],(177,189,204),True)
        stroke([(0,-7.4),(6,-6)],(65,75,90),.7);stroke([(1,-8),(0,-6),(3,-7.5),(2,-5.5)],(50,60,74),.7)
    shape([(0,-1),(7,-2.3),(9,-.6),(6,1.5),(2,1)],INK)
    shape([(2,-.3),(7,-1.2),(7,.5),(3,.8)],WHITE);stroke([(5,-.8),(5,.6)],INK,.8)
    for i in range(3):stroke([(-5+i*1.8,1.8),(-4+i*1.8,4.7)],(45,75,101),.8)
    stroke([(2,6),(8,4.5)],(43,67,86),1)
    if fusion:stroke([(3,6),(9,4.8)],WHITE,1)

def samehada(s,J,T,S,pose,rig):
    if rig.get('kisame_fusion'):return
    # The strap follows the torso and the wrapped fantasy prop follows the hand.
    ch=J['chest'];hip=J['hip'];
    a=T((ch[0]-7,ch[1]-5));b=T((hip[0]+8,hip[1]+6));line(s,INK,a,b,5*S);line(s,(161,143,109),a,b,3*S)
    x,y=J['hf'];ang=math.radians(pose.get('samehada_angle',-148));dx,dy=math.cos(ang),math.sin(ang);nx,ny=-dy,dx
    def at(t,w=0):return T((x+dx*t+nx*w,y+dy*t+ny*w))
    def shape(pts,col,edge=False):
        q=[at(t,w) for t,w in pts];poly(s,col,q)
        if edge:pygame.draw.lines(s,INK,True,[(round(a),round(b)) for a,b in q],max(1,round(S)))
    line(s,INK,at(-12),at(18),5*S);line(s,(163,137,77),at(-12),at(18),3*S)
    for i in range(6):line(s,(79,70,56),at(-10+i*4,-1.5),at(-8+i*4,1.5),S)
    shape([(14,-4),(21,-9),(57,-13),(72,-9),(78,-3),(76,6),(65,10),(24,9),(14,4)],(58,67,93),True)
    shape([(15,-5),(23,-9),(58,-12),(64,-10),(62,10),(24,9),(15,4)],(214,215,211),True)
    for i in range(9):
        t=19+i*5;w=8+(t-19)*.10
        line(s,(116,123,132),at(t,-w),at(t+5,w),.9*S)
        line(s,(247,245,235),at(t+1,-w+1),at(t+6,w-1),.7*S)
    for i in range(4):
        t=64+i*3;shape([(t,-5),(t+4,-10+i),(t+4,-3)],(83,96,121))
    px,py=at(0);circle(s,INK,px,py,3.5*S);circle(s,rig['skin'],px,py,2.6*S)

def fins(body,J,T,S,pose):
    """Continuous dorsal crest and tail; fins follow both animated forearms."""
    back=pygame.Surface(body.get_size(),pygame.SRCALPHA)
    q=pose.get('kisame_u',0);sway=math.sin(q*math.tau)*5
    hx,hy=J['head'];cx,cy=J['chest'];px,py=J['hip']
    def H(x,y):return(hx+x,hy+y)
    def C(x,y):return(cx+x,cy+y)
    def P(x,y):return(px+x,py+y)
    def shape(pts,col,edge=False):
        points=[tuple(round(v) for v in T(p)) for p in pts]
        pygame.draw.polygon(back,col,points)
        if edge:pygame.draw.lines(back,INK,True,points,max(1,round(S)))
    def stroke(pts,col,width=.8):
        pygame.draw.lines(back,col,False,[tuple(round(v) for v in T(p)) for p in pts],max(1,round(S*width)))
    # One uninterrupted silhouette from the enlarged head crest down the back
    # into the tail. The roots track head, torso and hips independently.
    tip=H(-35+sway*.24,-43)
    tailtip=P(-61+sway,-23)
    outline=[H(2,-11),H(-3,-23),H(-15,-34),tip,H(-28,-29),H(-24,-16),
             C(-23,-5),C(-20,6),P(-19,-4),P(-31,8),P(-45+sway,9),
             P(-54+sway,2),P(-55+sway,-10),tailtip,P(-64+sway,-9),
             P(-65+sway,5),P(-59+sway,16),P(-47+sway,23),P(-32,23),
             P(-17,16),P(0,4),C(1,5),H(1,5)]
    shape(outline,(126,151,174),True)
    shape([H(0,-12),H(-4,-22),H(-16,-33),tip,H(-24,-27),H(-14,-18),H(-9,-8),C(-13,1),C(-10,10),H(1,5)],(172,192,207))
    shape([H(-24,-16),C(-23,-5),C(-20,6),P(-19,-4),P(-31,8),P(-45+sway,9),P(-54+sway,2),P(-55+sway,-10),tailtip,P(-63+sway,-8),P(-62+sway,5),P(-55+sway,13),P(-43+sway,17),P(-28,16),P(-13,6),C(-7,5),H(-9,1)],(100,123,149))
    shape([P(-58+sway,5),P(-49+sway,14),P(-36,16),P(-20,10),P(-5,0),P(-12,12),P(-30,20),P(-46+sway,20),P(-55+sway,15)],(184,201,213))
    stroke([H(-17,-23),H(-18,-13),C(-17,-2)],(74,99,126))
    stroke([H(-12,-18),H(-13,-9),C(-12,0)],(92,115,139))
    # Broad fin roots overlap the actual elbow-to-wrist segment, rather than
    # touching it at a single point. In-plane rotation follows each forearm.
    for key in ('b','f'):
        ex,ey=J['e'+key];hx2,hy2=J['h'+key];dx,dy=hx2-ex,hy2-ey
        length=max(.001,math.hypot(dx,dy));ux,uy=dx/length,dy/length
        nx,ny=uy,-ux
        # Root tracks the entire forearm; the fin sweeps outward/upward,
        # with a slight rotation depending on the actual arm direction.
        side=1 if key=='f' else -1
        if nx*side<0:nx,ny=-nx,-ny
        def A(t,n):return(ex+ux*t+nx*n,ey+uy*t+ny*n)
        def F(x,y):return(ex+side*x+ux*3,ey+y+uy*3)
        span=30 if key=='f' else 36
        shade=(145,170,190) if key=='f' else (119,145,169)
        light=(184,204,216) if key=='f' else (153,178,196)
        shape([A(-3,-2),A(-4,4),F(span*.48,2),F(span*.84,-11),F(span,-32),F(span*.55,-24),F(span*.32,-14),A(length*.96,2),A(length*.93,-2)],shade,True)
        shape([F(span*.48,2),F(span*.84,-11),F(span,-32),F(span*.69,-19),F(span*.38,-8),A(length*.7,2)],light)
        shape([A(-3,2),F(span*.48,2),F(span*.38,-8),A(length*.84,1)],(100,126,151))
        for t in (.25,.43,.61):
            stroke([F(span*t,-4),F(span*(t+.12),-12),F(span*(t+.19),-19)],(92,119,145),.65)
    back.blit(body,(0,0));return back

def arc(s,x,y,r,t,d=1):
    for j in range(3):
        pts=[(round(x+d*math.cos(t*.18+i*.09)*r*(1-j*.14)),round(y+math.sin(t*.18+i*.09)*r*.75*(1-j*.14))) for i in range(31)]
        pygame.draw.lines(s,(64,155,224,160),False,pts,6-j);pygame.draw.lines(s,WHITE,False,pts,2)

def shark(s,x,y,w,h,t,d=1):
    def p(a,b):return(x+a*w*d,y+b*h)
    pts=[(-.52,0),(-.65,-.25),(-.40,-.12),(-.18,-.19),(-.03,-.48),(.09,-.20),(.29,-.15),(.50,-.03),(.46,.10),(.24,.19),(.04,.17),(-.17,.37),(-.12,.12),(-.39,.10),(-.65,.28)]
    poly(s,(53,143,218,225),[p(*v) for v in pts]);poly(s,(161,226,252,245),[p(*v) for v in [(-.46,0),(-.12,-.15),(.28,-.12),(.48,-.02),(.25,.04),(-.17,.11)]])
    poly(s,WHITE,[p(*v) for v in [(.08,.04),(.46,.02),(.39,.13),(.15,.17),(-.1,.12)]])
    xx,yy=p(.31,-.07);circle(s,INK,xx,yy,2)
    for i in range(3):line(s,(53,107,164),p(.03-i*.06,-.10),p(-.01-i*.06,.04),2)

def effect(s,k,x,y,w,h,t,d=1):
    if k in ('slash','spin','rush','rise','drop'):arc(s,x,y,min(w,h)*.48,t,d);return
    if k in ('shark','school'):
        for i in range(3 if k=='school' else 1):shark(s,x-(i-1)*w*.18*d if k=='school' else x,y+(i-1)*h*.31 if k=='school' else y,w*.55 if k=='school' else w*.75,h*.48 if k=='school' else h*.76,t,d)
    elif k=='dragon':
        for i in range(11):
            xx=x-w*.42*d+i*w*.073*d;yy=y+math.sin(i*.62-t*.14)*h*.26;ellipse(s,(47,136,225,180),xx,yy,w*.13,h*.18);ellipse(s,(164,231,255,220),xx,yy-h*.035,w*.10,h*.10)
        shark(s,x+w*.37*d,y,w*.34,h*.48,t,d)
    else:
        for i in range(8):
            xx=x+(i-3.5)*w/8;yy=y+math.sin(i*.8-t*.23)*h*.19
            if k=='pillar':yy=y+h*.3-i*h*.087;xx=x+math.sin(i+t*.1)*w*.13
            ellipse(s,(33,132,224,130),xx,yy,w*.19,h*.25);ellipse(s,(91,199,247,200),xx,yy-h*.06,w*.16,h*.18);ellipse(s,(222,250,255,230),xx,yy-h*.12,w*.14,h*.075)
    for i in range(16):
        a=i*2.4+t*.14;rr=.25+((i*13+t*3)%50)/100;xx=x+math.cos(a)*w*rr;yy=y+math.sin(a)*h*rr
        circle(s,(190,239,255,190),xx,yy,1+i%3)

def projectile(s,p,cam,t):
    if not p.data.name.startswith('kisame:'):return False
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(l,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(l,(0,0));return True

def fusion_data(data):
    from copy import copy
    c=copy(data);c.rig=dict(data.rig,kisame_fusion=True,itachi_attire=False,skin=(151,174,193),torso=(151,174,193),under=(151,174,193),arm_up=(151,174,193),arm_lo=(151,174,193),belt=(62,66,77),leg_up=(58,72,101));return c

def frame(data,slot,u):
    import sprites
    m=data.moves[slot];p=pose_at(slot,u,m);p['kisame_u']=u;d=fusion_data(data) if p.get('kisame_fusion') else data;cw=sprites.clip_canvas_width(d.rig);g=sprites.GY
    out=sprites.render_pose(d.rig,p,canvas=(cw,sprites.CH),anchor=(cw//2,g));l=pygame.Surface(out.get_size(),pygame.SRCALPHA)
    if .30<u<.75:
        k=style(slot)
        if not m.projectile and k in ('slash','spin','rush','rise','drop'):arc(l,cw//2+20,g-49,49,u*m.total)
        elif m.projectile:effect(l,k,cw//2+52,g-45,90,70,u*m.total)
    l.blit(out,(0,0));return l

def backdrop(s,fighters,cam):
    for f in fighters:
        if f.data.id=='kisame' and f.state=='attack' and f.move and style(f.move.slot) in ('ocean','school') and f.move_f>=f.move.startup:
            w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA);l.fill((26,128,196,115))
            for i in range(30):
                x=(i*97+int(math.sin(i+f.move_f*.04)*20))%w;y=h-(i*41+f.move_f*2)%h;ellipse(l,(191,237,255,170),x,y,2+i%5,2+i%5,1)
            for i in range(8):line(l,(118,217,249,85),(i*w/8,0),(i*w/8-45,h),12)
            s.blit(l,(0,0));break

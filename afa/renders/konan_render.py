"""Hand-drawn procedural paper animation; no external art assets."""
import math,random,pygame
from characters.konan import pose_at,style
from renders.sakura_render import line,poly,circle,ellipse
INK=(24,25,39); WHITE=(249,248,240); SHADE=(173,181,198); BLUE=(105,167,252)
def head(s,c,T,S,rig,pose):
    def at(p):return T((c[0]+p[0],c[1]+p[1]))
    def shape(pts,col,edge=False):
        q=[at(p) for p in pts];poly(s,col,q)
        if edge:pygame.draw.lines(s,INK,True,[(round(x),round(y)) for x,y in q],max(1,round(S)))
    def st(a,b,col,w=1):line(s,col,at(a),at(b),w*S)
    hair=(102,108,158);dark=(65,70,113);light=(144,151,195)
    # Rounded bob and gathered bun. Long pointed locks frame the profile.
    shape([(-13,-8),(-15,-13),(-12,-18),(-7,-19),(-3,-16),(-3,-12),(-7,-7)],dark,True)
    shape([(-11,-17),(-7,-18),(-5,-15),(-9,-14)],light)
    shape([(-11,8),(-14,2),(-14,-7),(-11,-13),(-6,-16),(1,-16),(8,-13),(11,-8),(12,3),(9,10),(4,7),(-3,9),(-8,12)],hair,True)
    shape([(-12,-7),(-11,1),(-8,9),(-5,6),(-7,-6),(-4,-13),(-8,-12)],dark)
    shape([(-6,-7),(2,-10),(7,-7),(8,-3),(8,0),(10,2),(8,3),(7,6),(4,9),(-1,9),(-5,5),(-7,0)],rig['skin'],True)
    shape([(-6,-2),(-3,0),(-2,5),(2,8),(-1,9),(-5,5),(-7,0)],(194,139,123))
    shape([(-12,-7),(-9,-13),(-4,-15),(1,-15),(0,-10),(-4,-5),(-6,-1),(-6,5),(-5,10),(-9,8),(-11,2)],hair,True)
    shape([(0,-15),(7,-13),(11,-8),(11,1),(9,9),(7,11),(8,2),(5,-3),(2,-8)],hair,True)
    shape([(-10,-9),(-7,-13),(-3,-14),(-5,-10),(-8,-5),(-9,1)],light)
    shape([(3,-13),(7,-10),(9,-5),(8,-6),(5,-9)],light)
    # Small amber eye, eyeliner and labret stud.
    shape([(0,-1),(4,-2),(7,-2),(6,0),(3,1)],INK)
    st((2,-.2),(6,-.7),(245,236,219),.8);st((5,-.6),(5,.4),(171,109,47),1.2)
    st((1,-3),(6,-3.5),dark,.8);st((3,5.2),(6,5.0),(128,77,74),.7)
    circle(s,(52,52,62),*at((4.5,6.6)),max(.6,.65*S))
    # Folded paper rose: silhouette with five overlapping angular petals.
    q=(-10,-12);circle(s,INK,*at(q),5.9*S);circle(s,(190,207,224),*at(q),5.1*S)
    for i in range(5):
        a=i*math.tau/5+.2
        pts=[(q[0]+math.cos(a)*4.6,q[1]+math.sin(a)*4.6),(q[0]+math.cos(a+1.2)*4.1,q[1]+math.sin(a+1.2)*4.1),(q[0]+math.cos(a+.5)*1.2,q[1]+math.sin(a+.5)*1.2)]
        shape(pts,(225,234,240) if i%2 else (167,188,210));st(pts[1],pts[2],(81,101,132),.65)
    shape([(-11,-13),(-8,-13),(-8,-10),(-11,-10)],(225,234,240),True)

def sheet(s,x,y,w,h,a,tone=WHITE,outline=True):
    ca,sa=math.cos(a),math.sin(a)
    def P(u,v):return(x+u*ca-v*sa,y+u*sa+v*ca)
    pts=[P(-w/2,-h/2),P(w*.43,-h*.46),P(w/2,h*.33),P(w*.28,h/2),P(-w/2,h*.44)]
    poly(s,tone,pts)
    if outline:pygame.draw.lines(s,(110,122,144),True,[(round(i),round(j)) for i,j in pts],1)
    poly(s,(205,216,227),[pts[2],pts[3],P(w*.27,h*.19)])

def wings(s,cx,cy,S,t,amount):
    # Two articulated origami wings, layered from the root toward the tips.
    flap=math.sin(t*.24)*.12;amount=max(.12,amount)
    for sign in (-1,1):
        span=(.78 if sign>0 else 1)*amount;root=(cx+sign*5*S,cy-5*S)
        def P(a,b):return(root[0]+sign*a*S*span,root[1]+(b+a*flap)*S*amount)
        outer=[(0,0),(8,-28),(23,-49),(39,-57),(52,-48),(57,-32),(55,-9),(48,19),(38,37),(26,45),(15,35),(9,12)]
        poly(s,(114,126,148),[P(*v) for v in outer]);poly(s,(227,232,239),[P(*v) for v in [(1,0),(10,-27),(23,-47),(39,-55),(50,-46),(55,-32),(53,-9),(46,18),(37,34),(26,43),(16,33),(10,10)]])
        # Long tapered folded sheets at the outer edge.
        for j in range(12):
            q=j/11;a=12+34*q;b=-32+43*q
            tip=(a+12+9*math.sin(q*math.pi),b+22+10*q)
            pts=[P(a-5,b-8),P(a+4,b-12),P(tip[0],tip[1]),P(tip[0]-7,tip[1]-3),P(a-7,b+1)]
            poly(s,WHITE if j%3 else (222,231,243),pts);pygame.draw.lines(s,(139,153,175),True,[(round(x),round(y)) for x,y in pts],1);line(s,(194,207,224),pts[1],pts[3],1)
        # Offset rows of short paper tiles laid over the long sheets.
        for j in range(8):
            for i in range(6-j//2):
                a=7+i*7+j*2;b=-37+j*10+abs(i-2)*2
                if a>47 or b>32 or (b>20 and (a<18 or a>42)):continue
                x,y=P(a,b);sheet(s,x,y,max(2,10*S*span),max(2,12*S*amount),sign*(.25+i*.075+flap),WHITE if (i+j)%3 else (222,232,241))

def decorate(body,J,T,S,pose,rig):
    u=pose.get('konan_u',0);k=pose.get('konan_style','idle');t=u*120
    l=pygame.Surface(body.get_size(),pygame.SRCALPHA);front=pygame.Surface(body.get_size(),pygame.SRCALPHA)
    cx,cy=T(J['chest'])
    if pose.get('konan_wings'):
        amount=min(1,max(0,(u-.18)*10),max(0,(.96-u)*10)) if u else 1
        wings(l,cx,cy,S, t,amount)
    if k not in ('idle','kick','sweep') and .17<u<.9:
        for j in range(12):
            a=j*2.399+t*.09;r=(9+j%4*5)*S;xx=cx+math.cos(a)*r;yy=cy+math.sin(a)*r
            hx,hy=T(J["head"])
            if abs(xx-hx)<12*S and abs(yy-hy)<12*S:continue
            sheet(front,xx,yy,4*S,6*S,a,WHITE,False)
    l.blit(body,(0,0));l.blit(front,(0,0));return l

def effect(s,k,x,y,w,h,t,d=1):
    # Deterministic particle movement across frames, rather than random flicker.
    rng=random.Random(620);r=min(w,h)*.38
    if k=='disc':
        for j in range(3):ellipse(s,(155,195,255),x,y,r+j*4,r+j*4,2)
        for j in range(21):
            a=j*math.tau/21+t*.23;rr=r*(.55+.4*(j%3)/2);sheet(s,x+math.cos(a)*rr,y+math.sin(a)*rr,10,17,a+.7)
        circle(s,WHITE,x,y,r*.23);line(s,(214,239,255),(x-d*r*2.5,y),(x,y),2)
    elif k in ('column','vortex','cinema','rain'):
        n=76 if k=='cinema' else 56
        for i in range(n):
            z=(rng.random()+t*.012)%1;a=rng.random()*math.tau+t*.12;rr=(.2+.8*rng.random())*w*.45
            xx=x+math.cos(a)*rr;yy=y+h*.48-z*h*.96
            if k=='rain':xx=x+(rng.random()-.5)*w;yy=y+h*.5-z*h
            if k=='cinema':xx=x+(rng.random()-.5)*w*.95
            sheet(s,xx,yy,7+i%5*1.5,9+i%4*2,a,WHITE if i%4 else (194,214,236),False)
        if k=='vortex':
            for j in range(4):ellipse(s,(189,217,255),x,y-h*.28+j*h*.19,w*.37,9+j*2,1)
        if int(t)%6<2:circle(s,(243,251,255),x,y,8,2)
    elif k in ('fan','stream','wings'):
        for i in range(30):
            q=(i/30+t*.018)%1;a=(rng.random()-.5)*1.6;rr=q*w*.75
            xx=x+d*(rr-w*.33);yy=y+math.sin(a)*rr+(rng.random()-.5)*h*.3
            sheet(s,xx,yy,8+i%3*2,11+i%4*2,a+t*.06,WHITE if i%4 else (198,215,237),False)
            if i%5==0:line(s,(166,204,255),(xx-d*17,yy),(xx,yy),1)
        if k=='wings':wings(s,x,y,.95,t,.9)
    if int(t)%7<3:
        for i in range(8):
            a=i*math.tau/8+t*.09;line(s,WHITE,(x+math.cos(a)*4,y+math.sin(a)*4),(x+math.cos(a)*18,y+math.sin(a)*18),2)

def projectile(s,p,cam,t):
    if not p.data.name.startswith('konan:'):return False
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(l,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(l,(0,0));return True

def frame(data,slot,u):
    import sprites
    m=data.moves[slot];p=pose_at(slot,u,m);cw=sprites.clip_canvas_width(data.rig);g=sprites.GY
    out=sprites.render_pose(data.rig,p,canvas=(cw,sprites.CH),anchor=(cw//2,g))
    if .19<u<.68 and not m.projectile and style(slot) not in ('kick','sweep'):
        for i in range(6):sheet(out,cw//2+22+i*5,g-48+math.sin(i+u*14)*10,5,8,i+u*7,WHITE,False)
    return out

def backdrop(s,fighters,cam):
    for f in fighters:
        if f.data.id!='konan' or f.state!='attack' or not f.move:continue
        k=style(f.move.slot)
        if k not in ('cinema','vortex','column','rain') or 'ult' not in f.move.slot:continue
        w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA);t=f.move_f
        if k=='cinema' and t<f.move.startup:
            l.fill((8,14,49,235))
            for j in range(25):
                y=(j*23+t*4)%h;line(l,(32,83,229,210),(0,y),(w,y),4);line(l,(170,219,255,190),(0,y+1),(w,y+1),1)
            import sprites
            p=pose_at(f.move.slot,.44,f.move);cw=240;g=230
            portrait=sprites.render_pose(f.data.rig,p,scale=2,canvas=(cw,300),anchor=(cw//2,g))
            l.blit(portrait,(w//2-portrait.get_width()//2,h//2-portrait.get_height()//2))
        else:l.fill((8,18,43,120))
        s.blit(l,(0,0));break

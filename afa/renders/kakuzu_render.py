"""Procedural elemental effects and both Kakuzu appearances."""
import math,random,pygame
from characters.kakuzu import pose_at,style
from renders.sakura_render import line,poly,circle,ellipse,shock,dust
INK=(20,21,27); WHITE=(245,250,255)

def head(s,c,T,S,rig,pose):
    def at(v):return tuple(round(k) for k in T((c[0]+v[0],c[1]+v[1])))
    def shape(pts,col,edge=False):
        q=[at(v) for v in pts];pygame.draw.polygon(s,col,q)
        if edge:pygame.draw.lines(s,INK,True,q,max(1,round(S)))
    def stroke(pts,col,w=1):pygame.draw.lines(s,col,False,[at(v) for v in pts],max(1,round(w*S)))
    form=rig.get('kakuzu_form');hood=(100,105,98) if form else (76,79,65)
    shape([(-11,9),(-13,0),(-13,-8),(-8,-15),(-2,-18),(5,-17),(10,-11),(11,-4),(9,5),(8,11),(2,9),(-4,12)],hood,True)
    shape([(-11,8),(-12,-6),(-8,-14),(-4,-16),(-5,-7),(-7,2),(-6,9)],(48,52,48))
    shape([(-8,-7),(-2,-16),(5,-16),(10,-9),(9,-6),(3,-8)],(137,142,131))
    shape([(-8,-5),(5,-6),(9,-3),(9,2),(6,6),(1,8),(-5,6),(-7,1)],rig['skin'],True)
    shape([(-8,-7),(-2,-8),(9,-7),(10,-3),(3,-3),(-8,-3)],(30,32,35),True)
    shape([(-2,-7),(7,-6.5),(8,-3.8),(-2,-3.8)],(159,165,170),True)
    stroke([(-1,-6),(6,-5.7)],(222,228,228),.7)
    stroke([(1,-5),(2,-4.2),(3,-5.4),(4,-4.3),(5,-5.3)],(48,50,53),.7)
    shape([(-7,1),(-3,2),(2,1),(7,2),(9,1),(8,6),(5,9),(0,10),(-5,8)],(38,40,36),True)
    shape([(-6,2),(-3,3),(-2,8),(-5,7)],(68,72,61))
    shape([(0,-1.7),(6,-2.6),(8,-1),(6,.8),(2,.4)],INK)
    shape([(2,-1),(6,-1.6),(6,.1),(3,.2)],(102,217,133));stroke([(5,-1.3),(5,.3)],(40,26,33),.8)
    stroke([(0,-2.8),(6,-3.1)],(60,47,38),.7)
    if form:
        for j in range(6):
            x=-4+j*2;shape([(x,6),(x+3,7),(x+math.sin(j)*4,20+j%2*3),(x-2,11)],(45+j*3,46+j*3,53+j*3))

def threads_behind(body,J,T,S,pose):
    back=pygame.Surface(body.get_size(),pygame.SRCALPHA);cx,cy=T(J['chest']); u=pose.get('kakuzu_u',0.)
    def tr(x,y):return (cx+x*S,cy+y*S)
    # Curved, tapered bundles with individual highlights; masks at shoulder height.
    for i in range(23):
        a=math.pi*1.04+i*math.pi*1.92/22;length=(35+16*math.sin(i*2.4)**2)*S
        dx=math.cos(a);dy=math.sin(a);dy=dy if dy<0 else dy*.55
        pts=[]
        for j in range(13):
            t=j/12;wave=math.sin(t*4.5+i+u*5)*10*S*t
            pts.append((cx+dx*length*t-dy*wave,cy+dy*length*t+dx*wave))
        for j in range(12):
            width=max(1,(8*(1-j/12)+1)*S);line(back,(24,25,33),pts[j],pts[j+1],width+2*S);line(back,(64,65,76),pts[j],pts[j+1],width)
            if j%2==0:line(back,(100,101,111),pts[j],pts[j+1],max(1,S*.8))
    for x,y,col in ((-24,-22,(172,48,70)),(22,-26,(56,126,195))):
        px,py=tr(x,y);ellipse(back,INK,px,py,8*S,10*S);ellipse(back,(218,223,225),px,py,7*S,9*S)
        line(back,(117,122,132),(px-4*S,py-5*S),(px+4*S,py-5*S),S)
        for side in (-1,1):ellipse(back,INK,px+side*3*S,py-2*S,1.5*S,2*S)
        ellipse(back,col,px,py+3*S,5*S,2.5*S);line(back,WHITE,(px-3*S,py+3*S),(px+3*S,py+3*S),S)
    back.blit(body,(0,0));return back

def fire(s,x,y,r,t):
    for i in range(15):
        a=i*math.tau/15+t*.14;rr=r*(.7+.32*math.sin(i*7+t*.2)**2)
        poly(s,(235,65,12,180),[(x+math.cos(a-.27)*r*.65,y+math.sin(a-.27)*r*.65),(x+math.cos(a)*rr*1.4,y+math.sin(a)*rr*1.4),(x+math.cos(a+.29)*r*.65,y+math.sin(a+.29)*r*.65)])
    for q,c in [(1,(250,98,15,220)),(.78,(255,170,24,245)),(.48,(255,231,109,255)),(.22,(255,255,237,255))]:circle(s,c,x,y,r*q)
    for i in range(10):
        a=i*2.4+t*.1;rr=r*(1.05+((i*7+t)%14)/30);circle(s,(255,192,61,210),x+math.cos(a)*rr,y+math.sin(a)*rr,2)

def wind(s,x,y,w,h,t,d):
    for i in range(9):
        a=t*.15+i*.7;pts=[(x+d*math.cos(a+j*.10)*w*.49,y+math.sin(a+j*.10)*h*.47) for j in range(26)]
        for width,col in ((5,(87,188,232,120)),(2,(223,253,255,240))):pygame.draw.lines(s,col,False,[(round(a),round(b)) for a,b in pts],width)
    for i in range(18):
        xx=x+((i*27+t*12)%int(w))-w/2;yy=y+math.sin(i*2.2+t*.14)*h*.36
        line(s,(239,255,255,220),(xx-d*18,yy),(xx+d*24,yy-4),2)

def lightning(s,x,y,w,h,t,d):
    rng=random.Random(int(t)//2+17)
    for i in range(7):
        pts=[(x-w*.52*d,y+(i-3)*h*.11)]+[(x+d*(-w*.5+w*j/9),y+(i-3)*h*.11+rng.uniform(-12,12)) for j in range(1,10)]
        pts=[(round(a),round(b)) for a,b in pts]
        pygame.draw.lines(s,(43,103,245,150),False,pts,7);pygame.draw.lines(s,(94,209,255,230),False,pts,4);pygame.draw.lines(s,WHITE,False,pts,1)

def earth(s,x,y,w,h,t):
    g=y+h*.39;factor=min(1,.25+t*.12)
    for i in range(9):
        xx=x+(i-4)*w/10;hh=h*(.35+.55*math.sin(i*2.3+1)**2)*factor;ww=w/9
        poly(s,(47,39,36),[(xx-ww*.6,g),(xx-ww*.45,g-hh*.55),(xx+ww*.12,g-hh),(xx+ww*.55,g-hh*.45),(xx+ww*.65,g)])
        poly(s,(133,110,83),[(xx-ww*.45,g-1),(xx-ww*.35,g-hh*.55),(xx+ww*.12,g-hh+2),(xx+ww*.13,g-2)])
        poly(s,(83,71,62),[(xx+ww*.12,g-hh+2),(xx+ww*.5,g-hh*.45),(xx+ww*.5,g),(xx+ww*.13,g)])
    dust(s,x,g,w*.48,t)

def thread(s,x,y,w,h,t):
    for i in range(13):
        a=i*math.tau/13;pts=[(x+math.cos(a)*w*.46*j/14+math.sin(j*.5+i+t*.16)*8*j/14,y+math.sin(a)*h*.48*j/14) for j in range(15)]
        pygame.draw.lines(s,(13,15,22,245),False,[(round(a),round(b)) for a,b in pts],5);pygame.draw.lines(s,(78,82,103,220),False,[(round(a),round(b)) for a,b in pts],2)
    circle(s,(205,224,243,210),x,y,5+2*abs(math.sin(t*.3)))

def effect(s,k,x,y,w,h,t,d=1):
    r=min(w,h)*.40
    if k=='fire':fire(s,x,y,r,t)
    elif k=='earth':earth(s,x,y,w,h,t)
    elif k=='wind':wind(s,x,y,w,h,t,d)
    elif k=='lightning':lightning(s,x,y,w,h,t,d)
    elif k=='thread':thread(s,x,y,w,h,t)
    elif k in ('combo','storm'):
        # White-blue torrent over a lower orange fire stream.
        for i in range(8):
            xx=x-w*.46*d+i*w*.12*d;yy=y+math.sin(t*.18+i*.6)*8
            ellipse(s,(48,137,220,110),xx,yy,w*.15,h*.34)
            ellipse(s,(156,229,255,220),xx,yy,w*.14,h*.24)
            ellipse(s,(245,254,255,240),xx,yy,w*.13,h*.13)
            ellipse(s,(247,93,14,210),xx,yy+h*.32,w*.14,h*.08)
        wind(s,x,y,w,h*.82,t,d)
        if k=='storm':lightning(s,x,y,w,h,t,d)

def projectile(s,p,cam,t):
    if not p.data.name.startswith('kakuzu:'):return False
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(layer,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(layer,(0,0));return True

def frame(data,slot,u):
    import sprites
    m=data.moves[slot];p=pose_at(slot,u,m);p['kakuzu_u']=u;cw=sprites.clip_canvas_width(data.rig);g=sprites.GY
    out=sprites.render_pose(data.rig,p,canvas=(cw,sprites.CH),anchor=(cw//2,g));layer=pygame.Surface(out.get_size(),pygame.SRCALPHA)
    if .29<u<.72:
        k=style(slot)
        if m.projectile:effect(layer,k,cw//2+48,g-48,90,65,u*m.total)
        else:shock(layer,cw//2+27,g-45,13,u*m.total)
    layer.blit(out,(0,0));return layer

def backdrop(s,fighters,cam):
    for f in fighters:
        if f.data.id=='kakuzu' and f.state=='attack' and f.move and style(f.move.slot) in ('combo','storm') and f.move_f>=8:
            l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((8,14,26,125));w,h=s.get_size()
            for i in range(10):
                y=10+(i*19)%int(h-20);x=(i*91+f.move_f*19)%w;line(l,(190,225,250,125),(x,y),(x+55,y),1)
            s.blit(l,(0,0));break

"""Pixel-art head and imaginary clay-creature effects. Coordinates in game pixels."""
import math, random
import pygame
OUT=(48,43,40);GOLD=(228,194,67);LIT=(255,229,128);DARK=(143,112,42)

def head(c,pose,poly,line,circle,skin):
    def p(x,y):return c[0]+x,c[1]+y
    def P(points,col,outline=True):
        pts=[p(x,y) for x,y in points]
        if outline:poly(pts,col,True)
        poly(pts,col,False)
    def L(a,b,w,col):line(p(*a),p(*b),w,col,False)
    # High tied ponytail, swept behind head; follows the pose instead of obscuring the face.
    sway=math.sin(float(pose.get('deidara_u',0))*math.tau)*2
    P([(-4,-10),(-10,-17),(-19,-23+sway),(-24,-29+sway),(-17,-31+sway),(-8,-27+sway),(-2,-23),(1,-19),(-4,-20),(-11,-21+sway),(-8,-15)],DARK)
    P([(-4,-15),(-10,-22),(-21,-27+sway),(-16,-29+sway),(-7,-25+sway),(-1,-20),(-8,-21)],GOLD,False)
    L((-5,-18),(-1,-16),2,(77,53,39))
    # Face and bandana.
    P([(-7,-8),(3,-9),(8,-5),(8,1),(10,3),(6,5),(3,9),(-4,8),(-8,2)],skin)
    P([(0,-5),(6,-4),(7,1),(6,5),(3,7),(-1,6)],(249,209,173),False)
    P([(-9,-10),(-7,-15),(0,-18),(7,-14),(10,-10),(10,-6),(3,-5),(-3,-7),(-7,2),(-10,3)],GOLD)
    P([(-8,-12),(-4,-16),(1,-16),(6,-13),(1,-12),(-3,-9)],LIT,False)
    P([(-7,-7),(7,-8),(8,-4),(-6,-3)],(53,57,68));P([(-1,-7),(6,-7),(7,-4),(-1,-4)],(183,192,202));L((0,-5),(5,-6),1,(67,73,80));L((1,-4.5),(6,-4.5),.8,(90,94,97))
    # one exposed blue eye and a subtle grin
    L((1,-1.7),(7,-1),1.2,(75,56,39));P([(2,0),(7,-.2),(6,2),(3,2)],(249,249,244));L((5,0),(5,1.4),1.3,(54,111,165));L((4,5),(7,4.5),.9,(126,77,63))
    # signature diagonal bang over the far eye; leave the visible eye clear.
    P([(-4,-13),(0,-15),(4,-12),(2,-7),(0,-2),(-2,5),(-6,10),(-4,1),(-6,5),(-6,-4)],GOLD)
    P([(-3,-12),(-.5,-12),(-2,-4),(-5,3),(-3,-5)],LIT,False)

def poly(s,c,pts):pygame.draw.polygon(s,c,[(round(x),round(y)) for x,y in pts])
def line(s,c,pts,w=1):pygame.draw.lines(s,c,False,[(round(x),round(y)) for x,y in pts],max(1,round(w)))
def ell(s,c,x,y,rx,ry,w=0):pygame.draw.ellipse(s,c,(round(x-rx),round(y-ry),max(1,round(rx*2)),max(1,round(ry*2))),w)
def creature(s,x,y,scale,d,t,kind='bird'):
    def P(pts,c,edge=True):
        pts=[(x+d*xx*scale,y+yy*scale) for xx,yy in pts];poly(s,c,pts)
        if edge:pygame.draw.lines(s,OUT,True,[(round(a),round(b)) for a,b in pts],max(1,round(scale)))
    def L(pts,c,w=1):line(s,c,[(x+d*xx*scale,y+yy*scale) for xx,yy in pts],max(1,w*scale))
    def E(px,py,rx,ry,c):ell(s,c,x+d*px*scale,y+py*scale,rx*scale,ry*scale)
    white=(237,238,228);shadow=(155,166,163);mid=(202,211,203);dark=(52,62,63)
    if kind=='spider':
        for k in range(4):
            v=(k-1.5)*4;wig=math.sin(t*.6+k)*2
            L([(v,1),(v-5,-6+wig),(v-10,4)],dark,2);L([(v,1),(v+5,7-wig),(v+10,4)],mid,2)
        E(-3,0,7,5,white);E(4,0,4,4,mid);E(5,-1,1,1,dark);return
    if kind=='statue':
        P([(-19,20),(-17,-8),(-25,-22),(-11,-20),(-9,-36),(8,-36),(13,-20),(25,-22),(17,-6),(19,20)],white)
        P([(-16,-8),(0,-7),(3,21),(-19,20)],shadow,False);E(0,-22,9,8,mid);E(4,-23,2,2,dark)
        for j in range(4):L([(-12,-2+j*5),(13,-2+j*5)],shadow)
        return
    wing=math.sin(t*.32)*10
    if kind=='dragon':
        P([(-28,3),(-53,-2),(-70,-15),(-62,-21),(-43,-6),(-20,-8),(-9,-14),(13,-10),(23,8),(8,18),(-13,14)],shadow)
        P([(-16,-4),(-34,-35-wing),(-7,-28-wing),(12,-12),(1,5)],mid)
        P([(-14,-5),(-26,-29-wing),(-5,-18-wing),(5,-7)],white,False)
        P([(3,-10),(10,-27),(20,-38),(34,-34),(47,-24),(47,-10),(34,-6),(24,-12),(17,7)],white)
        P([(17,-33),(10,-49),(27,-39),(32,-47),(36,-32)],mid);P([(25,-21),(33,-24),(39,-20),(34,-16)],shadow,False);E(35,-24,2.6,2.6,dark);E(44,-13,1.6,1.6,dark);L([(29,-12),(36,-10),(44,-11)],dark)
        for j in range(4):L([(-19+j*8,1),(-17+j*8,9)],mid,1)
        P([(-18,8),(-24,23),(-12,25),(-7,12)],mid);P([(7,9),(2,24),(15,25),(18,13)],white);return
    # Owl-like white clay bird, feather shapes flap and fold.
    P([(-13,0),(-31,-12-wing),(-35,-7-wing),(-27,2-wing*.4),(-20,10),(-7,12)],shadow)
    P([(-8,2),(-15,-12),(-22,-25-wing),(-15,-24-wing),(-8,-19-wing),(0,-13-wing),(7,-6),(4,5)],mid)
    for j in range(4):L([(-17+j*5,-20-wing+j*3),(-11+j*3,0)],shadow)
    P([(-17,0),(-9,-9),(7,-10),(15,-1),(10,10),(-5,13)],white)
    P([(-16,2),(-6,6),(10,3),(8,10),(-5,13)],mid,False)
    P([(4,-6),(6,-14),(14,-16),(21,-10),(22,-2),(15,4),(8,3)],white);P([(20,-7),(27,-4),(20,0)],shadow);E(16,-9,2.7,3,dark);E(17,-10,1,1,(255,255,255));L([(0,12),(-4,18),(2,17)],dark);L([(8,10),(6,17),(12,16)],dark)

def blast(s,x,y,r,age,seed=0):
    rng=random.Random(seed);r=max(3,r);phase=(age%13)/13
    # Paint all outer lobes first, then hot inner lobes. They merge into
    # one irregular cloud with a bright center instead of stacked rings.
    lobes=[]
    for j in range(14):
        a=j*math.tau/14+rng.random()*.3;rr=r*(.40+rng.random()*.24);px=x+math.cos(a)*r*.41;py=y+math.sin(a)*r*.38
        lobes.append((px,py,rr,j))
    for f,col in [(1.22,(153,40,23,160)),(1,(236,64,20,240)),(.82,(255,142,24,255)),(.58,(255,222,75,255)),(.31,(255,255,220,255))]:
        for px,py,rr,j in lobes:
            pts=[]
            for k in range(15):
                angle=k*math.tau/15;rad=rr*f*(.74+.26*math.sin(k*3+age*.6+j)**2)
                pts.append((px+math.cos(angle)*rad,py+math.sin(angle)*rad))
            poly(s,col,pts)
    ell(s,(255,249,203,255),x,y,r*.32,r*.28)
    # Pressure arc opens and disappears between bursts.
    ell(s,(255,211,112,round(125*(1-phase))),x,y,r*(.85+.45*phase),r*(.65+.40*phase),1)
    for j in range(15):
        a=rng.random()*math.tau;dist=r*(.6+phase*.6);xx=x+math.cos(a)*dist;yy=y+math.sin(a)*dist
        line(s,(255,190,71,220),[(xx,yy),(xx+math.cos(a)*r*.2,yy+math.sin(a)*r*.2)],2)
    for j in range(5):
        a=rng.random()*math.tau;dist=r*(.95+phase*.35);ell(s,(75,72,64,100),x+math.cos(a)*dist,y+math.sin(a)*dist,4+r*.08,3+r*.06)

def projectile(s,p,cam,t):
    if not p.data.name.startswith('deidara:'):return False
    kind=p.data.name.split(':')[1];x=p.x-cam;y=p.y;d=p.facing;a=p.age;w,h=p.data.size;l=pygame.Surface(s.get_size(),pygame.SRCALPHA);rng=random.Random(a//4+87)
    hit=getattr(p,'last_hit_age',-999)>=0
    if kind=='bird':
        if not hit:creature(l,x,y,1.05,d,a)
        else:blast(l,x,y,27,a,7)
    elif kind=='spiders':
        for j in range(5):
            xx=x+d*(j-2)*15;yy=y+18+math.sin(j*2)*6
            if (a+j*3)%20<11:creature(l,xx,yy, .65,d,a+j,'spider')
            else:blast(l,xx,yy-4,16,a+j*3,j)
    elif kind=='bigbird':
        if a<13:creature(l,x-d*16,y-24,2.2,d,a)
        else:blast(l,x,y,43,a,8)
    elif kind=='dragon':
        creature(l,x-d*40,y-38,2.0,d,a,'dragon')
        for j in range(3):
            if a>4:blast(l,x+d*(j-1)*28,y+12+math.sin(j)*13,28,a+j*4,12+j)
    elif kind=='statue':
        if a<19:creature(l,x,y-15,1.65,d,a,'statue')
        else:blast(l,x,y, min(100,43+a*.7),a,14)
    elif kind in ('rain','swarm','finale'):
        for j in range(7 if kind!='finale' else 10):
            xx=x+(j/9-.5)*w if kind=='finale' else x+rng.uniform(-w*.38,w*.38)
            yy=y+((a*3+j*17)%int(h)-h*.5) if kind!='finale' else y+math.sin(j*2.4+a*.15)*h*.20
            if kind=='rain' and (a+j*3)%22<12:creature(l,xx,yy-18,.43,d,a+j)
            elif kind=='swarm' and (a+j*4)%24<9:creature(l,xx,yy,.5,d,a+j,'spider')
            else:blast(l,xx,yy,17 if kind!='finale' else 36,a+j*3,j+31)
    else:blast(l,x,y,30,a,22)
    s.blit(l,(0,0));return True

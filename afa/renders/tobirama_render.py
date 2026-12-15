"""Tobirama: shared rig, original water and flash effects."""
import math, pygame
from characters.tobirama import style
from stand_motion import smooth
from renders.sakura_render import line, circle, ellipse, poly

OUT=(24,28,37)
def _head_tools(s,h,T,S):
    def p(x,y):return tuple(round(v) for v in T((h[0]+x,h[1]+y)))
    def sh(points,c,edge=True):
        pts=[p(*q) for q in points];pygame.draw.polygon(s,c,pts)
        if edge:pygame.draw.lines(s,OUT,True,pts,max(1,round(S)))
    def ln(a,b,c,w=1):pygame.draw.line(s,c,p(*a),p(*b),max(1,round(S*w)))
    return sh,ln

def draw_hair(s,pose,S,T,h,front=False):
    sh,ln=_head_tools(s,h,T,S)
    if not front:
        sh([(-8,7),(-13,3),(-11,-2),(-18,-5),(-12,-8),(-17,-13),(-10,-12),(-12,-18),(-5,-15),(-3,-22),(1,-17),(6,-22),(7,-16),(14,-18),(10,-11),(15,-10),(10,-4),(9,2),(3,5),(-3,4),(-7,11)],(185,192,203))
        sh([(-15,-5),(-8,-9),(-10,-15),(-4,-11),(-2,-18),(1,-12),(6,-18),(6,-11),(11,-14),(7,-5),(-4,0),(-9,4)],(230,234,239),False)
    else:
        # The front locks sit slightly higher to leave the metal plate visible.
        sh0,ln0=sh,ln
        def sh(pts,c,edge=True):return sh0([(x,y-2) for x,y in pts],c,edge)
        def ln(a,b,c,w=1):return ln0((a[0],a[1]-2),(b[0],b[1]-2),c,w)
        sh([(-11,-3),(-14,-8),(-10,-9),(-14,-15),(-6,-12),(-8,-20),(-1,-15),(1,-23),(5,-16),(11,-21),(9,-13),(16,-14),(12,-8),(14,-5),(7,-7),(4,-5),(1,-8),(-2,-5),(-4,-8),(-7,-3)],(221,226,233))
        sh([(-10,-12),(-6,-10),(-3,-16),(-1,-12),(2,-19),(3,-12),(8,-17),(6,-10),(12,-11),(7,-8),(0,-10),(-4,-6)],(249,250,251),False)
        ln((-9,-7),(-5,-12),(151,162,177));ln((1,-11),(3,-16),(151,162,177));ln((7,-10),(10,-13),(151,162,177))

def draw_head(s,h,T,S,rig):
    sh,ln=_head_tools(s,h,T,S)
    sh([(-7,-7),(3,-9),(8,-5),(8,0),(10,2),(8,3),(7,6),(3,9),(-3,8),(-7,4),(-8,-1)],rig['skin'])
    sh([(-7,-4),(-3,-3),(-3,4),(1,8),(-3,8),(-7,4)],(186,145,116),False)
    # silver forehead protector with ear guard; single readable lateral eye.
    sh([(-9,-8),(6,-9),(9,-6),(7,-3),(-2,-3),(-3,4),(-2,8),(-7,8),(-10,3)],(145,159,176))
    sh([(-7,-7),(5,-8),(8,-6),(6,-4),(-6,-4)],(218,225,232),False)
    ln((-6,-7),(4,-7),(251,252,254));ln((-7,-2),(-7,5),(99,113,135))
    ln((0,-6),(3,-6),(52,61,74));ln((3,-6),(2,-5),(52,61,74));ln((2,-5),(0,-5),(52,61,74));ln((0,-5),(1,-6),(52,61,74))
    sh([(1,-1),(7,-2),(6,0),(2,1)],(247,237,219),False)
    ln((1,-2),(7,-2),OUT,1.3);ln((4,-1),(6,-1),(174,34,41),1.2);ln((6,-1),(6,0),OUT,1)
    ln((1,2),(3,4),(167,46,47),1.3);ln((4,6),(7,5.8),(113,72,61))

def draw_collar(s,J,T,S):
    sh,ln=_head_tools(s,J['chest'],T,S)
    # Tufts on each shoulder, leave central throat and face unobstructed.
    for sign in (-1,1):
        def mirror(pts):return [(sign*x,y) for x,y in pts]
        sh(mirror([(3,-6),(4,-12),(7,-15),(8,-12),(12,-15),(11,-11),(16,-13),(14,-8),(18,-9),(15,-5),(17,-3),(12,-2),(11,2),(8,0),(6,3)]),(230,233,237))
        sh(mirror([(4,-8),(8,-13),(9,-9),(13,-11),(11,-7),(15,-7),(11,-4),(10,0),(7,-3)]),(253,253,251),False)
        for a,b in [((6,-6),(9,-3)),((10,-8),(13,-5)),((7,-2),(9,0))]:ln((sign*a[0],a[1]),(sign*b[0],b[1]),(157,169,185))

BLUE=(42,124,229,220);CYAN=(95,211,255,230);WHITE=(249,254,255,245)
def burst(s,x,y,r,t):
    for i in range(15):
        a=i*math.tau/15+t*.13;dx=math.cos(a);dy=math.sin(a);L=r*(.65+.5*(i%3==0))
        poly(s,BLUE,[(x-dy*r*.16,y+dx*r*.16),(x+dx*L,y+dy*L),(x+dy*r*.16,y-dx*r*.16)])
        line(s,WHITE,(x,y),(x+dx*L*.85,y+dy*L*.85),2)
    circle(s,WHITE,x,y,r*.23)

def water(s,k,x,y,w,h,a,face=1):
    # layered flowing blue ribbons, foam crests, travelling droplets and white impact rings.
    grow=smooth(min(1,(a+2)/9));w*=grow;h*=grow
    if k in ('flash','cinema'):
        for j in range(5):
            ang=a*.22+j*2.4;rr=(w*.28)*(0.3+.7*abs(math.sin(a*.05+j)))
            px=x+math.cos(ang)*rr;py=y+math.sin(ang)*h*.3
            burst(s,px,py,17+17*abs(math.sin(a*.4+j)),a+j)
            ellipse(s,(230,250,255,190),px,py,24,19,2)
        if k=='flash':return
    if k=='jet':
        for j,col in enumerate(((18,72,167,155),BLUE,CYAN,WHITE)):
            kf=1-j*.22;pts=[]
            for i in range(24):
                q=i/23;xx=x+face*(q-.5)*w;yy=y+math.sin(q*12-a*.35)*h*.1
                pts.append((xx,yy))
            pygame.draw.lines(s,col,False,[(round(u),round(v)) for u,v in pts],max(1,round(h*.52*kf)))
    elif k in ('pillar','cinema'):
        for j in range(7):
            px=x+(j-3)*w/8;ht=h*(.52+.45*abs(math.sin(j*1.4+a*.12)));base=y+h*.32
            pts=[(px-12,base),(px-10,base-ht*.6),(px+math.sin(a*.2+j)*9,base-ht),(px+13,base-ht*.55),(px+16,base)]
            poly(s,BLUE,pts);line(s,CYAN,pts[0],pts[2],5);line(s,WHITE,pts[2],pts[-1],2)
    else:
        # arc wave / dragon-like crest, with layered curved stream lines.
        for j,col in enumerate(((24,72,150,180),BLUE,CYAN,WHITE)):
            pts=[]
            for i in range(36):
                q=i/35;ang=math.pi+q*(math.pi*1.35 if k=='vortex' else math.pi*.87);r=(.48-.085*j)
                xx=x+face*(math.cos(ang)*w*r+q*w*.20);yy=y+math.sin(ang)*h*r+math.sin(q*15-a*.3+j)*3
                pts.append((round(xx),round(yy)))
            pygame.draw.lines(s,col,False,pts,max(1,round(h*(.18-.04*j))))
        if k=='dragon':
            hx=x+face*w*.38;hy=y-h*.24
            poly(s,BLUE,[(hx-face*25,hy+6),(hx-face*10,hy-18),(hx+face*16,hy-10),(hx+face*29,hy+1),(hx+face*8,hy+4),(hx+face*19,hy+12),(hx-face*12,hy+14)])
            line(s,WHITE,(hx-face*9,hy-7),(hx+face*10,hy-3),3)
    for j in range(28):
        q=(a*.055+j*.137)%1;px=x+math.sin(j*2.4)*w*.48*q;py=y+h*.25-q*h*.65
        line(s,(130,222,255,round(210*(1-q))),(px,py),(px+face*(3+j%4),py-5-j%4),2)
    for j in range(3):ellipse(s,(191,241,255,120),x,y+h*.3,w*(.28+j*.09),5+j*3,1)

def projectile(s,p,cam,t):
    if not p.data.name.startswith('tobirama:'):return False
    k=p.data.name.split(':')[1];q=pygame.Surface(s.get_size(),pygame.SRCALPHA);w,h=p.data.size
    water(q,k,p.x-cam,p.y,w,h,p.age,p.facing)
    if getattr(p,'tobirama_hits',0)>0 and p.age%max(1,p.data.rehit)<2:burst(q,p.x-cam,p.y,23,p.age)
    if p.life<6:q.set_alpha(max(0,round(255*p.life/6)))
    s.blit(q,(0,0));return True

def background(s,fighters,projectiles,cam):
    if not any(p.data.name.startswith(('tobirama:flash:','tobirama:cinema:')) for p in projectiles):return
    w,h=s.get_size();q=pygame.Surface((w,h),pygame.SRCALPHA);q.fill((2,5,17,225))
    if any(p.data.name.startswith('tobirama:cinema:') for p in projectiles):
        for j in range(6):
            y=(j+.5)*h/6;line(q,(15,75,205,160),(0,y),(w,y),8);line(q,(125,218,255,195),(0,y),(w,y),2)
    s.blit(q,(0,0))

def frame(data,slot,u):
    import sprites
    m=data.moves[slot];k=style(slot);keys=data.poses.get(slot) or data.poses['idle'];u=max(0,min(1,u))
    if k!='melee':
        if u<1/3:p=sprites.lerp_pose(sprites.full(keys[0]),sprites.full(keys[2]),smooth(u*3))
        elif u<.85:p=sprites.full(keys[3])
        else:p=sprites.lerp_pose(sprites.full(keys[3]),sprites.full(keys[-1]),smooth((u-.85)/.15))
    else:
        if 1/3<=u<2/3 and len(keys)>3:
            p=sprites.sample(keys[1:-1],u*3-1)
        else:p=sprites.sample(keys,u)
    cw=sprites.clip_canvas_width(data.rig);C=cw//2;G=sprites.GY;H=sprites.CH
    out=sprites.render_pose(data.rig,p,canvas=(cw,H),anchor=(C,G));j=sprites.skeleton(p);b=data.rig.get('scale',1.0);dy=G-sprites._extent(j)*b if p['ground'] else G-36
    x=C+j['hf'][0]*b;y=dy+j['hf'][1]*b
    q=pygame.Surface(out.get_size(),pygame.SRCALPHA)
    if k!='melee' and .08<u<.38:
        r=9*smooth(min(1,u*5));circle(q,(43,146,255,100),x,y,r*1.8);circle(q,CYAN,x,y,r);circle(q,WHITE,x,y,r*.45)
        for i in range(7):
            a=u*40+i*math.tau/7;line(q,CYAN,(x+math.cos(a)*r,y+math.sin(a)*r),(x+math.cos(a+.4)*r*1.8,y+math.sin(a+.4)*r*1.8),1)
    elif k=='melee' and 1/3<=u<2/3:
        burst(q,x+5,y,10+4*abs(math.sin(u*m.active)),u*20)
        if slot.startswith('f_'):
            for i in range(5):line(q,(195,234,255,150),(C-38-i*4,y+i*5),(C-4,y+i*5),1)
    out.blit(q,(0,0));return out

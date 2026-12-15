"""Procedural Sakura effects: blue chakra, white impacts, pink cinematic rush."""
import math,random,pygame
from stand_motion import smooth
from characters.sakura import style,pose_at

def line(s,c,a,b,w=1):pygame.draw.line(s,c,tuple(round(v) for v in a),tuple(round(v) for v in b),max(1,round(w)))
def poly(s,c,pts):pygame.draw.polygon(s,c,[(round(x),round(y)) for x,y in pts])
def circle(s,c,x,y,r,w=0):pygame.draw.circle(s,c,(round(x),round(y)),max(1,round(r)),max(0,round(w)))
def ellipse(s,c,x,y,rx,ry,w=0):pygame.draw.ellipse(s,c,(round(x-rx),round(y-ry),max(1,round(rx*2)),max(1,round(ry*2))),max(0,round(w)))
def energy(s,x,y,r,t,pink=False):
    if r<1:return
    colors=((255,25,144,60),(250,64,173,150),(255,166,223,220),(255,249,255,255)) if pink else ((0,110,255,65),(35,169,255,150),(111,231,255,220),(239,255,255,255))
    for rr,c in zip((1.55,1.13,.79,.44),colors):circle(s,c,x,y,r*rr)
    for i in range(11):
        a=i*math.tau/11+t*.16; v=.5+.5*math.sin(t*.32+i*3)
        poly(s,colors[1],[ (x+math.cos(a-.22)*r*.55,y+math.sin(a-.22)*r*.55),(x+math.cos(a)*r*(1.25+v*.65),y+math.sin(a)*r*(1.25+v*.65)),(x+math.cos(a+.28)*r*.65,y+math.sin(a+.28)*r*.65)])
    for i in range(8):
        a=i*math.tau/8-t*.2;circle(s,colors[2],x+math.cos(a)*r*1.7,y+math.sin(a)*r*1.35,1.2)

def shock(s,x,y,r,t,pink=False):
    col=(255,65,162,175) if pink else (255,154,62,180)
    for i in range(12):
        a=i*math.tau/12+.17*math.sin(t+i); d=(math.cos(a),math.sin(a)); l=r*(1.4 if i%2==0 else .75)
        poly(s,col,[(x-d[1]*r*.15,y+d[0]*r*.15),(x+d[0]*l,y+d[1]*l),(x+d[1]*r*.15,y-d[0]*r*.15)])
        line(s,(255,248,245,240),(x,y),(x+d[0]*l*.78,y+d[1]*l*.78),2)
    circle(s,(255,255,255,245),x,y,r*.25)
def dust(s,x,y,r,t):
    for i in range(12):
        a=i*math.tau/12; dx=math.cos(a)*r;dy=abs(math.sin(a))*r*.18
        poly(s,(235,232,224,135),[(x+dx-7,y-dy),(x+dx-2,y-dy-5-i%3*2),(x+dx+5,y-dy-3),(x+dx+9,y-dy+2)])
    for i in range(7):
        a=i*math.tau/7; dx=math.cos(a)*r*.8;dy=-abs(math.sin(a))*r*.45
        poly(s,(112,96,87,220),[(x+dx-2,y+dy),(x+dx,y+dy-5),(x+dx+5,y+dy-2),(x+dx+3,y+dy+2)])
def streak(s,x,y,t,pink=False,power=1):
    for i in range(15):
        yy=y+(i-7)*3; length=(22+(i*19+t*7)%56)*power
        line(s,(255,28,140,150) if pink else (65,176,255,140),(x-length,yy),(x+7,yy),3)
        line(s,(255,248,255,230),(x-length*.75,yy),(x,yy),1)

def frame(data,slot,u,scale=1,running=None):
    import sprites
    m=data.moves[slot]; k=style(slot);p=pose_at(slot,u,m)
    cw=sprites.clip_canvas_width(data.rig); C=cw//2; G=sprites.GY; H=sprites.CH
    out=sprites.render_pose(data.rig,p,canvas=(cw,H),anchor=(C,G)); j=sprites.skeleton(p); b=data.rig['scale'];dy=G-sprites._extent(j)*b if p['ground'] else G-36
    def T(pt):return C+pt[0]*b,dy+pt[1]*b
    x,y=T(j['hf']); xb,yb=T(j['hb']); cx,cy=T(j['chest']); active=1/3<=u<2/3; power=smooth(max(0,min(1,u*5,(1-u)*4)));t=u*m.total
    back=pygame.Surface(out.get_size(),pygame.SRCALPHA); front=pygame.Surface(out.get_size(),pygame.SRCALPHA)
    if k in ('chakra','rush','dash','cinema','burst','ground','rise') and power>.02:
        energy(front,x,y,8*power,t,k=='cinema');energy(front,xb,yb,5*power,t+7)
    if k in ('dash','cinema','rush') and .15<u<.69:
        streak(back,cx,cy,t,k=='cinema',power); dust(back,C,G-3,25*power,t)
    if active:
        q=u*3-1; pulse=.45+.55*abs(math.sin(q*m.active/max(1,m.rehit or 6)*math.pi))
        if k=='ground':
            for i in range(3):ellipse(back,(255,217,186,170-i*40),C+24,G-3,(30+i*14)*pulse,5+i*3,2)
            dust(front,C+28,G-5,65*pulse,t);shock(front,C+28,G-10,35*pulse,t)
        elif k=='burst':
            energy(front,x+24,y,42*pulse,t,True);shock(front,x+25,y,48*pulse,t,True)
        elif k=='cinema':
            streak(front,x+20,y,t,True,1.3);ellipse(front,(255,80,187,175),x+20,y,48*pulse,8,3);ellipse(front,(255,250,255,230),x+20,y,40*pulse,4,2)
        elif k=='rise':
            ellipse(front,(73,183,255,180),x,y-15,16,30,3);ellipse(front,(246,253,255,230),x,y-15,12,25,1)
        else:shock(front,x+8,y,13*pulse,t)
    back.blit(out,(0,0));back.blit(front,(0,0));return back if scale==1 else pygame.transform.scale(back,(round(cw*scale),round(H*scale)))

def impact(s,x,y,age,life,heavy,direction,k,final=False):
    q=min(1,age/max(.001,life)); l=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=(32 if heavy or final else 19)*(1-q*.55)
    shock(l,x,y,r,age*50,k in ('cinema','burst'))
    if k=='ground':dust(l,x,y+10,r*1.4,age*50)
    l.set_alpha(round(255*(1-q)));s.blit(l,(0,0))

def backdrop_frame(s,u,t):
    w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA);f=smooth(min(1,u*10,(1-u)*8));l.fill((4,1,7,round(240*f)))
    for yy in (h*.12,h*.88):
        for width,col in ((10,(150,12,71)),(4,(255,49,136)),(1,(255,198,226))):line(l,(*col,round(225*f)),(0,yy),(w,yy),width)
    s.blit(l,(0,0))
def backdrop(s,fighters,cam):
    from player import phase_u
    for f in fighters:
        if f.data.id=='sakura' and f.state=='attack' and f.move and style(f.move.slot)=='cinema':backdrop_frame(s,phase_u(f.move,f.move_f),f.move_f);break

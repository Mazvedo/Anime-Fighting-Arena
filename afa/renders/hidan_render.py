"""Original Hidan game renderer. Stylized fantasy effects, no injury imagery."""
import math,pygame
from characters.hidan import pose_at,style
from renders.sakura_render import line,poly,circle,ellipse,dust

INK=(20,21,28); RED=(188,30,54); HI=(255,94,111); WHITE=(249,244,240)
def head(s,c,T,S,rig,pose):
    def at(v):return tuple(round(k) for k in T((c[0]+v[0],c[1]+v[1])))
    def shape(pts,col,edge=False):
        p=[at(v) for v in pts];pygame.draw.polygon(s,col,p)
        if edge:pygame.draw.lines(s,INK,True,p,max(1,round(S)))
    def stroke(pts,col,w=1):pygame.draw.lines(s,col,False,[at(v) for v in pts],max(1,round(w*S)))
    form=pose.get('hidan_form',False);skin=(39,39,45) if form else rig['skin'];shadow=(25,25,32) if form else (186,130,112)
    shape([(-8,4),(-10,-6),(-9,-11),(-5,-14),(2,-15),(7,-13),(10,-9),(9,-4),(7,3),(1,8),(-6,8)],(180,183,191),True)
    shape([(-7,-8),(4,-9),(8,-5),(8,-1),(9,2),(7,4),(6,7),(2,10),(-3,8),(-7,4)],skin,True)
    shape([(-6,-3),(-3,-1),(-2,6),(1,9),(-3,8),(-7,4)],shadow)
    # swept-back silver hair, with a clean exposed forehead.
    shape([(-9,3),(-10,-5),(-9,-10),(-5,-14),(2,-15),(7,-13),(9,-10),(6,-7),(3,-8),(1,-6),(-1,-9),(-4,-6),(-5,-3),(-6,1)],(191,194,203),True)
    shape([(-9,-5),(-7,-10),(-3,-13),(2,-14),(-1,-10),(-5,-8),(-6,-3)],(226,227,231))
    for pts in ([(-8,-3),(-6,-9),(-3,-13)], [(-4,-5),(-1,-10),(1,-14)],[(1,-7),(4,-10),(5,-13)],[(5,-7),(8,-10)]):stroke(pts,(110,114,128),.75)
    if form:
        shape([(-2,-5),(4,-6),(7,-3),(6,0),(4,2),(7,5),(4,8),(0,8),(-3,5),(-2,1)],(228,228,225))
        shape([(0,1),(2,0),(3,2),(1,3)],INK)
        shape([(1,5),(5,4),(5,6),(1,7)],INK)
    # Small lateral dark eye, like the Hashirama roster style.
    shape([(0,-2),(6,-3),(7,-1),(5,.8),(1,.4)],INK)
    shape([(2,-1),(6,-2),(5,-.1),(2,.2)],(234,228,220))
    stroke([(4.7,-1.6),(4.7,.2)],(59,36,65),.9)
    stroke([(0,-3.5),(6,-4)],(67,60,66),.9)
    if not form:stroke([(2,6),(5,5.5),(6,4.7)],(119,69,70),.8)

def scythe(s,J,T,S,pose):
    # Purely stylized anime prop, anchored to the animated front hand.
    x,y=J['hf'];a=math.radians(pose.get('scythe_angle',-67));dx,dy=math.cos(a),math.sin(a);nx,ny=-dy,dx
    def at(t,w=0):return tuple(round(v) for v in T((x+dx*t+nx*w,y+dy*t+ny*w)))
    def shape(pts,col,edge=False):
        p=[at(t,w) for t,w in pts];pygame.draw.polygon(s,col,p)
        if edge:pygame.draw.lines(s,INK,True,p,max(1,round(S)))
    def st(a,b,c,w):pygame.draw.line(s,c,at(*a),at(*b),max(1,round(w*S)))
    st((-28,0),(55,0),INK,4.2);st((-28,0),(55,0),(175,32,42),2.8);st((3,-.7),(55,-.7),(239,91,87),.8)
    st((-25,0),(-5,0),(224,220,204),3.1)
    for i in range(6):st((-24+i*3.3,-1.8),(-22+i*3.3,1.8),(104,101,96),.7)
    for i,(t,l) in enumerate(((52,34),(40,29),(28,24))):
        pts=[(t-3,-2),(t+2,-2),(t+5,l*.23),(t+3,l*.56),(t-4,l*.82),(t-14,l),(t-7,l*.68),(t-6,l*.35)]
        shape(pts,(175,29,43),True)
        shape([(t+2,-2),(t+5,l*.23),(t+3,l*.56),(t-4,l*.82),(t-14,l),(t-1,l*.72),(t+1,l*.45),(t,-1)],(183,190,205),False)
        st((t-3,0),(t+3,0),(216,222,230),3)
    # rope curve; a small decorative loop follows the shaft.
    pts=[at(-28-i*1.1,math.sin(i*math.pi/8)*6) for i in range(17)];pygame.draw.lines(s,(107,100,90),False,pts,max(1,round(S)))
    # hand is drawn over shaft to avoid floating grip
    px,py=at(0);pygame.draw.circle(s,INK,(px,py),max(2,round(S*3.6)));pygame.draw.circle(s,(235,187,156) if not pose.get('hidan_form') else (227,226,222),(px,py),max(1,round(S*2.7)))

def arc(s,x,y,r,t,d=1,red=True):
    a=t*.15; span=2.5
    for j in range(3):
        rr=r*(1-j*.12);pts=[(x+d*math.cos(a+span*i/28)*rr,y+math.sin(a+span*i/28)*rr*.72) for i in range(29)]
        pygame.draw.lines(s,(200,27,53,180) if red else (214,218,230,200),False,[(round(xx),round(yy)) for xx,yy in pts],max(1,round(7-j*2)))
        pygame.draw.lines(s,WHITE,False,[(round(xx),round(yy)) for xx,yy in pts],max(1,2-j//2))

def effect(s,k,x,y,w,h,t,d=1):
    r=min(w,h)*.46
    if k=='seal':
        ellipse(s,(175,25,51,100),x,y+h*.27,w*.46,h*.13);ellipse(s,(255,71,95,235),x,y+h*.27,w*.43,h*.12,2)
        # abstract triangular chakra seal in the arena, not a depiction of injury.
        pts=[(x+math.cos(i*math.tau/3-math.pi/2)*r*.8,y+h*.27+math.sin(i*math.tau/3-math.pi/2)*h*.11) for i in range(3)]
        pygame.draw.lines(s,HI,True,[(round(a),round(b)) for a,b in pts],2)
        for i in range(13):
            p=(t*.035+i*.081)%1;xx=x+math.sin(i*4+t*.06)*w*.38;yy=y+h*.3-p*h
            circle(s,(245,35,80,round(150*(1-p))),xx,yy,3+4*(1-p));line(s,(255,94,110,180),(xx,yy),(xx+math.sin(i)*5,yy-12),1)
        circle(s,(255,243,246,230),x,y,4+3*abs(math.sin(t*.4)))
    else:
        arc(s,x,y,r,t,d,k!='arc' or int(t/5)%2==0)
        if k in ('storm','return'):arc(s,x,y,r*.82,-t-9,d,True)
        for i in range(10):
            a=i*math.tau/10+t*.05;rr=r*(.45+.55*abs(math.sin(t*.25+i)));line(s,(255,225,226,220),(x,y),(x+math.cos(a)*rr,y+math.sin(a)*rr*.72),1)
        circle(s,(255,245,245,240),x,y,max(2,r*.09))

def projectile(s,p,cam,t):
    if not p.data.name.startswith('hidan:'):return False
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(layer,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(layer,(0,0));return True

def frame(data,slot,u):
    import sprites
    m=data.moves[slot];p=pose_at(slot,u,m);cw=sprites.clip_canvas_width(data.rig);g=sprites.GY
    out=sprites.render_pose(data.rig,p,canvas=(cw,sprites.CH),anchor=(cw//2,g));layer=pygame.Surface(out.get_size(),pygame.SRCALPHA);k=style(slot)
    if .29<u<.74 and k in ('spin','rush','slash','rise','drop','arc','return','storm'):
        arc(layer,cw//2+24,g-45,38,u*m.total,1,k!='slash')
    if p.get('hidan_form'):effect(layer,'seal',cw//2,g-46,92,90,u*m.total)
    layer.blit(out,(0,0));return layer

def backdrop(s,fighters,cam):
    for f in fighters:
        if f.data.id!='hidan' or f.state!='attack' or not f.move or style(f.move.slot)!='seal':continue
        if f.move_f<5:continue
        l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((22,4,18,110));s.blit(l,(0,0));break

"""Original procedural puppet art and iron-sand VFX; no external images."""
import math,random,pygame
from characters.sasori import pose_at,style
from renders.sakura_render import line,poly,circle,ellipse,energy
INK=(23,22,30); RED=(189,62,76); BLUE=(91,192,255); IRON=(35,37,48); STEEL=(101,110,130); WHITE=(230,246,255)
def head(s,c,T,S,rig,pose):
    def at(p):return T((c[0]+p[0],c[1]+p[1]))
    def shape(pts,col,edge=False):
        q=[at(p) for p in pts];poly(s,col,q)
        if edge:pygame.draw.lines(s,INK,True,[(round(x),round(y)) for x,y in q],max(1,round(S)))
    def stroke(a,b,col,w=1):line(s,col,at(a),at(b),w*S)
    shape([(-10,6),(-13,1),(-12,-6),(-15,-9),(-10,-11),(-11,-15),(-5,-14),(-4,-18),(0,-15),(6,-18),(6,-14),(12,-14),(10,-10),(14,-7),(10,-5),(10,3),(7,8),(-5,10)],(158,48,63),True)
    shape([(-7,-7),(3,-10),(8,-5),(9,-1),(10,2),(7,3),(6,7),(2,10),(-4,8),(-7,3)],rig['skin'],True)
    shape([(-7,-2),(-4,0),(-2,6),(2,9),(-4,8),(-7,3)],(197,143,120))
    shape([(-12,-6),(-10,-12),(-5,-14),(-4,-18),(0,-15),(6,-18),(6,-14),(12,-14),(10,-10),(14,-7),(9,-7),(10,-1),(5,-5),(3,-1),(0,-6),(-2,-2),(-4,-7),(-7,0),(-8,4),(-10,-2)],RED,True)
    shape([(-10,-9),(-6,-13),(-2,-14),(1,-12),(5,-15),(8,-12),(5,-9),(1,-10),(-3,-8),(-6,-10)],(227,103,112))
    stroke((1,-1),(7,-2),(65,43,45),1.1);stroke((3,0),(6,0),(240,231,215),.9);stroke((5,-.2),(5,1),(104,75,58),1.2);stroke((3,6),(6,5),(118,76,70),.8)
def puppet(s,x,y,z,t=0,red=False,action=0,d=1):
    # y = torso centre; floating jointed silhouette and cloth folds.
    def P(a,b):return(x+a*z*d,y+b*z)
    def sh(pts,col,edge=True):
        q=[P(*v) for v in pts];poly(s,col,q)
        if edge:pygame.draw.lines(s,INK,True,[(round(a),round(b)) for a,b in q],max(1,round(z)))
    def st(a,b,col,w=1):line(s,col,P(*a),P(*b),w*z)
    coat=(116,29,48) if red else (65,60,51);hi=(170,47,65) if red else (103,94,76);dark=(59,20,36) if red else (38,37,34);skin=(173,151,113) if not red else (186,155,132)
    sway=math.sin(t*.13)*3
    sh([(-12,-18),(-21,-7),(-25,11),(-19,30),(-23,38),(-3,35),(7,40),(23,32),(17,12),(18,-7),(9,-18)],coat)
    sh([(-12,-16),(-14,5),(-16,29),(-23,38),(-3,35),(-5,12),(-2,-7)],dark,False)
    sh([(6,-16),(15,-7),(15,10),(22,32),(9,29),(4,6)],hi,False)
    if not red:
        sh([(-22,-9),(-26,-17),(-20,-19),(-25,-26),(-18,-25),(-22,-34),(-13,-30),(-15,-39),(-6,-34),(1,-44),(7,-37),(17,-43),(16,-33),(23,-37),(20,-28),(27,-27),(21,-20),(26,-14),(15,-9)],(99,91,77))
    sh([(-11,-16),(-15,-22),(-12,-29),(-17,-36),(-8,-34),(-10,-42),(-3,-39),(1,-45),(5,-38),(12,-42),(10,-35),(18,-35),(13,-27),(13,-14),(8,-10),(-5,-13)],(79,74,65))
    sh([(-9,-17),(-11,-29),(-8,-37),(-3,-34),(2,-40),(6,-35),(11,-36),(15,-29),(13,-20),(10,-12),(5,-14),(-4,-18)],(38,43,60) if not red else (47,39,47))
    sh([(-5,-28),(5,-30),(10,-24),(10,-18),(5,-14),(-2,-17),(-5,-22)],skin)
    if not red:
        sh([(-8,-32),(-5,-36),(-6,-24),(-3,-14),(-10,-10),(-9,-22)],(43,48,66))
        sh([(8,-32),(13,-29),(13,-18),(10,-12),(9,-23)],(43,48,66))
    st((1,-24),(8,-23),INK,2.3);st((2,-24),(7,-23),(244,202,94),1.2);st((4,-24),(4,-23),INK,.7);st((3,-18),(7,-18),(237,228,210),1)
    for sign in (-1,1):
        a=(sign*13,-11);b=(sign*(21+action*7),-3+sway);h=(sign*(24+action*13),5-sway)
        st(a,b,INK,11);st(a,b,coat,8);st(a,b,hi,3);st(b,h,INK,8);st(b,h,coat,6);circle(s,INK,*P(*h),3.8*z);circle(s,skin,*P(*h),2.8*z)
        for i in range(3):st((h[0]+sign*i,h[1]),(h[0]+sign*(i+1),h[1]+5),skin,.8)
    for i in range(4):st((-9+i*5,17),(-11+i*6,32),dark,.7)
    if red:ellipse(s,(228,156,75),*P(4,-24),3*z,2*z)

def form_data(data):
    from copy import copy
    c=copy(data);c.rig=dict(data.rig,sasori_form=True,itachi_attire=False,torso=(238,195,165),under=(238,195,165),arm_up=(238,195,165),arm_lo=(238,195,165),belt=(222,221,214),leg_up=(65,71,101));return c

def decorate(body,J,T,S,pose,rig):
    t=pose.get('sasori_u',0)*100+pose.get('hip',(0,0))[1]*9
    layer=pygame.Surface(body.get_size(),pygame.SRCALPHA);front=pygame.Surface(body.get_size(),pygame.SRCALPHA)
    hx,hy=T(J['head']);cx,cy=T(J['chest']);px,py=T(J['hip']);k=pose.get('sasori_style','idle');u=pose.get('sasori_u',0)
    if rig.get('sasori_form'):
        # Stylized mechanical joints, rotor petals and circular puppet core.
        for sign in (-1,1):
            x=px+sign*15*S;y=py-9*S
            for i in range(5):
                a=i*math.tau/5+t*.1;v=(math.cos(a),math.sin(a));n=(-v[1],v[0]);r=35*S
                pts=[(x+n[0]*3*S,y+n[1]*3*S),(x+v[0]*r+n[0]*5*S,y+v[1]*r+n[1]*5*S),(x+v[0]*r*1.2,y+v[1]*r*1.2),(x+v[0]*r*.68-n[0]*3*S,y+v[1]*r*.68-n[1]*3*S),(x-n[0]*3*S,y-n[1]*3*S)]
                poly(layer,INK,pts);poly(layer,STEEL,pts[1:]);line(layer,(193,205,220),(x,y),pts[2],S)
            circle(layer,STEEL,x,y,5*S);circle(layer,INK,x,y,2*S)
        pts=[(px,py-4*S),(px-18*S,py+7*S),(px-35*S,py+12*S),(px-47*S,py-3*S),(px-42*S,py-16*S),(px-27*S,py-20*S)]
        pygame.draw.lines(layer,INK,False,[(round(a),round(b)) for a,b in pts],max(1,round(5*S)));pygame.draw.lines(layer,STEEL,False,[(round(a),round(b)) for a,b in pts],max(1,round(2*S)))
        circle(front,INK,cx+4*S,cy,4.8*S);circle(front,(224,220,210),cx+4*S,cy,3.8*S);circle(front,RED,cx+4*S,cy,2.2*S)
        for key in ('ef','eb'):ex,ey=T(J[key]);circle(front,(156,116,95),ex,ey,3*S,1)
    else:
        # Puppet follows the character, lunges for basic puppet-assisted moves;
        # dedicated attack projectile supplies the distant version.
        active=.25<u<.73;move=k in ('palm','cross','rise','drop'); travel=math.sin(math.pi*max(0,min(1,(u-.18)/.65))) if move else 0
        x=hx+(-39+78*travel)*S;y=hy+(-8+3*math.sin(t*.1))*S
        if k=='puppet' and 1/3<=u<.94:
            layer.blit(body,(0,0));return layer
        puppet(layer,x,y,1.03*S,t,action=travel)
        for key,side in (('hf',1),('hb',-1)):
            a=T(J[key]);b=(x+side*24*S,y+5*S)
            for i in range(3):line(layer,(106,196,255,180),(a[0]+i*S,a[1]),(b[0]+i*2*S,b[1]+i*S),max(1,S*.55))
    layer.blit(body,(0,0));layer.blit(front,(0,0));return layer

def iron_shape(s,x,y,r,pyramid=False):
    if pyramid:
        pts=[(x,y-r),(x+r*.85,y+r*.52),(x-r*.85,y+r*.52)];poly(s,INK,pts);poly(s,(84,87,103),[pts[0],(x,y+r*.27),pts[2]]);poly(s,(46,48,62),[pts[0],pts[1],(x,y+r*.27)])
    else:
        pts=[(x-r,y-r*.55),(x,y-r),(x+r,y-r*.55),(x+r,y+r*.55),(x,y+r),(x-r,y+r*.55)];poly(s,INK,pts);poly(s,(94,98,111),pts[:3]+[(x,y-r*.08)]);poly(s,(58,61,75),[pts[0],(x,y-r*.08),pts[4],pts[5]]);poly(s,(36,38,49),[(x,y-r*.08),pts[2],pts[3],pts[4]])
    rng=random.Random(12)
    for i in range(22):
        a=rng.uniform(-.5,.5)*r;b=rng.uniform(-.5,.5)*r;circle(s,(117,117,135),x+a,y+b,1)

def effect(s,k,x,y,w,h,t,d=1):
    if k=='puppet':
        puppet(s,x-d*18,y-9,.95,t,action=.8,d=d);energy(s,x+d*12,y,7+3*abs(math.sin(t*.22)),t)
    elif k in ('cube','pyramid'):
        iron_shape(s,x,y, min(w,h)*.35,k=='pyramid');
        for i in range(12):circle(s,(89,89,105),x+math.cos(i*2.4+t*.1)*w*.47,y+math.sin(i*2.4+t*.1)*h*.43,1+i%2)
    elif k=='rain':
        for i in range(13):
            xx=x+((i*37+t*5)%int(w)-w/2)*d;yy=y+((i*19+t*9)%int(h)-h/2);poly(s,IRON,[(xx-4,yy-15),(xx+4,yy-15),(xx+2,yy+8),(xx,yy+16)]);line(s,STEEL,(xx-2,yy-12),(xx,yy+9),1)
    elif k=='web':
        rng=random.Random(67);nodes=[(x+rng.uniform(-.43,.43)*w,y+rng.uniform(-.47,.47)*h) for i in range(19)]
        for i,a in enumerate(nodes):
            for b in (nodes[(i*5+3)%len(nodes)],nodes[(i+4)%len(nodes)]):
                line(s,(18,17,26),a,b,3);line(s,(82,85,102),a,b,1)
            circle(s,IRON,*a,3);circle(s,(169,96,231),*a,1)
        if int(t)%8<3:energy(s,x,y,9,t,True)
    elif k=='army':
        for i in range(9):
            a=i*math.tau/9+t*.038;puppet(s,x+math.cos(a)*w*.36,y+math.sin(a)*h*.37,.47,t+i*8,True,.8,1 if math.cos(a)<0 else -1)
        energy(s,x,y,10,t,True)
    elif k=='core':
        for j in range(3):
            pts=[(x+math.cos(t*.24+i*.17+j*2)*w*.42,y+math.sin(t*.24+i*.17+j*2)*h*.4) for i in range(18)]
            pygame.draw.lines(s,(119,139,169),False,[(round(a),round(b)) for a,b in pts],5);pygame.draw.lines(s,WHITE,False,[(round(a),round(b)) for a,b in pts],2)
    for i in range(9):
        a=i*math.tau/9+t*.12;circle(s,(174,205,255,180),x+math.cos(a)*w*.44,y+math.sin(a)*h*.39,1)

def projectile(s,p,cam,t):
    if not p.data.name.startswith('sasori:'):return False
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA);k=p.data.name.split(':')[1]
    if k=='puppet':
        from settings import GROUND_Y
        for i in range(5):line(l,(104,192,255,175),(p.owner.x-cam+p.facing*(10+i*2),GROUND_Y-p.owner.alt-51+i),(p.x-cam-p.facing*(13+i*3),p.y-5+i*3),1)
    effect(l,k,p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(l,(0,0));return True

def frame(data,slot,u):
    import sprites
    m=data.moves[slot];p=pose_at(slot,u,m);d=form_data(data) if p.get('sasori_form') else data;cw=sprites.clip_canvas_width(d.rig);g=sprites.GY
    out=sprites.render_pose(d.rig,p,canvas=(cw,sprites.CH),anchor=(cw//2,g))
    if .16<u<.34 and m.projectile:
        energy(out,cw//2+15,g-55,5+12*(u-.16),u*m.total)
    return out

def backdrop(s,fighters,cam):
    for f in fighters:
        if f.data.id=='sasori' and f.state=='attack' and f.move and style(f.move.slot) in ('army','core') and f.move_f>=f.move.startup:
            w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA);l.fill((24,15,28,150))
            for i in range(18):line(l,(108,57,82,80),(0,(i*31+f.move_f*3)%h),(w,(i*31+f.move_f*3)%h-50),2)
            s.blit(l,(0,0));break

"""Senbonzakura: layered petals, luminous Senkei swords, and Shunpo."""
import math,pygame
from characters.byakuya import spec,pose_at
from renders.sakura_render import line,poly,circle,ellipse
from settings import GROUND_Y
TAU=math.tau
PINK=(255,83,176); PALE=(255,231,247); DEEP=(174,22,103)
def petal(s,x,y,r,a):
    dx,dy=math.cos(a),math.sin(a);nx,ny=-dy,dx
    def p(u,v):return x+dx*u+nx*v,y+dy*u+ny*v
    poly(s,PINK,[p(-r,0),p(-r*.15,-r*.52),p(r*.7,-r*.35),p(r,0),p(r*.5,r*.44),p(-r*.3,r*.4)])
    poly(s,PALE,[p(-r,0),p(-r*.1,-r*.33),p(r*.75,-r*.16),p(r*.3,0)])
def petals(s,x,y,rx,ry,t,n=50,d=1):
    for j in range(n):
        a=j*2.399+t*.16; f=.25+.75*((j*37%101)/100)**.5
        px=x+math.cos(a)*rx*f; py=y+math.sin(a)*ry*f
        petal(s,px,py,2.3+j%4*.7,a*1.9+d*t*.1)
def crescent(s,x,y,rx,ry,a=0,d=1):
    for mul,c in ((1.12,(255,75,165,100)),(1,PINK),(.91,PALE)):
        out=[];inn=[]
        for j in range(33):
            q=j/32;th=-1.5+3*q;thick=.28*math.sin(q*math.pi)**.8
            for arr,r in ((out,1),(inn,1-thick)):
                px=rx*mul*r*math.cos(th);py=ry*mul*r*math.sin(th);arr.append((x+d*(px*math.cos(a)-py*math.sin(a)),y+px*math.sin(a)+py*math.cos(a)))
        poly(s,c,out+inn[::-1])
def sword(s,x,y,length,angle,width=5,white=False):
    dx,dy=math.cos(angle),math.sin(angle);nx,ny=-dy,dx
    def p(a,b):return x+dx*a+nx*b,y+dy*a+ny*b
    col=(203,225,255) if white else PINK
    poly(s,(*col,100),[p(-8,-width*2),p(length*.85,-width*2),p(length+9,0),p(length*.85,width*2),p(-8,width*2)])
    poly(s,col,[p(0,-width),p(length*.88,-width),p(length,0),p(length*.88,width),p(0,width)])
    line(s,(255,250,255),p(0,0),p(length-2,0),max(1,width*.6));line(s,col,p(-3,-width*1.6),p(-3,width*1.6),2)
def wings(s,x,y,r,t):
    for d in (-1,1):
        for j in range(9):
            a=-math.pi/2+d*(.18+j*.15);length=r*(1.0-j*.045);px=x+d*(8+j*3);py=y+j*4
            sword(s,px,py,length,a,4,True)
    ellipse(s,(245,250,255),x,y+r*.43,r*.72,r*.17,2)
def effect(s,k,x,y,w,h,t,d=1):
    r=min(w,h)*.47
    if k=='wave':
        petals(s,x,y,w*.65,h*.48,t,70,d);crescent(s,x-d*w*.27,y,w*.52,h*.52,0,d)
        for j in range(9):line(s,(255,174,222), (x-d*w*.65,y+(j-4)*h*.09),(x-d*w*.28,y+(j-4)*h*.07),1)
    elif k in ('spiral','burst','bankai'):
        for j in range(5):
            yy=y+(j-2)*h*.16;rx=w*(.38+.09*math.cos(j*1.2+t*.1));ellipse(s,(255,96,186,180),x,yy,rx,h*.14,3)
        petals(s,x,y,w*.54,h*.55,t,95)
        if k=='bankai':
            for j in range(8):sword(s,x+(j-3.5)*w*.13,y+h*.45,h*.85,-math.pi/2,4)
        elif k=='burst':
            for j in range(8):a=j*TAU/8+t*.07;sword(s,x+math.cos(a)*r,y+math.sin(a)*r,r*.8,a+math.pi,3)
    elif k in ('senkei','cinema'):
        petals(s,x,y,w*.6,h*.55,t,85)
        for j in range(7):
            a=j*TAU/7+t*.085;px=x+math.cos(a)*w*.65;py=y+math.sin(a)*h*.55
            sword(s,px,py,r*1.2,math.atan2(y-py,x-px),4+j%2)
        crescent(s,x,y,r*1.25,r*1.1,t*.08,d)
        if k=='cinema' and t>150:
            for j in range(16):a=j*TAU/16;line(s,PALE,(x,y),(x+math.cos(a)*r*1.6,y+math.sin(a)*r*1.6),2+j%3)
            circle(s,(255,249,237),x,y,r*.28)
    elif k=='pillar':
        for j in range(7):sword(s,x+(j-3)*w*.13,y+h*.45,h*(.7+.25*math.sin(j+t*.1)**2),-math.pi/2,5)
        petals(s,x,y,w*.5,h*.45,t,55)
    elif k=='final':
        wings(s,x,y,r*1.1,t);crescent(s,x-d*r*.35,y,r*1.4,r*1.05,0,d);petals(s,x,y,w*.56,h*.43,t,60)
    else: crescent(s,x,y,r,r,t*.08,d)
def frame(data,slot,u):
    import sprites
    m=data.moves[slot];k=spec(slot)[1];p=pose_at(slot,u,m);cw=sprites.clip_canvas_width(data.rig);g=sprites.GY;t=u*m.total;c=cw//2
    body=sprites.render_pose(data.rig,p,canvas=(cw,sprites.CH),anchor=(c,g));out=pygame.Surface(body.get_size(),pygame.SRCALPHA)
    if k in ('rush','dash') and .13<u<.72:
        for j in range(4,0,-1):ghost=body.copy();ghost.set_alpha(22+j*12);out.blit(ghost,(-j*15,0))
        for j in range(12):line(out,(230,168,217,150),(c-100+j*5,g-15-j*6),(c+20,g-15-j*6),1+j%2)
    if k in ('bankai','senkei','cinema','burst','spiral','final') and .15<u<.9:
        if k=='final':wings(out,c,g-52,70*min(1,u*6,(1-u)*8),t)
        else:petals(out,c,g-44,59,75,t,48)
    out.blit(body,(0,0))
    if k in ('slash','reverse','rise','drop','low','rush','dash','wave') and .30<u<.68:
        j=sprites.skeleton(p);dy=g-sprites._extent(j)*data.rig.get('scale',1) if p['ground'] else g-36;hf=j['hf'];x=c+hf[0];y=dy+hf[1];crescent(out,x,y,48,42,math.radians(p.get('sword_angle',0)))
        petals(out,x+20,y,34,37,t,18)
    return out
def projectile(s,p,cam,t):
    if not p.data.name.startswith('byakuya_video:'):return False
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(l,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(l,(0,0));return True
def backdrop(s,fighters,cam):
    for f in fighters:
        if f.data.id!='byakuya' or f.state!='attack' or not f.move:continue
        k=spec(f.move.slot)[1]
        if k not in ('bankai','senkei','cinema','final'):continue
        w,h=s.get_size();t=f.move_f;u=t/max(1,f.move.total);l=pygame.Surface((w,h),pygame.SRCALPHA)
        l.fill((24,3,29,155 if k in ('senkei','cinema') else 100))
        if k in ('senkei','cinema','bankai'):
            for row in range(2):
                for j in range(14):
                    x=(j+.5)*w/14; y=h*(.68 if row==0 else .98);rise=max(0,min(1,(t-j*1.8-row*5)/18))
                    if rise>0:sword(l,x,y,h*(.38 if row==0 else .61)*rise,-math.pi/2,3+row)
        else:
            for j in range(18):petal(l,(j*59+t*3)%w,(j*83+t*2)%h,4,j*.6)
        s.blit(l,(0,0));break

"""Procedural Hakka no Togame effects. All geometry is decorative, not a hitbox."""
import math
import pygame
from renders.sakura_render import line,poly,circle,ellipse
from settings import GROUND_Y
TAU=math.tau
ICE=(157,189,245); WHITE=(248,253,255); LILAC=(194,183,231)
FLAGS=('ice_wave','tsukishiro','hakuren','shirafune','ice_prison','glacial_burst','bankai_togame','absolute_zero')

def kind(data):
    return next((k for k in FLAGS if getattr(data,'rukia_'+k,False)),None)

def clamp(x):return max(0.,min(1.,x))
def smooth(x):x=clamp(x);return x*x*(3-2*x)
def crystal(s,x,y,length,width,angle,alpha=255):
    dx,dy=math.cos(angle),math.sin(angle);nx,ny=-dy,dx
    def p(a,b):return x+dx*a+nx*b,y+dy*a+ny*b
    pts=[p(0,0),p(length*.27,-width*.6),p(length,0),p(length*.28,width*.6)]
    poly(s,(*ICE,alpha),pts);poly(s,(226,242,255,alpha),[pts[0],pts[1],pts[2],p(length*.34,0)])
    poly(s,(112,145,207,alpha),[pts[0],p(length*.34,0),pts[2],pts[3]])
    line(s,(*WHITE,alpha),pts[0],pts[1],1);line(s,(*WHITE,alpha),pts[1],pts[2],1)

def flake(s,x,y,r,ang=0,alpha=255):
    for i in range(6):
        a=ang+i*TAU/6;dx,dy=math.cos(a),math.sin(a);b=(x+dx*r,y+dy*r)
        line(s,(*WHITE,alpha),(x,y),b,1.2)
        for d in (-1,1):
            z=a+d*.75;line(s,(*WHITE,alpha),(x+dx*r*.63,y+dy*r*.63),(x+dx*r*.42+math.cos(z)*r*.32,y+dy*r*.42+math.sin(z)*r*.32),1)

def crescent(s,x,y,rx,ry,angle,alpha=255,d=1):
    # Two tapered elliptical edges, not a solid disk.
    for mul,col in ((1.18,(141,166,240,alpha//3)),(1,(168,205,255,alpha)),(.86,(*WHITE,alpha))):
        outer=[];inner=[]
        for i in range(29):
            a=-1.44+2.88*i/28;th=math.sin(math.pi*i/28)**.8
            for arr,r in ((outer,1),(inner,1-.31*th)):
                px=math.cos(a)*rx*mul*r;py=math.sin(a)*ry*mul*r
                arr.append((x+d*(px*math.cos(angle)-py*math.sin(angle)),y+px*math.sin(angle)+py*math.cos(angle)))
        poly(s,col,outer+inner[::-1])

def mist(s,x,y,rx,t,alpha=90):
    for j in range(12):
        v=((j*29+t*1.8)%100)/100;px=x+(v-.5)*rx*2;py=y-5-(j%3)*5
        ellipse(s,(193,213,244,alpha//2),px,py,rx*(.12+.05*(j%3)),5+j%3*3)
        ellipse(s,(241,250,255,alpha//2),px+5,py-3,rx*.13,5)

def ring(s,x,y,r,alpha=255):
    ellipse(s,(131,166,233,alpha//2),x,y,r,r*.22,5)
    ellipse(s,(*WHITE,alpha),x,y,r,r*.22,2)
    ellipse(s,(*LILAC,alpha),x,y,r*.77,r*.17,1)

def bloom(s,x,y,r,growth,t,alpha=255):
    for j in range(11):
        a=-math.pi+.22+j*(math.pi-.44)/10
        length=r*(.62+.38*(1-abs(j-5)/5))*growth
        crystal(s,x+(j-5)*r*.032,y,length,length*.25,a,alpha)
    for j in range(7):
        a=-math.pi+.3+j*(math.pi-.6)/6
        crystal(s,x,y+2,r*.54*growth,r*.18,a,alpha)
    for j in range(9):
        a=j*2.399;rr=r*(.35+((j*19+t*3)%70)/90)*growth
        flake(s,x+math.cos(a)*rr,y-r*.4+math.sin(a)*rr*.5,3+j%4,a,alpha)

def effect(s,k,x,y,w,h,t,d=1,life=100):
    age=max(0,t);g=smooth((age+1)/10);fade=clamp(life/12);a=round(255*fade);r=max(15,min(w,h)*.52)
    if k=='ice_wave':
        crescent(s,x-d*w*.25,y,w*.70,h*1.2,-.15,a,d)
        for j in range(12):
            v=((j*17+age*4)%100)/100;crystal(s,x-d*w*v,y+math.sin(j*2)*h*.6,8+v*18,4,math.pi if d>0 else 0,a//2)
    elif k=='shirafune':
        for j in range(3):crystal(s,x-d*w*.55,y+(j-1)*h*.22,w*1.05,h*.23,0 if d>0 else math.pi,a)
        line(s,(*WHITE,a),(x-d*w*.48,y),(x+d*w*.48,y),3)
    elif k=='hakuren':
        # A rolling snow wave with a bright cutting front and facets in its wake.
        for j in range(12):
            v=((j*11+age*3)%100)/100;px=x+d*(v-.5)*w;py=y+h*.33
            crystal(s,px,py,h*(.42+.32*(j%4)/3),h*.17,-math.pi/2+d*.35,a)
        crescent(s,x+d*w*.18,y,w*.30,h*.75,0,a,d);mist(s,x,y+h*.38,w*.5,age,a//2)
    elif k=='tsukishiro':
        yy=y+h*.45;ring(s,x,yy,w*.49*g,a)
        for j in range(9):
            px=x+(j-4)*w*.105;length=h*(.45+.52*(1-abs(j-4)/4))*g
            crystal(s,px,yy,length,w*.14,-math.pi/2+(j-4)*.075,a)
        mist(s,x,yy,w*.55,age,a//2)
    elif k=='ice_prison':
        yy=y+h*.46;ring(s,x,yy,w*.48,a)
        for j in range(10):
            ang=j*TAU/10;px=x+math.cos(ang)*w*.38;py=yy+math.sin(ang)*h*.13
            crystal(s,px,py,h*(.65+.25*math.sin(j*2))*g,w*.16,-math.pi/2-math.cos(ang)*.27,a)
        mist(s,x,yy,w*.50,age,a//2)
    else:
        yy=y+h*.4;rr=w*.48
        ring(s,x,yy,rr*(.55+.45*g),a);bloom(s,x,yy,min(h*1.12,w*.62),g,age,a)
        if k in ('bankai_togame','absolute_zero'):
            for j in range(3):ellipse(s,(*WHITE,a//2),x,y+(j-1)*h*.2,rr*(.65+.1*j),h*.16,2)
            for j in range(14):
                px=x+math.sin(j*3.7+age*.08)*rr;py=yy-((j*23+age*2)%100)/100*h
                flake(s,px,py,3+j%4,j*.4,a)
        mist(s,x,yy,rr,age,a//2)

def projectile(s,p,cam,t):
    k=kind(p.data)
    if not k:return False
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    effect(l,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.life)
    s.blit(l,(0,0));return True

def bankai_pose(data,slot,f):
    import sprites
    m=data.moves[slot];air=slot.startswith('air');q=clamp(f/max(1,m.startup));end=clamp((f-m.startup-m.active)/max(1,m.recovery))
    frost=smooth((q-.12)/.75)*(1-smooth((end-.66)/.34))
    idle=sprites.full(dict(sprites.character_idle_poses(data)[0],ground=not air,sword_angle=40.,sword_len=48.))
    raised=sprites.full(dict(idle,lean=1,arm_f=(32,110),arm_b=(-16,66),sword_angle=70.))
    release=sprites.full(dict(idle,lean=4,arm_f=(73,91),arm_b=(-15,68),sword_angle=-5.,sword_len=52.))
    if f<m.startup:p=sprites.lerp_pose(idle,raised,smooth(q))
    else:p=sprites.lerp_pose(raised,release,smooth((f-m.startup)/5));p=sprites.lerp_pose(p,idle,smooth((end-.35)/.65))
    p.update(rukia_frost=frost,rukia_bankai_form=frost>.01,rukia_ribbon_phase=f*.16)
    return p

def frame(data,slot,f):
    import sprites
    m=data.moves[slot];p=bankai_pose(data,slot,f);cw=sprites.clip_canvas_width(data.rig);g=sprites.GY
    body=sprites.render_pose(data.rig,p,canvas=(cw,sprites.CH),anchor=(cw//2,g));l=pygame.Surface(body.get_size(),pygame.SRCALPHA)
    z=p['rukia_frost'];x=cw//2
    if z>.01:
        ring(l,x,g-2,43*z,round(210*z));mist(l,x,g-3,45,f,round(150*z))
        for j in range(9):
            a=j*2.399+f*.04;flake(l,x+math.cos(a)*37*z,g-10-((j*17+f*2)%80),3+j%3,a,round(210*z))
    l.blit(body,(0,0));return l

def backdrop(s,fighters,cam):
    for f in fighters:
        if f.data.id!='rukia' or f.state!='attack' or not f.move or kind(f.move.projectile) not in ('bankai_togame','absolute_zero'):continue
        q=clamp(f.move_f/max(1,f.move.startup));end=clamp((f.move_f-f.move.startup)/max(1,f.move.recovery));z=smooth(q)*(1-smooth((end-.68)/.32))
        if z<=0:continue
        w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA);l.fill((169,188,235,round(115*z)));x=f.x-cam;y=GROUND_Y-f.alt
        for j in range(9):
            bx=x+(j-4)*34;bw=7+j%3*3;poly(l,(233,246,255,round(62*z)),[(bx-bw,0),(bx+bw,0),(x+(j-4)*11+5,y),(x+(j-4)*11-5,y)])
        ring(l,x,y,105*z,round(220*z));bloom(l,x,y-5,96,z,f.move_f,round(140*z));mist(l,x,y,120,f.move_f,round(155*z))
        for j in range(25):flake(l,(j*97+f.move_f*.7)%w,(j*53+f.move_f*1.3)%h,2+j%5,j*.5,round(160*z))
        s.blit(l,(0,0));break

def impact(s,x,y,age,life,heavy,d=1):
    q=clamp(age/max(.001,life));a=round(255*(1-q));r=(40 if heavy else 23)*(.45+.9*q);l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    for j in range(9):
        ang=j*TAU/9;rr=r*(.45+.5*q);crystal(l,x+math.cos(ang)*rr,y+math.sin(ang)*rr,r*.4,4,ang,a)
    flake(l,x,y,r*.55,0,a);circle(l,(*WHITE,a),x,y,max(2,7*(1-q)));ellipse(l,(*ICE,a),x,y,r,r*.62,2);s.blit(l,(0,0))

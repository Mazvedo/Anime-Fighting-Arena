"""Procedural snake summons, Rashomon, and cinematic chakra effects."""
import math,random,pygame
from settings import GROUND_Y
from characters.orochimaru import pose_at,style
from renders.sakura_render import line,poly,circle,ellipse,energy,dust,shock,streak
INK=(32,28,32); WHITE=(235,248,255)
def snake(s,pts,r,t,col=(116,82,64)):
    pts=[(float(x),float(y)) for x,y in pts]
    # Continuous curved silhouette with a light belly and segmented scales.
    for width,c in ((r*2+3,INK),(r*2,col),(r*.85,(174,145,104))):
        for a,b in zip(pts,pts[1:]):line(s,c,a,b,width)
        for x,y in pts[1:-1]:circle(s,c,x,y,width/2)
    for i in range(2,len(pts)-2,2):
        x,y=pts[i];dx=pts[i+1][0]-pts[i-1][0];dy=pts[i+1][1]-pts[i-1][1];L=max(1,math.hypot(dx,dy));nx,ny=-dy/L,dx/L
        line(s,(76,55,45),(x+nx*r*.8,y+ny*r*.8),(x-nx*r*.8,y-ny*r*.8),1)
    x,y=pts[-1];a,b=pts[-2];L=max(1,math.hypot(x-a,y-b));dx,dy=(x-a)/L,(y-b)/L;nx,ny=-dy,dx
    def P(u,v):return(x+dx*u*r+nx*v*r,y+dy*u*r+ny*v*r)
    head=[P(-1.3,-1.05),P(.5,-1.2),P(1.6,-.65),P(1.6,.65),P(.5,1.2),P(-1.3,1.05)]
    poly(s,INK,head);poly(s,col,[P(-1.1,-.85),P(.5,-1),P(1.35,-.48),P(1.35,.48),P(.5,1),P(-1.1,.85)])
    for v in (-.64,.64):circle(s,(230,190,62),*P(.43,v),max(1,r*.22));circle(s,INK,*P(.5,v),max(1,r*.09))
    line(s,(55,39,36),P(1.25,-.5),P(1.25,.5),1)
def gate(s,x,y,w,h,t):
    # Stylized red gate, flared roof, ornamental mask and side plaques.
    def P(a,b):return(x+a*w,y+b*h)
    def sh(pts,c):poly(s,c,[P(*p) for p in pts])
    sh([(-.47,.43),(-.47,-.4),(-.6,-.48),(-.36,-.46),(-.25,-.58),(0,-.49),(.25,-.58),(.36,-.46),(.6,-.48),(.47,-.4),(.47,.43)],INK)
    for i in range(9):
        a=-.45+i*.1;sh([(a,.43),(a+.085,.43),(a+.085,-.42),(a-.04,-.5)],(106+12*(i%3),35,40));line(s,(174,64,59),P(a,.4),P(a,-.4),2)
    for i in range(6):
        a=-.48+i*.19;sh([(a,-.36),(a-.14,-.57),(a+.07,-.51),(a+.13,-.4)],(87,31,37))
    sh([(-.25,-.28),(-.35,-.09),(-.29,.25),(-.13,.38),(.13,.38),(.29,.25),(.35,-.09),(.25,-.28),(.0,-.39)],(69,68,79))
    sh([(-.23,-.25),(-.28,-.08),(-.21,.2),(0,.29),(.21,.2),(.28,-.08),(.23,-.25),(0,-.35)],(129,128,139))
    for d in (-1,1):
        sh([(d*.06,-.13),(d*.23,-.18),(d*.2,-.04),(d*.08,-.02)],INK);line(s,(246,218,166),P(d*.09,-.1),P(d*.2,-.12),3)
        sh([(d*.08,.14),(d*.19,.13),(d*.12,.28)],(224,222,209))
    sh([(-.13,.09),(.13,.09),(.15,.26),(-.15,.26)],INK)
    for d in (-1,1):line(s,(177,170,152),P(d*.39,-.17),P(d*.39,.27),5)
    dust(s,x,y+h*.43,w*.48,t)
def coffin(s,x,y,w,h,t):
    pts=[(x-w*.42,y+h*.5),(x-w*.5,y-h*.27),(x-w*.25,y-h*.5),(x+w*.25,y-h*.5),(x+w*.5,y-h*.27),(x+w*.42,y+h*.5)]
    poly(s,INK,pts);poly(s,(91,77,62),[(x+(a-x)*.9,y+(b-y)*.96) for a,b in pts]);line(s,(154,132,101),(x-w*.22,y-h*.42),(x-w*.18,y+h*.42),2);line(s,(55,47,43),(x+w*.2,y-h*.42),(x+w*.16,y+h*.42),2)
    for j in range(3):line(s,(125,109,88),(x-w*.32,y-h*.22+j*h*.24),(x+w*.32,y-h*.22+j*h*.24),1)
def summon(s,x,y,w,h,t,d=1):
    for i in range(2):
        xx=x-d*(44+i*40);yy=y+12
        coffin(s,xx,yy,30,78,t)
        dust(s,xx,yy+38,18,t)
def effect(s,k,x,y,w,h,t,d=1):
    if k in ('snakes','crawl','giant'):
        n=1 if k=='giant' else 4 if k=='snakes' else 2
        for j in range(n):
            pts=[]
            for i in range(25):
                q=i/24;xx=x+d*(q-.5)*w*.83;yy=y+(j-(n-1)/2)*h*.17+math.sin(q*math.tau*(1.1 if k=='giant' else 1.7)-t*.17+j)*h*(.31 if k=='giant' else .17)
                if k=='crawl':yy+=h*.24
                pts.append((xx,yy))
            snake(s,pts,max(3,min(w,h)*(.12 if k=='giant' else .048)),t,(110,82,66) if j%2 else (132,103,74))
        if k=='giant':dust(s,x,y+h*.38,w*.42,t)
    elif k=='gate':gate(s,x,y,w*.8,h*.8,t)
    elif k=='edo':summon(s,x,y,w,h,t,d)
    elif k=='sword':
        # Luminous sweeping arcade arc.
        for j in range(3):
            a0=t*.23+j*.52;pts=[(x+math.cos(a0+i*.14)*w*.45,y+math.sin(a0+i*.14)*h*.42) for i in range(23)]
            for a,b in zip(pts,pts[1:]):line(s,(112,174,227),a,b,5);line(s,WHITE,a,b,2)
    elif k=='smoke':
        for j in range(17):
            a=j*2.4;rr=(.2+((j*13+t*2)%30)/50)*min(w,h);circle(s,(224,230,231,220),x+math.cos(a)*rr,y+math.sin(a)*rr,6+j%5)
    if int(t)%8<3:shock(s,x,y,12,t)
def projectile(s,p,cam,t):
    if not p.data.name.startswith('orochimaru:'):return False
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(l,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(l,(0,0));return True
def frame(data,slot,u):
    import sprites
    m=data.moves[slot];p=pose_at(slot,u,m);cw=sprites.clip_canvas_width(data.rig);g=sprites.GY
    out=sprites.render_pose(data.rig,p,canvas=(cw,sprites.CH),anchor=(cw//2,g));k=style(slot)
    if .12<u<.36 and m.projectile:energy(out,cw//2+13,g-53,6+7*math.sin(u*math.pi),u*m.total)
    if .25<u<.67 and k=='rush':streak(out,cw//2,g-35,u*m.total,False,.65);dust(out,cw//2,g-3,25,u*m.total)
    return out
def backdrop(s,fighters,cam):
    for f in fighters:
        if f.data.id!='orochimaru' or f.state!='attack' or not f.move or 'ult' not in f.move.slot:continue
        if style(f.move.slot) not in ('gate','giant','edo'):continue
        w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA);l.fill((8,13,36,145 if f.move_f>=f.move.startup else 210))
        if f.move_f<f.move.startup:
            for j in range(14):
                y=(j*29+f.move_f*5)%h;line(l,(36,106,231,145),(0,y),(w,y),2)
            energy(l,f.x-cam,h*.62,19,f.move_f)
        s.blit(l,(0,0))
        if style(f.move.slot)=="edo" and f.move.startup-20 <= f.move_f < f.move.startup:
            summon(s,f.x-cam,GROUND_Y-51,250,160,f.move_f,f.facing)
        break

def impact(s,x,y,age,life,heavy,direction,k,final=False):
    """White-blue hit burst, violet fragments, and a fading ring at contact."""
    q=min(1,age/max(.001,life));r=(31 if heavy or final else 18)*(1-q*.5);l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    for j in range(10):
        a=j*math.tau/10+q*.4;dx,dy=math.cos(a),math.sin(a);length=r*(.75+.25*(j%3))
        poly(l,(105,128,245,225),[(x-dy*3,y+dx*3),(x+dx*length,y+dy*length),(x+dy*3,y-dx*3)])
        line(l,(250,252,255),(x,y),(x+dx*length*.82,y+dy*length*.82),2)
        circle(l,(164,108,222,210),x+dx*r*(1+q),y+dy*r*(1+q),1+j%2)
    ellipse(l,(184,213,255,220),x,y,r*(.7+q*.6),r*.52,2);circle(l,(255,255,255),x,y,r*.22)
    l.set_alpha(round(255*(1-q)));s.blit(l,(0,0))

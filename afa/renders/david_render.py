"""Sandevistan afterimages and original arcade effects based on the reference footage."""
import math
import pygame
from settings import GROUND_Y
WHITE=(247,255,255); CYAN=(62,206,255); GREEN=(94,255,150); GOLD=(255,221,73); RED=(255,43,58)
def pt(p):return tuple(round(v) for v in p)
def line(s,c,a,b,w=1):pygame.draw.line(s,c,pt(a),pt(b),max(1,round(w)))
def poly(s,c,pts):pygame.draw.polygon(s,c,[pt(p) for p in pts])
def circ(s,c,x,y,r,w=0):pygame.draw.circle(s,c,pt((x,y)),max(1,round(r)),max(0,round(w)))
def arc(s,c,x,y,rx,ry,a,b,w=2):
    pts=[pt((x+rx*math.cos(a+(b-a)*i/32),y+ry*math.sin(a+(b-a)*i/32))) for i in range(33)]
    pygame.draw.lines(s,c,False,pts,max(1,round(w)))
def star(s,x,y,r,t,c=GOLD):
    pts=[]
    for i in range(24):
        a=i*math.tau/24+t*.075;rr=r*(.19 if i%2 else .78+.22*math.sin(i*7+t))
        pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
    poly(s,(*c,160),pts)
    poly(s,WHITE,[(x+(a-x)*.49,y+(b-y)*.49) for a,b in pts]);circ(s,WHITE,x,y,r*.15)
def bolt(s,x,y,t,span):
    pts=[(x+math.sin(i*4.7+t*.4)*(6+i%3*4),y-span*i/13) for i in range(14)]
    for a,b in zip(pts,pts[1:]):
        line(s,(76,83,255,85),a,b,9);line(s,(113,152,255,220),a,b,3);line(s,WHITE,a,b,1)
def dust(s,x,y,t,d):
    for i in range(9):
        q=(t*.075+i*.19)%1;xx=x-d*(9+q*48+i%3*5);yy=y-2-q*13
        circ(s,(175,194,199,round(90*(1-q))),xx,yy,3+q*8)
    for i in range(7):
        q=(t*.14+i*.17)%1;xx=x-d*(10+q*50);yy=y-2-i%3*3
        poly(s,(*WHITE,round(200*(1-q))),[(xx,yy),(xx-d*22,yy+3),(xx-d*9,yy-5)])

def afterimages(s,f,frame,cam,gy):
    """Real past poses/positions, not painted lines. State isolated per fighter."""
    if f.data.id!='david_martinez':return
    t=f.t; x=f.x; y=GROUND_Y-f.alt
    history=getattr(f,'_david_trail',[])
    if history and (t<history[-1][0] or t-history[-1][0]>25):history=[]
    history=[v for v in history if 0<=t-v[0]<=22]
    allowed=f.state in ('ground','dash','backdash','jump','attack') and f.health>0
    if not allowed:history=[]
    if allowed and (not history or t-history[-1][0]>=3):
        history.append((t,x,y,frame));history=history[-8:]
    f._david_trail=history
    if not allowed:return
    colors=((58,253,140),(34,197,162),(36,117,181),(30,74,136),(27,47,94),(25,36,74),(22,31,60))
    for i,(age,xx,yy,old) in reversed(list(enumerate(reversed(history[:-1])))):
        if math.hypot(x-xx,y-yy)<8:continue
        if i>=len(colors):continue
        # Multiply preserves sprite detail while making the temporal echo monochromatic.
        ghost=old.copy();mask=pygame.Surface(ghost.get_size(),pygame.SRCALPHA);mask.fill((*colors[i],255))
        ghost.blit(mask,(0,0),special_flags=pygame.BLEND_RGBA_MULT);ghost.set_alpha(max(45,211-i*24))
        s.blit(ghost,(round(xx-cam)-ghost.get_width()//2,round(yy)-gy))

def projectile(s,p,cam,t):
    if not p.data.name.startswith('david:'):return False
    _,k,slot=p.data.name.split(':',2);x=p.x-cam;y=p.y;d=p.facing;age=p.age;w,h=p.data.size
    life=getattr(p,'life',p.data.lifetime-age);fade=max(0,min(1,(age+1)/4,(life+1)/7));l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if k=='gun':
        # stylized game projectile: tiny golden streak, not a generic energy sphere
        for i in range(3):line(l,(*GOLD,160-i*40),(x-d*(22+i*15),y+i-1),(x+d*8,y+i-1),2)
        line(l,WHITE,(x-d*8,y),(x+d*9,y),1)
    elif k=='pillar':
        # blue-violet discharge, white ground bursts and thin lightning forks
        floor=y+h*.40
        for j in range(8):
            xx=x+(j-3.5)*w*.085;hh=h*(.32+.55*math.sin(j*2.1+age*.14)**2)
            poly(l,(102,87,255,105),[(xx-14,floor),(xx-9,floor-hh*.55),(xx+math.sin(j)*20,floor-hh),(xx+11,floor-hh*.45),(xx+19,floor)])
            poly(l,(*WHITE,200),[(xx-7,floor),(xx+math.sin(j)*8,floor-hh*.65),(xx+9,floor)])
        bolt(l,x,floor-30,age,h*.85)
        for j in range(3):arc(l,(*CYAN,180),x,floor,w*(.18+j*.12),5+j*3,0,math.tau,2)
    elif k=='cannon':
        # Hitbox and effect share their centre: wide white core and red flame-like envelope.
        left=x-d*w*.5;end=x+d*w*.5;rr=h*.48
        for j in range(3):
            pts=[]
            for i in range(25):
                q=i/24;xx=left+(end-left)*q;hh=(.55+.45*math.sin(math.pi*q))*rr*(1-j*.25);pts.append((xx,y-hh*(.8+.17*math.sin(i*1.7+age*.3))))
            for i in reversed(range(25)):
                q=i/24;xx=left+(end-left)*q;hh=(.55+.45*math.sin(math.pi*q))*rr*(1-j*.25);pts.append((xx,y+hh*(.8+.17*math.cos(i*2+age*.3))))
            poly(l,((164,12,42,150),(255,44,56,220),(255,238,237,255))[j],pts)
        for i in range(14):
            q=(age*.048+i*.137)%1;xx=left+(end-left)*q;yy=y+(i%7-3)*rr*.23
            line(l,(255,170,166,180),(xx-d*22,yy),(xx+d*44,yy+math.sin(i+age*.2)*4),2)
        star(l,left,y,rr*.65,age,RED);arc(l,(*WHITE,220),left,y,rr*.34,rr*.68,0,math.tau,2)
        for i in range(5):arc(l,(*RED,190),left+d*i*7,y,rr*.35+i*3,rr*.63+i*3,age*.2,age*.2+4,2)
    elif k=='singularity':
        # Blue rotating crescents with a dark centre, seen in the special activation.
        r=min(w,h)*.40;circ(l,(10,23,59,210),x,y,r*.78)
        for j in range(4):
            a=age*.19+j*math.tau/4
            arc(l,(38,100,255,100),x,y,r+j*4,r*.82+j*4,a,a+2.3,12)
            arc(l,(*CYAN,220),x,y,r+j*4,r*.82+j*4,a,a+1.95,5)
            arc(l,WHITE,x,y,r+j*4,r*.82+j*4,a+.16,a+1.6,2)
        for i in range(12):
            a=i*2.4+age*.16;rr=r*(.7+((age+i*11)%30)/30);xx=x+math.cos(a)*rr;yy=y+math.sin(a)*rr
            line(l,(*CYAN,190),(xx,yy),(xx+math.sin(a)*8,yy-math.cos(a)*8),2)
    l.set_alpha(round(255*fade));s.blit(l,(0,0));return True

def fighter_fx(s,f,cam):
    if f.data.id!='david_martinez':return
    x=f.x-cam;y=GROUND_Y-f.alt;t=f.t;d=f.facing;l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    moving=abs(f.vx)>110 and f.state in ('ground','dash','backdash','attack')
    if moving and f.alt<=2:dust(l,x,y,t,1 if f.vx>0 else -1)
    if getattr(f,'ki_charging',False):
        for j in range(9):
            a=t*.1+j;xx=x+(j-4)*6;hh=22+25*math.sin(a)**2
            poly(l,(125,92,255,125),[(xx-8,y),(xx+math.sin(a)*9,y-hh),(xx+8,y)])
            poly(l,(*WHITE,210),[(xx-4,y),(xx,y-hh*.64),(xx+4,y)])
        bolt(l,x,y-34,t,125);arc(l,(*CYAN,190),x,y-43,19,33,0,math.tau,2)
    if f.state=='attack' and f.move:
        from characters.david_martinez import spec
        _,k,n=spec(f.move.slot);age=f.move_f;m=f.move
        if not m.projectile and m.startup<=age<m.startup+m.active:
            a=age-m.startup;gap=max(1,m.rehit or m.active);q=(a%gap)/gap
            if k in ('rush','dashrush','slice','dash'):
                for j in range(8):
                    yy=y-65+j*7;xx=x-d*(j%3*7);line(l,(*GOLD,150),(xx-d*(38+j*3),yy),(xx+d*22,yy),2)
                star(l,x+d*37,y-47,25*(1-.55*q),a,GREEN if 'ult' in m.slot else GOLD)
            elif k in ('kick','sweep','rise','slam'):
                ang=(-2.1+q*3.0) if k=='rise' else (-.8+q*2.0)
                arc(l,(*GOLD,190),x+d*18,y-40,36,37,ang,ang+1.9,7)
                arc(l,WHITE,x+d*18,y-40,36,37,ang+.1,ang+1.7,2)
                star(l,x+d*31,y-42,16*(1-.4*q),a)
            else:star(l,x+d*31,y-47,13*(1-.5*q),a)
        if m.projectile and age<m.startup:
            q=age/max(1,m.startup)
            if k=='cannon':
                xx=x+d*23; yy=y-43;rr=6+q*21
                circ(l,(*RED,130),xx,yy,rr);arc(l,WHITE,xx,yy,rr,rr,0,math.tau,2);star(l,xx,yy,rr*.8,t,RED)
            elif k=='singularity':
                for j in range(3):arc(l,(*CYAN,220),x,y-40,14+q*19+j*4,12+q*14+j*4,t*.24+j*2,t*.24+j*2+1.8,3)
            elif k=='pillar':bolt(l,x,y-20,t,40+q*80)
    s.blit(l,(0,0))

def backdrop(s,match,cam):
    for f in match.fighters:
        if f.data.id!='david_martinez' or f.state!='attack' or not f.move or 'ult' not in f.move.slot:continue
        from characters.david_martinez import spec
        _,k,_=spec(f.move.slot);t=f.move_f
        if k not in ('cannon','singularity','rush'):continue
        a=round(155*max(0,min(1,t/9,(f.move.total-t)/14)));l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        l.fill((25,4,10,a) if k=='cannon' else (2,12,24,a));w,h=s.get_size()
        c=RED if k=='cannon' else CYAN if k=='singularity' else GREEN
        for i in range(6):
            yy=8+i*4;line(l,(*c,max(0,a-i*14)),(0,yy),(w,yy),2);line(l,(*c,max(0,a-i*14)),(0,h-yy),(w,h-yy),2)
        s.blit(l,(0,0));break

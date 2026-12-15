"""Video-inspired procedural chakra, Katsuyu, and broken-ground effects."""
import math, pygame
from stand_motion import smooth
from characters.tsunade import style, pose_at
from renders.sakura_render import line,poly,circle,ellipse,dust,streak

def flare(s,x,y,r,t,blue=False):
    if r<1:return
    c=(75,190,255,155) if blue else (255,222,157,150)
    for j in range(14):
        a=j*math.tau/14+t*.07; L=r*(.5+.5*abs(math.sin(j*3.8+t*.19)))
        dx,dy=math.cos(a),math.sin(a)
        poly(s,c,[(x-dy*r*.10,y+dx*r*.10),(x+dx*L*1.4,y+dy*L*1.4),(x+dy*r*.1,y-dx*r*.1)])
        line(s,(255,255,250,240),(x,y),(x+dx*L,y+dy*L),1)
    circle(s,(255,255,255,250),x,y,r*.21)

def chakra(s,x,y,r,t,green=False):
    if r<1:return
    outer=(62,221,150,90) if green else (37,153,245,95)
    mid=(104,248,185,180) if green else (62,215,255,195)
    circle(s,outer,x,y,r*1.4);circle(s,mid,x,y,r*.95);circle(s,(229,255,248,225),x,y,r*.45)
    for j in range(8):
        a=j*math.tau/8+t*.19;rr=r*(.9+.3*math.sin(t*.2+j))
        px=x+math.cos(a)*rr;py=y+math.sin(a)*rr
        poly(s,mid,[(px-2,py+2),(px+2,py+1),(px+math.cos(a)*r*.8,py+math.sin(a)*r*.8)])

def ground(s,x,y,r,t,tall=False):
    # The video shows a fan of angular brown stone slabs and dust, not a circular fireball.
    q=smooth(min(1,(t+1)/5));r*=q
    for j in range(6):
        a=j*math.tau/6;xx=x+math.cos(a)*r*.82;yy=y+math.sin(a)*r*.14
        line(s,(65,46,34,235),(x,y),(x+(xx-x)*.45,y+(yy-y)*.55),2)
        line(s,(91,61,40,220),(x+(xx-x)*.45,y+(yy-y)*.55),(xx,yy),2)
    for j in range(7 if tall else 4):
        u=(j-3)/3 if tall else (j-1.5)/2;bx=x+u*r*.62;by=y-abs(u)*2
        height=r*(1.3-.42*abs(u)) if tall else r*(.13+.13*abs(math.sin(j*4)))
        dx=u*r*.46;w=r*(.15 if tall else .12)
        pts=[(bx-w,by),(bx-w+dx*.6,by-height*.75),(bx+dx,by-height),(bx+w+dx,by-height*.92),(bx+w*.7,by)]
        poly(s,(74,49,37,250),pts);poly(s,(151,108,75,255),[pts[0],pts[1],pts[2],(bx+dx*.45,by-height*.18)])
        poly(s,(108,73,48,255),[pts[2],pts[3],pts[4],(bx+dx*.45,by-height*.18)])
        line(s,(194,147,103,245),pts[1],pts[2],2)
    dust(s,x,y,r*.8,t)
    for j in range(12):
        a=j*2.4;f=((t+j*2)%20)/20;xx=x+math.cos(a)*r*f;yy=y-abs(math.sin(a))*r*f*(1-f)*2
        poly(s,(169,129,93,220),[(xx-2,yy),(xx,yy-4),(xx+4,yy-1),(xx+1,yy+2)])

def katsuyu(s,x,y,w,h,t,face=1):
    # Pale slug, blue stripe, rounded body and two small antennae.
    def P(points,col):poly(s,col,[(x+face*a*w,y+b*h) for a,b in points])
    wave=math.sin(t*.13)*.025
    P([(-.51,.32),(-.4,.22),(-.23,.22),(-.12,.12),(.01,-.02),(.10,-.24),(.20,-.38),(.32,-.34),(.39,-.15),(.35,.07),(.23,.31),(.01,.44),(-.29,.46),(-.48,.40)],(109,142,163,255))
    P([(-.51,.30),(-.39,.19),(-.22,.19),(-.10,.10),(.02,-.05),(.12,-.27),(.22,-.41),(.34,-.35),(.39,-.15),(.33,.10),(.20,.30),(-.03,.39),(-.31,.42),(-.48,.38)],(247,249,244,255))
    P([(-.47,.29),(-.28,.24),(-.11,.16),(.04,-.04),(.14,-.25),(.23,-.36),(.29,-.34),(.20,-.10),(.12,.15),(-.05,.30),(-.27,.35),(-.44,.34)],(49,118,150,255))
    for a in (.19,.31):
        line(s,(130,160,176,255),(x+face*a*w,y-.32*h),(x+face*(a+.035+wave)*w,y-.51*h),4)
        circle(s,(247,249,244,255),x+face*(a+.035+wave)*w,y-.51*h,3)
    circle(s,(39,55,64,255),x+face*.31*w,y-.19*h,2)

def golden(s,x,y,r,t):
    for f,c in ((1.45,(255,213,39,65)),(1.1,(253,222,48,130)),(.92,(254,234,65,225)),(.71,(224,178,30,160))):circle(s,c,x,y,r*f)
    ellipse(s,(255,255,214,240),x-r*.15,y-r*.16,r*.75,r*.67,2)
    for j in range(6):
        a=j*math.tau/6+t*.13;circle(s,(255,249,172,230),x+math.cos(a)*r*1.2,y+math.sin(a)*r*1.2,2)

def effect(s,k,x,y,w,h,t,face=1):
    if k=='slug':katsuyu(s,x,y,w,h,t,face)
    elif k=='orbs':
        # Summon remains visible behind its two luminous projectiles.
        katsuyu(s,x-face*w*.65,y+h*.05,w*.85,h*1.05,t,face)
        for j in range(2):golden(s,x+face*(j-.5)*w*.48,y+math.sin(t*.12+j)*h*.18,w*.19,t+j*4)
    elif k=='rocks':ground(s,x,y+h*.29,w*.47,t,True)
    else:flare(s,x,y,w*.2,t,k in ('chakra','final'))

def projectile(s,p,cam,t):
    if not p.data.name.startswith('tsunade:'):return False
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);k=p.data.name.split(':')[1];w,h=p.data.size
    effect(layer,k,p.x-cam,p.y,w,h,p.age,p.facing)
    if p.life<6:layer.set_alpha(max(0,round(255*p.life/6)))
    s.blit(layer,(0,0));return True

def frame(data,slot,u,scale=1,running=None):
    import sprites
    m=data.moves[slot];k=style(slot);p=pose_at(slot,u,m)
    cw=sprites.clip_canvas_width(data.rig);C=cw//2;G=sprites.GY;H=sprites.CH
    out=sprites.render_pose(data.rig,p,canvas=(cw,H),anchor=(C,G));j=sprites.skeleton(p);b=data.rig['scale'];dy=G-sprites._extent(j)*b if p['ground'] else G-36
    def T(pt):return C+pt[0]*b,dy+pt[1]*b
    x,y=T(j['hf']);xb,yb=T(j['hb']);cx,cy=T(j['chest']);foot=T(j['toef']);t=u*m.total;power=smooth(max(0,min(1,u*5,(1-u)*4)));active=1/3<=u<2/3
    back=pygame.Surface(out.get_size(),pygame.SRCALPHA);front=pygame.Surface(out.get_size(),pygame.SRCALPHA)
    if k in ('chakra','cinema','final','rush','dash') and power>.02:
        chakra(front,x,y,7*power,t);chakra(front,xb,yb,5*power,t+7)
        if k in ('cinema','final'):
            for z in range(8):
                a=z*2.4;px=cx+math.cos(a+t*.11)*(14+z%3*4);py=cy+math.sin(a+t*.1)*24;circle(back,(66,218,255,180),px,py,1+z%2)
    if k in ('dash','rush','cinema','final') and .15<u<.69:
        streak(back,cx,cy,t,False,power*.6);dust(back,C,G-3,21*power,t)
    if active:
        q=u*3-1;pulse=q*m.active/max(1,m.rehit or m.active);r=16+9*abs(math.sin(pulse*math.pi))
        if k in ('ground','heel','cinema','final'):
            xx=C+38;ground(back,xx,G-5,46 if k in ('cinema','final') else 30,pulse*7,k in ('cinema','final') and pulse<1.3)
            flare(front,x+8,y,r,t,k=='final')
            if k=='final' and pulse>1.0:
                chakra(front,x+18,y-10,23,t);flare(front,x+18,y-10,42,t,True)
            if k=='cinema' and pulse<1:chakra(back,cx,cy+7,16,t,True)
        elif k not in ('slug','orbs','rocks'):flare(front,x+6,y,r,t,k=='chakra')
    back.blit(out,(0,0));back.blit(front,(0,0));return back if scale==1 else pygame.transform.scale(back,(round(cw*scale),round(H*scale)))

def impact(s,x,y,age,life,heavy,direction,k,final=False):
    q=min(1,age/max(.001,life));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);r=(34 if heavy or final else 17)*(1-q*.55)
    flare(l,x,y,r,age*60,k in ('chakra','final','cinema'))
    if k in ('ground','rocks','heel','cinema','final'):dust(l,x,y+10,r*1.2,age*50)
    l.set_alpha(round(255*(1-q)));s.blit(l,(0,0))

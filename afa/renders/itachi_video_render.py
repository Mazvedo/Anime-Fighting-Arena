"""Itachi's video-inspired effects, drawn with the game's own renderer."""
import math, pygame
from stand_motion import smooth
from characters.itachi import style,pose_at
from renders.sakura_render import line,poly,circle,ellipse,dust
from renders.shikamaru_render import luminous
from renders.tsunade_render import flare

def bird(s,x,y,r,t,d=1):
    w=math.sin(t*.65)*r*.6
    points=[(-1,0),(-.4,-.12),(-.9,-.7-w/r),(-.3,-.38),(.05,-.12),(.5,-.48),(.98,-.65-w/r),(.72,-.08),(.28,.22),(.54,.28),(.26,.38),(.08,.26),(-.5,.45),(-.35,.18)]
    poly(s,(9,9,15,245),[(x+a*r*d,y+b*r) for a,b in points]);line(s,(45,43,57,170),(x-r*.25*d,y),(x+r*.2*d,y+r*.15),1)

def flock(s,x,y,w,h,t,d=1):
    for i in range(19):
        p=(i*.173+t*.028)%1; a=i*2.399+t*.035
        xx=x+math.cos(a)*w*.5*p; yy=y+math.sin(a)*h*.5*p-12*p
        bird(s,xx,yy,5+i%5*1.5,t+i*3,d)
    for i in range(7):
        q=(i*.21+t*.034)%1;xx=x+math.sin(i*9)*w*.48*q;yy=y-h*.48*q
        poly(s,(20,17,26,175),[(xx-2,yy),(xx+5,yy-4),(xx+2,yy+4)])

def fire(s,x,y,w,h,t,d=1,orb=False):
    r=min(w,h)*.43; pulse=.86+.14*math.sin(t*.7)
    for i in range(19):
        q=(i*.071+t*.048)%1; ang=i*2.399;xx=x+math.cos(ang)*r*.68+(0 if orb else -d*q*w*.34);yy=y+math.sin(ang)*r*.58
        rr=r*(.32+.33*(1-q))*pulse
        poly(s,(249,77,9,170),[(xx-rr,yy+rr*.65),(xx-rr*.7,yy-rr*.3),(xx-d*rr*(1+q),yy-rr*(.9+q)),(xx+rr*.3,yy-rr*.6),(xx+rr,yy+rr*.4)])
        circle(s,(255,117,11,225),xx,yy,rr*.8);circle(s,(255,189,39,245),xx+d*rr*.12,yy,rr*.52)
    ellipse(s,(255,170,24,235),x+d*r*.16,y,r*.68,r*.72);circle(s,(255,233,137,255),x+d*r*.25,y,r*.49);circle(s,(255,255,231,255),x+d*r*.3,y,r*.30)
    for i in range(12):
        q=(t*.073+i*.11)%1;xx=x-d*q*w*.65;yy=y+math.sin(i*5+q*3)*h*.6
        line(s,(255,155,48,round(220*(1-q))),(xx,yy),(xx-d*(3+q*11),yy-3),1+i%2)

def black_fire(s,x,y,w,h,t,inferno=False):
    base=y+h*.40; q=smooth(min(1,(t+1)/8));ellipse(s,(5,5,10,220),x,base,w*.48*q,h*.12)
    n=23 if inferno else 14
    for i in range(n):
        v=(i/(n-1)-.5)*2;xx=x+v*w*.45;hh=h*(.4+.42*(.5+.5*math.sin(i*7+t*.15)))*(1-.4*abs(v))*q
        width=w/n*1.45; sway=math.sin(t*.22+i*2)*width*2
        pts=[(xx-width,base),(xx-width*1.4,base-hh*.28),(xx-width*.5,base-hh*.62),(xx+sway*.6,base-hh),(xx+sway+width*.25,base-hh*.74),(xx+width*1.3,base-hh*.48),(xx+width,base)]
        poly(s,(5,5,9,245),pts);line(s,(38,36,47,230),pts[1],pts[3],2);line(s,(23,22,30,220),pts[3],pts[5],1)
    for i in range(12):
        q2=(i*.137+t*.021)%1;xx=x+math.sin(i*2.2)*w*.45;yy=base-h*q2
        circle(s,(13,12,19,210),xx,yy,2+i%4,1)

def sharingan(s,x,y,r,t,col=(240,46,45,245)):
    circle(s,(103,12,17,225),x,y,r);circle(s,col,x,y,r*.87);circle(s,(28,10,19,245),x,y,r*.68,2);circle(s,(16,10,18,255),x,y,r*.13)
    for i in range(3):
        a=t*.035+i*math.tau/3;dx,dy=math.cos(a),math.sin(a);xx=x+dx*r*.48;yy=y+dy*r*.48
        circle(s,(25,10,17,255),xx,yy,r*.17);poly(s,(25,10,17,255),[(xx-dy*r*.12,yy+dx*r*.12),(x+math.cos(a+.6)*r*.78,y+math.sin(a+.6)*r*.78),(xx+dx*r*.16,yy+dy*r*.16)])

def susanoo(s,x,base,t,power=1,attack=True):
    # Layered translucent spectral samurai with bright red edge lines.
    p=max(.05,power); z=1.0; cy=base-99*z; red=(239,37,16,180); shade=(129,12,15,190); edge=(255,118,50,235);hi=(255,195,95,220)
    def P(pts,c=red,outline=True):
        pts=[(x+a*z,cy+b*z) for a,b in pts];poly(s,c,pts)
        if outline:pygame.draw.lines(s,edge,True,[(round(a),round(b)) for a,b in pts],2)
    for i in range(12):
        a=i*2.399;yy=base-((t*2+i*17)%120)*p;xx=x+math.sin(a)*48*p
        poly(s,(240,42,12,75),[(xx-12,yy+14),(xx+math.sin(t*.3+i)*13,yy-18),(xx+13,yy+12)])
    P([(-32,16),(-51,45),(-59,91),(-38,101),(39,101),(56,90),(45,40),(30,15)],(219,35,18,155))
    for i in range(4):P([(-32-i*3,28+i*16),(-46-i*2,39+i*16),(0,49+i*12),(43+i*2,40+i*16),(31+i*3,28+i*16),(0,37+i*13)],shade)
    P([(-31,9),(-45,-11),(-43,-31),(-30,-39),(-23,-19),(-12,-37),(0,-46),(13,-34),(25,-20),(39,-37),(45,-8),(28,12)],red)
    P([(-24,-17),(-12,-28),(18,-23),(27,-9),(19,13),(0,23),(-18,14)],(199,27,18,220))
    P([(-18,-9),(-4,-5),(1,1),(-16,-1)],(255,235,140,255),False);P([(7,-5),(22,-10),(20,0),(7,3)],(255,235,140,255),False)
    P([(-16,8),(0,13),(18,6),(7,19),(-4,21)],shade)
    for sign in (-1,1):
        P([(sign*23,11),(sign*50,0),(sign*66,14),(sign*54,31),(sign*34,29)],red)
        P([(sign*51,26),(sign*66,36),(sign*71,54),(sign*54,58),(sign*41,37)],shade)
        for j in range(3):line(s,edge,(x+sign*(36+j*6),cy+13+j*3),(x+sign*(47+j*6),cy+25+j*3),1)
    # shield disc and sword are graphic fantasy effects.
    ellipse(s,(160,20,13,205),x-52,cy+46,23,37);ellipse(s,edge,x-52,cy+46,21,35,2);ellipse(s,hi,x-52,cy+46,13,25,1)
    a=-1.35+(.85*math.sin(t*.17) if attack else 0);sx=x+53;sy=cy+39;dx,dy=math.cos(a),math.sin(a)
    poly(s,(255,184,65,170),[(sx-dy*9,sy+dx*9),(sx+dx*104,sy+dy*104),(sx+dy*9,sy-dx*9)])
    poly(s,(255,250,177,245),[(sx-dy*4,sy+dx*4),(sx+dx*101,sy+dy*101),(sx+dy*4,sy-dx*4)])
    ellipse(s,(255,83,9,185),x,base,62,7);ellipse(s,(255,194,61,190),x,base-2,53,4,2)

def tomoe(s,x,y,w,h,t,d):
    for i in range(3):
        a=t*.18+i*math.tau/3;rr=min(w,h)*.25;xx=x+math.cos(a)*rr;yy=y+math.sin(a)*rr
        circle(s,(255,89,18,175),xx,yy,17);circle(s,(255,172,53,240),xx,yy,12)
        poly(s,(255,122,23,240),[(xx-7,yy),(xx+math.cos(a+.85)*27,yy+math.sin(a+.85)*27),(xx+8,yy+5)])
    circle(s,(255,217,115,240),x,y,9)

def effect(s,k,x,y,w,h,t,d=1):
    if k in ('fire','orb'):fire(s,x,y,w,h,t,d,k=='orb')
    elif k in ('black','inferno'):black_fire(s,x,y,w,h,t,k=='inferno')
    elif k=='crows':flock(s,x,y,w,h,t,d)
    elif k=='tomoe':tomoe(s,x,y,w,h,t,d)
    elif k=='susanoo':
        r=min(w,h)*.43;flare(s,x,y,r,t);line(s,(255,188,53,180),(x-d*r,y+r*.7),(x+d*r,y-r*.7),9);line(s,(255,255,205,250),(x-d*r,y+r*.7),(x+d*r,y-r*.7),3)
    elif k=='moon':sharingan(s,x,y,min(w,h)*.30,t)
    else:luminous(s,x,y,w,h,t)

def projectile(s,p,cam,t):
    if not p.data.name.startswith('itachi_video:'):return False
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA);k=p.data.name.split(':')[1];w,h=p.data.size
    effect(l,k,p.x-cam,p.y,w,h,p.age,p.facing)
    if p.life<5:l.set_alpha(max(0,round(255*p.life/5)))
    s.blit(l,(0,0));return True

def frame(data,slot,u,scale=1,running=None):
    import sprites
    m=data.moves[slot];k=style(slot);p=pose_at(slot,u,m);cw=sprites.clip_canvas_width(data.rig);C=cw//2;G=sprites.GY;H=sprites.CH
    out=sprites.render_pose(data.rig,p,canvas=(cw,H),anchor=(C,G));j=sprites.skeleton(p);b=data.rig.get('scale',1);dy=G-sprites._extent(j)*b if p['ground'] else G-36
    def T(pt):return C+pt[0]*b,dy+pt[1]*b
    x,y=T(j['hf']);cx,cy=T(j['chest']);t=(u*3*m.startup if u<1/3 else m.startup+(u*3-1)*m.active if u<2/3 else m.startup+m.active+(u*3-2)*m.recovery);power=smooth(max(0,min(1,u*6,(1-u)*5)));back=pygame.Surface(out.get_size(),pygame.SRCALPHA);front=pygame.Surface(out.get_size(),pygame.SRCALPHA)
    if k in ('crowdash','teleport','crows','drop') and .11<u<.87:
        flock(back,cx,cy,100*power,85*power,t)
        if k=='teleport' and .22<u<.38:out.set_alpha(round(255*(.2+.8*abs(u-.30)/.10)))
    if k in ('black','inferno','flash','moon') and .1<u<.4:
        for i in range(3):ellipse(back,(31,169,239,100),cx,cy,15+8*i,24+8*i,2)
        if k in ('black','inferno','moon'):sharingan(front,cx+9,cy-26,7+6*power,t)
    if k in ('fire','orb') and .2<u<.41:fire(front,cx+26,cy-20,50*power,32*power,t,1,k=='orb')
    if k=='tomoe' and .09<u<.34:
        # The ribcage forms first, as in the video's red protective shell.
        for i in range(6):
            rx=17+i*.8;yy=cy-14+i*6
            ellipse(back,(255,38,20,105),cx,yy,rx+8,9,4)
            ellipse(front,(255,123,62,215),cx,yy,rx,8,2)
    if (k in ('susanoo','tomoe') and .34<u<.93) or (k=='susanoo' and .1<u<=.34) or (k=='inferno' and .87<u<.98):
        susanoo(back,C,G,t,power,k=='susanoo')
    if 1/3<=u<2/3 and not m.projectile:
        flare(front,x+7,y,11+4*abs(math.sin(t)),t)
    back.blit(out,(0,0));back.blit(front,(0,0));return back if scale==1 else pygame.transform.scale(back,(round(cw*scale),round(H*scale)))

def impact(s,x,y,age,life,heavy,direction,k,final=False):
    q=min(1,age/max(.001,life));l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if k in ('crows','crowdash','teleport','drop'):flock(l,x,y,70,50,age*60,direction);flare(l,x,y,12,age*60)
    elif k in ('black','inferno'):
        black_fire(l,x,y,65,60,age*60+8)
        if final and k=='inferno':fire(l,x,y,115,85,age*60+4,direction,True)
    elif k in ('fire','orb','tomoe'):fire(l,x,y,58,50,age*60,direction,True)
    else:flare(l,x,y,(30 if heavy or final else 17)*(1-q*.5),age*60)
    l.set_alpha(round(255*(1-q)));s.blit(l,(0,0))

def backdrop_frame(s,k,u,t):
    w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA);fade=smooth(min(1,u*8,(1-u)*6))
    if k=='moon' and u>.34:
        l.fill((35,0,9,round(255*fade)));r=min(w,h)*.37;cx=w*.51;cy=h*.40
        for i in range(13):ellipse(l,(125+i*7,7+i*2,13,round(220*fade)),cx,cy,r*(1.3-i*.025),r*(1.3-i*.025),2)
        sharingan(l,cx,cy,r,t)
        for i in range(5):
            yy=h*(.14+i*.13);xx=(i*173-t*2)%w;ellipse(l,(76,4,12,125),xx,yy,w*.26,9+i%3*4)
        poly(l,(7,3,11,250),[(0,h),(0,h*.87),(w*.15,h*.81),(w*.34,h*.89),(w*.61,h*.85),(w,h*.92),(w,h)])
        for i in range(9):bird(l,(i*97+t*2)%w,h*.23+math.sin(i*4)*h*.15,13+i%4*6,t+i)
    else:
        l.fill((3,4,10,round(170*fade)))
        if u<.34:
            for i in range(8):line(l,(80,190,255,round(100*fade)),(w*.5,h*.55),(i*w/7,0),1)
    s.blit(l,(0,0))

def backdrop(s,fighters,cam):
    from player import phase_u
    for f in fighters:
        if f.data.id=='itachi' and f.state=='attack' and f.move and style(f.move.slot) in ('moon','inferno','flash','susanoo'):
            k=style(f.move.slot);u=phase_u(f.move,f.move_f)
            if k=='moon' and u>.34 and not f.contact:continue
            backdrop_frame(s,k,u,f.move_f);break

"""Procedural stylized shadow techniques and video-inspired flashes."""
import math,pygame
from stand_motion import smooth
from characters.shikamaru import style,pose_at
from renders.sakura_render import line,poly,circle,ellipse,dust,streak
from renders.tsunade_render import flare

def shadow(s,x,y,w,h,t,face=1,kind='bind'):
    # Animated, non-realistic shadow ribbons; layered black and muted indigo.
    q=smooth(min(1,(t+1)/9)); base=y+h*.42
    ellipse(s,(12,13,24,210),x,base,w*.49*q,h*.10)
    for j in range(9 if kind=='spikes' else 6):
        f=(j-4)/4 if kind=='spikes' else (j-2.5)/3
        dx=f*w*.46*q; height=h*(.74-.28*abs(f))*q
        bend=math.sin(t*.20+j*1.4)*w*.06
        if kind=='spikes':
            pts=[(x+dx*.25-5,base),(x+dx*.55-4,base-height*.57),(x+dx+bend,base-height),(x+dx*.65+6,base-height*.35),(x+dx*.25+9,base)]
        else:
            pts=[(x-face*w*.47,base),(x+dx*.3,base-4),(x+dx+bend,base-height*.55),(x+dx*.48,base-height*.85),(x+dx*.36+7,base-height*.75),(x+dx+8,base-height*.42),(x+dx*.3+9,base+1)]
        poly(s,(12,13,22,245),pts)
        line(s,(52,54,83,200),pts[0],pts[1],2);line(s,(39,40,65,225),pts[1],pts[2],2)
    for j in range(8):
        f=(t*.037+j*.13)%1; xx=x+math.sin(j*2.4)*w*.36*f; yy=base-h*.17*math.sin(f*math.pi)
        ellipse(s,(34,35,53,100),xx,yy,5+5*f,2)

def luminous(s,x,y,w,h,t,storm=False):
    # Broad, irregular white-blue flash with rays and sparks.
    pulse=.65+.35*abs(math.sin(t*.61)); r=min(w,h)*(.40 if storm else .30)*pulse
    for i in range(13):
        a=i*math.tau/13+t*.09; dx,dy=math.cos(a),math.sin(a); L=r*(1.5+.4*math.sin(i*5+t*.37))
        poly(s,(103,214,255,110),[(x-dy*r*.18,y+dx*r*.18),(x+dx*L,y+dy*L),(x+dy*r*.18,y-dx*r*.18)])
        poly(s,(241,254,255,240),[(x-dy*r*.07,y+dx*r*.07),(x+dx*L*.85,y+dy*L*.85),(x+dy*r*.07,y-dx*r*.07)])
    for f,c in ((1.2,(76,197,255,105)),(.87,(182,242,255,220)),(.57,(255,255,255,250))):circle(s,c,x,y,r*f)
    for i in range(9):
        a=i*2.399+t*.17;rr=r*(.8+(i%4)*.18);circle(s,(216,249,255,225),x+math.cos(a)*rr,y+math.sin(a)*rr,1+i%3)

def golden(s,x,y,w,h,t):
    r=min(w,h)*.43*(.7+.3*abs(math.sin(t*.45)))
    for i in range(10):
        a=i*2.399;rr=r*.46;xx=x+math.cos(a)*rr;yy=y+math.sin(a)*rr
        circle(s,(255,150,35,150),xx,yy,r*.68);circle(s,(255,217,100,215),xx,yy,r*.49)
    circle(s,(255,255,228,245),x,y,r*.55);flare(s,x,y,r*1.6,t)

def effect(s,k,x,y,w,h,t,face=1):
    if k in ('bind','spikes'):shadow(s,x,y,w,h,t,face,k)
    elif k=='trap':
        if t<15:shadow(s,x,y,w,h,t,face,'bind')
        else:golden(s,x,y,w,h,t)
    else:luminous(s,x,y,w,h,t,k=='storm')

def projectile(s,p,cam,t):
    if not p.data.name.startswith('shikamaru:'):return False
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA);k=p.data.name.split(':')[1];w,h=p.data.size
    effect(l,k,p.x-cam,p.y,w,h,p.age,p.facing)
    if p.life<5:l.set_alpha(max(0,round(255*p.life/5)))
    s.blit(l,(0,0));return True

def frame(data,slot,u,scale=1,running=None):
    import sprites
    m=data.moves[slot];k=style(slot);p=pose_at(slot,u,m);cw=sprites.clip_canvas_width(data.rig);C=cw//2;G=sprites.GY;H=sprites.CH
    out=sprites.render_pose(data.rig,p,canvas=(cw,H),anchor=(C,G));j=sprites.skeleton(p);b=data.rig['scale'];dy=G-sprites._extent(j)*b if p['ground'] else G-36
    def T(pt):return C+pt[0]*b,dy+pt[1]*b
    x,y=T(j['hf']);cx,cy=T(j['chest']);t=u*m.total;active=1/3<=u<2/3;power=smooth(max(0,min(1,u*5,(1-u)*4)))
    back=pygame.Surface(out.get_size(),pygame.SRCALPHA);front=pygame.Surface(out.get_size(),pygame.SRCALPHA)
    if k in ('bind','spikes','trap','storm') and .12<u<.82:
        ellipse(back,(17,18,32,175),C,G-2,24+14*power,5)
        if u<.34:
            for i in range(3):ellipse(front,(74,164,255,round(110*power)),cx,cy,15+i*6,25+i*4,1)
    if k in ('dash','rush') and .15<u<.69:streak(back,cx,cy,t,False,power*.65);dust(back,C,G-3,20*power,t)
    if active and not m.projectile:
        flare(front,x+7,y,14+5*abs(math.sin(t*.5)),t,k=='rise')
    back.blit(out,(0,0));back.blit(front,(0,0));return back if scale==1 else pygame.transform.scale(back,(round(cw*scale),round(H*scale)))

def impact(s,x,y,age,life,heavy,direction,k,final=False):
    q=min(1,age/max(.001,life));l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if k in ('flash','storm'):luminous(l,x,y,68,60,age*60,k=='storm')
    elif k=='trap':golden(l,x,y,80,64,age*60)
    else:flare(l,x,y,(29 if heavy or final else 16)*(1-q*.5),age*60)
    l.set_alpha(round(255*(1-q)));s.blit(l,(0,0))

def backdrop(s,fighters,cam):
    from player import phase_u
    for f in fighters:
        if f.data.id=='shikamaru' and f.state=='attack' and f.move and style(f.move.slot) in ('trap','storm'):
            u=phase_u(f.move,f.move_f);w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA)
            fade=smooth(min(1,u*8,(1-u)*6))
            l.fill((3,12,14,round(110*fade)))
            if u<.333:
                for i in range(7):
                    x=i*w/6;poly(l,(24,115,61,round(135*fade)),[(x-80,0),(x-15,0),(x+80,h*.30),(x+55,h*.30)])
            s.blit(l,(0,0));break

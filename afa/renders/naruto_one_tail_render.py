"""Render e VFX do Naruto (1 Cauda)."""
import math
import pygame
from stand_motion import smooth
from characters.naruto_one_tail import animation, spec, BASE
from renders.naruto_kid_render import line, circle, ellipse, smoke


def _taper(layer, pts, color, width):
    for i in range(len(pts)-1):
        w=max(1,round(width*math.sin(math.pi*(i+.5)/(len(pts)-1))))
        line(layer,color,pts[i],pts[i+1],w)


def _claw_slashes(layer, x, y, scale, phase, red=True):
    for i in range(3):
        pts=[]
        for j in range(25):
            t=j/24; ang=-1.3+t*2.5
            pts.append((x+(math.cos(ang)*26-9)*scale,y+(math.sin(ang)*24+(i-1)*6)*scale))
        _taper(layer,pts,(255,31,52,195),8*scale)
        _taper(layer,pts,(255,113,64,245),4*scale)
        _taper(layer,pts,(255,242,223,245),1.7*scale)


def wind(layer,x,y,q,size=1):
    # White compressed air crescents with a broad ground sweep.
    for i in range(3):
        pts=[]
        for j in range(24):
            a=-1.45+2.7*j/23
            pts.append((x+(math.cos(a)*11+i*13-q*34)*size,y+math.sin(a)*(20+i*8)*size))
        _taper(layer,pts,(178,206,230,95),8*size)
        _taper(layer,pts,(245,251,255,210),4*size)
        _taper(layer,pts,(255,255,255,255),1.6*size)
    for i in range(6):
        dx=(i*13+q*35)%78
        line(layer,(255,255,255,120-i*12),(x-dx*size,y+22*size),(x-(dx+17)*size,y+(21-i%2)*size),1)


def _blast(layer, x, y, scale, phase, active=False):
    r=(18+2*math.sin(phase*.54))*scale
    circle(layer,(255,32,38,65),(x,y),r*1.65)
    circle(layer,(255,71,42,145),(x,y),r*1.28)
    circle(layer,(255,127,70,235),(x,y),r)
    circle(layer,(255,239,214,255),(x,y),r*.68)
    circle(layer,(255,255,255,255),(x,y),r*.43)
    for i in range(3):
        pts=[]
        for j in range(24):
            a=phase*.28+i*2.09+j*.19
            rr=r*(1.02+.10*math.sin(a*3))
            pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
        _taper(layer,pts,(255,255,248,245),2.2*scale)
    for i in range(6):
        a=i*math.tau/6+phase*.19
        line(layer,(255,190,115,155),(x+math.cos(a)*r*1.1,y+math.sin(a)*r*1.1),(x+math.cos(a+.14)*r*1.5,y+math.sin(a+.14)*r*1.5),1.5*scale)


def _pillar(layer,x,y,phase,power=1):
    h=150*power;w=32*power
    if h<2:return
    for i in range(9):
        t=phase*.26+i*1.7; xx=x+(i-4)*w*.24;top=y-h*(.72+.23*math.sin(t))
        pts=[(xx-w*.48,y),(xx-w*.37,y-h*.4),(xx+math.sin(t)*w*.35,top),(xx+w*.24,top+h*.17),(xx+w*.46,y)]
        pygame.draw.polygon(layer,(255,37,26,165),[(round(a),round(b)) for a,b in pts])
        pts2=[(xx-w*.23,y),(xx-w*.17,y-h*.48),(xx+math.sin(t)*w*.14,top+h*.18),(xx+w*.18,y-h*.3),(xx+w*.25,y)]
        pygame.draw.polygon(layer,(255,169,35,225),[(round(a),round(b)) for a,b in pts2])
        line(layer,(255,245,180,235),(xx,y-2),(xx+math.sin(t)*w*.1,top+h*.26),max(1,w*.17))
    ellipse(layer,(255,83,25,200),(x,y),w*1.3,8,3)


def frame(data, slot, u, running=False, orb_offset=56):
    import sprites
    mv=data.moves[slot];p=animation(slot,u,mv)
    style=p['n1_style']; phase=p['n1_phase']; power=p['n1_power']; active=p['n1_active']
    cw=sprites.clip_canvas_width(data.rig); H=sprites.CH; G=sprites.GY; C=cw//2
    out=pygame.Surface((cw,H),pygame.SRCALPHA)
    pose=sprites.full(p);J=sprites.skeleton(pose);B=data.rig.get('scale',.84)
    dy=G-sprites._extent(J)*B if p.get('ground',True) else G-36
    hf=J['hf'];hip=J['hip'];head=J['head']
    hx=C+hf[0]*B;hy=dy+hf[1]*B;hipx=C+hip[0]*B;hipy=dy+hip[1]*B
    behind=pygame.Surface(out.get_size(),pygame.SRCALPHA)
    front=pygame.Surface(out.get_size(),pygame.SRCALPHA)
    q=max(0.,min(1.,3*u-1))
    if style=='frenzy':
        if .035<u<.21:
            _blast(front,hx+1,hy-2,.18+.48*smooth(u/.18),u*150)
            if .11<u<.18:circle(front,(255,255,255,125),(hx,hy),12+50*(u-.11)/.07,1)
        elif .21<=u<1/3:
            wind(behind,hipx-12,G-18,(u-.21)/.123,1.35)
            _blast(front,hx+8,hy-4,.64,u*100)
        elif active:
            _blast(front,C+orb_offset,G-38,1.12,phase,True)
            if q<.25:wind(behind,hipx-14,G-18,q*4,1.25)
        elif u<.84:
            t=(u-2/3)/(.84-2/3)
            _blast(front,C+orb_offset+min(44,t*44),G-38-t*12,max(.02,1.0-t),phase+t*20)
            wind(behind,C+orb_offset,G-22,t,1.1)
    elif style=='pillar':
        if .1<u<1/3:_blast(front,hx,hy,.4+power*.35,u*90)
        if active:_pillar(front,C+orb_offset,G-3,phase,min(1.,q*8+.2,(1-q)*7+.2))
    elif style in ('blast','howl'):
        if .1<u<1/3:_blast(front,hx+7,hy-4,.25+power*.42,u*90)
        elif active:
            if style=='howl':
                for i in range(3):
                    rr=9+(q*60+i*19)%68
                    ellipse(front,(255,250,237,155),(hx+12+rr*.75,hy),rr*.42,rr*.7,3)
                wind(behind,hx+5,hy+6,q,1.2)
            else:_blast(front,hx+16+q*32,hy-4,.7+power*.3,phase,True)
    elif active:
        if style in ('claw','kick'):
            if style=='kick':
                toe=J['toef'];hx=C+toe[0]*B;hy=dy+toe[1]*B
            _claw_slashes(front,hx+4,hy,1.0+power*.15,phase)
        if style=='pounce':
            wind(behind,hipx-8,hipy+10,q,1.3)
            _claw_slashes(front,hx+7,hy,1.2,phase)
    if running and style in ('pounce','frenzy'):
        for i in range(5):
            x=hipx-17-i*12;y=G-3-i%2*3
            ellipse(behind,(191,161,132,90-i*12),(x,y),8+i*2,3+i*.5)
    out.blit(behind,(0,0))
    out.blit(sprites.render_pose(data.rig,pose,canvas=(cw,H),anchor=(C,G)),(0,0))
    out.blit(front,(0,0))
    return out

def backdrop_frame(s,u,phase):
    w,h=s.get_size()
    alpha=round(205*smooth(min(1,u*18,max(0.,(.26-u)*16))))
    if not alpha:
        return
    layer=pygame.Surface((w,h),pygame.SRCALPHA)
    layer.fill((10,2,2, alpha))
    for i in range(18):
        y=(i*23)%h
        x=(i*87-int(phase*18))%(w+180)-120
        line(layer,(120,12,12,round(alpha*.72)),(x,y),(x+120+i%4*55,y),1+i%2)
        line(layer,(255,52,24,round(alpha*.36)),(x,y+2),(x+90+i%4*45,y+2),1)
    for i in range(5):
        circle(layer,(255,44,30,round(alpha*(.18-i*.02))),(w*0.5,h*0.5), 60+i*26, 2)
    s.blit(layer,(0,0))


def backdrop(s,fighters,cam):
    from player import phase_u
    for f in fighters:
        if f.data.id=='naruto_one_tail' and f.state=='attack' and f.move:
            st=spec(f.move.slot)[1]
            if st in ('frenzy','howl','pillar'):
                backdrop_frame(s, phase_u(f.move,f.move_f), f.move_f)
                break


def impact(s,x,y,age,life,heavy,direction,style='claw',final=False):
    q=min(1,age/max(.001,life));a=round(255*(1-q));layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if style=='frenzy' and not final:
        # Small pulse sparks preserve the visible chakra sphere and avoid 56 giant flashes.
        for i in range(5):
            ang=i*math.tau/5+age*19
            r=7+q*15
            line(layer,(255,226,191,a),(x+math.cos(ang)*r*.55,y+math.sin(ang)*r*.55),(x+math.cos(ang)*r,y+math.sin(ang)*r),1)
    else:
        r=(36 if final else 22)*(1+q*.48)
        if style in ('blast','pillar','frenzy'):
            circle(layer,(255,52,22,round(a*.28)),(x,y),r*1.28)
            circle(layer,(255,141,55,round(a*.58)),(x,y),r*.75)
        pts=[]
        for i in range(20):
            ang=i*math.tau/20+q*.23;rr=r*(.22 if i%2 else .75+.25*math.sin(i*4.3)**2)
            pts.append((round(x+math.cos(ang)*rr),round(y+math.sin(ang)*rr)))
        pygame.draw.polygon(layer,(255,255,250,a),pts)
        for i in range(8):
            ang=i*math.tau/8+.25;rr=r*(1.1+q*.6)
            line(layer,(255,246,222,a),(x+math.cos(ang)*r*.35,y+math.sin(ang)*r*.35),(x+math.cos(ang)*rr,y+math.sin(ang)*rr),1)
        if final:circle(layer,(255,255,255,round(a*.8)),(x,y),r*(.8+q),2)
    s.blit(layer,(0,0))

def charge(s,f,cam,t):
    if f.data.id!='naruto_one_tail' or not getattr(f,'ki_charging',False):
        return
    from settings import GROUND_Y
    x=f.x-cam; y=GROUND_Y-f.alt
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    for i in range(14):
        a=t*6+i*0.46
        xx=x+math.cos(a)*(18+i%3*6)
        yy=y-6-(i*9+t*95)%68
        pygame.draw.polygon(layer,(255,66,34,120),[(round(xx-5),round(yy+14)),(round(xx+7),round(yy+3)),(round(xx+2),round(yy-13)),(round(xx-3),round(yy-2))])
        line(layer,(255,220,160,180),(xx,yy+5),(xx+2,yy-8),2)
    for i in range(4):
        ellipse(layer,(255,140,70,150-i*24),(x,y-2),28+i*10,5+i*2,2)
    s.blit(layer,(0,0))

"""Light-only arcade effects. Shapes, spirit assists and abstract flash transitions."""
import math,pygame
from renders.sakura_render import line,poly,circle,ellipse
from renders.kira_assists import draw as support
from renders.meliodas_render import arc
from renders.ryuk_sprite import draw_ryuk

def star(s,x,y,t,r=17,c=(255,192,100)):
    q=1+.17*math.sin(t*.8)
    for f,col in ((1,c),(.58,(255,235,193)),(.24,(255,255,248))):
        pts=[]
        for i in range(16):
            a=i*math.pi/8+t*.08;rr=r*q*f*(1 if i%2==0 else .22)
            pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
        poly(s,col,pts)

def sweep(s,x,y,w,h,t,d):
    # Narrow blue-white curved trail, not an energy orb.
    u=(t%18)/18;rx=max(8,w*.4);ry=max(8,h*.43);a=-2.1+u*1.3
    if d<0:a=math.pi-a-1.7
    for j,col in enumerate(((48,81,158),(86,159,235),(185,231,255),(252,253,255))):
        arc(s,x,y,rx-j*2,ry-j*2,a,a+1.75,col,max(1,7-j*2))
    for i in range(4):
        xx=x+d*(rx*.22+i*6);yy=y-ry*.36+i*6
        line(s,(159,218,251),(xx-d*14,yy-6),(xx,yy),1)

def effect(s,k,x,y,w,h,t,d=1):
    t=max(0,t);d=1 if d>=0 else -1
    from kira_assist_timing import progress, active_window, LIFE
    if k=='car':
        # The simulation supplies world position; the larger sprite is grounded.
        scale=w/102
        support(s,'car',x,y+h/2,t,d,scale)
        for i in range(5):
            xx=x-d*(w*.52+i*10+(t%4)*2);yy=y+h/2-5-i*2
            line(s,(172,188,202),(xx-d*14,yy),(xx,yy),1+i%2)
        return
    if k in ('misa','rem','police'):
        life=LIFE[k];enter=progress(t,0,16);leave=progress(t,life-14,life)
        a=round(255*min(1,t/7,max(0,(life-t)/9)))
        layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        feet=y+48
        if k=='police':
            for i in range(3):
                xx=x-d*(w*.34+32+i*25+55*(1-enter)+45*leave)
                support(layer,'police',xx,feet,t,d,.92)
            if active_window(k,t)>=0:
                star(layer,x,y,t,16,(255,210,119))
        elif k=='misa':
            xx=x-d*(40+72*(1-enter)+55*leave)
            support(layer,'misa',xx,feet,t,d,1)
            cx=xx+d*17;cy=feet-102;r=13
            if 12<=t<=52:
                circle(layer,(30,31,43),cx,cy,r+2);circle(layer,(232,224,204),cx,cy,r);circle(layer,(122,116,119),cx,cy,r,1)
                ang=t*.17;line(layer,(46,44,55),(cx,cy),(cx+math.sin(ang)*8,cy-math.cos(ang)*8),1);line(layer,(46,44,55),(cx,cy),(cx+4,cy+3),1)
            if active_window(k,t)>=0:star(layer,x,y,t,16,(248,195,122))
        else:
            xx=x-d*(25+44*(1-enter)+38*leave)
            support(layer,'rem',xx,feet-8-12*(1-enter)-10*leave,t,d,1)
            if active_window(k,t)>=0:
                for i in range(2):sweep(layer,x+d*12,y-i*4,w*.7,h*.6,t+i*4,d)
        layer.set_alpha(a);s.blit(layer,(0,0));return
    if k=='notebook':
        # A short paper/ink glyph travels with the arcade collision object.
        r=min(22,5+t*2);f=1+math.sin(t*.25)*.12
        for i in range(3):
            a=(t*.13+i*math.tau/3);xx=x+math.cos(a)*r;yy=y+math.sin(a)*r*.6
            poly(s,(224,223,210),[(xx-4,yy-5),(xx+4,yy-4),(xx+3,yy+5),(xx-4,yy+3)])
            line(s,(89,86,93),(xx-2,yy-2),(xx+2,yy-1),1)
        ellipse(s,(177,181,206),x,y,r*f,r*.58,1)
        return
    if k in ('dome','storm','finale'):
        # Single expanding white dome with warm edge, as in the reference flash.
        r=max(3,min(w*.5,h*.75)*(min(1,(t+3)/15)))
        yy=y+h*.28;fade=max(.2,min(1,(65-t)/14))
        layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        for f,col in ((1.1,(226,94,43,round(100*fade))),(1.0,(255,146,68,round(220*fade))),(.91,(255,241,218,round(250*fade))),(.79,(255,255,250,round(255*fade)))):
            rr=r*f;pts=[(x-rr,yy)]+[(x+rr*math.cos(math.pi-i*math.pi/32),yy-rr*.85*math.sin(math.pi-i*math.pi/32)) for i in range(33)]+[(x+rr,yy)]
            poly(layer,col,pts)
        s.blit(layer,(0,0))
        for i in range(8):
            a=math.pi*(i+1)/9;xx=x+math.cos(a)*r;zz=yy-math.sin(a)*r*.85
            line(s,(255,222,171),(xx,zz),(xx+math.cos(a)*12,zz-math.sin(a)*12),1)
        return
    if k=='orb':
        # Distinct descending spiritual streaks rather than colored spheres.
        for i in range(5):
            dx=(i-2)*w*.12;yy=y+math.sin(t*.16+i)*h*.25
            line(s,(78,118,181),(x+dx-d*16,yy-25),(x+dx,yy),5);line(s,(204,236,255),(x+dx-d*12,yy-21),(x+dx,yy),2)
        return
    if k=='ryuk':
        sweep(s,x,y,w,h,t,d);star(s,x+d*12,y,t,15);return
    if k=='crescent':sweep(s,x,y,w,h,t,d);return
    star(s,x,y,t,12)

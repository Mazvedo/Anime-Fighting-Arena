"""Original procedural visual effects for the Yamamoto kit."""
import math, pygame
from characters.yamamoto import spec
from renders.sakura_render import line,poly,circle,ellipse
from renders.zaraki_render import ribbon
from settings import GROUND_Y
RED=(239,53,26);ORANGE=(255,111,13);GOLD=(255,203,39);WHITE=(255,255,228)
def flame(s,x,y,w,h,t,opacity=255):
    """Layered fluid silhouettes, rising tongues and a white-hot center."""
    w=max(2,w);h=max(3,h)
    for c,f in ((RED,1.0),(ORANGE,.81),(GOLD,.59),(WHITE,.31)):
        pts=[(x-w*f*.5,y+3)]
        for j in range(21):
            q=j/20;xx=x+(q-.5)*w*f
            flicker=.28+.72*abs(math.sin(j*2.33+t*.19+f*2))
            height=h*f*(.35+.65*math.sin(math.pi*q)**.35)*flicker
            pts.append((xx+math.sin(q*8+t*.14)*w*.055,y-height))
        pts.append((x+w*f*.5,y+3));poly(s,(*c,opacity),pts)
def embers(s,x,y,w,h,t,n=24,alpha=230):
    for i in range(n):
        q=((i*37+t*3)%100)/100;xx=x+math.sin(i*3.8+q*2)*w*(.25+.35*q);yy=y-h*q
        rr=1+i%3;circle(s,(*(WHITE if i%4==0 else GOLD if i%2 else ORANGE),int(alpha*(1-q*.7))),xx,yy,rr)
def pillar(s,x,y,w,h,t):
    # Narrow ruby column from the reference, with saturated red halo and white center.
    for c,f,a in ((RED,1,90),(ORANGE,.73,125),((255,102,100),.45,195),(WHITE,.18,255)):
        ww=w*f*(.87+.12*math.sin(t*.18));poly(s,(*c,a),[(x-ww*.5,y),(x-ww*.46,y-h),(x+ww*.46,y-h),(x+ww*.5,y)])
    flame(s,x,y,w*1.6,h*.38,t,235);ellipse(s,(255,95,33,190),x,y,w*.8,8,3);embers(s,x,y,w,h,t,36)
def inferno(s,x,y,w,h,t):
    for j in range(9):
        xx=x+(j-4)*w/9;hh=h*(.7+.3*abs(math.sin(j*2+t*.07)));flame(s,xx,y,w/5,hh,t+j*7,245)
    for i in range(18):
        xx=x+(i-8.5)*w/18;v=(t*5+i*17)%75;poly(s,(87,49,27,215),[(xx-4,y-v),(xx+3,y-v-7),(xx+8,y-v+3)])
    ellipse(s,(255,191,44,205),x,y,w*.52,10,2);embers(s,x,y,w,h,t,55)
def specters(s,x,y,w,h,t,d):
    # Stylized spectral silhouettes, glowing eye dots, and rolling flames.
    for j in range(6):
        xx=x+d*(j-2.5)*w*.15;yy=y-5-10*math.sin(j*2+t*.09);rise=min(1,max(0,(t-j*3)/20));hh=h*(.72+.2*math.sin(j*3))*rise
        if hh<4:continue
        c=(242,132,38,190);head=yy-hh*.78
        ellipse(s,c,xx,head,hh*.12,hh*.16,2)
        for sign in (-1,1):circle(s,(255,245,186,230),xx+sign*hh*.043,head-hh*.02,2)
        line(s,c,(xx,head+hh*.13),(xx,yy-hh*.18),3)
        for k in range(4):ellipse(s,c,xx,head+hh*(.19+k*.08),hh*(.19-k*.014),hh*.065,1)
        for sign in (-1,1):
            line(s,c,(xx,head+hh*.19),(xx+sign*hh*.24,yy-hh*.35),2);line(s,c,(xx+sign*hh*.24,yy-hh*.35),(xx+sign*hh*.19,yy-hh*.15),2)
        flame(s,xx,yy,w*.19,h*.32,t+j*8,205)
    embers(s,x,y,w,h,t,35)
def effect(s,k,x,y,w,h,t,d=1):
    if k in ('pillar','inferno','specters'):
        # Projectile center corresponds to the affected region, bottom follows floor.
        base=y+min(55,h*.24)
        if k=='pillar':pillar(s,x,base,w,h,t)
        elif k=='inferno':inferno(s,x,base,w,h,t)
        else:specters(s,x,base,w,h,t,d)
    elif k in ('wave','charge'):
        for j in range(7):
            q=j/6;xx=x-d*w*(q-.2)*.7;yy=y+h*.23;flame(s,xx,yy,w*(.42-q*.21),h*(.85-q*.35),t+j*5)
        for c,f in ((ORANGE,1),(GOLD,.7),(WHITE,.33)):
            poly(s,c,[(x-d*w*.5*f,y+h*.12*f),(x-d*w*.15*f,y-h*.27*f),(x+d*w*.48*f,y),(x+d*w*.10*f,y+h*.23*f)])
        embers(s,x,y+h*.35,w,h,t)
    elif k in ('slam','burst','cinema'):
        for j in range(5):flame(s,x+(j-2)*w*.19,y+h*.33,w*.34,h*.75,t+j*8)
        embers(s,x,y+h*.35,w,h,t)
    else:
        # Curved sword trail from the same animation rig used by the character.
        ribbon(s,x,y,w*.46,h*.45,t,d)
        if k=='spin':ribbon(s,x,y,w*.39,h*.4,t+8,-d)
        embers(s,x,y+h*.24,w*.7,h*.75,t,14)
def projectile(s,p,cam,t):
    if not p.data.name.startswith('yamamoto_video:'):return False
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(l,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(l,(0,0));return True
def backdrop(s,fighters,cam):
    for f in fighters:
        if f.data.id!='yamamoto' or f.state!='attack' or not f.move:continue
        k=spec(f.move.slot)[1]
        if 'ult' not in f.move.slot or k not in ('pillar','inferno','specters'):continue
        t=f.move_f;w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA)
        a=round(110*max(0.0,min(1.0,t/12,(f.move.total-t)/14)))
        if a == 0:continue
        l.fill((37,9,3,a));s.blit(l,(0,0))
        l=pygame.Surface((w,h),pygame.SRCALPHA);embers(l,f.x-cam,GROUND_Y,w*.6,h*.8,t,32,a);s.blit(l,(0,0))
def fighter_fx(s,f,cam):
    if f.data.id!='yamamoto' or f.state!='attack' or not f.move:return
    k=spec(f.move.slot)[1];t=f.move_f
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if f.move.projectile:
        if t<f.move.startup and k in ('pillar','inferno','specters'):
            x=f.x-cam;y=GROUND_Y-f.alt;flame(l,x,y,55,80,t,190);embers(l,x,y,100,100,t,18)
    elif k not in ('kick','punch') and f.move.startup<=t<f.move.startup+f.move.active+4:
        effect(l,k,f.x-cam+f.facing*40,GROUND_Y-f.alt-(24 if k=='low' else 52),112,85,t,f.facing)
    s.blit(l,(0,0))
def intro_fx(s,x,y,u,d):
    # Small fire beside the lowered blade; no opponent's effects are copied.
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA);t=round(u*168);embers(l,x+d*82,y-10,42,72,t,15,170);s.blit(l,(0,0))

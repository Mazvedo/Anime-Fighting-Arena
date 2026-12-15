"""Grimmjow's Cero, Sonido, Pantera and cinematic effects."""
import math,pygame
from characters.grimmjow import spec,pose_at
from renders.sakura_render import line,poly,circle,ellipse,energy,dust,streak
from renders.byakuya_render import crescent
from settings import GROUND_Y
BLUE=(54,157,255);ICE=(220,252,255);DEEP=(22,59,190);RED=(255,35,65)

def aura(s,x,y,r,t):
    for j in range(13):
        a=j*math.tau/13; rr=r*(.8+.15*math.sin(j+t*.26));dx=math.cos(a);dy=math.sin(a)
        poly(s,(35,123,255,150),[(x+dx*r*.55-dy*8,y+dy*r*.55+dx*8),(x+dx*rr,y+dy*rr-18),(x+dx*r*.55+dy*8,y+dy*r*.55-dx*8)])
    ellipse(s,(79,180,255,200),x,y+r*.7,r*.8,r*.18,3)
    for j in range(16):
        a=j*2.39+t*.1;rr=r*(.5+((j*13+t*2)%50)/80);circle(s,ICE,x+math.cos(a)*rr,y+math.sin(a)*rr,1+j%2)

def slash(s,x,y,r,t,d=1,n=3):
    for j in range(n):
        a=-1.3+j*.65+math.sin(t*.19)*.15; dx,dy=math.cos(a)*d,math.sin(a);nx,ny=-dy,dx
        pts=[(x-dx*r*.45+nx*5,y-dy*r*.45+ny*5),(x+dx*r*.95+nx*14,y+dy*r*.95+ny*14),(x+dx*r*1.2,y+dy*r*1.2),(x+dx*r*.8-nx*6,y+dy*r*.8-ny*6),(x-dx*r*.45-nx*3,y-dy*r*.45-ny*3)]
        poly(s,DEEP,pts);line(s,BLUE,pts[0],pts[2],6);line(s,ICE,pts[0],pts[2],2)

def beam(s,x,y,w,h,t,d,col):
    # Wide continuous cone, layered edges and bright center, no lightning zigzags.
    r=h*.47;start=x-d*w*.65;end=x+d*w*.95
    for m,c in ((1.17,(*col,100)),(1, col),(.75,(115,207,255) if col==BLUE else (255,119,132)),(.48,(236,253,255))):
        poly(s,c,[(start,y-r*.38*m),(end,y-r*m),(end,y+r*m),(start,y+r*.38*m)])
    for j in range(14):
        yy=y+(j-6.5)*r*.12;xx=start+d*((j*23+t*19)%max(1,w));line(s,ICE,(xx,yy),(xx+d*w*.32,yy),1+j%2)
    circle(s,col,start,y,r*.55);circle(s,ICE,start,y,r*.30)

def effect(s,k,x,y,w,h,t,d=1):
    r=min(w,h)*.48
    if k=='bala':
        energy(s,x,y,r*.58,t);streak(s,x-d*r*.3,y,t,False,.7)
    elif k in ('red','blue'):beam(s,x,y,w,h,t,d,RED if k=='red' else BLUE)
    elif k=='burst':
        aura(s,x,y,r,t)
        for j in range(16):
            a=j*math.tau/16+t*.06;line(s,ICE,(x+math.cos(a)*r*.25,y+math.sin(a)*r*.25),(x+math.cos(a)*r*1.1,y+math.sin(a)*r*1.1),2)
        circle(s,ICE,x,y,r*.25)
    elif k=='ground':
        dust(s,x,y+h*.3,r*1.3,t)
        for j in range(12):
            a=j*2.399;px=x+math.cos(a)*r*(.4+(t%20)/25);py=y+h*.2-abs(math.sin(a))*r*((t%20)/20);poly(s,(120,98,81),[(px-6,py),(px,py-8),(px+6,py-3),(px+3,py+5)])
        ellipse(s,ICE,x,y+h*.3,r*1.4,r*.28,3)
    elif k in ('claw','cinema'):
        slash(s,x,y,r,t,d,5);aura(s,x,y,r*.85,t)
        if k=='cinema' and t>130:beam(s,x,y,w,h,t,d,BLUE)
    else:slash(s,x,y,r,t,d)

def frame(data,slot,u):
    import sprites
    m=data.moves[slot];k=spec(slot)[1];p=pose_at(slot,u,m);cw=sprites.clip_canvas_width(data.rig);g=sprites.GY;t=u*m.total;c=cw//2
    body=sprites.render_pose(data.rig,p,canvas=(cw,sprites.CH),anchor=(c,g));out=pygame.Surface(body.get_size(),pygame.SRCALPHA)
    if k in ('dash','rush','cinema') and .12<u<.80:
        for j in range(4,0,-1):ghost=body.copy();ghost.set_alpha(18+j*12);out.blit(ghost,(-j*16,0))
        streak(out,c,g-45,t,False,1.2)
    if k in ('red','blue','burst','claw','cinema') and .09<u<.93:aura(out,c,g-47,48+12*math.sin(u*math.pi),t)
    out.blit(body,(0,0))
    if .30<u<.68:
        if k in ('slash','reverse','rise','drop','rush','dash','claw','cinema'):slash(out,c+27,g-48,44,t,1,5 if p.get('grimm_pantera') else 2)
        if k in ('bala','red','blue'):energy(out,c+28,g-55,11 if k=='bala' else 17,t,k=='red')
        if k in ('punch','kick'):streak(out,c+30,g-45,t,False,.45)
    return out

def projectile(s,p,cam,t):
    if not p.data.name.startswith('grimmjow_video:'):return False
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA);k=p.data.name.split(':')[1]
    if k=='blue':
        w,h=s.get_size();ox=p.owner.x-cam;oy=GROUND_Y-p.owner.alt-44;d=p.facing;length=max(w*.8,abs(p.x-p.owner.x)+w*.25);beam(l,ox+d*length*.40,oy,length*.66,h*.48,p.age,d,BLUE)
    else:effect(l,k,p.x-cam,p.y,*p.data.size,p.age,p.facing)
    s.blit(l,(0,0));return True

def backdrop(s,fighters,cam):
    for f in fighters:
        if f.data.id!='grimmjow' or f.state!='attack' or not f.move:continue
        k=spec(f.move.slot)[1]
        if k not in ('blue','cinema','burst'):continue
        w,h=s.get_size();t=f.move_f;u=t/max(1,f.move.total);l=pygame.Surface((w,h),pygame.SRCALPHA)
        if k=='cinema' and .17<u<.90:
            # Original procedural arena inspired by the video's red pillars and blue sky.
            for yy in range(h):
                q=yy/max(1,h-1);line(l,(round(24+100*q),round(83+103*q),round(196+45*q),255),(0,yy),(w,yy),1)
            for j in range(7):
                x=(j+.5)*w/7;top=h*(.12+.12*(j%3));poly(l,(105,10,22),[(x-17,top),(x+12,top-10),(x+25,h*.82),(x-35,h*.82)]);poly(l,(221,36,42),[(x-12,top),(x+4,top-5),(x+8,h*.82),(x-27,h*.82)])
            poly(l,(219,210,196),[(0,h*.75),(w,h*.72),(w,h),(0,h)])
            for j in range(17):ellipse(l,(241,232,216),j*w/16,h*.82+(j%3)*9,38,9)
        else:
            l.fill((9,20,80,140))
            for yy in (h*.09,h*.91):
                line(l,BLUE,(0,yy),(w,yy),7);line(l,ICE,(0,yy),(w,yy),2)
        s.blit(l,(0,0));break

"""Haikyuu arcade effects: opaque volleyball, white swooshes, blue/red prep rings."""
import math,pygame
from functools import lru_cache
from settings import GROUND_Y
from renders.hinata_shoyo_sprite import volleyball

def line(s,c,a,b,w=1):pygame.draw.line(s,c,tuple(map(round,a)),tuple(map(round,b)),max(1,round(w)))
def ellipse(s,c,x,y,rx,ry,w=1):pygame.draw.ellipse(s,c,(round(x-rx),round(y-ry),max(1,round(2*rx)),max(1,round(2*ry))),max(1,round(w)))
def burst(s,x,y,r,t,c=(255,246,205)):
    p=[]
    for j in range(24):
        a=j*math.tau/24+t*.12;rr=r*(.25 if j%2 else .7+.3*math.sin(j*2.7)**2);p.append((round(x+math.cos(a)*rr),round(y+math.sin(a)*rr)))
    pygame.draw.polygon(s,c,p)
    pygame.draw.circle(s,(255,255,255),(round(x),round(y)),max(2,round(r*.22)))
def wind(s,x,y,d,t,r=32):
    # White tapered swooshes with offset highlights, not a glowing ball.
    for j in range(3):
        pts=[];other=[]
        for i in range(21):
            u=i/20;xx=x+d*(u-.55)*r*2;yy=y+(j-1)*10-math.sin(u*math.pi)*r*.34+math.sin(t*.23+j)*4;w=4*math.sin(u*math.pi);pts.append((round(xx),round(yy-w)));other.append((round(xx),round(yy+w)))
        pygame.draw.polygon(s,(213,241,238,170),pts+other[::-1]);pygame.draw.lines(s,(255,255,255,240),False,pts,1)
def effect(s,k,x,y,age,d=1,life=60,hit=False):
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if k in ('block','barrage','decoy'):
        if k=='block':
            for i in range(3):ellipse(l,(211,245,255,190),x,y,18+i*13,40+i*7,2)
            wind(l,x,y,d,age,34)
        else:
            xx=x+math.sin(age*.55)*35;yy=y+math.cos(age*.42)*22;wind(l,xx,yy,d,age,46)
            if age%6<3:burst(l,xx,yy,22,age)
        if k=='barrage':volleyball(l,(x+math.sin(age*.55)*35,y+math.cos(age*.42)*22),7,age*.4)
    else:
        # Small ball and a trailing white motion streak; separate impact flash.
        if not hit:
            for j in range(3):line(l,(238,251,255,175-j*35),(x-d*(15+j*9),y+(j-1)*3),(x-d*8,y+(j-1)*3),2-j*.5)
        else:burst(l,x,y,22,age);ellipse(l,(255,224,92,210),x,y+26,30,7,2)
        volleyball(l,(x,y),7 if k=='set' else 8,age*.38*d)
    s.blit(l,(0,0))
def projectile(s,p,cam,t):
    if not p.data.name.startswith('haikyuu:'):return False
    effect(s,p.data.name.split(':')[1],p.x-cam,p.y,p.age,p.facing,p.data.lifetime,0<=p.age-p.last_hit_age<5);return True

def fighter_fx(s,f,cam):
    if f.data.id!='hinata_shoyo' or f.state!='attack' or not f.move:return
    from characters.hinata_shoyo import spec
    _,k,_=spec(f.move.slot);x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=f.move_f;m=f.move
    if not 0<=t<m.total:return
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if t<m.startup and (m.projectile and ('ult' in m.slot or k in ('quick','freak'))):
        q=t/max(1,m.startup);c=(255,73,64) if k=='barrage' else (105,145,255)
        for j in range(3):ellipse(l,(*c,185-j*32),x,y-43,18+q*17+j*4,23+q*15+j*4,2)
        line(l,(244,251,255,190),(x-35,y-44),(x+35,y-44),1)
    if k=='barrage' and t>=m.startup:
        pulse=.5+.5*math.sin(t*.28);ellipse(l,(255,42,48,210),x,y-43,26+pulse*5,36+pulse*4,4);ellipse(l,(255,135,108,200),x,y-43,30+pulse*6,40+pulse*5,2)
    if k in ('dash','rush','dive','quick','freak','spike') and (t<m.startup or m.startup<=t<m.startup+m.active+8):
        wind(l,x-d*13,y-13 if k=='dive' else y-30,d,t,34)
        for j in range(3):ellipse(l,(235,251,245,145-j*30),x-d*(17+j*8),y-4,11-j*2,3,1)
    if not m.projectile and m.startup<=t<m.startup+m.active:burst(l,x+d*27,y-36,13,t)
    s.blit(l,(0,0))

@lru_cache(maxsize=2)
def karasuno_banner(w):
    from characters import load_character
    import sprites
    from renders.hinata_shoyo_sprite import draw_kageyama
    # Original game art, not an imported still from the video.
    layer=pygame.Surface((w,150),pygame.SRCALPHA);layer.fill((135,65,43,255))
    for i in range(0,w,14):line(layer,(181,98,62,150),(i,0),(i-75,150),5)
    data=load_character('hinata_shoyo');p=sprites.full(data.poses['idle'][0]);p.update(arm_f=(35,145),arm_b=(-15,50))
    ss=2;im=sprites.render_pose(data.rig,p,scale=ss,canvas=(100,140),anchor=(50,130));layer.blit(im,(round(w*.43-100),-54))
    im=pygame.Surface((200,280),pygame.SRCALPHA);draw_kageyama(im,(50,130),ss,'set',0);layer.blit(im,(round(w*.60-100),-42));return layer

def backdrop(s,fighters,cam):
    for f in fighters:
        if f.data.id!='hinata_shoyo' or f.state!='attack' or not f.move or 'ult' not in f.move.slot:continue
        t=f.move_f;m=f.move;fade=max(0,min(1,t/8,(m.startup+16-t)/8));
        if m.slot=='hv_ult' and m.startup-8<=t<m.startup+44:
            banner=karasuno_banner(s.get_width()).copy();banner.set_alpha(round(255*max(0,min(1,(t-m.startup+8)/5,(m.startup+44-t)/8))));s.blit(banner,(0,65));break
        if fade<=0:continue
        l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((7,12,16,round(170*fade)));s.blit(l,(0,0));break

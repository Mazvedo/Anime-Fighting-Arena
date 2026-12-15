"""Effects and frame timing for Baki, scoped to his character only."""
import math
import pygame
from functools import lru_cache
from settings import GROUND_Y
from characters.baki import RUSHES

def active(f):
    return f.data.id=='baki' and f.state=='attack' and f.move is not None

def attack_frame(f,bank):
    import sprites
    if not active(f):return None
    m=f.move
    if m.rehit<=0:return None
    if not m.startup<=f.move_f<m.startup+m.active:return None
    seq=f.data.poses[m.slot];idx=(f.move_f-m.startup)//m.rehit
    last=f.move_f+m.rehit>=m.startup+m.active
    pose=seq[-2] if last else seq[1+idx%(len(seq)-2)]
    if not hasattr(bank,'_temp_cache'):bank._temp_cache={}
    key=('baki',m.slot,idx%(len(seq)-2),last,f.facing)
    if key not in bank._temp_cache:
        cw=f.data.rig.get('canvas_w',sprites.CW)
        frame=sprites.render_pose(f.data.rig,sprites.full(pose),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        if f.facing<0:frame=pygame.transform.flip(frame,True,False)
        bank._temp_cache[key]=frame
    return bank._temp_cache[key]

@lru_cache(maxsize=2)
def arc_portrait(facing):
    # A large pixel-art cut-in drawn from the character's own rig.
    import sprites
    from characters.baki import build,POSE
    raw=sprites.render_pose(build().rig,sprites.full(POSE['guard']),scale=3)
    rect=raw.get_bounding_rect()
    cropped=raw.subsurface(rect).copy()
    if facing<0:cropped=pygame.transform.flip(cropped,True,False)
    cropped.set_alpha(175)
    return cropped

def backdrop(surf,fighters):
    for f in fighters:
        if not active(f) or f.move.slot not in ('ult','f_sk','cr_ult','sp_ult','il_ult','air_sp_ult','air_il_ult'):continue
        m=f.move; t=f.move_f
        if t>=m.startup+m.active:continue
        w,h=surf.get_size();layer=pygame.Surface((w,h),pygame.SRCALPHA)
        if m.slot in ('sp_ult','il_ult','air_sp_ult','air_il_ult'):
            layer.fill((40,0,8,112 if t<m.startup else 62))
            for j in range(10):
                y=(j*37+t*2)%h;x=(j*109+t*15)%w
                pygame.draw.line(layer,(255,34,45,135),(x,y),(x+90+(j%3)*50,y),1+j%2)
        else:
            if t>=m.startup+6:continue
            layer.fill((0,0,0,145))
        surf.blit(layer,(0,0))
        if m.slot in ('sp_ult','il_ult','air_sp_ult','air_il_ult') and t<m.startup:
            portrait=arc_portrait(f.facing)
            surf.blit(portrait,(5 if f.facing>0 else w-portrait.get_width()-5,max(8,h-portrait.get_height())))

def triceratops(surf,x,y,d,frame):
    # Graphic silhouette of the imagined animal, behind the fighter.
    layer=pygame.Surface((300,190),pygame.SRCALPHA)
    def poly(points,c):pygame.draw.polygon(layer,c,points)
    def ell(rect,c):pygame.draw.ellipse(layer,c,rect)
    ell((49,61,176,88),(117,117,103,194));ell((83,67,116,59),(169,166,148,184))
    poly([(57,91),(3,122),(64,111)],(119,119,105,190))
    for a in (77,112,181,206):
        poly([(a,116),(a+17,120),(a+12,177),(a-3,177)],(108,111,100,192))
    poly([(170,78),(162,32),(186,6),(217,9),(246,32),(253,69),(231,100),(189,104)],(94,98,91,220))
    poly([(180,73),(174,35),(192,17),(216,20),(234,40),(238,65),(218,88)],(154,153,140,200))
    ell((218,61,57,47),(151,150,132,218))
    poly([(230,69),(262,35),(242,79)],(225,221,199,235));poly([(218,56),(235,20),(231,68)],(220,219,200,228));poly([(263,84),(291,74),(269,97)],(233,230,208,235))
    pygame.draw.circle(layer,(45,39,33,235),(250,77),3)
    if d<0:layer=pygame.transform.flip(layer,True,False)
    surf.blit(layer,(int(x-150-d*38),int(y-179)))

def fighter_layer(surf,f,frame,cam,gy):
    if f.data.id!='baki':return False
    x=int(f.x-cam);y=int(GROUND_Y-f.alt);d=f.facing
    if active(f):
        m=f.move;t=f.move_f
        if m.slot=='cr_sk' and m.startup<=t<m.startup+m.active:
            for j in range(10):
                xx=x+(j*19+t*2)%66-33;yy=y-3-(j*11+t*3)%23
                pygame.draw.ellipse(surf,(255,243,219),(xx-5,yy-3,10,6))
                pygame.draw.line(surf,(227,67,43),(xx,y-8),(xx-3,y-16-(t+j*7)%20),1)
        if m.slot=='f_sk' and 3<=t<m.startup+5:
            triceratops(surf,x,y,d,t)
            pygame.draw.line(surf,(246,44,45),(x-d*38,y-44),(x+d*62,y-44),4)
        if m.slot in ('sp','f_sp','cr_sp','f_sk','f_ult','sk_ult','sp_ult','il_ult') and t<m.startup+m.active:
            for j in range(5):
                xx=x-d*(18+j*12+(t+j*5)%13);yy=y-4-(j%3)*4
                pygame.draw.ellipse(surf,(244,229,208),(xx-7,yy-4,15+j*2,5+j%3))
        if m.rehit>0 and m.slot in ('f_ult','sk_ult','sp_ult','il_ult','air_sk_ult','air_sp_ult','air_il_ult') and m.startup<=t<m.startup+m.active:
            # Solid extra fists, a distinct outline and warm streaks, not transparent sprites.
            for j in range(4):
                yy=y-34-(j*13+t*3)%49;xx=x+d*(32+(j*17+t*7)%56)
                pygame.draw.line(surf,(101,48,39),(xx-d*27,yy),(xx,yy),8)
                pygame.draw.line(surf,(220,156,111),(xx-d*24,yy),(xx,yy),6)
                pygame.draw.circle(surf,(57,32,27),(xx,yy),6);pygame.draw.circle(surf,(236,174,126),(xx,yy),5)
                pygame.draw.line(surf,(255,222,164),(xx-d*32,yy-5),(xx-d*6,yy-5),2)
    surf.blit(frame,(x-frame.get_width()//2,y-gy))
    return True

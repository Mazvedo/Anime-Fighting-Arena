"""Base Luffy's red cinematic wash and charge aura, drawn by the game."""
import math
from settings import GROUND_Y

def backdrop(surf,fighters):
    import pygame
    f=next((f for f in fighters if f.data.rig.get('luffy_base_rework') and f.state=='attack' and f.move and f.move.slot in ('sp_ult','sk_ult')),None)
    if f is None:return
    w,h=surf.get_size();t=f.move_f;m=f.move
    power=min(1.,(t+1)/8,max(0.,(m.total-t)/12))
    layer=pygame.Surface((w,h),pygame.SRCALPHA);layer.fill((35,0,0,int(183*power)))
    for i in range(14):
        y=(i*39+int(t*2.5))%h
        pygame.draw.line(layer,(255,22,15,int((38+i%3*16)*power)),(0,y),(w,y),1+(i%3==0))
    for i in range(5):
        y=round(h*(.78+i*.048));pygame.draw.line(layer,(255,16,9,int(65*power)),(0,y),(w,y),2)
    if t<10:
        layer.fill((160,0,15,int(110*power)),special_flags=pygame.BLEND_RGBA_ADD)
    if m.slot=='sk_ult' and t>=m.total-m.recovery and t<m.total-m.recovery+5:
        layer.fill((255,245,225,round(145*(1-(t-(m.total-m.recovery))/5))))
    surf.blit(layer,(0,0))

def aura(surf,f,cam,tick):
    import pygame
    charging=getattr(f,'ki_charging',False)
    super_start=f.state=='attack' and f.move and f.move.slot in ('sp_ult','sk_ult') and f.move_f<f.move.startup
    if not (charging or super_start):return
    x=round(f.x-cam);y=round(GROUND_Y-f.alt);t=tick*.16 if charging else f.move_f*.23
    layer=pygame.Surface(surf.get_size(),pygame.SRCALPHA);d=pygame.draw
    for j in range(3):
        width=27-j*6;height=99-j*16
        pts=[(x-width,y-2)]
        for i in range(9):
            z=i/8;pts.append((round(x-width*(1-z*.75)+math.sin(t+i*2+j)*7),round(y-z*height)))
        for i in range(8,-1,-1):
            z=i/8;pts.append((round(x+width*(1-z*.72)+math.cos(t+i*2+j)*7),round(y-z*height)))
        pts.append((x+width,y-2));d.polygon(layer,((175,0,24,70),(237,14,33,95),(255,41,58,100))[j],pts)
    for i in range(12):
        q=(i*.17+t*.11)%1.;px=x+math.sin(i*3.1+t)*25*(1-q*.6);py=y-q*100
        d.line(layer,(255,110,120,180),(round(px),round(py)),(round(px+math.sin(i)*5),round(py-8)),1)
    d.ellipse(layer,(255,242,210,195),(x-31,y-6,62,12),2)
    if super_start:
        r=8+int(f.move_f*1.35);cy=y-48
        d.circle(layer,(255,35,48,190),(x,cy),r,2)
        d.circle(layer,(255,240,230,210),(x,cy),max(2,r-4),1)
        for i in range(8):
            a=i*math.tau/8+t*.25
            d.line(layer,(255,222,205,185),(round(x+math.cos(a)*r),round(cy+math.sin(a)*r)),(round(x+math.cos(a)*(r+13)),round(cy+math.sin(a)*(r+13))),2)
    surf.blit(layer,(0,0))


def impact(surf,x,y,u,direction,slot,final,seed):
    """Stardust-style layered angular flash, expanding pressure ring and warm debris.
    Spawned on a successful game hit, not on a timer at the attacker's hand.
    """
    import pygame, random
    d=pygame.draw; rnd=random.Random(seed); fx=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
    giant=slot=='sk_ult'; super_hit=slot in ('sk_ult','sp_ult');
    size=(76 if giant else 49 if super_hit else 35 if final else 25)*(1.18 if final else 1.)
    fade=max(0.,1.-u); alpha=int(255*min(1.,fade*2.5)); grow=.72+.65*u
    if not alpha:return
    def point(a,r):return (round(x+math.cos(a)*r*direction),round(y+math.sin(a)*r))
    if final or super_hit:
        rad=round(size*(.38+u*.75));d.ellipse(fx,(255,246,228,int(alpha*.56)),(round(x-rad*.68),round(y-rad),max(1,round(rad*1.36)),max(1,2*rad)),max(1,round(3*fade)))
    # Broad red spikes on the outside, amber spears inside, white core.
    for i in range(13 if super_hit else 9):
        a=i*math.tau/(13 if super_hit else 9)+rnd.uniform(-.16,.16);reach=size*grow*rnd.uniform(.52,1.12)
        d.polygon(fx,(224,20,19,alpha),[point(a-.28,size*.13),point(a,reach),point(a+.12,size*.26),point(a+.23,size*.10)])
        d.polygon(fx,(255,113,19,alpha),[point(a-.19,size*.08),point(a+.015,reach*.75),point(a+.14,size*.20)])
        d.polygon(fx,(255,225,100,alpha),[point(a-.12,2),point(a+.02,reach*.53),point(a+.10,size*.10)])
        if i%2==0:d.line(fx,(255,246,224,alpha),point(a,reach*.65+u*14),point(a,reach*.65+u*14+5),2)
    d.circle(fx,(255,255,239,alpha),(round(x),round(y)),max(2,round(size*.19*fade)))
    if final:
        for i in range(10):
            a=rnd.uniform(-math.pi,math.pi);rad=size*(.3+u*.85)*rnd.uniform(.6,1.2);px,py=point(a,rad)
            d.polygon(fx,(255,175,44,int(alpha*.9)),[(px,py),(px+direction*5,py-3),(px+direction*9,py+2)])
    surf.blit(fx,(0,0))

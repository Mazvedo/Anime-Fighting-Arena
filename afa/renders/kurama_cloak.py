"""One-tail chakra cloak. Composited around the original opaque Naruto sprite."""
import math
import pygame


def curve(points, n=5):
    """Catmull-Rom spline, including the width of the ribbon."""
    p=[points[0],*points,points[-1]]; out=[]
    for i in range(1,len(p)-2):
        a,b,c,d=p[i-1:i+3]
        for j in range(n):
            t=j/n; t2=t*t;t3=t2*t
            out.append(tuple(.5*((2*y)+(-x+z)*t+(2*x-5*y+4*z-w)*t2+(-x+3*y-3*z+w)*t3) for x,y,z,w in zip(a,b,c,d)))
    return out+[points[-1]]


def ribbon(layer, T, points, color, ratio=1):
    path=curve(points); left=[];right=[]
    for i,(x,y,r) in enumerate(path):
        a=path[max(0,i-1)];b=path[min(len(path)-1,i+1)]
        dx,dy=b[0]-a[0],b[1]-a[1]; length=max(.01,math.hypot(dx,dy)); r=max(0,r*ratio)
        nx,ny=-dy/length*r,dx/length*r
        left.append(T((x+nx,y+ny)));right.append(T((x-nx,y-ny)))
    pygame.draw.polygon(layer,color,left+right[::-1])


def dilate(mask, size, r):
    out=pygame.mask.Mask(size)
    for i in range(16):
        a=i*math.tau/16;out.draw(mask,(round(r*math.cos(a)),round(r*math.sin(a))))
    out.draw(mask,(0,0))
    return out


def cloak(body,pose,J,T,scale):
    size=body.get_size();out=pygame.Surface(size,pygame.SRCALPHA)
    hip=J['hip'];head=J['head']; wave=(float(pose.get('n1_tail',1))-1)*14
    phase=wave+float(pose.get('n1_phase',0))*.16
    def rel(p, points):return [(p[0]+x,p[1]+y,r) for x,y,r in points]
    tail=rel(hip,[(-5,2,5),(-17,-9,6),(-25,-24,6.5),(-33,-39+wave,7.2),(-44,-34+wave,8),(-53,-30+wave,6.5),(-63,-40+wave,5.4),(-67,-53+wave,3.1),(-63,-61+wave,0)])
    ears=[rel(head,[(-6,-8,5.2),(-10,-20,4.8),(-18,-27-wave*.25,3.8),(-28,-27-wave*.3,2.9),(-34,-21-wave*.3,0)]),rel(head,[(7,-8,4.4),(13,-20,4.2),(9,-31+wave*.2,3.3),(-1,-35+wave*.2,2.2),(-11,-34+wave*.2,0)])]
    mask=pygame.mask.from_surface(body,100)
    # Body-shaped aura, not a rectangle or a solid overlay. Mask dilation
    # follows every limb in every animation, even when the body changes pose.
    for radius,color in [(max(2,round(6*scale)),(255,24,42,40)),(max(1,round(3*scale)),(255,33,57,190)),(max(1,round(1.5*scale)),(255,119,39,213))]:
        expanded=dilate(mask,size,radius)
        out.blit(expanded.to_surface(setcolor=color,unsetcolor=(0,0,0,0)),(0,0))
    # Single continuous tail and two separate curled ears, all behind Naruto.
    energy=pygame.Surface(size,pygame.SRCALPHA)
    for path in [tail,*ears]:
        ribbon(energy,T,path,(255,20,49,215))
        ribbon(energy,T,path,(255,76,33,222),.67)
        ribbon(energy,T,path,(255,171,51,216),.37)
    out.blit(energy,(0,0))
    # Irregular flame tongues attached to the silhouette, like the video.
    wisps=pygame.Surface(size,pygame.SRCALPHA)
    for i,(key,dx,dy) in enumerate([('hip',-1,-1),('chest',-1,-1),('hf',1,-1),('hb',-1,-1),('kf',1,-1),('kb',-1,-1),('af',1,-1),('ab',-1,-1)]):
        x,y=J[key]; flick=math.sin(phase+i*1.8)*2.6
        path=[(x+dx*3,y,4),(x+dx*9,y-4,3.5),(x+dx*(12+flick),y-11,2),(x+dx*(9+flick),y-17-i%3*2,0)]
        ribbon(wisps,T,path,(255,28,57,185)); ribbon(wisps,T,path,(255,126,44,178),.52)
    out.blit(wisps,(0,0))
    out.blit(body,(0,0))
    # Low opacity tint: keep every original hair, face and costume pixel readable.
    tint=mask.to_surface(setcolor=(255,85,22,30),unsetcolor=(0,0,0,0))
    out.blit(tint,(0,0))
    # The classic head renderer already draws the red eye at its correct location.
    return out

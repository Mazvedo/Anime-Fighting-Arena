"""Arcade giant golden fists, diagonal impact and dust, no external art."""
import math, pygame
from renders.kaneki_fx import _poly, _line, _ring, _pt
from settings import GROUND_Y


def fist(s, cx, cy, dx, dy, size):
    length=max(1,math.hypot(dx,dy)); ux,uy=dx/length,dy/length; nx,ny=-uy,ux
    def p(a,b):return cx+(ux*a+nx*b)*size,cy+(uy*a+ny*b)*size
    def shape(coords,color):_poly(s,color,[p(*v) for v in coords])
    def stroke(coords,color,w=2):
        for a,b in zip(coords,coords[1:]):_line(s,color,p(*a),p(*b),w)
    outline=[(-2.7,-.43),(-.72,-.52),(-.35,-.77),(.26,-.87),(.65,-.71),(.79,-.39),(.84,-.09),(.82,.19),(.66,.5),(.27,.71),(-.16,.73),(-.58,.46),(-2.7,.38)]
    shape(outline,(89,42,107));shape([(-2.65,-.36),(-.64,-.44),(-.3,-.68),(.24,-.78),(.58,-.62),(.71,-.34),(.75,.04),(.69,.28),(.52,.45),(.25,.62),(-.15,.64),(-.57,.38),(-2.65,.3)],(244,174,75))
    shape([(-2.62,-.34),(-.66,-.44),(-.32,-.66),(.25,-.76),(.57,-.59),(.67,-.38),(.1,-.47),(-.35,-.35),(-.6,-.17),(-2.62,-.08)],(255,224,146))
    shape([(-2.62,.19),(-.56,.16),(-.28,.42),(.16,.55),(.47,.38),(.63,.16),(.65,.31),(.5,.5),(.24,.62),(-.15,.64),(-.57,.38),(-2.62,.3)],(181,99,49))
    # Separate the four curled fingers and the thumb with dark violet contour.
    for b in (-.43,-.13,.17):stroke([(.22,b-.05),(.54,b+.02),(.72,b+.06)],(108,48,100),2)
    stroke([(-.46,.37),(-.12,.12),(.19,.12),(.34,.3),(.24,.48),(-.05,.55)],(111,46,96),3)
    stroke([(-.4,-.55),(-.09,-.65),(.32,-.66)],(255,247,193),3)
    stroke([(-2.4,-.28),(-.75,-.28)],(255,240,176),3)


def barrage(s,p,cam):
    from renders.deku_new_fx import star, lightning
    x,y=p.x-cam,p.y;d=p.facing;t=p.age
    owner=p.owner;ox=owner.x-cam;oy=GROUND_Y-owner.alt-46
    W,H=s.get_width(),s.get_height()
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    # More aggressive full-screen speed lines, like the reference super move.
    for j in range(18):
        yy=(j*23+t*15)%H
        _line(l,(78,210,255,115),(0,yy),(W,yy),1+(j%3==0))
    # Giant fists now fan out across the whole screen, not just a tight cluster.
    lanes=[.10,.22,.34,.46,.58,.70,.82]
    anchors=[(-.06,-.16),(.10,-.08),(.26,-.03),(.44,.02),(.62,.06),(.80,.12),(.96,.18)]
    for i,u0 in enumerate(lanes):
        u=(t/11.0+u0)%1.0
        tx=W*(anchors[i][0]+u*(anchors[-1][0]-anchors[0][0]))
        ty=H*(.18+anchors[i][1]+u*(.56-anchors[i][1]))
        sx=ox-d*(110+i*26)
        sy=oy-92+i*16
        cx=sx+(tx-sx)*u
        cy=sy+(ty-sy)*u
        size=52+u*86+(i%2)*10
        fist(l,cx,cy,tx-sx,ty-sy,size)
    # Secondary diagonal barrage to fill blind spots and make the punches feel spread out.
    for j in range(5):
        u=(t/9.0+j/5.0+.18)%1.0
        tx=W*(.74+0.28*math.sin(j*1.7+t*.08))
        ty=H*(.12+u*.72)
        sx=ox-d*(70+j*18)
        sy=oy-24-j*20
        cx=sx+(tx-sx)*u
        cy=sy+(ty-sy)*u
        fist(l,cx,cy,tx-sx,ty-sy,46+u*66)
    for j in range(18):
        a=j*2.4+t*.16;rr=32+(t*7+j*23)%130;xx=x+math.cos(a)*rr;yy=GROUND_Y-8-abs(math.sin(a))*rr
        _poly(l,(133,119,105,230),[(xx-7,yy+7),(xx-12,yy-3),(xx+1,yy-12),(xx+10,yy-3),(xx+5,yy+7)])
        _line(l,(235,221,198),(xx-10,yy-3),(xx+1,yy-11),2)
    star(l,x,y,88+32*math.sin(t*.6)**2,t,(62,209,255));lightning(l,x,y,t,(70,216,255),122,8)
    for j in range(4):
        _ring(l,(191,248,255,170),x,GROUND_Y-4,34+j*32+(t%8)*4,6+j*4,t*.1,2)
    s.blit(l,(0,0))


def dust(s,x,t):
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);u=max(0,min(1,t/20))
    for j in range(24):
        xx=x+(j%9-4)*(20+u*15);yy=GROUND_Y-8-(j//9)*20-u*(30+j%5*8);r=17+j%5*6+u*18
        pygame.draw.circle(layer,(112+j%3*22,118+j%3*22,128+j%3*20,round(210*(1-u))),_pt((xx,yy)),round(r))
        pygame.draw.circle(layer,(208,215,224,round(190*(1-u))),_pt((xx-3,yy-4)),round(r*.7))
    s.blit(layer,(0,0))

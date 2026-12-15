"""Visual-only Gedo Mazo: articulated wooden silhouette, summoning and golden chakra."""
import math
import random
import pygame
from settings import GROUND_Y

DARK=(43,30,27)
BARK=(123,83,60)
MID=(167,116,83)
LIT=(203,151,109)

def is_gedo(p):
    return p.data.name.startswith('obito:statue:')

def _statue(s,x,base,facing,a):
    # Local coordinates: side-facing giant emerging from the earth.
    rise=min(1.0,(a+1)/20); rise=1-(1-rise)**3
    fade=min(1.,max(0.,(170-a)/10))
    base+=int((1-rise)*170)
    scale=.94
    q=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    def pt(v):return (round(x+v[0]*scale*facing),round(base+v[1]*scale))
    def shape(v,c,edge=True):
        pts=[pt(k) for k in v];pygame.draw.polygon(q,c,pts)
        if edge:pygame.draw.lines(q,DARK,True,pts,2)
    def line(v,c,w=2):pygame.draw.lines(q,c,False,[pt(k) for k in v],w)
    # Back and the long, irregular spinal protrusions.
    shape([(-145,5),(-151,-60),(-135,-121),(-103,-162),(-69,-171),(-31,-147),(-27,-57),(-48,5)],BARK)
    for px,py,tipx,tipy,sz in [(-143,-87,-172,-110,19),(-128,-126,-153,-157,20),(-100,-153,-112,-194,22),(-74,-160,-70,-204,17),(-43,-151,-33,-185,14)]:
        shape([(px-sz,py+13),(tipx,tipy),(px+sz,py+2),(px+8,py+23)],MID)
        shape([(px-sz+3,py+10),(tipx,tipy),(px+2,py+7)],LIT,False)
    # Torso, broad shoulder and the other arm behind it.
    shape([(-48,-151),(-13,-160),(28,-145),(54,-118),(68,-75),(75,-24),(83,-5),(68,3),(53,-13),(42,-54),(27,-101),(3,-113),(-11,-59),(-22,8),(-102,10),(-105,-64),(-86,-121)],MID)
    shape([(21,-137),(47,-113),(63,-68),(76,-14),(69,-4),(61,-20),(45,-63),(27,-106)],BARK,False)
    shape([(-102,-54),(-90,-119),(-53,-149),(-21,-149),(-5,-128),(-15,-86),(-26,-47),(-39,8),(-100,9)],LIT,False)
    shape([(-67,-133),(-27,-142),(-17,-125),(-24,-110),(-56,-108),(-80,-117)],(190,135,98),False)
    # Sculpted rib and abdominal folds, not flat horizontal stripes.
    for v in [[(-73,-106),(-57,-99),(-38,-98)], [(-79,-89),(-63,-81),(-44,-80)], [(-82,-72),(-65,-65),(-47,-65)], [(-83,-54),(-68,-47),(-52,-48)], [(-81,-36),(-66,-31),(-54,-33)]]:
        line(v,(88,55,43),3);line([(i,j+3) for i,j in v],(213,160,117),1)
    for v in [[(-32,-103),(-38,-78),(-35,-54),(-42,-30)], [(-98,-85),(-96,-49),(-100,-18)], [(-132,-62),(-137,-25),(-128,0)]]:line(v,(88,57,44),2)
    # Front arm rests on the ground; angular shoulder, elbow, wrist and fingers.
    shape([(-80,-141),(-61,-127),(-65,-107),(-89,-81),(-104,-58),(-103,-31),(-111,-8),(-125,-1),(-139,-8),(-138,-15),(-126,-28),(-125,-62),(-115,-100),(-104,-130)],MID)
    shape([(-101,-132),(-84,-137),(-71,-125),(-83,-112),(-101,-96),(-117,-65),(-120,-34),(-132,-16),(-135,-20),(-128,-59),(-121,-96)],LIT,False)
    line([(-77,-119),(-96,-92),(-106,-70),(-111,-43)],(83,53,41),2)
    line([(-121,-27),(-113,-24),(-109,-16)],DARK,2)
    for i in range(4):line([(-136+i*5,-9),(-130+i*5,-4)],(72,49,38),2)
    # Raised neck and profile of the head, inspired by the original summoning.
    lift=round(9*min(1,a/18));
    def h(v):return [(i,j-lift) for i,j in v]
    shape([(-47,-144),(-36,-181-lift),(-24,-202-lift),(6,-197-lift),(15,-178-lift),(4,-154),(-9,-129),(-27,-126)],MID)
    shape([(-35,-171-lift),(-20,-194-lift),(-5,-190-lift),(-2,-176-lift),(-15,-154),(-26,-138),(-38,-136)],LIT,False)
    # Horns and bony crown.
    shape(h([(-28,-210),(-41,-244),(-14,-228),(-6,-217)]),LIT)
    shape(h([(-9,-224),(0,-251),(11,-227),(7,-214)]),MID)
    shape(h([(12,-222),(37,-238),(30,-215),(19,-207)]),LIT)
    shape(h([(-23,-221),(-3,-233),(19,-225),(33,-210),(37,-197),(45,-191),(33,-184),(26,-165),(6,-162),(-8,-174),(-14,-194),(-28,-203)]),MID)
    shape(h([(-20,-217),(-3,-227),(16,-220),(25,-209),(19,-198),(3,-202),(-9,-211)]),LIT,False)
    # The closed eye markings are ridged grooves across the brow.
    for i in range(3):
        for j in range(2 if i==2 else 3):
            ex=-10+j*10+i*3;ey=-218+i*6
            line(h([(ex-4,ey),(ex,ey-2),(ex+4,ey)]),(68,43,35),2)
            line(h([(ex-3,ey+2),(ex+3,ey+2)]),(220,165,123),1)
    # Angular cheek, recessed mouth and carved teeth-like ridges (statue only).
    shape(h([(22,-202),(35,-197),(36,-190),(28,-182),(25,-169),(15,-166),(13,-178),(16,-192)]),(56,36,34))
    shape(h([(25,-197),(31,-195),(30,-187),(24,-178),(21,-172),(19,-180)]),(133,43,34),False)
    for ey in (-195,-188,-181):line(h([(29,ey),(34,ey-2)]),(228,188,137),2)
    line(h([(-6,-196),(0,-187),(8,-184)]),(89,56,45),2)
    line(h([(5,-202),(12,-195),(10,-190)]),(80,50,40),2)
    # Fine wood grain on large surfaces, fixed in place to avoid flicker.
    for v in [[(-140,-74),(-131,-82),(-126,-112)], [(-139,-44),(-133,-56)], [(-97,-116),(-99,-105)], [(-64,-122),(-51,-124)], [(-64,-20),(-61,-7)], [(-22,-65),(-19,-48)], [(39,-96),(49,-74)], [(53,-48),(62,-30)]]:
        line(v,(113,75,53),1)
    if fade<1:q.set_alpha(round(255*fade))
    s.blit(q,(0,0))
    return pt((27,-185-lift))

def _fog(s,x,base,a):
    q=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    for j in range(20):
        k=(a*.014+j*.117)%1; xx=x+(j-9.5)*14+math.sin(j*8)*14+(k-.5)*30
        yy=base-7-k*27; w=int(25+k*38); h=int(7+k*12)
        alpha=int(75*math.sin(math.pi*k)*min(1,(a+2)/12))
        pygame.draw.ellipse(q,(145,174,179,alpha),(int(xx-w/2),int(yy-h/2),w,h))
    s.blit(q,(0,0))

def _columns(s,p,cam,a,front=False):
    x=p.x-cam; width,height=s.get_size(); life=max(1,p.data.lifetime)
    q=pygame.Surface((width,height),pygame.SRCALPHA)
    envelope=min(1.,(a+2)/22)*min(1.,max(0.,(life-a)/7))
    # Columns swell from thin strands into white-hot golden pillars.
    for j in range(7):
        bx=x+(j-3)*91+math.sin(j*9)*14
        phase=(a+j*9)%32; pulse=math.sin(math.pi*phase/32)**2
        power=envelope*(.25+.75*pulse)
        if front:
            # Small, flickering embers and arcs in front of the fighters.
            for k in range(4):
                u=(a*.045+j*.27+k*.31)%1; yy=GROUND_Y-u*220
                xx=bx+math.sin(k*7+j*3)*18
                pygame.draw.line(q,(255,214,106,int(180*power)),(int(xx),int(yy)),(int(xx+1),int(yy-4-u*8)),1)
            continue
        ww=max(1,int((3+25*power)*envelope)); bottom=GROUND_Y+4
        for mul,col in [(3.2,(255,127,28,30)),(2.2,(255,173,46,64)),(1.4,(255,207,82,150)),(.78,(255,238,142,220)),(.30,(255,255,236,250))]:
            bw=max(1,round(ww*mul));alpha=int(col[3]*envelope)
            pygame.draw.polygon(q,(*col[:3],alpha),[(int(bx-bw*.45),0),(int(bx+bw*.45),0),(int(bx+bw*.25),bottom-25),(int(bx+bw*.85),bottom),(int(bx-bw*.85),bottom),(int(bx-bw*.25),bottom-25)])
        for k in range(3):
            r=int(ww*(1.3+k*.7));pygame.draw.ellipse(q,(255,219,126,int(95*power/(k+1))),(int(bx-r),bottom-5-k*3,r*2,8+k*5),2)
    s.blit(q,(0,0))

def background(s,p,cam):
    a=p.age; face=1 if p.facing>=0 else -1
    # Anchor to the summoner, never to the target-following hitbox.
    xx=max(164,min(s.get_width()-164,p.owner.x-cam-face*75))
    _columns(s,p,cam,a)
    mouth=_statue(s,xx,GROUND_Y,face,a)
    _fog(s,xx-30*face,GROUND_Y,a)
    q=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if a>7:
        charge=min(1.,(a-7)/20); pulse=.8+.2*math.sin(a*.23)
        for j in range(3):
            r=int((26+j*17)*charge*pulse)+1
            pygame.draw.circle(q,(195,234,245,int(130*charge/(1+j*.5))),mouth,r,2)
        for j in range(8):
            ang=j*math.tau/8+a*.025;r=46*charge
            pygame.draw.line(q,(255,229,151,135),mouth,(int(mouth[0]+math.cos(ang)*r),int(mouth[1]+math.sin(ang)*r)),1)
        pygame.draw.circle(q,(255,230,142,180),mouth,max(1,int(13*charge)))
        pygame.draw.circle(q,(255,255,231,255),mouth,max(1,int(6*charge)))
    s.blit(q,(0,0))

def foreground(s,p,cam):
    a=p.age;_columns(s,p,cam,a,True)
    if p.life<=9:
        k=max(0.,min(1.,(10-p.life)/8));q=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        xx=int(p.x-cam); yy=int(p.y)
        # Broad, brief final glow; translucent so the scene remains readable.
        for j in range(4,0,-1):
            rr=max(1,int((24+k*118)*j/4));pygame.draw.circle(q,(255,240,193,int((1-k*.55)*(18+(4-j)*15))),(xx,yy),rr)
        r=max(1,int(18+k*105));pygame.draw.circle(q,(255,242,180,int(185*(1-k*.65))),(xx,yy),r,4)
        rng=random.Random(840)
        for j in range(22):
            ang=rng.uniform(0,math.tau); rr=r*rng.uniform(.6,1.3)
            px=xx+math.cos(ang)*rr;py=yy+math.sin(ang)*rr*.8
            pygame.draw.line(q,(255,224,129,int(190*(1-k*.7))),(int(px),int(py)),(int(px+math.cos(ang)*18),int(py+math.sin(ang)*18)),2)
        s.blit(q,(0,0))

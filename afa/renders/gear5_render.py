"""Gear 5 original pixel artwork, cloud animation and reference-inspired cartoon VFX."""
import math, random
import pygame
from settings import GROUND_Y
OUT=(44,35,38); WHITE=(247,249,255); SHADOW=(168,186,205); LIGHT=(255,255,251); SKIN=(227,169,111); TAN=(165,96,60); GOLD=(255,213,80)
def off(p,x,y):return p[0]+x,p[1]+y

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
    b=float(rig.get('scale',1));dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
    def t(p):return (round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale))
    def poly(pts,col,edge=True):
        pp=[t(p) for p in pts];pygame.draw.polygon(s,col,pp)
        if edge:pygame.draw.lines(s,OUT,True,pp,max(1,round(scale)))
    def ln(a,z,c,w=1):pygame.draw.line(s,c,t(a),t(z),max(1,round(w*scale)))
    def circ(p,r,c,edge=True):
        q=t(p);r=max(1,round(r*b*scale));pygame.draw.circle(s,OUT,q,r+max(1,round(scale))) if edge else None;pygame.draw.circle(s,c,q,r)
    def limb(a,z,w1,w2,col,shade):
        vx,vy=z[0]-a[0],z[1]-a[1];length=max(.1,math.hypot(vx,vy));nx,ny=-vy/length,vx/length
        p,q,r,u=off(a,nx*w1,ny*w1),off(z,nx*w2,ny*w2),off(z,-nx*w2,-ny*w2),off(a,-nx*w1,-ny*w1)
        poly([p,q,r,u],col);poly([p,q,z,a],shade,False)
    hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head']
    # Wavy steam scarf behind the head and shoulders, not a solid aura.
    cloud=[off(sh,-19,-3),off(sh,-23,-8),off(sh,-18,-7),off(sh,-19,-15),off(sh,-15,-17),off(sh,-12,-12),off(sh,-9,-16),off(sh,-2,-14),off(sh,5,-16),off(sh,13,-14),off(sh,19,-18),off(sh,21,-12),off(sh,16,-8),off(sh,22,-6),off(sh,18,0),off(sh,9,2),off(sh,-5,2),off(sh,-15,4)]
    poly(cloud,SHADOW);poly([off(sh,-20,-8),off(sh,-17,-8),off(sh,-17,-14),off(sh,-14,-14),off(sh,-10,-9),off(sh,-5,-12),off(sh,6,-12),off(sh,15,-12),off(sh,19,-15),off(sh,17,-9),off(sh,20,-6),off(sh,13,-2),off(sh,-10,-1)],WHITE,False)
    # Legs: white cropped trousers, fluffy cuffs, tan shins and sandals.
    for k in ('b','f'):
        knee,ank,toe=J['k'+k],J['a'+k],J['toe'+k];j=J['hj'+k]
        limb(j,knee,5.6,5.8,WHITE,(182,197,214));limb(knee,ank,3.0,2.7,SKIN,TAN)
        circ(knee,5.4,(231,239,247));ln(off(knee,-4,1),off(knee,3,2),SHADOW)
        poly([off(ank,-3,-2),off(ank,3,-2),off(toe,3,-1),off(toe,3,3),off(ank,-4,3)],SKIN)
        ln(off(ank,-3,3),off(toe,3,3),(85,59,35),2);ln(off(ank,0,-1),off(toe,-2,2),(58,40,29),2)
        ln(off(toe,0,0),off(toe,1,2),TAN)
    def arm(k):
        e,hand=J['e'+k],J['h'+k]; shoulder=off(sh,3 if k=='f' else -3,1)
        sleeve=(231,238,245) if k=='f' else (209,221,234)
        # Long rubber forearms follow the rig; sleeves stay near the shoulder.
        dx0,dy0=e[0]-shoulder[0],e[1]-shoulder[1];ll=max(.1,math.hypot(dx0,dy0));end=off(shoulder,dx0*min(1,11/ll),dy0*min(1,11/ll))
        limb(shoulder,e,3.5,3.1,SKIN,TAN);limb(e,hand,3.1,3.1,SKIN,TAN);limb(shoulder,end,5,5.4,sleeve,SHADOW)
        r=float(pose.get('fist_'+k,3.8));circ(hand,r,SKIN);circ(off(hand,-r*.22,-r*.32),r*.56,(247,197,137),False)
        for j in range(3):ln(off(hand,r*.1+j*r*.2,-r*.45),off(hand,r*.1+j*r*.2,r*.15),TAN)
        ln(off(hand,-r*.5,r*.38),off(hand,r*.38,r*.48),TAN)
    arm('b')
    # Open jacket: chest and small stylized X marking, purple sash with trailing ends.
    poly([off(ch,-7,-2),off(ch,7,-2),off(hip,7,0),off(hip,-7,0)],SKIN)
    poly([off(ch,-6,0),off(ch,-2,-1),off(hip,-1,-1),off(hip,-6,-1)],(242,189,132),False)
    ln(off(ch,-4,7),off(ch,5,15),(156,88,60),2);ln(off(ch,5,7),off(ch,-4,15),(156,88,60),2)
    for j in (14,18):ln(off(ch,-3,j),off(ch,-1,j),(180,116,75));ln(off(ch,2,j),off(ch,4,j),(180,116,75))
    poly([off(ch,-9,-2),off(ch,-4,-2),off(hip,-4,2),off(hip,-10,0),off(sh,-11,2)],WHITE)
    poly([off(ch,5,-2),off(ch,10,-2),off(sh,11,5),off(hip,10,1),off(hip,5,2)],WHITE)
    ln(off(ch,-5,0),off(hip,-5,0),SHADOW,2);ln(off(ch,8,0),off(hip,8,0),SHADOW,2)
    for i in range(3):circ(off(ch,-5,4+i*5),.8,(230,185,74),False)
    poly([off(hip,-9,-3),off(hip,9,-3),off(hip,9,3),off(hip,-9,3)],(126,57,176));ln(off(hip,-7,-1),off(hip,7,-1),(182,112,222),2)
    tail=-7+pose.get('lean',0)*.18
    poly([off(hip,-8,0),off(hip,-3,2),off(hip,tail-5,24),off(hip,tail-11,25)],(119,53,164));ln(off(hip,-6,3),off(hip,tail-7,22),(188,123,225),2)
    arm('f')
    # Face: broad grin, defined eyes and curly eyebrows. White cloud-flame hair.
    poly([off(h,-7,-7),off(h,4,-9),off(h,8,-4),off(h,8,4),off(h,4,9),off(h,-3,9),off(h,-7,5)],SKIN)
    circ(off(h,-7,1),2.1,SKIN);poly([off(h,-2,-6),off(h,4,-5),off(h,6,1),off(h,3,7),off(h,-1,5)],(246,199,143),False)
    hair=[off(h,-9,-1),off(h,-12,-6),off(h,-10,-11),off(h,-7,-10),off(h,-9,-17),off(h,-4,-15),off(h,-2,-20),off(h,1,-17),off(h,5,-21),off(h,7,-15),off(h,11,-17),off(h,10,-11),off(h,14,-9),off(h,11,-4),off(h,8,-3),off(h,5,-7),off(h,2,-4),off(h,-1,-7),off(h,-4,-3)]
    poly(hair,WHITE);poly([off(h,-11,-6),off(h,-7,-10),off(h,-6,-4),off(h,-3,-8),off(h,0,-5),off(h,3,-9),off(h,7,-4),off(h,11,-5),off(h,8,-3),off(h,5,-7),off(h,2,-4),off(h,-1,-7),off(h,-4,-3),off(h,-9,-1)],SHADOW,False)
    # Rounded cloud tufts layered over the flame silhouette.
    for cx,cy,r in [(-8,-9,3.8),(-5,-13,4.0),(-1,-16,3.9),(4,-16,4.4),(8,-12,4.0),(10,-8,3.6)]:
        circ(off(h,cx,cy),r,(211,222,235),False);circ(off(h,cx-.7,cy-1),r*.76,WHITE,False)
    ln(off(h,-4,-14),off(h,-2,-11),LIGHT,2);ln(off(h,4,-16),off(h,6,-12),LIGHT,2)
    for cx,cy in [(-8,-9),(0,-13),(8,-8)]:
        ln(off(h,cx-1,cy+1),off(h,cx+1,cy+2),SHADOW);ln(off(h,cx+1,cy+2),off(h,cx+2,cy),SHADOW)
    for ex in (-2,5):
        circ(off(h,ex,0),2.3,(255,250,237));circ(off(h,ex+.4,0),1.05,(126,49,51),False)
        ln(off(h,ex-2,-3),off(h,ex+1,-3),WHITE);ln(off(h,ex+1,-3),off(h,ex+2,-2),WHITE)
    poly([off(h,-3,3),off(h,7,2),off(h,5,6),off(h,0,7)],(86,47,40));poly([off(h,-2,3),off(h,6,3),off(h,4,5),off(h,0,5)],(255,250,238),False)
    return s

# Scalable effects in stage coordinates. Every effect has its own animation.
def circle(s,c,x,y,r,w=0):pygame.draw.circle(s,c,(int(x),int(y)),max(1,int(r)),max(0,int(w)))
def ellipse(s,c,x,y,rx,ry,w=0):pygame.draw.ellipse(s,c,(int(x-rx),int(y-ry),max(1,int(2*rx)),max(1,int(2*ry))),w)
def star(s,x,y,r,c=GOLD):
    pts=[(x+math.cos(j*math.pi/5-math.pi/2)*r*(1 if j%2==0 else .42),y+math.sin(j*math.pi/5-math.pi/2)*r*(1 if j%2==0 else .42)) for j in range(10)]
    pygame.draw.polygon(s,(164,117,46),pts);pygame.draw.polygon(s,c,[(x+(a-x)*.82,y+(b-y)*.82) for a,b in pts])
def puff(s,x,y,r,t):
    for j in range(9):
        a=j*math.tau/9;rr=r*(.60+.08*math.sin(j*3+t*.12));px=x+math.cos(a)*rr;py=y+math.sin(a)*rr*.7;rad=r*(.36+.07*math.sin(t*.1+j))
        circle(s,(132,146,170),px,py,rad+2);circle(s,(225,233,246),px,py,rad);circle(s,WHITE,px-2,py-4,rad*.76)
    ellipse(s,WHITE,x,y,r*.67,r*.51)
def fist(s,x,y,r,black=False):
    edge=(26,17,34) if black else OUT;shade=(56,27,79) if black else TAN;mid=(99,56,132) if black else SKIN;hi=(167,117,195) if black else (249,202,141)
    # Cartoon oversized fist silhouette, with articulated knuckle ridges.
    pts=[(x-r*.94,y-r*.3),(x-r*.8,y-r*.72),(x-r*.45,y-r*.9),(x-r*.03,y-r*.95),(x+r*.44,y-r*.88),(x+r*.82,y-r*.62),(x+r*.95,y-r*.2),(x+r*.88,y+r*.5),(x+r*.48,y+r*.86),(x-r*.25,y+r*.9),(x-r*.78,y+r*.58)]
    pygame.draw.polygon(s,edge,pts);pygame.draw.polygon(s,mid,[(x+(a-x)*.93,y+(b-y)*.93) for a,b in pts]);ellipse(s,hi,x-r*.23,y-r*.38,r*.56,r*.24)
    for j in range(3):
        xx=x+(j-1)*r*.42;pygame.draw.line(s,shade,(xx,y-r*.75),(xx+r*.06,y-r*.1),max(2,int(r*.045)))
    pygame.draw.lines(s,shade,False,[(x-r*.67,y+r*.29),(x-r*.2,y+r*.1),(x+r*.35,y+r*.13),(x+r*.48,y+r*.54)],max(2,int(r*.045)))
def burst(s,x,y,r,t,c=WHITE):
    pts=[]
    for j in range(24):
        a=j*math.tau/24+t*.16;rr=r*(1 if j%2==0 else .24);pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
    pygame.draw.polygon(s,(183,211,245),pts);pygame.draw.polygon(s,c,[(x+(a-x)*.76,y+(b-y)*.76) for a,b in pts]);circle(s,LIGHT,x,y,r*.16)
def rings(s,x,y,r,t):
    for j in range(3):
        rr=r*(.5+((t+j*7)%21)/21*.65);ellipse(s,(190,210,239),x,y,rr,rr*.27,4);ellipse(s,WHITE,x,y-2,rr,rr*.27,2)
def lightning(s,x,y,t,r):
    rng=random.Random(int(t)//2*23+39)
    for j in range(6):
        a=j*math.tau/6;pts=[(x,y)]+[(x+math.cos(a)*r*k/7+rng.randint(-12,12),y+math.sin(a)*r*k/7+rng.randint(-12,12)) for k in range(1,8)]
        pygame.draw.lines(s,(109,23,63),False,pts,7);pygame.draw.lines(s,(255,60,100),False,pts,3);pygame.draw.lines(s,(255,232,244),False,pts,1)
def projectile(s,p,cam,t):
    if not p.data.name.startswith('g5:'):return False
    style=p.data.name.split(':',2)[1];a=p.age;u=a/max(1,p.data.lifetime);x=p.x-cam;y=p.y;ox=p.owner.x-cam;oy=GROUND_Y-p.owner.alt-50;w,h=s.get_size();direction=p.facing
    phase=(a%max(1,p.data.rehit or 12))/max(1,p.data.rehit or 12)
    if style=='whip':
        pts=[(ox,oy)]+[(ox+(x-ox)*i/16,oy+(y-oy)*i/16+math.sin(i*.37+a*.4)*25*i/16) for i in range(1,17)]
        pygame.draw.lines(s,SHADOW,False,pts,18);pygame.draw.lines(s,SKIN,False,pts,11);pygame.draw.lines(s,WHITE,False,[(px,py-6) for px,py in pts],3);burst(s,x,y,48*(1-phase)+12,a)
    elif style in ('ground','stomp'):
        base=GROUND_Y if style=='ground' else y+48;r=65+min(100,a*5)
        if style=='stomp':
            xx=x;yy=base-22;pygame.draw.polygon(s,OUT,[(xx-20,yy-130),(xx+20,yy-130),(xx+26,yy-20),(xx+58,yy-4),(xx+56,yy+14),(xx-27,yy+14)]);pygame.draw.polygon(s,SKIN,[(xx-16,yy-128),(xx+16,yy-128),(xx+22,yy-18),(xx+54,yy-2),(xx+51,yy+10),(xx-23,yy+10)]);pygame.draw.line(s,(59,40,29),(xx+1,yy-12),(xx+37,yy+9),10)
        ellipse(s,(59,48,46),x,base,r,r*.15);rings(s,x,base-3,r,a)
        for j in range(12):
            rr=(a*4+j*13)%max(18,int(r));xx=x+math.cos(j*2.399)*rr;yy=base-abs(math.sin(j*2.399))*rr*.55;pygame.draw.polygon(s,(113,101,90),[(xx-5,yy),(xx+4,yy-6),(xx+8,yy+3)])
        burst(s,x,base-17,38+30*(1-phase),a)
    elif style in ('fist','double'):
        for j in range(2 if style=='double' else 1):
            xx=x+direction*(j*38-16);yy=y+(j*36-15);rad=44+8*math.sin(a*.4+j)
            pygame.draw.line(s,OUT,(ox,oy+j*12),(xx-direction*rad*.5,yy),22);pygame.draw.line(s,SKIN,(ox,oy+j*12),(xx-direction*rad*.5,yy),18);fist(s,xx,yy,rad)
        burst(s,x+direction*35,y,48*(1-phase)+12,a)
    elif style=='rush':
        for j in range(7):
            xx=x-direction*((a*15+j*37)%160);yy=y+(j-3)*18;pygame.draw.line(s,(255,224,132),(xx-direction*70,yy),(xx,yy),4);fist(s,xx,yy,12+j%3*3)
        burst(s,x,y,55*(1-phase)+14,a,(255,246,177))
    elif style=='cloud':
        puff(s,x,y-12,79,a)
        for j in range(6):
            theta=j*math.tau/6+a*.12;xx=x+math.cos(theta)*78;yy=y-12+math.sin(theta)*63
            star(s,xx,yy,8+j%3*2)
        for j in range(3):fist(s,x+math.cos(a*.4+j*2.1)*65,y+math.sin(a*.4+j*2.1)*55,12)
    elif style=='tornado':
        for j in range(9):
            yy=y+100-j*24;rx=22+j*9;xx=x+math.sin(a*.35+j)*14
            ellipse(s,(163,188,222),xx,yy,rx,19,8);ellipse(s,WHITE,xx+5,yy-3,rx,16,5)
        puff(s,x,y+75,55,a);burst(s,x,y,48,a)
    elif style=='bajrang':
        # Giant dark-purple fist descends out of frame, followed by white column and red sparks.
        rad=min(175,w*.24);fy=y-rad*(.85+max(0,.27-u)*3)
        pygame.draw.line(s,(31,15,48),(x,-100),(x,fy),int(rad*1.05));pygame.draw.line(s,(86,43,120),(x,-100),(x,fy),int(rad*.7));fist(s,x,fy,rad,True)
        if u>.25:
            for j in range(6):
                xx=x+(j-2.5)*rad*.35;pygame.draw.line(s,(207,228,252),(xx,0),(xx,y+55),max(2,int(rad*.13)));pygame.draw.line(s,WHITE,(xx,0),(xx,y+55),max(2,int(rad*.06)))
            rings(s,x,y+45,rad,a);lightning(s,x,y,a,rad*1.25);burst(s,x,y,rad*(.5+.45*(1-phase)),a)
    return True

def backdrop(s,fighters):
    for f in fighters:
        if f.data.id!='luffy_gear5' or f.state!='attack' or not f.move:continue
        if f.move.slot not in ('sp_ult','il_ult','air_sp_ult','air_il_ult','sk_ult','air_sk_ult'):continue
        w,h=s.get_size();layer=pygame.Surface((w,h),pygame.SRCALPHA);t=f.move_f
        layer.fill((22,30,55,155) if t<f.move.startup else (205,222,244,68));s.blit(layer,(0,0))
        if t<f.move.startup:
            for i in range(15):
                yy=(i*29+t*9)%h;pygame.draw.line(s,(220,230,246),(0,yy),(w,yy),1)

def fighter_layer(s,f,frame,cam,gy):
    if f.data.id!='luffy_gear5':return False
    x=int(f.x-cam);y=int(GROUND_Y-f.alt);t=f.t
    # Animated white curls around the shoulders, as in the reference.
    for j in range(6):
        a=j*math.tau/6+t*.065;xx=x+math.cos(a)*26;yy=y-70+math.sin(a)*13
        circle(s,(185,203,229),xx,yy,6);circle(s,WHITE,xx-1,yy-1,5)
    s.blit(frame,(x-frame.get_width()//2,y-gy))
    m=f.move
    if f.state=='attack' and m:
        if m.slot=='cr_sk':
            rings(s,x,y-5,35,t)
            for j in range(5):circle(s,WHITE,x+math.sin(j*1.3+t*.1)*28,y-(t*3+j*17)%95,2)
        elif m.slot in ('hv','f_hv','air_hv') and m.startup<=f.move_f<m.startup+m.active:
            for j in range(4):
                xx=x+f.facing*(24+j*11);yy=y-50+math.sin(t*.5+j)*23;pygame.draw.line(s,(224,238,255),(xx-f.facing*16,yy),(xx,yy),2)
    return True

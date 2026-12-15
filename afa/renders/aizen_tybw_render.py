"""Art and procedural VFX exclusive to Aizen TYBW. All coordinates are game pixels."""
import math, random

_CLONE_FRAMES={}
import pygame
from settings import GROUND_Y

OUT=(14,17,23)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    if rig.get('aizen_classic_sprite'):
        from renders.aizen_classic_sprite import sprite as classic_sprite
        return classic_sprite(rig,pose,scale,canvas,anchor,J,extent)
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
    b=rig.get('scale',1.0);dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
    def t(p):return (round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale))
    def off(p,x,y):return (p[0]+x,p[1]+y)
    def poly(pts,col,edge=True):
        pp=[t(p) for p in pts];pygame.draw.polygon(s,col,pp)
        if edge:pygame.draw.lines(s,OUT,True,pp,max(1,round(scale)))
    def ln(a,b,col,w=1):pygame.draw.line(s,col,t(a),t(b),max(1,round(w*scale)))
    def limb(a,z,w1,w2,col,shade):
        vx,vy=z[0]-a[0],z[1]-a[1];length=max(.1,math.hypot(vx,vy));nx,ny=-vy/length,vx/length
        p,q,r,u=off(a,nx*w1,ny*w1),off(z,nx*w2,ny*w2),off(z,-nx*w2,-ny*w2),off(a,-nx*w1,-ny*w1)
        poly([p,q,r,u],col);poly([p,q,z,a],shade,False)
    hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head']; dark=(14,28,33); shade=(7,17,23); hi=(34,49,56); white=(227,233,239); grey=(164,177,189); lit=(249,251,252)
    for k in ('b','f'):
        knee,ank,toe=J['k'+k],J['a'+k],J['toe'+k]
        limb(J['hj'+k],knee,4.6,3.8,dark,shade);limb(knee,ank,3.5,2.9,dark,hi)
        poly([off(ank,-3,-2),off(ank,3,-2),off(toe,3,0),off(toe,2,3),off(ank,-4,3)],shade)
        ln(off(ank,-2,0),off(toe,1,0),hi)
    eb,hb=J['eb'],J['hb'];ef,hf=J['ef'],J['hf']
    def arm(k):
        e,hand=J['e'+k],J['h'+k];shoulder=off(sh,3 if k=='f' else -3,1)
        limb(shoulder,e,4.4,3.2,dark,shade);limb(e,hand,3.2,2.4,dark,hi)
        poly([off(hand,-3,-2),off(hand,1,-3),off(hand,4,0),off(hand,2,3),off(hand,-2,3)],dark)
    arm('b')
    # Long black coat: fitted at the waist, flared at the hem, white closure down the center.
    kb,kf=J['kb'],J['kf']; ab,af=J['ab'],J['af']
    hem_y=min(max(kb[1],kf[1])+10,max(ab[1],af[1])-4)
    l=(kb[0]-9,hem_y-2);r=(kf[0]+8,hem_y);center=((l[0]+r[0])/2,hem_y+1)
    poly([off(hip,-7,-2),off(hip,7,-2),r,off(center,3,0),off(center,-4,0),l],dark)
    poly([off(hip,-7,-1),off(hip,-3,1),off(center,-4,0),l],shade,False)
    poly([off(hip,5,1),off(hip,7,0),r,off(r,-4,-1)],hi,False)
    for i in (0.38,0.68):
        yy=hip[1]+(hem_y-hip[1])*i;xx=hip[0]+(center[0]-hip[0])*i
        ln((xx-6,yy),(xx-1,yy+1),shade);ln((xx+3,yy),(xx+8,yy+1),shade)
    poly([off(ch,-8,-3),off(ch,8,-3),off(sh,9,5),off(hip,6,1),off(hip,-6,1),off(sh,-9,5)],dark)
    poly([off(ch,-8,-3),off(ch,-3,0),off(hip,-2,0),off(hip,-6,1),off(sh,-9,5)],shade,False)
    poly([off(ch,5,1),off(sh,8,4),off(hip,6,-1),off(hip,3,-6)],hi,False)
    ln(off(ch,0,-5),off(hip,0,0),grey,2);ln(off(hip,0,0),center,grey,2)
    ln(off(ch,1,-5),off(hip,1,0),lit);ln(off(hip,1,0),off(center,1,0),lit)
    arm('f')
    # High collar and layered pale shoulder mantle, with raised pointed ends.
    poly([off(h,-5,6),off(h,5,6),off(ch,6,1),off(ch,-6,1)],shade)
    ln(off(h,0,7),off(ch,0,-1),white)
    mantle=[off(sh,-17,-5),off(sh,-20,-10),off(sh,-13,-11),off(sh,-9,-7),off(sh,-3,-5),off(sh,4,-5),off(sh,10,-8),off(sh,13,-4),off(sh,18,-3),off(sh,15,1),off(sh,17,4),off(sh,10,7),off(sh,5,5),off(sh,-1,9),off(sh,-6,6),off(sh,-12,7),off(sh,-17,3)]
    poly(mantle,white)
    poly([off(sh,-17,-5),off(sh,-13,-8),off(sh,-9,-4),off(sh,-4,-1),off(sh,-7,2),off(sh,-13,0),off(sh,-15,4),off(sh,-18,1)],grey,False)
    poly([off(sh,-7,1),off(sh,1,3),off(sh,10,-1),off(sh,15,1),off(sh,9,5),off(sh,4,4),off(sh,-1,8)],grey,False)
    poly([off(sh,-8,-5),off(sh,-2,-4),off(sh,4,-4),off(sh,10,-7),off(sh,6,-1),off(sh,0,1),off(sh,-4,-1)],lit,False)
    ln(off(sh,-11,-4),off(sh,-6,-1),(94,110,126));ln(off(sh,-6,-1),off(sh,-9,3),(94,110,126));ln(off(sh,4,-3),off(sh,9,2),(94,110,126));ln(off(sh,9,2),off(sh,12,3),(94,110,126))
    # Face, dark eye covering and layered brown hair.
    skin=(227,183,154);skinhi=(250,210,179);hair=(48,35,34);hairhi=(100,73,62)
    poly([off(h,-7,-7),off(h,5,-8),off(h,8,-3),off(h,7,3),off(h,4,8),off(h,0,9),off(h,-6,5)],skin)
    poly([off(h,0,-6),off(h,5,-5),off(h,6,2),off(h,3,7),off(h,0,6)],skinhi,False)
    poly([off(h,-7,-4),off(h,-11,-8),off(h,-7,-9),off(h,-9,-14),off(h,-3,-13),off(h,1,-16),off(h,7,-12),off(h,11,-8),off(h,9,-2),off(h,6,-5),off(h,2,-8),off(h,-1,-5),off(h,-5,1)],hair)
    poly([off(h,-7,-10),off(h,-2,-13),off(h,2,-14),off(h,6,-11),off(h,1,-11),off(h,-4,-7)],(72,51,46),False)
    ln(off(h,-6,-11),off(h,-2,-12),hairhi);ln(off(h,0,-13),off(h,6,-10),hairhi)
    poly([off(h,7,-3),off(h,-6,-4),off(h,-6,-2),off(h,-1,-1),off(h,1,4),off(h,5,4),off(h,7,1)],(10,21,29))
    ln(off(h,6,-3),off(h,-3,-3),(44,54,62));ln(off(h,-3,-1),off(h,-6,0),(63,39,35));ln(off(h,-4,0),off(h,-6,0),(245,231,215));ln(off(h,-5,0),off(h,-5,1),(66,48,43));ln(off(h,2,5),off(h,5,5),(122,78,68))
    # Blade anchored at the hand. Idle angle points outward/down, never up through the mantle.
    ang=math.radians(float(pose.get('sword_angle',48))); length=float(pose.get('sword_len',39));vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
    base=off(hf,vx*4,vy*4);tip=off(base,vx*length,vy*length)
    poly([off(base,nx*1.6,ny*1.6),off(tip,-vx*2,-vy*2),tip,off(base,-nx*1.5,-ny*1.5)],(195,207,220));ln(base,tip,(251,253,255))
    ln(off(hf,-vx*4,-vy*4),base,(26,42,44),3);ln(off(base,nx*4,ny*4),off(base,-nx*4,-ny*4),(191,173,116),2)
    return s


def _layer(s):return pygame.Surface(s.get_size(),pygame.SRCALPHA)
def _circle(s,c,x,y,r,w=0):pygame.draw.circle(s,c,(int(x),int(y)),max(1,int(r)),max(0,int(w)))
def _ellipse(s,c,x,y,rx,ry,w=0):pygame.draw.ellipse(s,c,(int(x-rx),int(y-ry),max(1,int(rx*2)),max(1,int(ry*2))),max(0,int(w)))
def _star(s,x,y,r,core,glow,t):
    pts=[]
    for j in range(16):
        a=j*math.pi/8+t*.13;rr=r*(1 if j%2==0 else .28);pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
    pygame.draw.polygon(s,glow,pts);_circle(s,core,x,y,r*.34)
    for j in range(4):
        a=j*math.pi/2+t*.13;pygame.draw.line(s,core,(x,y),(x+math.cos(a)*r*.8,y+math.sin(a)*r*.8),1)

def _lightning(s,x,y,top,t,width=70,blue=False):
    rng=random.Random(int(t)//2*31+91);glow=(62,118,255) if blue else (130,20,231);mid=(81,208,255) if blue else (224,76,255)
    for j in range(4):
        xx=x+(j-1.5)*width/3;pts=[(xx+12*math.sin(t*.2+j),top)]
        for i in range(1,10):pts.append((xx+rng.randint(-18,18),top+(y-top)*i/9))
        pygame.draw.lines(s,(*glow,85),False,pts,15);pygame.draw.lines(s,(*mid,220),False,pts,6);pygame.draw.lines(s,(255,245,255,255),False,pts,2)
        if j%2==0:
            branch=pts[4:7]+[(pts[6][0]+rng.randint(-45,45),pts[6][1]+30)];pygame.draw.lines(s,(*mid,220),False,branch,2)

def projectile(s,p,cam,t):
    if not p.data.name.startswith('tybw:'):return False
    style=p.data.name.split(':',2)[1];a=p.age;life=p.data.lifetime;u=a/max(1,life);x=p.x-cam;y=p.y;owner=p.owner;ox=owner.x-cam+owner.facing*13;oy=GROUND_Y-owner.alt-55;w,h=s.get_size();L=_layer(s)
    if style=='ray':
        # Thin bright cyan diagonal ray and blue star at contact, not a capsule.
        end=(x,y);start=(ox,oy);pygame.draw.line(L,(37,92,255,90),start,end,13);pygame.draw.line(L,(82,213,255,220),start,end,5);pygame.draw.line(L,(244,255,255),start,end,2)
        _circle(L,(34,126,255,65),x,y,36);_star(L,x,y,24+5*math.sin(a*.6),(250,255,255),(40,178,255),a)
        _ellipse(L,(100,206,255,220),x,y,30,22,2)
    elif style=='blue':
        _circle(L,(20,76,255,70),x,y,57);_circle(L,(29,136,255,100),x,y,40)
        for j in range(6):
            ang=j*math.tau/6+a*.20;rr=18+10*math.sin(a*.4+j);_star(L,x+math.cos(ang)*rr,y+math.sin(ang)*rr,18,(239,255,255),(30,136,255,210),a+j)
        _lightning(L,x,y+16,y-62,a,65,True)
    elif style=='orb':
        r=16+4*math.sin(a*.5);_circle(L,(76,15,141,75),x,y,r*2.6);_circle(L,(160,35,254,120),x,y,r*1.5);_circle(L,(223,139,255),x,y,r);_circle(L,(255,245,255),x,y,r*.5)
        for j in range(5):
            ang=j*math.tau/5+a*.12;pygame.draw.line(L,(172,74,255,190),(x+math.cos(ang)*r,y+math.sin(ang)*r),(x+math.cos(ang)*r*3.5,y+math.sin(ang)*r*3.5),2)
    elif style=='glass':
        # Cracked white surface that breaks into angular pieces, briefly visible.
        for j in range(13):
            ang=j*math.tau/13;rr=28+a*6+j%3*16;tip=(x+math.cos(ang)*rr,y+math.sin(ang)*rr);mid=(x+math.cos(ang+.13)*rr*.48,y+math.sin(ang+.13)*rr*.48)
            pygame.draw.lines(L,(220,240,255,max(25,220-a*10)),False,[(x,y),mid,tip],2)
            pygame.draw.polygon(L,(240,250,255,max(10,140-a*6)),[tip,(tip[0]+10,tip[1]-9),(tip[0]+15,tip[1]+11)])
    elif style in ('clones','cross'):
        import sprites
        key=owner.data.id
        if key not in _CLONE_FRAMES:
            pose=dict(owner.data.poses['f_lp'][2]);_CLONE_FRAMES[key]=sprites.render_pose(owner.data.rig,sprites.full(pose),canvas=(192,sprites.CH),anchor=(96,sprites.GY))
        fr=_CLONE_FRAMES[key]
        for j,side in enumerate((-1,1)):
            fx=x+side*(52+7*math.sin(a*.2));f=fr if side==-1 else pygame.transform.flip(fr,True,False);f=f.copy();f.set_alpha(215);L.blit(f,(int(fx-f.get_width()/2),int(y+44-sprites.GY)))
            _ellipse(L,(188,63,255,145),fx,y+40,22,5,2)
        for j in range(3):
            yy=y-20+j*20;pygame.draw.line(L,(163,35,240,170),(x-103,yy),(x+103,yy),3)
        if style=='cross':
            for side in (-1,1):pygame.draw.polygon(L,(14,4,26,220),[(x-135,y-40*side),(x+126,y+44*side),(x+126,y+60*side),(x-135,y-25*side)])
        _star(L,x,y,30,(255,251,217),(255,106,37),a)
    elif style=='coffin':
        hh=min(235,y+44)*min(1,a/8);base=y+44;rx=72;top=base-hh
        if hh>1:
            pygame.draw.polygon(L,(10,4,17,250),[(x-rx,base),(x-rx,top+15),(x+rx,top+15),(x+rx,base)])
            pygame.draw.polygon(L,(30,10,48,250),[(x-rx,top+15),(x-rx+20,top),(x+rx+20,top),(x+rx,top+15)])
            pygame.draw.polygon(L,(20,7,34,250),[(x+rx,top+15),(x+rx+20,top),(x+rx+20,base-14),(x+rx,base)])
            pygame.draw.lines(L,(107,40,171,230),False,[(x-rx,base),(x-rx,top+15),(x+rx,top+15),(x+rx,base)],2)
            for j in range(5):
                yy=top+20+(hh-20)*((j*.23+a*.06)%1);pygame.draw.line(L,(127,47,200,130),(x-rx+8,yy),(x+rx-8,yy+4),1)
            if u>.80:
                for j in range(8):
                    ang=j*math.tau/8;pygame.draw.line(L,(234,190,255,225),(x,y),(x+math.cos(ang)*130,y+math.sin(ang)*105),3)
    elif style=='final':
        # Reference: purple-white ground eruption, repeated branching pillars, dark crimson final phase.
        pulse=.7+.3*math.sin(a*.35)**2
        L.fill((84,12,120,55 if u<.78 else 100))
        if u>.78:L.fill((80,0,24,110))
        for j in range(5):
            xx=x+(j-2)*44;yy=min(h,y+50);_lightning(L,xx,yy,0,a+j*7,48)
            for k,c in ((1.2,(159,29,244,55)),(.9,(215,85,255,115)),(.57,(255,230,255,205))):_ellipse(L,c,xx,yy-14,48*k*pulse,27*k)
        for j in range(9):
            ang=j*2.399+a*.07;rr=65+(a*4+j*29)%110;px=x+math.cos(ang)*rr;py=y+math.sin(ang)*rr*.7;_star(L,px,py,12+(j%4)*4,(255,250,255),(206,86,255,220),a+j)
        for j in range(4):
            yy=min(h-2,y+45)-j*13; xx=x+math.sin(a*.13+j)*15
            _ellipse(L,(255,190,255,55),xx,yy,145*pulse-j*18,22-j*3)
            _ellipse(L,(255,246,255,165),xx,yy,128*pulse-j*18,7)
        _ellipse(L,(247,218,255,190),x,y+45,135*pulse,20,3)
        if u>.87:_star(L,x,y,90*pulse,(255,241,255),(255,80,223,230),a)
    s.blit(L,(0,0));return True


def backdrop(s,fighters):
    for f in fighters:
        if f.data.id not in ('aizen','aizen_tybw') or f.state!='attack' or not f.move:continue
        slot=f.move.slot
        if slot not in ('f_ult','cr_ult','sk_ult','sp_ult','il_ult','air_sk_ult','air_sp_ult','air_il_ult'):continue
        l=_layer(s);l.fill((48,5,62,85) if slot in ('cr_ult','sk_ult','air_sk_ult') else (68,4,48,75));s.blit(l,(0,0))

def fighter_layer(s,f,frame,cam,gy):
    if f.data.id not in ('aizen','aizen_tybw'):return False
    x=int(f.x-cam);y=int(GROUND_Y-f.alt);m=f.move;a=f.move_f if m else 0;L=_layer(s)
    if m and f.state=='attack':
        slot=m.slot
        if slot=='cr_sk':
            for j in range(7):
                xx=x+(j-3)*5;h=52+14*math.sin(a*.27+j);pts=[(xx-11,y-5),(xx-15,y-h*.5),(xx-5,y-h),(xx+3,y-h*.7),(xx+8,y-h*1.2),(xx+12,y-17),(xx+8,y-5)]
                pygame.draw.polygon(L,(125,22,225,75),pts);pygame.draw.lines(L,(188,76,255,185),False,pts,2)
            _ellipse(L,(208,124,255,210),x,y-2,29,6,2)
        if m.hitbox and m.startup<=a<m.startup+m.active:
            phase=(a-m.startup)%max(3,m.rehit or m.active);ang=(-.95+phase*.24)*f.facing;cx=x+f.facing*31;cy=y-48
            pts=[(cx+f.facing*38*math.cos(-1.2+j*.16+ang),cy+38*math.sin(-1.2+j*.16+ang)) for j in range(16)]
            pygame.draw.lines(L,(28,126,255,110),False,pts,9);pygame.draw.lines(L,(95,222,255,230),False,pts,5);pygame.draw.lines(L,(246,255,255),False,pts,2)
        if slot in ('sk','air_sk','f_hv') and a< m.startup:
            for j in range(6):
                yy=y-20-j*8;xx=x-f.facing*(j*9+12);pygame.draw.line(L,(158,42,238,170),(xx-f.facing*42,yy),(xx,yy),2)
        if m.projectile and a<m.startup and slot!='throw':
            rr=6+a*.4;_circle(L,(126,27,246,80),x+f.facing*20,y-49,rr*2);_circle(L,(201,100,255,180),x+f.facing*20,y-49,rr);_circle(L,(250,234,255),x+f.facing*20,y-49,rr*.35)
    s.blit(L,(0,0));s.blit(frame,(x-frame.get_width()//2,y-gy));return True

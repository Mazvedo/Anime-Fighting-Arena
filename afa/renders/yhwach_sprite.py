"""Almighty cloak sprite, articulated against the unchanged combat skeleton."""
import math, pygame

INK=(7,7,11)
BLACK=(12,12,18)
SHADE=(21,21,30)
FOLD=(32,33,43)
WHITE=(239,239,237)
SILVER=(151,158,170)
SKIN=(218,174,142)
SKIN_SHADE=(152,112,92)

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
    b=rig.get('scale',1); dx=anchor[0]; dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
    def T(p): return round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale)
    def o(p,x,y): return p[0]+x,p[1]+y
    def poly(pts,c,edge=False):
        pts=[T(p) for p in pts];pygame.draw.polygon(s,c,pts)
        if edge: pygame.draw.lines(s,INK,True,pts,max(1,round(scale)))
    def loc(p,pts,c,edge=False): poly([o(p,*q) for q in pts],c,edge)
    def line(a,z,c,w=1): pygame.draw.line(s,c,T(a),T(z),max(1,round(w*scale)))
    def mix(a,z,t): return (a[0]+(z[0]-a[0])*t,a[1]+(z[1]-a[1])*t)
    def limb(a,z,w1,w2,c,shade):
        vx,vy=z[0]-a[0],z[1]-a[1];length=max(.1,math.hypot(vx,vy));nx,ny=-vy/length,vx/length
        p,q,r,u=o(a,nx*w1,ny*w1),o(z,nx*w2,ny*w2),o(z,-nx*w2,-ny*w2),o(a,-nx*w1,-ny*w1)
        poly([p,q,r,u],c,True);poly([p,q,z,a],shade)
    def eye(p,rx,ry,angle=0):
        a=math.radians(angle);cs,sn=math.cos(a),math.sin(a)
        def rot(x,y):return o(p,x*cs-y*sn,x*sn+y*cs)
        # Uneven almond eyes, with dark centers, not uniform circles.
        poly([rot(0,-ry),rot(rx*.7,-ry*.65),rot(rx,0),rot(rx*.65,ry*.65),rot(0,ry),rot(-rx*.7,ry*.6),rot(-rx,0),rot(-rx*.6,-ry*.65)],WHITE)
        poly([rot(0,-ry*.58),rot(rx*.40,-ry*.15),rot(rx*.32,ry*.45),rot(0,ry*.60),rot(-rx*.38,ry*.1)],INK)
        if rx>=3: line(rot(-rx*.58,-ry*.38),rot(-rx*.28,-ry*.70),(255,255,255))
    hip,sh,h=J['hip'],J['sh'],J['head'];ch=J['chest']
    wind=pose.get('coat_wind',0)*.58+max(0,pose.get('lean',0))*.18
    # Legs under the nearly floor-length mantle. Expose just the white boots and moving feet.
    for k in ('b','f'):
        a,kn,ank=J['hj'+k],J['k'+k],J['a'+k];top=mix(kn,ank,.42)
        limb(a,kn,6.8,5.8,WHITE,SILVER);limb(kn,top,5.9,5,WHITE,SILVER)
        limb(top,ank,5,4.2,WHITE,SILVER)
        line(o(top,2,1),o(ank,2,-1),(100,109,123))
        loc(ank,[(-5,-3),(3,-4),(5,-1),(9,1),(9,4),(4,5),(-5,4)],WHITE,True)
        loc(ank,[(-4,0),(1,-1),(5,2),(8,3),(4,4),(-4,3)],SILVER)
    # Broad closed black cloak: the left half trails, the right half curves forward.
    topL=o(sh,-12,-3);topR=o(sh,11,-4)
    midL=o(hip,-17-wind*.32,-3);midR=o(hip,13-wind*.12,1)
    hemL=o(hip,-25-wind*.7,29);hemR=o(hip,24-wind*.28,28)
    center=o(hip,-wind*.40,31)
    poly([o(h,-10,2),topL,o(sh,-15,4),midL,o(hemL,-6,-4),o(hemL,-10,2),o(hemL,-4,0),o(hemL,-2,8),o(hemL,4,4),o(hemL,8,9),o(center,-7,2),o(center,-2,5),o(center,4,1),o(hemR,-5,7),o(hemR,1,4),o(hemR,7,0),o(hemR,2,-4),midR,o(sh,15,5),topR,o(h,9,3)],BLACK,True)
    poly([topL,o(sh,-12,4),o(midL,-1,3),o(hemL,-3,0),o(hemL,5,5),o(center,-8,1),o(hip,-6,3),o(ch,-3,4)],SHADE)
    poly([topR,o(sh,13,5),midR,o(hemR,2,0),o(hemR,-5,5),o(hip,7,12),o(ch,5,4)],(17,17,24))
    poly([o(midL,2,3),o(hemL,2,2),o(center,-5,1),o(hip,-5,15)],(16,16,23))
    line(o(sh,-8,2),o(hip,-11-wind*.2,7),FOLD);line(o(hip,-11-wind*.2,7),o(hemL,5,3),FOLD)
    line(o(sh,8,3),o(hip,10,10),SHADE)
    # Eyes follow the drape in staggered rows, predominantly along the visible left panel.
    for x,y,rx,ry,a in [(-9,-17,2.1,3,20),(-4,-11,2.4,3.6,-16),(-12,-6,2.3,3.7,34),(-6,1,2.9,4.3,22),(-15,5,2.2,3.8,32),(1,8,2.8,4.8,-10),(-12,15,3.1,5.2,27),(-2,22,2.6,5.1,-7),(-20,23,2.2,3.7,37)]:
        eye(o(hip,x-wind*(.12+(y+17)*.009),y),rx,ry,a)
    # A high white V collar and small exposed neck; no white tunic across the torso.
    poly([o(h,-5,6),o(h,6,6),o(sh,7,1),o(sh,2,8),o(sh,-4,3)],SKIN,True)
    loc(sh,[(-11,-6),(-7,-8),(-5,-2),(0,3),(2,9),(-2,6),(-8,1),(-10,1)],WHITE,True)
    loc(sh,[(9,-7),(12,-5),(8,1),(3,6),(2,9),(0,3),(5,-1),(6,-5)],WHITE,True)
    line(o(sh,-7,-2),o(sh,-1,4),SILVER)
    # Only reveal sword and hand when a pose calls for them, letting the idle silhouette match the cloak reference.
    active=bool(pose.get('yhw_power')) or abs(pose.get('sword_angle',115)-115)>5 or abs(pose.get('arm_f',(19,12))[0]-19)>52
    if active:
        a,e,z=o(sh,5,1),J['ef'],J['hf']
        limb(a,e,6.2,5.0,BLACK,SHADE);limb(e,z,5,3.4,BLACK,SHADE)
        loc(z,[(-4,-4),(3,-4),(4,-2),(-3,-2)],WHITE)
        ang=math.radians(pose.get('sword_angle',115));L=pose.get('sword_len',53);vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
        def B(d,n=0):return o(z,vx*d+nx*n,vy*d+ny*n)
        cyan=(110,226,255)
        line(B(-8),B(4),INK,4);line(B(-7),B(3),SILVER,2)
        poly([B(1,-10),B(5,-8),B(6,-4),B(10,0),B(6,4),B(5,8),B(1,10),B(3,3),B(2,0),B(3,-3)],cyan,True)
        poly([B(7,-4),B(L-12,-5),B(L-5,-3),B(L+2,0),B(L-5,3),B(L-12,5),B(7,4)],cyan,True)
        poly([B(8,-2),B(L-12,-3),B(L-1,0),B(L-12,3),B(8,2)],(237,255,255))
        loc(z,[(-3,-2),(2,-3),(4,-1),(3,3),(-2,3),(-4,1)],SKIN,True)
    # Rounded irregular black hair and shadow mass: the upper face is wholly concealed.
    loc(h,[(-12,5),(-15,3),(-13,-3),(-14,-8),(-11,-14),(-7,-17),(-3,-18),(0,-21),(4,-19),(8,-19),(12,-15),(13,-11),(15,-7),(13,-4),(15,1),(12,3),(14,9),(9,8),(5,11),(-6,10),(-11,8)],INK)
    loc(h,[(-10,-9),(-5,-16),(0,-17),(5,-18),(9,-14),(11,-8),(8,-12),(3,-14),(-2,-12),(-6,-8)],(21,21,29))
    # Exposed lower face: a small warm strip, angular jaw, clean chin and separate moustache.
    loc(h,[(-7,0),(-4,-1),(-1,1),(3,-1),(6,0),(9,2),(8,5),(5,9),(1,10),(-3,8),(-7,5)],SKIN,True)
    loc(h,[(-7,1),(-4,3),(-3,7),(1,9),(-3,8),(-7,5)],SKIN_SHADE)
    loc(h,[(0,0),(2,1),(4,3),(2,4),(0,3)],(245,207,173))
    # Black mask edge is jagged and remains above the nose and moustache.
    loc(h,[(-13,-7),(-10,-15),(-4,-18),(2,-19),(8,-17),(12,-12),(14,-6),(13,-2),(9,-1),(6,0),(3,-2),(0,0),(-4,-2),(-7,0),(-11,-1)],BLACK)
    for x,y,rx,ry,a in [(-8,-11,2.2,3.3,24),(-1,-14,2.6,3.6,10),(7,-12,2.7,4.0,-22),(-5,-5,2.3,3.3,30),(2,-7,3.0,4.3,-18),(10,-5,1.8,2.8,-22)]:eye(o(h,x,y),rx,ry,a)
    loc(h,[(-7,4),(-4,3),(-1,3),(1,4),(4,3),(7,4),(9,5),(6,6),(3,5),(1,5),(-2,6),(-5,6)],INK)
    line(o(h,0,7),o(h,5,7),(112,72,64));line(o(h,1,8),o(h,4,8),(244,200,164))
    return s

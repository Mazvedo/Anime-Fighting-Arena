"""Procedural white Hueco Mundo uniform, following the shared TYBW skeleton."""
import math, pygame

def sprite(rig,pose,scale,canvas,anchor,J,extent):
    s=pygame.Surface((round(canvas[0]*scale),round(canvas[1]*scale)),pygame.SRCALPHA)
    b=rig.get('scale',1.0);dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
    def t(p):return (round((dx+p[0]*b)*scale),round((dy+p[1]*b)*scale))
    def o(p,x,y):return (p[0]+x,p[1]+y)
    def poly(pts,c,edge=True):
        pts=[t(p) for p in pts];pygame.draw.polygon(s,c,pts)
        if edge:pygame.draw.lines(s,(29,27,35),True,pts,max(1,round(scale)))
    def ln(a,z,c,w=1):pygame.draw.line(s,c,t(a),t(z),max(1,round(w*scale)))
    def limb(a,z,w1,w2,c,shade):
        vx,vy=z[0]-a[0],z[1]-a[1];L=max(.1,math.hypot(vx,vy));nx,ny=-vy/L,vx/L
        p,q,r,u=o(a,nx*w1,ny*w1),o(z,nx*w2,ny*w2),o(z,-nx*w2,-ny*w2),o(a,-nx*w1,-ny*w1)
        poly([p,q,r,u],c);poly([p,q,z,a],shade,False)
    white=(244,244,247);light=(255,255,255);shade=(183,188,199);deep=(120,127,142);trim=(43,42,50);skin=(238,194,164);ss=(172,121,102);hair=(81,52,44);hh=(126,88,70)
    hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head']
    # White hakama, broad pleats over the articulated legs.
    for k in ('b','f'):
        a,knee,ank,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k]
        limb(a,knee,6,7,white,shade);limb(knee,ank,7,8,white,shade)
        ln(o(a,-2,3),o(knee,-3,0),deep);ln(o(knee,-3,0),o(ank,-4,-1),deep)
        poly([o(ank,-4,-3),o(ank,4,-3),o(toe,4,1),o(toe,3,4),o(ank,-5,4)],(38,39,52));ln(o(ank,-3,0),o(toe,2,2),white)
    def arm(k):
        e,hand=J['e'+k],J['h'+k];a=o(sh,4 if k=='f' else -4,1)
        limb(a,e,5.4,4.4,white,shade);limb(e,hand,4.2,3.5,white,shade)
        ln(o(e,-2,0),o(hand,-2,-2),deep)
        poly([o(hand,-2,-2),o(hand,2,-2),o(hand,4,1),o(hand,2,4),o(hand,-2,3)],skin)
    arm('b')
    # Long open coat, split tails follow the knee positions during movement.
    for k,d in (('b',-1),('f',1)):
        knee,ank=J['k'+k],J['a'+k];hem=o(ank,d*9,-9);inner=o(ank,-d*2,-10)
        a=o(hip,d*7,-3);outer=o(knee,d*12,1)
        poly([a,outer,hem,o(hem,-d*3,2),inner,o(hip,d*2,1)],white)
        poly([a,o(knee,d*5,0),o(hem,-d*3,2),inner,o(hip,d*2,1)],shade,False)
        ln(o(hip,d*2,1),inner,trim,1.5);ln(o(knee,d*8,-3),hem,light)
    poly([o(sh,-11,-2),o(sh,11,-2),o(ch,10,5),o(hip,8,1),o(hip,-8,1),o(ch,-10,4)],white)
    poly([o(sh,-10,0),o(ch,-4,4),o(hip,-5,1),o(hip,-8,1),o(ch,-10,4)],shade,False)
    poly([o(sh,-4,-5),o(sh,5,-5),o(ch,1,11)],trim)
    poly([o(sh,-2,-5),o(sh,3,-5),o(ch,1,7)],skin,False)
    poly([o(hip,-8,-4),o(hip,8,-4),o(hip,8,2),o(hip,-8,2)],(164,16,111))
    ln(o(hip,-7,-3),o(hip,7,-3),(205,47,142));ln(o(hip,-7,1),o(hip,7,1),(110,10,75))
    # Collar covers neck base; the lapels sit over the chest, not the face.
    for d in (-1,1):
        poly([o(h,d*5,5),o(h,d*9,7),o(sh,d*10,0),o(ch,d*5,7),o(hip,d*7,-4),o(hip,d*5,-4),o(ch,d*3,6),o(sh,d*5,1)],white)
        ln(o(h,d*5,5),o(sh,d*5,1),trim);ln(o(sh,d*5,1),o(ch,d*3,6),trim);ln(o(ch,d*3,6),o(hip,d*5,-4),trim)
    arm('f')
    # Swept brown hair, exposed eyes, one signature strand over forehead.
    poly([o(h,-7,-8),o(h,5,-9),o(h,8,-3),o(h,7,3),o(h,4,8),o(h,0,9),o(h,-6,5)],skin)
    poly([o(h,-7,-3),o(h,-3,0),o(h,-1,7),o(h,0,9),o(h,-6,5)],ss,False)
    poly([o(h,1,-5),o(h,6,-4),o(h,6,2),o(h,3,7),o(h,0,6)],(250,211,181),False)
    poly([o(h,-7,2),o(h,-10,-4),o(h,-9,-8),o(h,-12,-10),o(h,-6,-12),o(h,-5,-15),o(h,1,-17),o(h,7,-14),o(h,11,-10),o(h,8,-7),o(h,6,-6),o(h,1,-8),o(h,-3,-5),o(h,-5,2)],hair)
    poly([o(h,-9,-10),o(h,-4,-13),o(h,1,-15),o(h,7,-12),o(h,3,-11),o(h,-4,-8)],hh,False)
    ln(o(h,-7,-9),o(h,-2,-12),(102,66,52));ln(o(h,-2,-12),o(h,4,-11),(155,109,83))
    poly([o(h,3,-10),o(h,5,-8),o(h,4,-3),o(h,5,3),o(h,3,0),o(h,2,-6)],hair,False)
    ln(o(h,1,-2),o(h,7,-2),trim);ln(o(h,2,-1),o(h,6,-1),(251,244,230));ln(o(h,5,-1),o(h,5,0),(83,52,42));ln(o(h,3,5),o(h,6,5),(117,75,64))
    # Green wrapped hilt, gold guard and slender silver blade.
    hand=J['hf'];ang=math.radians(float(pose.get('sword_angle',48)));length=float(pose.get('sword_len',39));vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
    a=o(hand,vx*4,vy*4);z=o(a,vx*length,vy*length)
    poly([o(a,nx*1.65,ny*1.65),o(z,-vx*3,-vy*3),z,o(a,-nx*1.5,-ny*1.5)],(190,202,214));ln(a,z,light)
    grip=o(hand,-vx*8,-vy*8);ln(grip,a,(27,70,48),4)
    for j in range(3):
        q=o(grip,vx*(2+j*2),vy*(2+j*2));ln(o(q,nx*1.4,ny*1.4),o(q,-nx*1.4,-ny*1.4),(206,191,128))
    ln(o(a,nx*4,ny*4),o(a,-nx*4,-ny*4),(191,173,116),2)
    return s

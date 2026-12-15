"""Shared animated Akatsuki coat. Coordinates follow the existing fighter rig."""
import math

BASE=(37,39,47); SHADOW=(20,21,28); LIGHT=(57,59,68)
LINING=(105,29,43); TRIM=(171,46,57); WHITE=(235,230,219); RED=(164,35,51)


def coat(J,pose,poly,line,open_chest=False,skin=(236,190,159)):
    hip,ch,head=J['hip'],J['chest'],J['head']; tx,ty=J['tdir']; nx,ny=-ty,tx
    def at(t,w):return hip[0]+tx*t+nx*w,hip[1]+ty*t+ny*w
    def patch(points,col,edge=False):
        if edge:poly(points,col,True)
        poly(points,col,False)
    # Hem reacts to legs and body lean, but never drags below the feet.
    kf,kb=J['kf'],J['kb']; af,ab=J['af'],J['ab']
    bottom=min(max(af[1],ab[1])-5,max(kf[1],kb[1])+9,hip[1]+29)
    bottom=max(hip[1]+7,bottom)
    sway=max(-6,min(6,(kf[0]+kb[0]-2*hip[0])*.17-pose.get('lean',0)*.09))
    cx=hip[0]+sway
    back=(min(cx-16,kb[0]-5),bottom-2); front=(max(cx+14,kf[0]+4),bottom-1)
    # Limit flare on extreme kicks to retain the recognizable coat silhouette.
    back=(max(hip[0]-27,back[0]),back[1]);front=(min(hip[0]+27,front[0]),front[1])
    seam=at(3,3); slit=(cx+2,bottom-13)
    L=(cx-2,bottom+1); R=(cx+7,bottom+1)
    patch([at(24,-8),at(25,7),at(15,10),at(0,10),front,R,L,back,at(0,-10),at(16,-10)],BASE,True)
    patch([at(23,-8),at(15,-4),at(3,-5), (cx-8,bottom-8),back,at(0,-10),at(16,-10)],SHADOW)
    patch([at(23,4),at(16,9),at(3,7),(cx+9,bottom-7),front,at(0,10)],LIGHT)
    patch([slit,(cx-5,bottom-1),L,R,(cx+10,bottom-1)],LINING)
    patch([at(2,-4),(cx-10,bottom-8),back,(cx-6,bottom),L,slit],BASE)
    patch([at(3,7),(cx+12,bottom-8),front,R,slit],BASE)
    patch([at(9,-5),(cx-5,bottom-10),L,(cx-7,bottom-5)],LIGHT)
    patch([at(5,7),(cx+12,bottom-9),front,(cx+10,bottom-3)],SHADOW)
    # Stylized lobed cloud with taper and curled inner seams, rather than circles.
    outline=[(-8,0),(-6,-1),(-5,-3),(-2,-4), (0,-3),(1,-5),(4,-5),(6,-3),(6,-1),(8,0),(8,2),(6,4),(3,4),(1,6),(-2,6),(-4,4),(-6,4),(-7,2)]
    def cloud(x,y,sx,sy):
        pts=[(x+a*sx,y+b*sy) for a,b in outline]
        patch(pts,WHITE)
        patch([(x+a*sx*.88,y+b*sy*.84) for a,b in outline],RED)
        line((x-2*sx,y-2*sy),(x-1*sx,y+.5*sy),.75,WHITE,False)
        line((x-1*sx,y+.5*sy),(x-3*sx,y+1.3*sy),.75,WHITE,False)
        line((x+4*sx,y+2*sy),(x+2.7*sx,y+1.2*sy),.75,WHITE,False)
    p=at(9,1);cloud(*p,.92,.83)
    if bottom-hip[1]>16:
        cloud(cx-9,bottom-7,.88,.76)
        cloud(cx+10,bottom-6,.67,.65)
    # Red piping follows the coat opening, not the outside of the fabric.
    for a,b in ((at(25,4),seam),(seam,slit),(slit,L),(slit,R)):
        line(a,b,1.15,TRIM,False)
    # High collar with a red lining, kept below the eyes by the head layer.
    top_y=head[1]+3
    left=(ch[0]-11,top_y-1);right=(ch[0]+10,top_y+1)
    patch([at(19,-9),left,(head[0]-4,top_y+1),at(22,1)],LINING,True)
    patch([at(19,-9),left,(left[0]+2,left[1]+1),at(20,-5)],BASE)
    patch([at(22,1),(head[0]+4,top_y+1),right,at(19,10)],BASE,True)
    line(left,(head[0]-4,top_y+1),1,TRIM,False)
    line((head[0]+4,top_y+1),right,1,TRIM,False)
    line(right,at(20,8),1,LIGHT,False)
    if open_chest:
        # Open V from collar to chest, leaving the original coat below.
        q=(head[0],head[1]+6); a=(q[0]-7,q[1]); b=(q[0]+7,q[1]); tip=at(9,2)
        patch([a,b,tip],skin)
        patch([a,(q[0]-2,q[1]+2),tip],(35,36,41) if pose.get('hidan_form') else (193,139,116))
        if pose.get('hidan_form'):
            patch([a,b,tip],(33,34,39))
            for i in range(3):
                z=.32+i*.17; x=q[0]+(tip[0]-q[0])*z;y=q[1]+(tip[1]-q[1])*z
                line((x-4*(1-z),y),(x+4*(1-z),y),1.1,(232,232,228),False)
        line(a,tip,1.2,TRIM,False);line(b,tip,1.2,TRIM,False)
        # Silver neck protector and pendant, scaled to the existing rig.
        line((q[0]-5,q[1]),(q[0]+5,q[1]),3,(67,73,85),True)
        line((q[0]-3,q[1]),(q[0]+3,q[1]),2,(169,178,188),False)
        v=(q[0]+1,q[1]+10);line((q[0]-4,q[1]+3),v,.7,(119,121,128),False);line((q[0]+4,q[1]+3),v,.7,(119,121,128),False)
        patch([(v[0]-2,v[1]),(v[0],v[1]-2),(v[0]+2,v[1]),(v[0],v[1]+2)],(191,195,201),True)



def sleeve(J,key,dark,pose,skin,poly,line,circle):
    sh,e,h=J['sh'],J['e'+key],J['h'+key]; k=.78 if dark else 1.
    def tone(c):return tuple(round(v*k) for v in c)
    def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
    def normal(a,b):
        x,y=b[0]-a[0],b[1]-a[1];l=max(.01,math.hypot(x,y));return -y/l,x/l
    def off(p,n,r):return p[0]+n[0]*r,p[1]+n[1]*r
    def patch(p,c,edge=False):
        if edge:poly(p,tone(c),True)
        poly(p,tone(c),False)
    n1=normal(sh,e);n2=normal(e,h);wrist=mix(e,h,.79)
    patch([off(sh,n1,5.2),off(e,n1,4.5),off(e,n1,-4.5),off(sh,n1,-5.2)],BASE,True)
    patch([off(sh,n1,4.6),off(e,n1,3.8),e,sh],LIGHT)
    patch([off(e,n2,4.4),off(wrist,n2,6.0),off(wrist,n2,-6.0),off(e,n2,-4.4)],BASE,True)
    patch([off(e,n2,-4.0),off(wrist,n2,-5.5),off(wrist,n2,-1.0),e],SHADOW)
    cuff=mix(e,h,.90)
    patch([off(wrist,n2,6),off(cuff,n2,4.6),off(cuff,n2,-4.6),off(wrist,n2,-6)],LINING,True)
    line(off(wrist,n2,5.6),off(wrist,n2,-5.6),1,tone(TRIM),False)
    r=pose.get('fist_'+key,3.8)
    circle(h,r,tone(skin),True);circle(h,r,tone(skin),False)

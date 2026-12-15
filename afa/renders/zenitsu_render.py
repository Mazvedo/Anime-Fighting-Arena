"""Zenitsu articulated pixel-art sprite."""
import math,random
import pygame
OUT=(25,18,29); SKIN=(236,190,151); HI=(255,220,179)
GREEN=(250,169,33); GLO=(189,101,29); GHI=(255,221,95); DARK=(38,29,26)
BROWN=(39,34,33); BHI=(77,65,51); BLO=(27,23,25)

def off(p,x,y):return (p[0]+x,p[1]+y)
def lerp(a,b,u):return (a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u)
def norm(a,b):
 x,y=b[0]-a[0],b[1]-a[1]; l=max(.1,math.hypot(x,y));return (x/l,y/l)
def sprite(rig,pose,scale,canvas,anchor,J,extent):
 b=rig.get('scale',1.0); S=scale; dx=anchor[0];dy=anchor[1]-extent(J)*b if pose['ground'] else anchor[1]-36
 surf=pygame.Surface((round(canvas[0]*S),round(canvas[1]*S)),pygame.SRCALPHA)
 def T(p):return round((dx+p[0]*b)*S),round((dy+p[1]*b)*S)
 def poly(pts,c,edge=True):
  pts=[T(p) for p in pts];pygame.draw.polygon(surf,c,pts)
  if edge:pygame.draw.lines(surf,OUT,True,pts,max(1,round(S)))
 def P(p,pts,c,edge=True):poly([off(p,*q) for q in pts],c,edge)
 def line(a,z,c,w=1):pygame.draw.line(surf,c,T(a),T(z),max(1,round(w*S)))
 def quad(a,z,w1,w2):
  ux,uy=norm(a,z);nx,ny=-uy,ux
  return (off(a,nx*w1,ny*w1),off(a,-nx*w1,-ny*w1),off(z,-nx*w2,-ny*w2),off(z,nx*w2,ny*w2))
 def limb(a,z,w1,w2,c,hi=None):
  q=quad(a,z,w1,w2);poly(q,c)
  if hi:poly([q[0],a,z,q[3]],hi,False)
 def checker(q,cols,rows,shift=0,shadow=False):
  a,b,c,d=q
  poly(q,GLO if shadow else GREEN)
  for j in range(rows):
   for i in range(cols):
    def point(u,v):return lerp(lerp(a,b,u),lerp(d,c,u),v)
    u=(i+.5)/cols;v=(j+.5)/rows;du=.25/cols;dv=.29/rows
    poly([point(u,v-dv),point(u-du,v+dv),point(u+du,v+dv)],(232,211,172) if shadow else (255,249,225),False)
  pygame.draw.lines(surf,OUT,True,[T(p) for p in q],max(1,round(S)))
 hip,ch,sh,h=J['hip'],J['chest'],J['sh'],J['head'];u=pose.get('tan_u',0);power=pose.get('tan_power',0)
 flow=max(0,pose.get('lean',0))*.38+power*math.sin(u*28)*3
 # Back hem of the haori, flowing opposite the movement, never obscures face.
 back=(off(sh,-10,-3),off(ch,-2,1),off(hip,-3,20),off(hip,-22-flow,15))
 checker(back,3,4,1,True)
 P(hip,[(-22-flow,15),(-3,20),(-6,15),(-20-flow,11)],(151,156,149),False)
 for k in ('b','f'):
  hj,kn,an,toe=J['hj'+k],J['k'+k],J['a'+k],J['toe'+k]
  limb(hj,kn,8.5 if k=='f' else 6.9,9.1 if k=='f' else 7.2,BROWN if k=='f' else BLO,BHI if k=='f' else BROWN)
  calf=lerp(kn,an,.55);limb(kn,calf,9.1 if k=='f' else 7.2,5.6 if k=='f' else 4.8,BROWN if k=='f' else BLO,BHI if k=='f' else BROWN)
  checker(quad(calf,an,4.8,3.9),1,3,0,k=='b')
  ux,uy=norm(calf,an);nx,ny=-uy,ux
  for j in range(1,5):
   q=lerp(calf,an,j/5);line(off(q,nx*4,ny*4),off(q,-nx*4+ux*1.5,-ny*4+uy*1.5),(241,211,153))
  P(an,[(-4,-1),(3,-2),(7,0),(9,3),(8,5),(-5,5)],(68,52,41));line(off(an,-3,3),off(toe,3,3),(224,194,170),2);line(off(an,-4,5),off(toe,3,5),OUT)
 def arm(k):
  e,hand=J['e'+k],J['h'+k];root=off(sh,3 if k=='f' else -4,0);q=lerp(e,hand,.75)
  checker(quad(root,e,6.5 if k=='f' else 4.9,6.2 if k=='f' else 4.7),2,2,0 if k=='f' else 1,k=='b')
  checker(quad(e,q,6.2 if k=='f' else 4.7,5.1 if k=='f' else 4.0),2,2,1 if k=='f' else 0,k=='b')
  limb(q,hand,4.1,3.6,BROWN,BHI);P(hand,[(-3,-3),(2,-4),(5,-1),(5,3),(2,5),(-3,3)],SKIN)
  line(off(hand,-1,-2),off(hand,3,-1),HI)
 if pose.get('tan_twohand'):
  # Keep the second hand visually attached to the hilt on the two-handed animation.
  J=dict(J); ang=math.radians(pose.get('sword_angle',-52));hand=J['hf']
  J['hb']=off(hand,-math.cos(ang)*6,-math.sin(ang)*6)
  J['eb']=lerp(J['eb'],lerp(off(sh,-4,0),J['hb'],.5),.65)
 arm('b')
 # uniform and two independently patterned lapels
 poly([off(sh,-8,-4),off(sh,7,-4),off(sh,10,3),off(hip,8,3),off(hip,-8,3)],BROWN)
 poly([off(sh,0,-4),off(sh,7,-3),off(hip,7,1),off(hip,1,1)],BHI,False)
 checker((off(sh,-10,-4),off(sh,-3,-2),off(hip,-1,12),off(hip,-17-flow*.6,11)),2,4,0)
 checker((off(sh,5,-3),off(sh,9,-3),off(hip,12,10),off(hip,6,11)),1,4,1,True)
 poly([off(h,-3,6),off(h,4,6),off(sh,5,-1),off(sh,-3,0)],BROWN)
 line(off(sh,-1,-4),off(sh,5,-3),(222,223,213),2)
 for j in range(3):
  p=lerp(off(sh,4,0),off(hip,4,-1),(j+1)/5);line(p,off(p,1,0),(216,211,204))
 P(hip,[(-7,-3),(7,-3),(7,1),(-7,1)],(225,221,213));P(hip,[(1,-3),(5,-3),(5,1),(1,1)],(172,172,169));line(off(hip,2,-2),off(hip,4,-2),(248,244,232))
 arm('f')
 # Three-quarter head: rear hair, skin, short layered fringe, then eyes.
 P(h,[(-11,5),(-14,-2),(-13,-10),(-9,-15),(-3,-17),(4,-17),(10,-13),(13,-7),(13,0),(10,5),(6,7),(-7,8)],(191,104,24))
 P(h,[(-7,-6),(-3,-10),(3,-10),(8,-7),(10,-3),(10,3),(7,7),(3,10),(-2,8),(-6,5),(-8,0)],SKIN)
 P(h,[(0,-8),(6,-7),(9,-3),(9,3),(6,7),(3,8),(0,6),(-1,0)],HI,False)
 P(h,[(-8,0),(-6,-1),(-4,1),(-5,4),(-7,4)],(211,155,130))
 P(h,[(-7,0),(-5,1),(-6,3)],SKIN,False)
 # Compact golden bowl cut, with separate orange tips rather than a face-covering layer.
 P(h,[(-12,3),(-13,-5),(-11,-12),(-7,-15),(-2,-17),(4,-16),(9,-13),(12,-8),(13,-2),(10,1),(8,-5),(5,-3),(4,-7),(1,-4),(-1,-8),(-3,-4),(-5,-7),(-7,0),(-9,5)],(249,190,45))
 for pts in [[(-12,-5),(-9,-4),(-9,5),(-12,3)],[(-8,-5),(-5,-7),(-7,0)],[(-3,-7),(-1,-8),(1,-4),(-3,-4)],[(4,-7),(5,-3),(7,-5)],[(10,-7),(13,-2),(10,1),(8,-5)]]:P(h,pts,(224,130,25),False)
 for a,z in [((-9,-12),(-11,-4)),((-5,-14),(-7,-7)),((-1,-15),(-3,-9)),((3,-14),(4,-8)),((7,-12),(10,-7))]:line(off(h,*a),off(h,*z),(255,227,121))
 # Both amber eyes remain visible; the far eye is foreshortened.
 for ex,ww in [(-3,5),(4,4)]:
  line(off(h,ex,-2),off(h,ex+ww-1,-2),OUT)
  P(h,[(ex,-1),(ex+ww-1,-1),(ex+ww-1,2),(ex,2)],(250,238,215),False)
  line(off(h,ex+ww-2,-1),off(h,ex+ww-2,2),(145,83,27))
  line(off(h,ex+ww-2,0),off(h,ex+ww-2,0),(219,155,51))
 line(off(h,2,6),off(h,6,6),(140,85,60))
 # Black Nichirin blade follows wrist and interpolated animation angles.
 hand=J['hf']; ang=math.radians(pose.get('sword_angle',-52));vx,vy=math.cos(ang),math.sin(ang);nx,ny=-vy,vx
 root=off(hand,vx*3,vy*3);tip=off(root,vx*41,vy*41);bend=off(root,vx*31-nx*1.5,vy*31-ny*1.5)
 line(off(hand,-vx*8,-vy*8),root,(72,40,42),4)
 for j in range(3):
  pp=off(hand,-vx*(2+j*2),-vy*(2+j*2));line(off(pp,nx*1.5,ny*1.5),off(pp,-nx*1.5,-ny*1.5),(178,142,123))
 poly([off(root,nx*5,ny*5),off(root,-nx*5,-ny*5),off(root,-nx*5+vx*2,-ny*5+vy*2),off(root,nx*5+vx*2,ny*5+vy*2)],(128,132,138))
 poly([off(root,nx*1.8,ny*1.8),off(root,-nx*1.8,-ny*1.8),bend,tip,off(bend,nx*2.3,ny*2.3)],(186,143,36));line(off(root,nx*1.7,ny*1.7),off(bend,nx*2.3,ny*2.3),(255,217,85));line(off(bend,nx*2.3,ny*2.3),tip,(255,252,221))
 return surf


# Layered, non-graphic arcade lightning, crescents and contact flashes.
def bolt(l,a,b,rng,width=3,alpha=255,steps=9,blue=None):
    pts=[a];dx=b[0]-a[0];dy=b[1]-a[1];length=max(1,math.hypot(dx,dy));nx=-dy/length;ny=dx/length
    for i in range(1,steps):
        q=i/steps;j=rng.uniform(-12,12)*math.sin(math.pi*q)
        pts.append((a[0]+dx*q+nx*j,a[1]+dy*q+ny*j))
    pts.append(b);pts=[(round(x),round(y)) for x,y in pts]
    if blue is None:blue=rng.random()<.5
    colors=((19,52,176),(35,138,255),(130,226,255),(244,253,255)) if blue else ((172,78,12),(255,177,18),(255,238,91),(255,255,239))
    for c,w in zip(colors,(width+5,width+2,width,max(1,width-1))):
        pygame.draw.lines(l,c+(alpha,),False,pts,w)

def crescent(l,x,y,d,rx,ry,angle,length,power):
    outer=[];inner=[];center=[]
    for i in range(35):
        q=i/34;a=angle+q*length;w=power*(1+8*math.sin(math.pi*q)**.7)
        outer.append((round(x+d*(rx+w)*math.cos(a)),round(y+(ry+w)*math.sin(a))))
        inner.append((round(x+d*(rx-w)*math.cos(a)),round(y+(ry-w)*math.sin(a))))
        center.append((round(x+d*rx*math.cos(a)),round(y+ry*math.sin(a))))
    pygame.draw.polygon(l,(255,155,20,round(220*power)),outer+inner[::-1]);pygame.draw.lines(l,(255,242,111,round(245*power)),False,center,max(1,round(5*power)));pygame.draw.lines(l,(255,255,240,round(255*power)),False,center,max(1,round(2*power)))

def hit_impact(s,x,y,age,life,direction,style,heavy,seed):
    t=max(0,min(1,age/max(.01,life)));p=1-t
    if p<=0:return
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);rng=random.Random(seed+109);r=(39 if heavy else 23)*(.8+t*.85)
    for scale,c in [(1.35,(31,109,255)),(1.12,(80,210,255)),(1,(255,205,29)),(.63,(255,244,145)),(.34,(255,255,248))]:
        pts=[]
        for j in range(20):
            a=j*math.tau/20+seed*.23;v=r*scale*(1 if j%2==0 else .19)
            pts.append((round(x+math.cos(a)*v),round(y+math.sin(a)*v)))
        pygame.draw.polygon(layer,c+(round(255*p),),pts)
    for j in range(7 if heavy else 4):
        a=j*math.tau/(7 if heavy else 4)+seed*.1;rr=r*(1.1+t*.9)
        bolt(layer,(x+math.cos(a)*r*.35,y+math.sin(a)*r*.35),(x+math.cos(a)*rr,y+math.sin(a)*rr),rng,2,round(230*p),5)
    if style in ('zen_zigzag','zen_dragon'):
        # Crossed golden streaks behind a cyan-white contact burst.
        for k in (-1,1):
            a=(x-r*1.9,y-k*r*1.15);b=(x+r*1.9,y+k*r*1.15)
            pygame.draw.line(layer,(255,153,24,round(165*p)),a,b,max(1,round(9*p)))
            pygame.draw.line(layer,(255,242,128,round(245*p)),a,b,max(1,round(3*p)))
        pygame.draw.circle(layer,(146,229,255,round(245*p)),(round(x),round(y)),max(1,round(r*.32)),2)
        pygame.draw.circle(layer,(255,255,255,round(255*p)),(round(x),round(y)),max(1,round(r*.18)))
    s.blit(layer,(0,0))

def dash_path(s,x0,x1,y,age,life,style,seed):
    t=min(1.,age/max(.001,life));p=1-t
    if p<=0:return
    rng=random.Random(seed*911+42);layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    span=abs(x1-x0);direction=1 if x1>=x0 else -1
    # Flat luminous ribbon, pointed ends, blue branching bolts and thin gold lines.
    a=x0-direction*min(32,span*.6);b=x1+direction*min(38,span*.7);mid=(a+b)/2
    w=max(2.,(12 if style=='dragon' else 7)*p)
    for scale,c,opacity in ((2.7,(34,118,255),.25),(1.8,(255,153,22),.5),(1.,(255,226,55),.93),(.32,(255,255,244),1.)):
        pts=[(a,y),(mid,y-w*scale),(b,y),(mid,y+w*scale)]
        pygame.draw.polygon(layer,c+(round(255*p*opacity),),pts)
    for j in range(5 if style=='dragon' else 3):
        yy=y+(j-1.5)*7
        bolt(layer,(a,yy),(b,yy+rng.uniform(-15,15)),rng,2,round(230*p),max(5,min(13,int(span/10)+3)),blue=j%2==0)
    for j in range(10):
        yy=y+rng.uniform(-23,23);end=rng.uniform(min(a,b),max(a,b));start=end-direction*rng.uniform(8,45)
        col=(104,204,255) if j%3==0 else (255,198,40)
        pygame.draw.line(layer,col+(round(220*p),),(start,yy),(end,yy),1 if j%2 else 2)
    s.blit(layer,(0,0))

def blade_trail(s,f,m,u,x,y):
    from characters.zenitsu import animation
    from sprites import skeleton,full,_extent
    if not .29 < u < .86:return
    current=animation(m.slot,u,m)
    if current['tan_style']=='charge':return
    strength=current['tan_power']; fire=current['tan_style'] in ('fire','firewheel','dragon','final','firefall','fireline','flare')
    if strength<.05:return
    b=f.data.rig.get('scale',1.0);d=f.facing
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    def endpoints(t):
        pose=full(animation(m.slot,t,m)); J=skeleton(pose)
        offy=-_extent(J)*b if pose['ground'] else -36
        hand=J['hf']; ang=math.radians(pose.get('sword_angle',-52));vx,vy=math.cos(ang),math.sin(ang)
        def T(q):return (round(x+q[0]*b*d),round(y+offy+q[1]*b))
        return T(off(hand,vx*9,vy*9)),T(off(hand,vx*44,vy*44))
    step=.025 if m.active<20 else min(.013,.7/max(1,m.active))
    samples=[endpoints(max(.29,u-step*i)) for i in range(10,-1,-1)]
    dark,light=(255,177,22),(255,242,127)
    if current['tan_style'] in ('dash','zigzag','dragon'):
        dark,light=(35,142,255),(168,236,255)
    for j in range(len(samples)-1):
        a,b0=samples[j];c,d0=samples[j+1];fade=(j+1)/len(samples)*strength
        # Skip discontinuities at a change of animation pose.
        if math.dist(b0,d0)>75:continue
        pygame.draw.polygon(layer,dark+(round(140*fade),),[a,b0,d0,c])
        pygame.draw.polygon(layer,light+(round(200*fade),),[lerp(a,b0,.65),b0,d0,lerp(c,d0,.65)])
        pygame.draw.line(layer,(255,255,244,round(225*fade)),b0,d0,max(1,round(2*fade)))
    s.blit(layer,(0,0))

def fighter_layer(s,f,frame,cam,gy):
    if f.data.id=='kaigaku':
        from renders.kaigaku_render import fighter_layer as dark_layer
        return dark_layer(s,f,frame,cam,gy)
    if f.data.id!='zenitsu':return False
    from characters.zenitsu import animation,spec
    from player import phase_u
    from settings import GROUND_Y
    x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;m=f.move if f.state=='attack' else None
    if m and spec(m.slot):
        u=phase_u(m,max(0,f.move_f));pose=animation(m.slot,u,m);style=pose['tan_style'];p=pose['tan_power'];phase=pose['tan_phase'];rng=random.Random(17+f.move_f//2)
        if style in ('dash','zigzag','dragon'):
            from sprites import render_pose,full,clip_canvas_width,CH
            cw=clip_canvas_width(f.data.rig)
            frame=render_pose(f.data.rig,full(pose),canvas=(cw,CH),anchor=(cw//2,gy))
            if d<0:frame=pygame.transform.flip(frame,True,False)
        layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        if p>.025:
            alpha=round(240*p)
            if style=='charge' or (u<1/3 and style in ('dash','zigzag','dragon')):
                for i in range(5):
                    a=i*math.tau/5+phase*2;bolt(layer,(x+math.cos(a)*12,y-38+math.sin(a)*20),(x+math.cos(a+.4)*34,y-38+math.sin(a+.4)*45),rng,2,alpha,6,blue=i%2==0)
                pygame.draw.ellipse(layer,(255,199,28,alpha),(round(x-30),round(y-8),60,12),2)
            if style in ('dash','zigzag','dragon') and (u>=1/3 or f.move_f>=m.startup-2) and u<.73:
                # Golden dash ribbons and layered afterimages, like the supplied video.
                for j in range(4,0,-1):
                    ghost=frame.copy();ghost.set_alpha(round(p*(78-j*12)));s.blit(ghost,(round(x-frame.get_width()/2-d*j*18),round(y-gy)))
                for j in range(10):
                    yy=y-28-rng.uniform(-15,23);end=x+d*rng.uniform(20,85);start=end-d*rng.uniform(48,126)
                    col=(70,176,255) if j%3==0 else (255,181+rng.randrange(45),35)
                    pygame.draw.line(layer,col+(alpha,),(round(start),round(yy)),(round(end),round(yy)),rng.randint(1,3))
                for j in range(3 if style!='dragon' else 6):
                    yy=y-32+j*4;bolt(layer,(x-d*85,yy),(x+d*(75 if style!='dragon' else 140),yy+rng.uniform(-25,10)),rng,3 if style=='dragon' else 2,alpha,11,blue=j%2==0)
            if style=='pillar' and u>=1/3:
                for j in range(4):bolt(layer,(x+d*(35+j*8),y-4),(x+d*(27+j*8),y-128+rng.randrange(22)),rng,3,alpha,12)
                pygame.draw.ellipse(layer,(255,208,64,alpha),(round(x+d*48-40),round(y-10),80,16),2)
            if style not in ('charge','dash','zigzag','dragon') and u>=.28:
                angle=-1.85+math.sin(phase*math.tau*2)*.6
                crescent(layer,x+d*16,y-42,d,43,34,angle,2.65,p)
                if style in ('cross','zigzag','dragon'):crescent(layer,x+d*23,y-40,d,51,38,.7,-2.85,p*.8)
            s.blit(layer,(0,0))
            if style not in ('dash','zigzag','dragon'):
                blade_trail(s,f,m,u,x,y)
    s.blit(frame,(round(x-frame.get_width()/2),round(y-gy)))
    return True

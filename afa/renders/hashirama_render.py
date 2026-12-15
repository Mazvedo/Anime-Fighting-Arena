"""Original pixel-art renderers for Hashirama's reference-inspired techniques."""
import math
import random
import pygame
from settings import GROUND_Y

DARK=(53,43,32); BARK=(122,91,60); MID=(157,119,77); LIT=(190,151,99)

def draw_hair(s,pose,scale,T,head,front=False):
    """Uses exactly the shared Madara armor/body; only head details differ."""
    hx,hy=head; dark=(31,33,27); mid=(49,53,39); shine=(72,77,55)
    def pt(x,y):return tuple(round(v) for v in T((hx+x,hy+y)))
    def poly(pts,c,edge=True):
        ps=[pt(*p) for p in pts];pygame.draw.polygon(s,c,ps)
        if edge:pygame.draw.lines(s,(24,25,25),True,ps,max(1,round(scale)))
    def ln(pts,c,w=1):pygame.draw.lines(s,c,False,[pt(*p) for p in pts],max(1,round(w*scale)))
    if not front:
        sweep=max(-3,min(8,pose.get('lean',0)*.15))
        def flow(pts):return [(x-sweep*max(0,y)/45,y) for x,y in pts]
        poly(flow([(-9,-9),(-6,-14),(2,-16),(9,-10),(9,0),(1,11),(-3,23),(-7,34),(-9,46),(-15,44),(-18,50),(-19,43),(-26,47),(-23,36),(-26,39),(-21,23),(-17,9),(-13,-3)]),dark)
        for pts in [[(-10,-5),(-6,3),(-9,18),(-16,39),(-21,44),(-15,22)], [(-4,2),(1,4),(-3,21),(-9,40),(-13,43),(-10,23)]]:poly(flow(pts),mid,False)
        for pts in [[(-8,-8),(-11,5),(-16,22),(-21,38)],[(-2,-5),(-4,10),(-9,27),(-12,38)]]:ln(flow(pts),shine,.85)
    else:
        # Rounded swept crown, no Madara fringe: face and forehead protector stay visible.
        poly([(-9,3),(-12,-6),(-9,-12),(-4,-15),(2,-15),(7,-13),(10,-8),(8,-5),(2,-6),(-3,-5),(-5,2),(-7,9)],dark)
        poly([(-8,-8),(-4,-13),(2,-13),(7,-10),(3,-9),(-4,-9),(-8,0)],mid,False)
        ln([(-7,-9),(-3,-12),(3,-12),(6,-10)],shine)
        poly([(-5,-6),(8,-6),(8,-2),(-5,-1)],(39,41,40))
        poly([(-1,-6),(7,-6),(7,-2),(-1,-2)],(179,187,190))
        ln([(0,-5),(6,-5)],(224,230,225))
        ln([(2,-4),(4,-4),(4,-3),(3,-3),(3,-4),(5,-5)],(65,70,66),.7)
        poly([(-7,-3),(-4,-2),(-5,6),(-8,12),(-9,7)],dark)

def _shape(s,points,c,edge=DARK,w=2):
    pts=[(round(x),round(y)) for x,y in points];pygame.draw.polygon(s,c,pts)
    if edge:pygame.draw.lines(s,edge,True,pts,w)

def _line(s,pts,c,w=2):pygame.draw.lines(s,c,False,[(round(x),round(y)) for x,y in pts],max(1,round(w)))
def _circle(s,c,x,y,r,w=0):pygame.draw.circle(s,c,(round(x),round(y)),max(1,round(r)),w)
def _ellipse(s,c,x,y,w,h):pygame.draw.ellipse(s,c,(round(x),round(y),max(1,round(w)),max(1,round(h))))

def _limb(s,pts,width,colors=(DARK,BARK,MID,LIT)):
    # Tapered angular branch/bark plates with longitudinal grain.
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        dx,dy=b[0]-a[0],b[1]-a[1];l=max(1,math.hypot(dx,dy));nx,ny=-dy/l,dx/l
        w0=width*(1-.63*i/max(1,len(pts)-1));w1=width*(1-.63*(i+1)/max(1,len(pts)-1))
        def off(p,k):return (p[0]+nx*k,p[1]+ny*k)
        _shape(s,[off(a,w0),off(b,w1),off(b,-w1),off(a,-w0)],colors[1],colors[0])
        _shape(s,[off(a,-w0*.76),off(b,-w1*.7),off(b,w1*.28),off(a,w0*.35)],colors[2],None)
        _line(s,[off(a,-w0*.4),off(b,-w1*.42)],colors[3],2)
        _line(s,[off(a,w0*.63),off(b,w1*.5)],colors[0],1)

def _dust(s,x,y,a,width=150):
    q=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    for i in range(22):
        f=(a*.023+i*.139)%1;xx=x+(i-10.5)*width/19+math.sin(i*11)*9;yy=y-f*24
        r=8+f*18;_ellipse(q,(174,155,124,int(105*math.sin(math.pi*f))),xx-r,yy-r*.35,2*r,r*.7)
    s.blit(q,(0,0))

def _debris(s,x,y,a,w=150):
    for i in range(20):
        u=(a*.035+i*.173)%1; ang=i*2.399; xx=x+math.cos(ang)*w*u*.75;yy=y-100*math.sin(math.pi*u)
        r=3+(i%5); _shape(s,[(xx-r,yy+2),(xx-r*.4,yy-r),(xx+r,yy-r*.45),(xx+r*.8,yy+r)],(111,94,76),(55,48,40),1)

def _leaves(s,x,y,r,a=0):
    for i in range(10):
        ang=i*2.399;rr=r*(.18+(i%4)*.16);px=x+math.cos(ang)*rr;py=y+math.sin(ang)*rr*.45
        _ellipse(s,(45,80,45),px-r*.34,py-r*.23,r*.75,r*.49)
        _ellipse(s,(77,119,59),px-r*.28,py-r*.22,r*.56,r*.35)
        _ellipse(s,(112,150,72),px-r*.24,py-r*.2,r*.35,r*.19)

def _flower(s,x,y,r,a=0):
    for i in range(7):
        ang=-math.pi+(i+.5)*math.pi/7;dx=math.cos(ang);dy=math.sin(ang)
        tx=x+dx*r;ty=y+dy*r;mx=x+dx*r*.56;my=y+dy*r*.56
        _shape(s,[(x,y),(mx-dy*r*.23,my+dx*r*.23),(tx,ty),(mx+dy*r*.22,my-dx*r*.22)],(171,64,98),(94,48,58),1)
        _shape(s,[(x,y),(mx-dy*r*.12,my+dx*r*.12),(tx,ty),(mx,my)],(237,139,150),None)
    _ellipse(s,(95,118,49),x-r*.23,y-3,r*.46,8)

def _roots(s,x,base,w,a,tall=False):
    g=min(1,(a+1)/10);g=1-(1-g)**2
    for i in range(7):
        angle=math.pi+(i+.5)*math.pi/7;span=w*(.42+.14*math.sin(i*4)**2);dx=math.cos(angle)*span;dy=math.sin(angle)*span*(1.55 if tall else .85)
        pts=[(x+dx*.12,base+3),(x+dx*.42*g,base+dy*.36*g),(x+dx*.8*g-8,base+dy*.7*g),(x+dx*g,base+dy*g)]
        _limb(s,pts,12 if tall else 9)
        if i%2==0:_limb(s,[pts[1],(pts[2][0]+10,pts[2][1]+2),(pts[2][0]+20,pts[2][1]-13)],5)
    _dust(s,x,base,a,w*1.15);_debris(s,x,base,a,w*.7)

def _tree(s,x,base,a):
    g=max(.04,min(1,(a+1)/10));top=base-224*g
    _roots(s,x,base,120,a)
    for sign in (-1,1):
        pts=[(x+sign*9,base),(x+sign*35,base-50*g),(x-sign*16,base-100*g),(x+sign*25,base-151*g),(x+sign*47,top+25*g)]
        _limb(s,pts,20)
        for i in (2,3):
            tx=pts[i][0]+sign*(40+i*5);ty=pts[i][1]-32*g
            _limb(s,[pts[i],(tx-sign*12,ty+8), (tx,ty)],9)
            if g>.6:_leaves(s,tx,ty,27*g)
    if g>.5:
        for i in (-1,0,1):_leaves(s,x+i*45,top+17+abs(i)*12,43*g)

def _dome(s,x,base,a):
    g=min(1,(a+1)/10);r=76*g
    pts=[(x+math.cos(math.pi+i*math.pi/28)*r,base+math.sin(math.pi+i*math.pi/28)*r*1.05) for i in range(29)]
    _shape(s,pts+[(x+r,base+2),(x-r,base+2)],(82,84,73),(42,43,37),2)
    for i in range(9):
        ang=math.pi+(i+.5)*math.pi/9;xx=x+math.cos(ang)*r;yy=base+math.sin(ang)*r*1.05
        _limb(s,[(x+(i-4)*r*.18,base),(xx*.5+x*.5,(yy+base)*.5-12*g),(xx,yy)],8,((38,41,35),(104,105,90),(139,138,119),(168,163,139)))
    _dust(s,x,base,a,160)

def _forest(s,x,base,a,flowers=False):
    g=min(1,(a+1)/(18 if flowers else 14));width=560*g
    for j in range(7):
        sign=-1 if j%2 else 1; xx=x+sign*width*(.16+(j%4)*.105); yy=base-32-(j%3)*25
        pts=[(x-sign*width*.5,base+10),(x-sign*width*.15,base-28*g),(xx,yy-30*g),(xx+sign*80*g,yy-75*g)]
        _limb(s,pts,23-(j%3)*3)
        for k in (1,2,3):
            px,py=pts[k];_leaves(s,px,py-9,30*g)
            if flowers and g>.65 and (j+k)%2==0:_flower(s,px,py-18,35*max(.1,min(1,(a-12)/12)))
    if flowers:
        q=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        for j in range(90):
            u=(a*.009+j*.173)%1;xx=x+(j%15-7)*36+math.sin(u*5+j)*25;yy=base-u*180
            _circle(q,(255,237,102,int(110*math.sin(math.pi*u))),xx,yy,2+j%3)
        for j in range(4):_ellipse(q,(255,242,146,30),x-240+j*65,base-130+j*13,300,85)
        s.blit(q,(0,0))
    _dust(s,x,base,a,500)

def _dragon(s,x,y,a,face=1,r=1):
    g=min(1,(a+1)/10);g=max(.1,g);k=r*g
    pts=[(x+face*(u-1)*230*k,y+math.sin(u*math.pi*2.2+a*.065)*31*k+(1-u)*65*k) for u in [i/12 for i in range(13)]]
    cols=((47,48,37),(102,108,84),(151,153,123),(185,182,144));_limb(s,pts,19*k,cols)
    for j,(px,py) in enumerate(pts[1:-1]):
        _shape(s,[(px-11*k,py-7*k),(px-face*17*k,py-27*k),(px+8*k,py-8*k)],cols[2],cols[0],1)
    hx,hy=pts[-1]
    def t(v):return [(hx+face*px*k,hy+py*k) for px,py in v]
    _shape(s,t([(-38,12),(-45,-9),(-29,-22),(-27,-40),(-14,-24),(3,-38),(3,-18),(28,-14),(42,-2),(36,9),(17,13),(33,22),(7,27),(-15,18)]),cols[1],cols[0])
    _shape(s,t([(-28,-8),(-19,-20),(-7,-10),(9,-17),(31,-8),(36,-2),(14,4),(-2,2),(-14,10)]),cols[2],None)
    _shape(s,t([(0,2),(15,-1),(12,5),(3,7)]),(56,43,28),None)
    _line(s,t([(5,2),(12,2)]),(255,201,81),2)
    _shape(s,t([(12,12),(34,7),(24,15),(30,20),(8,19)]),cols[0],None)
    for px in (13,22,29):_shape(s,t([(px,10),(px+4,10),(px+1,15)]),(222,213,173),None)
    for v in [[(-26,-13),(-18,-1),(-8,13)],[(-13,-17),(-4,-8),(1,-3)],[(18,-8),(27,-4),(32,1)]]:_line(s,t(v),cols[0],1)

def _gates(s,x,base,a):
    g=min(1,(a+1)/15);g=1-(1-g)**3
    for j,col in enumerate([(121,52,51),(52,111,66),(48,73,124)]):
        cx=x+(j-1)*76;top=base-185*g-12*j
        _shape(s,[(cx-42,base),(cx-42,top+22),(cx+42,top+22),(cx+42,base)],(54,48,42))
        _shape(s,[(cx-44,base),(cx-44,top+26),(cx-33,top+26),(cx-33,base)],col)
        _shape(s,[(cx+32,base),(cx+32,top+26),(cx+44,top+26),(cx+44,base)],col)
        _shape(s,[(cx-55,top+30),(cx-34,top+9),(cx,top-12),(cx+34,top+9),(cx+55,top+30)],(114,94,71))
        for k in range(7):_line(s,[(cx,top-8),(cx-48+k*16,top+27)],(181,153,102),1)
        _shape(s,[(cx-28,top+31),(cx-17,top+18),(cx+17,top+18),(cx+28,top+31),(cx+24,top+88),(cx+13,top+114),(cx-13,top+114),(cx-24,top+88)],col)
        for sign in (-1,1):
            _shape(s,[(cx+sign*12,top+31),(cx+sign*35,top+6),(cx+sign*27,top+42)],col)
            _shape(s,[(cx+sign*4,top+52),(cx+sign*22,top+43),(cx+sign*20,top+57),(cx+sign*7,top+61)],(231,211,153),(38,39,38),1)
        _shape(s,[(cx-17,top+76),(cx+17,top+76),(cx+12,top+106),(cx-12,top+106)],(29,29,28))
        for k in range(5):_line(s,[(cx-12+k*6,top+78),(cx-12+k*6,top+91)],(212,195,157),3)
        for k in range(4):_line(s,[(cx-28,top+121+k*11),(cx+28,top+121+k*11)],col,5)
    _dust(s,x,base,a,280);_debris(s,x,base,a,200)

def _giant(s,x,base,a,face=1,buddha=False):
    g=min(1,(a+1)/(24 if buddha else 16));base=base+(1-g)*210
    sc=1.02 if buddha else .96
    def t(pts):return [(x+face*px*sc,base+py*sc) for px,py in pts]
    def sh(pts,col,edge=DARK):_shape(s,t(pts),col,edge,2)
    def ln(pts,col,w=2):_line(s,t(pts),col,w)
    # Massive fan of carved arms in rings, not a glowing circular orb.
    if buddha:
        for row in (2,1,0):
            rad=150+row*41
            for j in range(21):
                ang=math.pi+(j+.25)*math.pi/21
                end=(math.cos(ang)*rad,-122+math.sin(ang)*rad*.8)
                mid=(end[0]*.65,-110+(end[1]+110)*.62)
                _limb(s,t([(0,-124),mid,end]),9-row*1.4,((70,58,36),(132,116,71),(181,164,105),(222,205,143)))
                ex,ey=end;sh([(ex-6,ey+4),(ex-8,ey-6),(ex-4,ey-12),(ex+6,ey-12),(ex+10,ey-4),(ex+6,ey+5)],(177,155,99))
                for k in range(3):ln([(ex-5+k*5,ey-9),(ex-5+k*5,ey-3)],(91,76,46),1)
    else:
        _dragon(s,x-face*110,base-75,a,face,.78)
    col=(124,117,91) if buddha else (118,113,95);light=(174,162,120) if buddha else (165,154,123);shade=(80,78,66)
    sh([(-58,-94),(-12,-115),(38,-101),(63,-57),(53,0),(20,0),(9,-39),(-11,-40),(-29,0),(-68,0),(-70,-26)],col)
    sh([(-58,-95),(-74,-145),(-48,-193),(0,-202),(46,-183),(64,-144),(41,-98),(22,-79),(-31,-80)],col)
    sh([(-49,-174),(-23,-190),(-1,-178),(25,-186),(43,-160),(30,-125),(5,-111),(-25,-117),(-43,-137)],light,None)
    for k in range(4):ln([(-32,-132+k*11),(-9,-124+k*11),(28,-130+k*11)],shade,3)
    # Arm movement varies with attack phase; fingers form a distinct silhouette.
    swing=math.sin(a*.19)*29 if not buddha else math.sin(a*.08)*5
    for sign in (-1,1):
        ex=sign*(83+(.6 if sign==1 else .1)*swing);ey=-101-swing*(1 if sign==1 else -.35)
        _limb(s,t([(sign*39,-174),(sign*68,-145),(ex,ey)]),18,(DARK,col,light,(199,183,141)))
        sh([(ex-15,ey-8),(ex+11,ey-10),(ex+19,ey+1),(ex+14,ey+17),(ex-9,ey+17),(ex-18,ey+8)],col)
        for k in range(3):ln([(ex-9+k*7,ey+4),(ex-8+k*7,ey+14)],shade,2)
    # Carved angular face, ridge and eyes. Long head crown.
    sh([(-26,-196),(-29,-229),(-18,-250),(-5,-256),(13,-251),(26,-229),(24,-200),(11,-189),(-10,-190)],col)
    sh([(-20,-229),(-12,-247),(2,-250),(19,-233),(14,-210),(4,-200),(-12,-207)],light,None)
    for sign in (-1,1):
        sh([(sign*4,-230),(sign*18,-234),(sign*15,-223),(sign*4,-224)],shade,None)
        ln([(sign*6,-226),(sign*13,-228)],(255,227,128),2)
    ln([(-2,-228),(-5,-215),(4,-214)],shade,2);ln([(-11,-206),(0,-208),(12,-206)],shade,2)
    for v in [[(-44,-169),(-51,-145),(-46,-127)],[(37,-164),(45,-148),(37,-130)],[(-45,-63),(-53,-34),(-51,-12)],[(34,-64),(43,-43),(39,-12)]]:ln(v,shade,2)
    _dust(s,x,GROUND_Y,a,240 if not buddha else 450)

def _energy(s,x,y,a,life,huge=False):
    q=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if huge:
        for j in range(9):
            xx=x+(j-4)*58;phase=(a+j*7)%21/21;ww=12+phase*24
            _shape(q,[(xx-ww,GROUND_Y),(xx-ww*.4,y-150),(xx+ww*.5,y-155),(xx+ww,GROUND_Y)],(255,213,40,150),None)
            _shape(q,[(xx-ww*.32,GROUND_Y),(xx-ww*.12,y-150),(xx+ww*.15,y-155),(xx+ww*.32,GROUND_Y)],(255,255,225,235),None)
    for j in range(24):
        ang=j*2.399;u=(a*.065+j*.137)%1;rr=20+u*(140 if huge else 70)
        px=x+math.cos(ang)*rr;py=y+math.sin(ang)*rr*.6
        _line(q,[(px,py),(px+math.cos(ang)*(12+u*18),py+math.sin(ang)*12)],(255,239,132,int(230*(1-u))),2)
    r=22+22*abs(math.sin(a*.22));_circle(q,(255,247,171,180),x,y,r,3)
    s.blit(q,(0,0))

def projectile(s,p,cam,t):
    if not p.data.name.startswith('hashirama:'):return False
    style=p.data.name.split(':',2)[1];x=p.x-cam;a=p.age;face=1 if p.facing>=0 else -1
    base=GROUND_Y; y=p.y;w,h=p.data.size
    # World-space anchors, with a brief fade on the last six ticks.
    q=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    if style=='roots':_roots(q,x,base,w,a)
    elif style=='branch':_roots(q,x,min(base,y+60),w,a,True)
    elif style=='dome':_dome(q,x,base,a)
    elif style=='tree':_tree(q,x,base,a)
    elif style=='dragon':_dragon(q,x,y,a,face,1.05);_dust(q,x,base,a,175)
    elif style in ('forest','flowers'):_forest(q,x,base,a,style=='flowers')
    elif style=='gates':_gates(q,x,base,a)
    elif style in ('golem','buddha'):
        if a>=(24 if style=='buddha' else 16):
            _energy(q,x,y,a,p.data.lifetime,style=='buddha')
            if style=='buddha':_barrage(q,x,y,a,face)
            else:_dragon(q,x,y,a,face,.82)
    else:return False
    # Yellow-white contact flashes only after the technique has connected.
    if getattr(p,'last_hit_age',-999)>=0 and 0<=a-p.last_hit_age<3:
        _energy(q,x,y,a,p.data.lifetime)
    life=getattr(p,'life',p.data.lifetime-a)
    if life<6:q.set_alpha(max(0,round(255*life/6)))
    s.blit(q,(0,0));return True

def _barrage(s,x,y,a,face):
    # Wooden hands sweep from different heights, reaching the target in staggered waves.
    for j in range(7):
        f=((a-24+j*4)%23)/23
        if f>.74:continue
        side=-1 if j%2 else 1; origin=x+side*(160+j*8); oy=25+(j%4)*17
        px=origin+(x-origin)*f/.74;py=oy+(y-oy)*f/.74
        _limb(s,[(origin,oy),((origin+px)/2, (oy+py)/2),(px,py)],12,((71,58,36),(153,125,69),(197,166,91),(240,217,143)))
        _shape(s,[(px-16,py-8),(px+8,py-14),(px+17,py-7),(px+16,py+10),(px+2,py+15),(px-15,py+8)],(196,164,94),(91,75,40))
        for k in range(3):_line(s,[(px-8+k*6,py-8),(px-6+k*6,py+1)],(116,91,48),2)

def background(s,fighters,projectiles,cam):
    for f in fighters:
        if f.data.id!='hashirama' or not f.move or f.state!='attack':continue
        a=f.move_f;slot=f.move.slot
        if slot in ('sp_ult','il_ult','air_sp_ult','air_il_ult','sk_ult','hv_ult','air_hv_ult','cr_ult') and a<f.move.startup:
            q=pygame.Surface(s.get_size(),pygame.SRCALPHA);q.fill((12,19,16,95));s.blit(q,(0,0))
        if slot=='cr_sk':
            x=f.x-cam;y=GROUND_Y-f.alt; q=pygame.Surface(s.get_size(),pygame.SRCALPHA)
            fade=max(0,min(1,a/9,(f.move.total-a)/9))
            for j in range(13):
                dx=(j-6)*5.6;h=31+46*abs(math.sin(j*2.4+a*.13));w=9+(j%3)*2
                _shape(q,[(x+dx-w,y),(x+dx-w*.8,y-h*.46),(x+dx+math.sin(a*.1+j)*8,y-h),(x+dx+w*.6,y-h*.32),(x+dx+w,y)],(148,48,235,int(100*fade)),None)
                _shape(q,[(x+dx-w*.4,y),(x+dx,y-h*.75),(x+dx+w*.5,y)],(237,147,255,int(145*fade)),None)
            for j in range(14):
                u=(a*.035+j*.19)%1;_circle(q,(249,208,255,int(200*(1-u)*fade)),x+math.sin(j*5)*27,y-u*100,2)
            s.blit(q,(0,0))
    for p in projectiles:
        if p.dead or not p.data.name.startswith(('hashirama:golem:','hashirama:buddha:')):continue
        buddha=p.data.name.startswith('hashirama:buddha:');face=p.facing
        x=s.get_width()*.5 if buddha else max(115,min(s.get_width()-115,p.owner.x-cam-face*70))
        q=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        _giant(q,x,GROUND_Y,p.age,face,buddha)
        if p.life<6:q.set_alpha(max(0,round(255*p.life/6)))
        s.blit(q,(0,0))

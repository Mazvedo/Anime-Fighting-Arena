"""Projectile and fighter effects for Subaru Natsuki."""
import math
import logging
import pygame
from settings import GROUND_Y
from renders.subaru_supports import draw as support_sprite


_reported = set()


def _point(pos):
    return tuple(round(float(v)) for v in pos)


def projectile(s, p, cam, t):
    name = getattr(p.data, 'name', '')
    if not name.startswith('subaru:'):
        return False
    # An optional cosmetic effect must not abort the match. Keep the actual
    # projectile and its collision/damage intact, even if SDL rejects a draw.
    try:
        return _projectile(s, p, cam, t)
    except (pygame.error, ValueError, TypeError, OverflowError, IndexError, KeyError, AttributeError) as exc:
        key = (name, type(exc).__name__)
        if key not in _reported:
            _reported.add(key)
            logging.getLogger(__name__).exception('VFX Subaru: %s (frame %s)', name, p.age)
        x, y = _point((p.x - cam, p.y))
        pygame.draw.circle(s, (198, 136, 255), (x, y), 12, 2)
        pygame.draw.circle(s, (248, 239, 255), (x, y), 5)
        return True


def draw_assists(s,match,cam):
    from subaru_assists import ACTORS, CAST, ENTRY
    for cue in getattr(match,'subaru_assists',()):
        for i,kind in enumerate(ACTORS[cue.kind]):
            x,y,d,motion,q=cue.position(cam,s.get_width(),i)
            if motion=='land':
                for j in range(6):
                    dx=(j-2.5)*(5+q*9)
                    pygame.draw.line(s,(226,216,193),_point((x+dx,y-2)),_point((x+dx*1.25,y-3-q*9)),1)
            if motion=='jump':
                for j in range(3):
                    pygame.draw.line(s,(180,177,194),_point((x-d*(12+j*7),y-28+j*9)),_point((x-d*(25+j*9),y-29+j*9)),1)
            support_sprite(s,kind,x,y,(q%52 if motion=='attack' else q),d,1.0,motion=motion)
        if cue.age<CAST and ('ult' in cue.data.name.split(':')[-1]):
            x=round(cue.owner.x-cam);y=round(GROUND_Y-cue.owner.alt-40)
            for r,c in ((24,(67,99,205)),(20,(109,169,255)),(15,(224,245,255))):
                pygame.draw.circle(s,c,(x,y),r,1+int(r==20))
            for j in range(8):
                a=cue.age*.12+j*math.tau/8
                pygame.draw.line(s,(209,232,255),_point((x+19*math.cos(a),y+19*math.sin(a))),_point((x+23*math.cos(a),y+23*math.sin(a))),1)


def backdrop(s,match,cam):
    darkness=0
    for cue in getattr(match,'subaru_assists',()):
        if cue.kind in ('echidna','echidna_big','return','reinhard','reinhard_big'):
            a=cue.age
            darkness=max(darkness,round((238 if cue.kind in ('echidna_big','return') else 190)*min(1,a/12,max(0,(cue.total-a)/14))))
        elif 'ult' in cue.data.name.split(':')[-1] and cue.age<23:
            darkness=max(darkness,round(160*math.sin(math.pi*cue.age/23)))
    if darkness>0:
        l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((4,2,12,max(0,min(255,darkness))));s.blit(l,(0,0))


def _projectile(s,p,cam,t):
    _,kind,slot=p.data.name.split(':',2)
    x=p.x-cam;y=p.y;d=p.facing;age=p.age
    ground=GROUND_Y
    def poly(pts,c,edge=None):
        pts=[_point(pt) for pt in pts];pygame.draw.polygon(s,c,pts)
        if edge:pygame.draw.lines(s,edge,True,pts,1)
    def line(a,b,c,w=1):pygame.draw.line(s,c,_point(a),_point(b),max(1,round(w)))
    def circle(a,r,c,w=0):pygame.draw.circle(s,c,_point(a),max(1,round(r)),max(0,round(w)))
    def arc(cx,cy,r,a,b,col,w=1,ys=1):
        pts=[_point((cx+r*math.cos(a+(b-a)*i/24),cy+ys*r*math.sin(a+(b-a)*i/24))) for i in range(25)]
        pygame.draw.lines(s,col,False,pts,max(1,round(w)))
    fade=min(1,(age+1)/5,max(0,p.life/10))
    if kind in ('rem','duo'):
        # Pale sweeping arcs and blue-white contact flares (no generic ki balls).
        for i in range(3 if kind=='rem' else 5):
            a=age*.32+i*.85
            arc(x,y,27+i*8,-1.2+a,1.6+a,(113,166,219),5,.83)
            arc(x,y,27+i*8,-1.1+a,1.45+a,(244,253,255),2,.83)
        for i in range(7):
            a=i*math.tau/7+age*.09;r=10+(age%7)*4
            line((x+math.cos(a)*r*.5,y+math.sin(a)*r*.5),(x+math.cos(a)*r,y+math.sin(a)*r),(255,240,174),2)
    elif kind=='ram':
        if slot.startswith('air'):
            for i in range(4):
                a=age*.18+i*.7
                arc(x-d*i*19,y,25+i*3,a,a+2.6,(211,216,235),5,.9);arc(x-d*i*19,y,25+i*3,a+.1,a+2.4,(255,255,242),2,.9)
        else:
            # Red-orange fire with bright center and a tapered trail.
            for i in range(12):
                z=age*.24+i*1.74;xx=x-d*(i*5);yy=y+math.sin(z)*14
                r=max(3,20-i*1.25)
                poly([(xx+d*r,yy),(xx,yy-r),(xx-d*r*1.6,yy-r*.4),(xx-d*r,yy+r*.7),(xx,yy+r)],(203,40,26))
                poly([(xx+d*r*.8,yy),(xx,yy-r*.65),(xx-d*r,yy),(xx,yy+r*.65)],(255,153,28))
                circle((xx,yy),r*.35,(255,244,143))
            if getattr(p,'subaru_impact',False):
                for i in range(8):
                    xx=x+(i-3.5)*9;h=35+22*math.sin(age*.23+i)**2;yy=ground
                    poly([(xx-12,yy),(xx-17,yy-h*.32),(xx-5,yy-h*.73),(xx+4,yy-h),(xx+12,yy-h*.6),(xx+17,yy)],(224,65,20))
                    poly([(xx-7,yy),(xx-5,yy-h*.43),(xx+3,yy-h*.72),(xx+10,yy)],(255,206,58))
    elif kind in ('emilia','emilia_big'):
        # Tower of interlocking blue crystal facets, erupting from the floor.
        height=(s.get_height()*1.05 if kind.endswith('big') else s.get_height()*.71)*min(1,(age+1)/10)
        for i in range(13 if kind.endswith('big') else 9):
            a=i*2.399;off=math.sin(a)* (38 if kind.endswith('big') else 27);h=height*(.32+.68*((i*7%13)/12))
            bx=x+off;tip=(bx+math.cos(a)*h*.37,ground-h);w=11+(i%4)*4
            q=[(bx-w,ground-2),(bx-w*.85,ground-h*.36),tip,(bx+w*.68,ground-h*.26),(bx+w,ground-1)]
            poly(q,(136,207,244),(234,253,255));poly([q[0],q[1],tip,(bx,ground-2)],(211,245,255));poly([tip,q[3],q[4],(bx,ground-2)],(78,153,215));line(q[1],tip,(255,255,255),2)
        for i in range(18):
            a=i*2.399;xx=x+math.cos(a)*(15+age%32*2.5);yy=ground-(age*3+i*17)%max(20,round(height));r=3+i%5
            poly([(xx,yy-r*2),(xx+r,yy),(xx,yy+r),(xx-r,yy)],(219,249,255),(255,255,255))
        if p.life<12:
            for i in range(12):
                a=i*2.4;rr=(12-p.life)*6;xx=x+rr*math.cos(a);yy=ground-25-abs(rr*math.sin(a));poly([(xx-5,yy),(xx+3,yy-9),(xx+6,yy+4)],(204,245,255))
    elif kind in ('beatrice','beatrice_big'):
        # White spiralling wind bands and violet concentric magic circles.
        r0=39 if kind=='beatrice' else 75
        for i in range(4):
            r=r0*(.55+i*.19);a=age*.16+i*.85
            arc(x,y,r,a,a+4.8,(117,82,199),5,.8);arc(x,y,r,a+.1,a+4.6,(231,227,255),2,.8)
            arc(x+d*12,y,r*.83,-a,-a+2.8,(255,255,250),2,1.1)
        for i in range(12):
            a=i*math.tau/12+age*.11;circle((x+math.cos(a)*r0,y+math.sin(a)*r0*.8),2,(233,230,255))
    elif kind in ('reinhard','reinhard_big'):
        # Cyan gathering aura, huge ivory blade, vertical white rays and ground flash.
        cx=getattr(p,'subaru_cast_x',p.x)-cam;cy=ground-50
        r=32+min(age,18)*1.8
        for i in range(5):
            a=age*.11+i*math.tau/5;arc(cx,cy,r+i*3,a,a+2.7,(45,171,235),3,.95)
        if age>=4:
            a=-1.6+min(1,age/12)*2.1
            for i in range(3):
                theta=a+i*.28;length=max(145,abs(x-cx)+80)+i*26;tip=(cx+d*math.cos(theta)*length,cy+math.sin(theta)*length)
                poly([(cx-d*25,cy+22),(cx+d*18,cy-18),tip,(cx+d*math.cos(theta-.25)*length*.75,cy+math.sin(theta-.25)*length*.75)],(239,254,255),(255,255,255))
            for j in range(7):
                xx=x+(j-3)*32;line((xx,0),(xx,ground),(216,248,255),1+(j%2))
            for j in range(8):
                xx=x+(j-4)*24;poly([(xx-14,ground),(xx-4,ground-10-j%3*5),(xx+4,ground-3),(xx+15,ground)],(232,251,255))
        if 8<=age<=11:
            flash=pygame.Surface(s.get_size(),pygame.SRCALPHA);flash.fill((244,254,255,75));s.blit(flash,(0,0))
    elif kind in ('echidna','echidna_big','return'):
        # Dark purple silhouettes reach out against the blackened backdrop.
        count=3 if kind=='echidna' else 7
        for i in range(count):
            a=i*math.tau/count+age*.035;rad=45+min(age,20)*2.5;bx=x+math.cos(a)*rad;by=y+math.sin(a)*rad*.7
            # stylized shadow ribbons terminating in five abstract fingers
            pts=[(x,y),(bx-13,by+8),(bx-8,by-8),(bx,by-16),(bx+7,by-8),(bx+14,by+5)]
            poly(pts,(47,13,66),(116,38,159))
            for j in range(5):
                k=(j-2)*5;line((bx+k*.6,by),(bx+k*1.6,by-12-abs(j-2)*3),(101,34,139),3)
        for i in range(8):
            a=i*math.tau/8+age*.09;arc(x,y,16+i*6,a,a+1.8,(129,35,148),2,.75)
    return True


def fighter_fx(s, f, cam):
    if getattr(getattr(f, 'data', None), 'id', '') != 'subaru':
        return
    flash = max(0, min(45, int(getattr(f, 'subaru_revive_flash', 0) or 0)))
    if flash <= 0:
        return
    x = int(f.x - cam)
    y = int(GROUND_Y - f.alt)
    overlay = pygame.Surface(s.get_size(), pygame.SRCALPHA)
    r = 30 + (45 - flash) * 2
    pygame.draw.circle(overlay, (168, 92, 240, max(0, min(120, flash*3))), (x, y-56), r)
    pygame.draw.circle(overlay, (244, 234, 255, max(0, min(180, flash*4))), (x, y-56), max(12, r//2), 2)
    s.blit(overlay, (0,0))

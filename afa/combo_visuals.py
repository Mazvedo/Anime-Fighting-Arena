"""Small, phase-gated cartoon effects for neutral attack animation frames."""
import math
from combo_profiles import ALIASES


def decorate(surface, data, pose, u):
    import pygame
    action=pose.get('combo_visual','')
    if not action or u <= .19 or u >= .83:
        return surface
    pulse=max(0.,min(1.,(u-.19)/.17,(.83-u)/.19))
    if pulse < .05: return surface
    kind=ALIASES.get(action,action)
    char=data.id
    if char=='jotaro':return surface  # Stand renderer anchors its own motion trails.
    # Human boxers and Baki use only subdued motion streaks.
    if char in ('ippo','baki','adam','saitama'): color=(235,235,230)
    elif char=='tanjiro': color=(89,192,255)
    elif action.startswith('frost'): color=(155,230,255)
    elif action.startswith('flame'): color=(255,128,35)
    elif action.startswith('lightning'): color=(155,220,255)
    elif action.startswith('shadow'): color=(74,61,120)
    elif action=='petal': color=(255,165,218)
    else: color=tuple(int(v) for v in data.accent[:3])
    width,height=surface.get_size()
    alpha=round(185*pulse)
    c=(*color,alpha); white=(255,250,233,round(alpha*.8))
    # Anchor on the visible character rather than fixed screen coordinates.
    import sprites
    J=sprites.skeleton(pose); b=float(data.rig.get('scale',1.0)); dy=sprites.GY-sprites._extent(J)*b if pose.get('ground',True) else sprites.GY-36
    def point(p):return (round(width/2+p[0]*b),round(dy+p[1]*b))
    kick=kind in ('kick','backkick','highkick','sweep','knee')
    joint='toeb' if kind=='backkick' else 'toef' if kick else 'hb' if kind in ('cross','upper') else 'hf'
    x,y=point(J[joint]); layer=pygame.Surface((width,height),pygame.SRCALPHA)
    # Use silhouettes for clone echoes and quick-step effects only, not extra hits.
    if action.startswith(('clone','dodge','flash')):
        ghost=surface.copy();ghost.set_alpha(round(55*pulse)); out=pygame.Surface((width,height),pygame.SRCALPHA)
        out.blit(ghost,(-14,0));out.blit(surface,(0,0));surface=out
    if char in ('shanks','gol_d_roger') and kind in ('slash','riseslash','downslash','thrust'):
        # Haki as a stylized layered crescent: dark outline, crimson middle,
        # tiny gold-white highlight. Different arc shape for each captain.
        r=round((27 if char=='shanks' else 34)*pulse+6)
        start=-1.8 if kind=='riseslash' else -.85 if kind=='slash' else -1.1
        arc=[(round(x+math.cos(start+i*.19)*r),round(y+math.sin(start+i*.19)*r)) for i in range(13)]
        pygame.draw.lines(layer,(32,15,26,alpha),False,arc,5)
        pygame.draw.lines(layer,(234,31,51,alpha),False,arc,3)
        pygame.draw.lines(layer,white,False,arc,1)
        for i in range(3):
            xx=x+8+i*9; yy=y-10+i*7
            pygame.draw.lines(layer,(244,43,64,alpha),False,[(xx-9,yy-6),(xx,yy),(xx-3,yy+4),(xx+10,yy+7)],1)
    elif char=='matsumoto' and (kind in ('slash','riseslash','downslash','thrust') or pose.get('matsumoto_ash')):
        for i in range(30):
            a=i*2.399+u*6; r=5+(i%9)*3+8*pulse
            px=round(x+math.cos(a)*r);py=round(y+math.sin(a)*r*.65)
            pygame.draw.circle(layer,(180+i%3*18,177+i%3*18,193+i%3*12,alpha), (px,py), 1+i%2)
    elif char=='nikola_tesla':
        for i in range(5):
            a=i*math.tau/5+u*5; dx,dy=math.cos(a),math.sin(a); r=14+15*pulse
            pts=[(x,y),(round(x+dx*r*.4-dy*4),round(y+dy*r*.4+dx*4)),(round(x+dx*r*.6+dy*4),round(y+dy*r*.6-dx*4)),(round(x+dx*r),round(y+dy*r))]
            pygame.draw.lines(layer,(58,233,255,alpha),False,pts,3);pygame.draw.lines(layer,(255,238,106,alpha),False,pts,1)
    elif char=='kizaru':
        r=round(7+15*pulse)
        pts=[(x-r*2,y),(x-4,y-3),(x,y-r),(x+4,y-3),(x+r*2,y),(x+4,y+3),(x,y+r),(x-4,y+3)]
        pygame.draw.polygon(layer,(255,218,43,alpha),pts)
        pygame.draw.circle(layer,(255,255,226,alpha),(x,y),max(2,r//4))
        for i in range(3):pygame.draw.line(layer,(255,227,80,alpha),(x-r*2-i*5,y+i*3),(x,y+i*3),1)
    elif char=='power':
        r=round(9+18*pulse)
        arc=[(round(x+math.cos(-1.5+i*.22)*r),round(y+math.sin(-1.5+i*.22)*r)) for i in range(13)]
        pygame.draw.lines(layer,(123,17,39,alpha),False,arc,5)
        pygame.draw.lines(layer,(247,52,83,alpha),False,arc,2)
        pygame.draw.lines(layer,(255,193,173,alpha),False,arc,1)
    elif action=='petal':
        for i in range(10):
            a=i*2.4+u*4; r=8+2*i
            pygame.draw.ellipse(layer,c,(round(x+math.cos(a)*r),round(y+math.sin(a)*r),5,3))
    elif action in ('gravity','quake','frogpalm','nenpalm','doublepulse','shadowpalm','smashpalm','lightningpalm','blackkick'):
        for i in range(2):
            r=round(8+i*7+9*pulse);pygame.draw.circle(layer,c,(x,y),r,1+i)
    elif action.startswith(('lightning','smash')) or char=='deku':
        for j in range(3):
            pts=[(x-9+j*5,y+8),(x-4+j*5,y-3),(x-9+j*5,y-6),(x+5+j*5,y-17)]
            pygame.draw.lines(layer,c,False,pts,2)
    elif action.startswith('bow'):
        pygame.draw.line(layer,c,(x-10,y),(x+24,y-6),3);pygame.draw.line(layer,white,(x-7,y),(x+24,y-6),1)
    elif char in ('ippo','baki','adam','saitama'):
        for i in range(2):pygame.draw.line(layer,c,(x-13-i*3,y-4+i*7),(x+3,y-4+i*7),1)
    elif kind in ('slash','riseslash','downslash','thrust') or kick:
        r=round((19 if kick else 23)*pulse+5); a= -1.2 if kind in ('riseslash','highkick') else -.65
        pts=[(round(x+math.cos(a+j*.17)*r),round(y+math.sin(a+j*.17)*r)) for j in range(12)]
        pygame.draw.lines(layer,c,False,pts,3);pygame.draw.lines(layer,white,False,pts,1)
    else:
        for i in range(3):pygame.draw.line(layer,c,(x-16-i*3,y-5+i*5),(x+4,y-5+i*5),2)
    surface.blit(layer,(0,0));return surface

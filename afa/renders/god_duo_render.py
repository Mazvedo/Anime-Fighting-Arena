"""Original VFX: purple destruction, blue-white angelic light and cosmic flashes."""
import math
import pygame
from settings import GROUND_Y

def attack_frame(f,bank):
    import sprites
    m=f.move
    if not m or m.rehit<=0 or not m.startup<=f.move_f<m.startup+m.active:return None
    seq=f.data.poses[m.slot]; idx=(f.move_f-m.startup)//m.rehit; last=f.move_f+m.rehit>=m.startup+m.active
    pose=seq[-2] if last else seq[1+idx%(len(seq)-2)]
    if not hasattr(bank,'_temp_cache'):bank._temp_cache={}
    key=(f.data.id,'duo',m.slot,idx%(len(seq)-2),last,f.facing)
    if key not in bank._temp_cache:
        cw=f.data.rig.get('canvas_w',sprites.CW)
        frame=sprites.render_pose(f.data.rig,sprites.full(pose),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        if f.facing<0:frame=pygame.transform.flip(frame,True,False)
        bank._temp_cache[key]=frame
    return bank._temp_cache[key]

def burst(surf,x,y,r,core,glow,t):
    r=max(3,int(r)); x,y=int(x),int(y)
    pygame.draw.circle(surf,glow,(x,y),r)
    pygame.draw.circle(surf,core,(x,y),max(2,int(r*.62)))
    for i in range(8):
        a=i*math.pi/4+t*.13; b=a+.45
        pts=[(x+math.cos(a)*r*.5,y+math.sin(a)*r*.5),(x+math.cos(a+.18)*r*1.35,y+math.sin(a+.18)*r*1.35),(x+math.cos(b)*r*.5,y+math.sin(b)*r*.5)]
        pygame.draw.polygon(surf,glow,pts)
        pygame.draw.line(surf,core,pts[0],pts[1],1)

def projectile(surf,p,cam,t):
    if not p.data.name.startswith('duo:'):return False
    style=p.data.name.split(':',2)[1]; core,glow=p.data.colors; x=int(p.x-cam); y=int(p.y); w,h=p.data.size; a=p.age
    width,height=surf.get_size(); pulse=.92+.08*math.sin(a*.5)
    if style=='hakai':
        r=max(6,int(min(w,h)*.42));pygame.draw.circle(surf,(79,14,123),(x,y),r+5);pygame.draw.circle(surf,glow,(x,y),r,3);pygame.draw.circle(surf,core,(x,y),r//2)
        for j in range(12):
            ang=j*2.399+a*.12;rr=r*(1.2+(j%3)*.24);xx=x+math.cos(ang)*rr;yy=y+math.sin(ang)*rr
            pygame.draw.circle(surf,glow,(round(xx),round(yy)),2+j%2)
    elif style in ('blade','arrow','laser','electric','dash','impact','tails','shield','sonic','cards','rush'):
        d=p.facing;r=max(6,min(w,h)*.45)
        def ln(a,b,c,n=2):pygame.draw.line(surf,c,a,b,n)
        if style=='arrow':
            ln((x-d*w*.48,y),(x+d*w*.48,y),glow,5);ln((x-d*w*.48,y),(x+d*w*.48,y),core,2)
            pygame.draw.polygon(surf,core,[(x+d*w*.5,y),(x+d*w*.24,y-8),(x+d*w*.24,y+8)])
        elif style=='laser':
            for j in (-1,0,1):ln((x-d*w*.48,y+j*5),(x+d*w*.48,y+j*5),glow,4);ln((x-d*w*.48,y+j*5),(x+d*w*.48,y+j*5),core,1)
        elif style=='electric':
            for j in range(3):
                pts=[(x+d*(i-4)*w/9,y+(j-1)*h*.3+math.sin(i*2+a*.7+j)*8) for i in range(9)]
                pygame.draw.lines(surf,glow,False,pts,4);pygame.draw.lines(surf,core,False,pts,1)
        elif style=='cards':
            for j in range(5):
                xx=x+(j-2)*w*.17;yy=y+math.sin(a*.3+j)*h*.26;ang=a*.2+j;pts=[(xx+math.cos(ang)*i-math.sin(ang)*k,yy+math.sin(ang)*i+math.cos(ang)*k) for i,k in ((-6,-12),(6,-12),(6,12),(-6,12))];pygame.draw.polygon(surf,glow,pts);pygame.draw.polygon(surf,core,pts,2)
        elif style in ('shield','sonic'):
            for j in range(4):
                rr=max(3,r*(.45+j*.23));xx=x+d*j*8 if style=='sonic' else x
                pygame.draw.ellipse(surf,glow,(round(xx-rr),round(y-rr),round(rr*2),round(rr*2)),3);pygame.draw.ellipse(surf,core,(round(xx-rr+2),round(y-rr+2),max(1,round(rr*2-4)),max(1,round(rr*2-4))),1)
        elif style=='tails':
            for j in (-1,0,1):
                pts=[(x+d*(i-4)*w/9,y+j*h*.25+math.sin(i*.8+a*.3+j)*8) for i in range(9)];pygame.draw.lines(surf,glow,False,pts,5);pygame.draw.lines(surf,core,False,pts,2);burst(surf,*pts[-1],8,core,glow,a)
        elif style=='blade':
            for j in range(3):
                yy=y+(j-1)*h*.25;pygame.draw.polygon(surf,glow,[(x-d*w*.4,yy-13),(x+d*w*.42,yy),(x-d*w*.35,yy+9),(x+d*w*.19,yy)]);ln((x-d*w*.3,yy-8),(x+d*w*.34,yy),core,2)
        else:
            burst(surf,x,y,r,core,glow,a)
            for j in range(5):ln((x-d*w*.5,y+(j-2)*8),(x-d*w*.15,y+(j-2)*8),glow,2)
    elif style=='pillar':
        r=int(w*.5*pulse)
        for factor,c in ((1.,glow),(.78,(151,230,255)),(.50,core)):
            half=max(2,int(r*factor)); pygame.draw.polygon(surf,c,[(x-half,-10),(x+half,-10),(x+int(half*.85),y+45),(x-int(half*.85),y+45)])
        burst(surf,x,y+15,r*.8,core,glow,a)
        for j in range(8):
            xx=x-r+((j*29+a*11)%max(1,2*r)); pygame.draw.line(surf,core,(xx,(a*13+j*49)%height),(xx,((a*13+j*49)%height)-40),2)
    elif style=='beam':
        end=x+int(p.facing*p.cur_len); left=min(x,end); length=max(1,abs(end-x)); hh=int(h*pulse)
        for factor,c in ((1.,glow),(.75,(245,65,238)),(.44,core)):
            thick=max(2,int(hh*factor));pygame.draw.rect(surf,c,(left,y-thick//2,length,thick),border_radius=thick//2)
        for j in range(7):
            xx=x+p.facing*((a*17+j*83)%max(1,length));pygame.draw.ellipse(surf,core,(xx-7,y-hh//2,14,hh),2)
        burst(surf,x,y,hh*.55,core,glow,a)
    elif style=='rain':
        for j in range(9):
            xx=x+int((j%3-1)*w*.35); yy=y-int(h*.6)+int((a*13+j*43)%int(h*1.2));burst(surf,xx,yy,19,core,glow,a+j)
    elif style=='vortex':
        r=int(w*.45)
        for j in range(7):
            xx=x-int(p.facing*j*12);yy=y-int(j*12)
            pygame.draw.ellipse(surf,glow,(xx-r//2,yy-r//2,r,r),5);pygame.draw.ellipse(surf,core,(xx-r//2+3,yy-r//2+3,r-6,r-6),2)
        burst(surf,x,y,r*.32,core,glow,a)
    elif style=='sun':
        r=int(min(w,h)*.48*min(1,.40+a/24)); pygame.draw.circle(surf,(232,57,15),(x,y),r);pygame.draw.circle(surf,glow,(x,y),int(r*.94));pygame.draw.circle(surf,(255,171,34),(x,y),int(r*.78))
        for j in range(36):
            ang=j*2.399+a*.017;rad=r*(.35+(j%7)*.085);xx=x+int(math.cos(ang)*rad);yy=y+int(math.sin(ang)*rad)
            pygame.draw.circle(surf,(255,222,80),(xx,yy),max(2,int(r*.12)),2)
        pygame.draw.circle(surf,core,(x,y),int(r*.26));pygame.draw.circle(surf,core,(x,y),r,3)
    elif style in ('burst','final'):
        r=int(min(w,h)*.32*pulse)
        for j in range(5 if style=='final' else 3):
            xx=x+int(math.cos(a*.23+j*2.4)*r*.58);yy=y+int(math.sin(a*.30+j*2.4)*r*.55)
            burst(surf,xx,yy,r*.58,core,(224,48,245) if p.owner.data.id in ('whis','vados','awamo','sour','camparri','cognac','cukatail','korn','mojito','kusu','marcarita','martinu') and j%2 else glow,a+j)
        if style=='final':
            for j in range(3):
                rr=int(r*(1.25+j*.45));pygame.draw.circle(surf,(163,206,255),(x,y),rr,2)
    else:
        r=int(min(w,h)*.5*pulse);burst(surf,x,y,r,core,glow,a)
        pygame.draw.circle(surf,core,(x,y),r+4,1)
    return True

def backdrop(surf,fighters):
    for f in fighters:
        if f.data.id not in ('bills','iwan', 'helles', 'mosco', 'quitela', 'arak', 'champa', 'liquiir', 'sidra', 'rumoosh', 'belmod', 'giin','whis','vados','awamo','sour','camparri','cognac','cukatail','korn','mojito','kusu','marcarita','martinu') or not f.move or f.state!='attack':continue
        m=f.move
        if m.slot not in ('sp_ult','il_ult','air_sp_ult','air_il_ult','sk_ult','air_sk_ult','cr_ult','ult','hv_ult','air_hv_ult'):continue
        w,h=surf.get_size();layer=pygame.Surface((w,h),pygame.SRCALPHA);layer.fill((6,0,18,150 if f.data.id=='bills' else 175))
        surf.blit(layer,(0,0))

def fighter_layer(surf,f,frame,cam,gy):
    if f.data.id not in ('bills','iwan', 'helles', 'mosco', 'quitela', 'arak', 'champa', 'liquiir', 'sidra', 'rumoosh', 'belmod', 'giin','whis','vados','awamo','sour','camparri','cognac','cukatail','korn','mojito','kusu','marcarita','martinu'):return False
    x=int(f.x-cam);y=int(GROUND_Y-f.alt);d=f.facing;m=f.move
    if m and f.state=='attack':
        t=f.move_f; c=f.data.rig.get('aura',(216,53,245)) if f.data.rig.get('god_duo')=='bills' else (155,225,255)
        if m.slot=='cr_sk' and m.startup<=t<m.startup+m.active:
            layer=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
            pts=[(x-35,y),(x-43,y-29),(x-31,y-58),(x-18,y-101),(x-5,y-82),(x+9,y-112),(x+30,y-65),(x+41,y-25),(x+32,y)]
            pygame.draw.polygon(layer,(*c,135),pts);pygame.draw.lines(layer,(*c,245),False,pts,3);surf.blit(layer,(0,0))
        if m.rehit>0 and m.startup<=t<m.startup+m.active:
            for j in range(5 if f.data.id in ('whis','vados','awamo','sour','camparri','cognac','cukatail','korn','mojito','kusu','marcarita','martinu') else 3):
                yy=y-26-(j*19+t*3)%51;xx=x+d*(22+(j*17+t*5)%61)
                pygame.draw.line(surf,c,(xx-d*30,yy),(xx,yy),3);pygame.draw.line(surf,(252,249,255),(xx-d*17,yy),(xx,yy),1)
    surf.blit(frame,(x-frame.get_width()//2,y-gy))
    if m and f.state=='attack' and m.projectile and m.projectile.name.startswith('duo:arrow:') and f.move_f<=m.startup+3:
        pts=[(x+d*(32+15*math.sin(i*math.pi/16)),y-50+32*math.cos(i*math.pi/16)) for i in range(17)]
        pygame.draw.lines(surf,(248,202,74),False,pts,4);pygame.draw.lines(surf,(255,251,226),False,pts,1);pygame.draw.lines(surf,(250,231,165),False,[pts[0],(x+d*13,y-50),pts[-1]],1)
    return True


def hakai_particles(s,f,tick,cam):
    age=tick-getattr(f,'hakai_erased_tick',tick)
    if not 0<=age<30:return
    x,y=getattr(f,'hakai_erased_pos',(f.x,GROUND_Y-f.alt-44));x-=cam
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);fade=1-age/30
    for i in range(48):
        a=i*2.399;rr=8+age*(.4+(i%7)*.09);xx=x+math.cos(a)*rr;yy=y+math.sin(a)*rr-1.2*age
        pygame.draw.circle(layer,(220,146,255,round(235*fade)),(round(xx),round(yy)),max(1,round(3*fade)))
    s.blit(layer,(0,0))

"""Sprites de invocação e efeitos em coordenadas do mundo, exclusivos de Megumi."""
import math
import os
import pygame
from settings import GROUND_Y

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'shikigami')
_cache = {}

def art(name, age, direction=1):
    index = int(age // 5) % 4
    key = (name, index, direction < 0)
    if key not in _cache:
        frame = pygame.image.load(os.path.join(ROOT, f'{name}_{index}.png'))
        if direction < 0:
            frame = pygame.transform.flip(frame, True, False)
        _cache[key] = frame
    return _cache[key]

def stamp(surf, name, age, direction, x, feet, reveal=1.0):
    frame = art(name, age, direction)
    h = max(1, int(frame.get_height() * max(0, min(1, reveal))))
    surf.blit(frame, (int(x-frame.get_width()/2), int(feet-h)), (0,0,frame.get_width(),h))

def shadow(surf, x, y, width, age=0):
    width = max(8,int(width))
    x,y = int(x),int(y)
    pygame.draw.ellipse(surf,(14,11,29),(x-width//2,y-7,width,14))
    pygame.draw.ellipse(surf,(54,26,96),(x-width//2,y-7,width,14),2)
    for i in range(5):
        px=x+int(math.sin(i*2.7+age*.16)*width*.42)
        py=y-8-int((age*2+i*9)%22)
        pygame.draw.polygon(surf,(36,22,65),[(px-3,py),(px+2,py-7),(px+4,py+2)])

def bolt(surf,x,y,tx,ty,age):
    pts=[(int(x),int(y))]
    for i in range(1,8):
        q=i/8
        pts.append((int(x+(tx-x)*q+math.sin(age+i*9)*8),int(y+(ty-y)*q+math.cos(age+i*13)*8)))
    pts.append((int(tx),int(ty)))
    pygame.draw.lines(surf,(91,23,200),False,pts,7)
    pygame.draw.lines(surf,(198,78,255),False,pts,4)
    pygame.draw.lines(surf,(251,239,255),False,pts,1)

def projectile(surf,p,cam,t):
    d=p.data; x=int(p.x-cam); y=int(p.y); age=p.age; direction=p.facing
    if getattr(d,'megumi_hold',False):
        sx=int(p.start_x-cam-direction*14); sy=int(p.start_y+34)
        shadow(surf,sx,sy,75,age)
        stamp(surf,'toad',age,direction,sx,sy,min(1,age/5,p.life/6))
        mouth=(sx+direction*29,sy-25)
        tip=(x,y)
        if p.last_hit_age>=0 and p.life<10:
            q=max(0,p.life/10);tip=(int(mouth[0]+(x-mouth[0])*q),int(mouth[1]+(y-mouth[1])*q))
        points=[mouth]+[(int(mouth[0]+(tip[0]-mouth[0])*i/8),int(mouth[1]+(tip[1]-mouth[1])*i/8+math.sin(i*1.1+age*.2)*3)) for i in range(1,8)]+[tip]
        pygame.draw.lines(surf,(92,39,81),False,points,10)
        pygame.draw.lines(surf,(220,119,173),False,points,7)
        pygame.draw.lines(surf,(253,187,218),False,points,2)
        if getattr(p,'megumi_captured',False) and p.life>=10:
            for j in range(5):
                rect=(x-17,y-27+j*10,34,15)
                pygame.draw.ellipse(surf,(89,36,76),rect,7)
                pygame.draw.ellipse(surf,(225,130,185),rect,4)
        return True
    if d.megumi_form=='beam':
        end=x+direction*int(p.cur_len)
        pygame.draw.ellipse(surf,(58,11,118),(x-13,y-33,26,66),4)
        pygame.draw.line(surf,(85,28,167),(x,y),(end,y),30)
        pygame.draw.line(surf,(171,54,247),(x,y),(end,y),17)
        pygame.draw.line(surf,(246,209,255),(x,y),(end,y),5)
        bolt(surf,x,y,end,y,age)
        return True
    if d.megumi_form=='mahoraga':
        feet=GROUND_Y; reveal=min(1,age/29,p.life/20)
        shadow(surf,x,feet,112,age)
        stamp(surf,'mahoraga',age,direction,x,feet,reveal)
        if age>=30 and (age-30)%35<8 and p.life>=20:
            rect=(x-75,y-63,150,126)
            pygame.draw.arc(surf,(239,244,252),rect,.2+age*.08,2.5+age*.08,5)
        return True
    if d.megumi_form=='rabbits':
        for i in range(8):
            xx=x+direction*((i%4)*25-38);yy=y+17-(i//4)*17-int(abs(math.sin(age*.18+i))*12)
            stamp(surf,'rabbit',age+i*2,direction,xx,yy,min(1,age/5,p.life/8))
        return True
    if d.megumi_form=='domain':
        shadow(surf,x,GROUND_Y,290,age)
        for i in range(5):
            xx=x-130+i*65
            pygame.draw.polygon(surf,(26,15,49),[(xx-12,GROUND_Y),(xx+6,GROUND_Y-30-int(abs(math.sin(age*.2+i))*55)),(xx+18,GROUND_Y)])
        stamp(surf,'dog',age,direction,x-65,GROUND_Y,min(1,age/8,p.life/8))
        stamp(surf,'nue',age,-direction,x+70,GROUND_Y-55,min(1,age/8,p.life/8))
        bolt(surf,x+60,GROUND_Y-100,x,y,age)
        return True
    if d.megumi_divine_dog:
        feet=y+25
        shadow(surf,x,feet,105,age)
        stamp(surf,'dog',age,direction,x,feet,min(1,age/6,p.life/6))
        if age%12<4:
            pygame.draw.arc(surf,(191,92,252),(x-38,y-30,77,66),-.9,1.4,3)
        return True
    if d.megumi_nue or d.megumi_nue_storm:
        stamp(surf,'nue',age,direction,x,y+40,min(1,age/6,p.life/6))
        bolt(surf,x-direction*36,y-8,x+direction*38,y+25,age)
        if d.megumi_nue_storm: bolt(surf,x,y-15,x+direction*20,y+49,age+3)
        return True
    if d.megumi_trunk_water_jet or d.megumi_max_elephant or d.megumi_flood_wave:
        if d.megumi_trunk_water_jet:
            base=p.owner.x-direction*62-cam; feet=GROUND_Y
            # Mesmo ponto de origem e alcance usado pela hitbox do jato.
            hx=p.owner.x-direction*62+direction*int(84*.44)
            x0=hx+direction*(int(84*.76)+6)-cam; y0=GROUND_Y-52-84*.14-int(84*.22)+6
            tx=getattr(p,'last_tip_x',p.owner.x+direction*240)-cam;ty=getattr(p,'last_tip_y',y0)
        else:
            base=x-direction*35;feet=y+60;x0=x+direction*34;y0=y+15;tx=x+direction*105;ty=y+40
        shadow(surf,base,feet,146,age);stamp(surf,'elephant',age,direction,base,feet,min(1,age/7,p.life/8))
        pts=[(int(x0+(tx-x0)*i/9),int(y0+(ty-y0)*i/9+math.sin(i*1.2+age*.35)*5)) for i in range(10)]
        pygame.draw.lines(surf,(31,104,218),False,pts,24)
        pygame.draw.lines(surf,(76,203,255),False,pts,16)
        pygame.draw.lines(surf,(232,251,255),False,pts,6)
        for i in range(8):
            q=((age+i*7)%43)/43; px=x0+(tx-x0)*q;py=y0+(ty-y0)*q+math.sin(i+age*.2)*17
            pygame.draw.circle(surf,(232,251,255),(int(px),int(py)),2+i%3)
        return True
    return False

def fighter_layer(surf,f,frame,cam,gy):
    """Retorna True somente quando o lutador está submerso na sombra."""
    if f.data.id not in ('megumi','sukuna_shinjuku') or f.state!='attack' or f.move is None:return False
    if f.data.id=='sukuna_shinjuku':
        from characters.sukuna_shinjuku import is_shadow_slot
        if not is_shadow_slot(f.move.slot):return False
    slot=f.move.slot; age=f.move_f; x=int(f.x-cam); feet=int(GROUND_Y-f.alt)
    if slot=='f_sp':
        shadow(surf,x,feet,72,age)
        if 3<=age<f.move.startup:return True
        if f.move.startup<=age<f.move.startup+6:
            pygame.draw.arc(surf,(168,82,255),(x-27,feet-88,59,89),.15,2.8,4)
    if slot=='f_ult' and age<48:
        # Os dois clones usam a mesma silhueta animada do lutador, colorida em sombra.
        silhouette=pygame.mask.from_surface(frame).to_surface(setcolor=(27,19,48,255),unsetcolor=(0,0,0,0))
        reveal=min(1,(age+1)/8,(48-age)/7); h=max(1,int(silhouette.get_height()*reveal))
        for i,offset in enumerate((-34,35)):
            xx=x+f.facing*(offset+int(math.sin(age*.38+i*math.pi)*12));shadow(surf,xx,feet,48,age)
            # Draw only the visible top part while emerging/sinking, keeping the bottom at ground.
            visible=max(1,int(gy*reveal))
            surf.blit(silhouette,(xx-frame.get_width()//2,feet-visible),(0,0,frame.get_width(),visible))
    if (slot=='sp_ult' or (f.data.id=='sukuna_shinjuku' and slot in ('hv_ult','air_hv_ult'))) and age<f.move.startup:
        shadow(surf,x+f.facing*50,feet,110,age)
        for j in range(8):
            a=j*math.tau/8+age*.1
            pygame.draw.circle(surf,(181,99,255),(int(x+f.facing*50+math.cos(a)*48),int(feet-8+math.sin(a)*11)),2)
    if f.data.id=='sukuna_shinjuku' and f.move.projectile and age<f.move.startup:
        shadow(surf,x+f.facing*28,feet,75,age)
    return False


def backdrop(surf, fighters):
    active=next((f for f in fighters if f.state=='attack' and f.move and ((f.data.id=='megumi' and f.move.slot in ('sk_ult','sp_ult')) or (f.data.id=='sukuna_shinjuku' and f.move.slot in ('hv_ult','air_hv_ult')))),None)
    if active is None:return
    age=active.move_f
    if age>active.move.startup+6:return
    overlay=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
    overlay.fill((11,5,30,155))
    w,h=surf.get_size()
    for i in range(7):
        y=int((i*59+age*4)%h)
        pygame.draw.line(overlay,(117,45,211,130),(0,y),(w,y),4)
        pygame.draw.line(overlay,(225,182,255,190),(0,y+1),(w,y+1),1)
    surf.blit(overlay,(0,0))

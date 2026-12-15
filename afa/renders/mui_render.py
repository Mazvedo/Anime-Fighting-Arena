"""Animações e VFX do MUI em espaço de mundo; não altera outros lutadores."""
import math
import pygame
from settings import GROUND_Y
from characters.mui_video import RUSHES, BEAM_PHASE, ORB_PHASE

def phase(f):
    m=f.move
    if not m or f.state!='attack' or m.slot not in RUSHES:return None
    if not m.startup <= f.move_f < m.startup+m.active:return None
    return (f.move_f-m.startup)//m.rehit

def attack_frame(f,bank):
    import sprites
    m=f.move; idx=phase(f)
    if m and f.state=='attack' and m.slot=='cr_sp' and m.startup<=f.move_f<m.startup+m.projectile.lifetime:
        # Mantém as mãos estendidas enquanto a rajada existe.
        cw=f.data.rig.get('canvas_w',sprites.CW)
        key=('mui_kame_hold',f.facing<0)
        if not hasattr(bank,'_temp_cache'):bank._temp_cache={}
        if key not in bank._temp_cache:
            p=dict(f.data.poses[m.slot][1],ground=True,leg_f=(37,8),leg_b=(-39,-12))
            frame=sprites.render_pose(f.data.rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
            if f.facing<0:frame=pygame.transform.flip(frame,True,False)
            bank._temp_cache[key]=frame
        return bank._temp_cache[key]
    if idx is None:return None
    air=m.slot.startswith('air_'); keys=f.data.poses[m.slot]
    within=(f.move_f-m.startup)%m.rehit
    mode='beam' if idx>=BEAM_PHASE.get(m.slot,999) else 'orb' if idx>=ORB_PHASE.get(m.slot,999) else 'rush'
    if mode=='beam':
        p=dict(keys[0],lean=20,arm_f=(87,90),arm_b=(85,90),leg_f=(37,8),leg_b=(-39,-12))
    elif mode=='orb':
        p=dict(keys[0],lean=-6,arm_f=(170,175) if idx<12 else (90,90),arm_b=(20,110))
    else:
        distinct=m.slot in ('hv','sk','ult')
        strike=keys[1+idx] if distinct else keys[1+idx%4]
        # O golpe aparece no frame do acerto; entre acertos volta à preparação.
        p=dict(strike if within<m.rehit-1 else keys[0])
    p['ground']=not air
    cw=f.data.rig.get('canvas_w',sprites.CW)
    key=('mui_video',m.slot,mode,idx if m.slot in ('hv','sk','ult') else idx%4,within==m.rehit-1,idx<12,f.facing<0)
    if not hasattr(bank,'_temp_cache'):bank._temp_cache={}
    if key not in bank._temp_cache:
        frame=sprites.render_pose(f.data.rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        if f.facing<0:frame=pygame.transform.flip(frame,True,False)
        bank._temp_cache[key]=frame
    return bank._temp_cache[key]

def backdrop(surf,fighters):
    for f in fighters:
        if f.data.id!='mui_goku' or f.state!='attack' or not f.move:continue
        if f.move.slot not in ('sp_ult','sk_ult','air_sp_ult','air_sk_ult','f_ult'):continue
        if f.move_f>=f.move.startup+f.move.active:continue
        w,h=surf.get_size(); layer=pygame.Surface((w,h),pygame.SRCALPHA);layer.fill((0,14,38,90))
        idx=phase(f)
        if idx is not None and idx<BEAM_PHASE.get(f.move.slot,999) and idx<ORB_PHASE.get(f.move.slot,999):
            for j in range(14):
                y=(j*31+f.move_f*4)%h; x=(j*89-f.move_f*35*f.facing)%w
                pygame.draw.line(layer,(125,218,255,135),(x,y),(x-f.facing*(85+j%4*36),y),1+j%3)
        surf.blit(layer,(0,0))

def fighter_layer(surf,f,frame,cam,gy):
    if f.data.id!='mui_goku':return False
    x=int(f.x-cam);y=int(GROUND_Y-f.alt);d=f.facing;m=f.move;idx=phase(f)
    if idx is not None and idx<BEAM_PHASE.get(m.slot,999) and idx<ORB_PHASE.get(m.slot,999):
        # Linhas breves do movimento, sem aura envolvendo o corpo.
        if m.slot not in ('hv','sk','ult'):
            for j in range(3):
                yy=y-25-j*16; xx=x-d*(24+j*9)
                pygame.draw.line(surf,(235,242,250),(xx,yy),(xx-d*(22+j*8),yy),1+j%2)
    surf.blit(frame,(x-frame.get_width()//2,y-gy))
    if idx is None:return True
    if idx>=BEAM_PHASE.get(m.slot,999):
        frac=min(1,(idx-BEAM_PHASE[m.slot]+1)/4)
        start=(x+d*32,y-47)
        # Ponta fora da tela para não encerrar a rajada no meio da arena.
        edge=surf.get_width()+96 if d>0 else -96
        distance=max(0,(edge-start[0])*d)
        end=(start[0]+d*distance,start[1]+int(distance*.26) if m.slot.startswith('air_') else start[1])
        draw_full_beam(surf,start,end,94,frac)
    elif idx>=ORB_PHASE.get(m.slot,999):
        q=idx-ORB_PHASE[m.slot];r=min(58,22+q*5);cx=x+d*(15 if q<2 else 66);cy=y-(118 if q<2 else 48)
        pygame.draw.circle(surf,(85,176,255),(cx,cy),r+5,3)
        pygame.draw.circle(surf,(211,228,255),(cx,cy),r)
        pygame.draw.circle(surf,(249,248,255),(cx,cy),max(1,r-5))
        for j in range(9):
            a=j*2.4+f.move_f*.13;rr=r*.75;px=int(cx+math.cos(a)*rr);py=int(cy+math.sin(a)*rr)
            pygame.draw.circle(surf,(189,188,239),(px,py),max(2,r//12))
    elif m.slot in ('hv','sk','ult') and (f.move_f-m.startup)%m.rehit<2:
        if m.slot=='hv':
            # Linhas brancas curtas junto ao punho, variando a altura.
            yy=y-48+(idx%3-1)*8
            for j in range(3):
                pygame.draw.line(surf,(245,248,255),(x+d*(24+j*5),yy+j*4),(x+d*(57+j*5),yy+j*4),2)
        elif m.slot=='sk':
            # Arco de chute, acima ou abaixo conforme a etapa.
            cy=y-(28 if idx==0 else 52 if idx in (1,3) else 66)
            points=[(int(x+d*(15+43*math.cos(a))),int(cy+33*math.sin(a))) for a in [(-1.15+j*.22) for j in range(11)]]
            pygame.draw.lines(surf,(245,248,255),False,points,3)
        elif idx==9:
            # Rastro ascendente exclusivo do golpe final.
            points=[(int(x+d*(20+17*math.sin(j*.27))),y-20-j*9) for j in range(10)]
            pygame.draw.lines(surf,(242,248,255),False,points,4)
    return True

def draw_full_beam(surf,start,end,height,fade=1.0):
    for ratio,col in ((1.0,(16,96,240)),(.80,(29,172,255)),(.57,(83,224,255)),(.35,(230,252,255))):
        ww=max(2,int(height*ratio*fade))
        pygame.draw.line(surf,col,start,end,ww)
        pygame.draw.circle(surf,col,end,ww//2)
    pygame.draw.circle(surf,(99,216,255),start,max(4,int(height*.35*fade)))
    pygame.draw.circle(surf,(245,255,255),start,max(3,int(height*.25*fade)))

def projectile(surf,p,cam,t):
    if p.owner.data.id!='mui_goku':return False
    if p.data.name=='Kamehameha azul' and p.is_continuous_beam:
        start=(int(p.x-cam),int(p.y))
        end=(start[0]+p.facing*int(p.cur_len),start[1])
        draw_full_beam(surf,start,end,p.data.size[1],min(1,p.life/9))
        return True
    if p.data.name!='Onda de pressão branca':return False
    x=int(p.x-cam);y=int(p.y);d=p.facing
    for i in range(5):
        w=18-i*3;ln=75+i*14;yy=y+(i-2)*3
        pygame.draw.line(surf,(215,237,255),(x-d*ln,yy),(x+d*45,yy),max(1,w))
    pygame.draw.line(surf,(255,255,255),(x-d*78,y),(x+d*67,y),12)
    return True

"""Arcade visual effects, drawn in sprite coordinates."""
import math
import pygame

def decorate(frame, slot, u):
    w,h=frame.get_size(); x=w//2; y=290-45
    special=any(k in slot for k in ('sp','sk','ult')); ultimate='ult' in slot
    low=slot.startswith('cr_'); air=slot.startswith('air_')
    if low: y+=18
    if air: y-=15
    layer=pygame.Surface((w,h),pygame.SRCALPHA)
    purple=slot in ('sp_ult','air_sp_ult','cr_sk','sk_ult','air_sk_ult')
    c=(175,45,255) if purple else (35,240,125) if special else (155,220,255)
    def slash(cx,cy,a,r,t,alpha):
        dx,dy=math.cos(a),math.sin(a); nx,ny=-dy,dx
        for width,col in [(t,(*c,int(alpha*.55))),(t*.48,(*c,alpha)),(t*.17,(250,255,255,alpha))]:
            pts=[(cx-dx*r,cy-dy*r),(cx+nx*width-dx*r*.15,cy+ny*width-dy*r*.15),(cx+dx*r,cy+dy*r),(cx-nx*width*.3,cy-ny*width*.3)]
            pygame.draw.polygon(layer,col,pts)
    def pulse(center,span): return max(0,1-abs(u-center)/span)
    spin=slot in ('sk','f_ult','air_sp','cr_ult')
    wave=slot in ('f_sk','air_sk','f_lp')
    kicks=slot.endswith('lk') or 'combo_lk' in slot
    centers=(.34,.52,.68) if ultimate else (.43,.62) if special else (.43,)
    for j,center in enumerate(centers):
        f=pulse(center,.19 if special else .15)
        if not f: continue
        alpha=int(255*f); a=(-.85,.8,-.15)[j%3]
        if spin:
            for k in range(3):
                rect=pygame.Rect(x-48-k*7,y-15-k*4,96+k*14,30+k*8)
                start=u*8+k*.9
                pygame.draw.arc(layer,(*c,alpha),rect,start,start+2.7,4)
                pygame.draw.arc(layer,(245,255,250,alpha),rect,start,start+2.7,1)
        elif kicks:
            slash(x+23,y+15,-.12,26,5,alpha)
        elif wave:
            slash(x+25+int(45*u),y,-1.1,42,12,alpha)
        else:
            slash(x+18,y,a,65 if ultimate else 47 if special else 32,12 if ultimate else 7,alpha)
            if special: slash(x+23,y,-a,43,5,alpha)
        for k in range(18 if special else 6):
            ang=k*2.399; r=(12+k*3)*(1-f*.5); px=x+18+math.cos(ang)*r; py=y+math.sin(ang)*r*.65
            pygame.draw.line(layer,(*c,alpha),(px,py),(px+math.cos(ang)*6,py+math.sin(ang)*6),1)
    if ultimate and .15<u<.88:
        f=math.sin(math.pi*(u-.15)/.73); alpha=int(230*f)
        for j in range(5):
            a=j*math.tau/5+u*2; pts=[(x+math.cos(a)*i*12+math.sin(i*5+j+u*30)*5,y+math.sin(a)*i*10) for i in range(1,7)]
            pygame.draw.lines(layer,(245,35,95,alpha),False,pts,3); pygame.draw.lines(layer,(255,190,220,alpha),False,pts,1)
        if purple:
            for j in range(12):
                a=j*math.tau/12; r=25+35*f; px=x+math.cos(a)*r; py=y+math.sin(a)*r*.8
                pygame.draw.circle(layer,(*c,int(65*f)),(px,py),int(9+9*f))
    if not air and special and .3<u<.75:
        f=pulse(.48,.27)
        for j in range(9):
            dx=(j-4)*12; py=290-int((8+j%3*5)*f)
            pygame.draw.line(layer,(220,255,245,int(180*f)),(x+dx,289),(x+dx*1.3,py),2)
    frame.blit(layer,(0,0)); return frame

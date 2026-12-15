"""Tapered cel-style wind streaks, green gate flashes and orange contact stars.
No filled energy spheres. Rendered exclusively for Rock Lee's L attacks.
"""
import math
import random
import pygame

def _poly(s,c,pts):pygame.draw.polygon(s,c,[(round(x),round(y)) for x,y in pts])
def ribbon(s,x,y,rx,ry,a,b,tilt,col,width):
    co,si=math.cos(tilt),math.sin(tilt)
    outer=[];inner=[]
    for j in range(23):
        q=j/22;t=a+(b-a)*q; taper=max(.05,math.sin(q*math.pi))**.65
        for pts,sgn in ((outer,1),(inner,-1)):
            xx=math.cos(t)*(rx+sgn*width*taper/2); yy=math.sin(t)*(ry+sgn*width*taper/2)
            pts.append((x+xx*co-yy*si,y+xx*si+yy*co))
    _poly(s,col,outer+inner[::-1])

def streak(s,x,y,dx,dy,length,width,col):
    l=max(.001,math.hypot(dx,dy));dx/=l;dy/=l;nx,ny=-dy,dx
    _poly(s,col,[(x-dx*length,y-dy*length),(x-dx*length*.23+nx*width,y-dy*length*.23+ny*width),(x,y),(x-dx*length*.23-nx*width,y-dy*length*.23-ny*width)])

def decorate(frame,pose,J,T,anchor):
    style=pose.get('lee_style');phase=pose.get('lee_phase');power=pose.get('lee_power',0)
    if not style or power<=.025:return frame
    u=pose['lee_u']; rng=random.Random(int(u*720)+len(style)*73)
    chest=T(J['chest']);x,y=chest; w,h=frame.get_size(); base=pygame.Surface((w,h),pygame.SRCALPHA);front=pygame.Surface((w,h),pygame.SRCALPHA)
    gate_mode = pose.get('lee_gate_mode') == 'eight'
    green=style in ('dash','whirl','cross','aircross','airwheel') and not gate_mode
    col=(255,170,150) if gate_mode else (64,244,102) if green else (204,244,229)
    alpha=round(245*power)
    if gate_mode:
        # Sem aura verde grande: nos golpes L usamos apenas rastros quentes e leves flashes brancos.
        for j in range(5):
            ang=-0.55 + j*0.27 + math.sin(u*5.2+j)*0.08
            streak(front, x+math.cos(ang)*14, y+math.sin(ang)*10, math.cos(ang), math.sin(ang), 10+8*power, 1.0, (255,250,244,max(18,alpha-70)))
    if phase=='prep':
        if green:
            for j in range(13):
                xx=x+rng.uniform(-22,22); yy=y+rng.uniform(-35,27)
                streak(base,xx,yy,-.12,-1,14+rng.random()*38,1.8,(*col,alpha))
                streak(base,xx,yy,-.12,-1,12,0.6,(235,255,230,alpha))
        ribbon(base,x,y+28,36,9,0,math.tau-.14,0,(240,255,243,alpha),4)
    elif phase=='hit':
        q=(u-1/3)*3;ang=q*math.tau*3
        xx,yy=T(J['toef'] if pose.get('lee_limb')=='foot' else J['hf'])
        if style in ('wheel','whirl','airwheel','fall','sweep'):
            for j in range(3):
                r=40+j*8;tilt=(.08 if style=='sweep' else -.4 if style!='fall' else 1.15)+j*.08
                ribbon(base,x+8,y+(24 if style=='sweep' else 0),r,r*.53,ang+j*.3,ang+j*.3+4.6,tilt,(*col,alpha//(j+1)),8-j*2)
            ribbon(front,x+8,y+(24 if style=='sweep' else 0),42,21,ang+.2,ang+3.7,-.4 if style!='fall' else 1.15,(252,255,245,alpha),3)
        if style in ('dash','cross','aircross','rise','meteor','airmeteor'):
            vertical=style=='rise' or (style in ('cross','aircross','meteor','airmeteor') and q>.35)
            dx,dy=(.28,-1) if vertical else (1,-.13)
            if pose.get('lee_last'):dx,dy=.5,1
            for j in range(11):
                ox=rng.uniform(-30,30);oy=rng.uniform(-22,22)
                streak(base,x+ox+dx*34,y+oy+dy*24,dx,dy,45+rng.random()*48,1.2+rng.random()*2.2,(12,28,24,alpha//2))
                streak(base,x+ox+dx*37,y+oy+dy*27,dx,dy,40+rng.random()*32,1.3,(*col,alpha))
            if style in ('cross','aircross'):
                for tilt in (-.86,.78):
                    ribbon(front,x+24,y-3,53,12,ang,ang+3.5,tilt,(*col,alpha),7)
                    ribbon(front,x+24,y-3,53,12,ang,ang+3.5,tilt,(248,255,236,alpha),2.4)
        # narrow curved trail follows the animated limb, not an energy ball
        ribbon(front,xx-9,yy,25,13,ang,ang+3.8,-.35,(255,255,245,alpha),4)
    else:
        for j in range(9):
            xx=x+rng.uniform(-40,40);yy=anchor[1]-rng.uniform(2,14)
            streak(base,xx,yy,1 if xx>x else -1,-.2,8+rng.random()*17,1.5,(191,182,164,alpha))
        ribbon(base,x,anchor[1]-5,45,9,0,math.tau-.2,0,(240,235,218,alpha),3)
    base.blit(frame,(0,0));base.blit(front,(0,0));return base

def impact(s,x,y,age,life,direction,final):
    q=min(1,age/life);a=round(255*(1-q));r=(48 if final else 23)*(.7+.6*q)
    layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    for j in range(3):
        pts=[]
        for i in range(16):
            ang=i*math.pi/8+q*.3;rr=r*(1-j*.25)*(1 if i%2==0 else .17)
            pts.append((x+math.cos(ang)*rr,y+math.sin(ang)*rr))
        _poly(layer,((238,67,26,a),(255,179,58,a),(255,255,232,a))[j],pts)
    for j in range(9 if final else 5):
        ang=j*2.399+direction*.3;dx,dy=math.cos(ang),math.sin(ang)
        streak(layer,x+dx*r*1.5,y+dy*r*1.5,dx,dy,r*.68,1.8,(255,218,110,a))
    if final:ribbon(layer,x,y,r*1.35,r*.72,0,math.tau-.13,.2,(255,255,245,a),3)
    s.blit(layer,(0,0))

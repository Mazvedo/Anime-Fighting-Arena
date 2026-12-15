"""Mayuri projectile / VFX renderer."""
import math, pygame
from renders.sakura_render import line, poly, circle, ellipse
from characters.mayuri import spec, pose_at, PROJ

GREEN=(126,228,86); GREEN2=(216,255,178); PURPLE=(138,82,165); PURPLE2=(90,48,122)
CYAN=(86,214,255); WHITE=(252,255,255); GOLD=(246,206,76); GOLD2=(255,241,176); BLACK=(23,24,31); RED=(204,79,110)

def arc(s,x,y,rx,ry,a,b,c,w=2):
    pts=[(x+rx*math.cos(a+(b-a)*i/36), y+ry*math.sin(a+(b-a)*i/36)) for i in range(37)]
    for p,q in zip(pts,pts[1:]): line(s,c,p,q,w)

def burst_bubbles(s,x,y,r,t,n=14,col=GREEN,col2=GREEN2):
    for i in range(n):
        a=i*2.399+t*.05; d=(.25+((i*37+t*3)%100)/100)*r
        px=x+math.cos(a)*d; py=y+math.sin(a)*d*.65
        rr=2+(i%4)*1.5
        circle(s,(*col,120),px,py,rr+2); circle(s,(*col2,210),px,py,rr,1)

def rays(s,x,y,r,t,col=CYAN):
    for i in range(10):
        a=(i-3.5)*.18 + math.sin(t*.04+i)*.06
        ln=r*(.5+(i%3)*.25)
        line(s,col,(x-r*.2,y+(i-4)*2),(x+math.cos(a)*ln,y+math.sin(a)*ln),2+i%2)
        line(s,WHITE,(x-r*.1,y+(i-4)*2),(x+math.cos(a)*ln*.78,y+math.sin(a)*ln*.78),1)

def goddess_face(s,x,y,scale=1.0):
    ellipse(s,(255,244,177,45),x,y,78*scale,90*scale)
    for j in range(5):
        arc(s,x,y,84*scale+j*9,96*scale+j*10,0,math.tau,(*GOLD,120-j*18),2)
    pts=[]
    for i in range(16):
        a=i*math.tau/16-math.pi/2; rr=(100 if i%2==0 else 75)*scale
        pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
    poly(s,(*GOLD2,52),pts)
    ellipse(s,BLACK,x,y-6*scale,20*scale,28*scale)
    ellipse(s,(250,241,235),x,y-6*scale,4*scale,10*scale)
    circle(s,GOLD,x-8*scale,y-10*scale,3*scale); circle(s,GOLD,x+8*scale,y-10*scale,3*scale)
    line(s,RED,(x-10*scale,y+6*scale),(x+10*scale,y+6*scale),3)

def effect(s,k,x,y,w,h,t,d=1):
    f=max(.14,min(1,(t+4)/12));r=min(w,h)*.48*f
    if k=='poison':
        for j in range(3):
            arc(s,x-d*w*.15,y,w*.35*f+j*12,h*.26*f+j*7,-1.2 if d>0 else 1.9,1.2 if d>0 else 4.3,(80,200,70) if j<2 else WHITE,3-j)
        burst_bubbles(s,x+d*w*.1,y,r*.9,t,18)
    elif k=='needle':
        rays(s,x,y,r*1.2,t)
        for i in range(6):
            ox=x-d*w*.35+i*14*d; oy=y+(i-3)*4
            poly(s,WHITE,[(ox,oy),(ox+d*22,oy-3),(ox+d*22,oy+3)])
            line(s,CYAN,(ox-d*2,oy),(ox+d*17,oy),2)
    elif k=='lance':
        for j in range(4):
            arc(s,x,y,w*.42*f-j*4,h*.18*f-j*2,-.3 if d>0 else 2.8,.3 if d>0 else 3.48,CYAN if j<3 else WHITE,5-j)
        rays(s,x+d*w*.2,y,r,t)
    elif k=='field':
        for j in range(4):
            ellipse(s,(*GREEN,80-j*10),x,y+h*.28,w*(.24+j*.12)*f,8+j*5,2)
        burst_bubbles(s,x,y,r*.95,t,24)
        for i in range(6): arc(s,x,y,w*.15+i*18,h*.14+i*13,t*.08+i,t*.08+i+1.4,PURPLE,2)
    elif k=='serum':
        ellipse(s,(*PURPLE2,140),x,y+h*.3,w*.34*f,9,0); ellipse(s,(*PURPLE,220),x,y+h*.3,w*.24*f,6,1)
        for i in range(8):
            poly(s,RED,[(x+(i-4)*10,y+h*.28),(x+(i-4)*10+5,y-h*.12-(i%3)*8),(x+(i-4)*10+10,y+h*.28)])
        burst_bubbles(s,x,y,r*.75,t,10,(240,162,198),(255,230,240))
    elif k=='burst':
        burst_bubbles(s,x,y,r,t,28)
        for i in range(5): arc(s,x,y,r*(.45+i*.15),r*(.22+i*.12),t*.07+i,t*.07+i+4.8,PURPLE if i%2 else GREEN,3)
    elif k=='goddess':
        goddess_face(s,x+d*w*.02,y-h*.05,1.0+.15*math.sin(t*.05))
        for i in range(5):
            line(s,GOLD,(x-w*.55,y+(i-2)*18),(x+w*.55,y+(i-2)*10),2+i%2)
        burst_bubbles(s,x,y+h*.14,r*.5,t,16,(255,228,126),(255,248,205))
    else:
        burst_bubbles(s,x,y,r*.8,t,12)

def frame(data,slot,u):
    import sprites
    m=data.moves[slot]; k=spec(slot)[1]; p=pose_at(slot,u,m)
    cw=sprites.clip_canvas_width(data.rig); g=sprites.GY; c=cw//2; H=sprites.CH; t=u*m.total
    body=sprites.render_pose(data.rig,p,canvas=(cw,H),anchor=(c,g)); out=pygame.Surface((cw,H),pygame.SRCALPHA)
    if k in ('dash','rush') and .12<u<.84:
        for j in range(3,0,-1):
            ghost=body.copy(); ghost.set_alpha(28+(3-j)*22); out.blit(ghost,(-j*16,0))
    out.blit(body,(0,0))
    if .22<u<.84:
        if k in PROJ:
            effect(out,k,c+35,g-48,*PROJ[k][1],t)
        elif k in ('slash','reverse','rise','drop'):
            arc(out,c+26,g-44,44,38,-1.6 if k=='rise' else -.2 if k=='drop' else -1.1,1.3 if k=='rise' else 1.0,CYAN,4)
            arc(out,c+26,g-44,38,32,-1.6 if k=='rise' else -.2 if k=='drop' else -1.1,1.0,WHITE,2)
    return out

def projectile(s,p,cam,t):
    if not p.data.name.startswith('mayuri_video:'): return False
    k=p.data.name.split(':')[1]
    l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    effect(l,k,p.x-cam,p.y,*p.data.size,p.age,p.facing)
    s.blit(l,(0,0))
    return True

"""Steam curls, rubber-motion streaks and Gear 2 pressure rings (no Haki)."""
import math

def decorate(surf,T,S,J,p,rig):
    import pygame
    d=pygame.draw;fx=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
    phase=float(p.get('pts_phase',0));gear=bool(p.get('pts_gear',rig.get('pts_form',0)));transform=p.get('pts_transform',0.)
    def lines(points,c,w=1):
        d.lines(fx,c,False,[T(v) for v in points],max(1,round(w*S)))
    def poly(points,c):d.polygon(fx,c,[T(v) for v in points])
    def circ(pt,r,c):d.circle(fx,c,T(pt),max(1,round(r*S)))
    if gear or transform>.35:
        # Repeated rising, dispersing wisps from shoulders, waist, and forearms.
        for i,(ox,oy) in enumerate((J['sh'],J['hip'],J['ef'],J['eb'])):
            for j in range(3):
                u=(phase*.065+j/3+i*.19)%1; a=round(170*(1-u));x=ox+(-1 if i%2 else 1)*(4+u*9);y=oy-4-u*22
                path=[(x+math.sin(k*.7+phase+i)* (2+u*3),y-k*2.4) for k in range(7)]
                lines(path,(205,211,224,a//2),3.4+u*1.6)
                lines(path,(250,250,249,a),1.5+u*1.1)
                circ(path[-1],1.4+u*2,(246,247,250,a//2))
        if transform:
            for j in range(3):
                r=8+((transform*3+j/3)%1)*27;x,y=J['hip'];a=round(150*(1-(transform*3+j/3)%1))
                lines([(x+math.cos(t)*r,y+math.sin(t)*r*.24) for t in [k*math.tau/28 for k in range(29)]],(248,246,240,a),1.6)
    strength=float(p.get('pts_power',0));kind=p.get('pts_fx')
    if strength>.05 and kind:
        tip=J['toef'] if kind in ('kick','axe','sweep','highkick') else J['head'] if kind=='head' else J['hb'] if kind=='back' or (kind in ('rush','lowrush') and int(p.get('lf_beat',0))%2) else J['hf']
        origin=J['hjf'] if kind in ('kick','axe','sweep','highkick') else J['sh'];dx,dy=tip[0]-origin[0],tip[1]-origin[1];n=max(1,math.hypot(dx,dy));ux,uy=dx/n,dy/n
        def pt(a,b):return(tip[0]+ux*a-uy*b,tip[1]+uy*a+ux*b)
        alpha=round(235*min(1,strength));count=13 if gear else 7
        for i in range(count):
            q=(i-(count-1)/2)*2.6;length=12+((i*17+phase*8)%36)+(12 if gear else 0)
            poly([pt(-length,q),pt(-4,q*.76-1.3),pt(7+math.sin(phase+i)*4,q*.58),pt(-4,q*.76+1.3)],(255,251,239,alpha if i%2 else alpha//2))
        if kind in ('rush','lowrush'):
            for i in range(5 if gear else 3):
                y=(i-2)*7; x=-18-(i*13+phase*10)%36
                lines([pt(x-22,y+5),pt(x-3,y),pt(x+9,y*.7)],(255,255,255,alpha//2),1.4)
        if kind in ('axe','sweep','kick','highkick','double','head') or p.get('pts_super'):
            for i in range(2 if gear else 1):
                r=12+i*7+(phase%4);arc=[pt(math.cos(t)*r*.6,math.sin(t)*r) for t in [(-1.2+k*.12) for k in range(21)]]
                lines(arc,(255,252,242,alpha//(i+1)),2)
        if p.get('pts_super') and strength>.75:
            for i in range(9):
                a=i*math.tau/9+phase*.1;r=11+4*math.sin(i+phase)
                poly([pt(math.cos(a)*4,math.sin(a)*4),pt(math.cos(a+.13)*r,math.sin(a+.13)*r),pt(math.cos(a)*r*1.55,math.sin(a)*r*1.55)],(255,225,137,alpha//2))
    if gear and p.get('pts_dash'):
        x,y=J['sh']
        for i in range(7):lines([(x-34-i*3,y-7+i*4),(x-9,y-7+i*4)],(255,238,240,90+i*10),1)
    surf.blit(fx,(0,0))

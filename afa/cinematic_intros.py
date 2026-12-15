"""Render-only first-round cinematics. No combat actors, hitboxes or ki changes."""
import math
from functools import lru_cache
from intro_profiles import PROFILES
from settings import INTERNAL_W, INTERNAL_H, GROUND_Y, INTRO_FRAMES

SHOT=168 # 2.8 seconds at simulation 60Hz

def length(match):
    return SHOT*len(match.main_fighters)+INTRO_FRAMES if match.round_no==1 and not match.training else INTRO_FRAMES

def active(match):
    return match.phase=='intro' and match.round_no==1 and not match.training and match.phase_t<SHOT*len(match.main_fighters)

def clip01(x):return max(0.,min(1.,x))
def ease(x):
    x=clip01(x);return x*x*(3-2*x)
def mix(a,b,t):return a+(b-a)*t

def current(match):
    i=min(len(match.main_fighters)-1, match.phase_t//SHOT)
    return match.main_fighters[i],(match.phase_t%SHOT)/(SHOT-1)

COLORS={'electric':(100,180,255),'light':(255,230,110),'staff':(112,232,255),'purple':(184,75,255),'silver':(210,243,255),'blue':(65,179,255),'gold':(255,212,68),'white':(245,248,255),'red':(242,60,74),'pink':(255,117,182),'flame':(255,102,37),'rose':(245,75,156),'halo':(108,241,148),'clock':(236,189,98),'lightning':(160,220,255),'orange':(255,158,53),'wind':(200,242,222),'green':(105,242,116),'smoke':(210,215,226),'shadow':(82,70,111),'spiral':(91,178,255),'birds':(100,105,125),'paper':(236,242,255),'snake':(183,204,145),'threads':(120,207,226),'water':(65,165,255),'circle':(229,80,82),'rings':(189,216,248),'sand':(212,178,106),'wood':(133,91,52),'kunai':(255,213,63),'crack':(236,245,255),'cloud':(245,245,255),'steam':(229,239,255),'slash':(100,175,255),'bow':(130,225,255),'dual':(215,235,255),'ice':(140,224,255),'mirror':(180,155,244),'claw':(106,182,255),'eyes':(245,243,235),'shield':(255,198,56),'petals':(252,151,202),'bubbles':(140,204,255),'stars':(255,217,89),'flag':(225,105,139),'flowers':(255,213,96),'discs':(245,245,237),'half':(142,213,255),'darkbolt':(104,111,238),'compass':(110,207,255),'moon':(203,135,255),'mist':(170,222,229),'butterflies':(196,134,249)}
# Motion-specific body keys. Final key blends into the real idle pose.
MOTION={
'float':dict(lean=-4,arm_f=(42,90),arm_b=(-35,75),leg_f=(12,0),leg_b=(-10,0)),
'escort':dict(lean=-10,head=(0,-2),arm_f=(155,170),arm_b=(-125,135)),
'cross':dict(lean=-3,arm_f=(48,157),arm_b=(37,145)),
'warmup':dict(lean=12,arm_f=(62,155),arm_b=(35,142),leg_f=(30,-5),leg_b=(-28,-10)),
'stomp':dict(lean=22,hip=(0,9),arm_f=(72,100),arm_b=(-50,50),leg_f=(45,-25),leg_b=(-40,-25)),
'kneel':dict(lean=27,hip=(0,13),head=(2,3),leg_f=(80,-48),leg_b=(52,-67),arm_f=(40,110),arm_b=(20,110)),
'meditate':dict(lean=8,hip=(0,12),leg_f=(75,-45),leg_b=(55,-55),arm_f=(50,145),arm_b=(34,145)),
'draw':dict(lean=-9,arm_f=(105,145),arm_b=(10,85),sword_angle=-75.,coat_wind=6.),
'gesture':dict(lean=-4,arm_f=(52,165),arm_b=(-12,85),head=(1,-1)),
'clone':dict(lean=5,arm_f=(55,165),arm_b=(38,158)),
'dash':dict(lean=33,arm_f=(-30,70),arm_b=(-45,45),leg_f=(42,-18),leg_b=(-45,-25)),
'blink':dict(lean=18,arm_f=(40,105),arm_b=(-20,80)),
'portal':dict(lean=-6,arm_f=(60,110),arm_b=(-15,90)),
'rise':dict(lean=10,arm_f=(75,105),arm_b=(-55,75)),
'bounce':dict(lean=10,hip=(0,5),arm_f=(70,110),arm_b=(-45,100),leg_f=(45,-20),leg_b=(-30,-35)),
'still':dict(lean=0,arm_f=(6,18),arm_b=(-6,18)),
 'transform':dict(lean=-8,arm_f=(22,18),arm_b=(-25,18),leg_f=(25,0),leg_b=(-25,-5)),
'bankai':dict(lean=0,hip=(0,0),arm_f=(95,160),arm_b=(25,110),sword_angle=-85.),
'potara':dict(lean=-4,arm_f=(65,162),arm_b=(-10,80)),
'dance':dict(lean=30,arm_f=(96,98),arm_b=(88,92),leg_f=(38,-20),leg_b=(-35,-15)),
}
@lru_cache(maxsize=32)
def guest_data(cid):
    from characters import load_character
    return load_character(cid)

def pose_for(data,motion,u,variant=None):
    import sprites
    idle=sprites.character_idle_poses(data,1)[0]
    if motion=='bankai':
        p=sprites.full(idle);p.update(MOTION[motion]);p['renji_base']=u<.57
        if u>.57:p=sprites.lerp_pose(p,idle,ease((u-.57)/.35));p['renji_base']=False
        return p
    peak=sprites.full(dict(idle,**MOTION[motion]))
    if motion in ('warmup','bounce'):
        peak['lean']=8+12*math.sin(u*math.tau*2);peak['arm_f']=(45+25*math.sin(u*math.tau*2),145);peak['arm_b']=(25-20*math.sin(u*math.tau*2),140)
    if motion=='dance':
        # first raise arms outward, then bring them forward and lean toward the partner.
        a=sprites.full(dict(idle,lean=-16,arm_f=(-78,115),arm_b=(-85,108),leg_f=(34,-10),leg_b=(-35,-10)))
        peak=sprites.lerp_pose(a,peak,ease((u-.18)/.6))
    if data.id in ('jotaro','dio','jolyne','gappy','josuke','polnareff','kira','giorno','diavolo','pucci','johnny','valentine'):
        peak['jo_hide_stand']=u<.35
    # Choreography variations for shared themes (e.g. Tanjiro's flourish vs Giyu's stillness).
    custom={
      'super_buu':dict(arm_f=(85,80),arm_b=(-85,-80)), 'nezuko':dict(lean=24,arm_f=(45,140),arm_b=(-22,100)),
      'hit':dict(arm_f=(40,155),arm_b=(38,140)), 'diavolo':dict(lean=-12,arm_f=(85,170),arm_b=(-60,60)),
      'broly':dict(lean=-8,arm_f=(75,75),arm_b=(-75,-75)), 'tsunade':dict(lean=20,arm_f=(55,160),arm_b=(10,90)),
      'shikamaru':dict(head=(3,3),arm_f=(55,170),arm_b=(45,160)), 'hantengu':dict(head=(0,5),arm_f=(40,165),arm_b=(22,175)),
      'kisame':dict(arm_f=(140,150),sword_angle=-110.), 'tanjiro':dict(arm_f=(105,120),sword_angle=-45.+65*math.sin(u*math.pi)),
      'tomioka':dict(lean=0,arm_f=(48,100),sword_angle=8.), 'neji':dict(arm_f=(80,90),arm_b=(40,140)), 'gyomei':dict(arm_f=(45,155),arm_b=(35,158)),
      'hinata':dict(arm_f=(42,150),arm_b=(35,150)), 'gojo':dict(arm_f=(43,174),head=(0,-2)),
      'rock_lee':dict(arm_f=(92,94),arm_b=(40,145)), 'ippo':dict(arm_f=(42,165),arm_b=(35,155),lean=12+10*math.sin(u*math.tau*3)),
      'luffy_gear4':dict(arm_f=(82,85),arm_b=(-82,-85)), 'luffy_snakeman':dict(lean=18,arm_f=(58,148),arm_b=(40,140)),
      'yoruichi':dict(lean=32,arm_f=(70,110)), 'killua':dict(lean=-10,arm_f=(18,30)),
      'byakuya':dict(arm_f=(55,165),sword_angle=-90.), 'mitsuri':dict(arm_f=(110,115),sword_angle=-20.+100*math.sin(u*math.pi)),
      'yuji':dict(arm_f=(70,150),arm_b=(30,145)), 'baki':dict(lean=14,arm_f=(35,167),arm_b=(34,165)),
      'gappy':dict(arm_f=(100,100)), 'kira':dict(arm_f=(48,158),head=(1,-2)),
      'joseph':dict(arm_f=(80,150),arm_b=(-45,65)), 'deku':dict(arm_f=(35,165),arm_b=(18,130)),
      'jotaro':dict(arm_f=(42,170) if u<.35 else (95,95)), 'adam':dict(arm_f=(75,140)),
      'yoriichi':dict(lean=-3,arm_f=(90,100),sword_angle=-36.), 'rengoku':dict(lean=9,arm_f=(115,150),sword_angle=-105.),
      'luffy':dict(arm_f=(35,180)), 'urahara':dict(arm_f=(35,170),sword_angle=90.),
      'saitama':dict(arm_f=(5,10),arm_b=(-5,10)), 'sanji':dict(arm_f=(38,160),leg_f=(34,-7)),
    }
    if motion not in ('dance','potara') and data.id in custom:peak.update(custom[data.id])
    if data.id=='escanor':
        from characters.escanor import intro_pose
        return intro_pose(u)
    if data.id=='hinata_shoyo':
        from characters.hinata_shoyo import pose_at
        return pose_at('f_sp',u,data.moves['f_sp'])
    if data.id=='mirio':
        from characters.mirio import intro_pose
        return intro_pose(u)
    if data.id=='kirishima':
        from characters.kirishima import intro_pose
        return intro_pose(u)
    if data.id=='power':
        from characters.power import intro_pose
        return intro_pose(u)
    if data.id=='matsumoto':
        from characters.matsumoto import intro_pose
        return intro_pose(u)
    if data.id=='shanks':
        from characters.shanks import intro_pose
        return intro_pose(u)
    if data.id=='gol_d_roger':
        from characters.gol_d_roger import intro_pose
        return intro_pose(u)
    if data.id=='zeus':
        import sprites
        return sprites.sample(data.poses['intro'],u)
    if data.id=='qin_shi_huang':
        from characters.qin_shi_huang import intro_pose
        return intro_pose(u)
    if data.id=='nikola_tesla':
        from characters.nikola_tesla import intro_pose
        return intro_pose(u)
    if data.id=='kizaru':
        from characters.kizaru import intro_pose
        return intro_pose(u)
    if data.id=='jogo':
        from characters.jogo import intro_pose
        return intro_pose(u)
    if data.id=='endeavor':
        from characters.endeavor import intro_pose
        return intro_pose(u)
    if data.id=='dabi':
        from characters.dabi import intro_pose
        return intro_pose(u)
    if data.id=='all_might':
        from characters.all_might import intro_pose
        return intro_pose(u)
    if data.id=='deku':
        from characters.deku import intro_pose
        return intro_pose(u)
    if data.id=='kaneki':
        from characters.kaneki import intro_pose
        return intro_pose(u)
    if data.id=='eren':
        return sprites.sample(data.poses['intro'],u)
    if data.id.startswith('hitsugaya'):
        from characters.hitsugaya import intro_pose
        return intro_pose(u,data.rig['hitsugaya_form'])
    if data.id=='yamamoto':
        from characters.yamamoto import intro_pose
        return intro_pose(u)
    if data.id=='zaraki':peak.update(lean=-5,arm_f=(-32,130),arm_b=(65,92),sword_angle=172.,coat_wind=7.)
    # lerp_pose only reads keys from its first operand; preserve weapon and costume keys.
    start=sprites.full(idle)
    for k,v in peak.items():
        if k not in start:start[k]=v
    weight=ease(u/.24)*(1-ease((u-.70)/.30))
    if data.id=='tomioka':weight=ease(u/.38)*(1-ease((u-.66)/.34))
    p=sprites.lerp_pose(start,peak,weight)
    if 'jo_hide_stand' in peak:p['jo_hide_stand']=u<.35
    if data.id=='dio':p['dio_hide_stand']=u<.35
    if data.id=='jotaro':p['jo_point']=.10<u<.72
    return p

def position(motion,u):
    if motion=='float' or motion=='escort':return (0,-105*(1-ease(u/.62)))
    if motion=='bounce':return (0,-38*abs(math.sin(math.pi*min(1,u/.76)*2))*(1-ease((u-.70)/.30)))
    if motion=='dash':return (-122*(1-ease(u/.32)),0)
    if motion=='blink':return (-72*(1-ease(u/.28)),0)
    if motion=='stomp':return (0,-58*(1-ease(u/.34)))
    if motion=='still':return (-36*(1-ease(u/.55)),0)
    return (0,0)

class Director:
    def __init__(self):self.cache={};self.shot=None
    def image(self,data,motion,u):
        import sprites
        # 20 fps visual sampling; cache only current shot, not the full roster.
        frame=round(55*clip01(u));key=(data.id,motion,frame)
        if key not in self.cache:
            cw=sprites.clip_canvas_width(data.rig)
            self.cache[key]=sprites.render_pose(data.rig,pose_for(data,motion,frame/55),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        return self.cache[key]
    def actor(self,surf,data,motion,u,x,y,facing=1,alpha=255):
        import pygame,sprites
        im=self.image(data,motion,u)
        if facing<0:im=pygame.transform.flip(im,True,False)
        if alpha!=255:im=im.copy();im.set_alpha(max(0,min(255,int(alpha))))
        # original sprites enlarged 1.65x in a dedicated shot, keeping foot anchor.
        sc=1.65;im=pygame.transform.scale(im,(round(im.get_width()*sc),round(im.get_height()*sc)))
        surf.blit(im,(round(x-im.get_width()/2),round(y-sprites.GY*sc)))
    def draw(self,surf,match):
        import pygame,ui
        f,u=current(match);cid=f.data.id
        shot=(match.round_no,match.phase_t//SHOT)
        if shot!=self.shot:self.cache.clear();self.shot=shot
        motion,motif,guests,title,_=PROFILES[cid];col=COLORS[motif];face=f.facing
        w,h=surf.get_size();x=w//2;y=h-47
        # cinematic composition with original stage behind dark glass
        veil=pygame.Surface((w,h),pygame.SRCALPHA);veil.fill((8,10,20,125));surf.blit(veil,(0,0))
        pygame.draw.ellipse(surf,(12,14,24),(x-70,y-4,140,14))
        ox,oy=position(motion,u);ax=x+ox*face;ay=y+oy
        phase=ease((u-.10)/.32)*(1-ease((u-.78)/.22))
        if cid=='zaraki':
            from renders.zaraki_render import intro_guest
            intro_guest(surf,x,y,u,face)
        elif cid.startswith('hitsugaya'):
            from renders.hitsugaya_render import intro_fx
            intro_fx(surf,ax,ay,u,face)
        elif cid=='power':
            from renders.power_fx import intro_fx
            intro_fx(surf,ax,ay,u)
        elif cid=='matsumoto':
            from renders.matsumoto_fx import intro_fx
            intro_fx(surf,ax,ay,u)
        elif cid=='shanks':
            from renders.shanks_fx import intro_fx
            intro_fx(surf,ax,ay,u)
        elif cid=='gol_d_roger':
            from renders.roger_fx import intro_fx
            intro_fx(surf,ax,ay,u)
        elif cid=='qin_shi_huang':
            from renders.qin_fx import intro_fx
            intro_fx(surf,ax,ay,u)
        elif cid=='nikola_tesla':
            from renders.tesla_fx import intro_fx
            intro_fx(surf,ax,ay,u)
        elif cid=='kizaru':
            from renders.kizaru_fx import intro_fx
            intro_fx(surf,ax,ay,u)
        elif cid=='jogo':
            from renders.jogo_fx import intro_fx
            intro_fx(surf,ax,ay,u)
        elif cid=='yamamoto':
            from renders.yamamoto_render import intro_fx
            intro_fx(surf,ax,ay,u,face)
        else:draw_motif(surf,motif,col,ax,ay,u,phase,face,False,cid)
        if motion in ('dance','potara'):
            if u<.58:
                t=ease((u-.09)/.46);distance=mix(120,56 if motion=='dance' else 3,t)
                for i,g in enumerate(guests):
                    sign=1 if i==0 else -1
                    self.actor(surf,guest_data(g),motion,clip01(u/.58)*.68,x-sign*distance,y,sign)
                    if motion=='potara':pygame.draw.circle(surf,(255,242,180),(round(x-sign*distance+sign*10),y-122),max(2,round(3+3*t)))
            else:self.actor(surf,f.data,'cross',ease((u-.58)/.42),x,y,face)
            flash(surf,x,y-80,col,u,.58)
        elif motion=='transform' and guests:
            if cid=='teen_gohan':
                self.actor(surf,guest_data(guests[0]),'transform',u,x-31*face,y-16,face,130*phase)
                self.actor(surf,f.data,'transform',u,x,y,face)
            else:
                data=guest_data(guests[0]) if u<.52 else f.data
                self.actor(surf,data,'transform',u,x,y-18*math.sin(math.pi*u) if cid in ('god_goku','luffy_gear5') else y,face)
                flash(surf,x,y-78,col,u,.52)
        else:
            if guests:
                guest=guest_data(guests[0]);fade=1-ease((u-.48)/.33)
                self.actor(surf,guest,'float' if motion in ('float','escort') else 'gesture',u,x-95*face-80*face*(1-fade),y+oy-8,face,255*fade)
            if motion=='clone' or motif=='mirror' or motif=='flag' or cid=='hantengu':
                for sign in (-1,1):self.actor(surf,f.data,'clone' if motion=='clone' else motion,u,x+sign*69*phase,y,face,180*phase)
            if motion in ('dash','blink'):
                for i in (3,2,1):self.actor(surf,f.data,motion,max(0,u-i*.045),ax-i*25*face,ay,face,65*phase/(i*.55+1))
            alpha=255*ease(u/.30) if motion in ('portal','rise') else 255
            self.actor(surf,f.data,motion,u,ax,ay,face,alpha)
            if motion=='bankai':flash(surf,x,y-75,col,u,.57)
        if cid=='escanor':
            from renders.escanor_render import transform_fx
            transform_fx(surf,ax,ay,u)
        if cid not in ('zaraki','yamamoto') and not cid.startswith('hitsugaya'):draw_motif(surf,motif,col,ax,ay,u,phase,face,True,cid)
        pygame.draw.rect(surf,(8,10,18),(0,0,w,32));pygame.draw.rect(surf,(8,10,18),(0,h-38,w,38))
        ui.text(surf,f.data.name,(18,8),22,(245,245,250))
        ui.text(surf,'ENTER / CONFIRMAR: PULAR',(w-12,12),12,(185,193,205),align='right')
        pygame.draw.rect(surf,col,(0,h-2,round(w*u),2))
        if u<.035 or u>.965:
            a=round(175*(1-ease(u/.035) if u<.035 else ease((u-.965)/.035)))
            fade=pygame.Surface((w,h),pygame.SRCALPHA);fade.fill((0,0,0,a));surf.blit(fade,(0,0))

def flash(s,x,y,col,u,at):
    import pygame
    a=clip01(1-abs(u-at)/.10)
    if a<=0:return
    r=round(12+95*a);layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
    pygame.draw.circle(layer,(*col,round(100*a)),(x,y),r);pygame.draw.circle(layer,(255,255,255,round(225*a)),(x,y),max(1,r//2));s.blit(layer,(0,0))

def draw_motif(s,motif,col,x,y,u,p,face,front,cid):
    import pygame
    if p<=0:return
    d=pygame.draw;layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);a=round(215*p);c=(*col,a);cx=x;cy=y-70
    def pt(x,y):return (round(x),round(y))
    def line(points,color=c,width=2):d.lines(layer,color,False,[pt(*q) for q in points],width)
    def ring(xx,yy,r,color=c,width=2):d.circle(layer,color,pt(xx,yy),max(1,round(r)),width)
    def orb(xx,yy,r):
        d.circle(layer,(*col,round(a*.23)),pt(xx,yy),max(1,round(r+5)));d.circle(layer,c,pt(xx,yy),max(1,round(r)),2);d.circle(layer,(250,250,255,a),pt(xx,yy),max(1,round(r*.35)))
    def radial(n,r,yy=cy):
        for i in range(n):
            ang=i*math.tau/n+u*2;line([(cx+math.cos(ang)*r*.4,yy+math.sin(ang)*r*.4),(cx+math.cos(ang)*r,yy+math.sin(ang)*r)],c,2)
    # Unique props and character-specific geometry complement the effect families.
    if not front and cid=='gyokko':
        d.ellipse(layer,(80,47,107,a),(round(cx-26),round(y-26),52,28));d.ellipse(layer,(174,133,205,a),(round(cx-26),round(y-30),52,12),3)
    if not front and cid=='megumi':
        d.polygon(layer,(16,13,28,a),[pt(cx-80,y-5),pt(cx-68,y-26),pt(cx-73,y-44),pt(cx-57,y-34),pt(cx-45,y-42),pt(cx-42,y-23),pt(cx-32,y-13),pt(cx-49,y-8),pt(cx-51,y-1),pt(cx-65,y-1)])
    if not front and cid in ('broly','tsunade','gyomei'):
        for i in range(8):
            xx=cx+(i-3.5)*15;yy=y-8-p*(12+i%3*8);d.polygon(layer,(150,133,124,a),[pt(xx-3,yy),pt(xx,yy-5),pt(xx+5,yy-2),pt(xx+3,yy+3)])
    if front and cid=='gojo':
        ring(cx+face*57,cy,24,c,2);ring(cx+face*57,cy,15,c,1)
    if front and cid=='hinata':
        orb(cx+face*25,cy+8,6);orb(cx-face*20,cy+4,6)
    if front and cid=='adam':
        for xx in (cx-5,cx+6):line([(xx-6,cy-48),(xx+6,cy-48)],c,1);line([(xx,cy-54),(xx,cy-42)],c,1)
    if front and cid=='sanji':
        line([(cx-10,y-25),(cx+12,y-20),(cx+22,y-2)],(255,135,44,a),4)
    if front and cid=='tomioka':
        d.ellipse(layer,c,(round(cx-64*p),round(y-13),max(1,round(128*p)),15),2)
        s.blit(layer,(0,0));return
    # Each effect family has an actual geometry, not a text-only cue.
    if motif in ('lightning','darkbolt','electric'):
        if front:
            if cid in ('zenitsu','minato','joseph','yoruichi','teen_gohan'):col=(255,219,65);c=(*col,a)
            if cid=='deku':col=(85,255,145);c=(*col,a)
            for i in range(5):
                xx=cx+(i-2)*28;points=[(xx+math.sin(j*5+i*3+u*75)*12,cy-60+j*21) for j in range(7)];line(points,c,3);line(points,(250,250,255,a),1)
    elif motif in ('clock','compass','rings','circle','halo','staff'):
        if not front:
            yy=y-8 if motif in ('compass','circle') else cy
            if motif in ('compass','circle'):d.ellipse(layer,c,(round(cx-68),round(yy-17),136,34),2)
            else:ring(cx,yy,56+u*12,c,3);ring(cx,yy,42,c,1)
            for i in range(12):
                t=i*math.tau/12+(u*9 if motif=='clock' else 0);r=53;ry=13 if motif in ('compass','circle') else r
                line([(cx+math.cos(t)*r*.8,yy+math.sin(t)*ry*.8),(cx+math.cos(t)*r,yy+math.sin(t)*ry)],c,2)
            if motif=='clock':line([(cx,yy),(cx+math.sin(u*14)*35,yy-math.cos(u*14)*35)],c,3)
        elif motif=='staff':orb(cx+face*24,cy-25,8)
    elif motif in ('water','wind','slash','dual','claw','moon','spiral','snake','half','flame','steam','cloud'):
        if front:
            for i in range(2 if motif in ('dual','claw','half') else 3):
                pts=[];start=u*4+i*1.65;rr=36+i*15
                for j in range(24):
                    t=start+j*.105;rx=rr*(.55+j/35) if motif in ('spiral','snake','steam') else rr
                    pts.append((cx+math.cos(t)*rx*face,cy+math.sin(t)*rr*.78))
                cc=(255,112,53,a) if motif=='half' and i==1 else c
                line(pts,cc,5 if motif in ('water','flame','cloud') else 3);line(pts,(247,250,255,round(a*.7)),1)
    elif motif in ('birds','butterflies','paper','petals','flowers','stars','bubbles','discs','ice','mist','smoke','sand','eyes'):
        if front:
            for i in range(16):
                t=i*2.399+u*(2 if motif=='eyes' else 5);r=25+i*3.5;xx=cx+math.cos(t)*r;yy=cy+math.sin(t)*r*.8+(1-u)*9
                if motif=='eyes':
                    d.ellipse(layer,c,(round(xx-5),round(yy-3),10,6));d.circle(layer,(20,15,24,a),pt(xx,yy),1)
                elif motif in ('birds','butterflies'):
                    v=3+2*math.sin(u*35+i);line([(xx-5,yy-v),(xx,yy),(xx+5,yy-v)],c,2)
                elif motif in ('paper','petals','ice','stars','flowers'):
                    r2=3+(i%3);d.polygon(layer,c,[pt(xx,yy-r2),pt(xx+r2,yy),pt(xx,yy+r2),pt(xx-r2,yy)])
                    if motif=='flowers':d.circle(layer,(255,130,80,a),pt(xx,yy),1)
                elif motif in ('mist','smoke'):d.circle(layer,(*col,round(a*.21)),pt(xx,yy),8+i%5)
                else:ring(xx,yy,3+i%4,c,1)
    elif motif in ('threads','wood','crack','shadow','flag'):
        if not front:
            for i in range(7):
                q=(i-3)*17
                if motif=='flag':d.polygon(layer,c,[pt(cx+q-7,cy-90),pt(cx+q+7,cy-90),pt(cx+q+25,cy+68),pt(cx+q+9,cy+68)])
                elif motif=='threads':line([(cx,cy-24),(cx+q*.55,cy+12),(cx+q,y-3)],c,1)
                else:line([(cx,y-5),(cx+q*.5,y-12),(cx+q*.8,y-3),(cx+q*1.6,y-22 if motif=='wood' else y+4)],c,4 if motif=='wood' else 2)
    elif motif in ('bow','shield','kunai','mirror'):
        if front:
            if motif=='shield':
                pts=[(cx+face*52,cy-53),(cx+face*92,cy+28),(cx+face*12,cy+28)];line(pts+[pts[0]],c,4)
                for i in range(6):t=i*math.tau/6+u*5;orb(cx+face*40+math.cos(t)*35,cy+math.sin(t)*38,3)
            elif motif=='bow':
                pts=[(cx+face*(35+21*math.sin(t*math.pi/20)),cy-48+t*4.8) for t in range(21)];line(pts,c,3);line([pts[0],(cx+face*16,cy),pts[-1]],c,1)
            elif motif=='kunai':d.polygon(layer,c,[pt(cx+face*45,y-8),pt(cx+face*33,y-17),pt(cx+face*30,y-10),pt(cx+face*32,y-4)]);ring(cx+face*29,y-8,3,c,1)
            else:ring(cx+face*45,cy,32,c,2)
    else:
        if not front:
            # Rising aura with uneven flame-shaped edge and soft rings.
            pts=[(cx-42,y),(cx-57,cy-15),(cx-35,cy-45),(cx-26,cy-76),(cx-10,cy-53),(cx,cy-95),(cx+20,cy-55),(cx+32,cy-70),(cx+51,cy-12),(cx+42,y)]
            d.polygon(layer,(*col,round(a*.22)),[pt(*q) for q in pts]);line(pts,c,2);radial(9,75*p)
        else:
            for i in range(10):
                xx=cx+math.sin(i*3.1+u*4)*48;yy=y-((i*19+u*130)%132);d.circle(layer,c,pt(xx,yy),1+i%2)
            if motif=='purple' or cid=='gon':orb(cx+face*40,cy-25,9)
    s.blit(layer,(0,0))

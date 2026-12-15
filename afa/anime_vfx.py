"""Camada de detalhes dos golpes. Usa apenas tempo da simulação e coordenadas do mundo."""
from functools import lru_cache
from math import cos, sin, pi
import unicodedata
import pygame as pg
from settings import GROUND_Y
from characters.roster import SKIN_BASE

# Regras específicas têm prioridade sobre o estilo do personagem.
RULES = [
 ('time stop|tempo parado|parar o tempo|the world|za warudo|death note','clock',None),
 ('golden spin|tusk act','spin','ffdf63'),
 ('cero oscuras','beam','50ecae'),
 ('cero vermelho','beam','ff3a52'),
 ('licht regen|laser luminoso|reishi','beam',None),
 ('areia|satetsu|decay|nevoa|veneno','dust',None),
 ('hamon|overdrive','bolt','ffcd43'),
 ('rasen shuriken|rasenshuriken','wind','77eaff'),
 ('rasengan','sphere','42bcff'),
 ('black flash|kokusen','black','ff2439'),
 ('blackwhip|chicote negro','whip','1efaba'),
 ('chidori|raikiri|kirin:|lightning blade','bolt','5dbdff'),
 ('amaterasu|enton','darkfire','aa6cfa'),
 ('senbonzakura|kageyoshi|petala|senkei|gokei','petals','ff99cb'),
 ('getsuga|zangetsu','moon','ff2854'),
 ('roxo:|hollow purple|vazio roxo','purple','bd6aff'),
 ('azul: nucleo','sphere','359bff'),
 ('vermelho: repulsao','sphere','ff3342'),
 ('kamehameha|masenko azul','beam','46caff'),
 ('galick|galik','beam','c278ff'),
 ('final flash|masenko|excalibur','beam','ffcf39'),
 ('genki dama|genkidama','sphere','7aeaff'),
 ('hakai','sphere','ce57ff'),
 ('suiton|agua|water|tubarao','tide','258eff'),
 ('hinokami|deus do fogo|katon|red hawk|red roc|flame|chama|fogo|diable|ifrit|sol cruel','fire','ff631c'),
 ('gelo|ice |geada|nevasca|congel','crystal','73daff'),
 ('eletric|relampago|raiton|trovao|full cowl','bolt',None),
 ('explosao|explosion|howitzer','burst','ff9634'),
 ('haki do rei|kamusari','black','ff3f41'),
 ('gatling|barrage|metralhadora|ora ora|muda muda','rush',None),
 ('corte|slash|espada|lamina','arc',None),
 ('sangue|blood','moon','ef284d'),
 ('teletransporte|shunpo|soru:','rush','c0e7ff'),
]
GROUPS = {
 'clock':'light_yagami',
 'spin':'johnny',
 'dust':'gaara sasori mayuri shigaraki tokito',
 'beam':'kizaru uryu gilgamesh yhwach ulquiorra grimmjow',
 'arc':'subaru shisui inosuke qin_shi_huang',
 'bolt':'joseph jonathan killua zenitsu kaigaku yoruichi deku nikola_tesla kakashi sasuke sasuke_kid sasuke_cs2',
 'fire':'rengoku yoriichi sanji dabi endeavor jogo yamamoto escanor nezuko hantengu itachi hiruzen',
 'tide':'tanjiro tomioka kisame tobirama gyokko',
 'petals':'byakuya shinobu konan',
 'crystal':'rukia hitsugaya douma todoroki kirishima whitebeard gyomei',
 'moon':'hidan ban naruto_one_tail ichigo ichigo_tybw kokushibo power gyutaro sukuna sukuna_shinjuku kaneki zoro zaraki renji meliodas meliodas_assault',
 'rush':'diavolo valentine minato jotaro dio josuke jolyne giorno polnareff luffy luffy_pts luffy_gear4 luffy_gear5 luffy_snakeman ippo baki rock_lee might_guy david_martinez adam zeus mirio',
 'whip':'hashirama muzan megumi shikamaru orochimaru kakuzu tokoyami obanai mitsuri',
 'burst':'eren naruto_baryon akaza bakugo deidara kira uzui all_might saitama sakura tsunade gon chad',
 'wind':'naruto naruto_kid jiraiya sanemi naruto_sage naruto_six_paths saber temari matsumoto neji hinata',
 'sphere':'aizen aizen_tybw orihime uraraka pucci_lua_nova gojo pain obito madara pucci gappy urahara hinata_shoyo',
 'black':'shanks gol_d_roger yuji',
}
STYLES = {cid:k for k,ids in GROUPS.items() for cid in ids.split()}


@lru_cache(8192)
def profile(cid, anime, name, accent):
    key = unicodedata.normalize('NFKD', name.lower()).encode('ascii','ignore').decode()
    base = SKIN_BASE.get(cid,cid)
    for words,kind,color in RULES:
        if any(word in key for word in words.split('|')):
            if base=='dabi' and kind=='fire':
                color='328aff'
            return kind, tuple(bytes.fromhex(color)) if color else accent
    default = 'beam' if anime.startswith('Dragon Ball') else 'arc'
    return STYLES.get(base,default), accent


@lru_cache(384)
def halo(color,r):
    img = pg.Surface((2*r+2,2*r+2))
    for i in range(8,0,-1):
        pg.draw.circle(img,tuple(int(c*(9-i)/23) for c in color),(r,r),max(1,r*i//8))
    return img


def paint(dst, x, y, d, t, r, style, alpha=255):
    if r<2 or x < -100 or x>740 or y < -100 or y>460:
        return
    kind,c = style
    R = int(r*2.3)+4
    layer = pg.Surface((2*R,2*R),pg.SRCALPHA)
    white = (247,253,255)
    ink = (24,12,41)
    hot = tuple((v+510)//3 for v in c)
    def pt(u,v):
        return round(R+d*u*r),round(R+v*r)
    def polar(a,l):
        return pt(cos(a)*l,sin(a)*l)
    def stroke(points,col,width=1):
        pg.draw.lines(layer,col,False,points,width)
    def disc(rad,col):
        pg.draw.circle(layer,col,(R,R),max(1,int(rad*r)))
    if kind=='clock':
        for i in range(12):
            a=i*pi/6
            stroke([polar(a,.78),polar(a,1)],hot,2)
        pg.draw.circle(layer,c,(R,R),r,1)
        for a,l in ((t*.26,.72),(t*.022,.49)):
            stroke([(R,R),polar(a,l)],white,2)
    elif kind=='spin':
        for j in range(2):
            stroke([polar(t*.3+j*pi+i*.24,1.18-i*.026) for i in range(43)],c if j else white,2)
    elif kind=='dust':
        for j in range(36):
            u=((j*13+t*2)%37)/37
            pg.draw.circle(layer,c if j%3 else hot,pt(2*u-1,cos(j*9+u)*.9-u*.5),1+j%3)
    elif kind in ('sphere','wind','purple'):
        disc(.81,c)
        disc(.66, ink if kind=='purple' else hot)
        disc(.35, c if kind=='purple' else white)
        for j in range(3):
            a=t*.22+j*pi/3
            pts=[]
            for i in range(18):
                b=i*.22+t*.31+j*2
                u,v=cos(b)*1.05,sin(b)*.47
                pts.append(pt(u*cos(a)-v*sin(a),u*sin(a)+v*cos(a)))
            stroke(pts,white if j==1 else c,2)
        if kind=='wind':
            for j in range(4):
                a=t*.34+j*pi/2
                pg.draw.polygon(layer,white,[polar(a,.7),polar(a+.5,1.85),polar(a+.28,.68)])
        if kind=='purple':
            for j,col in enumerate(((255,49,94),(64,147,255))):
                pg.draw.circle(layer,col,polar(t*.25+j*pi,1.02),max(2,r//5))
    elif kind in ('black','bolt','burst','crystal'):
        for j in range(7):
            a=j*2*pi/7+.13*sin(t*.45+j)
            length=1+.5*sin(31*j+t*.52)
            if kind in ('bolt','black'):
                points=[polar(a+.31*sin(i*4+j+t*.62),length*i/6) for i in range(7)]
                stroke(points,c,3)
                stroke(points,ink if kind=='black' else white,2 if kind=='black' else 1)
            else:
                pg.draw.polygon(layer,c,[polar(a-.14,.43),polar(a,length),polar(a+.14,.52),polar(a,.22)])
                stroke([polar(a,.4),polar(a,length*.9)],white)
        disc(.23,ink if kind=='black' else white)
    elif kind=='petals':
        for i in range(22):
            a=i*2.4+t*.1
            u,v=cos(a)*(1+i%4*.24),sin(a*2+i)*.94
            pg.draw.polygon(layer,c if i%3 else hot,[pt(u-.15,v+.08),pt(u,v-.09),pt(u+.14,v-.08),pt(u,v+.07)])
    elif kind in ('fire','darkfire'):
        for j in range(9):
            u,v=cos(j*2.4)*.76,sin(j*2.4)*.51
            h=.65+.4*sin(t*.44+j)
            pg.draw.polygon(layer,c,[pt(u-.26,v),pt(u-.16,v-h*.53),pt(u-.55,v-h),pt(u+.14,v-h*.38),pt(u+.21,v+.17)])
            pg.draw.circle(layer,ink if kind=='darkfire' else (255,222,76),pt(u,v-.1),max(1,r//6))
    elif kind in ('whip','beam','rush'):
        for j in range(5):
            v=(j-2)*.32
            length=.9+.6*sin(j*5+t*.63)
            pts=[pt(.59-i*length/10,v+(.28*sin(i*.66+t*.4+j) if kind=='whip' else .02*i*v)) for i in range(15)]
            stroke(pts,c,3 if kind!='rush' else 2)
            stroke(pts[:10],ink if kind=='whip' else white,2 if kind=='whip' else 1)
            if kind=='rush':
                pg.draw.circle(layer,hot,pts[0],max(1,r//6),1)
        if kind=='beam':
            pg.draw.ellipse(layer,white,(R-r//3,R-r,2*r//3,2*r),2)
    else:
        for j in range(2):
            pts=[polar(-1.55+i*.1+.18*sin(t*.36),1-j*.27) for i in range(32)]
            inside=[polar(-1.55+i*.1+.18*sin(t*.36),1-j*.27-.22*sin(i*pi/31)) for i in range(32)]
            pg.draw.polygon(layer,c,pts+inside[::-1])
            stroke(pts,white if kind!='moon' else ink,2)
            if kind=='tide':
                for i in range(2,30,4):
                    pg.draw.circle(layer,white,pts[i],2+int(1.6*sin(i+t*.4)))
    if r>=10:
        g=halo(c,r+6)
        g.set_alpha(alpha)
        dst.blit(g,(round(x)-r-6,round(y)-r-6),special_flags=pg.BLEND_RGB_ADD)
    layer.set_alpha(alpha)
    dst.blit(layer,(round(x)-R,round(y)-R))


def resolve(data,name):
    return profile(data.id,data.anime,name,tuple(data.accent))


def fighter(s,f,cam):
    m=f.move
    if f.state!='attack' or not m or f.move_f<0:
        return
    t=f.move_f
    phase=t-m.startup
    slot=m.slot.split('_')
    ult='ult' in slot
    special=ult or 'sp' in slot or 'sk' in slot
    if phase>=m.active+4 or phase<(-16 if special else 0):
        return
    d=f.facing
    x,y=f.x-cam,GROUND_Y-f.alt
    style=resolve(f.data,m.name)
    r=26 if ult else 17 if special else 9
    if phase<0:
        u=1+phase/17
        paint(s,x+d*26,y-53,d,t,int(r*(.35+.55*u)),style,int(90+130*u))
        return
    if m.projectile:
        return
    box=f.active_hitbox()
    if box:
        x,y=box.cx-cam,box.cy
    elif m.hitbox:
        off,top,w,h=m.hitbox
        x,y=x+d*(off+w*.5),y-top+h*.5
    else:
        x,y=x+d*32,y-50
    if f.data.id=="naruto" and style[0]=="sphere" and m.slot=="sp":
        x,y=x-6*d,y-12
    if not special and not any(k in m.name.lower() for k in ('corte','slash')):
        style=('rush',style[1])
    fade=max(0,phase-m.active+1)
    paint(s,x,y,d,t,r,style,max(0,(215 if special else 155)-fade*50))


def projectile(s,p,cam):
    if p.dead or not p.owner:
        return
    data=p.owner.data
    move=getattr(p,'vfx_title',p.data.name)
    style=resolve(data,move)
    box=p.box()
    if not box:
        return
    r=max(5,min(30,int(min(box.w,box.h)*.37)))
    x,y=box.cx-cam,box.cy
    if p.is_continuous_beam:
        if getattr(p.data,'majin_up_kamehameha',False):
            y=box.top+r
        else:
            x+=(box.w/2-r)*p.facing
    paint(s,x,y,p.facing,p.age,r,style,185)

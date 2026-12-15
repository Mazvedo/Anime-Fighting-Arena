"""Exporta o sprite real, poses animadas, impactos e fundos. python exportar_naruto_kid.py"""
from pathlib import Path
import pygame
import sprites
from characters import load_character
from characters.naruto_kid import ROWS, COMBOS, BASE
from renders.naruto_kid_render import frame, backdrop_frame, impact
SAMPLES=(0,.12,.25,.34,.43,.53,.63,.85)

def exportar(dest=None):
    dest=Path(dest or Path(__file__).with_name('naruto_kid_spritesheets'));dest.mkdir(parents=True,exist_ok=True)
    data=load_character('naruto_kid');cw=sprites.clip_canvas_width(data.rig);sc=2
    idle=[sprites.render_pose(data.rig,sprites.full(p),scale=sc,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY)) for p in data.poses['idle']]
    rows=[(slot,name,[frame(data,slot,u,sc) for u in SAMPLES]) for slot,name,*_ in ROWS]
    combos=[(slot,name,[frame(data,slot,u,sc) for u in SAMPLES]) for slot,(name,*_) in COMBOS.items()]
    rects=[f.get_bounding_rect(min_alpha=1) for f in idle+[f for _,_,fs in rows+combos for f in fs]]
    x0=max(0,min(r.x for r in rects)-8);y0=max(0,min(r.y for r in rects)-8);x1=min(cw*sc,max(r.x+r.width for r in rects)+8);y1=min(sprites.CH*sc,max(r.y+r.height for r in rects)+8)
    W,H=x1-x0,y1-y0;crop=pygame.Rect(x0,y0,W,H)
    def sheet(name,grid):
        out=pygame.Surface((W*8,H*len(grid)),pygame.SRCALPHA)
        for j,fs in enumerate(grid):
            for i,f in enumerate(fs):out.blit(f.subsurface(crop),(i*W,j*H))
        pygame.image.save(out,str(dest/name))
    sheet('Naruto_Idle.png',[idle]);groups=[('01_Terrestres',rows[:18]),('02_Aereos',rows[18:31]),('03_Supremos',rows[31:]),('04_Combos_J_K',combos)]
    for name,rr in groups:sheet('Naruto_'+name+'.png',[fs for _,_,fs in rr])
    b=idle[0].get_bounding_rect(min_alpha=1).inflate(8,8).clip(idle[0].get_rect());pygame.image.save(idle[0].subsurface(b),str(dest/'Naruto_Crianca.png'))
    bw,bh=320,180;bg=pygame.Surface((bw*4,bh),pygame.SRCALPHA)
    for i,u in enumerate((.08,.24,.48,.8)):
        f=pygame.Surface((bw,bh),pygame.SRCALPHA);backdrop_frame(f,u,i*44);bg.blit(f,(i*bw,0))
    pygame.image.save(bg,str(dest/'Naruto_VFX_Fundo_51_Hits.png'))
    v=pygame.Surface((128*6,128*3),pygame.SRCALPHA)
    for j,(style,final) in enumerate((('clone',False),('rasengan',False),('cinematic',True))):
        for i in range(6):
            f=pygame.Surface((128,128),pygame.SRCALPHA);impact(f,64,64,i*.025,.22,True,1,style,final);v.blit(f,(128*i,128*j))
    pygame.image.save(v,str(dest/'Naruto_VFX_Impactos.png'))
    lines=[f'Células dos sprites: {W} x {H}; 8 colunas. Pivô: {cw*sc//2-x0}, {sprites.GY*sc-y0}.', 'Fases: '+str(SAMPLES),'Fundo: 4 células 320x180. Impactos: 6 colunas 128x128, linhas clone, Rasengan, final.','']
    for name,rr in groups:
        lines.append(name)
        lines += [f'{i+1:02d} {s}: {n}' for i,(s,n,_) in enumerate(rr)]
    (dest/'LEIA-ME.txt').write_text('\n'.join(lines),encoding='utf-8')
if __name__=='__main__':exportar()

"""Exporta spritesheets transparentes com quadros alinhados, diretamente do render do jogo."""
from pathlib import Path
import pygame
import sprites
from characters import load_character
from characters.diavolo import ROWS, COMBOS, animation
from renders.diavolo_render import backdrop_frame

SAMPLES=(0,.15,.29,.35,.44,.54,.64,.85)

def exportar(dest=None):
    dest=Path(dest or Path(__file__).with_name('diavolo_spritesheets'));dest.mkdir(parents=True,exist_ok=True)
    data=load_character('diavolo');cw=sprites.clip_canvas_width(data.rig);sc=2
    def frame(p):return sprites.render_pose(data.rig,sprites.full(p),scale=sc,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
    idle=[frame(p) for p in data.poses['idle']]
    rows=[]
    for slot,name,style,hits in ROWS:
        rows.append((slot,name,[frame(animation(slot,u,data.moves[slot])) for u in SAMPLES]))
    combos=[(slot,name,[frame(animation(slot,u,data.moves[slot])) for u in SAMPLES]) for slot,(name,_,_) in COMBOS.items()]
    # Shared crop preserves the same pivot on every frame, across all sheets.
    rects=[f.get_bounding_rect(min_alpha=1) for f in idle+[f for _,_,fs in rows+combos for f in fs]]
    x0=max(0,min(r.x for r in rects)-8);y0=max(0,min(r.y for r in rects)-8);x1=min(cw*sc,max(r.x+r.width for r in rects)+8);y1=min(sprites.CH*sc,max(r.y+r.height for r in rects)+8)
    W,H=x1-x0,y1-y0;crop=pygame.Rect(x0,y0,W,H)
    def save_sheet(path,grid):
        out=pygame.Surface((W*8,H*len(grid)),pygame.SRCALPHA)
        for j,fs in enumerate(grid):
            for i,f in enumerate(fs):out.blit(f.subsurface(crop),(i*W,j*H))
        pygame.image.save(out,str(dest/path))
    save_sheet('Diavolo_Idle.png',[idle])
    groups=[('01_Terrestres',rows[:18]),('02_Aereos',rows[18:31]),('03_Supremos',rows[31:]),('04_Combos_J_K',combos)]
    for title,rr in groups:save_sheet('Diavolo_'+title+'.png',[fs for _,_,fs in rr])
    b=idle[0].get_bounding_rect(min_alpha=1).inflate(12,12).clip(idle[0].get_rect());pygame.image.save(idle[0].subsurface(b),str(dest/'Diavolo_King_Crimson.png'))
    # Background effects separately: the engine draws these behind both fighters.
    bw,bh=320,180;bg=pygame.Surface((bw*4,bh*2),pygame.SRCALPHA)
    for j,k in enumerate(('erase','barrage')):
        for i,u in enumerate((.08,.24,.48,.8)):
            f=pygame.Surface((bw,bh),pygame.SRCALPHA);backdrop_frame(f,k,u,i*28+10);bg.blit(f,(i*bw,j*bh))
    pygame.image.save(bg,str(dest/'Diavolo_VFX_Fundos.png'))
    lines=['Spritesheets Diavolo / King Crimson','Cada célula: %d x %d pixels; 8 colunas. Fundo transparente nos sprites.'%(W,H),'Pivô em cada célula: (%d, %d).'%(cw*sc//2-x0,sprites.GY*sc-y0),'Colunas (fase normalizada): '+', '.join(map(str,SAMPLES)),'Idle: 8 quadros em loop.','Fundos VFX: 4 colunas, 2 linhas (Time Erasure; Barrage), células 320 x 180.','']
    for title,rr in groups:
        lines.append(title)
        for i,(slot,name,_) in enumerate(rr,1):lines.append(f'{i:02d} {slot}: {name}')
        lines.append('')
    (dest/'LEIA-ME.txt').write_text('\n'.join(lines),encoding='utf-8')
if __name__=='__main__':exportar()

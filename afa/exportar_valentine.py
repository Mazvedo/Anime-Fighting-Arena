"""Exporta spritesheets transparentes do Funny Valentine / D4C."""
from pathlib import Path
import pygame
import sprites
from characters import load_character
from characters.valentine import ROWS, COMBOS, animation
from renders.valentine_render import backdrop_frame

SAMPLES=(0,.15,.29,.35,.44,.54,.64,.85)

def exportar(dest=None):
    dest=Path(dest or Path(__file__).with_name('valentine_spritesheets')); dest.mkdir(parents=True,exist_ok=True)
    data=load_character('valentine'); cw=sprites.clip_canvas_width(data.rig); sc=2
    def frame(p): return sprites.render_pose(data.rig,sprites.full(p),scale=sc,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
    idle=[frame(p) for p in data.poses['idle']]
    rows=[]
    for slot,name,style,hits in ROWS:
        rows.append((slot,name,[frame(animation(slot,u,data.moves[slot])) for u in SAMPLES]))
    combos=[(slot,name,[frame(animation(slot,u,data.moves[slot])) for u in SAMPLES]) for slot,(name,_,_) in COMBOS.items()]
    rects=[f.get_bounding_rect(min_alpha=1) for f in idle+[f for _,_,fs in rows+combos for f in fs]]
    x0=max(0,min(r.x for r in rects)-8); y0=max(0,min(r.y for r in rects)-8); x1=min(cw*sc,max(r.x+r.width for r in rects)+8); y1=min(sprites.CH*sc,max(r.y+r.height for r in rects)+8)
    W,H=x1-x0,y1-y0; crop=pygame.Rect(x0,y0,W,H)
    def save_sheet(path,grid):
        out=pygame.Surface((W*8,H*len(grid)),pygame.SRCALPHA)
        for j,fs in enumerate(grid):
            for i,f in enumerate(fs): out.blit(f.subsurface(crop),(i*W,j*H))
        pygame.image.save(out,str(dest/path))
    save_sheet('Valentine_Idle.png',[idle])
    groups=[('01_Terrestres',rows[:18]),('02_Aereos',rows[18:31]),('03_Supremos',rows[31:]),('04_Combos_J_K',combos)]
    for title,rr in groups: save_sheet('Valentine_'+title+'.png',[fs for _,_,fs in rr])
    b=idle[0].get_bounding_rect(min_alpha=1).inflate(12,12).clip(idle[0].get_rect()); pygame.image.save(idle[0].subsurface(b),str(dest/'Funny_Valentine_D4C.png'))
    bw,bh=320,180; bg=pygame.Surface((bw*4,bh*2),pygame.SRCALPHA)
    for j,k in enumerate(('portal','love')):
        for i,u in enumerate((.08,.24,.48,.8)):
            f=pygame.Surface((bw,bh),pygame.SRCALPHA); backdrop_frame(f,k,u,i*28+10); bg.blit(f,(i*bw,j*bh))
    pygame.image.save(bg,str(dest/'Valentine_VFX_Fundos.png'))
    (dest/'LEIA-ME.txt').write_text('Funny Valentine / D4C\nSpritesheets exportadas do render do jogo.\n',encoding='utf-8')

if __name__=='__main__': exportar()

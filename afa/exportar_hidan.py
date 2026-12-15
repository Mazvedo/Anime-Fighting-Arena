"""Exporta os quadros reais do renderizador procedural do Hidan."""
from pathlib import Path
import pygame,sprites
from characters import load_character
from renders.hidan_render import frame,effect

def exportar(dest):
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    c=load_character('hidan');cw=sprites.clip_canvas_width(c.rig);g=sprites.GY
    def body(p):return sprites.render_pose(c.rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,g))
    idle=sprites.character_idle_poses(c,8);f=body(idle[0]);pygame.image.save(f.subsurface(f.get_bounding_rect(min_alpha=1)),str(dest/'Hidan_Sprite.png'))
    cols=8;W,H=340,220;anchor=(120,185)
    rows=['idle','walk_f']+list(c.moves)+['vfx_arc','vfx_return','vfx_storm','vfx_seal']
    sheet=pygame.Surface((W*cols,H*len(rows)),pygame.SRCALPHA)
    for row,slot in enumerate(rows):
        for i in range(cols):
            u=i/(cols-1);cell=pygame.Surface((W,H),pygame.SRCALPHA)
            if slot.startswith('vfx_'):effect(cell,slot[4:],170,105,180,140,i*6+3)
            else:
                if slot=='idle':f=body(idle[i])
                elif slot=='walk_f':f=body(sprites._walk_poses()[i])
                else:f=frame(c,slot,u)
                cell.blit(f,(anchor[0]-cw//2,anchor[1]-g))
                m=c.moves.get(slot)
                if m and m.projectile and 3<=i<=6:
                    d=m.projectile;effect(cell,d.name.split(':')[1],anchor[0]+75+(i-3)*20*(d.speed>0),anchor[1]-d.spawn[1],*d.size,(i-3)*max(1,d.lifetime-1)/4+2)
            sheet.blit(cell,(i*W,row*H))
    pygame.image.save(sheet,str(dest/'Hidan_Spritesheet.png'))
    (dest/'HIDAN_SPRITESHEET.txt').write_text(f'{cols} colunas, {len(rows)} linhas. Células {W} x {H}, pivô {anchor}.\n'+'\n'.join(f'{i+1}: {n}' for i,n in enumerate(rows)),encoding='utf-8')
    print(len(rows)*cols,'quadros')
if __name__=='__main__':exportar(Path(__file__).with_name('hidan_pngs'))

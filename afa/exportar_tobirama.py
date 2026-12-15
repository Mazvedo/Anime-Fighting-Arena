"""Exporta sprite e uma folha de 8 quadros por linha. Requer pygame-ce."""
from pathlib import Path
import pygame, sprites
from characters import load_character
from renders.tobirama_render import frame,water,burst,style
from characters.tobirama import WATER,ALIASES

def exportar(dest):
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    c=load_character('tobirama');cw=sprites.clip_canvas_width(c.rig);g=sprites.GY
    def body(p):return sprites.render_pose(c.rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,g))
    idle=sprites.character_idle_poses(c,8);f=body(idle[0]);r=f.get_bounding_rect(min_alpha=1);crop=f.subsurface(r);pygame.image.save(crop,str(dest/'Tobirama_Sprite.png'))
    W,H=540,340;cols=8;anchor=(105,290)
    rows=['idle','walk_f','intro','win']+list(c.moves)+['vfx_impacto','vfx_agua','vfx_supremo']
    sheet=pygame.Surface((W*cols,H*len(rows)),pygame.SRCALPHA)
    for row,slot in enumerate(rows):
        for i in range(cols):
            u=i/(cols-1);cell=pygame.Surface((W,H),pygame.SRCALPHA)
            if slot.startswith('vfx_'):
                if slot=='vfx_impacto':burst(cell,270,225,30+16*u,i*2)
                else:water(cell,'cinema' if slot=='vfx_supremo' else 'dragon',270,220,440 if slot=='vfx_supremo' else 240,280 if slot=='vfx_supremo' else 150,i*5)
            else:
                if slot=='idle':f=body(idle[i])
                elif slot=='walk_f':f=body(sprites._walk_poses()[i])
                elif slot in ('intro','win'):f=body(sprites.sample(c.poses[slot],u))
                else:f=frame(c,slot,u)
                cell.blit(f,(anchor[0]-cw//2,anchor[1]-g))
                # Composite the real projectile renderer at representative positions.
                k=style(slot)
                if k!='melee' and 2<=i<=6:
                    spec=WATER[ALIASES.get(slot,slot)];w,h=spec[4];x=260 if spec[5]==0 else 175+30*(i-2)
                    water(cell,k,x,anchor[1]-65,w,h,(i-1)*max(3,(spec[2]*spec[3])//6))
            sheet.blit(cell,(i*W,row*H))
    pygame.image.save(sheet,str(dest/'Tobirama_Spritesheet.png'))
    (dest/'TOBIRAMA_SPRITESHEET.txt').write_text(f'Grade: {cols} colunas, {len(rows)} linhas; célula {W} x {H}; pivô {anchor}.\n'+ '\n'.join(f'{i+1}: {n}' for i,n in enumerate(rows)),encoding='utf-8')
    print(len(rows)*cols,'quadros')
if __name__=='__main__':exportar(Path(__file__).with_name('tobirama_pngs'))

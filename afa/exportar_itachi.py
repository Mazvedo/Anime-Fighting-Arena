"""Exports the actual procedural fighter and a transparent sheet with all moves."""
from pathlib import Path
import pygame,sprites
from characters import load_character
from renders.itachi_video_render import frame,effect,impact,backdrop_frame

def exportar(dest):
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    c=load_character('itachi');cw=sprites.clip_canvas_width(c.rig);g=sprites.GY
    def body(p):return sprites.render_pose(c.rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,g))
    idle=sprites.character_idle_poses(c,8);f=body(idle[0]);rect=f.get_bounding_rect(min_alpha=1);sprite=f.subsurface(rect);pygame.image.save(sprite,str(dest/'Itachi_Sprite.png'))
    cols=8;W,H=420,255;anchor=(140,209)
    rows=['idle','walk_f']+list(c.moves)+['vfx_impacto','vfx_fire','vfx_orb','vfx_crows','vfx_black','vfx_inferno','vfx_flash','vfx_tomoe','vfx_susanoo','vfx_moon','fundo_tsukuyomi']
    sheet=pygame.Surface((W*cols,H*len(rows)),pygame.SRCALPHA)
    for row,slot in enumerate(rows):
        for i in range(cols):
            u=i/(cols-1);cell=pygame.Surface((W,H),pygame.SRCALPHA)
            if slot.startswith('vfx_'):
                if slot=='vfx_impacto':impact(cell,210,120,u*.17,.2,True,1,'palm',True)
                else:effect(cell,slot[4:],210,120,180,130,i*6+3)
            elif slot=='fundo_tsukuyomi':backdrop_frame(cell,'moon',u,i*14)
            else:
                if slot=='idle':f=body(idle[i])
                elif slot=='walk_f':f=body(sprites._walk_poses()[i])
                else:f=frame(c,slot,u)
                cell.blit(f,(anchor[0]-cw//2,anchor[1]-g))
                m=c.moves.get(slot)
                if m and m.projectile and 3<=i<=6:
                    d=m.projectile;k=d.name.split(':')[1];w,h=d.size
                    effect(cell,k,anchor[0]+65+(i-3)*25*(d.speed>0),anchor[1]-d.spawn[1],w,h,(i-3)*max(1,d.lifetime-1)/4+2)
            sheet.blit(cell,(i*W,row*H))
    pygame.image.save(sheet,str(dest/'Itachi_Spritesheet_Moveset.png'))
    (dest/'ITACHI_SPRITESHEET.txt').write_text(f'{cols} colunas, {len(rows)} linhas. Células {W} x {H}, pivô {anchor}.\n'+'\n'.join(f'{i+1}: {n}' for i,n in enumerate(rows)),encoding='utf-8')
    print(len(rows)*cols,'quadros')
if __name__=='__main__':exportar(Path(__file__).with_name('itachi_pngs'))

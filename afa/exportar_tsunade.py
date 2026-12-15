"""Export the actual game renderer's sprite and a single transparent spritesheet."""
from pathlib import Path
import pygame,sprites
from characters import load_character
from renders.tsunade_render import frame,effect,flare,ground,chakra

def exportar(dest):
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    c=load_character('tsunade');cw=sprites.clip_canvas_width(c.rig);g=sprites.GY
    def body(p):return sprites.render_pose(c.rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,g))
    idle=sprites.character_idle_poses(c,8);f=body(idle[0]);r=f.get_bounding_rect(min_alpha=1);pygame.image.save(f.subsurface(r),str(dest/'Tsunade_Sprite.png'))
    cols=8;W,H=390,220;anchor=(125,185)
    rows=['idle','walk_f','intro','win']+list(c.moves)+['vfx_impacto','vfx_chakra','vfx_rochas','vfx_katsuyu','vfx_esferas','vfx_chakra_verde']
    sheet=pygame.Surface((W*cols,H*len(rows)),pygame.SRCALPHA)
    for row,slot in enumerate(rows):
        for i in range(cols):
            u=i/(cols-1);cell=pygame.Surface((W,H),pygame.SRCALPHA)
            if slot.startswith('vfx_'):
                if slot=='vfx_impacto':flare(cell,195,110,12+26*u,i*4)
                elif slot in ('vfx_chakra','vfx_chakra_verde'):chakra(cell,195,110,12+25*u,i*6,slot.endswith('verde'))
                elif slot=='vfx_rochas':ground(cell,195,185,65,i*5,True)
                else:effect(cell,{'vfx_katsuyu':'slug','vfx_esferas':'orbs'}[slot],195,115,150,125,i*7)
            else:
                if slot=='idle':f=body(idle[i])
                elif slot=='walk_f':f=body(sprites._walk_poses()[i])
                elif slot in ('intro','win'):f=body(sprites.sample(c.poses[slot],u))
                else:f=frame(c,slot,u)
                cell.blit(f,(anchor[0]-cw//2,anchor[1]-g))
                m=c.moves.get(slot)
                if m and m.projectile and 2<=i<=6:
                    d=m.projectile;k=d.name.split(':')[1];w,h=d.size
                    effect(cell,k,anchor[0]+d.spawn[0]+(i-2)*23*(d.speed>0),anchor[1]-d.spawn[1],w,h,(i-1)*5)
            sheet.blit(cell,(i*W,row*H))
    pygame.image.save(sheet,str(dest/'Tsunade_Spritesheet.png'))
    (dest/'TSUNADE_SPRITESHEET.txt').write_text(f'{cols} colunas, {len(rows)} linhas. Células {W} x {H}, pivô {anchor}.\n'+'\n'.join(f'{i+1}: {n}' for i,n in enumerate(rows)),encoding='utf-8')
    print(len(rows)*cols,'quadros')
if __name__=='__main__':exportar(Path(__file__).with_name('tsunade_pngs'))

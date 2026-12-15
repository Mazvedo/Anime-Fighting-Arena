"""Export from the actual procedural game renderer."""
from pathlib import Path
import pygame,sprites
from characters import load_character
from characters.konan import PROJECTILES
from renders.konan_render import frame,effect

def exportar(dest):
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    c=load_character('konan');cw=sprites.clip_canvas_width(c.rig);g=sprites.GY
    def render(p):return sprites.render_pose(c.rig,p,canvas=(cw,sprites.CH),anchor=(cw//2,g))
    def save(f,name):pygame.image.save(f.subsurface(f.get_bounding_rect(min_alpha=1)),str(dest/(name+'.png')))
    idle=sprites.character_idle_poses(c,8)
    save(render(idle[0]),'Konan_Sprite');save(frame(c,'sp_ult',.50),'Konan_Asas')
    N=8;W,H=440,310;anchor=(135,245);cols=16
    rows=['idle','walk_f']+list(c.moves)+['vfx_'+k for k in PROJECTILES]
    sheet=pygame.Surface((cols*W,((len(rows)+1)//2)*H),pygame.SRCALPHA)
    for row,slot in enumerate(rows):
        for i in range(N):
            u=i/(N-1);cell=pygame.Surface((W,H),pygame.SRCALPHA)
            if slot.startswith('vfx_'):effect(cell,slot[4:],220,150,230,240,i*7+3)
            else:
                if slot=='idle':f=render(idle[i])
                elif slot=='walk_f':f=render(sprites._walk_poses()[i])
                else:f=frame(c,slot,u)
                cell.blit(f,(anchor[0]-cw//2,anchor[1]-g))
                m=c.moves.get(slot)
                if m and m.projectile and 3<=i<=6:
                    pd=m.projectile;effect(cell,pd.name.split(':')[1],280,anchor[1]-95,min(250,pd.size[0]),min(270,pd.size[1]),i*8)
            sheet.blit(cell,((i+(row%2)*N)*W,(row//2)*H))
    pygame.image.save(sheet,str(dest/'Konan_Spritesheet.png'))
    (dest/'KONAN_SPRITESHEET.txt').write_text(f'{cols} colunas; células {W}x{H}; cada grupo ocupa {N} células. Pivô {anchor}.\n'+'\n'.join(f'{i}: {n}' for i,n in enumerate(rows)),encoding='utf-8')
    print(len(rows)*N,'quadros',sheet.get_size())
if __name__=='__main__':exportar(Path(__file__).with_name('konan_pngs'))

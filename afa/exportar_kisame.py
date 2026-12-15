"""Export the procedural sprites and effects in one transparent atlas."""
from pathlib import Path
import pygame,sprites
from characters import load_character
from renders.kisame_render import frame,effect,fusion_data

def exportar(dest):
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    c=load_character('kisame');cw=sprites.clip_canvas_width(c.rig);g=sprites.GY
    def render(d,p):return sprites.render_pose(d.rig,p,canvas=(cw,sprites.CH),anchor=(cw//2,g))
    for d,name in ((c,'Kisame_Sprite'),(fusion_data(c),'Kisame_Fusao')):
        f=render(d,sprites.character_idle_poses(d,8)[0]);pygame.image.save(f.subsurface(f.get_bounding_rect(min_alpha=1)),str(dest/(name+'.png')))
    N=8;W,H=400,250;anchor=(135,195);cols=16
    rows=['idle','walk_f','fusion_idle']+list(c.moves)+['vfx_'+k for k in ('slash','wave','shark','dragon','pillar','ocean','school')]
    sheet=pygame.Surface((cols*W,((len(rows)+1)//2)*H),pygame.SRCALPHA)
    for row,slot in enumerate(rows):
        for i in range(N):
            u=i/(N-1);cell=pygame.Surface((W,H),pygame.SRCALPHA)
            if slot.startswith('vfx_'):effect(cell,slot[4:],200,110,200,155,i*7+3)
            else:
                if slot=='idle':f=render(c,sprites.character_idle_poses(c,N)[i])
                elif slot=='walk_f':f=render(c,sprites._walk_poses()[i])
                elif slot=='fusion_idle':
                    d=fusion_data(c);p=sprites.character_idle_poses(d,N)[i];p['kisame_u']=u;f=render(d,p)
                else:f=frame(c,slot,u)
                cell.blit(f,(anchor[0]-cw//2,anchor[1]-g))
                m=c.moves.get(slot)
                if m and m.projectile and 3<=i<=6:
                    pd=m.projectile;effect(cell,pd.name.split(':')[1],245,anchor[1]-55,min(205,pd.size[0]),min(170,pd.size[1]),i*8)
            sheet.blit(cell,((i+(row%2)*N)*W,(row//2)*H))
    pygame.image.save(sheet,str(dest/'Kisame_Spritesheet.png'))
    (dest/'KISAME_SPRITESHEET.txt').write_text(f'{cols} colunas; células {W}x{H}; cada grupo ocupa {N} células.\n'+'\n'.join(f'{i}: {n}' for i,n in enumerate(rows)),encoding='utf-8')
    print(len(rows)*N,'quadros',sheet.get_size())
if __name__=='__main__':exportar(Path(__file__).with_name('kisame_pngs'))

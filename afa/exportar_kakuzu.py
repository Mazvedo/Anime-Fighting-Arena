from pathlib import Path
import pygame,sprites
from characters import load_character
from characters.kakuzu import form_data
from renders.kakuzu_render import frame,effect

def exportar(dest):
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    c=load_character('kakuzu');cw=sprites.clip_canvas_width(c.rig);g=sprites.GY
    cols=8; W,H=360,225;anchor=(155,185)
    rows=[(form,slot) for form in (0,1) for slot in ['idle','walk_f']+list(c.moves)]+[(0,'vfx_'+k) for k in ('fire','earth','wind','lightning','thread','combo','storm')]
    # Reflow to keep PNG height under typical texture-size limits.
    columns=16; sheet=pygame.Surface((W*columns,H*((len(rows)+1)//2)),pygame.SRCALPHA)
    for form,d in [(0,c),(1,form_data(c))]:
        f=sprites.render_pose(d.rig,sprites.character_idle_poses(d,8)[0],canvas=(cw,sprites.CH),anchor=(cw//2,g))
        pygame.image.save(f.subsurface(f.get_bounding_rect(min_alpha=1)),str(dest/('Kakuzu_Forma_Final.png' if form else 'Kakuzu_Sprite.png')))
    for row,(form,slot) in enumerate(rows):
        d=form_data(c) if form else c
        for i in range(cols):
            u=i/(cols-1);cell=pygame.Surface((W,H),pygame.SRCALPHA)
            if slot.startswith('vfx_'):effect(cell,slot[4:],180,110,210,140,i*7+3)
            else:
                if slot=='idle':p=sprites.character_idle_poses(d,8)[i]
                elif slot=='walk_f':p=sprites._walk_poses()[i]
                else:p=None
                f=frame(d,slot,u) if p is None else sprites.render_pose(d.rig,p,canvas=(cw,sprites.CH),anchor=(cw//2,g))
                cell.blit(f,(anchor[0]-cw//2,anchor[1]-g))
                m=d.moves.get(slot)
                if m and m.projectile and 3<=i<=6:
                    pd=m.projectile;effect(cell,pd.name.split(':')[1],220,anchor[1]-44,min(180,pd.size[0]),pd.size[1],i*8)
            sheet.blit(cell,((i+(row%2)*cols)*W,(row//2)*H))
    pygame.image.save(sheet,str(dest/'Kakuzu_Spritesheet.png'))
    (dest/'KAKUZU_SPRITESHEET.txt').write_text(f'{columns} colunas, {(len(rows)+1)//2} linhas, células {W}x{H}. Cada grupo ocupa 8 células.\n'+'\n'.join(f'{i}: forma {form}, {slot}' for i,(form,slot) in enumerate(rows)),encoding='utf-8')
    print(len(rows)*cols,'quadros')
if __name__=='__main__':exportar(Path(__file__).with_name('kakuzu_pngs'))

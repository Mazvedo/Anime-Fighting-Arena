from pathlib import Path
import pygame,sprites
from characters import load_character
from characters.grimmjow import PROJ
from renders.grimmjow_render import frame,effect

def export(dest):
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True);c=load_character('grimmjow');cw=sprites.clip_canvas_width(c.rig);g=sprites.GY;H=sprites.CH
    for name,pose in [('Grimmjow_Sprite',c.poses['idle'][0]),('Grimmjow_Pantera',dict(c.poses['idle'][0],grimm_pantera=True))]:
        im=sprites.render_pose(c.rig,sprites.full(pose),canvas=(cw,H),anchor=(cw//2,g));pygame.image.save(im.subsurface(im.get_bounding_rect()),str(dest/(name+'.png')))
    frames=[];labels=[]
    for slot in c.moves:
        for u in (0,.12,.25,.38,.50,.65,.80,.95,1):frames.append(frame(c,slot,u));labels.append(f'{slot} u={u}')
    for k,(gap,size,speed) in PROJ.items():
        for t in (0,5,15,30,60,120,170,200):
            im=pygame.Surface((cw,H),pygame.SRCALPHA);effect(im,k,cw//2,g-60,*size,t);frames.append(im);labels.append(f'VFX {k} t={t}')
    cols=12;cellw=400;cellh=264;rows=(len(frames)+cols-1)//cols;sheet=pygame.Surface((cols*cellw,rows*cellh),pygame.SRCALPHA)
    for i,im in enumerate(frames):
        im=pygame.transform.scale(im,(cellw,cellh));sheet.blit(im,((i%cols)*cellw,(i//cols)*cellh))
    pygame.image.save(sheet,str(dest/'Grimmjow_Spritesheet.png'));(dest/'Grimmjow_Spritesheet_Mapa.txt').write_text(f'{len(frames)} quadros; células {cellw}x{cellh}; {cols} colunas.\n'+'\n'.join(f'{i+1}: {n}' for i,n in enumerate(labels)),encoding='utf8');print(len(frames),'frames exported')
if __name__=='__main__':
    import sys
    export(sys.argv[1] if len(sys.argv)>1 else 'grimmjow_pngs')

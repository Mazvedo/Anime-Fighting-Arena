"""Exporta animações pelo renderizador original. Requer pygame e Pillow."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
from pathlib import Path
from types import SimpleNamespace
import pygame
from PIL import Image
from characters import load_character
from luffy_pts_evolution import fighter_frame, DURATION

def export(out='Luffy_PTS_GIFs'):
    pygame.init(); pygame.display.set_mode((1,1))
    for form in (0,1):
        data=load_character('luffy_pts',form)
        folder=Path(out)/('Gear_2' if form else 'Normal');folder.mkdir(parents=True,exist_ok=True)
        for slot,move in data.moves.items():
            transform=slot=='hv_ult' and not form
            frames=[]
            for t in range(DURATION if transform else move.startup+move.active+move.recovery):
                f=SimpleNamespace(data=data,state='pts_transform' if transform else 'attack',pts_transform_t=t,move=move,move_f=t,facing=1,anim_info=lambda:('attack',t,0))
                surf=fighter_frame(f)
                bg=pygame.Surface(surf.get_size());bg.fill((35,39,49));bg.blit(surf,(0,0))
                frames.append(Image.frombytes('RGB',bg.get_size(),pygame.image.tobytes(bg,'RGB')))
            if frames: frames[0].save(folder/(slot+'.gif'),save_all=True,append_images=frames[1:],duration=17,loop=0)
    pygame.quit()
if __name__=='__main__':export()

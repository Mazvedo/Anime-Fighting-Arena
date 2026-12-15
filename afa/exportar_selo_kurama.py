"""Exporta as duas prévias do cenário com o renderizador e sprites do jogo."""
from pathlib import Path
import os
import sys
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
import pygame
from stages import load_stage
from settings import INTERNAL_W, INTERNAL_H, GROUND_Y
from characters import load_character
import sprites


def exportar(dest=None):
    dest=Path(dest or Path(__file__).parent);dest.mkdir(parents=True,exist_ok=True)
    pygame.init();pygame.display.set_mode((1,1))
    arena=load_stage('selo_kurama')
    s=pygame.Surface((INTERNAL_W,INTERNAL_H))
    arena.draw(s,(arena.width-INTERNAL_W)/2,.5)
    pygame.image.save(s,str(dest/'Selo_da_Kurama.png'))
    for char,x,flip in [('naruto',205,False),('sasuke',435,True)]:
        data=load_character(char);cw=sprites.clip_canvas_width(data.rig)
        fr=sprites.render_pose(data.rig,sprites.character_idle_poses(data)[0],canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        if flip:fr=pygame.transform.flip(fr,True,False)
        pygame.draw.ellipse(s,(35,28,22),(x-20,GROUND_Y-2,40,7))
        s.blit(fr,(x-fr.get_width()//2,GROUND_Y-sprites.GY))
    pygame.image.save(s,str(dest/'Selo_da_Kurama_Com_Lutadores.png'))
    pygame.quit()

if __name__=='__main__':exportar(sys.argv[1] if len(sys.argv)>1 else None)

"""Exporta os sprites reais do renderizador do jogo, usando pygame-ce."""
from pathlib import Path
import pygame
import sprites
from characters import load_character
from characters.kira import animation,ROWS

def exportar(dest=None):
    dest=Path(dest or Path(__file__).with_name('kira_png'));dest.mkdir(parents=True,exist_ok=True)
    data=load_character('kira');cw=sprites.clip_canvas_width(data.rig)
    def save(pose,name):
        frame=sprites.render_pose(data.rig,sprites.full(pose),scale=2,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
        bounds=frame.get_bounding_rect(min_alpha=1).inflate(16,16).clip(frame.get_rect())
        pygame.image.save(frame.subsurface(bounds),str(dest/name))
    save(data.poses['idle'][0],'Kira_Killer_Queen.png')
    for slot,_,_,_ in ROWS:
        for i,u in enumerate((.22,.43,.57,.79)):
            save(animation(slot,u,data.moves[slot]),f'{slot}_{i+1:02d}.png')
if __name__=='__main__':exportar()

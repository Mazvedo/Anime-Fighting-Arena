"""Exporta o frame idle do renderizador original do jogo, em PNG transparente."""
from pathlib import Path
import pygame
import sprites
from characters import load_character

def exportar():
    data = load_character("jonathan")
    cw = sprites.clip_canvas_width(data.rig)
    frame = sprites.render_pose(data.rig, sprites.full(data.poses["idle"][0]), canvas=(cw, sprites.CH), anchor=(cw//2, sprites.GY))
    bounds = frame.get_bounding_rect(min_alpha=1).inflate(8, 8).clip(frame.get_rect())
    dest = Path(__file__).with_name("Jonathan_sprite.png")
    pygame.image.save(frame.subsurface(bounds), str(dest))
    print(dest)

if __name__ == "__main__":
    exportar()

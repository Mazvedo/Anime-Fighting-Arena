"""Exporta as duas prévias do cenário Inferno de Dragon Ball Z com o renderizador do jogo."""
from pathlib import Path
import os, sys
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
import pygame
from stages import load_stage
from settings import INTERNAL_W, INTERNAL_H, GROUND_Y
from characters import load_character
import sprites


def _fighter_frame(char_id):
    data = load_character(char_id)
    cw = sprites.clip_canvas_width(data.rig)
    return sprites.render_pose(
        data.rig,
        sprites.character_idle_poses(data)[0],
        canvas=(cw, sprites.CH),
        anchor=(cw // 2, sprites.GY),
    )


def exportar(dest=None):
    dest = Path(dest or Path(__file__).parent)
    dest.mkdir(parents=True, exist_ok=True)
    pygame.init()
    pygame.display.set_mode((1, 1))
    arena = load_stage('inferno_dbz')
    surf = pygame.Surface((INTERNAL_W, INTERNAL_H))
    arena.draw(surf, (arena.width - INTERNAL_W) / 2, .65)
    pygame.image.save(surf, str(dest / 'Inferno_Dragon_Ball_Z.png'))

    fighters = [
        ('base_goku', 210, False),
        ('final_form_frieza', 435, True),
    ]
    for char_id, x, flip in fighters:
        frame = _fighter_frame(char_id)
        if flip:
            frame = pygame.transform.flip(frame, True, False)
        pygame.draw.ellipse(surf, (100, 60, 105), (x - 20, GROUND_Y - 2, 40, 7))
        surf.blit(frame, (x - frame.get_width() // 2, GROUND_Y - sprites.GY))

    pygame.image.save(surf, str(dest / 'Inferno_Dragon_Ball_Z_Com_Lutadores.png'))
    pygame.quit()


if __name__ == '__main__':
    exportar(sys.argv[1] if len(sys.argv) > 1 else None)

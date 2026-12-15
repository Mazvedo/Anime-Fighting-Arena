"""Exporta dash frontal e traseiro usando a simulação e o VFX do jogo."""
from pathlib import Path
import sys
import pygame
import sprites
from animation import SpriteBank, fighter_frame
from characters import load_character
from stages import load_stage
from match import Match
from inputs import Controls, NEUTRAL
from settings import GROUND_Y, INTERNAL_W, INTERNAL_H
from renders.kizaru_dash import draw


def exportar(dest):
    from PIL import Image
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    k=load_character('kizaru');g=load_character('base_goku');bank=SpriteBank()
    clips=[bank.clips(k),bank.clips(g)];stage=load_stage('inferno_dbz')
    def image(s):
        if hasattr(s,'im'):return s.im.convert('RGB')
        return Image.frombytes('RGB',s.get_size(),pygame.image.tostring(s,'RGB'))
    for direction, name in ((1,'Frontal'),(-1,'Traseiro')):
        m=Match(k,g,stage,mode='training',round_time=0);m._begin_fight();f,o=m.fighters
        f.x=300 if direction==1 else 640;o.x=890;m.camera_x=max(0,min(stage.width-INTERNAL_W,(f.x+o.x)/2-INTERNAL_W/2))
        # Keep the opponent in normal gameplay position and use the actual camera.
        frames=[]; durations=[]; sample=None
        def capture(duration):
            nonlocal sample
            s=pygame.Surface((INTERNAL_W,INTERNAL_H));cam=round(m.camera_x);stage.draw(s,cam,m.tick/60)
            for i, fighter in enumerate(m.fighters):
                x=round(fighter.x-cam);y=round(GROUND_Y-fighter.alt)
                pygame.draw.ellipse(s,(79,46,83),(x-16,y-2,32,6))
                if not draw(s,fighter,cam):
                    fr=fighter_frame(clips[i],fighter,bank)
                    s.blit(fr,(x-fr.get_width()//2,y-sprites.GY))
            im=image(s);frames.append(im);durations.append(duration)
            if f.state in ('dash','backdash') and f.state_t==6:sample=im.copy()
        capture(280)
        m.step(Controls(right=direction==1,left=direction==-1,dash=True),NEUTRAL)
        capture(35)
        for _ in range(22):
            m.step(NEUTRAL,NEUTRAL);capture(35)
        durations[-1]=350
        frames[0].save(dest/f'Kizaru_Dash_{name}.gif',save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=2,optimize=True)
        if sample:sample.save(dest/f'Kizaru_Dash_{name}.png')

if __name__=='__main__':
    if not hasattr(pygame.Surface((1,1)), 'im'):
        pygame.init();pygame.display.set_mode((1,1))
    exportar(sys.argv[1] if len(sys.argv)>1 else '.')

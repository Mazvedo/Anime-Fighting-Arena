"""Export PNGs transparentes usando o mesmo renderizador e pose idle da luta."""
from pathlib import Path
import pygame
import sprites
from characters import load_character
from characters.roster import ROSTER


def exportar(dest=None):
    dest=Path(dest or Path(__file__).with_name('sprites_jojo_png'))
    dest.mkdir(parents=True,exist_ok=True)
    for entry in ROSTER:
        if 'JoJo' not in entry.anime: continue
        cid=entry.id
        for form in ([0,1] if cid in ('giorno','pucci_lua_nova') else [0]):
            data=load_character(cid,form=form if cid=='giorno' else 0)
            pose=sprites.character_idle_poses(data,1)[0]
            if cid=='pucci_lua_nova' and form: pose=dict(pose,mih_active=True)
            cw=sprites.clip_canvas_width(data.rig)
            frame=sprites.render_pose(data.rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
            bounds=frame.get_bounding_rect(min_alpha=1).inflate(8,8).clip(frame.get_rect())
            fname=cid+('_requiem' if form and cid=='giorno' else '_made_in_heaven' if form else '')+'.png'
            pygame.image.save(frame.subsurface(bounds),str(dest/fname))
            print(fname)

if __name__=='__main__': exportar()

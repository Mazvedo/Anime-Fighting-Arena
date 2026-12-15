"""Export original game sprite, animation samples and VFX with pygame-ce."""
import sys
from pathlib import Path
import pygame,sprites
from characters import load_character
from characters.gilgamesh import pose_at,run_poses,intro_pose

def export(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True);d=load_character('gilgamesh');cw=sprites.clip_canvas_width(d.rig);ch=sprites.CH;anchor=(cw//2,sprites.GY)
 def frame(p):return sprites.render_pose(d.rig,sprites.full(p),canvas=(cw,ch),anchor=anchor)
 fr=frame(d.poses['idle'][0]);pygame.image.save(fr.subsurface(fr.get_bounding_rect()),str(out/'Gilgamesh_Sprite.png'))
 samples=[];mapping=[]
 for name,poses in [('idle',d.poses['idle']),('intro',[intro_pose(i/7) for i in range(8)]),('run',run_poses()),('win',d.poses['win']),*[(name,[p]) for name,p in sprites.STATIC.items()]]:
  mapping.append(f'{name}: {len(samples)+1}–{len(samples)+len(poses)}');samples.extend(poses)
 for slot,m in d.moves.items():
  mapping.append(f'{slot} — {m.name}: {len(samples)+1}–{len(samples)+8}');samples.extend(pose_at(slot,i/7,m) for i in range(8))
 cols=12;cellw=170;cellh=210;sheet=pygame.Surface((cols*cellw,((len(samples)+cols-1)//cols)*cellh),pygame.SRCALPHA)
 for i,p in enumerate(samples):
  fr=frame(p);bb=fr.get_bounding_rect();x,y,w,h=tuple(bb)
  assert w<=cellw and h<=cellh,(i,w,h)
  sheet.blit(fr.subsurface(bb),(i%cols*cellw+(cellw-w)//2,i//cols*cellh+cellh-h-3))
 pygame.image.save(sheet,str(out/'Gilgamesh_Spritesheet.png'));(out/'Gilgamesh_Mapa.txt').write_text('\n'.join(mapping),encoding='utf-8')
if __name__=='__main__':export(sys.argv[1] if len(sys.argv)>1 else 'Gilgamesh_PNGs')

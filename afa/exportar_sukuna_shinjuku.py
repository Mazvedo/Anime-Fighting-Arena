"""Export original game sprite, animation samples and VFX with pygame-ce."""
import sys
from pathlib import Path
import pygame,sprites
from characters import load_character
from characters.sukuna_shinjuku import pose_at,run_poses,intro_pose
from renders.sukuna_shinjuku_fx import effect

def export(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True);d=load_character('sukuna_shinjuku');cw=sprites.clip_canvas_width(d.rig);ch=sprites.CH;anchor=(cw//2,sprites.GY)
 def frame(p):return sprites.render_pose(d.rig,sprites.full(p),canvas=(cw,ch),anchor=anchor)
 fr=frame(d.poses['idle'][0]);pygame.image.save(fr.subsurface(fr.get_bounding_rect()),str(out/'Sukuna_Shinjuku_Sprite.png'))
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
 pygame.image.save(sheet,str(out/'Sukuna_Shinjuku_Spritesheet.png'));(out/'Sukuna_Shinjuku_Mapa.txt').write_text('\n'.join(mapping),encoding='utf-8')
 fx=[(slot,m.projectile) for slot,m in d.moves.items() if m.projectile];sheet=pygame.Surface((4*320,len(fx)*180),pygame.SRCALPHA)
 for i,(slot,p) in enumerate(fx):
  for j,u in enumerate((.10,.30,.60,.90)):
   fr=pygame.Surface((640,360),pygame.SRCALPHA);effect(fr,p.name.split(':')[1],320,220,*p.size,round((p.lifetime-1)*u),1,p.lifetime);sheet.blit(pygame.transform.scale(fr,(320,180)),(j*320,i*180))
 pygame.image.save(sheet,str(out/'Sukuna_Shinjuku_VFX.png'));(out/'Sukuna_Shinjuku_VFX_Mapa.txt').write_text('\n'.join(slot for slot,p in fx),encoding='utf-8')
 print(f'{len(samples)} sprite frames; {len(fx)*4} effect frames')
if __name__=='__main__':export(sys.argv[1] if len(sys.argv)>1 else 'Sukuna_Shinjuku_PNGs')

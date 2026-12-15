"""Export game-rendered frames and effects as transparent PNGs."""
import sys
from pathlib import Path
import pygame,sprites
from characters import load_character
from characters.bakugo import pose_at
from renders.bakugo_fx import effect

def export(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 d=load_character('bakugo');cw=sprites.clip_canvas_width(d.rig);anchor=(cw//2,sprites.GY);canvas=(cw,sprites.CH)
 im=sprites.render_pose(d.rig,sprites.full(d.poses['idle'][0]),canvas=canvas,anchor=anchor)
 pygame.image.save(im.subsurface(im.get_bounding_rect()),str(out/'Bakugou_Refeito_Sprite.png'))
 clips=sprites.build_clips(d,attack_frames=13)
 rows=[]
 for name,clip in clips.items():
  if name not in d.moves:rows.append((name,clip.frames))
 for slot,m in d.moves.items():
  rows.append((slot,[sprites.render_pose(d.rig,pose_at(slot,j/12,m),canvas=canvas,anchor=anchor) for j in range(13)]))
 # Cells preserve a common anchor, using the union of all visible frame bounds.
 bounds=[tuple(fr.get_bounding_rect()) for _,frames in rows for fr in frames]
 x0=min(r[0] for r in bounds);y0=min(r[1] for r in bounds);x1=max(r[0]+r[2] for r in bounds);y1=max(r[1]+r[3] for r in bounds)
 w,h=x1-x0+4,y1-y0+4;sheet=pygame.Surface((13*w,len(rows)*h),pygame.SRCALPHA)
 for i,(name,frames) in enumerate(rows):
  for j,fr in enumerate(frames[:13]):sheet.blit(fr.subsurface((x0,y0,w-4,h-4)),(j*w+2,i*h+2))
 pygame.image.save(sheet,str(out/'Bakugou_Refeito_Spritesheet.png'))
 (out/'Bakugou_Refeito_Mapa.txt').write_text(f'Célula: {w} x {h} px; 13 colunas. Linhas em ordem:\n'+'\n'.join(f'{i+1}: {name} ({min(13,len(frames))} quadros)' for i,(name,frames) in enumerate(rows)),encoding='utf-8')
 kinds=['ap','grenade','cluster','mine','howitzer'];W,H=330,270;sheet=pygame.Surface((W*5,H*len(kinds)),pygame.SRCALPHA)
 for i,k in enumerate(kinds):
  pd=next(m.projectile for m in d.moves.values() if m.projectile and m.projectile.name.split(':')[1]==k)
  for j,t in enumerate((2,8,15,23,32)):
   fr=pygame.Surface((640,360),pygame.SRCALPHA);effect(fr,k,320,180,*pd.size,t,1,pd.lifetime)
   sheet.blit(fr.subsurface((155,45,W,H)),(j*W,i*H))
 pygame.image.save(sheet,str(out/'Bakugou_Refeito_VFX.png'))
 print(len(rows),sum(min(13,len(frames)) for _,frames in rows),'frames',w,h)
if __name__=='__main__':export(sys.argv[1] if len(sys.argv)>1 else 'Bakugou_PNGs')

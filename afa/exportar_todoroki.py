"""Export game-rendered Shoto assets, including independent projectile VFX."""
from pathlib import Path
import sys,pygame,sprites
from characters import load_character
from characters.todoroki import SLOTS,pose_at,spec
from renders.shoto_fx import effect
from settings import GROUND_Y

def export(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True);d=load_character('todoroki');c=300;h=sprites.CH;anchor=(c//2,sprites.GY)
 s=sprites.render_pose(d.rig,sprites.character_idle_poses(d,1)[0],canvas=(c,h),anchor=anchor,scale=3);pygame.image.save(s.subsurface(s.get_bounding_rect()),str(out/'Todoroki_Sprite.png'))
 pygame.image.save(sprites.render_portrait(d),str(out/'Todoroki_Retrato.png'))
 # Common origin and crop preserve alignment between animation frames.
 x0,y0,w,ch=95,150,110,180;frames=13;sheet=pygame.Surface((w*frames,ch*len(SLOTS)),pygame.SRCALPHA)
 for i,slot in enumerate(SLOTS):
  for j in range(frames):
   im=sprites.render_pose(d.rig,pose_at(slot,j/(frames-1),d.moves[slot]),canvas=(c,h),anchor=anchor);sheet.blit(im.subsurface((x0,y0,w,ch)),(j*w,i*ch))
 pygame.image.save(sheet,str(out/'Todoroki_Spritesheet.png'))
 slots=[slot for slot in SLOTS if d.moves[slot].projectile];vw,vh=640,220;sheet=pygame.Surface((vw*3,vh*len(slots)),pygame.SRCALPHA)
 for i,slot in enumerate(slots):
  p=d.moves[slot].projectile
  for j,u in enumerate((.15,.4,.7)):
   s=pygame.Surface((700,GROUND_Y+5),pygame.SRCALPHA);effect(s,spec(slot)[1],350,GROUND_Y-43,*p.size,round(u*(p.lifetime-1)),1,p.lifetime);sheet.blit(s.subsurface((30,GROUND_Y+5-vh,vw,vh)),(j*vw,i*vh))
 pygame.image.save(sheet,str(out/'Todoroki_VFX.png'))
 (out/'Mapa.txt').write_text('SPRITESHEET: 13 quadros por linha, 110×180 px.\n'+'\n'.join(f'{i+1}: {slot} — {d.moves[slot].name}' for i,slot in enumerate(SLOTS))+'\n\nVFX: 3 quadros por linha, 640×220 px.\n'+'\n'.join(f'{i+1}: {slot} — {d.moves[slot].name}' for i,slot in enumerate(slots)),encoding='utf-8')
if __name__=='__main__':export(sys.argv[1] if len(sys.argv)>1 else 'Todoroki_PNGs')

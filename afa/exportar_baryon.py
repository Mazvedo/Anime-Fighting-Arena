"""Export actual game poses and representative effect frames."""
import sys
from pathlib import Path
import pygame,sprites
from characters import load_character
from characters.naruto_baryon import SLOTS,pose_at
from renders.baryon_render import effect,flare

def export(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True);d=load_character('naruto_baryon');cw=420;h=sprites.CH;anchor=(180,sprites.GY);top=85;ch=250;notes=[]
 im=sprites.render_pose(d.rig,sprites.full(d.poses['idle'][0]),canvas=(cw,h),anchor=anchor);pygame.image.save(im.subsurface(im.get_bounding_rect()),str(out/'Naruto_Baryon_Sprite.png'))
 for part,slots in enumerate((SLOTS[:22],SLOTS[22:]),1):
  sheet=pygame.Surface((cw*4,ch*len(slots)),pygame.SRCALPHA)
  for i,slot in enumerate(slots):
   m=d.moves[slot]
   for j,u in enumerate((.12,.42,.58,.87)):
    im=sprites.render_pose(d.rig,pose_at(slot,u,m),canvas=(cw,h),anchor=anchor)
    if j in (1,2):
     if m.projectile:
      p=m.projectile;effect(im,p.name.split(':')[1],anchor[0]+p.spawn[0],sprites.GY-p.spawn[1],*p.size,round(p.lifetime*(.3 if j==1 else .7)),1,p.lifetime)
     else:flare(im,anchor[0]+32,sprites.GY-45,24,round(u*m.total))
    sheet.blit(im.subsurface((0,top,cw,ch)),(j*cw,i*ch))
  name=f'Naruto_Baryon_VFX_{part}.png';pygame.image.save(sheet,str(out/name));notes.append(name+f' — células {cw} x {ch}, 4 quadros por linha\n'+'\n'.join(f'{i+1}: {slot} — {d.moves[slot].name}' for i,slot in enumerate(slots)))
 (out/'Mapa.txt').write_text('\n\n'.join(notes),encoding='utf-8')
if __name__=='__main__':export(sys.argv[1] if len(sys.argv)>1 else 'Naruto_Baryon_PNGs')

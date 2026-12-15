"""Export the exact procedural game sprite and representative VFX frames."""
from pathlib import Path
import pygame,sprites,sys
from characters import load_character
from characters.meliodas import SLOTS,pose_at,spec
from renders.meliodas_render import effect,arc,spark

def export(dest):
 dest=Path(dest);dest.mkdir(parents=True,exist_ok=True);notes=[]
 for form,label in enumerate(('Normal','Marca','Assalto')):
  d=load_character('meliodas_assault' if form==2 else 'meliodas',0 if form==2 else form);cw=440;g=sprites.GY;h=sprites.CH
  def body(p):return sprites.render_pose(d.rig,sprites.full(p),canvas=(cw,h),anchor=(cw//2,g))
  def save(im,n):pygame.image.save(im,str(dest/n))
  im=body(sprites.character_idle_poses(d,1)[0]);save(im.subsurface(im.get_bounding_rect()),f'Meliodas_{label}.png')
  for part in range(2):
   rows=[]
   for slot in SLOTS[part*22:(part+1)*22]:
    m=d.moves[slot];ims=[]
    for u in (0,.16,.33,.48,.64,.82,1):
     im=body(pose_at(slot,u,m,form));k=spec(slot,form)[0]
     if .33<=u<=.64:
      if m.projectile:effect(im,k,cw//2+45,g-49,*m.projectile.size,round(u*40))
      else:arc(im,cw//2+24,g-43,36,39,-1.6+u*2,1.5+u*2,(215,210,248) if not form else (147,40,226),5);spark(im,cw//2+35,g-42,25,u*40,(215,210,248) if not form else (147,40,226),8)
     ims.append(im)
    rows.append((slot,ims))
   boxes=[tuple(im.get_bounding_rect()) for _,ims in rows for im in ims];x=max(0,min(q[0] for q in boxes)-3);y=max(0,min(q[1] for q in boxes)-3);r=min(cw,max(q[0]+q[2] for q in boxes)+3);b=min(h,max(q[1]+q[3] for q in boxes)+3);ww,hh=r-x,b-y
   sheet=pygame.Surface((ww*7,hh*len(rows)),pygame.SRCALPHA)
   for iy,(_,ims) in enumerate(rows):
    for ix,im in enumerate(ims):sheet.blit(im.subsurface((x,y,ww,hh)),(ix*ww,iy*hh))
   n=f'Meliodas_{label}_VFX_{part+1}.png';save(sheet,n);notes.append(f'{n}: células {ww}x{hh}, âncora ({cw//2-x},{g-y})\n'+'\n'.join(f'{i+1}: {slot} — {d.moves[slot].name}' for i,(slot,_) in enumerate(rows)))
 (dest/'Mapa.txt').write_text('\n\n'.join(notes),encoding='utf-8')
if __name__=='__main__':export(sys.argv[1] if len(sys.argv)>1 else 'meliodas_pngs')

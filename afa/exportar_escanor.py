"""Export game-rendered sprites and sampled attack sheets."""
from pathlib import Path
import sys,pygame,sprites
from characters import load_character
from characters.escanor import SLOTS,pose_at,spec,intro_pose
from renders.escanor_render import effect

def export(dest):
 dest=Path(dest);dest.mkdir(parents=True,exist_ok=True);notes=[]
 def body(d,p,cw=440):return sprites.render_pose(d.rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY))
 def save(im,name):pygame.image.save(im,str(dest/name))
 def portrait(d,p,name):
  im=body(d,p);save(im.subsurface(im.get_bounding_rect()),name)
 d=load_character('escanor');portrait(d,intro_pose(0),'Escanor_Fraco.png')
 for form,label in ((0,'Dia'),(1,'The_One')):
  d=load_character('escanor',form);portrait(d,sprites.character_idle_poses(d,1)[0],f'Escanor_{label}.png');cw=440;g=sprites.GY;h=sprites.CH
  for part in range(2):
   rows=[]
   for slot in SLOTS[part*22:(part+1)*22]:
    m=d.moves[slot];ims=[]
    for u in (0,.18,.34,.5,.67,.83,1):
     im=body(d,pose_at(slot,u,m,form));k=spec(slot,form)[0]
     if .34<=u<=.67:
      if m.projectile:effect(im,k,cw//2+55,g-65,*m.projectile.size,round(u*40))
      else:effect(im,'ray' if k in ('finger','divine') else 'wave',cw//2+35,g-61,86,26 if k in ('finger','divine') else 90,round(u*40))
     ims.append(im)
    rows.append((slot,ims))
   boxes=[tuple(im.get_bounding_rect()) for _,ims in rows for im in ims];x=max(0,min(q[0] for q in boxes)-3);y=max(0,min(q[1] for q in boxes)-3);r=min(cw,max(q[0]+q[2] for q in boxes)+3);b=min(h,max(q[1]+q[3] for q in boxes)+3);ww,hh=r-x,b-y
   sheet=pygame.Surface((ww*7,hh*len(rows)),pygame.SRCALPHA)
   for iy,(_,ims) in enumerate(rows):
    for ix,im in enumerate(ims):sheet.blit(im.subsurface((x,y,ww,hh)),(ix*ww,iy*hh))
   name=f'Escanor_{label}_VFX_{part+1}.png';save(sheet,name);notes.append(f'{name}: células {ww}x{hh}, âncora ({cw//2-x},{g-y})\n'+'\n'.join(f'{i+1}: {slot} — {d.moves[slot].name}' for i,(slot,_) in enumerate(rows)))
 for cid,form,label in [('meliodas',0,'Normal'),('meliodas',1,'Marca'),('meliodas_assault',0,'Assalto')]:
  d=load_character(cid,form);portrait(d,sprites.character_idle_poses(d,1)[0],f'Meliodas_{label}_Corrigido.png')
 (dest/'Mapa_Escanor.txt').write_text('\n\n'.join(notes),encoding='utf-8')
if __name__=='__main__':export(sys.argv[1] if len(sys.argv)>1 else 'escanor_pngs')

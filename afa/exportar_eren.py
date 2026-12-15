"""Export Eren's actual articulated sprites and VFX (requires pygame-ce)."""
from pathlib import Path
from types import SimpleNamespace as NS
import sys,pygame,sprites
from characters import load_character
from characters.eren import TABLE,pose_at,spec
from renders.eren_render import effect,fighter_fx,backdrop,founder
from settings import GROUND_Y

def export(dest):
 dest=Path(dest);dest.mkdir(parents=True,exist_ok=True);notes=[]
 for form,label in enumerate(('Humano','Tita')):
  d=load_character('eren',form);cw=320;h=sprites.CH;g=sprites.GY
  def body(p):return sprites.render_pose(d.rig,sprites.full(p),canvas=(cw,h),anchor=(cw//2,g))
  def save(im,name):pygame.image.save(im,str(dest/name))
  im=body(sprites.character_idle_poses(d,1)[0]);save(im.subsurface(im.get_bounding_rect()),f'Eren_{label}.png')
  for part in range(2):
   rows=[]
   for slot in list(TABLE)[part*22:(part+1)*22]:
    m=d.moves[slot];ims=[]
    for u in (0,.16,.33,.48,.64,.80,1):
     im=body(pose_at(slot,u,m,form))
     if .33<=u<=.64:
      if m.projectile:effect(im,spec(slot,form)[0],cw//2+(70 if form else 42),g-42,*m.projectile.size,round(u*40))
      else:
       from renders.eren_render import burst
       burst(im,cw//2+(65 if form else 30),g-50,18 if form else 10,round(u*40))
     ims.append(im)
    rows.append((slot,ims))
   boxes=[tuple(im.get_bounding_rect()) for _,ims in rows for im in ims];x=max(0,min(b[0] for b in boxes)-3);y=max(0,min(b[1] for b in boxes)-3);r=min(cw,max(b[0]+b[2] for b in boxes)+3);b=min(h,max(q[1]+q[3] for q in boxes)+3);ww,hh=r-x,b-y
   out=pygame.Surface((ww*7,hh*len(rows)),pygame.SRCALPHA)
   for iy,(slot,ims) in enumerate(rows):
    for ix,im in enumerate(ims):out.blit(im.subsurface((x,y,ww,hh)),(ix*ww,iy*hh))
   name=f'Eren_{label}_Golpes_VFX_{part+1}.png';save(out,name);notes.append(f'{name} | célula {ww} x {hh}, âncora ({cw//2-x},{g-y})\n'+'\n'.join(f'{i+1}: {slot} — {d.moves[slot].name}' for i,(slot,_) in enumerate(rows)))
 s=pygame.Surface((640,360),pygame.SRCALPHA);founder(s,320,316,100);pygame.image.save(s,str(dest/'Eren_Fundador_VFX.png'))
 (dest/'Mapa_das_Spritesheets.txt').write_text('\n\n'.join(notes),encoding='utf-8')
if __name__=='__main__':export(sys.argv[1] if len(sys.argv)>1 else 'eren_pngs')

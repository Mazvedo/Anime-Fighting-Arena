"""Export original game sprite frames as PNG, with transparent backgrounds."""
import sys,math
from pathlib import Path
from types import SimpleNamespace as NS
import pygame,sprites
from characters import load_character
from characters.yamamoto import spec,pose_at,TABLE,intro_pose
from renders.yamamoto_render import effect
from cinematic_intros import Director,SHOT

def export(dest):
 dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
 c=load_character('yamamoto');cw=sprites.clip_canvas_width(c.rig);g=sprites.GY;h=sprites.CH
 def body(p):return sprites.render_pose(c.rig,sprites.full(p),canvas=(cw,h),anchor=(cw//2,g))
 def save(im,name):pygame.image.save(im,str(dest/name))
 im=body(c.poses['idle'][0]);save(im.subsurface(im.get_bounding_rect()),'Yamamoto_Sprite.png')
 im=body(dict(c.poses['idle'][0],yamamoto_bankai=True,yamamoto_flame=0));save(im.subsurface(im.get_bounding_rect()),'Yamamoto_Bankai.png')
 notes=[]
 def sheet(name,rows):
  boxes=[tuple(im.get_bounding_rect()) for label,ims in rows for im in ims];x=max(0,min(q[0] for q in boxes)-4);y=max(0,min(q[1] for q in boxes)-4);r=min(cw,max(q[0]+q[2] for q in boxes)+4);b=min(h,max(q[1]+q[3] for q in boxes)+4);ww,hh=r-x,b-y;cols=max(len(ims) for _,ims in rows);out=pygame.Surface((ww*cols,hh*len(rows)),pygame.SRCALPHA)
  for iy,(label,ims) in enumerate(rows):
   for ix,im in enumerate(ims):out.blit(im.subsurface((x,y,ww,hh)),(ix*ww,iy*hh))
  save(out,name);notes.append(f'{name}: {cols} colunas, célula {ww}x{hh}, âncora ({cw//2-x},{g-y})\n'+'\n'.join(f'{i+1:02} {label}' for i,(label,_) in enumerate(rows)))
 sheet('Yamamoto_Movimento.png',[(k,[body(p) for p in poses]) for k,poses in [('idle',sprites.character_idle_poses(c,8)),('walk',sprites._walk_poses()),('intro',[intro_pose(i/8) for i in range(9)]),('win',c.poses['win'])]]+[(k,[body(p)]) for k,p in sprites.STATIC.items()])
 phases=(0,.12,.25,.38,.50,.65,.80,.95,1)
 for fx in (False,True):
  for i in range(2):
   rows=[]
   for slot in list(TABLE)[i*22:(i+1)*22]:
    m=c.moves[slot];ims=[];_,k,n=spec(slot)
    for j,u in enumerate(phases):
     im=body(pose_at(slot,u,m))
     if fx and .25<=u<=.8 and k not in ('kick','punch'):
      effect(im,k,cw//2+60,g-36,*(m.projectile.size if m.projectile else (100,85)),j*5)
     ims.append(im)
    rows.append((slot+' — '+m.name,ims))
   sheet(f'Yamamoto_{"Golpes_VFX" if fx else "Spritesheet"}_{i+1}.png',rows)
 (dest/'Mapa_das_Spritesheets.txt').write_text('\n\n'.join(notes),encoding='utf-8')
if __name__=='__main__':export(sys.argv[1] if len(sys.argv)>1 else 'yamamoto_pngs')

"""Export the exact procedural game sprite and representative moves with VFX."""
from pathlib import Path
import sys,pygame,sprites
from types import SimpleNamespace
from characters import load_character
from characters.naruto_six_paths import pose_at,SLOTS
from renders.six_paths_render import effect,fighter_fx

def export(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True);notes=[]
 for form,label in ((0,'Naruto_Seis_Caminhos'),(1,'Kurama')):
  d=load_character('naruto_six_paths',form);cw=560;h=sprites.CH;anchor=(228,sprites.GY);cell=(cw,300);top=20
  im=sprites.render_pose(d.rig,sprites.full(d.poses['idle'][0]),canvas=(cw,h),anchor=anchor);pygame.image.save(im.subsurface(im.get_bounding_rect()).copy(),str(out/(label+'.png')))
  for part,slots in enumerate((SLOTS[:23],SLOTS[23:]),1):
   sheet=pygame.Surface((cell[0]*4,cell[1]*len(slots)),pygame.SRCALPHA)
   for i,slot in enumerate(slots):
    m=d.moves[slot]
    for j,u in enumerate((.12,.42,.58,.87)):
     p=pose_at(slot,u,m,form);im=sprites.render_pose(d.rig,p,canvas=(cw,h),anchor=anchor)
     if m.projectile and j in (1,2):
      pd=m.projectile;effect(im,pd.name.split(':')[1],anchor[0]+(92 if form else 70),sprites.GY-48,*pd.size,round(pd.lifetime*(.18 if j==1 else .58)),1,SimpleNamespace(data=d),pd.lifetime)
     elif not m.projectile and j in (1,2):
      from renders.ninja_rework_render import crescent
      crescent(im,anchor[0]+(65 if form else 31),sprites.GY-(70 if form else 44),56 if form else 29,round(u*m.total),(255,190,38))
     sheet.blit(im.subsurface((0,top,*cell)),(j*cell[0],i*cell[1]))
   name=f'{label}_VFX_{part}.png';pygame.image.save(sheet,str(out/name));notes.append(name+f' — células {cell[0]}x{cell[1]}, 4 quadros por linha, âncora ({anchor[0]},{sprites.GY-top})\n'+'\n'.join(f'{i+1}. {slot}: {d.moves[slot].name}' for i,slot in enumerate(slots)))
 (out/'Mapa.txt').write_text('\n\n'.join(notes),encoding='utf-8')
if __name__=='__main__':export(sys.argv[1] if len(sys.argv)>1 else 'Naruto_Seis_Caminhos_PNGs')

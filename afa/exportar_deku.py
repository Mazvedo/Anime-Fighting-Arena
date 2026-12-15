"""Export transparent PNGs from the actual game renderer."""
from pathlib import Path
import sys,pygame,sprites
from characters import load_character
from characters.deku import SLOTS,pose_at,is_giant_barrage,barrage_height
from renders.deku_new_fx import fighter_fx,projectile
from deku_evolution import fighter_frame
from types import SimpleNamespace as NS
from settings import GROUND_Y
from player import phase_u

def export(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 for form,label in enumerate(('Normal','Full_Cowl_100')):
  data=load_character('deku',form);rig=data.rig;cw=sprites.clip_canvas_width(rig);h=sprites.CH
  base=sprites.render_pose(rig,sprites.full(data.poses['idle'][0]),canvas=(cw,h),anchor=(cw//2,sprites.GY))
  pygame.image.save(base.subsurface(base.get_bounding_rect()),str(out/f'Deku_{label}.png'))
  # Every command: four frames from the real renderer, with separate effects drawn on the same canvas.
  slots=list(data.moves);cols=4;cellw=320;cellh=230;sheet=pygame.Surface((cols*cellw,len(slots)*cellh),pygame.SRCALPHA);notes=[]
  for i,slot in enumerate(slots):
   m=data.moves[slot];notes.append(f'{i+1:02d} {slot} — {m.name}')
   for j,t in enumerate((0,m.startup,m.startup+(m.projectile.lifetime//2 if m.projectile else m.active//2),min(m.total-1,m.startup+(m.projectile.lifetime-2 if m.projectile else m.active+max(1,m.recovery//2))))):
    f=NS(data=data,state='attack',move=m,move_f=t,facing=1,x=100,alt=barrage_height(m,t) if is_giant_barrage(m) else 0)
    frame=sprites.render_pose(rig,pose_at(slot,phase_u(m,t),m,form),canvas=(cw,h),anchor=(cw//2,sprites.GY))
    cell=pygame.Surface((cellw,360),pygame.SRCALPHA);cell.blit(frame,(100-cw//2,round(GROUND_Y-f.alt-sprites.GY)));fighter_fx(cell,f,0)
    if m.projectile and t>=m.projectile_frame:
     p=NS(data=m.projectile,x=100+m.projectile.spawn[0],y=GROUND_Y-m.projectile.spawn[1],age=max(0,t-m.projectile_frame),facing=1,owner=f);projectile(cell,p,0,0)
    sheet.blit(cell.subsurface((0,130,cellw,cellh)),(j*cellw,i*cellh))
  pygame.image.save(sheet,str(out/f'Deku_{label}_Spritesheet.png'));(out/f'Mapa_{label}.txt').write_text('\n'.join(notes),encoding='utf-8')
if __name__=='__main__':export(sys.argv[1] if len(sys.argv)>1 else 'Deku_PNGs')

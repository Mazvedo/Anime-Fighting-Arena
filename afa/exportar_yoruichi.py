from pathlib import Path
import pygame,sprites
from characters import load_character
from characters.yoruichi import PROJ,SHUNKO_GUARD
from renders.yoruichi_render import frame,effect,dash_frame,backdrop
from types import SimpleNamespace

def export(dest):
 dest=Path(dest);dest.mkdir(parents=True,exist_ok=True);c=load_character('yoruichi');cw=sprites.clip_canvas_width(c.rig);g=sprites.GY;H=sprites.CH
 for name,pose in [('Yoruichi_Sprite',c.poses['idle'][0]),('Yoruichi_Shunkou',SHUNKO_GUARD)]:
  im=sprites.render_pose(c.rig,sprites.full(pose),canvas=(cw,H),anchor=(cw//2,g));pygame.image.save(im.subsurface(im.get_bounding_rect()),str(dest/(name+'.png')))
 phases=(0,.12,.25,.38,.50,.65,.80,.95,1);times=(0,5,15,30,60,120,170,200)
 n=len(c.moves)*len(phases)+len(PROJ)*len(times)+16
 cols=12;cellw=400;cellh=264;rows=(n+cols-1)//cols;sheet=pygame.Surface((cols*cellw,rows*cellh),pygame.SRCALPHA);labels=[]
 def add(im,label):
  i=len(labels);sheet.blit(pygame.transform.scale(im,(cellw,cellh)),((i%cols)*cellw,(i//cols)*cellh));labels.append(label)
 for slot in c.moves:
  for u in phases:add(frame(c,slot,u),f'{slot} u={u}')
 for k,(gap,size,speed) in PROJ.items():
  for t in times:
   im=pygame.Surface((cw,H),pygame.SRCALPHA);effect(im,k,cw//2,g-60,*size,t);add(im,f'VFX {k} t={t}')
 for back in (False,True):
  for t in range(8):add(dash_frame(c,t*2,back),f'dash back={back} t={t*2}')
 pygame.image.save(sheet,str(dest/'Yoruichi_Spritesheet.png'));(dest/'Yoruichi_Spritesheet_Mapa.txt').write_text(f'{len(labels)} quadros; células {cellw}x{cellh}; {cols} colunas.\n'+'\n'.join(f'{i+1}: {n}' for i,n in enumerate(labels)),encoding='utf8')
 for slot in ('sp_ult','sk_ult','hv_ult'):
  m=c.moves[slot]
  for t in (0,m.startup//2,m.startup,m.total//2,m.total-1):
   surf=pygame.Surface((960,540));backdrop(surf,[SimpleNamespace(data=c,state='attack',move=m,move_f=t)],0)
 print(len(labels),'frames exported; 15 backdrop frames validated')
if __name__=='__main__':
 import sys
 export(sys.argv[1] if len(sys.argv)>1 else 'yoruichi_pngs')

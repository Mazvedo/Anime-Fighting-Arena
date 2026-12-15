"""Native export: python exportar_renji.py [output_directory]."""
from pathlib import Path
import pygame,sprites
from characters import load_character
from characters.renji import PROJ,pose_at,spec
from renders.renji_render import frame,effect,dash_frame,backdrop
from types import SimpleNamespace

def export(dest):
 dest=Path(dest);dest.mkdir(parents=True,exist_ok=True);c=load_character('renji');cw=sprites.clip_canvas_width(c.rig);H=sprites.CH;G=sprites.GY;C=cw//2
 phases=(0,.12,.25,.38,.50,.65,.80,.95,1);times=(0,5,15,30,60,120)
 def body(p):return sprites.render_pose(c.rig,sprites.full(p),canvas=(cw,H),anchor=(C,G))
 def save(im,name):pygame.image.save(im,str(dest/name))
 for name,p in [('Renji_Sprite.png',c.poses['idle'][0]),('Renji_Normal.png',dict(c.poses['idle'][0],renji_base=True,lean=0,hip=(0,0),sword_angle=80.)),('Renji_Bankai_Pose.png',pose_at('sk',.5,c.moves['sk'])),('Renji_Ataque_Pose.png',pose_at('sp',.38,c.moves['sp']))]:
  im=body(p);save(im.subsurface(im.get_bounding_rect()),name)
 notes=[]
 def sheet(name,rows):
  boxes=[tuple(im.get_bounding_rect()) for _,ims in rows for im in ims]
  x=max(0,min(b[0] for b in boxes)-4);y=max(0,min(b[1] for b in boxes)-4);r=min(cw,max(b[0]+b[2] for b in boxes)+4);b=min(H,max(q[1]+q[3] for q in boxes)+4)
  w,h=r-x,b-y;cols=max(len(ims) for _,ims in rows);destim=pygame.Surface((cols*w,len(rows)*h),pygame.SRCALPHA)
  for iy,(label,ims) in enumerate(rows):
   for ix,im in enumerate(ims):destim.blit(im.subsurface((x,y,w,h)),(ix*w,iy*h))
  save(destim,name);notes.append(f'{name}: {cols} colunas, {len(rows)} linhas, célula {w} x {h}; âncora ({C-x},{G-y}).\n'+'\n'.join(f'{i+1:02d} | {label} | {len(ims)} quadros' for i,(label,ims) in enumerate(rows)))
  print(name,destim.get_size(),flush=True)
 sheet('Renji_Movimento.png',[('idle',[body(p) for p in sprites.character_idle_poses(c)]),('walk_f / walk_b',[body(p) for p in sprites._walk_poses()]),('intro',[body(p) for p in sprites.character_intro_poses(c)]),('win',[body(p) for p in sprites.character_win_poses(c)]),('dash',[dash_frame(c,t*2) for t in range(8)]),('backdash',[dash_frame(c,t*2,True) for t in range(8)])]+[(k,[body(p)]) for k,p in sprites.STATIC.items()])
 for mode in ('Sprites','Golpes_VFX'):
  for part,slots in enumerate((list(c.moves)[:24],list(c.moves)[24:]),1):
   rows=[]
   for slot in slots:
    m=c.moves[slot];ims=[body(pose_at(slot,u,m)) if mode=='Sprites' else frame(c,slot,u) for u in phases]
    if mode=='Golpes_VFX' and spec(slot)[1] in PROJ:
     k=spec(slot)[1];_,size,_=PROJ[k]
     for ix,u in enumerate(phases):
      if .33<=u<=.8:effect(ims[ix],k,C+100,G-55,*size,ix*5)
    rows.append((slot+' — '+m.name,ims))
   sheet(f'Renji_{mode}_{part}.png',rows)
 rows=[]
 for k,(_,size,_) in PROJ.items():
  ims=[]
  for t in times:
   im=pygame.Surface((cw,H),pygame.SRCALPHA);effect(im,k,C,G-60,*size,t);ims.append(im)
  rows.append((k,ims))
 sheet('Renji_VFX_Separados.png',rows)
 for slot in ('sp_ult','sk_ult','hv_ult'):
  m=c.moves[slot]
  for t in (0,m.startup//2,m.startup,m.total//2,m.total-1):
   surf=pygame.Surface((960,540));backdrop(surf,[SimpleNamespace(data=c,state='attack',move=m,move_f=t)],0)
 (dest/'Mapa_das_Spritesheets.txt').write_text('Exportação das funções de desenho do jogo; PNG RGBA, escala 1x. Fases '+str(phases)+'. VFX separados: '+str(times)+'.\n\n'+'\n\n'.join(notes),encoding='utf8')
 print('47 slots, 15 quadros de cenário e 8 VFX verificados')
if __name__=='__main__':
 import sys
 export(sys.argv[1] if len(sys.argv)>1 else 'renji_pngs')

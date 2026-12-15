"""Export original game sprite frames as PNG, with transparent backgrounds."""
import sys
from pathlib import Path
import pygame, sprites
from characters import load_character
from characters.mayuri import spec, pose_at, TABLE
from renders.mayuri_render import effect

SKINS=[('Mayuri_Sprite.png','mayuri'),('Mayuri_Skin_Chapeu.png','mayuri_hat'),('Mayuri_Skin_Coifas.png','mayuri_horns'),('Mayuri_Skin_Capuz.png','mayuri_hood'),('Mayuri_Skin_Luminosa.png','mayuri_golden'),('Mayuri_Skin_Azul.png','mayuri_masked')]

def export(dest):
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    c=load_character('mayuri');cw=sprites.clip_canvas_width(c.rig);g=sprites.GY;h=sprites.CH
    def body(char,p):return sprites.render_pose(char.rig,sprites.full(p),canvas=(cw,h),anchor=(cw//2,g))
    def save(im,name):pygame.image.save(im,str(dest/name))
    for name,cid in SKINS:
        char=load_character(cid);im=body(char,char.poses['idle'][0]);save(im.subsurface(im.get_bounding_rect()),name)
    notes=[]
    def sheet(name,rows):
        boxes=[tuple(im.get_bounding_rect()) for label,ims in rows for im in ims];x=max(0,min(q[0] for q in boxes)-4);y=max(0,min(q[1] for q in boxes)-4);r=min(cw,max(q[0]+q[2] for q in boxes)+4);b=min(h,max(q[1]+q[3] for q in boxes)+4);ww,hh=r-x,b-y;cols=max(len(ims) for _,ims in rows);out=pygame.Surface((ww*cols,hh*len(rows)),pygame.SRCALPHA)
        for iy,(label,ims) in enumerate(rows):
            for ix,im in enumerate(ims):out.blit(im.subsurface((x,y,ww,hh)),(ix*ww,iy*hh))
        save(out,name);notes.append(f'{name}: {cols} colunas, célula {ww}x{hh}, âncora ({cw//2-x},{g-y})\n'+'\n'.join(f'{i+1:02} {label}' for i,(label,_) in enumerate(rows)))
    sheet('Mayuri_Movimento.png',[(k,[body(c,p) for p in sprites.character_idle_poses(c,8)]) for k in ('idle',)] + [('walk',[body(c,p) for p in sprites._walk_poses()]),('intro',[body(c,p) for p in sprites.character_intro_poses(c)]),('win',[body(c,p) for p in c.poses['win']])] + [(k,[body(c,p)]) for k,p in sprites.STATIC.items()])
    phases=(0,.12,.25,.38,.50,.65,.80,.95,1)
    slots=list(TABLE)
    for fx in (False,True):
        for i in range(2):
            rows=[]
            for slot in slots[i*22:(i+1)*22]:
                m=c.moves[slot];ims=[];_,k,n=spec(slot)
                for j,u in enumerate(phases):
                    im=body(c,pose_at(slot,u,m))
                    if fx and .25<=u<=.82 and k in ('poison','needle','field','serum','burst','goddess','lance'):
                        effect(im,k,cw//2+55,g-44,*(m.projectile.size if m.projectile else (110,80)),j*6)
                    ims.append(im)
                rows.append((slot+' — '+m.name,ims))
            sheet(f'Mayuri_{"Golpes_VFX" if fx else "Spritesheet"}_{i+1}.png',rows)
    (dest/'Mapa_das_Spritesheets.txt').write_text('\n\n'.join(notes),encoding='utf-8')
if __name__=='__main__':export(sys.argv[1] if len(sys.argv)>1 else 'mayuri_pngs')

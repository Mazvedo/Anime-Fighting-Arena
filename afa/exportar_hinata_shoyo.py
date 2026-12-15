"""Exports the game's real poses and projectile art, including the full Kageyama rig."""
import sys
from pathlib import Path
import pygame,sprites
from characters import load_character
from characters.hinata_shoyo import SLOTS,pose_at,spec
from renders.hinata_shoyo_sprite import draw_kageyama
from renders.hinata_shoyo_fx import effect

def export(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);d=load_character('hinata_shoyo')
    def render(p,scale=1):return sprites.render_pose(d.rig,sprites.full(p),scale=scale,canvas=(260,180),anchor=(110,140))
    def ally(mode,u,scale=1):
        s=pygame.Surface((round(160*scale),round(180*scale)),pygame.SRCALPHA);draw_kageyama(s,(75,140),scale,mode,u);return s
    def crop(s):return s.subsurface(s.get_bounding_rect())
    pygame.image.save(crop(render(d.poses['idle'][0])),str(out/'Hinata_Shoyo.png'))
    pygame.image.save(crop(ally('set',0)),str(out/'Kageyama.png'))
    preview=pygame.Surface((600,420),pygame.SRCALPHA);preview.blit(crop(render(d.poses['idle'][0],4)),(35,26));preview.blit(crop(ally('set',0,4)),(345,0));pygame.image.save(preview,str(out/'Previa.png'))
    cw,ch=260,160;notes=[]
    for part,slots in enumerate((SLOTS[:22],SLOTS[22:]),1):
        sheet=pygame.Surface((cw*6,ch*len(slots)),pygame.SRCALPHA)
        for i,slot in enumerate(slots):
            m=d.moves[slot];kind=spec(slot)[1]
            for j,u in enumerate((.0,.14,.26,.36,.55,.83)):
                im=render(pose_at(slot,u,m))
                if m.projectile and j in (3,4):effect(im,kind,150 if j==3 else 188,91,4 if j==3 else 12,1,m.projectile.lifetime,hit=j==4)
                sheet.blit(im.subsurface((0,0,cw,ch)),(j*cw,i*ch))
        name=f'Hinata_Spritesheet_VFX_{part}.png';pygame.image.save(sheet,str(out/name));notes.append(name+' — células 260 x 160, seis quadros por linha, âncora 110,140\n'+'\n'.join(f'{i+1}: {slot} — {d.moves[slot].name}' for i,slot in enumerate(slots)))
    sheet=pygame.Surface((160*8,160*4),pygame.SRCALPHA)
    for i,mode in enumerate(('set','block','rush','decoy')):
        for j in range(8):sheet.blit(ally(mode,j/7).subsurface((0,0,160,160)),(160*j,160*i))
    pygame.image.save(sheet,str(out/'Kageyama_Spritesheet.png'));(out/'Mapa.txt').write_text('\n\n'.join(notes)+'\nKageyama: 8 quadros por linha; levantamento, bloqueio, corrida, finta.',encoding='utf-8')
if __name__=='__main__':export(sys.argv[1] if len(sys.argv)>1 else 'Hinata_PNGs')

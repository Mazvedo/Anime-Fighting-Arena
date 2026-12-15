"""Non-graphic arcade energy effects and the in-game Kira counter."""
import math,pygame
from renders.sakura_render import line,poly,circle,ellipse
from renders.meliodas_render import arc,spark
from settings import GROUND_Y
from renders.kira_assists import draw as support_sprite

def effect(s,k,x,y,w,h,t,d=1,light=False):
 if light:
  from renders.light_fx import effect as kira_effect
  return kira_effect(s,k,x,y,w,h,t,d)
 from renders.ban_fx import effect as ban_effect
 return ban_effect(s,k,x,y,w,h,t,d)

def projectile(s,p,cam,t):
 if not p.data.name.startswith('banlight:'):return False
 _,cid,k,_=p.data.name.split(':',3);effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,cid=='light_yagami');return True
def fighter_fx(s,f,cam):
 x=f.x-cam;y=GROUND_Y-f.alt;remaining=getattr(f,'kira_ticks',0)
 if remaining>0 and f.health>0:
  import ui
  xx=max(22,min(s.get_width()-22,round(x)));yy=max(95,round(y-f.data.stand_h-24));layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
  pygame.draw.circle(layer,(40,10,28,220),(xx,yy),15);pygame.draw.circle(layer,(255,70,99),(xx,yy),15,2);s.blit(layer,(0,0));ui.text(s,str((remaining+59)//60),(xx,yy-10),20,(255,230,238),align='center');ui.text(s,'KIRA',(xx,yy-26),12,(255,110,138),align='center')
 if f.data.id not in ('ban','light_yagami') or f.state!='attack' or not f.move:return
 m=f.move;t=f.move_f
 if f.data.id=='light_yagami' and m.projectile and 'ult' in m.slot and t<m.startup:
  # Cinematic border during preparation, without obscuring the fighters.
  a=round(90*max(0,min(1,t/8,(m.startup-t)/8)));layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);w,h=s.get_size()
  for i in range(5):pygame.draw.rect(layer,(154,24,46,max(0,a-i*14)),(i*3,i*3,w-i*6,h-i*6),3)
  s.blit(layer,(0,0))
 if not m.startup<=t<m.startup+m.active:return
 if not m.projectile:
  if f.data.id=='light_yagami':
   from characters.ban_light import spec
   from renders.light_fx import effect as light_effect
   k=spec(f.data.id,m.slot)[0];light_effect(s,k,x+f.facing*35,y-46,72,52,t-m.startup,f.facing)
  else:
   from characters.ban_rework import spec
   k=spec(m.slot)[0];effect(s,k,x+f.facing*35,y-46,100 if k in ('finale','airrush','whirl','sunburst') else 78,80 if k in ('rise','airrush','finale') else 56,t-m.startup,f.facing,False)

"""Solar VFX in the live game and sprite exports."""
import math,pygame
from renders.sakura_render import line,poly,circle,ellipse
from renders.meliodas_render import arc,spark
from settings import GROUND_Y
GOLD=(255,188,47);ORANGE=(247,105,19);RED=(202,48,21);WHITE=(255,250,209)
def flame(s,x,y,w,h,t):
 for j in range(9):
  xx=x+(j-4)*w/10;hh=h*(.45+.5*abs(math.sin(t*.15+j*2.1)));sw=math.sin(t*.12+j)*w*.065
  poly(s,RED,[(xx-w*.09,y),(xx-w*.08,y-hh*.38),(xx+sw,y-hh),(xx+w*.08,y-hh*.4),(xx+w*.09,y)])
  poly(s,ORANGE,[(xx-w*.055,y),(xx-w*.045,y-hh*.35),(xx+sw*.7,y-hh*.8),(xx+w*.05,y-hh*.28),(xx+w*.055,y)])
  poly(s,GOLD,[(xx-w*.025,y),(xx+sw*.4,y-hh*.55),(xx+w*.035,y)])
  circle(s,GOLD,xx+sw,y-hh-5-(j*13+t*2)%19,1+j%2)
def sun(s,x,y,r,t):
 r=max(2,r);circle(s,RED,x,y,r*1.1);circle(s,ORANGE,x,y,r);circle(s,GOLD,x,y,r*.83);circle(s,(255,222,101),x,y,r*.55);circle(s,WHITE,x,y,r*.26)
 for i in range(22):
  a=i*2.399+t*.06;rr=r*(.34+(i%6)*.1);xx=x+math.cos(a)*rr;yy=y+math.sin(a)*rr;arc(s,xx,yy,r*.13,r*.13,a,a+3,ORANGE,2)
 for j in range(3):arc(s,x,y,r*(1.04+j*.08),r*(.95+j*.1),t*.1+j,t*.1+j+4,GOLD,2)
 spark(s,x,y,r*1.2,t,GOLD,18)
def effect(s,k,x,y,w,h,t,d=1):
 f=max(.12,min(1,(t+2)/10));r=max(3,min(w,h)*.44*f)
 if k in ('sun','solar'):sun(s,x,y,r,t)
 elif k=='ray':
  for hh,c in ((h*.46,RED),(h*.35,ORANGE),(h*.24,GOLD),(h*.11,WHITE)):
   poly(s,c,[(x-d*w*.49,y-hh),(x+d*w*.42,y-hh*.8),(x+d*w*.5,y),(x+d*w*.42,y+hh*.8),(x-d*w*.49,y+hh)])
  sun(s,x-d*w*.36,y,h*.38,t)
 elif k in ('inferno','ground','flare'):
  flame(s,x,y+h*.38,w*f,h*.95*f,t)
  for j in range(3):ellipse(s,GOLD,x,y+h*.38,w*(.25+j*.09)*f,5+j*3,2)
  if k=='ground':
   for j in range(7):
    xx=x+(j-3)*w*.11;hh=8+((j*17+t*3)%40)*f;poly(s,(104,75,53),[(xx-9,y+h*.38),(xx-6,y+h*.38-hh*.6),(xx+2,y+h*.38-hh),(xx+9,y+h*.38)])
  spark(s,x,y,r,t,GOLD,24)
 elif k=='meteor':
  flame(s,x,y+h*.4,w,h*.46,t)
  for j in range(6):
   xx=x+(j-2.5)*w*.14;yy=y-h*.48+((t*8+j*43)%max(1,int(h*.9)));line(s,ORANGE,(xx-7,yy-43),(xx,yy),8);sun(s,xx,yy,10+j%3,t+j)
 else:
  for j in range(3):arc(s,x,y,w*.44*f-j*4,h*.44*f-j*4,-1.4 if d>0 else 1.7,1.4 if d>0 else 4.6,(ORANGE,GOLD,WHITE)[j],9-j*3)
  spark(s,x,y,r,t,GOLD,16)
def projectile(s,p,cam,t):
 if not p.data.name.startswith('escanor_video:'):return False
 effect(s,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);return True
def transform_fx(s,x,y,u):
 power=max(0,math.sin(math.pi*max(0,min(1,u))));layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 flame(layer,x,y,130*power+10,145*power+10,u*120);spark(layer,x,y-60,70*power,u*90,GOLD,26)
 if abs(u-.49)<.10:
  a=round(220*max(0,1-abs(u-.49)/.10));veil=pygame.Surface(s.get_size(),pygame.SRCALPHA);veil.fill((255,244,183,a));layer.blit(veil,(0,0))
 s.blit(layer,(0,0))
def fighter_fx(s,f,cam):
 if f.data.id!='escanor':return
 from characters.escanor import spec
 x=f.x-cam;y=GROUND_Y-f.alt;form=f.data.rig['escanor_form'];t=f.t
 if f.state=='escanor_transform':transform_fx(s,x,y,f.escanor_transform_t/144);return
 if form:
  layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);flame(layer,x,y,70,28,t);layer.set_alpha(155);s.blit(layer,(0,0))
 if f.state=='attack' and f.move:
  k,_,n=spec(f.move.slot,form);t=f.move_f
  if f.move.projectile and 3<t<f.move.startup:sun(s,x+f.facing*22,y-78,5+12*t/max(1,f.move.startup),t)
  elif not f.move.projectile and f.move.startup<=t<f.move.startup+f.move.active:
   if k in ('finger','divine'):effect(s,'ray',x+f.facing*44,y-66,85,24,t,f.facing)
   else:effect(s,'wave',x+f.facing*25,y-57,85,90,t,f.facing)
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='escanor':continue
  if f.state=='escanor_transform':a=round(125*max(0,math.sin(math.pi*f.escanor_transform_t/144)))
  elif f.state=='attack' and f.move and 'ult' in f.move.slot:a=round(95*max(0,min(1,f.move_f/12,(f.move.total-f.move_f)/15)))
  else:continue
  layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);layer.fill((185,68,9,a));s.blit(layer,(0,0))

import pygame,math
from settings import GROUND_Y
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);gold=k in ('finale','divine','storm');c=(255,205,65) if gold else (100,195,255);white=(255,250,220) if gold else (225,250,255)
 if gold:
  for i in range(5):
   hh=h*(.8-i*.13);pygame.draw.polygon(l,(*c,80+i*30),[(int(x-d*w/2),int(y-hh*.25)),(int(x+d*w/2),int(y-hh/2)),(int(x+d*w/2),int(y+hh/2)),(int(x-d*w/2),int(y+hh*.25))]);c=tuple(min(255,v+12) for v in c)
  pygame.draw.line(l,white,(int(x-d*w/2),int(y)),(int(x+d*w/2),int(y)),max(3,int(h*.12)))
 else:
  for i in range(6):
   pts=[(int(x+d*w*(j/24-.5)),int(y+math.sin(j*.18+t*.25+i)*h*.35)) for j in range(25)];pygame.draw.lines(l,(*c,100+i*22),False,pts,2+i%3)
 for i in range(24):
  q=((t*3+i*17)%100)/100;xx=x+d*w*(q-.5);yy=y+math.sin(i*9+t*.12)*h*.48;pygame.draw.circle(l,white,(int(xx),int(yy)),1+i%3)
 l.set_alpha(int(255*max(0,min(1,(t+1)/3,(life-t+1)/5))));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 _,k,_=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime)
def fighter_fx(s,f,cam):
 if f.data.id!='saber' or f.state!='attack' or not f.move:return
 from characters.saber import spec
 _,k,_=spec(f.move.slot);t=f.move_f
 if t<f.move.startup or not f.move.projectile and t<f.move.startup+f.move.active:effect(s,k,f.x-cam+f.facing*35,GROUND_Y-f.alt-65,85,65,t,f.facing,f.move.startup+f.move.active)

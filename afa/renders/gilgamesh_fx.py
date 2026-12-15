import pygame, math
from settings import GROUND_Y
G=(255,193,40); W=(255,248,190)
def portal(s,x,y,r,t):
 for i in range(4):
  a=max(2,int(r-i*3));pygame.draw.ellipse(s, (255,170+i*20,35+i*35), (int(x-a*.45),int(y-a),max(2,int(a*.9)),2*a),1+i%2)
 for i in range(8):
  q=i*math.tau/8+t*.08;pygame.draw.circle(s,W,(int(x+math.cos(q)*r*.45),int(y+math.sin(q)*r)),2)
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if k in ('finale','divine'):
  for i in range(8):
   a=t*.24+i*.8;pts=[(int(x+d*w*(j/24-.5)),int(y+math.sin(a+j*.4)*h*.42*(1-j/30))) for j in range(25)];pygame.draw.lines(l,(255,40+i*18,55,180),False,pts,4)
  pygame.draw.line(l,W,(int(x-d*w*.48),int(y)),(int(x+d*w*.48),int(y)),8)
 elif k=='vortex':
  for j in range(4):
   for i in range(13):
    xx=x+d*(i/12-.5)*w;yy=y+(j-1.5)*h*.22+math.sin(i*.7+t*.13+j)*12;pygame.draw.ellipse(l,G,(int(xx)-6,int(yy)-3,12,6),2)
 else:
  n=9 if k in ('storm','cyclone') else 4 if k!='wave' else 1
  for i in range(n):
   yy=y+(i-(n-1)/2)*h/max(1,n);xx=x-d*w*.4+math.sin(i*3)*w*.12;portal(l,xx,yy,18+i%3*4,t);q=((t+i*7)%20)/20;xx+=d*q*w*.85;pygame.draw.polygon(l,W,[(int(xx+d*25),int(yy)),(int(xx-d*12),int(yy-3)),(int(xx-d*12),int(yy+3))]);pygame.draw.line(l,G,(int(xx-d*35),int(yy)),(int(xx),int(yy)),2)
 l.set_alpha(int(255*max(0,min(1,(t+1)/3,(life-t+1)/5))));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 _,k,_=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime)
def fighter_fx(s,f,cam):
 if f.data.id not in ('gilgamesh','gilgamesh_casual'):return
 if f.state=='attack' and f.move:
  from characters.gilgamesh import spec
  _,k,_=spec(f.move.slot);t=f.move_f;x=f.x-cam;y=GROUND_Y-f.alt-75
  if t<f.move.startup or not f.move.projectile and t<f.move.startup+f.move.active:
   for i in range(3 if f.move.projectile else 1):portal(s,x-f.facing*(25+i*13),y-i*19,15+i*3,t)

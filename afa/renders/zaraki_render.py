"""Golden reiatsu, curved slash ribbons and Yachiru's intro cameo."""
import pygame,math
from characters.zaraki import spec,pose_at
from renders.sakura_render import line,poly,circle,ellipse
from settings import GROUND_Y
G=(255,196,39);O=(216,103,10);W=(255,249,193)
def ribbon(s,x,y,rx,ry,t,d=1):
 a=-2.6+(t%12)*.07; span=2.8
 for color,width in ((O,15),(G,11),(W,5)):
  pts=[(x+d*rx*math.cos(a+span*i/35),y+ry*math.sin(a+span*i/35)) for i in range(36)]
  for i,(p,q) in enumerate(zip(pts,pts[1:])):line(s,color,p,q,max(1,width*math.sin(math.pi*(i+.5)/36)**.65))
def sparks(s,x,y,t,r=50):
 for i in range(26):
  a=i*2.399;f=((i*41+t*4)%100)/100;px=x+math.cos(a)*r*f;py=y+math.sin(a)*r*f
  line(s,W if i%4==0 else G,(px,py),(px+math.cos(a)*(4+f*12),py+math.sin(a)*(4+f*12)),1+i%2)
def aura(s,x,y,t,r=40,h=110,alpha=190):
 alpha=max(0,min(255,int(alpha)))
 for j,(c,f) in enumerate(((O,1),(G,.78),(W,.48))):
  pts=[(x-r*f,y)]
  for i in range(17):
   xx=(i/16*2-1)*r*f;v=(.25+.75*abs(math.sin(i*2.7+t*.13+j)))*(1-.6*abs(xx)/(r*f));pts.append((x+xx,y-h*f*v))
  pts.append((x+r*f,y));poly(s,(*c,alpha),pts)
 ellipse(s,(*G,alpha),x,y,r*1.3,5,2)
 sparks(s,x,y-h*.35,t,r)
def effect(s,k,x,y,w,h,t,d=1):
 if k in ('wave','charge'):
  # tapered, white-hot pressure wave with orange streaks
  for j,(c,f) in enumerate(((O,1),(G,.76),(W,.42))):
   poly(s,c,[(x-d*w*.55*f,y-h*.22*f),(x+d*w*.12*f,y-h*.40*f),(x+d*w*.55*f,y),(x+d*w*.12*f,y+h*.4*f),(x-d*w*.55*f,y+h*.18*f),(x-d*w*.28*f,y)])
  for j in range(8):
   yy=y+(j-3.5)*h*.09;line(s,G,(x-d*w*.6,yy),(x-d*w*(.8+(j+t)%4*.08),yy),2)
 elif k in ('spin','rush','slash','reverse','rise','drop','low','dash'):
  ribbon(s,x,y,w*.45,h*.46,t,d)
  if k=='spin':ribbon(s,x,y,w*.38,h*.38,t+7,-d)
 elif k in ('slam','burst','cinema'):
  aura(s,x,y+h*.35,t,w*.42,h*.95,230)
  if k=='slam':
   for i in range(8):
    q=x+(i-3.5)*w*.11;poly(s,(95,71,46),[(q,y+h*.35),(q-6,y+h*.2-(t+i*3)%22),(q+8,y+h*.23),(q+13,y+h*.35)])
  if k=='cinema':ribbon(s,x,y,w*.48,h*.45,t,d)
 sparks(s,x,y,t,min(w,h)*.4)
def projectile(s,p,cam,t):
 if not p.data.name.startswith('zaraki_video:'):return False
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(l,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(l,(0,0));return True
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='zaraki' or f.state!='attack' or not f.move or spec(f.move.slot)[1] not in ('cinema','spin','burst'):continue
  if 'ult' not in f.move.slot:continue
  w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA);l.fill((15,9,3,120));t=f.move_f
  for i in range(12):
   yy=(i*31+t*7)%h;line(l,(255,174,26,90),(0,yy),(w,yy-10),1+i%3)
  s.blit(l,(0,0))
def fighter_fx(s,f,cam):
 if f.data.id!='zaraki' or f.state!='attack' or not f.move or f.move.projectile:return
 k=spec(f.move.slot)[1];t=f.move_f
 if k in ('kick','punch'):return
 if f.move.startup<=t<f.move.startup+f.move.active+4:
  l=pygame.Surface(s.get_size(),pygame.SRCALPHA);x=f.x-cam+f.facing*38;y=GROUND_Y-f.alt-(25 if k=='low' else 52);effect(l,k,x,y,100,85,t,f.facing);s.blit(l,(0,0))
def yachiru(u=0):
 s=pygame.Surface((48,66),pygame.SRCALPHA);ink=(24,20,31);pink=(225,122,178);light=(255,180,213);skin=(250,207,178)
 def p(c,pts):poly(s,c,pts);pygame.draw.lines(s,ink,True,pts,1)
 bob=round(2*math.sin(u*math.tau*2));y=32+bob
 p((25,25,35),[(16,y),(32,y),(38,57),(29,60),(24,55),(19,61),(10,57)])
 for x in (18,28):p((231,230,217),[(x-4,59),(x+3,59),(x+4,63),(x-4,63)])
 p((43,42,54),[(16,y),(10,y+3),(6,y+16),(14,y+19),(21,y+6)]);p((43,42,54),[(31,y),(37,y+3),(41,y+15),(34,y+18),(29,y+6)])
 p((238,235,221),[(15,y+15),(33,y+15),(33,y+18),(15,y+19)])
 p(pink,[(9,y-4),(7,y-18),(12,y-26),(24,y-29),(35,y-24),(39,y-14),(37,y-7),(44,y-4),(32,y+1),(12,y+2),(4,y-3)])
 p(skin,[(14,y-16),(21,y-21),(32,y-17),(35,y-9),(30,y-3),(23,y),(15,y-5)])
 p(light,[(10,y-14),(12,y-23),(24,y-27),(34,y-22),(35,y-13),(27,y-18),(23,y-22),(19,y-13),(15,y-5),(11,y-5)])
 for x in (22,31):circle(s,ink,x,y-11,2);circle(s,(255,255,255),x,y-12,1)
 line(s,(177,89,98),(25,y-5),(29,y-5),1);return s
def intro_guest(s,x,y,u,face):
 # Yachiru hops down, stands beside him, then leaves the shot.
 from cinematic_intros import ease
 im=yachiru(u);im=pygame.transform.scale(im,(72,99));im=pygame.transform.flip(im,face<0,False)
 exit=ease((u-.73)/.27);im.set_alpha(round(255*(1-exit)));hop=22*abs(math.sin(math.pi*min(1,u/.30)))
 s.blit(im,(round(x-face*(70+130*exit)-36),round(y-99-hop)))

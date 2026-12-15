"""Stylized non-graphic arcade Smash, Air Force, lightning and cinematic effects."""
import math,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _line,_poly,_ring,_pt
WHITE=(240,255,255)
def lightning(s,x,y,t,col,reach=38,n=5):
 for j in range(n):
  a=j*math.tau/n+t*.13;pts=[(x+math.cos(a)*reach*.18,y+math.sin(a)*reach*.18)]
  for i in range(1,6):
   r=reach*(.18+i*.18);z=a+math.sin(i*3.1+j*5+t*.21)*.25;pts.append((x+math.cos(z)*r,y+math.sin(z)*r))
  for a,b in zip(pts,pts[1:]):_line(s,(*col,170),a,b,4);_line(s,WHITE,a,b,1)
def star(s,x,y,r,t,col):
 pts=[]
 for i in range(24):
  a=i*math.tau/24+t*.06;rr=r*(.19 if i%2 else .7+.3*math.sin(i*2.2+t*.29)**2);pts.append((x+rr*math.cos(a),y+rr*math.sin(a)))
 _poly(s,(*col,190),pts);_poly(s,WHITE,[(x+(a-x)*.55,y+(b-y)*.55) for a,b in pts])
def effect(s,k,x,y,w,h,t,d,form,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);col=(80,236,173) if not form else (64,214,255);q=max(0,min(1,t/max(1,life)));r=min(w,h)*.48;fade=max(0,min(1,(t+1)/3,(life-t+1)/5))
 if k=='airforce':
  for j in range(5):
   xx=x-d*j*10;rr=12+j*6;_ring(l,(*WHITE,210-j*25),xx,y,rr*.48,rr,t*.05+j,2);_ring(l,(*col,145),xx,y,rr*.65,rr*1.1,t*.04+j,3)
  for j in range(8):_line(l,(*WHITE,160),(x-d*(35+j*7),y+(j-3.5)*6),(x+d*25,y+(j-3.5)*3),1+j%2)
 elif k=='whip':
  for j in range(4):
   pts=[(x+d*(i/24-.55)*w,y+math.sin(i/24*math.tau*1.3+t*.17+j)*h*.28) for i in range(25)]
   pygame.draw.lines(l,(11,28,38),False,[_pt(p) for p in pts],7);pygame.draw.lines(l,(*col,220),False,[_pt(p) for p in pts],2)
 elif k in ('quake','manchester'):
  g=GROUND_Y;grow=min(1,(t+1)/6)
  for j in range(9):
   xx=x+(j-4)*w*.1;hh=(12+((j*17)%43))*grow;ww=9+j%3*3;_poly(l,(52,53,57),[(xx-ww,g),(xx-ww*.4,g-hh*.75),(xx+3,g-hh),(xx+ww,g)]);_poly(l,(143,137,126),[(xx-ww,g),(xx+3,g-hh),(xx+ww*.3,g)]);_line(l,(216,212,197),(xx-ww*.4,g-hh*.75),(xx+3,g-hh),1)
  for j in range(4):_ring(l,(*WHITE,200),x,g-3,w*(.2+j*.14)*grow,5+j*3,t*.1,2)
  star(l,x,y,r*.7,t,(255,186,76) if not form else col)
 elif k in ('cinematic','finale','barrage'):
  # Large stylized impact streaks, alternating warm and cool accents like the video.
  for j in range(11):
   xx=x+math.sin(t*.33+j*2.3)*w*.42;yy=y+math.cos(t*.23+j*1.8)*h*.35;cc=(255,162,65) if j%4==0 and k=='finale' else col;_poly(l,(*cc,140),[(xx-d*70,yy+6),(xx,yy-9),(xx+d*55,yy),(xx,yy+8)]);_line(l,WHITE,(xx-d*35,yy),(xx+d*45,yy),1)
  star(l,x+math.sin(t*.42)*w*.27,y+math.cos(t*.33)*h*.2,r*(.6+.28*math.sin(t*.27)**2),t,col);lightning(l,x,y,t,col,r*1.15,4)
  if q>.88:star(l,x,y,r*1.9,t,col)
 else:
  star(l,x,y,r*.8,t,col);lightning(l,x,y,t,col,r,5)
  for j in range(3):_ring(l,(*col,160),x,y,r*(.7+j*.27),r*(.4+j*.17),t*.12+j,2)
 for j in range(12):
  a=j*2.399+t*.07;rr=r*(.4+((j*17+t*3)%50)/50);xx=x+math.cos(a)*rr;yy=y+math.sin(a)*rr;_line(l,(*WHITE,190),(xx,yy),(xx-d*(3+j%7),yy+2),1)
 l.set_alpha(round(fade*255));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('deku_new:'):return False
 if p.data.name.startswith('deku_new:finale:1:') and hasattr(p,'owner'):
  from renders.deku_giant_fists import barrage
  barrage(s,p,cam);return True
 _,k,form,slot=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,int(form),p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='deku':return
 x=f.x-cam;y=GROUND_Y-f.alt;form=f.data.rig['deku_form'];t=getattr(f,'t',0);col=(65,242,155) if not form else (74,218,255)
 if f.state=='deku_transform':
  t=f.deku_transform_t;u=t/90;l=pygame.Surface(s.get_size(),pygame.SRCALPHA);q=math.sin(math.pi*min(1,u));lightning(l,x,y-42,t,(70,225,255),30+q*55,7)
  for i in range(5):_ring(l,(170,246,255,190),x,y-3,18+i*11+q*25,4+i*3,t*.1,2)
  for i in range(9):
   xx=x+(i-4)*11;_poly(l,(80,214,255,155),[(xx-7,y),(xx+math.sin(i+t*.1)*12,y-40-q*60),(xx+6,y)])
  s.blit(l,(0,0));return
 if form or getattr(f,'ki_charging',False) or (f.state=='attack' and f.move):
  l=pygame.Surface(s.get_size(),pygame.SRCALPHA);active=bool(form or getattr(f,'ki_charging',False));k=''
  if f.state=='attack' and f.move:
   from characters.deku import spec
   _,k,_=spec(f.move.slot,form);tt=f.move_f
   if k=='finale' and form:
    end=f.move.projectile_frame+f.move.projectile.lifetime
    if tt>=end:
     from renders.deku_giant_fists import dust
     dust(l,x+f.facing*75,tt-end)
    else:
     lightning(l,x,y-45,tt,(65,222,255),62,7)
     if tt<f.move.startup:
      for j in range(5):_ring(l,(160,247,255,190),x,y-40,24+j*9,10+j*8,tt*.12,2)
   if k=='fajin':col=(255,65,92)
   if not f.move.projectile and f.move.startup<=tt<f.move.startup+f.move.active:effect(s,k,x+f.facing*35,y-43,98,75,tt-f.move.startup,f.facing,form,f.move.active)
   active=active or k in ('rush','blitz','fajin','gearshift','cinematic','finale')
  if active:lightning(l,x,y-45,t,col,37 if form else 30,4)
  if abs(getattr(f,'vx',0))>300:
   d=1 if f.vx>0 else -1
   for i in range(5):_line(l,(*col,170-i*24),(x-d*(18+i*13),y-18-i*11),(x+d*12,y-20-i*11),3)
  s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='deku':continue
  a=0
  if f.state=='deku_transform':a=round(200*math.sin(math.pi*min(1,f.deku_transform_t/90)))
  elif f.state=='attack' and f.move and 'ult' in f.move.slot:a=round(175*max(0,min(1,f.move_f/12,(f.move.total-f.move_f)/16)))
  if a>0:
   l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((4,12,24,a));s.blit(l,(0,0));break

"""Almighty VFX: original real-time shapes, layered blue light and living shadows."""
import math,pygame
from characters.yhwach import spec,pose_at,PROJ
from renders.sakura_render import line,poly,circle,ellipse
DARK=(9,10,22);NAVY=(15,34,95);BLUE=(25,91,235);AZURE=(51,169,255);CYAN=(116,232,255);WHITE=(231,252,255);GOLD=(252,238,142)
def arc(s,x,y,rx,ry,a,b,col,w=2):
 pts=[(x+rx*math.cos(a+(b-a)*i/36),y+ry*math.sin(a+(b-a)*i/36)) for i in range(37)]
 for p,q in zip(pts,pts[1:]):line(s,col,p,q,w)
def sparks(s,x,y,r,t,n=28):
 for j in range(n):
  a=j*2.399+t*.025;f=((j*37+t*3)%100)/100;px=x+math.cos(a)*r*f;py=y+math.sin(a)*r*f
  line(s,AZURE if j%2 else CYAN,(px,py),(px+math.cos(a)*(3+f*12),py+math.sin(a)*(3+f*12)),1+j%2)
  if j%3==0:circle(s,WHITE,px,py,1)
def eye(s,x,y,r,rot=0):
 def p(a,b):return x+a*math.cos(rot)-b*math.sin(rot),y+a*math.sin(rot)+b*math.cos(rot)
 poly(s,DARK,[p(-r*1.2,0),p(-r*.55,-r*.85),p(0,-r),p(r*.65,-r*.7),p(r*1.2,0),p(r*.6,r*.8),p(0,r),p(-r*.65,r*.7)])
 poly(s,GOLD,[p(-r,0),p(-r*.5,-r*.68),p(0,-r*.8),p(r*.5,-r*.65),p(r,0),p(r*.5,r*.65),p(0,r*.8),p(-r*.5,r*.65)])
 poly(s,DARK,[p(0,-r*.67),p(r*.20,-r*.25),p(r*.16,r*.40),p(0,r*.65),p(-r*.18,r*.15),p(-r*.17,-r*.3)])
def slash(s,x,y,rx,ry,a,d=1):
 for j,col in enumerate((NAVY,BLUE,AZURE,CYAN,WHITE)):
  arc(s,x,y,rx-j*1.6,ry-j*.9,a,a+2.0,col,max(1,12-j*2.3))
 sparks(s,x+math.cos(a+1)*rx,y+math.sin(a+1)*ry,ry*.7,rx,12)
def star(s,x,y,r,t):
 for j,col in enumerate((NAVY,BLUE,AZURE,CYAN)):
  rr=r*(1-j*.19);pts=[]
  for i in range(32):
   a=i*math.tau/32+t*.015;v=rr*(1 if i%2==0 else .32+.10*math.sin(i+t*.1));pts.append((x+math.cos(a)*v,y+math.sin(a)*v))
  poly(s,col,pts)
 circle(s,WHITE,x,y,r*.12);sparks(s,x,y,r,t,34)
def shadow(s,x,y,w,h,t,eyes=True):
 for j in range(3):ellipse(s,(8+j*6,11+j*8,27+j*18),x,y+h*.38,w*(.50-j*.07),h*(.12-j*.025))
 for j in range(9):
  xx=x+(j-4)*w*.105;top=y+h*.35-h*(.38+.32*abs(math.sin(t*.13+j*1.7)));q=math.sin(t*.11+j)*12
  poly(s,DARK,[(xx-13,y+h*.4),(xx-8,top+18),(xx+q,top),(xx+8,top+23),(xx+14,y+h*.4)])
  if eyes and j%2==0:eye(s,xx+q*.3,top+25,5+j%3,.35*math.sin(j))
 arc(s,x,y+h*.36,w*.43,h*.12,0,math.tau,BLUE,2)
 sparks(s,x,y+h*.35,w*.43,t,16)
def sword(s,x,y,h,t,tilt=0):
 a=(x+h*.23*math.sin(tilt),y-h*.48);b=(x,y+h*.48);dx=b[0]-a[0];dy=b[1]-a[1];L=max(1,math.hypot(dx,dy));nx=-dy/L;ny=dx/L
 for col,ww in ((NAVY,18),(BLUE,12),(CYAN,6),(WHITE,3)):line(s,col,a,b,ww)
 line(s,CYAN,(a[0]-nx*13,a[1]-ny*13),(a[0]+nx*13,a[1]+ny*13),4)
 sparks(s,x,y,h*.28,t,10)
def effect(s,k,x,y,w,h,t,d=1):
 f=max(.16,min(1,(t+3)/11));r=min(w,h)*.48*f
 if k=='wave':
  slash(s,x-d*w*.16,y,w*.52*f,h*.45*f,-1.12 if d>0 else 1.9,d)
  slash(s,x-d*w*.23,y,w*.32*f,h*.27*f,-1.12 if d>0 else 1.9,d)
 elif k=='arrow':
  a=(x-d*w*.48,y);b=(x+d*w*.45,y)
  for col,ww in ((NAVY,18),(BLUE,10),(CYAN,5),(WHITE,2)):line(s,col,a,b,ww)
  poly(s,CYAN,[(b[0]+d*12,y),(b[0]-d*12,y-9),(b[0]-d*5,y),(b[0]-d*12,y+9)])
  sparks(s,x,y,h*.6,t,12)
 elif k=='shadow':shadow(s,x,y,w*f,h*f,t)
 elif k=='eyes':
  shadow(s,x,y,w*f,h*f,t,False)
  for j in range(10):
   a=j*2.399+t*.025;rr=(.28+.09*(j%5))*r;eye(s,x+math.cos(a)*rr*2,y+math.sin(a)*rr*1.6,5+j%4,math.sin(a)*.7)
  if t>12:star(s,x,y,r*.56,t)
 elif k=='pillar':
  for j in range(3):
   xx=x+(j-1)*w*.19;hh=h*f*(.8+.2*math.sin(j+t*.13));yy=y+h*.36
   for col,ww in ((NAVY,22),(BLUE,14),(AZURE,8),(WHITE,3)):line(s,col,(xx,yy),(xx+math.sin(j+t*.12)*12,yy-hh),ww)
   star(s,xx,yy,18*f,t+j)
  ellipse(s,BLUE,x,y+h*.36,w*.43,10,2);sparks(s,x,y,h*.45,t,40)
 elif k=='swords':
  for j in range(5):
   xx=x+(j-2)*w*.18;yy=y-h*.35+((t*6+j*31)%int(max(h*.70,1)));sword(s,xx,yy,h*.58*f,t+j,math.sin(j)*.6)
  sparks(s,x,y,w*.48,t,32)
 elif k=='void':
  if t<40:
   rr=r*(.78+.22*math.sin(t*.065));circle(s,NAVY,x,y,rr+5);circle(s,DARK,x,y,rr);circle(s,(3,3,9),x-rr*.14,y-rr*.12,rr*.85)
   for j in range(3):arc(s,x,y,rr+3+j*6,rr*.68+j*4,t*.05+j*2,t*.05+j*2+1.8,BLUE,2)
   for j in range(7):
    a=j*math.tau/7+t*.04;eye(s,x+math.cos(a)*rr*.77,y+math.sin(a)*rr*.77,4+j%3,a)
  else:star(s,x,y,r*(.8+.2*math.sin(t*.18)),t);arc(s,x,y,r,r*.66,t*.1,t*.1+5,CYAN,3)
 elif k=='burst':
  star(s,x,y,r*(.76+.24*abs(math.sin(t*.15))),t);ellipse(s,BLUE,x,y,r*1.1,r*.65,3);arc(s,x,y,r*1.15,r*1.1,t*.06,t*.06+3.7,CYAN,2)
 else:star(s,x,y,r,t)
def frame(data,slot,u):
 import sprites
 m=data.moves[slot];k=spec(slot)[1];p=pose_at(slot,u,m);cw=sprites.clip_canvas_width(data.rig);g=sprites.GY;c=cw//2;t=u*m.total
 body=sprites.render_pose(data.rig,p,canvas=(cw,sprites.CH),anchor=(c,g));out=pygame.Surface(body.get_size(),pygame.SRCALPHA)
 if k in ('dash','rush') and .12<u<.84:
  for j in range(3,0,-1):ghost=body.copy();ghost.set_alpha(22+(3-j)*27);out.blit(ghost,(-j*17,0))
 if k in PROJ and .1<u<.88:
  ellipse(out,NAVY,c,g-5,33,8);arc(out,c,g-5,33,8,0,math.tau,AZURE,2);sparks(out,c,g-28,35,t,15)
  if k in ('void','shadow','eyes'):shadow(out,c,g-45,90,100,t,k!='void')
 out.blit(body,(0,0))
 if .25<u<.81:
  if k not in PROJ:
   a=(-1.9 if k=='rise' else -.3 if k=='drop' else -1.2)+math.sin(t*.3)*.6;slash(out,c+20,g-45,44,47,a)
  elif k in ('wave','arrow'):effect(out,k,c+40,g-48,56,55,t)
  elif k=='swords':sword(out,c+15,g-89,65,t)
  elif k in ('void','burst'):star(out,c+30,g-45,12+5*math.sin(t*.1),t)
  else:sparks(out,c+28,g-45,24,t,12)
 return out
def dash_frame(data,t,back=False):
 import sprites
 cw=sprites.clip_canvas_width(data.rig);g=sprites.GY;p=dict(data.poses['idle'][0],lean=-16 if back else 35,arm_f=(-35,35),arm_b=(-25,32),leg_f=(46,-26),leg_b=(-40,-20),coat_wind=20)
 body=sprites.render_pose(data.rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,g));out=pygame.Surface(body.get_size(),pygame.SRCALPHA)
 for j in range(3,0,-1):ghost=body.copy();ghost.set_alpha(25+(3-j)*22);out.blit(ghost,(j*16 if back else -j*16,0))
 out.blit(body,(0,0));ellipse(out,BLUE,cw//2,g-3,26,4,2);return out
def projectile(s,p,cam,t):
 if not p.data.name.startswith('yhwach_video:'):return False
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(l,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(l,(0,0));return True
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='yhwach' or f.state!='attack' or not f.move or spec(f.move.slot)[1]!='void':continue
  w,h=s.get_size();t=f.move_f;l=pygame.Surface((w,h),pygame.SRCALPHA);l.fill((4,5,16,210 if t<f.move.startup else 155))
  for j in range(14):
   x=(j*137)%w;y=(j*61)%h;eye(l,x,y,8+j%8,.35*math.sin(j+t*.03))
  for j in range(5):arc(l,w*.5,h*.48,w*(.27+j*.05),h*(.30+j*.03),t*.025+j,t*.025+j+2.8,(20,72+j*18,160+j*15,185),2)
  if t<f.move.startup:
   rr=min(w,h)*.31*min(1,(t+15)/80);circle(l,(8,13,39),w*.5,h*.47,rr+7);circle(l,(2,3,9),w*.5,h*.47,rr);sparks(l,w*.5,h*.47,rr,t,40)
  else:star(l,w*.6,h*.55,min(w,h)*.20,t)
  s.blit(l,(0,0));break

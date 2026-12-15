"""Procedural red/white Zabimaru effects, olive skeletal arm and golden cinematic."""
import math,pygame
from characters.renji import spec,pose_at,PROJ
from renders.sakura_render import line,poly,circle,ellipse
RED=(244,40,46);DEEP=(125,12,36);PINK=(255,113,127);WHITE=(255,247,229);GOLD=(255,204,44);AMBER=(220,118,15);BONE=(223,217,176);GREEN=(146,163,103)
def arc(s,x,y,rx,ry,a,b,c,w=2):
 pts=[(x+rx*math.cos(a+(b-a)*i/40),y+ry*math.sin(a+(b-a)*i/40)) for i in range(41)]
 for p,q in zip(pts,pts[1:]):line(s,c,p,q,w)
def sparks(s,x,y,r,t,n=24,col=RED):
 for j in range(n):
  a=j*2.399+t*.03;f=((j*37+t*3)%100)/100;px=x+math.cos(a)*r*f;py=y+math.sin(a)*r*f;line(s,col if j%2 else WHITE,(px,py),(px+math.cos(a)*(4+f*15),py+math.sin(a)*(4+f*15)),1+j%2)
def slash(s,x,y,rx,ry,a):
 for j,c in enumerate((DEEP,RED,PINK,WHITE)):arc(s,x,y,rx-j*2,ry-j*1.5,a,a+2.4,c,10-j*2.5)
 sparks(s,x+math.cos(a+1)*rx,y+math.sin(a+1)*ry,ry*.6,rx,14)
def flare(s,x,y,r,t,gold=False):
 for j,c in enumerate((DEEP,AMBER if gold else RED,GOLD if gold else PINK,WHITE)):
  rr=r*(1-j*.21);pts=[]
  for i in range(32):
   a=i*math.tau/32+t*.025;v=rr*(1 if i%2==0 else .30+.1*math.sin(i+t*.13));pts.append((x+math.cos(a)*v,y+math.sin(a)*v))
  poly(s,c,pts)
 sparks(s,x,y,r,t,28,GOLD if gold else RED)
def skull(s,x,y,r,d=1,col=BONE):
 def q(a,b):return x+d*a*r,y+b*r
 poly(s,(49,42,29),[q(-1,-.75),q(-.6,-1),q(.35,-.74),q(1.3,-.16),q(.96,.12),q(1.05,.65),q(.15,.56),q(-.5,.95),q(-1,.3)])
 poly(s,col,[q(-.92,-.7),q(-.55,-.91),q(.32,-.64),q(1.17,-.15),q(.75,.06),q(.93,.53),q(.12,.46),q(-.49,.78),q(-.88,.23)])
 poly(s,(46,34,24),[q(.12,-.46),q(.56,-.29),q(.26,-.13),q(-.05,-.18)]);circle(s,GOLD,x+d*.25*r,y-.27*r,r*.08)
 for j in range(4):poly(s,col,[q(.15+j*.18,.10),q(.23+j*.18,.37),q(.32+j*.18,.11)])
def effect(s,k,x,y,w,h,t,d=1):
 f=max(.14,min(1,(t+3)/10));r=min(w,h)*.47*f
 if k=='whip':
  pts=[(x+d*(i/12-.5)*w*f,y+math.sin(i*.7+t*.16)*h*.32*f) for i in range(13)]
  for j,(a,b) in enumerate(zip(pts,pts[1:])):
   line(s,(45,44,39),a,b,9);line(s,BONE,a,b,5);line(s,WHITE,a,b,2);poly(s,BONE,[(b[0],b[1]),(b[0]-d*7,b[1]-8),(b[0]-d*10,b[1])])
  slash(s,x,y,w*.40*f,h*.47*f,-1.4);sparks(s,x,y,r,t)
 elif k=='claw':
  a=(x-d*w*.45,y+10);b=(x+d*w*.3,y-5)
  line(s,(66,88,62),a,b,32*f);line(s,GREEN,a,b,23*f)
  for j in range(3):poly(s,BONE,[(b[0],b[1]+(j-1)*11),(b[0]+d*25*f,b[1]+(j-1)*15),(b[0]+d*11*f,b[1]+(j-1)*11+7)])
  flare(s,b[0],b[1],r*.65,t)
 elif k in ('wave','charge'):
  for j,c in enumerate((DEEP,RED,PINK,WHITE)):
   arc(s,x-d*w*.15,y,w*.51*f-j*2,h*.46*f-j*2,-1.2 if d>0 else 1.9,1.2 if d>0 else 4.3,c,11-j*2.8)
  for j in range(7):line(s,PINK if j%2 else WHITE,(x-d*w*.54,y+(j-3)*7),(x+d*w*.23,y+(j-3)*5),1+j%2)
  sparks(s,x,y,r,t)
 elif k=='spin':
  for j in range(3):
   a=t*.17+j*2.09;slash(s,x,y+(j-1)*h*.19,w*.46*f,h*.22*f,a)
  flare(s,x,y,r*.42,t);ellipse(s,RED,x,y+h*.39,w*.45,9,2)
 elif k=='slam':
  ellipse(s,DEEP,x,y+h*.35,w*.46*f,10);ellipse(s,RED,x,y+h*.35,w*.45*f,8,2)
  for j in range(8):
   a=(j-4)*w*.1;hh=(.3+.65*abs(math.sin(j*1.6+t*.2)))*h*f;poly(s,RED,[(x+a-7,y+h*.35),(x+a+4,y+h*.35-hh),(x+a+9,y+h*.35)]);line(s,WHITE,(x+a,y+h*.35),(x+a+3,y+h*.35-hh*.72),2)
  sparks(s,x,y,r,t,32)
 elif k=='burst':
  skull(s,x-d*w*.27,y,24*f,d);flare(s,x+d*w*.1,y,r*(.65+.35*abs(math.sin(t*.14))),t)
  for j in range(3):arc(s,x,y,w*.45*f+j*6,h*.39*f+j*5,t*.08+j,t*.08+j+3.8,RED if j%2 else WHITE,2)
 elif k=='cinema':
  if t<30:
   skull(s,x-d*w*.15,y,38*f,d,GOLD);flare(s,x,y,r*.75,t,True)
  else:
   flare(s,x,y,r*(.8+.2*abs(math.sin(t*.18))),t,True);arc(s,x,y,r*1.1,r*.8,t*.08,t*.08+5,GOLD,4)
   for j in range(6):line(s,GOLD,(x-w*.5,y+(j-3)*13),(x+w*.5,y+(j-3)*9),2+j%3)
 else:flare(s,x,y,r,t)
def frame(data,slot,u):
 import sprites
 m=data.moves[slot];k=spec(slot)[1];p=pose_at(slot,u,m);cw=sprites.clip_canvas_width(data.rig);g=sprites.GY;c=cw//2;t=u*m.total
 body=sprites.render_pose(data.rig,p,canvas=(cw,sprites.CH),anchor=(c,g));out=pygame.Surface(body.get_size(),pygame.SRCALPHA)
 if k in ('dash','rush','charge') and .12<u<.84:
  for j in range(3,0,-1):
   ghost=body.copy();ghost.set_alpha(25+(3-j)*27);out.blit(ghost,(-j*17,0))
  for j in range(5):line(out,WHITE,(c-65-j*7,g-7-j*3),(c-12,g-7-j*3),2)
 if k in PROJ and .1<u<.88:
  ellipse(out,DEEP,c,g-4,36,8);arc(out,c,g-4,36,8,0,math.tau,RED,2);sparks(out,c,g-30,34,t,15)
  if k in ('burst','cinema','spin'): 
   for j in range(4):line(out,PINK,(c+(j-2)*15,g-5),(c+(j-2)*13,g-65-8*math.sin(t*.2+j)),2)
 out.blit(body,(0,0))
 if .25<u<.82:
  if k not in PROJ:slash(out,c+22,g-43,47,44,(-1.9 if k=='rise' else -.3 if k=='drop' else -1.2)+math.sin(t*.3)*.6)
  elif k in ('charge','wave'):effect(out,k,c+42,g-42,80,60,t)
  elif k=='spin':effect(out,k,c+15,g-43,105,89,t)
  elif k=='cinema':flare(out,c+26,g-46,18,t,True)
  else:sparks(out,c+28,g-45,26,t,16)
 return out
def dash_frame(data,t,back=False):
 import sprites
 cw=sprites.clip_canvas_width(data.rig);g=sprites.GY;p=dict(data.poses['idle'][0],lean=-10 if back else 43,hip=(0,12),arm_f=(-35,35),arm_b=(-25,32),leg_f=(55,-30),leg_b=(-45,-25),coat_wind=22)
 body=sprites.render_pose(data.rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,g));out=pygame.Surface(body.get_size(),pygame.SRCALPHA)
 for j in range(3,0,-1):
  ghost=body.copy();ghost.set_alpha(25+(3-j)*22);out.blit(ghost,(j*16 if back else -j*16,0))
 out.blit(body,(0,0));ellipse(out,WHITE,cw//2,g-3,26,4,2);return out
def projectile(s,p,cam,t):
 if not p.data.name.startswith('renji_video:'):return False
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(l,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(l,(0,0));return True
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='renji' or f.state!='attack' or not f.move or spec(f.move.slot)[1]!='cinema':continue
  w,h=s.get_size();t=f.move_f;l=pygame.Surface((w,h),pygame.SRCALPHA)
  if t<32:
   l.fill((90,4,12,200));
   for j in range(16):
    yy=(j*39+t*9)%h;line(l,RED if j%3 else WHITE,(0,yy),(w,yy),3+j%5)
  else:
   l.fill((0,0,0,242));
   for j in range(9):
    yy=(j*53+t*7)%h;line(l,AMBER if j%2 else GOLD,(w*.1,yy),(w*.85,yy-17),1+j%3)
   if t>=f.move.startup:skull(l,w*.54,h*.45,min(w,h)*.18,1,GOLD);flare(l,w*.62,h*.52,min(w,h)*.24,t,True)
  s.blit(l,(0,0));break

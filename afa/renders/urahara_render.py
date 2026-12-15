"""Benihime's crimson geometry, violet Kido and animated Bankai cinematic."""
import math,random,pygame
from characters.urahara import spec,pose_at,PROJ
from renders.sakura_render import line,poly,circle,ellipse,dust
RED=(245,32,63);PINK=(255,140,170);WHITE=(255,247,235);DARK=(50,8,24)
def arc(s,x,y,rx,ry,a,b,t,colors=(RED,PINK,WHITE),width=4):
 pts=[(x+rx*math.cos(a+(b-a)*i/36),y+ry*math.sin(a+(b-a)*i/36)) for i in range(37)]
 for c,w in zip(colors,(width*3,width*1.6,1)):
  for p,q in zip(pts,pts[1:]):line(s,c,p,q,w)
def particles(s,x,y,r,t,colors=(RED,PINK,WHITE),num=24):
 for j in range(num):
  a=j*2.399+t*.035;f=((j*23+t*2)%100)/100;px=x+math.cos(a)*r*f;py=y+math.sin(a)*r*f
  line(s,colors[j%3],(px,py),(px+math.cos(a)*(4+f*10),py+math.sin(a)*(4+f*10)),1+j%2)
def blast(s,x,y,r,t,colors=(RED,PINK,WHITE)):
 for j in range(16):
  a=j*math.tau/16+t*.013;v=.72+.28*math.sin(j*5+t*.23);p=(x+math.cos(a)*r*v,y+math.sin(a)*r*v)
  poly(s,colors[j%2],[(x-8*math.sin(a),y+8*math.cos(a)),p,(x+8*math.sin(a),y-8*math.cos(a))])
 for f,c in ((.45,colors[0]),(.31,colors[1]),(.19,colors[2])):circle(s,c,x,y,r*f)
 particles(s,x,y,r*1.1,t,colors)
def effect(s,k,x,y,w,h,t,d=1):
 r=min(w,h)*.47;f=min(1,(t+2)/8);r*=f
 if k=='wave':
  for j in range(3):arc(s,x-d*(j*10),y,r*(.7+j*.13),h*.5*f,-1.35 if d>0 else 1.8,1.35 if d>0 else 4.5,t,width=3)
  particles(s,x,y,r,t)
 elif k=='shield':
  pts=[(x-12,y-h*.47),(x+12,y-h*.39),(x+20,y),(x+12,y+h*.39),(x-12,y+h*.47),(x-19,y)]
  poly(s,(255,60,87,95),pts)
  for j in range(6):
   a,b=pts[j],pts[(j+1)%6];line(s,RED,a,b,7);line(s,WHITE,a,b,2)
  for j in range(5):line(s,PINK,(x-13,y-h*.36+j*h*.18),(x+13,y-h*.36+j*h*.18),1)
  for j in range(8):yy=y-h*.3+j*h*.085;line(s,RED,(x+d*12,yy),(x+d*(w*.6+(j*19+t*7)%75),yy),3);line(s,WHITE,(x+d*18,yy),(x+d*(w*.5+(j*19+t*7)%75),yy),1)
 elif k=='eruption':
  ground=y+42
  for j in range(9):
   px=x+(j-4)*w*.085;hh=(.45+.55*abs(math.sin(t*.15+j*1.8)))*h*.66*f
   poly(s,RED,[(px-16,ground),(px-11,ground-hh*.35),(px+5,ground-hh),(px+3,ground-hh*.28),(px+17,ground)])
   poly(s,WHITE,[(px-8,ground),(px+2,ground-hh*.74),(px+5,ground-hh*.2),(px+10,ground)])
  arc(s,x,ground-2,w*.5*f,12,0,math.tau,t,width=3);particles(s,x,ground-30,w*.5,t)
 elif k=='net':
  for j in range(7):
   yy=y-h*.5+j*h/6;line(s,RED,(x-w*.47,yy),(x+w*.47,yy+math.sin(j)*12),4);line(s,WHITE,(x-w*.47,yy),(x+w*.47,yy+math.sin(j)*12),1)
   xx=x-w*.45+j*w*.15;line(s,RED,(xx,y-h*.48),(xx+math.cos(j)*14,y+h*.48),3)
  for j in range(6):blast(s,x+math.cos(j*2.4)*r*.65,y+math.sin(j*2.4)*r*.7,14+5*math.sin(t*.2+j),t+j)
 elif k=='barrage':
  cols=((167,35,229),(255,111,244),WHITE)
  for j in range(7):
   a=j*2.4;px=x+math.cos(a)*w*.34*(1-f*.45);py=y+math.sin(a)*h*.35
   ellipse(s,cols[0],px-d*8,py,18,9);ellipse(s,cols[1],px,py,14,7);ellipse(s,WHITE,px+d*3,py,9,4)
   line(s,cols[1],(px-d*40,py),(px-d*8,py),2)
  if t>7:blast(s,x,y,r*(.5+.17*math.sin(t*.3)),t,cols)
 elif k=='pillar':
  cols=((255,71,8),(255,177,38),WHITE);ground=y+44
  for j in range(7):
   px=x+(j-3)*w*.10;top=max(-10,ground-h*(.72+.28*math.sin(j*2+t*.18))*f);ww=7+j%3*4
   poly(s,cols[0],[(px-ww*2,ground),(px-ww,top+30),(px,top),(px+ww,top+25),(px+ww*2,ground)])
   poly(s,cols[1],[(px-ww,ground),(px-ww*.3,top+7),(px+ww*.4,top+10),(px+ww,ground)])
   line(s,WHITE,(px,ground),(px,top+15),3)
  arc(s,x,ground,w*.48,13,0,math.tau,t,cols,3);particles(s,x,ground-h*.36,w*.55,t,cols)
 elif k=='bankai':
  for j in range(3):arc(s,x,y,r*(1+j*.2),r*(.65+j*.1),t*.12+j*2,t*.12+j*2+4.4,t,((32,10,26),(175,16,51),(255,77,95)),5)
  for j in range(5):
   a=t*.04+j*math.tau/5;line(s,(255,88,105),(x+math.cos(a)*r,y+math.sin(a)*r),(x-math.cos(a)*r,y-math.sin(a)*r),2)
  particles(s,x,y,r*1.4,t)
 else:arc(s,x,y,r,r,-1.5,1.5,t,width=4)
def frame(data,slot,u):
 import sprites
 m=data.moves[slot];k=spec(slot)[1];p=pose_at(slot,u,m);cw=sprites.clip_canvas_width(data.rig);g=sprites.GY;c=cw//2;t=u*m.total
 body=sprites.render_pose(data.rig,p,canvas=(cw,sprites.CH),anchor=(c,g));out=pygame.Surface(body.get_size(),pygame.SRCALPHA)
 if k in ('dash','rush') and .12<u<.84:
  for j in range(3,0,-1):ghost=body.copy();ghost.set_alpha(30+(3-j)*24);out.blit(ghost,(-j*14,0))
  for j in range(9):line(out,(205,235,222,145),(c-90+j*5,g-19-j*7),(c+5,g-19-j*7),1)
 if k in PROJ and .12<u<.40:
  arc(out,c,g-6,34,8,0,math.tau,t,width=2);particles(out,c,g-42,42,t)
 out.blit(body,(0,0))
 if .29<u<.83:
  if k in PROJ:effect(out,k,c+45,g-47, min(PROJ[k][1][0],100),min(PROJ[k][1][1],100),max(0,t-m.startup))
  elif k!='kick':
   a=math.radians(p.get('sword_angle',0));arc(out,c+14,g-44,48,43,a-1.6,a+.65,t,((145,17,44),RED,WHITE),3)
  else:arc(out,c+23,g-45,35,23,-.7,.65,t,((125,158,140),(209,232,212),WHITE),2)
 return out
def dash_frame(data,t,back=False):
 import sprites
 cw=sprites.clip_canvas_width(data.rig);g=sprites.GY;p=dict(data.poses['idle'][0],lean=-18 if back else 40,arm_f=(-40,25),arm_b=(-38,35),leg_f=(48,-27),leg_b=(-42,-20),coat_wind=23,sword_angle=148)
 body=sprites.render_pose(data.rig,sprites.full(p),canvas=(cw,sprites.CH),anchor=(cw//2,g));out=pygame.Surface(body.get_size(),pygame.SRCALPHA)
 for j in range(3,0,-1):ghost=body.copy();ghost.set_alpha(25+(3-j)*22);out.blit(ghost,(j*16 if back else -j*16,0))
 out.blit(body,(0,0));return out
def projectile(s,p,cam,t):
 if not p.data.name.startswith('urahara_video:'):return False
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(l,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(l,(0,0));return True
def bankai_figure(s,w,h,t,alpha=255):
 # Original stylized apparition, not a video still. Symmetrical red robe, long black hair and extended hands.
 x=w*.50;y=h*.37;z=min(w/420,h/260);C=lambda a,b:(x+a*z,y+b*z)
 def P(pts,c):poly(s,c,[C(a,b) for a,b in pts])
 P([(-62,-33),(-83,24),(-110,80),(-86,113),(-39,65),(39,65),(86,113),(110,80),(83,24),(62,-33),(0,-66)],(15,9,18,alpha))
 P([(-38,22),(-67,44),(-110,94),(-83,112),(-44,86),(-24,60),(24,60),(44,86),(83,112),(110,94),(67,44),(38,22)],(158,27,39,alpha))
 P([(-29,-32),(-24,-52),(18,-52),(31,-29),(28,4),(13,27),(-5,31),(-24,14)],(235,184,149,alpha))
 P([(-50,-24),(-39,-60),(-14,-76),(0,-80),(31,-72),(47,-47),(49,41),(31,72),(21,24),(26,-21),(0,-42),(-15,-20),(-28,25),(-34,76),(-47,38)],(20,12,20,alpha))
 for side in (-1,1):
  line(s,(79,42,44,alpha),C(side*4,-5),C(side*19,-8),max(1,z*2));P([(side*90,90),(side*116,84),(side*138,93),(side*139,104),(side*113,109),(side*90,105)],(235,184,149,alpha))
 line(s,(122,54,56,alpha),C(-5,14),C(7,14),max(1,z))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='urahara' or f.state!='attack' or not f.move:continue
  k=spec(f.move.slot)[1];t=f.move_f
  if k not in ('bankai','pillar','barrage') or 'ult' not in f.move.slot:continue
  w,h=s.get_size();l=pygame.Surface((w,h),pygame.SRCALPHA)
  if t<f.move.startup:
   l.fill((9,3,14,225));
   for j in range(30):
    yy=(j*19)%h;xx=(j*113+t*24)%w;ln=100+(j*47)%340;line(l,(190,13,45,150),(xx-ln,yy),(xx,yy),2+j%3);line(l,(255,117,126,170),(xx-ln*.65,yy),(xx,yy),1)
   if k=='bankai':bankai_figure(l,w,h,t,min(255,int(255*min(1,(t+5)/25,(f.move.startup-t+10)/20))))
   elif k=='pillar':
    for j in range(6):arc(l,w*(.10+j*.16),h*.86,50,13,0,math.tau,t,width=2)
  else:
   l.fill((33,3,12,75));particles(l,w*.5,h*.5,min(w,h)*.7,t,num=35)
  s.blit(l,(0,0));break

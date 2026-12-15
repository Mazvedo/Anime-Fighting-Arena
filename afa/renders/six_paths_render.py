"""Screen-space chakra effects; no changes to unrelated projectile renderers."""
import math, pygame
from settings import GROUND_Y
from renders.ninja_rework_render import orb,bolt,crescent
from renders.sakura_render import line,poly,circle,ellipse
GOLD=(255,190,38);BLUE=(87,201,255);WHITE=(255,251,221)
def effect(s,k,x,y,w,h,t,d=1,owner=None,life=90):
 r=min(w,h)*.39;u=max(0,min(1,t/max(1,life)));en=max(0,min(1,(t+1)/5,(life-t)/9));r=max(3,r*max(.35,en));layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if k in ('rasengan','shuriken','wind','lava','bijuu','truth'):
  if k=='truth':
   circle(layer,(137,71,218,85),x,y,r*1.35);circle(layer,(38,25,48),x,y,r);circle(layer,(7,7,14),x,y,r*.8);circle(layer,(107,85,133),x-r*.25,y-r*.28,r*.13)
  elif k=='bijuu':
   circle(layer,(99,31,170,115),x,y,r*1.22);circle(layer,(195,49,102),x,y,r);circle(layer,(15,8,28),x,y,r*.9);bolt(layer,x,y,r*1.25,t,(181,75,255),7)
  else:
   orb(layer,x,y,r,t)
   if k!='rasengan':
    col=(255,115,35) if k=='lava' else (215,252,255)
    if k=='lava':circle(layer,(242,103,25),x,y,r*.78);circle(layer,(255,213,72),x,y,r*.44)
    for j in range(4):
     a=t*.22+j*math.pi/2;pts=[(x+math.cos(a-.45)*r*.5,y+math.sin(a-.45)*r*.5),(x+math.cos(a-.05)*r*1.65,y+math.sin(a-.05)*r*1.65),(x+math.cos(a+.5)*r*.95,y+math.sin(a+.5)*r*.95),(x+math.cos(a+.7)*r*.5,y+math.sin(a+.7)*r*.5)];poly(layer,(*col,240),pts)
    circle(layer,(*col,200),x,y,r*1.16,2)
 elif k in ('clone','clones','barrage'):
  if owner:
   import sprites
   from characters.naruto_six_paths import pose_at
   data=owner.data;num=3 if k=='clone' else 5 if k=='clones' else 8
   for j in range(num):
    q=(t*.045+j*.21)%1;xx=x+(j-(num-1)/2)*22+math.sin(q*math.tau)*18;yy=y+43-(math.sin(q*math.pi)*65 if k=='barrage' else abs(math.sin(q*math.pi))*20)
    ps=pose_at('hv',.35+.25*math.sin(q*math.tau),data.moves['hv']);im=sprites.render_pose(dict(data.rig,six_form=0),ps,canvas=(112,sprites.CH),anchor=(56,sprites.GY));im=pygame.transform.flip(im,True,False) if d<0 else im;im.set_alpha(round(240*en));layer.blit(im,(round(xx-56),round(yy-sprites.GY)))
    for i in range(4):circle(layer,(240,248,239,round(100*en)),xx+math.sin(i*2+j)*15,yy-9-i*3,5+i)
  crescent(layer,x,y,r,t,GOLD)
 elif k=='multi':
  colors=[(102,222,255),(255,135,32),(235,242,255),(153,230,114),(200,105,255),(255,225,84),(114,181,255),(245,118,173),(37,24,53)]
  for j,c in enumerate(colors):
   a=j*math.tau/9+t*.045;rr=(1-u*.72)*r*.9;px=x+math.cos(a)*rr;py=y+math.sin(a)*rr*.75;sr=max(6,r*.23);circle(layer,(*c,100),px,py,sr*1.6);circle(layer,c,px,py,sr);circle(layer,WHITE,px,py,sr*.45)
   for i in range(4):
    b=i*math.pi/2+t*.2;poly(layer,(*c,230),[(px+math.cos(b-.25)*sr*.5,py+math.sin(b-.25)*sr*.5),(px+math.cos(b)*sr*2,py+math.sin(b)*sr*2),(px+math.cos(b+.3)*sr*.6,py+math.sin(b+.3)*sr*.6)])
  if u>.65:circle(layer,(255,247,220,round(220*en)),x,y,r*(.7+u))
 elif k in ('beam','twin'):
  # Long screen-facing chakra ray; center of the collision field is p.x.
  for j in range(4):
   yy=y+(j-1.5)*h*.16 if k=='twin' else y;left=x-w*.55;right=x+w*.55;col=(207,38,68) if k=='twin' else (255,171,31);line(layer,(*col,120),(left,yy),(right,yy),max(2,h*.65*en));line(layer,(255,220,82,220),(left,yy),(right,yy),max(1,h*.30*en));line(layer,WHITE,(left,yy),(right,yy),max(1,h*.12*en))
  for j in range(8):ellipse(layer,(255,248,189,170),x+math.cos(t*.1+j)*w*.42,y,r*.15,r*.65,2)
 elif k in ('pillar','eclipse'):
  if k=='pillar':
   for j in range(5):
    width=w*(.52-j*.075)*en;poly(layer,(255,165+j*17,40+j*35,180+j*15),[(x-width,y+45),(x-width*.5,y-h*.85),(x+width*.5,y-h*.85),(x+width,y+45)])
  else:
   circle(layer,(72,20,140,170),x,y,r*1.45);circle(layer,(16,10,32),x,y,r*1.15);bolt(layer,x,y,r*1.55,t,(255,208,77),10)
  for j in range(5):ellipse(layer,(255,246,167,180),x,y+38,r*(.45+j*.19),8+j*3,2)
 elif k in ('tails','arm','wave','roar'):
  for j in range(4 if k=='tails' else 3):
   a=(j-1.5)*.28;pts=[(x-d*w*.52,y+math.sin(a)*25),(x-d*w*.15,y-18+j*7),(x+d*w*.42,y+math.sin(t*.23+j)*20),(x+d*w*.52,y+8),(x+d*w*.23,y+20+j*3),(x-d*w*.5,y+18)];poly(layer,(255,174,29,175),pts);line(layer,(255,249,170),pts[0],pts[2],3)
  for j in range(3):ellipse(layer,(255,248,213,210),x+d*(j-1)*r*.56,y,r*.32,r*.65,2)
 else:crescent(layer,x,y,r,t,GOLD)
 for j in range(15):
  a=j*2.4+t*.09;rr=r*(.75+((j*11+t*2)%45)/45);px=x+math.cos(a)*rr;py=y+math.sin(a)*rr;line(layer,(255,225,106,180),(px,py),(px-d*(3+j%5),py+2),1+j%2)
 layer.set_alpha(round(255*en));s.blit(layer,(0,0))

def projectile(s,p,cam,t):
 if not p.data.name.startswith('sixpaths:'):return False
 _,k,_=p.data.name.split(':',2);effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.owner,p.data.lifetime);return True

def fighter_fx(s,f,cam):
 if f.data.id!='naruto_six_paths':return
 x=f.x-cam;y=GROUND_Y-f.alt;phase=f.t;layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if f.state=='six_transform':
  q=f.six_transform_t/90;radius=25+q*110
  for j in range(4):ellipse(layer,(255,228,98,180),x,y-12-j*12,radius*(1-j*.14),9+j*12,2)
  for j in range(22):
   a=j*2.4+q*7;px=x+math.cos(a)*radius*.6;py=y-(j*17+q*150)%160;line(layer,(255,237,143,200),(px,py),(px+math.sin(a)*8,py-16),2)
  if .46<q<.58:layer.fill((255,238,157,max(0,min(255,round(145*(1-abs(q-.52)/.06))))))
 elif f.state=='attack' and f.move and f.move.projectile and f.move_f<f.move.startup:
  k=f.move.projectile.name.split(':')[1];q=max(0,min(1,f.move_f/max(1,f.move.startup)));yy=y-(105 if f.data.rig['six_form'] else 54);xx=x+f.facing*(54 if f.data.rig['six_form'] else 30)
  if k in ('rasengan','shuriken','wind','lava','bijuu','truth','multi','twin'):
   r=max(2,21*q*(1.6 if f.data.rig['six_form'] else 1));orb(layer,xx,yy,r,phase,'bijuu' if k in ('bijuu','twin') else 'rasengan');
   if k=='truth':circle(layer,(24,18,34),xx,yy,r*.85)
  else:
   for j in range(4):ellipse(layer,(255,245,165,180),x,yy,8+q*40+j*4,5+q*14+j*3,1)
 elif f.state=='attack' and f.move and not f.move.projectile and f.move.startup<=f.move_f<f.move.startup+f.move.active:
  crescent(layer,x+f.facing*(58 if f.data.rig['six_form'] else 32),y-(72 if f.data.rig['six_form'] else 44),62 if f.data.rig['six_form'] else 29,f.move_f,GOLD)
 else:
  for j in range(8):
   u=(phase*.023+j/8)%1;px=x+math.sin(j*2.4+u*4)*(22 if not f.data.rig['six_form'] else 48);py=y-u*(90 if not f.data.rig['six_form'] else 155);poly(layer,(255,206,43,round(180*(1-u))),[(px-2,py+3),(px+2,py+3),(px+1,py-6)])
 s.blit(layer,(0,0))

def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id=='naruto_six_paths' and f.state=='attack' and f.move and f.move.projectile and f.move.projectile.name.split(':')[1] in ('multi','pillar','twin','eclipse'):
   a=round(115*max(0,min(1,f.move_f/12,(f.move.total-f.move_f)/14)));layer=pygame.Surface(s.get_size(),pygame.SRCALPHA);layer.fill((17,12,32,a));s.blit(layer,(0,0));break

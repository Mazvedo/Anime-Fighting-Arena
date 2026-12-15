"""Layered fire, faceted ice, steam and the Last Arc cinematic."""
import math,pygame
from settings import GROUND_Y
from renders.kaneki_fx import _line,_poly,_ring,_pt
from renders.deku_new_fx import star
ICE=(112,208,255);HOT=(255,104,25);WHITE=(249,253,255)
def crystal(l,x,y,w,h,t,j):
 tip=(x+w*.35*math.sin(j*2.4),y-h);a=(x-w*.55,y-h*.35);b=(x+w*.52,y-h*.28);base=(x,y);ridge=(x+w*.08,y-h*.28)
 _poly(l,(83,155,213,245),[(x-w*.62,y),a,tip,b,(x+w*.65,y)]);_poly(l,(213,246,255,250),[a,tip,ridge,base,(x-w*.62,y)]);_poly(l,(133,211,250,245),[tip,b,(x+w*.65,y),base,ridge]);_line(l,WHITE,a,tip,2);_line(l,(227,251,255),tip,ridge,1);_line(l,(98,172,230),ridge,base,1)
def flame(l,x,y,w,h,t,j,d=1):
 z=t*.19+j*2.37;tip=(x+d*w*.28+math.sin(z)*w*.25,y-h);p=[(x-w*.5,y),(x-w*.53,y-h*.28),(x-w*.21,y-h*.62),(x-w*.19,y-h*.37),tip,(x+w*.13,y-h*.46),(x+w*.35,y-h*.65),(x+w*.53,y-h*.16),(x+w*.42,y)]
 _poly(l,(196,37,16,185),[(x+(a-x)*1.16,y+(b-y)*1.12) for a,b in p]);_poly(l,(255,91,15,235),p);_poly(l,(255,184,39,255),[(x+(a-x)*.72,y+(b-y)*.76) for a,b in p]);_poly(l,(255,250,193,255),[(x+(a-x)*.40,y+(b-y)*.49) for a,b in p])
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);q=max(0,min(1,t/max(1,life)));grow=min(1,(t+1)/5);fade=max(0,min(1,(life-t+1)/7));ground=min(GROUND_Y,y+h*.47)
 if k in ('icewall','icepillar','icewave','glacier','slide'):
  count=14 if k=='glacier' else 8 if k=='icewave' else 6
  for j in range(count):
   xx=x+(j-(count-1)/2)*w/count*.91;hh=h*(.30+.64*((j*7+3)%11)/10)*grow;crystal(l,xx,ground,16+j%3*7,hh,t,j)
  for j in range(13):
   xx=x+(j-6)*w/13;yy=ground-(t*3+j*17)%max(12,round(h*.75));r=2+j%4;_poly(l,(216,249,255,200),[(xx-r,yy),(xx,yy-r*2),(xx+r,yy),(xx,yy+r)])
  for j in range(3):_ring(l,(230,252,255,190),x,ground-2,w*(.19+j*.14)*grow,4+j*3,t*.08,2)
 elif k in ('firebeam','finale'):
  left=x-d*w*.46;right=x+d*w*.51;hh=h*(.37 if k=='firebeam' else .53)*grow
  for j,(c,mul) in enumerate((((160,14,8,190),1.35),((255,63,8,235),1),((255,148,24,255),.75),((255,225,105,255),.47),((255,255,240,255),.26))):
   pts=[(left,y-hh*mul*.17),(left+d*w*.22,y-hh*mul*.68),(right,y-hh*mul),(right,y+hh*mul),(left+d*w*.22,y+hh*mul*.68),(left,y+hh*mul*.17)];_poly(l,c,pts)
  for j in range(8):
   xx=left+d*(w*((j*.137+t*.045)%1));yy=y+math.sin(j*2.4+t*.25)*hh;_line(l,(255,229,154,220),(xx-d*32,yy),(xx+d*46,yy),2+j%3)
  star(l,left,y,hh*.9,t,HOT)
 elif k in ('fireball','firewave','lowfire','firepillar'):
  if k=='firepillar':
   for j in range(8):flame(l,x+(j-3.5)*w/8,ground,w*.35,h*(.55+.45*math.sin(j*2.4+t*.12)**2)*grow,t,j,d)
  else:
   for j in range(7):
    xx=x-d*j*w*.12+d*w*.27;yy=y+math.sin(t*.22+j)*h*.12;flame(l,xx,yy+h*.35,w*.52*(1-j*.065),h*(.65-j*.045)*grow,t,j,d)
   star(l,x+d*w*.24,y,h*.34,t,HOT)
 elif k=='dualburst':
  for j in range(5):crystal(l,x-d*(j*17+8),ground,27,h*(.38+j*.10)*grow,t,j);flame(l,x+d*(j*17+8),ground,42,h*(.55+j*.075)*grow,t,j,d)
  for j in range(4):_ring(l,(245,252,255,190),x,y,w*(.16+j*.09)*grow,h*(.1+j*.065)*grow,t*.1,3)
  star(l,x,y,min(w,h)*.38,t,(255,211,131))
 else:
  col=HOT if k in ('flame','kickfire') else ICE
  star(l,x,y,min(w,h)*.42,t,col)
  for j in range(3):_ring(l,(*col,175),x,y,(15+j*9)*grow,(10+j*7)*grow,t*.1,2)
 for j in range(15):
  a=j*2.399+t*.13;rr=min(w,h)*(.27+((j*19+t*4)%60)/100);xx=x+math.cos(a)*rr;yy=y+math.sin(a)*rr;_line(l,(255,239,202,190) if k.startswith(('fire','low')) or k=='finale' else (227,250,255,185),(xx,yy),(xx-d*(4+j%8),yy-2),1)
 l.set_alpha(round(255*fade));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('shoto_new:'):return False
 _,k,slot=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='todoroki':return
 x=f.x-cam;y=GROUND_Y-f.alt;t=getattr(f,'t',0);l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if getattr(f,'ki_charging',False):
  for j in range(6):crystal(l,x+(j-2.5)*10,y,14,30+30*math.sin(t*.12+j)**2,t,j)
  for j in range(3):_ring(l,(166,228,255,190),x,y-3,17+j*12,4+j*3,t*.12,2)
 if f.state=='block':
  # Video's circular blue shield, cosmetic only.
  for j in range(3):_ring(l,(160+j*30,220+j*10,255,160+j*30),x,y-41,24+j*5,39+j*4,t*.05,2)
 if f.state=='attack' and f.move:
  from characters.todoroki import spec
  _,k,_=spec(f.move.slot);tt=f.move_f
  if k=='slide':
   for j in range(6):crystal(l,x-f.facing*j*11,y,16,8+4*(j%3),tt,j)
  if not f.move.projectile and f.move.startup<=tt<f.move.startup+f.move.active:effect(s,k,x+f.facing*35,y-43,84,65,tt-f.move.startup,f.facing,f.move.active)
  if f.move.projectile and tt<f.move.startup:
   u=tt/max(1,f.move.startup)
   if k in ('fireball','firewave','firebeam','firepillar','lowfire','finale','dualburst'):
    for j in range(4):flame(l,x+(j-1.5)*11,y,22,32+u*55,tt,j,f.facing)
   if k in ('icewall','icepillar','icewave','glacier','dualburst','finale'):
    for j in range(4):crystal(l,x-f.facing*(12+j*10),y,14,12+u*29,tt,j)
   if k=='finale':
    for j in range(4):_ring(l,(255,240,219,200),x,y-2,16+j*16+u*26,4+j*4,tt*.08,2)
 s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='todoroki' or f.state!='attack' or not f.move:continue
  from characters.todoroki import spec
  _,k,_=spec(f.move.slot)
  if k not in ('finale','firebeam','glacier','dualburst'):continue
  t=f.move_f;a=round((242 if k=='finale' else 174)*max(0,min(1,t/12,(f.move.total-t)/15)));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((18,3,4,a) if k in ('finale','firebeam') else (4,13,24,a))
  if k=='finale':
   for j in range(17):
    yy=(j*31+t*3)%s.get_height();xx=(j*91+t*18)%s.get_width();_line(l,(190,34,13,110),(xx-150,yy),(xx+210,yy),1+j%3)
  s.blit(l,(0,0));break

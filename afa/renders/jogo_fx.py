"""Procedural animated lava, volcanic plumes, embers and descending meteor."""
import math,random,pygame
from settings import GROUND_Y
from renders.endeavor_fx import tongue,burst,HOT
from renders.kaneki_fx import _line,_poly,_ring,_pt
PAL=((117,22,12),(232,55,8),(255,132,9),(255,217,54),(255,254,190))
def glow(s,x,y,r):
 for j in range(5,0,-1):pygame.draw.circle(s,(255,94,12,12+(5-j)*10),_pt((x,y)),max(1,round(r*j/5)))
def rock(s,x,y,r,t):
 pts=[(x+math.cos(i*math.tau/7+t*.04)*r*(.8+.2*math.sin(i*7)),y+math.sin(i*math.tau/7+t*.04)*r*.8) for i in range(7)]
 _poly(s,(49,37,40),pts);_poly(s,(112,70,53),[pts[0],pts[1],pts[2],(x,y)]);_line(s,(255,104,17),pts[3],(x,y),2)
def effect(s,k,x,y,w,h,t,d,life):
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);u=max(0,min(1,t/max(1,life)));fade=max(0,min(1,(t+1)/4,(life-t+1)/10));grow=min(1,(t+1)/8);floor=y+h*.43
 if k=='orb':
  r=min(w,h)*.42;glow(l,x,y,r*1.4);tongue(l,x,y,-d,.08,r*2.5,r*.7,t,3,PAL);burst(l,x,y,r,t,PAL)
 elif k=='insects':
  for i in range(6):
   q=(i+.5)/6;xx=x+d*(q-.5)*w;yy=y+math.sin(i*2.3+t*.27)*h*.3
   for side in (-1,1):tongue(l,xx,yy,-d,side*.8,19,4,t,i,PAL)
   pygame.draw.circle(l,PAL[3],_pt((xx,yy)),5);pygame.draw.circle(l,PAL[-1],_pt((xx,yy)),2)
   if u>.65:burst(l,xx,yy,17,t,PAL,i)
 elif k=='meteor':
  # Enormous glowing stone descends before its impact, then blooms into fire.
  q=min(1,u*2.8);r=min(w*.31,h*.34)*(.8+.2*q);xx=x-d*75*(1-q);yy=floor-r-200*(1-q)
  if u<.46:
   glow(l,xx,yy,r*1.5)
   for i in range(6):tongue(l,xx+(i-2.5)*r*.24,yy,-d*.45,-1,r*(1.8+i%3*.5),r*.24,t,i,PAL)
   pygame.draw.circle(l,(126,42,18),_pt((xx,yy)),round(r));pygame.draw.circle(l,(231,83,16),_pt((xx,yy)),round(r*.92));pygame.draw.circle(l,(255,175,42),_pt((xx-r*.13,yy-r*.12)),round(r*.68))
   for i in range(15):
    a=i*2.4;rr=r*(.22+.55*((i*13)%17)/17);px=xx+math.cos(a)*rr;py=yy+math.sin(a)*rr;rock(l,px,py,r*(.10+i%3*.035),t+i)
  else:
   for i in range(8):tongue(l,x+(i-3.5)*w*.09,floor,math.sin(i)*.65,-1,h*(.64+.35*math.sin(i*2+t*.12)**2),w*.11,t,i,PAL)
   burst(l,x,floor-40,w*.43*min(1,(u-.46)*10+.25),t,PAL)
   _ring(l,(255,236,98,220),x,floor,w*.48*min(1,(u-.46)*5+.1),12+u*15,t*.08,3)
 elif k in ('pillar','volcano','domain','inferno','wall','wave','groundfire'):
  n=9 if k in ('domain','inferno','wave') else 5 if k in ('wall','groundfire') else 3
  if k=='volcano':
   _poly(l,(47,38,43),[(x-w*.43,floor),(x-w*.22,floor-35),(x-w*.12,floor-53),(x+w*.16,floor-52),(x+w*.43,floor)])
   _poly(l,(96,66,52),[(x-w*.43,floor),(x-w*.22,floor-35),(x-w*.12,floor-53),(x-w*.04,floor-25),(x-w*.1,floor)])
   pygame.draw.ellipse(l,(255,108,14),(round(x-w*.15),round(floor-57),round(w*.3),12));floor-=49
  for i in range(n):
   xx=x+(i-(n-1)/2)*w/(n+1);height=h*(.64+.36*math.sin(i*2.2+t*.16)**2)*grow
   if k=='groundfire':height*=.8
   tongue(l,xx,floor,math.sin(i*2+t*.1)*.19,-1,height,max(7,w/n*.55),t,i,PAL)
  for j in range(3):_ring(l,(*PAL[2+j%2],160),x,floor,w*(.25+j*.08),4+j*4,t*.1,2)
  for i in range(12):
   q=((i*13+t*2)%67)/67;xx=x+math.sin(i*2.4)*w*.38*q;yy=floor-math.sin(q*math.pi)*h*.57;rock(l,xx,yy,3+i%5,t+i)
 for i in range(35):
  q=((i*37+t*3)%103)/103;xx=x+(q-.5)*w;yy=floor-((i*23+t*4)%101)/101*h;_line(l,(*PAL[2+i%3],195),(xx,yy),(xx-d*(2+i%5),yy+3+i%8),1+i%2)
 l.set_alpha(round(255*fade));s.blit(l,(0,0))
def projectile(s,p,cam,t):
 if not p.data.name.startswith('jogo:'):return False
 _,k,slot=p.data.name.split(':');effect(s,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.data.lifetime);return True
def fighter_fx(s,f,cam):
 if f.data.id!='jogo':return
 x=f.x-cam;y=GROUND_Y-f.alt;d=f.facing;t=getattr(f,'state_t',0);m=f.move if f.state=='attack' else None;l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if f.state=='intro' or getattr(f,'ki_charging',False):
  for j in range(5):tongue(l,x+(j-2)*10,y-3,math.sin(j+t*.12)*.2,-1,69+j%3*24,10,t,j,PAL)
  _ring(l,(255,180,46,170),x,y-2,39,8,t*.12,2)
 if f.state=='dash':tongue(l,x-d*9,y-5,-d,-.09,70,8,t,1,PAL)
 if m:
  from characters.jogo import spec
  _,k,_=spec(m.slot);tt=f.move_f
  if m.projectile and tt<m.projectile_frame:
   q=tt/max(1,m.projectile_frame);burst(l,x+d*22,y-53,8+q*14,tt,PAL);tongue(l,x,y-76,0,-1,18+q*35,7,tt,2,PAL)
  elif not m.projectile and m.startup<=tt<m.startup+m.active:
   tongue(l,x+d*22,y-(24 if k in ('kick','sweep','spin') else 52),d,-.15,43,9,tt,0,PAL)
 s.blit(l,(0,0))
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='jogo' or f.state!='attack' or not f.move:continue
  from characters.jogo import spec
  _,k,_=spec(f.move.slot);t=f.move_f
  if k not in ('domain','meteor','inferno'):continue
  a=round(220*max(0,min(1,t/12,(f.move.total-t)/17)));l=pygame.Surface(s.get_size(),pygame.SRCALPHA);l.fill((31,9,10,a));s.blit(l,(0,0))
  if k=='domain':
   l=pygame.Surface(s.get_size(),pygame.SRCALPHA);w,h=s.get_size();r=random.Random(45)
   for i in range(13):
    x=i*w/12;top=r.randrange(5,90);_poly(l,(61,31,30,a),[(x-40,h),(x-25,top+20),(x,top),(x+21,top+40),(x+50,h)]);_line(l,(205,66,15,a),(x,top+10),(x+8,GROUND_Y),3)
   for i in range(8):_ring(l,(255,85,11,a),w*.5,GROUND_Y,70+i*41,8+i*5,t*.1,2)
   s.blit(l,(0,0))
  break

def intro_fx(s,x,y,u):
 t=u*100;power=math.sin(math.pi*u)**.65
 if power<=0:return
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 for j in range(7):tongue(l,x+(j-3)*12,y,math.sin(j+t*.1)*.25,-1,(105+j%3*28)*power,15,t,j,PAL)
 for j in range(3):_ring(l,(255,151,34,190),x,y,35+j*22,6+j*4,t*.1,2)
 for j in range(9):
  q=((j*17+t*2)%91)/91;rock(l,x+math.sin(j*3)*60*q,y-math.sin(q*math.pi)*65*power,3+j%4,t+j)
 l.set_alpha(round(255*power));s.blit(l,(0,0))

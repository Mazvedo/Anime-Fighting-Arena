"""Non-graphic, layered arcade trails and energy effects for Ban."""
import math,pygame
from renders.sakura_render import line,poly,circle,ellipse
from renders.meliodas_render import arc,spark
WHITE=(255,249,248);RED=(240,33,62);PINK=(255,111,152);PURPLE=(168,49,230);LILAC=(228,149,255);GOLD=(255,181,49)

def ribbon(s,x,y,rx,ry,a,b,d,col,inner):
 pts=[]
 for i in range(25):
  q=i/24;ang=a+(b-a)*q;pts.append((x+d*rx*math.cos(ang),y+ry*math.sin(ang)))
 for i in range(24, -1,-1):
  q=i/24;ang=a+(b-a)*q;k=1-.28*math.sin(math.pi*q);pts.append((x+d*rx*k*math.cos(ang),y+ry*k*math.sin(ang)))
 poly(s,col,pts)
 for i in range(24):
  a0=a+(b-a)*i/24;a1=a+(b-a)*(i+1)/24
  line(s,inner,(x+d*rx*.94*math.cos(a0),y+ry*.94*math.sin(a0)),(x+d*rx*.94*math.cos(a1),y+ry*.94*math.sin(a1)),2)

def flare(s,x,y,r,t,col):
 for j in range(12):
  a=j*math.tau/12+t*.07;rr=r*(.7 if j%2 else 1.2);poly(s,col,[(x,y),(x+math.cos(a-.09)*rr,y+math.sin(a-.09)*rr),(x+math.cos(a)*rr*1.3,y+math.sin(a)*rr*1.3),(x+math.cos(a+.09)*rr,y+math.sin(a+.09)*rr)])
 circle(s,WHITE,x,y,r*.21)

def effect(s,k,x,y,w,h,t,d=1):
 f=max(.15,min(1,(t+2)/8));r=max(5,min(w,h)*.4*f);phase=t*.26
 if k in ('silver','scarlet','rise','lowarc','whirl','violetarc','downarc','redwave','finale','airrush'):
  col=PURPLE if k in ('violetarc','airrush','finale') else (184,214,240) if k in ('silver','rise','lowarc') else RED
  a=-1.55+(.5*math.sin(phase) if k not in ('whirl','finale','airrush') else phase)
  if k=='downarc':a=.1
  for j in range(2 if k not in ('whirl','finale','airrush') else 3):ribbon(s,x-d*j*6,y+j*4,w*.49*f-j*4,h*.46*f-j*3,a+j*.48,a+2.1+j*.48,d,col,WHITE)
  if k in ('finale','airrush'):flare(s,x+d*18,y,17+5*math.sin(phase),t,GOLD)
  spark(s,x,y,r,t,WHITE,9)
 elif k=='snatch':
  for i in range(5):
   pts=[(x+d*(-w*.48+j*w*.09),y+math.sin(j*.65+phase+i)*h*.22+(i-2)*5) for j in range(12)]
   pygame.draw.lines(s,RED,False,pts,4);pygame.draw.lines(s,PINK,False,pts,2)
  arc(s,x,y,w*.43,h*.37,phase,phase+4.5,WHITE,2);flare(s,x+d*w*.3,y,12,t,PINK)
 elif k=='violetbeam':
  for c,hh in ((PURPLE,h*.35),(LILAC,h*.19),(WHITE,h*.075)):
   poly(s,c,[(x-d*w*.49,y-hh),(x+d*w*.43,y-hh*.42),(x+d*w*.5,y),(x+d*w*.43,y+hh*.42),(x-d*w*.49,y+hh)])
  for i in range(3):flare(s,x+d*(w*.12+i*14),y+math.sin(phase+i)*8,9+i*3,t,LILAC)
 elif k=='pillar':
  for j,c in enumerate((PURPLE,LILAC,WHITE)):
   ww=w*(.45-j*.13)*f;poly(s,c,[(x-ww,y+h*.43),(x-ww*.5,y-h*.24),(x+ww*.3,y-h*.54),(x+ww*.5,y-h*.13),(x+ww,y+h*.43)])
  for i in range(4):ellipse(s,LILAC,x,y+h*.4-i*12,w*.43*f,7+i*2,2)
  spark(s,x,y,r*1.3,t,LILAC,22)
 elif k=='storm':
  for i in range(8):
   a=i*math.tau/8+phase*.4;xx=x+math.cos(a)*w*.4;yy=y+math.sin(a)*h*.36;circle(s,PURPLE,xx,yy,7);circle(s,LILAC,xx,yy,4);circle(s,WHITE,xx,yy,2)
  for i in range(3):ribbon(s,x,y,w*.4-i*7,h*.36-i*5,phase+i*2,phase+i*2+2.1,d,PURPLE,LILAC)
  if t%10<4:flare(s,x,y,r*.7,t,LILAC)
 elif k=='sunburst':
  flare(s,x,y,r,t,RED);flare(s,x,y,r*.66,t,GOLD);ellipse(s,PINK,x,y,r*1.3,r*.65,3);spark(s,x,y,r*1.3,t,GOLD,14)
 else:
  flare(s,x,y,12,t,GOLD);line(s,WHITE,(x-d*26,y-4),(x+d*12,y-2),2)

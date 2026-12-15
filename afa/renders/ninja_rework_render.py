"""Naruto/Sasuke procedural effects: spiraling chakra, clones and spectral summons."""
import math,pygame,random
from characters.ninja_rework import pose,spec
from renders.sakura_render import line,poly,circle,ellipse,dust,streak,shock
from settings import GROUND_Y
TAU=math.tau
BLUE=(60,153,255);GOLD=(255,163,24);PURPLE=(207,79,255)
def orb(s,x,y,r,t,kind='rasengan'):
 r=max(2,r);dark=kind in ('bijuu','indra');gold=kind=='goldarm';c=(255,155,21) if gold else (149,44,239) if dark else BLUE
 for q,a in ((1.18,48),(1.07,115),(1,205)):
  circle(s,(*c,a),x,y,r*q)
 circle(s,(25,10,42) if dark else (108,206,255),x,y,r*.91)
 circle(s,(10,7,22) if dark else (226,250,255),x,y,r*.46)
 for j in range(13):
  a=j*TAU/13+t*.17;pts=[]
  for i in range(22):
   v=i/21;ang=a+v*3.2;rr=r*(.10+.88*v);pts.append((x+math.cos(ang)*rr,y+math.sin(ang)*rr*.92))
  for i in range(1,len(pts)):line(s,(*c,220) if dark else (233,251,255,230),pts[i-1],pts[i],2 if i>9 else 1)
 for j in range(18):
  a=j*TAU/18-t*.11;rr=r*(1.05+.18*math.sin(j*3+t*.2));circle(s,(*c,230),x+math.cos(a)*rr,y+math.sin(a)*rr,1+j%3)
def bolt(s,x,y,r,t,c=BLUE,n=9):
 rng=random.Random(int(t//2)*991+34)
 for j in range(n):
  a=j*TAU/n+t*.07;pts=[(x,y)]
  for i in range(1,6):
   rr=r*i/5;da=a+rng.uniform(-.35,.35);pts.append((x+math.cos(da)*rr,y+math.sin(da)*rr))
  for p,q in zip(pts,pts[1:]):line(s,(*c,210),p,q,5);line(s,(232,250,255),p,q,2)
def flame(s,x,y,r,t,black=False):
 for j in range(22):
  a=j*2.399;rr=r*(.25+((j*17+t*2)%70)/100);px=x+math.cos(a)*rr;py=y+math.sin(a)*rr*.68;h=r*(.35+(j%5)*.09);w=r*.26
  col=(15,8,27,245) if black else (238,54+j%4*25,10,230)
  poly(s,col,[(px-w,py+h*.4),(px-w*.8,py-h*.15),(px+math.sin(t*.25+j)*w,py-h),(px+w*.45,py-h*.33),(px+w,py+h*.3)])
  if not black:poly(s,(255,192,48,240),[(px-w*.45,py+h*.25),(px,py-h*.5),(px+w*.4,py+h*.25)])
 if not black:circle(s,(255,240,146),x,y,r*.36)
def aura(s,x,y,r,t,c):
 for j in range(24):
  a=j*TAU/24;rr=r*(.7+.2*math.sin(t*.22+j));px=x+math.cos(a)*rr*.62;py=y+math.sin(a)*rr
  poly(s,(*c,105),[(px-7,py+11),(px+7,py+9),(px+math.sin(j+t*.11)*10,py-19-j%4*4)])
  circle(s,(*c,225),px,py,1+j%2)
def spectral(s,x,y,r,t,fox=False,d=1):
 c=GOLD if fox else PURPLE;dark=(154,74,8) if fox else (91,32,166);light=(255,237,138) if fox else (251,202,255)
 def P(a,b):return x+d*a*r,y+b*r
 def shape(pts,col):poly(s,col,[P(*p) for p in pts])
 aura(s,x,y,r*1.05,t,c)
 if fox:
  for j in range(9):
   a=-2.8+j*.37;pts=[P(-.36,.29)];
   for i in range(1,9):
    q=i/8;pts.append(P(-.4+math.cos(a+q*.45)*q*(1.1+j*.04),.26+math.sin(a+q*.45)*q+math.sin(t*.09+j+q*5)*.09))
   for i in range(1,len(pts)):line(s,(*dark,230),pts[i-1],pts[i],max(4,r*.18*(1-i/10)));line(s,(*c,235),pts[i-1],pts[i],max(2,r*.13*(1-i/10)))
  shape([(-.49,.43),(-.54,-.1),(-.34,-.49),(-.15,-.60),(-.18,-1.04),(.03,-.81),(.24,-.68),(.43,-1.03),(.48,-.48),(.79,-.22),(.59,-.01),(.28,.03),(.3,.45),(.51,.7),(.13,.77),(-.13,.45),(-.28,.77),(-.65,.75)],(*dark,240))
  shape([(-.43,.38),(-.37,-.22),(-.14,-.53),(-.13,-.9),(.06,-.67),(.25,-.6),(.4,-.88),(.42,-.4),(.70,-.20),(.52,-.07),(.20,-.03),(.2,.42),(.42,.65),(.16,.69),(-.15,.35),(-.32,.70),(-.57,.67)],(*c,245))
  shape([(.18,-.41),(.44,-.39),(.31,-.29)],light);line(s,(94,40,8),P(.34,-.12),P(.63,-.17),3)
 else:
  shape([(-.61,.72),(-.69,-.19),(-.49,-.49),(-.36,-.77),(0,-1.03),(.36,-.77),(.49,-.49),(.69,-.19),(.61,.72),(0,.9)],(*dark,200))
  shape([(-.51,-.39),(-.39,-.77),(0,-.95),(.39,-.77),(.51,-.39),(.22,-.16),(-.22,-.16)],(*c,230))
  shape([(-.31,-.55),(-.18,-.66),(0,-.54),(.18,-.66),(.31,-.55),(.16,-.23),(-.16,-.23)],(*dark,250))
  for side in (-1,1):
   shape([(side*.06,-.51),(side*.26,-.56),(side*.18,-.4),(side*.06,-.41)],light)
   shape([(side*.38,-.28),(side*.77,-.37),(side*.98,.10),(side*.76,.52),(side*.54,.28)],(*c,225))
   for j in range(4):line(s,light,P(side*.10,-.04+j*.15),P(side*.47,.05+j*.15),max(2,r*.04))
  for j in range(3):ellipse(s,(*c,230),x,y+r*(.28+j*.17),r*.43,r*.14,3)
def crescent(s,x,y,r,t,c=BLUE):
 for j in range(3):
  pts=[]
  for i in range(28):
   a=-1.25+i*.10+t*.12;pts.append((x+math.cos(a)*(r+j*7),y+math.sin(a)*(r+j*7)*.8))
  for a,b in zip(pts,pts[1:]):line(s,(*c,200),a,b,5-j);line(s,(245,251,255),a,b,2)
def clone(s,data,x,y,t,flip=False,alpha=235):
 import sprites
 p=pose(data.id,'combo_lp_1',.42+.13*math.sin(t*.21),data.moves['combo_lp_1']);cw=180;fr=sprites.render_pose(data.rig,p,canvas=(cw,sprites.CH),anchor=(cw//2,sprites.GY));fr=pygame.transform.flip(fr,True,False) if flip else fr;fr.set_alpha(alpha);s.blit(fr,(round(x-cw/2),round(y+40-sprites.GY)))
def effect(s,cid,k,x,y,w,h,t,d=1,data=None):
 r=min(w,h)*.43
 if k in ('rasengan','giant','shuriken','cinema','bijuu','indra'):
  orb(s,x,y,r,t,'bijuu' if k=='bijuu' else 'indra' if k=='indra' else 'rasengan')
  if k=='shuriken':
   for j in range(4):
    a=t*.18+j*TAU/4;poly(s,(228,250,255,230),[(x+math.cos(a-.23)*r*.55,y+math.sin(a-.23)*r*.55),(x+math.cos(a)*r*1.55,y+math.sin(a)*r*1.55),(x+math.cos(a+.55)*r*.85,y+math.sin(a+.55)*r*.85)])
  if k=='indra':bolt(s,x,y,r*1.25,t,PURPLE)
  if k=='cinema':
   for j in range(5):ellipse(s,(238,250,255,170),x,y,r*(1+j*.16),r*(.3+j*.12),2)
 elif k in ('fire','blackfire'):flame(s,x,y,r,t,k=='blackfire')
 elif k in ('chidori','electric','spear','kirin'):
  if k=='spear':poly(s,(140,208,255,230),[(x-d*w*.48,y-7),(x+d*w*.57,y),(x-d*w*.48,y+7)])
  if k=='kirin':line(s,(144,209,255), (x-22,y-r*2.3),(x,y),15)
  orb(s,x,y,r*.27,t);bolt(s,x,y,r*1.25,t,BLUE,12)
 elif k in ('susanoo','kurama'):spectral(s,x,y,r,t,k=='kurama',d);crescent(s,x,y,r*.8,t,GOLD if k=='kurama' else PURPLE)
 elif k=='arrow':poly(s,(215,102,255,235),[(x-d*r*1.3,y-8),(x+d*r*1.5,y),(x-d*r*1.3,y+8),(x-d*r*.8,y)]);line(s,(255,232,255),(x-d*r*1.3,y),(x+d*r*1.5,y),3);aura(s,x,y,r,t,PURPLE)
 elif k=='goldarm':poly(s,(255,169,30,230),[(x-d*w*.55,y-18),(x+d*w*.36,y-25),(x+d*w*.52,y-8),(x+d*w*.51,y+17),(x-d*w*.55,y+15)]);crescent(s,x,y,r*.8,t,GOLD)
 elif k=='pillar':
  for j in range(7):poly(s,(255,175+j*9,40,210),[(x-r*.7+j*r*.21,y+r*.8),(x-r*.55+j*r*.21,y-r*1.8-15*math.sin(t*.2+j)),(x-r*.32+j*r*.21,y+r*.8)])
  circle(s,(255,245,180),x,y,r*.4)
 elif k=='clone' and data is not None:
  for j in range(3):
   q=math.sin(t*.11+j*2.1);clone(s,data,x+(j-1)*r*.85,y-abs(q)*20,t+j*9,flip=(j==2),alpha=225)
  shock(s,x,y,r*.5,t)
 else:crescent(s,x,y,r,t)
def frame(data,slot,u):
 import sprites
 m=data.moves[slot];k=spec(data.id,slot)[1];p=pose(data.id,slot,u,m);cw=sprites.clip_canvas_width(data.rig);g=sprites.GY;t=u*m.total;rig=data.rig
 power=max(0,min(1,u*7,(1-u)*6));gold=k in ('goldarm','pillar','bijuu','kurama');big=k in ('kurama','bijuu','susanoo','indra')
 if data.id=='naruto' and gold and .10<u<.95:rig=dict(rig,bijuu_cloak=True,skin=(255,216,86),hair=(255,232,120),torso=(255,196,39),arm_up=(255,196,39),arm_lo=(255,196,39),leg_up=(255,196,39),leg_lo=(255,196,39))
 body=sprites.render_pose(rig,p,canvas=(cw,sprites.CH),anchor=(cw//2,g));out=pygame.Surface(body.get_size(),pygame.SRCALPHA);c=cw//2
 if big and .15<u<.94:spectral(out,c-12,g-104,105*max(.1,power),t,data.id=='naruto')
 if gold and power>.1:aura(out,c,g-42,48*power,t,GOLD)
 if k in ('dash','chidori','sword','liftblade','clone') and .12<u<.7:
  for j in range(3,0,-1):gh=body.copy();gh.set_alpha(32+j*8);out.blit(gh,(-j*14,0))
  streak(out,c,g-40,t,False,.75)
 out.blit(body,(0,0))
 if k in ('rasengan','giant','cinema','chidori','shuriken','indra') and .12<u<.7:
  j=sprites.skeleton(p);b=rig.get('scale',1);dy=g-sprites._extent(j)*b if p['ground'] else g-36;x,y=c+j['hf'][0]*b,dy+j['hf'][1]*b
  orb(out,x,y,(18 if k=='giant' else 12)*power,t,'indra' if k=='indra' else 'rasengan')
  if k=='chidori':bolt(out,x,y,27*power,t)
 if k in ('sword','liftblade') and .27<u<.75:crescent(out,c+24,g-45,40,t,(164,206,255))
 if k=='clone' and .15<u<.85:
  for i in (-1,1):clone(out,data,c+i*54,g-41,t+i*8,flip=i<0)
 if k=='cinema' and .12<u<.34:
  for i in range(3):clone(out,data,c-55-i*48,g-40,t+i*12)
 return out
def projectile(s,p,cam,t):
 if not p.data.name.startswith('ninja_video:'):return False
 _,cid,k,slot=p.data.name.split(':',3);l=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(l,cid,k,p.x-cam,p.y,*p.data.size,p.age,p.facing,p.owner.data);s.blit(l,(0,0));return True
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id != 'sasuke' or f.state!='attack' or not f.move:continue
  k=spec(f.data.id,f.move.slot)[1]
  if k not in ('cinema','indra','kurama','bijuu','susanoo','kirin'):continue
  w,h=s.get_size();t=f.move_f;l=pygame.Surface((w,h),pygame.SRCALPHA);c=GOLD if k in ('kurama','bijuu') else PURPLE if k=='susanoo' else BLUE;l.fill((8,12,30,155))
  for i in range(22):
   y=(i*31+int(t*2))%h;x=(i*149-int(t*11))%w;line(l,(*c,125),(x-210,y),(x+100,y),2+i%3)
  s.blit(l,(0,0));break

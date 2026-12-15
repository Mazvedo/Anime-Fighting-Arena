"""Golden lightning, steam, crystal facets and stylized Founding Titan cinematic."""
import math,pygame
from renders.sakura_render import line,poly,circle,ellipse
from characters.eren import spec
from settings import GROUND_Y
GOLD=(255,188,48);ORANGE=(205,101,25);WHITE=(255,251,219);ICE=(142,209,232);ICED=(55,110,148);BONE=(222,220,200);DARK=(51,49,50)
def bolt(s,x,y,t,dx,dy):
 pts=[(x+dx*i/9+math.sin(i*3.2+t*.43)*9*(i not in (0,9)),y+dy*i/9) for i in range(10)]
 for c,w in ((ORANGE,7),(GOLD,4),(WHITE,1)):pygame.draw.lines(s,c,False,[(round(a),round(b)) for a,b in pts],w)
def burst(s,x,y,r,t):
 for c,k in ((ORANGE,1),(GOLD,.77),(WHITE,.40)):
  pts=[]
  for j in range(24):
   a=j*math.tau/24+t*.06;rr=r*k*(1 if j%2==0 else .24);pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
  poly(s,c,pts)
def steam(s,x,y,w,h,t,n=14):
 for j in range(n):
  q=(j*.173+t*.017)%1;xx=x+math.sin(j*4.5+q*3)*w*.48;yy=y-h*q;r=5+q*15
  ellipse(s,(234,237,226,round(110*(1-q))),xx,yy,r,r*.48)
def rocks(s,x,y,w,t,n=11):
 for j in range(n):
  q=(t*.036+j*.117)%1;dx=(j-(n-1)/2)*w/n;xx=x+dx*(.6+q*.6);yy=y-(12+abs(math.sin(j*7))*58)*math.sin(q*math.pi);r=3+j%5
  poly(s,(91,65,48),[(xx-r,yy),(xx-r*.3,yy-r),(xx+r,yy-r*.3),(xx+r*.7,yy+r*.6)]);line(s,(173,133,86),(xx-r,yy),(xx-r*.3,yy-r),1)
def crystal(s,x,y,w,h,d):
 q=[(x-w*.5,y),(x-w*.35,y-h*.45),(x+d*w*.3,y-h),(x+w*.52,y-h*.23),(x+w*.35,y)]
 poly(s,ICED,q);poly(s,ICE,[q[0],q[1],q[2],(x,y-h*.24)]);poly(s,WHITE,[q[2],q[3],(x,y-h*.24)]);line(s,(228,252,255),q[2],q[0],1)
# Shared head bounds relative to the stationary ground anchor (world units).
FOUNDER_HEAD=(-23,-207,46,52)
FOUNDER_CANVAS=1000

def founder(s,x,y,t,span=380,h=360):
 # Frontal fantasy skeletal architecture, with a symmetrical central head.
 u=span/380; v=h/360; ink=(29,28,38); bone=(212,215,220); lit=(249,249,245); shadow=(111,119,133)
 def q(a,b):return (x+a*u,y+b*v)
 def P(pts,c):
  coords=[q(*p) for p in pts];poly(s,c,coords)
 def path(pts,w=10):
  pts=[tuple(round(k) for k in q(*p)) for p in pts]
  for col,n in ((ink,w+5),(shadow,w+1),(bone,w),(lit,max(2,w*.29))):
   pygame.draw.lines(s,col,False,pts,max(1,round(n*u)))
 # Long arches run beyond the top of the visible arena.
 for d in (-1,1):
  for j in range(5):
   root=22+j*15;end=178+j*65
   pts=[(d*(root+(end-root)*(i/40)**.68),-358+355*(i/40)**1.65) for i in range(41)]
   path(pts,8 if j<3 else 6)
  # Suspended symmetrical shoulders, arms and articulated hands.
  path([(0,-257),(52*d,-247),(126*d,-259),(135*d,-244),(133*d,-159)],11)
  path([(133*d,-159),(136*d,-130),(139*d,-100)],9)
  P([(d*128,-109),(d*145,-112),(d*153,-88),(d*145,-68),(d*130,-71),(d*121,-89)],ink)
  P([(d*129,-106),(d*143,-108),(d*149,-88),(d*143,-76),(d*132,-77),(d*125,-90)],bone)
  for j in range(4):
   xx=d*(129+j*5);path([(xx,-92),(xx+d*1,-75),(xx+d*2,-64+j*3)],2.7)
  for j in range(8):
   yy=-352+j*12;rr=65-j*3
   path([(0,yy),(d*rr*.42,yy+10),(d*rr*.82,yy+7),(d*rr,yy-8),(d*rr*.86,yy-23)],5)
  P([(d*34,-327),(d*56,-340),(d*67,-310),(d*57,-278),(d*42,-263),(d*30,-282)],ink)
  P([(d*38,-324),(d*53,-333),(d*61,-310),(d*53,-280),(d*43,-272),(d*35,-284)],bone)
 path([(0,-366),(0,-340),(0,-310),(0,-280),(0,-247),(0,-219),(0,-202)],11)
 for j in range(12):
  yy=-350+j*12;P([(-8,yy),(-11,yy+4),(-8,yy+9),(8,yy+9),(11,yy+4),(8,yy)],shadow);P([(-6,yy+1),(-8,yy+4),(7,yy+4),(7,yy+1)],lit)
 # Long dark hair, front-facing mask-like face; no anatomical injury detail.
 P([(-24,-203),(-15,-214),(0,-218),(15,-214),(24,-203),(24,-169),(21,-128),(28,-5),(15,-12),(10,0),(0,-9),(-10,0),(-17,-12),(-28,-5),(-22,-125),(-24,-169)],ink)
 P([(-22,-199),(-12,-207),(-7,-188),(-10,-126),(-16,-8),(-23,-14)],(42,40,43));P([(14,-207),(23,-196),(21,-147),(24,-10),(15,-17),(11,-134)],(49,46,48))
 for xx in (-18,-11,11,18):
  line(s,(62,58,61),q(xx,-157),q(xx*.9,-25),max(1,round(u)))
 # Pointed ears and central face correspond exactly to the head hurtbox.
 P([(-18,-195),(-31,-201),(-28,-189),(-18,-183),(18,-183),(28,-189),(31,-201),(18,-195)],ink)
 for d in (-1,1):P([(d*18,-194),(d*27,-197),(d*24,-190),(d*18,-186)],(174,148,132))
 P([(-20,-201),(-12,-207),(12,-207),(20,-201),(19,-180),(13,-165),(0,-157),(-13,-165),(-19,-180)],(177,151,136))
 P([(-19,-199),(-13,-203),(-9,-182),(-4,-159),(-13,-165),(-19,-180)],(112,91,84))
 P([(12,-203),(18,-198),(17,-181),(10,-165),(3,-160),(9,-185)],(221,193,166))
 for d in (-1,1):
  P([(d*3,-190),(d*16,-194),(d*14,-185),(d*6,-184)],ink);P([(d*5,-190),(d*13,-191),(d*11,-187),(d*6,-187)],(235,231,210));line(s,(75,111,89),q(d*9,-190),q(d*9,-187),max(1,round(2*u)))
 P([(-3,-187),(3,-187),(4,-176),(-3,-176)],(139,111,97));P([(-10,-173),(10,-173),(8,-165),(-8,-165)],ink);P([(-8,-172),(8,-172),(7,-168),(-7,-168)],(238,228,208))
 for j in range(-6,8,4):line(s,shadow,q(j,-172),q(j,-168),max(1,round(u)))
 P([(-22,-204),(-15,-215),(0,-218),(15,-215),(23,-204),(19,-180),(15,-191),(10,-203),(6,-187),(2,-207),(-3,-187),(-7,-202),(-12,-190),(-16,-181)],(34,32,35))
 for j in (-13,-5,4,12):line(s,(77,70,68),q(j*.6,-213),q(j,-197),max(1,round(u)))
def effect(s,k,x,y,w,h,t,d=1):
 floor=y+min(43,h*.32)
 if k=='spike':
  for i in range(5):crystal(s,x+(i-2)*w*.18,floor,25+i%2*8,h*(.35+.5*abs(math.sin(i*2+t*.06))),d)
  ellipse(s,ICE,x,floor,w*.43,7,2);steam(s,x,floor,w,h,t);rocks(s,x,floor,w,t)
 elif k=='founder':
  # Architecture remains centered above Eren in the backdrop; this is the actual attack area.
  for j in range(5):
   xx=x+(j-2)*w*.18;bolt(s,xx,floor-h,t+j,math.sin(j)*16,h)
  burst(s,x,floor-10,48+10*math.sin(t*.3),t);rocks(s,x,floor,w,t,18);steam(s,x,floor,w,h,t,18)
 elif k=='slam':
  ellipse(s,GOLD,x,floor,w*.46,12,3);ellipse(s,WHITE,x,floor,w*.37,5,2);rocks(s,x,floor,w,t);burst(s,x,floor-5,24+8*math.sin(t*.2),t)
 else:
  for j in range(3):bolt(s,x+(j-1)*w*.25,y-h*.40,t+j,math.sin(j+t*.2)*20,h*.8)
  burst(s,x,y,min(w,h)*(.32+.12*abs(math.sin(t*.3))),t);steam(s,x,floor,w,h,t,10)
def projectile(s,p,cam,t):
 if not p.data.name.startswith('eren_video:'):return False
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if p.data.name.startswith('eren_video:colossal:'):
  colossal(l,p.x-cam,p.y+p.data.size[1]/2,p.age,p.facing)
 else:effect(l,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing)
 s.blit(l,(0,0));return True
def backdrop(s,fighters,cam):
 for f in fighters:
  if f.data.id!='eren':continue
  l=pygame.Surface(s.get_size(),pygame.SRCALPHA);w,h=s.get_size();x=f.x-cam;y=GROUND_Y-f.alt
  if f.state=='eren_transform':l.fill((12,9,17,155));s.blit(l,(0,0))
  elif f.state=='attack' and f.move and spec(f.move.slot,f.data.rig.get('eren_form',0))[0]=='founder':
   t=f.move_f;l.fill((23,15,12,180 if t<105 else 85));s.blit(l,(0,0));l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
   if t<70:
    # Abstract golden cinematic panel, original art instead of video screenshots.
    for j in range(12):line(l,ORANGE,(0,h*.16+j*3),(w,h*.16+j*3),2);line(l,GOLD,(0,h*.83-j*3),(w,h*.83-j*3),1)
    for j in range(12):line(l,(98,68,45),(j*w/12,0),(j*w/12+25,h),2)
   elif t>=85:founder(l,x,y,t,span=260,h=245)
   s.blit(l,(0,0))
def fighter_fx(s,f,cam):
 if f.data.id!='eren':return
 x=f.x-cam;y=GROUND_Y-f.alt;l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 if f.state=='eren_transform':
  t=f.eren_transform_t;u=t/144
  if u<.55:
   q=math.sin(math.pi*min(1,u/.62));r=25+65*q
   for j in range(5):bolt(l,x+(j-2)*r*.25,y-160*q,t+j,math.sin(j)*18,160*q)
   burst(l,x,y-35,32+35*q,t);ellipse(l,GOLD,x,y-2,r,11,3)
  if .35<u<.82:
   rocks(l,x,y,160,t,18);steam(l,x,y,165,210,t,24)
  if .37<u<.49:
   l.fill((255,249,222,round(235*math.sin(math.pi*(u-.37)/.12))))
 elif f.state=='attack' and f.move:
  m=f.move;t=f.move_f;k=spec(m.slot,f.data.rig.get('eren_form',0))[0];form=f.data.rig.get('eren_form',0)
  if k=='founder' and 70<=t<85:l.fill((255,250,230,round(220*math.sin(math.pi*(t-70)/15))))
  elif m.projectile and t<m.startup:
   r=24+min(24,t);ellipse(l,GOLD,x,y-3,r,7,2);steam(l,x,y,90,135 if form else 85,t)
  elif not m.projectile and m.startup<=t<m.startup+m.active+3:
   burst(l,x+f.facing*(63 if form else 30),y-(58 if form else 45),22 if form else 13,t);steam(l,x,y,100,90,t,8)
 s.blit(l,(0,0))


def colossal(s,x,y,t,d):
 # Opaque stylized crimson fantasy armor. Articulated panels and cloth-like highlights.
 from eren_rumbling import COLOSSAL_SCALE
 z=COLOSSAL_SCALE; phase=t*.085; y-=z*1.8*(1-math.cos(phase*2))
 ink=(42,29,38); shadow=(86,37,43); red=(154,48,49); mid=(187,68,61); lit=(221,106,87); ivory=(231,210,177); cream=(250,232,198); beige=(149,116,101)
 def p(a,b):return x+d*a*z,y+b*z
 def P(q,c,edge=True):
  pts=[p(a,b) for a,b in q];poly(s,c,pts)
  if edge:pygame.draw.lines(s,ink,True,[(round(a),round(b)) for a,b in pts],max(1,round(1.5*z)))
 def L(a,b,c,w=1):line(s,c,p(*a),p(*b),max(1,round(w*z)))
 def panel(a,b,w0,w1,far=False):
  dx,dy=b[0]-a[0],b[1]-a[1];r=max(1,math.hypot(dx,dy));nx,ny=-dy/r,dx/r
  def Q(t,w):return (a[0]+dx*t+nx*w,a[1]+dy*t+ny*w)
  col=shadow if far else red; high=red if far else mid
  P([Q(0,-w0*.72),Q(.18,-w0),Q(.74,-w1),Q(1,-w1*.65),Q(1,w1*.65),Q(.68,w1),Q(.18,w0),Q(0,w0*.72)],col)
  P([Q(.08,-w0*.66),Q(.25,-w0*.86),Q(.84,-w1*.74),Q(.94,-w1*.12),Q(.22,-w0*.12)],high,False)
  L(Q(.23,-w0*.52),Q(.70,-w1*.37),red if far else lit,1.4)
  L(Q(.27,w0*.38),Q(.77,w1*.37),ink,.9)
  return Q
 def leg(j):
  a=phase+(0 if j==1 else math.pi); stride=math.sin(a); lift=max(0,math.cos(a)); hip=(j*10,-100); knee=(j*8+17*stride,-55-5*lift); foot=(j*8+29*stride,-6-13*lift)
  panel(hip,knee,13,11,j<0);panel(knee,foot,10,7,j<0)
  P([(knee[0]-8,knee[1]-4),(knee[0]+8,knee[1]-5),(knee[0]+6,knee[1]+5),(knee[0]-5,knee[1]+7)],beige if j<0 else ivory)
  L((knee[0]-5,knee[1]),(knee[0]+4,knee[1]+1),cream if j>0 else beige,1.4)
  P([(foot[0]-8,foot[1]-8),(foot[0]+7,foot[1]-8),(foot[0]+17,foot[1]-1),(foot[0]+15,foot[1]+5),(foot[0]-10,foot[1]+5)],shadow if j<0 else red)
  L((foot[0]-7,foot[1]-5),(foot[0]+8,foot[1]-5),ivory,2)
  L((foot[0]-8,foot[1]+3),(foot[0]+15,foot[1]+3),ink,2)
 def arm(j):
  swing=-math.sin(phase+(0 if j==1 else math.pi));a=(j*27,-185);b=(j*29+15*swing,-148);c=(j*28+24*swing,-113)
  panel(a,b,10,8,j<0);panel(b,c,8,5.5,j<0)
  P([(a[0]-9,a[1]-6),(a[0]+5,a[1]-11),(a[0]+13,a[1]-2),(a[0]+9,a[1]+9),(a[0]-8,a[1]+8)],shadow if j<0 else mid)
  L((a[0]-6,a[1]-5),(a[0]+7,a[1]-6),red if j<0 else lit,1.5)
  L((c[0]-4,c[1]-3),(c[0]+4,c[1]-3),ivory,2)
  P([(c[0]-5,c[1]),(c[0]+5,c[1]),(c[0]+8,c[1]+9),(c[0]+4,c[1]+14),(c[0]-5,c[1]+12)],shadow if j<0 else red)
  for i in (0,3):L((c[0]+i,c[1]+7),(c[0]+i+1,c[1]+12),ink,.9)
 # Distant limbs first, nearer arm last for a clear side-facing walk cycle.
 leg(-1);arm(-1);leg(1)
 P([(-34,-189),(-22,-201),(-10,-205),(10,-205),(23,-201),(34,-189),(27,-164),(22,-142),(18,-118),(20,-101),(0,-92),(-20,-101),(-18,-118),(-22,-142),(-27,-164)],red)
 # Layered chest plates, central emblem and flexible overlapping waist panels.
 for j in (-1,1):
  P([(j*3,-196),(j*18,-197),(j*30,-186),(j*24,-169),(j*6,-166)],mid)
  P([(j*5,-193),(j*18,-193),(j*25,-186),(j*18,-183),(j*5,-185)],lit,False)
  L((j*7,-171),(j*23,-174),shadow,2)
  for k in range(3):
   yy=-164+k*14;ww=22-k*2
   P([(j*2,yy),(j*ww,yy-3),(j*(ww-2),yy+6),(j*5,yy+10),(j*2,yy+8)],mid if k%2==0 else red)
   L((j*5,yy+1),(j*(ww-4),yy-1),lit,1.2)
  P([(j*4,-121),(j*17,-119),(j*18,-104),(j*8,-97)],shadow)
  L((j*7,-117),(j*12,-105),mid,2)
 P([(-3,-199),(3,-199),(5,-183),(3,-166),(0,-159),(-3,-166),(-5,-183)],ivory)
 P([(-12,-110),(12,-110),(16,-101),(0,-91),(-16,-101)],shadow)
 L((-12,-106),(0,-98),beige,1.7);L((0,-98),(12,-106),beige,1.7)
 # Solid helmet with a single visible eye slit; no injury or exposed anatomy.
 P([(-10,-204),(-12,-220),(-8,-232),(-1,-238),(8,-237),(14,-230),(16,-221),(14,-208),(6,-201),(-5,-201)],ivory)
 P([(-9,-227),(-3,-234),(4,-235),(2,-219),(-3,-207),(-9,-208)],beige,False)
 P([(2,-228),(13,-227),(14,-221),(8,-218),(2,-221)],ink)
 L((5,-223),(11,-224),cream,1.7)
 P([(4,-216),(15,-217),(13,-207),(7,-204),(2,-209)],shadow)
 L((6,-211),(12,-212),ivory,1.3);L((8,-208),(11,-208),beige,1)
 L((-5,-232),(3,-235),cream,1.2)
 arm(1)
 steam(s,x,y+5,105*z,95*z,t,9)

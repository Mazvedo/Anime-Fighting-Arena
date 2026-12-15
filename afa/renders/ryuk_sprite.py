"""Original, articulated supernatural companion. No external image assets."""
import math,pygame

def draw_ryuk(s,x,y,scale=1,phase=0,reach=0):
 ink=(12,16,25);base=(24,32,46);shade=(15,21,32);hi=(53,70,91);rim=(76,91,113);skin=(171,182,194);light=(214,219,222);hair=(22,35,61);hair_hi=(47,72,113);silver=(169,183,197)
 def T(p):return round(x+p[0]*scale),round(y+p[1]*scale)
 def P(q,c,edge=True):
  q=[T(p) for p in q];pygame.draw.polygon(s,c,q)
  if edge:pygame.draw.lines(s,ink,True,q,max(1,round(scale)))
 def L(a,b,c,w=1):pygame.draw.line(s,c,T(a),T(b),max(1,round(w*scale)))
 def C(p,r,c):pygame.draw.circle(s,c,T(p),max(1,round(r*scale)))
 def limb(a,b,ra,rb):
  dx,dy=b[0]-a[0],b[1]-a[1];m=max(1,math.hypot(dx,dy));nx,ny=-dy/m,dx/m
  q=[(a[0]+nx*ra,a[1]+ny*ra),(b[0]+nx*rb,b[1]+ny*rb),(b[0]-nx*rb,b[1]-ny*rb),(a[0]-nx*ra,a[1]-ny*ra)];P(q,base);P([q[0],q[1],b,a],shade,False);L(q[2],q[3],hi,.8)
 # Layered feather mantle. Tips bend individually as the companion moves.
 for d in (-1,1):
  for i in range(8):
   tip=(d*(24+i*2.0),2+i*4+math.sin(phase*.12+i)*2);root=(d*(6+i*.65),12+i*.5)
   P([root,(d*(19+i*1.5),tip[1]-9),tip,(d*(14+i*.8),tip[1]-2),(d*9,20+i*.5)],base)
   L((d*10,13+i*.6),(tip[0]*.88,tip[1]-3),hi if i%2 else rim,.8)
 # Long legs with angular tapered boots.
 for d in (-1,1):
  shift=math.sin(phase*.15+d)*2;hip=(d*6,48);knee=(d*12+shift,67);foot=(d*11+shift,89)
  limb(hip,knee,5.7,3.8);limb(knee,foot,3.5,2.3);P([(foot[0]-2,86),(foot[0]+3,86),(foot[0]+6,91),(foot[0]+1,93),(foot[0]-4,91)],shade)
 # Slender torso, belt and pointed skirt panels.
 P([(-15,14),(-9,10),(9,10),(16,16),(12,29),(6,35),(8,45),(11,49),(-10,49),(-7,40),(-10,31)],base)
 P([(-12,17),(-5,22),(1,30),(-4,38),(-6,44),(-9,31)],hi,False);P([(10,18),(13,24),(6,33),(3,42),(8,45),(6,35)],shade,False)
 P([(-10,46),(10,46),(12,54),(6,64),(3,54),(-2,66),(-6,54),(-11,61),(-13,51)],(45,43,45))
 for i in range(4):L((-9+i*6,49),(-11+i*6,57),(77,71,68),.7)
 L((-10,46),(11,49),(111,81,62),4);L((-9,45),(11,48),(171,132,96),1);C((0,47),3,silver);C((0,47),1.5,(83,95,110))
 for i in range(6):C((-10+i*3,49+math.sin(i/5*math.pi)*5),.9,silver)
 # Long sleeves, wrist ornaments and gloves.
 for d in (-1,1):
  shoulder=(d*13,17);elbow=(d*19+(14*reach if d==1 else 0),34-8*reach);hand=(d*18+(28*reach if d==1 else 0),54-19*reach)
  limb(shoulder,elbow,5.1,3.6);limb(elbow,hand,3.4,2.4);L((hand[0]-3,hand[1]-2),(hand[0]+3,hand[1]-1),silver,2)
  P([(hand[0]-3,hand[1]),(hand[0]+3,hand[1]),(hand[0]+5,hand[1]+6),(hand[0]+2,hand[1]+9),(hand[0]-3,hand[1]+7)],hi)
  for j in range(3):L((hand[0]-2+j*2,hand[1]+3),(hand[0]-1+j*2,hand[1]+7),shade,.7)
 # Neck overlaps head and collar, avoiding the earlier floating head.
 P([(-4,3),(5,3),(6,17),(-6,17)],(117,131,149));L((-2,6),(-1,13),skin,1.3)
 P([(-14,11),(-10,5),(-7,8),(-5,6),(-2,11),(1,9),(5,11),(8,6),(10,9),(13,6),(16,12),(10,18),(6,17),(2,21),(-3,19),(-6,21),(-10,17)],light)
 for i in range(6):L((-10+i*4,11),(-8+i*3,16),(139,151,167),.7)
 # Angular face and swept midnight-blue crown, amber eyes and restrained grin.
 P([(-8,-8),(-3,-12),(6,-11),(10,-5),(9,1),(7,7),(2,10),(-4,8),(-8,3)],skin)
 P([(-7,-7),(-4,-5),(-3,4),(2,8),(-3,7),(-7,2)],(115,128,145),False);P([(3,-8),(7,-7),(8,-2),(5,4),(2,5),(3,-1)],light,False)
 P([(-9,0),(-12,-11),(-9,-12),(-12,-20),(-6,-17),(-5,-27),(-1,-19),(2,-31),(5,-21),(8,-27),(9,-17),(13,-21),(11,-10),(8,-5),(5,-9),(2,-5),(-2,-10),(-5,-5)],hair)
 for a,b in [((-8,-12),(-5,-23)),((-4,-12),(1,-25)),((2,-11),(6,-23)),((7,-10),(10,-18))]:L(a,b,hair_hi,1.5)
 P([(-5,-2),(-1,-3),(1,-1),(-1,1),(-4,1)],(73,52,52),False);P([(3,-3),(8,-4),(8,0),(4,1)],(73,52,52),False);C((-2,-1),1.5,(242,133,48));C((6,-1),1.6,(255,161,54));C((6,-1),.55,ink);C((-2,-1),.55,ink)
 P([(-2,4),(1,5),(6,3),(5,7),(1,8),(-2,6)],ink);L((-1,5),(5,5),(216,218,209),1)

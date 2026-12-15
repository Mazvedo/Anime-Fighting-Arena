"""Arcade VFX for Shisui: fire, flicker, crimson illusion and emerald Susanoo."""
import math,random,pygame
from characters.shisui import (pose_at,style,KOTO_FLASH_START,KOTO_BEAM_FRAMES,
 KOTO_FINAL_FRAME,KOTO_END_FLASH,KOTO_TOTAL)
from renders.sakura_render import line,poly,circle,ellipse,energy,dust,shock,streak
from settings import GROUND_Y
TAU=math.tau

def arc(s,x,y,rx,ry,t,col=(142,213,255),d=1):
 a=t*.18;pts=[(x+d*math.cos(a+i*.13)*rx,y+math.sin(a+i*.13)*ry) for i in range(27)]
 for i in range(1,len(pts)):
  line(s,col,pts[i-1],pts[i],max(1,5-i/6));line(s,(250,253,255),pts[i-1],pts[i],max(1,2-i/18))

def susanoo(s,x,y,r,t):
 def P(a,b):return(x+a*r,y+b*r)
 def sh(pts,c):poly(s,c,[P(*p) for p in pts])
 for j in range(16):
  a=j*TAU/16;rr=r*(.7+.12*math.sin(t*.15+j));p=(x+math.cos(a)*rr,y+math.sin(a)*rr)
  poly(s,(33,172,67,135),[(p[0]-9,p[1]+13),(p[0]+8,p[1]+8),(p[0]+4,p[1]-18-7*math.sin(t*.3+j))])
 sh([(-.52,.64),(-.75,-.18),(-.47,-.56),(-.35,-.8),(0,-1.05),(.35,-.8),(.47,-.56),(.75,-.18),(.52,.64),(0,.8)],(20,99,46,155))
 sh([(-.38,-.1),(-.54,-.5),(-.23,-.73),(0,-.86),(.23,-.73),(.54,-.5),(.38,-.1),(0,.09)],(78,220,93,230))
 sh([(-.27,-.48),(-.17,-.64),(0,-.56),(.17,-.64),(.27,-.48),(.12,-.2),(-.12,-.2)],(26,112,56,240))
 for d in (-1,1):
  sh([(d*.04,-.46),(d*.25,-.51),(d*.19,-.38),(d*.04,-.35)],(238,255,180));sh([(d*.38,-.15),(d*.73,-.27),(d*.98,.14),(d*.72,.48),(d*.48,.30)],(81,228,101,230));line(s,(188,255,170),P(d*.42,-.12),P(d*.72,.04),3)
 for i in range(4):
  ellipse(s,(107,255,134,210),x,y+r*(.12+i*.13),r*(.40-i*.035),r*.13,3)
 for j in range(22):
  a=j*2.39;rr=r*(.4+((j*11+t*3)%60)/90);circle(s,(180,255,195,205),x+math.cos(a)*rr,y+math.sin(a)*rr,1+j%3)

def effect(s,k,x,y,w,h,t,d=1):
 r=min(w,h)*.45
 if k=='fire':
  for j in range(25):
   a=j*2.399;rr=r*(.18+((j*17+t*3)%70)/100);px=x+math.cos(a)*rr;py=y+math.sin(a)*rr
   circle(s,(227,53+j%4*22,14,220),px,py,max(3,r*(.17+j%3*.06)))
  circle(s,(255,174,36),x,y,r*.51);circle(s,(255,242,158),x-d*r*.12,y,r*.29)
  for i in range(9):line(s,(247,115,28),(x-d*r*.4,y+(i-4)*5),(x-d*(r+((i*11+t*5)%26)),y+(i-4)*7),2)
 elif k in ('green','susanoo'):
  susanoo(s,x,y,r*.95,t);arc(s,x,y,r*1.1,r*.67,t,(56,224,91),d);arc(s,x,y,r*.75,r*.52,t+8,(170,255,120),d)
 elif k in ('red','cinema'):
  circle(s,(181,16,28,160),x,y,r,0);ellipse(s,(255,47,55,230),x,y,r,r,3)
  for j in range(3):
   a=j*TAU/3+t*.06;px=x+math.cos(a)*r*.63;py=y+math.sin(a)*r*.63;circle(s,(41,8,14),px,py,r*.13)
  arc(s,x,y,r*.88,r*.66,t,(255,105,96),d)
 else:
  arc(s,x,y,r*1.1,r*.75,t,(152,193,241),d);arc(s,x,y,r*.8,r*.52,t+10,(203,231,255),d)
  if k=='after':streak(s,x,y,t,False,1.5)

def projectile(s,p,cam,t):
 if not p.data.name.startswith('shisui:'):return False
 l=pygame.Surface(s.get_size(),pygame.SRCALPHA);effect(l,p.data.name.split(':')[1],p.x-cam,p.y,*p.data.size,p.age,p.facing);s.blit(l,(0,0));return True

def frame(data,slot,u):
 import sprites
 m=data.moves[slot];p=pose_at(slot,u,m);cw=sprites.clip_canvas_width(data.rig);g=sprites.GY;k=style(slot);t=u*m.total
 body=sprites.render_pose(data.rig,p,canvas=(cw,sprites.CH),anchor=(cw//2,g));out=pygame.Surface(body.get_size(),pygame.SRCALPHA)
 if k in ('green','susanoo') and .15<u<.93:susanoo(out,cw//2,g-43,45*min(1,u*5,(1-u)*8),t)
 if k in ('rush','blink','after') and .13<u<.68:
  for j in range(3,0,-1):
   ghost=body.copy();ghost.set_alpha(35+15*(3-j));out.blit(ghost,(-j*13,0))
  streak(out,cw//2,g-40,t,False,.8)
 # During Kotoamatsukami Shisui vanishes into the illusion and only the stage/VFX remain.
 hidden=(k=='cinema' and .12<u<.94)
 if not hidden:
  out.blit(body,(0,0))
  if k=='cinema' and u<=.12:
   haze=body.copy();haze.set_alpha(90);out.blit(haze,(-10,0))
 if k in ('rush','blink','arc','rise','drop') and .31<u<.66:arc(out,cw//2+20,g-48,30,24,t)
 if k=='fire' and .13<u<.36:energy(out,cw//2+15,g-55,7,t)
 return out

def dash_frame(data,t,back=False):
 import sprites
 cw=sprites.clip_canvas_width(data.rig);g=sprites.GY
 poses=data.poses.get('idle') or [dict(ground=True)]
 pose=dict(poses[int(t/4)%len(poses)])
 pose.update(lean=(-10 if back else 18),hip=(0,2),arm_f=(82,84),arm_b=(-24,62),leg_f=(58,-20),leg_b=(-34,-15))
 body=sprites.render_pose(data.rig,pose,canvas=(cw,sprites.CH),anchor=(cw//2,g))
 out=pygame.Surface(body.get_size(),pygame.SRCALPHA)
 for j in range(4,0,-1):
  ghost=body.copy();ghost.set_alpha(22+18*(4-j));out.blit(ghost,((j*(10 if back else -12)),0))
 streak(out,cw//2,g-40,t,False,1.0)
 arc(out,cw//2+18,g-47,28,20,t,(152,193,241) if back else (203,231,255),-1 if back else 1)
 out.blit(body,(0,0))
 return out

def impact(s,x,y,age,life,heavy,direction,k,final=False):
 q=min(1,age/max(.001,life));r=(30 if heavy or final else 17)*(1-q*.5);l=pygame.Surface(s.get_size(),pygame.SRCALPHA)
 col=(76,245,100) if k in ('green','susanoo') else (255,87,50) if k in ('fire','red','cinema') else (151,208,255)
 for j in range(9):
  a=j*TAU/9+q;dx,dy=math.cos(a),math.sin(a);poly(l,col,[(x-dy*3,y+dx*3),(x+dx*r,y+dy*r),(x+dy*3,y-dx*3)])
 circle(l,(255,255,247),x,y,max(2,r*.25));ellipse(l,col,x,y,r*.9,r*.66,2);l.set_alpha(round(255*(1-q)));s.blit(l,(0,0))

def _draw_crimson_stage(l,w,h,u,move_f):
 # Opaque colors throughout: no pixels of the original arena can show through.
 for y in range(h):
  q=y/max(1,h-1); k=q**1.4
  pygame.draw.line(l,(round(250*(1-k)+65*k),round(19*(1-k)),round(5*(1-k)+6*k)),(0,y),(w-1,y))
 mx,my=round(w*.49),round(h*.12);mr=max(24,round(h*.19))
 circle(l,(45,2,5),mx,my,mr+1)
 circle(l,(83,7,8),mx,my,mr)
 rng=random.Random(45)
 for i in range(65):
  a=rng.random()*TAU;d=rng.random()**.5*mr*.78;r=rng.uniform(.04,.19)*mr
  v=rng.randrange(32,91)
  circle(l,(v,3+v//18,5),mx+math.cos(a)*d,my+math.sin(a)*d,r)
 # Low, scattered banks of dark red cloud, with irregular silhouettes.
 rng=random.Random(207)
 for row,yy,amt in ((0,.28,6),(1,.43,5),(2,.64,4)):
  for j in range(amt):
   cx=(j+.42)*w/amt+math.sin(j*2.1+row+u)*w*.035
   cy=h*(yy+rng.uniform(-.055,.055));rw=w*rng.uniform(.035,.09);rh=h*rng.uniform(.015,.035)
   for k in range(7):
    px=cx+(k-3)*rw*.25;py=cy+rng.uniform(-.4,.4)*rh
    ellipse(l,(max(24,93-row*20),4,5),px,py,rw*rng.uniform(.30,.66),rh*rng.uniform(.45,.95))
   ellipse(l,(max(20,65-row*15),2,4),cx,cy+rh*.1,rw*.72,rh*.58)
 ground_y=round(GROUND_Y*h/360)
 pygame.draw.rect(l,(24,4,5),(0,ground_y,w,h-ground_y))
 pygame.draw.rect(l,(241,81,55),(0,ground_y,w,max(3,round(h*.015))))
 # Animated flame tongues with a warm outer glow and pale core.
 for j in range(28):
  x=(j+.4)*w/28; base=ground_y+math.sin(j*1.8)*3
  a=move_f*.15+j*2.31;fh=h*(.035+.035*(.5+.5*math.sin(a))+.017*(j%3));fw=w*(.007+.003*(j%3));bend=math.sin(a*.8)*fw
  for size,col in ((1.0,(169,25,8)),(.78,(255,70,11)),(.52,(255,159,23)),(.28,(255,238,163))):
   r=fw*size;ht=fh*size;bx=x+bend*.25
   poly(l,col,[(bx-r,base),(bx-r*.85,base-ht*.38),(bx-r*.24,base-ht*.68),(bx+bend*size,base-ht),(bx+r*.37,base-ht*.55),(bx+r,base-ht*.2),(bx+r*.7,base)])
  for k in range(2):
   q=(move_f*.065+j*.17+k*.46)%1
   circle(l,(255,190,67),x+math.sin(a+k)*fw,base-fh*(.65+q*.8),max(1,round(w*.002*(1-q))))
 return ground_y


def _cinema(f):
 return f.data.id=='shisui' and f.state=='attack' and f.move and style(f.move.slot)=='cinema'

def hidden(f):
 return bool(_cinema(f) and f.move_f>=KOTO_FLASH_START)

def backdrop(s,fighters,cam):
 for f in fighters:
  if not hidden(f):continue
  w,h=s.get_size()
  # RGB surface: an entirely new stage, never a translucent overlay.
  sky=pygame.Surface((w,h))
  _draw_crimson_stage(sky,w,h,f.move_f/KOTO_TOTAL,f.move_f)
  s.blit(sky,(0,0));break

def _beam(s,top_x,bottom_x,ground_y,half_top,half_bottom,progress):
 # Straight, tapered light shafts. All edges stay straight throughout the animation.
 progress=max(0.,min(1.,progress)); y=-4+(ground_y+4)*progress
 x=top_x+(bottom_x-top_x)*progress; half=half_top+(half_bottom-half_top)*progress
 for spread,col in ((5,(255,104,65,125)),(2,(255,192,157,210)),(0,(255,250,244,255))):
  poly(s,col,[(top_x-half_top-spread,-4),(top_x+half_top+spread,-4),
              (x+half+spread,y),(x-half-spread,y)])

def cinema_foreground(s,match,cam):
 for f in match.fighters:
  if not hidden(f):continue
  t=f.move_f;w,h=s.get_size();ground_y=round(GROUND_Y*h/360)
  target=match.opponent(f);tx=target.x-cam
  # Use the actual projectile position after the fifth beam has spawned.
  p=next((p for p in match.projectiles if p.owner is f and p.data.name.startswith('shisui:cinema:') and not p.dead),None)
  if p is not None:tx=p.x-cam
  # Four persistent shafts diverge from the sky; the fifth is centered on the enemy.
  layer=pygame.Surface((w,h),pygame.SRCALPHA)
  for i,(start,offset) in enumerate(zip(KOTO_BEAM_FRAMES,(-.28,.28,-.16,.16))):
   if t>=start:
    _beam(layer,tx+offset*w*.38,tx+offset*w,ground_y,max(2,w*.010),max(4,w*.027),min(1,(t-start+1)/6))
  if t>=KOTO_FINAL_FRAME:
   _beam(layer,tx,tx,ground_y,max(4,w*.018),max(9,w*.083),min(1,(t-KOTO_FINAL_FRAME+5)/5))
  s.blit(layer,(0,0))
  # One sustained white transition at each end, with smooth fades, not repeated strobing.
  alpha=0
  if t<84: alpha=255 if t<80 else round(255*(84-t)/4)
  if t>=KOTO_END_FLASH:alpha=max(alpha,round(255*min(1,(t-KOTO_END_FLASH)/12)))
  if alpha:
   flash=pygame.Surface((w,h),pygame.SRCALPHA);flash.fill((255,255,255,alpha));s.blit(flash,(0,0))
  break

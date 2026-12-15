import pygame as pg
from characters import ROSTER,is_playable,load_character
import anime_vfx as v
from attacks import Projectile
from player import Fighter
from collections import Counter
s=pg.Surface((640,360))
count=0
kinds=Counter()
projs=0
for e in ROSTER:
 if not is_playable(e.id): continue
 d=load_character(e.id)
 count+=1
 f=Fighter(d,0); f.state="attack"; f.x=240; f.facing=1
 for k,m in d.moves.items():
  f.move=m
  kinds[v.resolve(d,m.name)[0]]+=1
  for t in (m.startup-1,m.startup):
   f.move_f=t
   v.fighter(s,f,0)
  if m.projectile:
   p=Projectile(f,m.projectile,280,240,-1)
   v.projectile(s,p,0)
   projs+=1
print(count,sum(kinds.values()),projs,kinds)

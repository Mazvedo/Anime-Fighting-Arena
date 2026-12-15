import unittest
from types import SimpleNamespace as NS
import pygame,sprites
from characters import load_character,playable_ids
from intro_profiles import PROFILES
from animation import fighter_frame
from renders.david_render import afterimages,projectile,fighter_fx,backdrop
from match import Match
from inputs import NEUTRAL
from settings import GROUND_Y
class Stage:width=1280
class DavidTests(unittest.TestCase):
 def setUp(self):self.c=load_character('david_martinez');self.s=pygame.Surface((640,360),pygame.SRCALPHA)
 def test_roster(self):
  self.assertIn(self.c.id,playable_ids());self.assertIn(self.c.id,PROFILES);self.assertEqual(len(self.c.moves),47);self.assertTrue(self.c.rig['david_sprite']);sprites.render_portrait(self.c)
 def test_attack_frames_and_effects(self):
  for d in (-1,1):
   for slot,m in self.c.moves.items():
    for t in (0,m.startup//2,m.startup,m.startup+m.active//2,m.total-1):
     f=NS(data=self.c,move=m,state='attack',move_f=t,facing=d,x=240,alt=0,vx=250,t=t,health=100,ki_charging=False)
     fighter_frame({},f);fighter_fx(self.s,f,0);backdrop(self.s,NS(fighters=[f]),0)
     if m.projectile:
      p=NS(data=m.projectile,x=260,y=210,age=t,facing=d);self.assertTrue(projectile(self.s,p,0,t/60))
 def test_trails(self):
  fr=sprites.render_pose(self.c.rig,sprites.character_idle_poses(self.c,1)[0]);f=NS(data=self.c,t=0,x=150,alt=0,state='ground',health=100)
  for d in (-1,1):
   f._david_trail=[]
   for t in range(0,24,3):
    f.t=t;f.x=300+d*t*5;f.alt=t*2;afterimages(self.s,f,fr,0,sprites.GY)
   self.assertGreater(len(f._david_trail),3);self.assertTrue(self.s.get_bounding_rect())
   f.state='hit';afterimages(self.s,f,fr,0,sprites.GY);self.assertFalse(f._david_trail);f.state='ground'
 def test_combat(self):
  for slot in ('lp','hv','sp','sk','ult','f_ult','hv_ult','cr_sp'):
   m=Match(load_character('david_martinez'),load_character('goku'),Stage());m._begin_fight();a,b=m.main_fighters;a.x=500;b.x=565;a.facing=1;b.facing=-1;a.energy=100;hp=b.health;a._start_move(a.data.moves[slot],m,False,b)
   for _ in range(a.move.total+95):m.step(NEUTRAL,NEUTRAL)
   self.assertLess(b.health,hp,slot)
if __name__=='__main__':unittest.main()

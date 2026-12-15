import unittest
import pygame
from characters import load_character
from match import Match
from team_match import TeamMatch
from subaru_assists import CAST, ENTRY, EXIT, advance, ACTORS
from renders.subaru_render import draw_assists, backdrop, projectile
from inputs import NEUTRAL
from settings import GROUND_Y, INTERNAL_W
class Stage: width=1280
class AssistTests(unittest.TestCase):
    def match(self):
        m=Match(load_character('subaru'),load_character('goku'),Stage());m._begin_fight();return m,*m.main_fighters
    def test_all_assist_phases(self):
        m,a,b=self.match();s=pygame.Surface((INTERNAL_W,360),pygame.SRCALPHA)
        n=0
        for slot,move in a.data.moves.items():
            if not move.projectile:continue
            for d in (-1,1):
                m.subaru_assists=[];m.projectiles=[];a.x=640;b.x=640+d*80;a.facing=d
                m.spawn_projectile(a,move.projectile);c=m.subaru_assists[0];self.assertFalse(m.projectiles)
                edge=-32 if d>0 else INTERNAL_W+32;cam=320
                self.assertEqual(c.position(cam,INTERNAL_W)[0],edge)
                for tick in range(CAST):
                    if tick in (0,9,18,22):draw_assists(s,m,cam);backdrop(s,m,cam)
                    if tick==9:self.assertLess(c.position(cam,INTERNAL_W)[1],GROUND_Y)
                    if tick==ENTRY:self.assertEqual(c.position(cam,INTERNAL_W)[1],GROUND_Y)
                    self.assertFalse(m.projectiles);advance(m)
                self.assertEqual(len(m.projectiles),1);self.assertTrue(c.cast)
                draw_assists(s,m,cam);projectile(s,m.projectiles[0],cam,0)
                # The sprite is not attached to the projectile; disappearance on hit cannot skip exit.
                m.projectiles.clear()
                while c.age<c.leave:advance(m)
                self.assertEqual(c.position(cam,INTERNAL_W)[2],-d)
                self.assertEqual(c.position(cam,INTERNAL_W)[1],GROUND_Y)
                for i in range(EXIT):
                    if i==EXIT//2:self.assertLess(c.position(cam,INTERNAL_W)[1],GROUND_Y);draw_assists(s,m,cam)
                    advance(m)
                self.assertFalse(m.subaru_assists);self.assertEqual(c.position(cam,INTERNAL_W)[0],edge)
                n+=1
        print('Sequências completas de assistências:',n)
        self.assertGreaterEqual(n,30)
    def test_team_and_reset(self):
        m=TeamMatch((('subaru','goku'),('vegeta','naruto')),Stage(),'teams_cpu_vs_cpu',99,2);m._begin_fight();a=m.main_fighters[0]
        m.spawn_projectile(a,a.data.moves['sp'].projectile)
        for _ in range(CAST):m.step(NEUTRAL,NEUTRAL,NEUTRAL,NEUTRAL)
        self.assertTrue(m.subaru_assists[0].cast);m.start_round();self.assertFalse(m.subaru_assists)
    def test_no_new_hit_after_ko(self):
        m,a,b=self.match();m.spawn_projectile(a,a.data.moves['sp'].projectile);advance(m,True)
        self.assertFalse(m.projectiles)
if __name__=='__main__':unittest.main()

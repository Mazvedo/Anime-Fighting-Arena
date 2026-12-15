"""Regression: all Subaru attacks, both directions, airborne poses, VFX and revive."""
import unittest
from unittest.mock import patch
import pygame
import sprites
from animation import fighter_frame
from characters import load_character
from match import Match
from inputs import NEUTRAL
from effects import Effects, draw_projectile
from attacks import Projectile
from renders import subaru_render
from combat import _apply
from settings import GROUND_Y

class Stage: width=1280

class SubaruRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=load_character('subaru')
        cls.opponent=load_character('goku')
        cls.clips=sprites.build_clips(cls.data)

    def match(self):
        m=Match(self.data,self.opponent,Stage());m._begin_fight()
        return m,*m.main_fighters

    def test_all_attacks(self):
        surf=pygame.Surface((800,450),pygame.SRCALPHA)
        for slot,move in self.data.moves.items():
            for facing in (1,-1):
                with self.subTest(slot=slot,facing=facing):
                    m,a,b=self.match();a.x=500;b.x=500+facing*55;a.facing=facing;b.facing=-facing;a.energy=100
                    if slot.startswith('air') or slot=='d_air_hv':
                        a.alt=65;a.state='jump';b.alt=65;b.state='jump'
                    a._start_move(move,m,False,b);fx=Effects();spawned=False
                    for t in range(move.total+10):
                        m.step(NEUTRAL,NEUTRAL)
                        fighter_frame(self.clips,a)
                        for p in m.projectiles:
                            draw_projectile(surf,p,0,t/60);fx.projectile_trail(p);spawned=True
                        for e in m.events:fx.handle(e,lambda s:(fighter_frame(self.clips,a),None))
                        m.events.clear();fx.update(1/60)
                    if move.projectile:self.assertTrue(spawned)
        self.assertFalse(subaru_render._reported)

    def test_all_projectile_frames(self):
        surf=pygame.Surface((800,450),pygame.SRCALPHA);m,a,b=self.match()
        for move in self.data.moves.values():
            if not move.projectile:continue
            p=Projectile(a,move.projectile,400,250,1)
            for facing in (1,-1):
                p.facing=facing
                for age in (0,1,5,17,32,65,move.projectile.lifetime-1):
                    p.age=age
                    self.assertTrue(subaru_render._projectile(surf,p,0,age/60))

    def test_vfx_fallback(self):
        surf=pygame.Surface((800,450),pygame.SRCALPHA);m,a,b=self.match()
        p=Projectile(a,self.data.moves['sp'].projectile,400,250,1)
        with patch.object(subaru_render,'_projectile',side_effect=ValueError('test SDL draw')):
            with self.assertLogs('renders.subaru_render',level='ERROR'):
                self.assertTrue(subaru_render.projectile(surf,p,0,0))
        self.assertFalse(p.dead);subaru_render._reported.clear()

    def test_revive(self):
        m,a,b=self.match();a.health=1
        with patch('random.random',return_value=.05):
            _apply(m,b,a,b.data.moves['lp'],(a.x,GROUND_Y-40),-1,None,False,True)
        self.assertEqual(a.health,a.data.max_health);self.assertTrue(a.subaru_revive_checked)
        self.assertEqual(a.subaru_revive_flash,45);self.assertFalse(a.dead)
        surf=pygame.Surface((800,450),pygame.SRCALPHA)
        subaru_render.fighter_fx(surf,a,0)
        a.health=1
        with patch('random.random',return_value=.05):
            _apply(m,b,a,b.data.moves['lp'],(a.x,GROUND_Y-40),-1,None,False,True)
        self.assertLessEqual(a.health,0)

if __name__=='__main__':unittest.main()

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

"""Gerenciador principal do jogo e loop Pygame."""
import pygame

import settings
from settings import INTERNAL_W, INTERNAL_H, user
from animation import SpriteBank
from menus import MainMenuScene
from gamepads import Gamepads
from sound_engine import SoundEngine
from controls import menu_action


class Game:
    def __init__(self):
        try:
            pygame.mixer.pre_init(44100, -16, 2, 512)
        except Exception:
            pass
        pygame.init()
        self.audio = SoundEngine()
        pygame.display.set_caption(f"Anime Fighting Arena - {settings.VERSION}")
        self.fullscreen = bool(user.get("fullscreen", False))
        flags = pygame.FULLSCREEN if self.fullscreen else 0
        self.screen = pygame.display.set_mode((INTERNAL_W * 2, INTERNAL_H * 2), flags)
        self.clock = pygame.time.Clock()
        self.sprites = SpriteBank()
        self.gamepads = Gamepads(user)
        self.scene = MainMenuScene(self)
        self.running = True

    def set_scene(self, scene):
        self.gamepads.clear()
        self.audio.stop_charge()
        self.scene = scene
        if scene.__class__.__name__ == 'ResultScene':
            self.audio.play('victory', .7)

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        user["fullscreen"] = self.fullscreen
        flags = pygame.FULLSCREEN if self.fullscreen else 0
        if self.fullscreen:
            info = pygame.display.Info()
            self.screen = pygame.display.set_mode((info.current_w, info.current_h), flags)
        else:
            self.screen = pygame.display.set_mode((INTERNAL_W * 2, INTERNAL_H * 2), flags)

    def quit(self):
        self.running = False

    def _dispatch(self, ev):
        old = self.scene
        if old is None:return
        fighting = old.__class__.__name__ == 'FightScene'
        paused = getattr(old, 'paused', False)
        action = menu_action(ev)
        if action and (not fighting or paused) and action[1] != 'skin':
            self.audio.menu(action[1])
        old.handle_event(ev)
        if fighting and paused != getattr(old, 'paused', False):
            self.audio.stop_charge()
            self.audio.play('pause', .6)

    def run(self):
        canvas = pygame.Surface((INTERNAL_W, INTERNAL_H))
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            self.audio.update(dt,self.scene)
            for ev in pygame.event.get():
                if ev.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                    self.gamepads.refresh()
                if ev.type == pygame.QUIT:
                    self.running = False
                    break
                if ev.type == pygame.KEYDOWN and ev.key == pygame.K_F11:
                    self.toggle_fullscreen()
                    continue
                if self.scene is not None:
                    self._dispatch(ev)
            if not self.running:
                break
            # Poll once per rendered frame; preserve edge taps until a simulation tick.
            for ev in self.gamepads.poll(dt):
                old = self.scene
                if old is not None: self._dispatch(ev)
                if old is not self.scene: break
            if self.scene is not None:
                self.scene.update(dt)
                self.scene.draw(canvas)
            sw, sh = self.screen.get_size()
            viewport = canvas.get_rect().fit(self.screen.get_rect())
            if viewport.size != (sw, sh):
                self.screen.fill((0, 0, 0))
            self.screen.blit(pygame.transform.scale(canvas, viewport.size), viewport)
            pygame.display.flip()
        pygame.quit()

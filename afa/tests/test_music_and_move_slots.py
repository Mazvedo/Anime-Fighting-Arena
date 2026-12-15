"""Regression for blank attack slots and the optional looping soundtrack."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import pygame
from animation import fighter_frame
from characters import load_character, playable_ids
from match import Match
from sound_engine import SoundEngine
import sound_engine
from settings import user
from test_sound_engine import Mixer

class Stage:width=1280

class Music:
    def __init__(self): self.loaded=None;self.loops=None;self.volume=0
    def load(self,p):self.loaded=p
    def play(self,loops):self.loops=loops
    def set_volume(self,v):self.volume=v

class Regression(unittest.TestCase):
    def test_slots_all_roster(self):
        for cid in playable_ids():
            for slot,m in load_character(cid).moves.items():
                self.assertEqual(m.slot,slot,(cid,slot))
    def test_render_hokage_attacks(self):
        for cid in ('tobirama','hiruzen'):
            m=Match(load_character(cid),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
            a.energy=100;a.x=600;b.x=655
            for slot,move in a.data.moves.items():
                a._start_move(move,m,False,b)
                for f in (0,move.startup,move.startup+move.active//2,move.total-1):
                    a.move_f=f
                    with self.subTest(cid=cid,slot=slot,frame=f):
                        self.assertGreater(fighter_frame({'idle':object()},a).get_width(),0)
    def test_music_loop_volume(self):
        fake=Mixer();fake.music=Music()
        old=user['music_volume'];old_effects=user['volume']
        try:
            with patch.object(sound_engine.pygame,'mixer',fake,create=True):
                user['music_volume']=.5;user['volume']=.7
                a=SoundEngine();self.assertTrue(a.music_ready);self.assertEqual(fake.music.loops,-1)
                self.assertTrue(fake.music.loaded.endswith('Confronto_Final.ogg'))
                a.update(1);menu=fake.music.volume
                fight=type('FightScene',(),{'paused':False})();a.update(1,fight);self.assertGreater(fake.music.volume,menu)
                battle=fake.music.volume;fight.paused=True;a.update(1,fight);self.assertLess(fake.music.volume,battle)
                user['music_volume']=0.;a.update(.01,fight);self.assertEqual(fake.music.volume,0)
                a.play('menu_confirm');self.assertTrue(any(ch.calls for ch in fake.channels))
        finally:user['music_volume']=old;user['volume']=old_effects
    def test_music_missing(self):
        fake=Mixer();fake.music=Music()
        with patch.object(fake.music,'load',side_effect=OSError('missing')),patch.object(sound_engine.pygame,'mixer',fake,create=True):
            a=SoundEngine();self.assertTrue(a.ready);self.assertFalse(a.music_ready);a.update(.016)

if __name__=='__main__':unittest.main()

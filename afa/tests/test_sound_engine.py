"""Audio routing and safe fallback; mixer double records calls without a sound device."""
import unittest,wave
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from sound_engine import SoundEngine,family,projectile_sound
import sound_engine as audio
from characters import load_character,playable_ids
from settings import user
from match import Match
from inputs import NEUTRAL

class Channel:
    def __init__(self):self.calls=[];self.busy=False
    def get_busy(self):return self.busy
    def play(self,s,**kw):self.calls.append((s,kw));self.busy=True
    def set_volume(self,*v):self.volume=v
    def fadeout(self,ms):self.busy=False
class Mixer:
    def __init__(self):self.channels=[Channel() for i in range(32)]
    def get_init(self):return (44100,-16,2)
    def set_num_channels(self,n):pass
    def set_reserved(self,n):pass
    def Sound(self,p):return Path(p).stem
    def Channel(self,i):return self.channels[i]
class Stage:width=1280

class AudioTests(unittest.TestCase):
    def setUp(self):
        self.fake=Mixer();self.patch=patch.object(audio.pygame,'mixer',self.fake,create=True);self.patch.start()
        self.original=user['volume'];user['volume']=.7;self.engine=SoundEngine()
    def tearDown(self):user['volume']=self.original;self.patch.stop()
    def played(self):return [v[0] for ch in self.fake.channels for v in ch.calls]
    def test_wav_files(self):
        self.assertEqual(len(self.engine.sounds),45)
        for f in Path(audio.__file__).with_name('sounds').glob('*.wav'):
            with wave.open(str(f)) as w:
                self.assertEqual((w.getframerate(),w.getsampwidth(),w.getnchannels()),(44100,2,1));self.assertGreater(w.getnframes(),0)
    def test_routes(self):
        for name,expected in [('Kamehameha','beam'),('Katon','fire'),('Chidori','electric'),('Rasengan','energy'),('Suiton','water'),('Kamui','teleport'),('Amaterasu','shadow'),('Doton','earth'),('Espada','slash'),('Expansão de domínio','domain')]:self.assertEqual(family(name),expected)
        for cid in playable_ids():
            c=load_character(cid)
            for m in c.moves.values():
                n=projectile_sound(m.projectile,cid) if m.projectile else family(m.name,cid=cid)
                self.assertIn(n,self.engine.sounds,(cid,m.name,n))
    def test_hits_and_mute(self):
        for i in range(3):self.engine.update(.05);self.engine.event(dict(type='sfx_hit',strength='medium',x=320))
        self.assertEqual(self.played(),['hit_medium_1','hit_medium_2','hit_medium_3']);user['volume']=0.;self.engine.update(.2);self.engine.menu('confirm');self.assertEqual(len(self.played()),3)
    def test_charge_stop(self):
        f=SimpleNamespace(side=0,ki_charging=True,health=100)
        self.engine.charge_update([f]);self.assertIn('charge_loop',self.played());self.assertTrue(self.fake.channels[0].busy)
        f.ki_charging=False;self.engine.charge_update([f]);self.assertFalse(self.fake.channels[0].busy)
        f.ki_charging=True;self.engine.charge_update([f]);self.engine.stop_charge();self.assertFalse(self.fake.channels[0].busy)
    def test_missing_device(self):
        with patch.object(self.fake,'get_init',side_effect=RuntimeError('no audio')):
            e=SoundEngine();self.assertFalse(e.ready);e.play('fire');e.charge_update([])
    def test_combat_events(self):
        m=Match(load_character('goku'),load_character('hidan'),Stage());m._begin_fight();a,b=m.fighters;a.x=600;b.x=630;a.facing=1;b.facing=-1
        a._start_move(a.data.moves['lp'],m,False,b)
        for i in range(60):m.step(NEUTRAL,NEUTRAL)
        self.assertTrue(any(e['type']=='sfx_attack' for e in m.events));self.assertTrue(any(e['type']=='sfx_hit' for e in m.events))
        for e in m.events:self.engine.update(.05);self.engine.event(e,m.camera_x)
        self.assertTrue(any(n.startswith('hit_') for n in self.played()))
if __name__=='__main__':unittest.main()

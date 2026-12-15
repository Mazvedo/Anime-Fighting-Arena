"""Original synthesized arcade effects and instrumental soundtrack. Optional mixer."""
from pathlib import Path
import unicodedata
import pygame
from settings import user, INTERNAL_W

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',str(s).lower()) if not unicodedata.combining(c))

# Ordered from distinctive powers to broad families. Names and projectile flags
# cover both old and new fighters; no changes to combat data or RNG.
FAMILIES=(
 ('domain',('tsukuyomi','time stop','time_stop','domain','dominio','the world','dimensao')),
 ('teleport',('kamui','hiraishin','teleport','sonido','shunpo','flash step','intangivel')),
 ('shadow',('amaterasu','inferno','sombra','shadow','black flame','chamas negras','kurohitsugi')),
 ('electric',('chidori','raiton','lightning','electric','thunder','raio','relampago','kirin','narukami','zenitsu','kaigaku')),
 ('ice',('ice','gelo','hyoton','freeze','frost','congel','rukia')),
 ('fire',('katon','fogo','fire','flame','chama','fuga','burn','incandescente')),
 ('water',('suiton','water','agua','tobirama:water','waterfall','tomioka','kisame:wave','kisame:shark','kisame:dragon','kisame:pillar','kisame:ocean','kisame:school','tubarao','cardume')),
 ('earth',('doton','mokuton','earth','wood','terra','rocha','pedra','chibaku','areia','sand','raizes','sism')),
 ('wind',('fuuton','futon','wind','vento','turbilhao','furacao')),
 ('explosion',('explos','bomba','bomb','deton','supernova','deidara:')),
 ('summon',('invocacao','summon','orochimaru:snakes','orochimaru:crawl','orochimaru:giant','orochimaru:gate','orochimaru:edo','katsuyu','enma','mahoraga','gedo','shikigami','corvos','crows')),
 ('beam',('kamehameha','makankosappo','beam','cero','galick','final flash','ray','feixe','rajada continua')),
 ('slash',('slash','corte','orochimaru:sword','foice','espada','sword','blade','katana','lamina','getsuga','scythe','samehada')),
 ('energy',('rasengan','chakra','ki blast','energia','energy','aura','orb','esfera','nen','hado','kido','purple','hollow')),
)
WEAPON_IDS={'zoro','ichigo','ichigo_tybw','rukia','byakuya','ulquiorra','aizen','aizen_tybw','hidan','polnareff','tanjiro','zenitsu','kaigaku','inosuke','tomioka','shinobu','rengoku','uzui','tokito','mitsuri','gyomei','sanemi','obanai','yoriichi','kokushibo','douma'}
FLAG_SOUNDS={'time_stop':'domain','gojo_domain':'domain','tsukuyomi_domain':'domain','sukuna_domain':'domain','amaterasu_flame':'shadow','electric_web':'electric','kirin_dragon':'electric','killua_bolt':'electric','killua_storm':'electric','todoroki_ice':'ice','todoroki_fire_barrage':'fire','fire_blast':'fire','sukuna_fuga':'fire','chibaku_tensei':'earth','slash_wave':'slash','kageyoshi_blades':'slash','shuriken':'slash'}
def family(name='',kind='',cid='',flags=()):
    for flag in flags:
        if flag in FLAG_SOUNDS:return FLAG_SOUNDS[flag]
    name=norm(name)
    for typ,words in FAMILIES:
        if any(w in name for w in words):return typ
    if 'beam' in kind:return 'beam'
    if kind:return 'energy'
    return 'slash' if cid in WEAPON_IDS else 'swing'

def projectile_sound(data,cid=''):
    return family(data.name,data.kind,cid,(flag for flag in FLAG_SOUNDS if getattr(data,flag,False)))

class SoundEngine:
    def __init__(self):
        self.ready=False;self.sounds={};self.last={};self.charge={};self.clock=0;self.variants={};self.cursor=0;self.music_ready=False;self.music_level=None
        try:
            if not pygame.mixer.get_init():pygame.mixer.init(frequency=44100,size=-16,channels=2,buffer=512)
            pygame.mixer.set_num_channels(32);pygame.mixer.set_reserved(4)
            for p in Path(__file__).with_name('sounds').glob('*.wav'):
                self.sounds[p.stem]=pygame.mixer.Sound(str(p))
            self.ready=True
        except Exception:
            # A missing audio device must not stop the game.
            self.ready=False
        if self.ready:
            try:
                pygame.mixer.music.load(str(Path(__file__).with_name("music") / "Confronto_Final.ogg"))
                pygame.mixer.music.set_volume(0.0)
                pygame.mixer.music.play(-1)
                self.music_ready=True
            except Exception:
                pass  # Effects still work if streaming is unavailable.
    def volume(self):return max(0.,min(1.,float(user.get('volume',.7))))
    def play(self,name,vol=1.,x=None,group=None,gap=0):
        if not self.ready or self.volume()<=0:return
        key=group or name
        if self.clock-self.last.get(key,-9999)<gap:return
        if name.startswith('hit_'):
            i=self.variants.get(name,0);self.variants[name]=(i+1)%3;name+=f'_{i+1}'
        snd=self.sounds.get(name)
        if snd is None:return
        try:
            # Keep the four charging channels reserved.
            self.cursor=(self.cursor+1)%28
            ch=pygame.mixer.Channel(4+self.cursor)
            if ch.get_busy():
                for j in range(28):
                    candidate=pygame.mixer.Channel(4+j)
                    if not candidate.get_busy():ch=candidate;break
                else:return
            pan=0 if x is None else max(-.65,min(.65,(x-INTERNAL_W/2)/(INTERNAL_W/2)*.65))
            v=self.volume()*vol*.85;ch.set_volume(v*(1-max(0,pan)),v*(1+min(0,pan)));ch.play(snd)
            self.last[key]=self.clock
        except Exception:pass
    def update(self,dt,scene=None):
        self.clock+=max(0,dt)*1000
        if not self.music_ready:return
        try:
            fighting=scene is not None and scene.__class__.__name__=='FightScene'
            gain=(.42 if getattr(scene,'paused',False) else .80) if fighting else .55
            target=max(0.,min(1.,float(user.get('music_volume',.45))))*gain
            # Independent music volume, with smooth changes between menus and combat.
            current=target if self.music_level is None else self.music_level
            self.music_level=current+(target-current)*min(1.,max(0.,dt)*8)
            if target==0.:self.music_level=0.
            pygame.mixer.music.set_volume(self.music_level)
        except Exception:self.music_ready=False
    def stop_charge(self):
        for side,ch in list(self.charge.items()):
            try:ch.fadeout(80)
            except Exception:pass
        self.charge.clear()
    def charge_update(self,fighters):
        if not self.ready:return
        active={f.side for f in fighters if getattr(f,'ki_charging',False) and f.health>0 and self.volume()>0 and f.side<4}
        try:
            for side in set(self.charge)-active:
                self.charge.pop(side).fadeout(90)
            for side in active:
                ch=self.charge.get(side)
                if ch is None or not ch.get_busy():
                    ch=pygame.mixer.Channel(side);self.charge[side]=ch
                    snd=self.sounds.get('charge_loop')
                    if snd:ch.play(snd,loops=-1,fade_ms=80)
                ch.set_volume(self.volume()*.24)
        except Exception:
            self.stop_charge()
    def menu(self,action):
        self.play({'up':'menu_move','down':'menu_move','left':'menu_move','right':'menu_move','confirm':'menu_confirm','back':'menu_back','skin':'menu_skin'}.get(action,'menu_move'),.66,gap=40)
    def event(self,ev,cam=0):
        t=ev.get('type');x=ev.get('x');x=None if x is None else x-cam
        if t in ('hit','sfx_hit'):
            strength=ev.get('strength','medium');strength=strength if strength in ('light','medium','heavy','ultimate') else 'medium'
            self.play('hit_'+strength,.72,x,group='impact',gap=34)
            if ev.get('melee') and family(ev.get('name',''),cid=ev.get('cid',''))=='slash':self.play('metal_hit',.33,x,gap=65)
        elif t=='block':self.play('block',.69,x,gap=45)
        elif t=='projectile':
            self.play(ev.get('sfx_family') or family(ev.get('sfx_name',''),ev.get('kind','ball'),ev.get('sfx_cid',''),flags=ev.get('sfx_flags',())),.78,x,gap=65)
        elif t=='sfx_attack':self.play(family(ev.get('name',''),cid=ev.get('cid','')), .49,x,gap=36)
        elif t in ('teleport','obito_phase','hit_purple_trail'):self.play('teleport',.70,x,gap=105)
        elif t=='super':self.play('super',.67,x,gap=220)
        elif t in ('ko','timeup','round_start','victory','nometer'):self.play(t,.85,x,gap=180)
        elif t=='land':self.play('land',.75 if ev.get('heavy') else .43,x,gap=65)
        elif t in ('throw','tech'):self.play('swing' if t=='throw' else 'block',.55,x,gap=60)
        elif t in ('clone_smoke','naruto_clone_burst','sage_clone_burst'):self.play('summon',.57,x,gap=100)
    def observe(self,f,before,cam):
        oldstate,oldwalk=before
        if f.state in ('dash','backdash') and f.state!=oldstate:self.play('dash',.61,f.x-cam,gap=90)
        elif f.state=='jump' and oldstate=='ground':self.play('jump',.50,f.x-cam,gap=90)
        elif f.state=='ground' and abs(f.vx)>35 and (oldwalk>f.walk_phase or oldwalk<.5<=f.walk_phase):self.play('step',.44,f.x-cam,group='step'+str(f.side),gap=100)

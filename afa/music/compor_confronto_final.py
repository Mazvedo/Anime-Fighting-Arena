import numpy as np, ctypes as C, math, wave
from scipy.signal import butter,sosfilt
from functools import lru_cache
from pathlib import Path
SR=44100; BPM=164; beat=60/BPM; bars=56; N=round(bars*4*beat*SR)
rng=np.random.default_rng(76142)
# Render percussion from the installed General MIDI soundfont, not from existing music.
f=C.CDLL('libfluidsynth.so.3')
def bind(name, restype, args):
    fn=getattr(f,name);fn.restype=restype;fn.argtypes=args;return fn
P=C.c_void_p; I=C.c_int
settings=bind('new_fluid_settings',P,[])();bind('fluid_settings_setnum',I,[P,C.c_char_p,C.c_double])(settings,b'synth.sample-rate',SR)
bind('fluid_settings_setnum',I,[P,C.c_char_p,C.c_double])(settings,b'synth.gain',0.8)
syn=bind('new_fluid_synth',P,[P])(settings)
sfid=bind('fluid_synth_sfload',I,[P,C.c_char_p,I])(syn,b'/usr/share/sounds/sf2/TimGM6mb.sf2',1)
sel=bind('fluid_synth_program_select',I,[P,I,I,I,I]);sel(syn,9,sfid,128,0)
on=bind('fluid_synth_noteon',I,[P,I,I,I]);off=bind('fluid_synth_noteoff',I,[P,I,I]);alloff=bind('fluid_synth_all_sounds_off',I,[P,I]);write=bind('fluid_synth_write_float',I,[P,I,P,I,I,P,I,I])
@lru_cache(None)
def drum(note,vel):
    alloff(syn,9);on(syn,9,note,vel); n=int(SR*(2.2 if note in (49,57,51,46) else .65)); a=np.zeros((n,2),np.float32);write(syn,n,a.ctypes.data,0,2,a.ctypes.data,1,2);off(syn,9,note);a[-600:]*=np.linspace(1,0,600)[:,None];return a
# Circular mixing preserves tails at the loop boundary.
mix=np.zeros((N,2),np.float32)
def add(a,t,g=1,pan=0):
    i=round(t*SR)%N; a=np.asarray(a,dtype=np.float32)
    if a.ndim==1:a=a[:,None]*np.array([math.sqrt((1-pan)/2),math.sqrt((1+pan)/2)],np.float32)
    else:a=a*np.array([min(1,1-pan),min(1,1+pan)],np.float32)
    a=a*g; l=min(len(a),N-i);mix[i:i+l]+=a[:l]
    if l<len(a):mix[:len(a)-l]+=a[l:]
def hz(n):return 440*2**((n-69)/12)
def filt(a,lo,hi):return sosfilt(butter(2,[lo,hi],btype='bandpass',fs=SR,output='sos'),a)
@lru_cache(None)
def guitar(root,steps,muted,side,variant):
    length=steps*beat/4; n=round((length+.045)*SR);t=np.arange(n)/SR; local=np.random.default_rng(root*10000+steps*100+side*17+variant);a=np.zeros(n)
    notes=[root,root+7,root+12] if not muted else [root,root+7]
    for j,note in enumerate(notes):
        freq=hz(note)*(1+side*.0018+local.uniform(-.0018,.0018)); tt=np.maximum(0,t-j*.0015); phase=2*np.pi*freq*tt
        string=np.zeros(n)
        for k in range(1,min(28,int(8500/freq))):
            amp=(1/k**.80)*abs(math.sin(k*1.11));string+=amp*np.sin(k*phase+local.uniform(-.25,.25))*np.exp(-tt*k*(2.6 if muted else .5))
        a+=string*(1 if j==0 else .57)*(t>=j*.0015)
    env=(1-np.exp(-t*850))*np.exp(-t*(12 if muted else 1.8));env*=np.clip((length+.025-t)/.035,0,1)
    a=a*env + .10*local.normal(size=n)*np.exp(-t*150)
    a=np.tanh(a*(4.0 if muted else 3.2));a=filt(a,85,4400);a=np.tanh(a*1.6);a=filt(a,95,3900);a*=np.clip((length+.035-t)/.025,0,1)
    return a.astype(np.float32)
@lru_cache(None)
def bass(root,steps):
    length=steps*beat/4;t=np.arange(round((length+.025)*SR))/SR;ph=2*np.pi*hz(root-12)*t
    a=np.sin(ph)+.40*np.sin(2*ph)+.24*np.sin(3*ph)+.15*np.sin(5*ph);env=(1-np.exp(-t*180))*np.exp(-t*2.5)*np.clip((length+.02-t)/.025,0,1)
    return (filt(np.tanh(a*1.5),36,1700)*env).astype(np.float32)
@lru_cache(None)
def lead(note,steps):
    length=steps*beat/4;t=np.arange(round((length+.12)*SR))/SR; ph=2*np.pi*hz(note)*t+.27*np.sin(2*np.pi*5.4*t)*(1-np.exp(-t*6));a=sum(np.sin(ph*k)/(k**.8) for k in range(1,10));a=np.tanh(a*2.2);a=filt(a,240,3500);env=(1-np.exp(-t*125))*np.exp(-t*1.7)*np.clip((length+.09-t)/.12,0,1);return (a*env).astype(np.float32)
# E minor / Phrygian-inflected original riffs. Entries are sixteenth-note offset, MIDI root, duration, palm mute.
A=[(0,40,2,1),(2,40,1,1),(3,40,1,1),(4,43,2,0),(6,40,2,1),(8,40,1,1),(9,40,1,1),(10,46,2,0),(12,45,2,0),(14,41,2,0)]
B=[(0,40,2,1),(2,40,2,1),(4,47,2,0),(6,40,1,1),(7,40,1,1),(8,43,2,0),(10,45,2,0),(12,41,3,0),(15,40,1,1)]
C1=[(0,40,3,0),(3,40,1,1),(4,40,2,1),(6,46,2,0),(8,45,3,0),(11,40,1,1),(12,43,2,0),(14,41,2,0)]
D=[(0,40,2,1),(2,40,1,1),(3,40,1,1),(4,43,2,0),(6,46,2,0),(8,45,2,0),(10,41,2,0),(12,40,2,0),(14,40,1,1)]
chorus=[40,48,43,46,40,45,41,47]
for b in range(bars):
    t0=b*4*beat
    sec='riff' if b<16 or 40<=b<48 else 'chorus' if 16<=b<24 or 48<=b else 'break' if 24<=b<32 else 'solo'
    if sec=='riff' or sec=='solo':pat=[A,B,C1,D][b%4]
    elif sec=='chorus':
        root=chorus[b%8];pat=[(0,root,5,0),(5,root,1,1),(6,root,2,1),(8,root,4,0),(12,root,2,1),(14,root,2,0)]
    else:
        root=[40,41,40,46,40,43,41,47][b%8];pat=[(0,root,3,0),(4,40,2,1),(7,40,1,1),(8,root,3,0),(12,40,2,1),(15,40,1,1)]
    for ix,(pos,note,dur,pm) in enumerate(pat):
        tm=t0+pos*beat/4
        for s in (-1,1):add(guitar(note,dur,pm,s,(b+ix)%3),tm+(0.005 if s>0 else 0),.26 if pm else .24,s*.82)
        add(bass(note,dur),tm,.19)
    # Drum kit: kick doubles, backbeat, alternate halftime breakdown, crashes on section changes.
    kicks=([0,2,3,6,8,10,11,14] if sec in ('riff','solo') else [0,3,6,8,10,14] if sec=='chorus' else [0,4,7,8,12,15]);
    for pos in kicks:add(drum(36,112 if pos%4==0 else 96),t0+pos*beat/4,.65)
    for pos in ([8] if sec=='break' else [4,12]):add(drum(38,115),t0+pos*beat/4,.64)
    for pos in range(0,16,2):add(drum(51 if sec=='chorus' else (46 if pos==14 else 42),88 if pos%4==0 else 69),t0+pos*beat/4,.34, .28)
    if b%4==0:add(drum(49,108),t0,.37,-.25)
    if b%8==7:
        for pos,n in [(12,45),(13,47),(14,48),(15,50)]:add(drum(n,106),t0+pos*beat/4,.52,(pos-13.5)*.22)
    if sec in ('chorus','solo'):
        motifs=[[(0,64,5),(6,67,2),(8,66,4),(12,64,3)],[(0,65,6),(8,62,4),(12,64,4)],[(0,67,4),(4,69,3),(8,70,4),(13,69,3)],[(0,65,4),(4,64,4),(9,62,3),(12,59,4)]]
        if sec=='solo':motifs=[[(0,76,2),(2,74,2),(4,72,3),(7,71,1),(8,70,4),(12,69,2),(14,67,2)],[(0,65,4),(4,67,2),(6,69,2),(8,70,2),(10,72,2),(12,74,4)],[(0,76,6),(6,77,2),(8,76,3),(11,74,1),(12,72,4)],[(0,71,4),(4,70,3),(8,67,3),(12,64,4)]]
        for pos,n,dur in motifs[b%4]:
            tm=t0+pos*beat/4;a=lead(n,dur);add(a,tm,.16 if sec=='chorus' else .20,.08);add(a,tm+beat*.75,.045,-.52);add(a,tm+beat*1.5,.026,.53)
# Gentle mastering with headroom for game effects.
for c in range(2):mix[:,c]=sosfilt(butter(2,34,btype='highpass',fs=SR,output='sos'),mix[:,c])
mix=np.tanh(mix*1.05);mix*=.90/max(.001,np.max(np.abs(mix)))
# Match the boundary to avoid an abrupt sample step, without a musical fade-out.
n=96;mid=(mix[0]+mix[-1])/2;mix[:n]=mix[:n]*np.linspace(0,1,n)[:,None]+mid*np.linspace(1,0,n)[:,None];mix[-n:]=mix[-n:]*np.linspace(1,0,n)[:,None]+mid*np.linspace(0,1,n)[:,None]
with wave.open('/tmp/arena_rock.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes())
print('duration',N/SR,'peak',np.max(np.abs(mix)),'rms',np.sqrt(np.mean(mix**2)))

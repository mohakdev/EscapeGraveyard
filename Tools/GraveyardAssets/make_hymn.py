"""The hymn over the credits and on the car's radio: "Eventide" (W. H. Monk, 1861) in Monk's own four-part harmony, played by recorded instruments.
Run: Blender -b -P make_hymn.py -- SOURCES OUTDIR   (Blender is only used for its Python and numpy)
SOURCES holds vsco/ (folders of VSCO 2 Community Edition, named as in its repository) and, as 44.1 kHz wav files, L_indicator (mono) and F_church
(stereo). They are not in the project. Sources and licences: Assets/Audio/CREDITS.txt
The notes are those of the first printing, "Hymns Ancient and Modern" (Novello, 1861), hymn 14. They are written here in E flat as printed and sound in D flat.
Hymn_Credits is cut to: one bar is 240/69 s, bar 0 is the indicator alone, verse 1 is bars 1-16, verse 2 bars 17-32. The credits' shots change on these bars, so the tempo never moves."""
import numpy as np, wave, sys, os, glob, re
SRC, OUT = sys.argv[sys.argv.index('--')+1:][:2]; SR = 44100; ONLY = os.environ.get('ONLY', ''); BEAT = 60/69; BAR = 4*BEAT; KEY = -2; r = np.random.default_rng(1861)
SCORE = dict(                           # note and length in beats, one bar between the lines
S='G4 2 G4 1 F4 1|Eb4 2 Bb4 2|C5 1 Bb4 1 Bb4 1 Ab4 1|G4 4|G4 2 Ab4 1 Bb4 1|C5 2 Bb4 2|Ab4 1 F4 1 G4 1 A4 1|Bb4 4|G4 2 G4 1 F4 1|Eb4 2 Bb4 2|Bb4 1 Ab4 1 Ab4 1 G4 1|F4 4|F4 2 G4 1 Ab4 1|G4 1 F4 1 Eb4 1 Ab4 1|G4 2 F4 2|Eb4 4',
A='Eb4 2 D4 1 D4 1|Eb4 2 Eb4 2|Eb4 1 D4 1 Eb4 1 F4 1|Eb4 4|Eb4 2 Eb4 1 Eb4 1|Eb4 2 Eb4 2|Eb4 1 F4 1 Eb4 1 Eb4 1|D4 4|Eb4 2 D4 1 D4 1|Eb4 2 Eb4 2|Eb4 1 Eb4 1 E4 1 E4 1|F4 4|D4 2 Eb4 1 D4 1|Eb4 1 D4 1 Eb4 1 F4 1|Eb4 2 D4 2|Eb4 4',
T='Bb3 2 Bb3 1 Ab3 1|G3 2 Eb3 2|Eb3 1 Bb3 1 Bb3 1 Bb3 1|Bb3 4|Bb3 2 Ab3 1 G3 1|Ab3 2 G3 2|C4 1 Bb3 1 Bb3 1 Eb3 1|F3 4|G3 1 Ab3 1 Bb3 1 Ab3 1|G3 2 Eb4 1 D4 1|C4 1 C4 1 C4 1 Bb3 1|Ab3 4|Bb3 2 Bb3 1 Bb3 1|Bb3 1 Ab3 1 G3 1 C4 1|Bb3 3 Ab3 1|G3 4',
B='Eb3 2 Bb2 1 Bb2 1|C3 2 G2 2|Ab2 1 Bb2 1 C3 1 D3 1|Eb3 4|Eb3 1 D3 1 C3 1 Bb2 1|Ab2 2 Eb3 2|F3 1 D3 1 Eb3 1 C3 1|Bb2 4|Eb3 2 Bb2 1 Bb2 1|C3 2 G2 2|Ab2 1.5 Bb2 .5 C3 1 C3 1|F3 4|Ab3 2 G3 1 F3 1|Eb3 1 Bb2 1 C3 1 Ab2 1|Bb2 2 Bb2 2|Eb3 4')
def midi(n): m = re.match(r'([A-G])(b|#)?(\d)', n); return 'C D EF G A B'.index(m[1])+(m[2] == '#')-(m[2] == 'b')+12*int(m[3])+12
def voice(v):                           # [beat, length, pitch as it sounds] for the sixteen bars
    o, t = [], 0
    for b in SCORE[v].split('|'):
        w = b.split(); assert sum(map(float, w[1::2])) == 4, b
        for n, l in zip(w[::2], w[1::2]): o.append([t, float(l), midi(n)+KEY]); t += float(l)
    return o
def read(p):                            # any 16 or 24 bit wav as (samples, 2)
    w = wave.open(p); c, b = w.getnchannels(), w.getsampwidth(); d = np.frombuffer(w.readframes(w.getnframes()), np.uint8).reshape(-1, b).astype(np.int32)
    x = sum(d[:, i] << 8*(i+4-b) for i in range(b)).astype(np.int32)/2.**31; x = x.reshape(-1, c); return np.repeat(x, 2, 1) if c == 1 else x[:, :2]
def filt(x, g): f = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(np.fft.rfft(x, axis=0)*(g(f)[:, None] if x.ndim > 1 else g(f)), len(x), axis=0)
def band(x, lo, hi): return filt(x, lambda f: 1/(1+(lo/np.maximum(f, 1e-3))**4)/(1+(f/hi)**4))
def shift(x, k): n = len(x); m = int(round(n/k)); X = np.fft.rfft(x, axis=0); h = m//2+1; X = X[:h] if h <= len(X) else np.pad(X, ((0, h-len(X)), (0, 0))); return np.fft.irfft(X, m, axis=0)*m/n      # k above 1: higher and shorter
def rms(x): return np.sqrt((x*x).mean())
def level(x, w=.01): n = int(w*SR); c = np.cumsum(np.pad((x*x).mean(1), (n, 0))); return np.sqrt(np.maximum(c[n:]-c[:-n], 0)/n)       # looks back only, so an attack is never found too early
def pitched(x, f0, a=.8, b=6):          # the recording's true pitch, close to f0: from its first harmonics
    s = x[int(a*SR):int(b*SR)].mean(1); s = s*np.hanning(len(s)); F = np.abs(np.fft.rfft(s, 1 << 20)); f = np.fft.rfftfreq(1 << 20, 1/SR); q, z = [], []
    for h in (1, 2, 3, 4): i = np.flatnonzero((f > h*f0*.98) & (f < h*f0*1.02)); j = i[np.argmax(F[i])]; q.append(f[j]/h); z.append(F[j]**2*h)
    return np.average(q, weights=z)
def harm(x, f0, a=1, b=8):              # level of each harmonic, in dB
    s = x[int(a*SR):int(b*SR)]; F = (np.abs(np.fft.rfft(s*np.hanning(len(s))[:, None], axis=0))**2).mean(1); f = np.fft.rfftfreq(len(s), 1/SR)
    return np.array([10*np.log10(F[(f > h*f0*.985) & (f < h*f0*1.015)].max()+1e-20) for h in range(1, 9)])
hz = lambda m: 440*2**((m-69)/12); V = SRC+'/vsco/'
# ---- the instruments. Each has its recordings by pitch; note() takes the nearest one and brings it to the exact pitch
NAMES = {n+o: 12*int(o)+12+i for o in '01234567' for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def folder(pat, up=0): return {NAMES[re.search(r'_([A-G]#?\d)_', os.path.basename(p))[1]]+up: p for p in sorted(glob.glob(V+pat)) if not p.endswith('v1_2.wav')}
MAN = {36+i: f'{V}Keys/Organ/Quiet/NT5_Man3Quiet_{122+i}_rr1.wav' for i in range(9, 40, 3)}       # the lowest three are hardly there on the recording
OPEN = {36+i: f'{V}Keys/Organ/Loud/Rode_Man3Open_{1+i:02d}.wav' for i in range(12, 46, 3)}
PED = {36+i: f'{V}Keys/Organ/Quiet/NT5_PedalQuiet_{64+i:03d}_rr1.wav' for i in (3, 6, 9, 15, 18, 21, 24)}; SUB = {k-12: MAN[k] for k in (45, 48, 54)}       # the pedal's 16 foot pipes: the same stopped flute, played an octave lower
PIANO = folder('Keys/Upright Nr1/UR1_*_mf_RR1.wav'); CELLO, CELLO2 = folder('Strings/Cello Section/susvib/*_v1_1.wav', 12), folder('Strings/Cello Section/susvib/*_v3_1.wav', 12)
VIOLA, VIOLA2 = folder('Strings/Viola Section/susvib/*_v1_1.wav', 12), folder('Strings/Viola Section/susvib/*_v2_1.wav', 12); VIOLIN, VIOLIN2 = folder('Strings/Violin Section/susVib/*_v1.wav', 12), folder('Strings/Violin Section/susVib/*_v2.wav', 12)
VOICING = dict(man=(0, -36, -13, -40, -30, -46, -46, -50), sub=(0, -36, -17, -40, -36, -50, -50, -50), pedal=(0, -7, -15, -24, -30, -30, -40, -44), open=(0, -4, -7, -8, -14, -15, -15, -20)); cache = {}
def pipe(kind, m):                      # one organ note: tuned, evened out, the wind noise between its harmonics turned down, 1 = its level over a bar
    S = dict(man=MAN, pedal=PED, open=OPEN, sub=SUB)[kind]; m -= 12*(kind == 'sub'); b = min(S, key=lambda k: abs(k-m)); x = read(S[b]); t = hz(m); x = shift(x, t/pitched(x, hz(b+12*(kind == 'sub'))))
    g = np.clip(np.array(VOICING[kind])-(lambda h: h-h.max())(harm(x, t)), -14, 14); y = filt(x, lambda q: 10**(np.interp(np.log2(np.maximum(q, 1)/t), np.log2(np.arange(1, 9)), g)/20)/(1+(q/7000)**4)*(1/(1+(t*.6/np.maximum(q, 1e-3))**6)))
    z = filt(y, lambda q: np.where(np.abs(q-np.round(q/t)*t) < np.maximum(7, .012*q), 1, .13)); k = np.clip((np.arange(len(y))/SR-.35)/.3, 0, 1)[:, None]; x = y*(1-k)+z*k          # the pipe's own attack stays as it is
    e = level(x); s = np.median(e[SR:5*SR]); on = np.argmax(e > s*.25); s = rms(x[on:on+int(BAR*SR)])*2**.5; on = np.argmax(e > s*.18); up = 2*SR+np.flatnonzero(e[2*SR:] > s*.5)[-1]; return x/s, on, up
def play(o, t, kind, m, l, g):          # an organ note of l seconds. When the key goes up, the recording's own end follows: the pipe closing and the room it stood in
    if (kind, m) not in cache: cache[kind, m] = pipe(kind, m)
    x, on, up = cache[kind, m]; a = max(0, on-int(.012*SR)); w = int(.03*SR); p = max(on+int(l*SR), a+2*w); s = x[p:p+w].mean(1); lag = int(2.2*SR/hz(m-12*(kind == 'sub')))
    c = [np.dot(s, x[up-w-d:up-d].mean(1)) for d in range(0, lag, 2)]; q = up-w-2*int(np.argmax(c)); k = np.linspace(0, 1, w)[:, None]; tail = x[q+w:q+w+int(1.6*SR)]; tail = tail*np.linspace(1, 0, len(tail))[:, None]
    y = np.concatenate([x[a:p], x[p:p+w]*(1-k)+x[q:q+w]*k, tail]); f = int(.012*SR); y[:f] *= np.linspace(0, 1, f)[:, None]; put(o, y*g, t-(on-a)/SR)        # so that a chord is heard on the beat
def put(o, x, t, g=1): i = int(round(t*SR)); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, len(o)-i)]; o[i:i+len(x)] += x*g
def note(o, t, S, m, l, g, soft=20000, fade=.2, at=.35, pre=.09, pan=0, wide=.7):       # a string or piano note: tuned, 1 = its loudest second, there at t, fading from t+l
    if (id(S), m, soft) not in cache:
        b = min(S, key=lambda k: abs(k-m)); x = read(S[b]); x = band(shift(x, hz(m)/pitched(x, hz(b), .15, 3)), max(30, hz(m)*.55), soft); e = level(x, .02); s = np.sort(e[:6*SR])[::-1][int(.6*SR)] if S is not PIANO else level(x, .3).max(); cache[id(S), m, soft] = x/s, np.argmax(e > s*at)
    x, on = cache[id(S), m, soft]; a = max(0, on-int(pre*SR)); n = int(l*SR)+on-a; f = int(fade*SR); y = x[a:a+n+f].copy(); f = min(f, len(y)-1); y[-f:] *= (np.cos(np.linspace(0, np.pi, f))*.5+.5)[:, None]
    i = max(1, min(on-a, int(pre*.8*SR))); y[:i] *= (np.sin(np.linspace(0, np.pi/2, i))**2)[:, None]; mid, side = y.mean(1), (y[:, 0]-y[:, 1])/2*wide; put(o, np.stack([(mid+side)*np.sqrt(1-pan), (mid-side)*np.sqrt(1+pan)], 1)*g, t-(on-a)/SR)
# ---- the playing
LIFT = .30                              # everybody breathes before the next line
def line_end(b, l): return (b+l) % 16 == 0
def held(ev, tie): # joins repeated notes inside a line, as a player's inner fingers do; otherwise repeated notes are struck again
    o = []
    for b, l, m in ev:
        if tie and o and o[-1][2] == m and b % 16: o[-1][1] += l
        else: o.append([b, l, m])
    return o
def organ(o, t0, gain, kinds, lines=range(4)):   # the four voices on the manual, the bass on the pedal. gain(beat) is the player's foot on the swell box
    keys = {}
    for v, tie, g in (('S', 0, 1), ('A', 1, .68), ('T', 1, .74), ('B', 0, .5)):
        ev = held(voice(v), tie)
        for i, (b, l, m) in enumerate(ev):
            if b//16 not in lines: continue
            again = i+1 < len(ev) and ev[i+1][2] == m; s = l*BEAT-(LIFT if line_end(b, l) and b+l < 64 else .085 if again else .01); L = keys.setdefault(m, []); hit = [k for k in L if k[0]-.01 < b*BEAT < k[0]+k[1]+.02]
            if hit: hit[0][1] = max(hit[0][1], b*BEAT+s-hit[0][0]); hit[0][2] = max(hit[0][2], g)                    # two voices on one key: one pipe
            else: L.append([b*BEAT, s, g])
            if v == 'B': play(o, t0+b*BEAT, 'pedal', m, s, .62*gain(b)); play(o, t0+b*BEAT, 'sub', m, s, .55*gain(b))
    for m, L in keys.items():
        for b, s, g in L:
            for k, a in kinds: play(o, t0+b+r.uniform(0, .002), k, m, s, g*a*gain(b/BEAT))
def strings(o, t0, v, S, S2, bars, gain, hard, pan, up=0, soft=6500):   # one section on one voice, bowing each note into the next. hard: how much of the louder recordings, 0 to 1
    ev = voice(v)
    for i, (b, l, m) in enumerate(ev):
        if not bars[0] <= b/4 < bars[1]: continue
        again = i+1 < len(ev) and ev[i+1][2] == m; s = l*BEAT-(LIFT*.8 if line_end(b, l) and b < 60 else .16 if again else -.03); f = .24 if not again else .14; h = hard(b)
        note(o, t0+b*BEAT, S, m+up, s, gain(b)*(1-h*.7), soft, f, .35, .10, pan); note(o, t0+b*BEAT, S2, m+up, s, gain(b)*(.25+h*.6), soft*(.45+.55*h), f, .5, .07, -pan*.3)
def curve(*p): x, y = zip(*p); return lambda b: 10**(np.interp(b, x, y)/20)      # beats of the verse and dB
def room(x, delay=.012):                # what a small church gives back
    h = read(SRC+'/F_church.wav')[:int(2.95*SR)]; h = h[np.argmax(np.abs(h).max(1)):].copy(); h[-SR//2:] *= np.linspace(1, 0, SR//2)[:, None]**2; h /= np.sqrt((h*h).sum(0).mean()); n = 1 << int(np.ceil(np.log2(len(x)+len(h)))); h = band(h, 90, 5200)
    H = np.fft.rfft(h, n, axis=0); f = np.fft.rfftfreq(n, 1/SR); c = 1000*2**(np.arange(-14, 12)/3); P = [np.sqrt((np.abs(H[(f > q/1.2) & (f < q*1.2)])**2).mean()) for q in c]; H *= np.interp(np.log(np.maximum(f, 1)), np.log(c), (np.max(P)/np.array(P))**.8*np.interp(c, [250, 1000, 4000], [1, .8, .3]))[:, None]*.16      # its own boom around 400 Hz taken out
    y = np.fft.irfft(np.fft.rfft(x, n, axis=0)*H, n, axis=0)[:len(x)]; d = int(delay*SR); y[d:] = y[:-d].copy(); y[:d] = 0; return y
def save(name, x, top):
    if ONLY and name not in ONLY.split(','): return
    x = x/np.abs(x).max()*top
    with wave.open(f'{OUT}/{name}.wav', 'wb') as w: w.setnchannels(x.ndim); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767+r.uniform(-.5, .5, x.shape)).round().astype('<i2').tobytes())
    print('music', name, round(len(x)/SR, 3), 's, rms', round(20*np.log10(rms(x)), 1))
# ---- Hymn_Credits
if not ONLY or 'Hymn_Credits' in ONLY:
    END = 32*BAR+8.7; V1, V2 = BAR, 17*BAR; bus = {k: np.zeros((int(END*SR), 2)) for k in ('organ', 'piano', 'cello', 'violas', 'violins')}; loud = lambda b: 32 <= b < 48     # the third line of verse 2 is the full one
    organ(bus['organ'], V1, curve((0, 0), (12, 1), (16, 0), (28, 1.5), (32, .5), (40, 2.5), (47, 1), (56, .5), (64, -1)), [('man', 1)])
    organ(bus['organ'], V2, curve((0, -6), (16, -5), (31, -3), (32, .5), (47, .5), (48, -2), (60, -3)), [('man', 1), ('open', .10)])
    p = curve((0, -1), (15, -.5), (16, 0), (31, .5), (32, 1.5), (47, 1.5), (48, -1), (59, -3.5), (60, -2))                         # the piano: plain chords, the tune on top; octaves in the third line
    for v, g in (('S', .62), ('A', .27), ('T', .30), ('B', .50)):
        for b, l, m in voice(v):
            roll = dict(S=0, A=.006, T=.004, B=.002)[v]*r.uniform(.6, 1.4); s = l*BEAT+.12; k = dict(fade=.35, at=.12, pre=.004, pan=-.22, wide=.9)
            if 48 <= b < 60 and v in 'AT' and b % 4: continue                                                       # it thins out towards the end
            note(bus['piano'], V2+b*BEAT+roll, PIANO, m, 9 if b == 60 else s, g*p(b), 3400 if loud(b) else 2300, **k)
            if loud(b) and v in 'SB': note(bus['piano'], V2+b*BEAT+roll+.003, PIANO, m+(12 if v == 'S' else -12), s, g*p(b)*(.42 if v == 'S' else .6), 3000, **k)
            if b == 60 and v == 'B': note(bus['piano'], V2+b*BEAT+.004, PIANO, m-12, 9, g*p(b)*.9, 1800, **k)
    strings(bus['cello'], V2, 'B', CELLO, CELLO2, (0, 16), curve((0, -3), (8, 0), (16, 0), (31, 2), (32, 5), (47, 5), (48, 1), (58, -1), (64, -2)), lambda b: .75 if loud(b) else .2, .28, 0, 4200)
    for v, d in (('T', 0), ('A', -1)): strings(bus['violas'], V2, v, VIOLA, VIOLA2, (4, 16), curve((16, -4+d), (24, 0+d), (31, 1+d), (32, 3.5+d), (47, 3.5+d), (48, -1+d), (64, -4+d)), lambda b: .7 if loud(b) else .15, .12)
    strings(bus['violins'], V2, 'S', VIOLIN, VIOLIN2, (4, 15), curve((16, -5), (28, 0), (31, 1), (32, 5), (47, 5), (48, -1), (59, -8)), lambda b: .75 if loud(b) else .15, -.30)
    strings(bus['violins'], V2, 'S', VIOLIN, VIOLIN2, (8, 12), curve((32, -2), (40, 0), (47, -1)), lambda b: .5, -.34, 12, 7500)
    MIX = dict(organ=(.95, .5), piano=(2.3, .5), cello=(1.2, .6), violas=(.85, .75), violins=(1.12, .75)); t = np.arange(len(bus['organ']))/SR                      # level of each, and how much of the church is on it
    hold = 10**(np.interp(t, [0, 32*BAR+1.5, 32*BAR+5.5, END-.7, END], [0, 0, -14, -46, -90])/20)[:, None]                                            # the last chord sinks away
    dry = sum(bus[k]*g for k, (g, w) in MIX.items())*hold; wet = room(sum(bus[k]*g*w for k, (g, w) in MIX.items())*hold); x = band(dry+wet, 28, 11000)*.1; x *= 10**(np.interp(t, [0, END-1.2, END-.05], [0, 0, -60])/20)[:, None]; x[-int(.05*SR):] = 0
    car = read(SRC+'/L_indicator.wav')[:, 0]; car = band(car, 260, 14000)                                       # the car's indicator: tick on the beat, tock on the half beat
    def click(a): s = car[int((a-.03)*SR):int((a+.13)*SR)].copy(); i = np.argmax(np.abs(s) > np.abs(s).max()*.3); s = s[max(0, i-int(.001*SR)):]; s[:40] *= np.linspace(0, 1, 40); s *= np.exp(-np.maximum(np.arange(len(s))/SR-.03, 0)*38); return s/np.abs(s).max()
    tick, tock = [click(a) for a in (1.536, 2.294, 3.050, 3.802, 4.550, 5.306, 6.060)], [click(a) for a in (1.094, 1.856, 2.612, 3.366, 4.116, 4.870)]; ind = np.zeros(len(x))
    for i in range(32*8+1): b = i/2; put(ind, (tick if i % 2 == 0 else tock)[int(r.integers(6))], b*BEAT-.001, (1 if i % 2 == 0 else .62)*10**(np.interp(b, [30, 34], [0, -8])/20))
    x += (ind*.42)[:, None]*np.array([1.06, .94]); save('Hymn_Credits', x, .89)
# ---- Hymn_Radio: verse 1 out of a small old car speaker
if not ONLY or 'Hymn_Radio' in ONLY:
    x = np.zeros((int((16*BAR+2.2)*SR), 2)); organ(x, .03, curve((0, 0), (64, 0)), [('man', 1), ('open', .34)]); x = (x+.45*room(x)).mean(1); n = len(x); t = np.arange(n)/SR
    w = lambda f, a: a*np.sin(2*np.pi*f*t+r.uniform(0, 6)); x = np.interp(t+w(.55, .0011)+w(1.7, .0003)+w(6.3, .00006), t, x)                                                       # flutter
    x = filt(x, lambda f: 1/(1+(270/np.maximum(f, 1))**6)/(1+(f/3300)**8)*(1+1.3*np.exp(-(np.log2(np.maximum(f, 1)/520)/.35)**2)+1.6*np.exp(-(np.log2(np.maximum(f, 1)/1900)/.30)**2)))
    fade = np.interp(t, [0, .004, n/SR-1.8, n/SR], [0, 1, 1, 0]); x = np.tanh(x/np.abs(x).max()*1.5)*.55*fade+band(r.normal(size=n), 500, 4200)*.0085*(1+.35*np.sin(2*np.pi*.23*t))
    k = r.integers(0, n, 90); c = np.zeros(n); c[k] = r.normal(size=90)*.5; x += band(c, 700, 4000)*.35; save('Hymn_Radio', filt(x, lambda f: 1/(1+(240/np.maximum(f, 1))**4)/(1+(f/3900)**8)), .85)

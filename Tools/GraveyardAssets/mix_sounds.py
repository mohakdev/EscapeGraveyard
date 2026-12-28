"""Sounds cut and layered from real recordings (sources and licences: Assets/Audio/CREDITS.txt).
Run: Blender -b -P mix_sounds.py -- SOURCES OUTDIR   (Blender is only used for its Python and numpy)
SOURCES holds the recordings as mono 44.1 kHz wav files under the names used in load() below. They are not in the project."""
import numpy as np, wave, sys, os
SRC, OUT = sys.argv[sys.argv.index('--')+1:][:2]; SR = 44100; ONLY = os.environ.get('ONLY', '')
def load(n): w = wave.open(f'{SRC}/{n}.wav'); return np.frombuffer(w.readframes(w.getnframes()), '<i2')/32768.
def cut(x, a, b, fi=.004, fo=.03):
    x = x[int(a*SR):int(b*SR)].copy(); i, o = int(fi*SR), int(fo*SR); x[:i] *= np.linspace(0, 1, i); x[-o:] *= np.linspace(1, 0, o)**2; return x
def pitch(x, k): return np.interp(np.arange(0, len(x)-1, k), np.arange(len(x)), x)     # k above 1: higher and shorter
def band(x, lo, hi): f = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(np.fft.rfft(x)/(1+(lo/np.maximum(f, 1e-3))**4)/(1+(f/hi)**4), len(x))
def peak(x): return x/np.abs(x).max()
def put(o, x, t, g=1): i = int(t*SR); x = x[:max(0, len(o)-i)]; o[i:i+len(x)] += x*g
def gate(x, floor):                     # push the room noise between breaths down
    n = int(.03*SR); e = np.sqrt(np.convolve(x*x, np.ones(n)/n, 'same')); return x*np.convolve(np.clip(e/floor, .15, 1)**1.5, np.ones(n)/n, 'same')
def loop(x, a, b, f=.25):               # a..b seconds, the end faded into what came just before the start
    i, j, n = int(a*SR), int(b*SR), int(f*SR); y = x[i:j].copy(); k = np.linspace(0, 1, n); y[-n:] = y[-n:]*np.sqrt(1-k)+x[i-n:i]*np.sqrt(k); return y
def save(name, x, level=.85):
    if ONLY and name not in ONLY.split(','): return
    x = peak(x)*level
    with wave.open(f'{OUT}/{name}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
    r = np.sqrt((x*x).mean()); print('sound', name, round(len(x)/SR, 2), 's, rms', round(20*np.log10(r), 1))
def quiet(x, near):                     # the quietest moment within half a second, for a clean loop point
    n = int(.08*SR); a = int((near-.5)*SR); return near-.5+np.argmin([np.sum(x[a+k:a+k+n]**2) for k in range(0, SR, 400)])*400/SR+.04
# Breathing: a man breathing slowly, and the same kind of man after hard exercise
x = band(load('b_2195'), 110, 9000); x = gate(x, .02); save('Breath_Heavy', loop(x, quiet(x, 6.5), quiet(x, 38)))
x = band(load('b_1103'), 110, 9500); x = gate(x, .012); save('Breath_Pant', loop(x, quiet(x, 2), quiet(x, 21.5)))
save('Breath_Gasp', band(cut(load('L_gasp'), .2, .8, .01, .1), 100, 12000))
x = band(load('b_1929'), 25, 900); save('Heartbeat', np.tanh(peak(loop(x, quiet(x, 4.5), quiet(x, 21)))*3), .95)      # driven a little, so small speakers can play it
# Spider_Scare: starts with the leap, lands at 0.16 s, bites at 0.50 and 0.85 s; the spider is gone at 1.16 s. Matches SpiderScare
o = np.zeros(int(3.2*SR)); H = .16; owl = load('b_1400')
put(o, pitch(cut(owl, 10.45, 11.9, .01, .3), 1.12), 0, .85); put(o, pitch(cut(owl, 5.2, 6.7, .01, .5), .58), .05, .55)
put(o, peak(cut(load('L_slasher'), 0, 2.5)), H-.01, 1.0); put(o, peak(cut(load('L_paranoia'), 0, 3, .001, 1)), H, .9)
put(o, peak(pitch(cut(load('L_orc'), .1, 2.2, .01, .5), 1.45)), H, .5)
for t, k in ((.50, 1.0), (.85, .9), (1.25, 1.15)): put(o, peak(pitch(load('L_grit'), k)), t, .65); put(o, peak(pitch(cut(load('L_dagger'), 1.05, 1.5), k)), t+.02, .45); put(o, pitch(cut(owl, 1.0, 1.5, .01, .15), 1.5), t, .4)
c = peak(load('L_alien')); [put(o, c, t, .28) for t in (.3, .9)]
x = np.tanh(peak(o)*2.4); a, b, f = int(1.12*SR), int(1.82*SR), int(.05*SR); k = np.linspace(0, 1, f)      # the third bite is cut out again: it went on too long
save('Spider_Scare', np.concatenate([x[:a], x[a:a+f]*(1-k)+x[b:b+f]*k, x[b+f:]]), .97)
# The front door: a big old key in a gate lock (the bolt goes over at about 1 s), and the key being picked up
save('Key_Turn', np.tanh(peak(cut(load('b_0378'), .25, 1.85, .01, .2))*4)); save('Key_Pickup', np.tanh(peak(cut(load('b_0445'), .10, .95, .005, .15))*3), .8)
# Shade_Crack: a neck breaking in three jerks, at 0, 0.28 and 0.46 s, with the bones grinding in between. The times match Apparition's jerks
r = np.random.default_rng(152); o = np.zeros(int(1.5*SR)); ice, stab, whip, axe, branch = (peak(load(n)) for n in ('L_icecrack', 'L_dagger', 'L_whip', 'L_axe', 'L_branch'))
def hit(x, a, b, n):                    # the loudest hit between a and b, from just before its peak, n seconds long
    n = min(n, b-a-.01); x = x[int(a*SR):int(b*SR)]; i = max(0, int(np.argmax(np.abs(x[:len(x)-int(n*SR)])))-int(.002*SR)); return cut(peak(x[i:i+int(n*SR)]), 0, n, .0005, n*.5)
def pop(t, k, g): put(o, peak(pitch(hit(ice, *(lambda a: (a, a+.35))(r.uniform(0, 1.7)), .035), k)), t, g)       # one small joint
for t, g, k in ((0, .55, 1.15), (.28, .7, 1.0), (.46, 1.25, .78)):
    put(o, peak(pitch(hit(whip, 0, len(whip)/SR, .05), k*.8)), t, g*.8); put(o, peak(pitch(hit(stab, *((1.05, 1.5) if g < 1 else (3.9, 4.4)), .16), k)), t+.003, g*.75); put(o, peak(pitch(hit(branch, 0, .3, .14), k*1.3)), t+.006, g*.55)
    for d in np.cumsum(r.uniform(.006, .02, 5 if g < 1 else 11)): pop(t+d, r.uniform(.7, 1.2)*k, g*r.uniform(.3, .65))
for t in np.arange(.07, .27, .034): pop(t, r.uniform(1.1, 1.6), r.uniform(.10, .22))
for t in np.arange(.33, .45, .020): pop(t, r.uniform(1.0, 1.5), r.uniform(.16, .30))
put(o, peak(pitch(hit(axe, 2.3, 3.2, .45), .82)), .462, .75); t = np.arange(len(o))/SR-.46; o += np.where(t > 0, np.sin(2*np.pi*(46*t+1.6*(1-np.exp(-t*18))))*np.exp(-np.maximum(t, 0)*11), 0)*.8      # flesh and weight under the last one
put(o, peak(band(cut(load('L_shovel'), 1.0, 1.8, .01, .5), 500, 12000)), .56, .22)       # and what still trickles afterwards
save('Shade_Crack', np.tanh(peak(o)*2.6), .97)
# Shade_Snuff: one low hit, as if everything were swallowed. For the moment the player sees somebody among the graves
save('Shade_Snuff', np.tanh(peak(cut(pitch(load('L_boom'), .8), 0, 1.5, .001, .9))*1.8), .95)

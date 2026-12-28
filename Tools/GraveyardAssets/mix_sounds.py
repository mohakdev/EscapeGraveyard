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
# ---- the rat in the chapel. Rat_Shriek is at the player's feet, Rat_Run and Rat_Dash are its claws, Rat_Scratch is in the wall, Coffin_Scratch is one slow stroke under the lid
rat, claws = load('F_rat'), load('F_claws'); o = np.zeros(int(1.5*SR)); put(o, peak(pitch(cut(rat, .26, 1.48, .002, .25), .93)), 0, 1); put(o, peak(pitch(cut(rat, .26, .70, .002, .15), .55)), 0, .55); put(o, peak(band(cut(load('L_grit'), 0, .4), 60, 900)), 0, .5)
save('Rat_Shriek', np.tanh(peak(o)*2.2), .97)
def paws(a, b, k): x = band(pitch(cut(claws, a, b, .005, .06), k), 500, 13000); return np.tanh(peak(x)*2.2)
save('Rat_Run', paws(2.2, 3.85, 1.4), .9); save('Rat_Dash', paws(6.93, 8.3, 1.75), .9)
o = np.zeros(int(2.1*SR)); card = load('F_card')
for t, a, b, k, g in ((0, 1.10, 1.32, 1.5, .6), (.17, 1.50, 1.72, 1.45, .8), (.34, 2.0, 2.27, 1.55, 1), (.85, 4.5, 4.72, 1.4, .75), (1.03, 5.05, 5.27, 1.5, .9), (1.20, 5.5, 5.82, 1.35, 1), (1.42, 6.7, 6.92, 1.5, .55)): put(o, peak(pitch(cut(card, a, b, .005, .05), k)), t, g)
save('Rat_Scratch', np.tanh(peak(band(o, 180, 2600))*1.8), .85)
o = np.zeros(int(2.6*SR)); put(o, peak(pitch(cut(load('F_drag'), 4.35, 5.08, .08, .15), .42)), 0, 1); nail = load('F_nails')
for t, a, g in ((.05, 8.93, .55), (.42, 9.53, .4), (.85, 10.72, .45), (1.2, 11.43, .35)): put(o, peak(pitch(cut(nail, a, a+.16, .01, .08), .5)), t, g)
save('Coffin_Scratch', np.tanh(peak(band(o, 110, 2100))*1.7), .85)
# Page_Tuck: a loose page sliding into the Handbook and coming to rest at about 0.6 s, which is HandbookScreen's Slide Time
save('Page_Tuck', band(cut(load('F_insert'), .95, 2.0, .05, .15), 120, 12500), .8)
# ---- the guard room. Door_Invite: the latch, a short creak (0.45 to 2.2 s), nothing, a long creak (2.55 to 5.5 s), and the door touching the wall. OpensByItself's curve on the scene follows these times
hinge, low = load('F_hinge'), load('F_hinge2'); o = np.zeros(int(6.3*SR)); latch = peak(load('L_latch')); slam = load('L_creak')
put(o, latch, .02, .5); put(o, peak(pitch(latch, .7)), .06, .3)
put(o, peak(pitch(cut(hinge, .62, 2.36, .02, .10), .96)), .45, .8); put(o, peak(pitch(cut(low, .62, 1.75, .05, .3), .62)), .47, .22)
put(o, peak(pitch(cut(hinge, 3.26, 6.06, .02, .12), .95)), 2.55, 1); put(o, peak(pitch(cut(low, 1.0, 3.6, .15, .3), .88)), 2.6, .26)
put(o, peak(band(cut(slam, 0, .9, .002, .6), 50, 900)), 5.48, .5)
save('Door_Invite', np.tanh(peak(band(o, 70, 9000))*1.5), .9)
# Cot_Grab: nails skitter on the boards, it has the ankle at 0.12 s, pulls at 0.58 s and lets go at 1.10 s. The times match GrabScare
o = np.zeros(int(2.4*SR)); H = .12; claws, nail = load('F_claws'), load('F_nails'); string = load('L_strriser'); i = np.argmax(np.convolve(np.abs(string), np.ones(4410)/4410, 'same'))/SR
put(o, peak(band(pitch(cut(claws, 6.93, 7.3, .001, .05), 1.9), 600, 13000)), 0, .5); put(o, peak(pitch(load('L_swing'), .8)), 0, .45)
put(o, peak(pitch(cut(string, i-1.0, min(i+.15, len(string)/SR), .001, .04), 1.12)), H, .85); put(o, peak(cut(pitch(load('L_paranoia'), .82), 0, 2.2, .001, 1.2)), H-.005, .8)
put(o, peak(pitch(cut(load('L_slasher'), 0, 1.6, .001, .6), .8)), H, .55); put(o, peak(cut(load('L_chef'), .30, 1.9, .001, 1.1)), H, .6)
put(o, peak(pitch(cut(load('L_orc'), .1, 1.6, .02, .25), 1.7)), H+.02, .35); put(o, peak(pitch(cut(load('L_orc'), .5, 1.3, .03, .2), .8)), H+.04, .45)
for t, k, g in ((H, 1, .8), (.58, .82, .9)): put(o, peak(pitch(load('L_grit'), k)), t, g); put(o, peak(pitch(load('L_splat'), k*.8)), t, .5)
put(o, peak(pitch(cut(load('L_bones'), .2, .8, .01, .2), 1.2)), .56, .5)
o[int(1.10*SR):] *= np.exp(-np.arange(len(o)-int(1.10*SR))/SR*9)       # it lets go: the music stops with it
put(o, peak(band(cut(load('F_drag'), 4.35, 4.90, .02, .10), 90, 4500)), 1.13, .45)
for t, a in ((1.13, 8.93), (1.24, 9.53), (1.33, 10.72), (1.45, 11.43)): put(o, peak(band(pitch(cut(nail, a, a+.13, .003, .05), .85), 350, 9000)), t, .32)
put(o, peak(band(cut(slam, 0, .5, .001, .35), 40, 500)), 1.66, .4)
save('Cot_Grab', np.tanh(peak(o)*2.5), .97)

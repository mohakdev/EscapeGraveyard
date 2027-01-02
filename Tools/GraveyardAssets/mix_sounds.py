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
    with wave.open(f'{OUT}/{name}.wav', 'wb') as w: w.setnchannels(x.ndim); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
    r = np.sqrt((x*x).mean()); print('sound', name, round(len(x)/SR, 2), 's, rms', round(20*np.log10(r), 1))
def quiet(x, near):                     # the quietest moment within half a second, for a clean loop point
    n = int(.08*SR); a = int((near-.5)*SR); return near-.5+np.argmin([np.sum(x[a+k:a+k+n]**2) for k in range(0, SR, 400)])*400/SR+.04
# ---- the ending: gate, car, road and credits (the hymn is made by make_hymn.py). The code of the last scene waits for the times named here, so they must stay.
# Every clip is a function that returns its samples and its level. ONLY=name,name makes just those and then needs just their recordings
CLIPS = {}; R = np.random.default_rng(1874)
def clip(f): CLIPS[f.__name__] = f; return f
def tone(x, lo, hi): return band(np.concatenate([x, np.zeros(SR//2)]), lo, hi)[:len(x)]         # band() for a single sound: without the padding its start would ring at its end
def new(s): return np.zeros(int(round(s*SR)))
def line(s, *p): t, v = zip(*p); return np.interp(np.arange(int(round(s*SR)))/SR, t, v)      # a value that moves: (seconds, value), ...
def shape(x, *p): t, v = zip(*p); return x*np.interp(np.arange(len(x))/SR, t, v)            # the same, laid on a sound
def hit(x, a, b, n, k=1, pre=.0008):    # the first real blow between a and b seconds: n seconds of it at speed k, starting on the blow
    y = np.abs(x[int(a*SR):int(b*SR)]); i = max(0, a+np.argmax(y > y.max()*.35)/SR-pre); m = min(n*k, len(x)/SR-i-.001); return peak(pitch(cut(x, i, i+m, .0005, min(.35, m*.45)), k))
def run(x, a, k): return np.interp(a*SR+np.cumsum(k)-k[0], np.arange(len(x)), x)             # plays on from a seconds at the changing speed k
def follow(x, notes, a, want):          # plays on from a seconds so that the engine's note, which runs through notes = (seconds, Hz), ..., comes out as want (Hz)
    p, q = np.zeros(len(want)), a; T, F = zip(*notes)
    for i in range(0, len(want), 64): k = want[i]/np.interp(q, T, F); n = len(p[i:i+64]); p[i:i+n] = q*SR+np.arange(n)*k; q += n*k/SR
    return np.interp(p, np.arange(len(x)), x)
def inside(x, hi=1400, air=.12):        # what the driver hears of it: the body holds the highs back and booms, the windows answer at once
    y = tone(x, 40, hi)+tone(x, hi, 7000)*air; y = y+.5*tone(y, 85, 210); o, w = y.copy(), tone(y, 200, 3000)
    for t, g in ((.0043, .3), (.0079, .2), (.0127, .12)): put(o, w, t, g)
    return o
def seam(x, a, b, f=.25):               # like loop(), but the end is moved a little so that both ends swing together
    n, i, j, w = int(f*SR), int(a*SR), int(b*SR), int(.05*SR); lo = tone(x[:j+w+n], 30, 600); s = lo[i-n:i]; d = range(j-w, min(j+w, len(lo)), 6); j = d[int(np.argmax([np.dot(s, lo[e-n:e])/np.sqrt(np.dot(lo[e-n:e], lo[e-n:e])+1e-9) for e in d]))]
    c = max(0, np.corrcoef(x[i-n:i], x[j-n:j])[0, 1]); k = np.linspace(0, 1, n); y = x[i:j].copy(); y[-n:] = (y[-n:]*(1-k)+x[i-n:i]*k)/np.sqrt(k*k+(1-k)**2+2*c*k*(1-k)); return y
def ring(o, x, t, g=1): i = (int(t*SR)+np.arange(len(x))) % len(o); np.add.at(o, i, x*g)      # put(), but what runs over the end of a loop goes on at its start
def speaker(x): f = np.maximum(np.fft.rfftfreq(len(x), 1/SR), 1); return np.fft.irfft(np.fft.rfft(x)/(1+(270/f)**6)/(1+(f/3300)**8)*(1+1.3*np.exp(-(np.log2(f/520)/.35)**2)+1.6*np.exp(-(np.log2(f/1900)/.30)**2)), len(x))      # the car radio's, as in make_hymn.py
@clip
def Chain_Snap():                       # it tightens, breaks at 0.35 s, and the links fall on stone
    c, l, o = load('F_chain'), load('F_links'), new(1.6)
    put(o, shape(peak(pitch(cut(load('F_chain2'), 1.02, 1.30, .02, .004), .8)), (0, .1), (.2, .35), (.35, 1)), 0, .34); put(o, shape(peak(pitch(cut(load('F_gate2'), 1.95, 2.18, .1, .004), .66)), (0, 0), (.35, 1)), 0, .30)
    put(o, hit(load('L_metalhit'), .05, .2, .5, 1.12), .35, 1); put(o, hit(load('L_demolisher'), 0, .3, .4, 1.45), .35, .75); put(o, hit(c, 54.55, 54.75, .25, .62), .352, .6)
    put(o, peak(pitch(cut(c, 54.62, 55.9, .001, .3), .8)), .52, .55); put(o, tone(hit(load('L_carton'), 0, .1, .2), 40, 500), .52, .45)
    for t, a, k, g in ((.60, 8.86, .66, .5), (.74, 3.80, .72, .36), (.86, 9.75, .62, .42), (1.0, 5.84, .7, .3), (1.13, 4.88, .75, .2), (1.24, 1.98, .8, .15), (1.33, 9.05, .8, .1)): put(o, hit(l, a, a+.12, .24, k), t, g)
    return shape(np.tanh(peak(o)*2.3), (0, 1), (1.4, 1), (1.598, 0)), .92
@clip
def Gate_Release():                     # a long deep creak of two iron leaves; they strike at 3.2 and 3.5 s
    g, h, o = load('F_gate'), load('F_gate2'), new(4.2)
    put(o, shape(peak(run(g, 3.55, line(3.2, (0, .58), (1.2, .74), (2.4, .90), (3.2, 1.0)))), (0, 0), (.22, .45), (1.5, .75), (2.9, 1), (3.18, .9), (3.198, 0)), 0, .50)
    put(o, peak(pitch(cut(g, 1.85, 3.5, .3, .25), .62)), .30, .34); put(o, shape(peak(run(h, .1, line(3.42, (0, .42), (3.42, .60)))), (0, 0), (.4, .5), (3.0, 1), (3.40, .8), (3.418, 0)), .08, .20)
    for t, a, k, v, n in ((3.2, .1, .95, .8, .30), (3.5, 3.4, .78, 1.1, .7)): put(o, hit(load('L_creepy'), a, a+.2, n, k), t, v); put(o, hit(load('F_gate3'), .33, .5, .8*n, k), t, .35*v); put(o, hit(load('L_metalboom'), 0, .1, n, 1.1*k), t, .22*v)
    return shape(np.tanh(peak(o)*1.9), (0, 1), (3.9, 1), (4.198, 0)), .92
@clip
def Run_Steps():                        # eight running steps on hard soles in exactly 2.5 s, one every 0.3125 s, the first at 0. A loop
    a, b, o = load('F_leather'), load('b_1319'), new(2.5)
    for i, (p, q) in enumerate(zip((.866, 1.764, 2.194, 2.638, 3.502, 11.274, 11.726, 21.118), (.544, 2.448, 3.986, 4.842, 6.328, 7.55, 8.328, 9.48))):
        s, k = new(.36), (1.0, .94)[i % 2]*R.uniform(.98, 1.02); put(s, hit(a, p-.02, p+.04, .16, k), 0, 1); put(s, hit(b, q-.02, q+.04, .30, .9*k), .002, .55); put(s, tone(hit(b, q-.02, q+.04, .30, .6*k), 45, 170), 0, .9); put(s, tone(hit(a, p-.02, p+.04, .12, 1.25*k), 900, 9000), R.uniform(.050, .064), .32)
        ring(o, shape(peak(s), (0, 1), (.2, 1), (.358, 0)), i*.3125+(R.uniform(-.002, .002) if i else 0), (1, .84)[i % 2]*R.uniform(.92, 1))
    return np.tanh(peak(o)*1.5), .85
@clip
def Car_Door_Open():                    # the catch gives at 0, and the hinge follows
    d, o = load('F_cardoor'), new(.9); put(o, hit(d, 7.16, 7.24, .16, .92), 0, 1); put(o, hit(load('F_truckdoor'), .97, 1.05, .30, .9), .012, .75); put(o, shape(peak(tone(run(d, 7.95, line(.76, (0, .80), (.5, .98), (.76, .7))), 180, 9000)), (0, 0), (.08, .5), (.55, 1), (.75, 0)), .12, .42)
    return np.tanh(peak(o)*1.6), .85
@clip
def Car_Door_Shut():                    # slammed at 0.05 s, heard from the seat: the thud, the loose window, and then it is quiet
    o = new(.8); put(o, hit(load('F_plymouth'), 1.26, 1.36, .7), .05, 1); put(o, tone(hit(load('b_0655'), 6.9, 7.05, .4), 28, 260), .05, .9); put(o, tone(hit(load('F_truckdoor'), .97, 1.05, .25, 1.2), 700, 6000), .115, .10)
    return shape(np.tanh(peak(o)*1.9), (0, 1), (.55, 1), (.798, 0)), .92
@clip
def Cover_Tear():                       # the cover under the wheel: the plastic cracks off until 0.5 s, then the wires hang and rattle
    p, q, s, w, o = load('F_plastic'), load('F_plastic3'), load('F_snap'), load('F_wires'), new(1.1)
    for t, x, a, n, k, g in ((.012, s, 1.30, .20, .75, .7), (.075, p, 1.82, .16, .7, .55), (.150, q, 12.33, .15, .62, .6), (.205, s, 5.83, .15, .8, .4), (.260, q, 12.64, .15, .7, .55), (.318, p, 7.63, .16, .66, .7), (.375, load('F_plastic2'), .20, .14, .6, 1), (.425, s, 6.47, .35, .72, .9), (.480, p, 6.68, .18, .62, .8)): put(o, hit(x, a, a+.05, n, k), t, g)
    put(o, tone(hit(load('L_carton'), .28, .36, .2, 1.5), 60, 700), .378, .5)
    for t, a, n, g in ((.53, 1.80, .55, .42), (.70, 4.22, .25, .30), (.86, 4.62, .20, .22)): put(o, hit(w, a, a+.06, n, .9), t, g)
    return shape(np.tanh(peak(o)*1.8), (0, 1), (.95, 1), (1.098, 0)), .88
@clip
def Wire_Spark():                       # two bare wires touch: the crack at 0, then it sizzles out
    z, w, o = load('b_0134'), load('b_0952'), new(.5); put(o, hit(z, 2.33, 2.40, .10), 0, 1); put(o, shape(hit(w, 2.80, 2.90, .46), (0, 1), (.1, .5), (.25, .17), (.46, .04)), .001, .8); put(o, hit(w, 5.33, 5.42, .12, 1.2), .17, .22); put(o, hit(z, 9.43, 9.47, .05, 1.3), .245, .16)
    return shape(np.tanh(peak(o)*1.8), (0, 1), (.38, 1), (.498, 0)), .88
def cranking(o, x, t0, turns, times, g):       # the starter's turns (each begins at a time of the recording) laid on the wanted times; the note drops with the speed, as it does on a dying battery
    for (a, b), (p, q) in zip(zip(turns, turns[1:]), zip(times, times[1:])): n = int((q-p)*SR); m = int(.02*SR); y = np.interp(np.linspace(a, b, n+m)*SR, np.arange(len(x)), x); y[:m] *= np.linspace(0, 1, m); y[-m:] *= np.linspace(1, 0, m); y *= np.interp(np.linspace(0, 1, len(y)), (0, .12, .45, .8, 1), (.75, 1, .62, .34, .7)); put(o, y, t0+p, np.interp(p, *zip(*g)))
@clip
def Starter_Fail_1():                   # three labouring turns, dying by 1.5 s
    x, o = tone(load('F_izh'), 45, 9000), new(1.9); cranking(o, x, .02, (.62, 1.09, 1.55, 2.03, 2.20), (0, .43, .91, 1.42, 1.50), ((0, 1), (.9, .9), (1.42, .35))); put(o, hit(x, .15, .25, .12), 0, .10); o = inside(o, 1700, .3)
    o = peak(o); put(o, hit(load('F_izhgear'), .34, .40, .16, 1.5), 1.47, .22); return shape(np.tanh(peak(o)*1.6), (0, 1), (1.48, 1), (1.62, .35), (1.898, 0)), .85
@clip
def Starter_Fail_2():                   # five turns, slower and darker; at 2.0 s it coughs as if it would catch; dead by 2.8 s
    x, o = tone(load('F_izh'), 40, 9000), new(3.2); cranking(o, x, .02, (.62, 1.09, 1.55, 2.03, 2.50, 2.96, 3.45), (0, .40, .83, 1.29, 1.77, 2.00, 2.30), ((0, 1), (2, .8))); put(o, hit(x, .15, .25, .12), 0, .10)
    for t, a, n, k, g in ((1.98, 13.50, .22, .80, .30), (2.00, 15.95, .20, .62, .55), (2.13, 12.93, .20, .8, .26), (2.27, 13.18, .25, .75, .18)): put(o, hit(x, a, a+.05, n, k, .004), t, g*.34*np.abs(x[int(16*SR):int(17*SR)]).max())
    cranking(o, x, .02, (3.45, 3.95, 4.10), (2.32, 2.66, 2.76), ((2.3, .6), (2.7, .3))); o = inside(o, 1150, .2)
    return shape(np.tanh(peak(o)*1.7), (0, 1), (2.70, 1), (2.82, .12), (3.198, 0)), .88
def izh(): return np.tanh(inside(tone(load('F_izh'), 38, 9000), 1500, .25)*2.2)       # the same old car running; both clips below come from this one track at one level, so the first runs into the second
@clip
def Engine_Catch():                     # two turns, it catches at 0.7 s, is revved from 1.0 to 1.8 s and falls back by 2.8 s into Engine_Idle
    x = izh(); a = run(x, 14.90, np.concatenate([np.full(int(.704*SR), 1.15), np.full(int(1.00*SR), 1.0)])); a[:int(.62*SR)] *= 1.9; b = x[int(20.42*SR):int((20.42+1.62)*SR)]; o = new(3.2); n = int(.10*SR); k = np.linspace(0, 1, n); i = len(o)-len(b)
    o[:i+n] = a[:i+n]; o[i:i+n] = o[i:i+n]*np.sqrt(1-k)+b[:n]*np.sqrt(k); o[i+n:] = b[n:]; o[:200] *= np.linspace(0, 1, 200); return o, .92
@clip
def Engine_Idle():                      # a loop: rough, a little uneven, from the driver's seat
    x = izh(); y = seam(x, 23.0, 29.2, .3); return y, .92*np.abs(y).max()/np.abs(Engine_Catch()[0]).max()
@clip
def Seat_Creak():                       # behind you, close and quiet: old springs and vinyl slowly take a weight
    s, o = tone(load('F_carseat'), 170, 6500), new(1.0); put(o, shape(peak(run(s, 32.72, line(.94, (0, .72), (.5, .86), (.94, .66)))), (0, 0), (.10, .25), (.48, 1), (.66, .8), (.93, 0)), .02, 1); put(o, shape(peak(tone(run(load('F_vinyl'), 13.3, line(.80, (0, .8), (.8, .6))), 350, 7000)), (0, 0), (.3, .6), (.5, 1), (.79, 0)), .14, .30)
    return o, .55
MG = tuple(zip(np.arange(98.5, 105.6, .5), (65.5, 68.6, 71.7, 74.4, 77.1, 79.9, 82.7, 85.3, 87.9, 90.4, 92.9, 95.2, 97.4, 99.7, 101.6)))        # the note of the engine on the recording, by the second: speeding up in one gear
MG2 = tuple(zip(np.arange(107, 118.6, .5), (74, 75.2, 76.2, 77.3, 78.3, 79.4, 80.4, 81.5, 82.6, 83.3, 84.1, 85, 85.5, 85.9, 85.7, 85.6, 85.5, 86, 86.8, 87.4, 87.8, 87.9, 87.8, 86.1)))
MG3 = tuple(zip(np.arange(169.5, 180.6, .5), (76.5, 76.5, 77.4, 78.3, 79.1, 80, 80.6, 81.4, 82.3, 83.3, 84.4, 85.8, 87.1, 88.5, 89.9, 90.9, 92.1, 93.2, 94.1, 94.9, 95.9, 96.6, 97.2)))
WHINE = ((5, 122), (5.25, 143), (5.5, 169.5), (5.75, 207), (6, 243), (6.25, 279), (6.5, 301.5), (6.75, 336.5), (7, 368.5), (7.25, 397), (7.5, 412), (7.75, 436), (8, 451), (8.25, 475), (8.5, 494), (8.75, 506), (9, 526), (9.25, 538), (9.5, 554), (9.75, 566), (10, 577), (10.25, 583), (10.5, 592), (10.75, 598), (10.9, 600))
def held(x, notes, a, b, hz, s, f=.2):         # s seconds at one steady note out of a..b, over and over
    n = int(sum(np.interp(q, *zip(*notes))/hz for q in np.arange(a, b, .01))*.01*SR); y = follow(x, notes, a, np.full(n, hz)); m = int(f*SR); k = np.linspace(0, 1, m); o = y.copy()
    while len(o) < int(s*SR)+m: o = np.concatenate([o[:-m], o[-m:]*np.sqrt(1-k)+y[:m]*np.sqrt(k), y[m:]])
    return o[:int(s*SR)]
@clip
def Engine_Reverse():                   # the gear goes in at 0, then flat out backwards: the whine and the revs climb until 3.5 s and stay, so it can be cut anywhere after 4.5 s
    o, m = new(6), int(.15*SR); k = np.linspace(0, 1, m)
    def both(x, notes, a, up, lo, hi, top): p = follow(x, notes, a, up); q = held(x, notes, lo, hi, top, 6-len(p)/SR+.16); return np.concatenate([p[:-m], p[-m:]*np.sqrt(1-k)+q[:m]*np.sqrt(k), q[m:]])[:int(6*SR)]
    w = both(load('b_0848'), WHINE, 5.3, line(3.6, (0, 150), (.4, 190), (2.2, 520), (3.5, 690), (3.6, 690)), 9.2, 10.85, 690); e = both(load('F_mg'), MG, 98.6, line(3.6, (0, 62), (.5, 88), (2.2, 140), (3.5, 163), (3.6, 163)), 103.0, 105.4, 163); s = line(6, (0, 0), (.10, 0), (.24, .5), (.8, .75), (3.5, 1), (6, 1))
    put(o, peak(tone(w, 260, 6500))*s[:len(w)], 0, .55); put(o, peak(inside(e, 1300, .3))*s[:len(e)], 0, .75); o = np.tanh(peak(o)*1.25)*.8
    put(o, hit(load('F_izhgear'), 9.45, 9.52, .30, .85), 0, .8); put(o, tone(hit(load('L_carton'), .28, .36, .3, .9), 35, 300), .07, .7); return shape(o, (0, 1), (5.99, 1), (5.999, 0)), .92
@clip
def Kerb_Jolt():                        # over a low kerb: the front wheels at 0, the back ones at 0.24 s, everything loose in the car
    t, c, o = load('F_taxi'), load('L_carton'), new(.6); z = tone(load('F_truckdoor'), 300, 6000)
    for s, a, g in ((0, 60.02, 1), (.24, 15.17, .8)): put(o, hit(t, a, a+.05, .32), s, g); put(o, tone(hit(c, .28, .36, .3, .8), 30, 260), s, .8*g); put(o, tone(hit(load('L_demolisher'), 0, .3, .3, .8), 60, 900), s+.004, .35*g); put(o, hit(z, .97, 1.05, .2, 1.1), s+.03, .12*g); put(o, hit(load('b_0361'), .39, .45, .12, .8), s+.055, .035*g)
    return shape(np.tanh(peak(o)*2.2), (0, 1), (.48, 1), (.598, 0)), .92
@clip
def Tyre_Turn():                        # the wheel is thrown over: the car swings round on its tyres and stops with a lurch
    m, o = load('F_maxima'), new(1.6); x = run(m, 6.10, line(1.35, (0, 1.12), (.5, 1.0), (1.35, .86))); put(o, shape(peak(tone(inside(x, 2600, .5), 60, 6500)), (0, 0), (.015, .9), (.4, 1), (1.05, .8), (1.34, 0)), 0, .8)
    put(o, shape(peak(tone(run(load('F_taxi'), 60.9, np.full(int(1.3*SR), .8)), 30, 240)), (0, 0), (.05, 1), (1.29, 0)), 0, .55); put(o, hit(load('F_taxi'), 60.02, 60.07, .35, .9), 1.22, .6); put(o, shape(peak(tone(run(load('F_carseat'), 32.9, np.full(int(.5*SR), .7)), 200, 3000)), (0, 0), (.2, 1), (.49, 0)), 1.05, .10)
    return shape(np.tanh(peak(o)*1.9), (0, 1), (1.45, 1), (1.598, 0)), .92
@clip
def Engine_Drive():                     # a loop: from the seat at speed, the engine pulling at one steady note, with road and wind. Made to be played at 0.8 to 1.05
    x = load('F_mg'); f = int(.5*SR); k = np.linspace(0, 1, f); a, b = held(x, MG2, 107.1, 118.4, 84, 10.5), held(x, MG3, 169.8, 178.2, 84, 7.9); e = np.concatenate([a[:-f], a[-f:]*np.sqrt(1-k)+b[:f]*np.sqrt(k), b[f:]]); e = seam(e, .6, 17.6, .5); r = tone(load('b_0505'), 90, 5200); r = loop(r, 33, 33+(len(e)+.5)/SR, .5)
    return np.tanh(e/np.sqrt((e*e).mean())*.26+band(e, 280, 3500)/np.sqrt((e*e).mean())*.45+r/np.sqrt((r*r).mean())*.10), .85
@clip
def Radio_On():                         # the switch at 0, hiss, over a few stations, clear by 1.6 s, when Hymn_Radio takes over
    s, o = load('F_sterling'), new(1.8); h = load('L_lwstatic'); n = len(o); put(o, peak(run(s, 9.6, line(1.52, (0, 2.6), (.5, 3.4), (1.1, 2.4), (1.52, 1.6)))), .06, .8); put(o, peak(cut(h, 3, 4.75, .01, .1)), .05, .55)
    for t, a, l, g in ((.34, 26.6, .13, .5), (.72, 44.3, .16, .5), (1.12, 17.6, .12, .4)): put(o, peak(cut(s, a, a+l, .01, .03)), t, g)
    o = shape(np.tanh(peak(speaker(o))*2.2), (0, 0), (.05, 0), (.12, .55), (.3, .8), (1.3, .75), (1.58, .06), (1.8, .03)); put(o, hit(load('L_radioswitch'), .38, .43, .12), 0, .9); return o, .8
@clip
def Radio_Die():                        # static swallows the station, everything slides down, and at 1.4 s it clicks off
    s, o = load('F_sterling'), new(1.6); h = cut(load('L_lwstatic'), 16, 19, .01, .1); put(o, peak(run(h, 0, line(1.4, (0, 1.25), (.6, 1.1), (1.4, .35)))), 0, .8); put(o, shape(peak(tone(run(s, 10.45, line(1.37, (0, .53), (.5, .52), (1.37, .36))), 350, 3600)), (0, 0), (.25, .4), (.6, 1), (1.37, 1)), .02, .85); o = peak(speaker(o))       # a real station whistling away, slowed down
    o = shape(np.tanh(o*2.6), (0, .02), (.25, .35), (.6, 1), (1.1, .8), (1.39, .4), (1.4, 0), (1.6, 0)); put(o, hit(load('L_radioswitch'), .10, .15, .12), 1.4, .8); return o, .85
@clip
def Tyre_Scream():                      # all four wheels locked, from the driver's seat
    a, b, o = load('b_2368'), load('b_2370'), new(1.8); put(o, peak(run(a, .08, line(1.8, (0, 1.10), (.5, 1.02), (1.8, .96)))), 0, 1); put(o, peak(run(b, .28, line(1.6, (0, .86), (1.6, .80)))), .03, .55); o = shape(tone(o, 120, 9000), (0, 0), (.012, 1), (1.8, 1))
    o = peak(inside(o, 3200, .55))+.45*peak(tone(run(load('F_taxi'), 62.0, np.full(int(1.8*SR), .9)), 28, 260)); return shape(np.tanh(peak(o)*2.8), (0, 1), (1.76, 1), (1.799, 0)), .95
@clip
def Car_Crash():                        # everything at 0, full force, cut dead at 0.7 s
    o = new(.75)
    for n, a, b, k, g in (('L_haunted', .80, .90, 1.1, 1), ('L_metalboom', 0, .1, 1.05, .8), ('L_demolisher', 0, .3, .9, 1), ('L_metalhit', .05, .2, .85, .9), ('L_carroof', .28, .36, .9, .9), ('L_glass2', 0, .05, .9, .75), ('L_glass1', 0, .05, .8, .5), ('L_glass4', .05, .15, .95, .5), ('L_collapse', 0, .05, .8, .6), ('b_0655', 6.9, 7.05, .8, .9), ('L_creepy', .1, .3, .7, .7)): put(o, hit(load(n), a, b, .74, k), 0, g)
    for t, n, a, b, k, g in ((.11, 'L_metalhit', .28, .36, 1, .7), (.17, 'L_creepy', 6.45, 6.6, .85, .7), (.24, 'L_glass1', .17, .26, .9, .6), (.30, 'L_glass3', 0, .05, .8, .5), (.37, 'L_carroof', .55, .62, .8, .6), (.45, 'L_glass4', .33, .40, .8, .5), (.52, 'L_demolisher', 0, .3, 1.3, .4)): put(o, hit(load(n), a, b, .4, k), t, g)
    return shape(np.tanh(shape(peak(o), (0, 1), (.15, 1.2), (.4, 2.6), (.6, 4.5), (.75, 6))*4.5), (0, 1), (.697, 1), (.7, 0), (.75, 0)), .98
@clip
def Wreck_Steam():                      # a loop: the radiator hisses, hot metal ticks as it cools, something drips
    x = tone(load('b_1486'), 700, 7500); L = 9; n = int(L*SR); y = loop(run(x, 1, np.full(int(12*SR), .82)), 1.5, 1.5+L, 1.2)[:n]; t = np.arange(n)/n*2*np.pi; o = peak(y)*(.62+.16*np.sin(t+1)+.13*np.sin(3*t+2)+.09*np.sin(7*t))*.17; l, d = load('F_links'), load('b_1384')
    for s in np.sort(np.concatenate([R.uniform(0, L, 13), [1.2, 1.31, 5.4, 5.47, 5.61]])): ring(o, tone(hit(l, *((lambda a: (a, a+.08))(R.choice([8.86, 9.05, 3.80, 5.84, 4.88]))), .05, R.uniform(.5, .8)), 900, 9000), s, R.uniform(.16, .50))
    for s, a, g in ((2.35, 1.56, .34), (5.02, 4.43, .26), (7.6, 8.74, .30)): ring(o, tone(hit(d, a, a+.08, .3, .8), 250, 3500), s, g)
    return o, .5
@clip
def Paper_Land():                       # a folded newspaper is dropped flat on a wooden desk at 0.03 s
    o = new(.5); put(o, hit(load('F_slap'), .93, .99, .4), .03, 1); j = load('F_journal'); put(o, tone(hit(j, 7.20, 7.26, .3), 70, 5000), .031, .55); put(o, tone(hit(load('L_carton'), 0, .1, .2, 1.3), 60, 420), .032, .40); return shape(np.tanh(peak(o)*1.6), (0, 1), (.36, 1), (.498, 0)), .85
@clip
def Lamp_Hum():                         # a loop: an old desk lamp
    x = load('b_2118'); y = tone(x, 60, 520)+.18*tone(x, 520, 3200); return seam(y, 1.5, 6.5, .5), .22
@clip
def Rain_Soft():                        # a loop: thin steady rain, no wind
    a, b = tone(load('F_drizzle'), 380, 9000), tone(load('b_1289'), 1800, 12000); f = lambda x, s: loop(x, s, s+10, 1.0); a, b = f(a, 27), f(b, 6); o = a/np.sqrt((a*a).mean())+.45*np.tanh(b/np.sqrt((b*b).mean())/4)*4; return np.tanh(o/6), .5
# ---- scene 8, the devil's skull. Here too the code waits for the times named beside each clip. Every clip has a seed of its own, so one made alone is the same as one made with the rest
def wide(s): return np.zeros((int(round(s*SR)), 2))
def lay(o, x, t, g=1, side=0, loop=False):     # put() for two ears: side -1 is left, 1 is right, and the far ear hears it a little later. loop: what runs over the end goes on at the start
    for c, s in ((0, -side), (1, side)):
        i = int(round(t*SR))+int(max(0, -s)*20); v = x*g*np.sqrt(.5*(1+.9*s))
        if loop: np.add.at(o[:, c], (i+np.arange(len(v))) % len(o), v)
        else: v = v[:max(0, len(o)-i)]; o[i:i+len(v), c] += v
def fade(x, *p): t, v = zip(*p); e = np.interp(np.arange(len(x))/SR, t, v); return x*(e[:, None] if x.ndim > 1 else e)        # shape(), for one ear or two
def rms(x): return x/np.sqrt((x*x).mean()+1e-12)
def fold(x, h): m = len(x)+len(h); n = 1 << int(np.ceil(np.log2(m))); return np.fft.irfft(np.fft.rfft(x, n)*np.fft.rfft(h, n), n)[:m-1]
def rub(x, body): return peak(fold(x, body))         # anything rough drawn over a thing that has a voice of its own: the thing is one knock on it, recorded
def grit(r, s, lo, hi, step=.004, sharp=3): n = int(s*SR); k = np.arange(0, s+step, step); return peak(tone(r.normal(size=n), lo, hi)*np.interp(np.arange(n)/SR, k, r.uniform(0, 1, len(k))**sharp))         # dry scraping
def creak(r, rate, body, uneven=.25):   # timber or iron that sticks and slips: knocks on it that follow each other at rate = (seconds, per second), ...
    c = line(rate[-1][0], *rate); q = np.arange(0, rate[-1][0]+.03, .03); k = np.interp(np.arange(len(c))/SR, q, r.uniform(1-uneven, 1+uneven, len(q)))
    p = np.zeros(len(c)); i = np.flatnonzero(np.diff(np.floor(np.cumsum(c*k)/SR)) > 0); p[i] = r.uniform(.45, 1, len(i)); return rub(p, body)
def room(x, wet, k=1, lo=90, hi=5200, loop=False):      # the answer of a real stone church. k above 1: a smaller, harder room; below 1: a larger one
    def one(y, k): h = pitch(load('F_church'), k); h = h[np.argmax(np.abs(h)):int(2.9/k*SR)].copy(); h[-SR//4:] *= np.linspace(1, 0, SR//4); h = tone(h, lo, hi); h /= np.sqrt((h*h).sum()); z = fold(y, h); w = z[:len(y)].copy(); w[:len(z)-len(y)] += z[len(y):][:len(y)]*loop; return w
    return x+wet*(one(x, k) if x.ndim == 1 else np.stack([one(x[:, 0], k), one(x[:, 1], k*1.035)], 1))
def sway(r, n, lo, hi, cycles): t = np.arange(n)/n; x = sum(r.normal()/k**.6*np.sin(2*np.pi*(k*t+r.random())) for k in range(1, cycles+1)); x = (x-x.min())/(x.max()-x.min()); return lo+(hi-lo)*x      # a slow uneven movement whose ends meet
def boom(s, f0, f1, fall, decay): t = np.arange(int(s*SR))/SR; return np.sin(2*np.pi*(f1*t+(f0-f1)/fall*(1-np.exp(-t*fall))))*np.exp(-t*decay)*np.clip(t/.002, 0, 1)        # weight: a low note that drops from f0 to f1
def dry(x, d): return x*np.exp(-np.arange(len(x))/SR*d)    # the same blow, dying away sooner
def turn(x, a, s, f):                   # loop(), but always s seconds to the sample
    i, m, n = int(a*SR), int(round(s*SR)), int(f*SR); y = x[i:i+m].copy(); k = np.linspace(0, 1, n); y[-n:] = y[-n:]*np.sqrt(1-k)+x[i-n:i]*np.sqrt(k); return y
def bit(r, *of): n, a, b = of[r.integers(len(of))]; return load(n), a, b       # one of several places in the recordings
STONES = (('L_brick', 0, .05), ('L_brick', .06, .11), ('L_brick', .24, .29), ('L_stone15', .25, .30), ('L_stone15', .66, .70), ('L_stone15', .78, .82), ('L_stone41', .29, .34), ('L_stone41', .47, .52), ('L_stone41', .67, .72), ('L_boulder', .44, .49), ('L_rock_garbage', .04, .09), ('L_stoneham', .27, .32))
CRUMBS = (('L_rock_garbage', .32, .37), ('L_rock_garbage', .39, .44), ('L_rock_garbage', .50, .56), ('L_rock_roll', .10, .15), ('L_rock_roll', .55, .60), ('L_rock_roll', .93, .98), ('L_rock_cave', .04, .09), ('L_rock_cave', .66, .71), ('L_rock_cave', 1.18, 1.23), ('F_dirtrun', 1.79, 1.84), ('F_dirtrun', 2.17, 2.22), ('F_dirtrun', 3.37, 3.42))
JOINTS = (('L_icecrack', 0, .05), ('L_icecrack', .40, .46), ('L_icecrack', 1.07, 1.12), ('L_deadlimb', .18, .23), ('L_deadlimb', .61, .66), ('L_branch', .41, .46), ('L_dagger', 1.27, 1.32))
def blade(i=0, k=1, s=.5): return hit(load('L_spade'), (0, 2.3, 4.4, 6.5)[i], (.12, 2.4, 4.5, 6.6)[i], s, k)
def plank(i=0, k=1, s=.3): return hit(load('L_woodpound'), (0, .20, .41, .86)[i], (.05, .25, .46, .91)[i], min(s, .20/k), k)     # a hollow wooden door, struck
@clip
def Quake_Loop():                       # a loop, 8 s: the church shakes. Stone grinding deep down, beams, dust that trickles
    r, o, n = np.random.default_rng(801), wide(8), 8*SR; j = sway(r, n, .35, 1, 14)*(.42+.58*sway(r, n, 0, 1, 64)); both = [r.normal(size=n) for _ in range(3)]
    for c in 0, 1:
        for (lo, hi, g), z in zip(((26, 85, .85), (90, 260, .70), (260, 900, .30)), both): o[:, c] += rms(band(z*.75+r.normal(size=n)*.6, lo, hi))*g*j**(1 if lo < 90 else 1.7)
    x = tone(load('L_cupboard'), 70, 2600); lay(o, rms(turn(x, 1.2, 8, .8)), 0, .55, -.5, True); lay(o, rms(turn(x, 9.9, 8, .8)), 0, .55, .5, True)
    for t, s, a, b, k, g, side in ((.7, 1.3, 13, 38, .55, .9, -.6), (2.9, 1.6, 30, 11, .47, 1, .5), (5.1, 1.1, 18, 46, .62, .8, .1), (6.6, 1.5, 34, 14, .5, .8, -.4)): lay(o, fade(tone(creak(r, ((0, a), (s, b)), plank(1, k)), 90, 2600), (0, 0), (s*.4, 1), (s, 0), (9, 0)), t, 4.6*g, side, True)
    for t, k, g, side in ((1.9, .50, 2.6, .6), (4.3, .42, 3.2, -.5), (6.1, .55, 2.4, .3)): lay(o, tone(hit(load('L_boulder'), 0, .05, .9, k), 40, 1800), t, g, side, True)
    d = load('L_rock_cave')
    for t, a, s, k, side in ((0, .3, 1.6, .9, .7), (1.5, .45, 1.7, .8, -.7), (3.2, .3, 1.8, 1, .2), (4.8, .5, 1.5, .85, -.3), (6.2, .3, 1.7, .95, .8)): lay(o, fade(peak(tone(pitch(cut(d, a, a+s*k), k), 1600, 9000)), (0, 0), (.35*s, 1), (s, 0)), t, 6.5, side, True)
    return np.tanh(peak(room(o, .35, 1, loop=True))*1.9), .9
@clip
def Church_Open():                      # the church shudders. The stone groans from 0.2 s, and from 1.6 s on it leaves room for Stone_Grind
    r, o = np.random.default_rng(802), new(7); put(o, tone(hit(load('L_cannonball'), 0, .02, 1.6, .55), 30, 900), .2, .8); put(o, boom(1.6, 58, 36, 5, 2.6), .2, .7)
    put(o, fade(peak(tone(run(load('L_groan8'), 2.7, line(4.6, (0, 1.05), (1.4, .85), (4.6, .55))), 60, 2600)), (0, 0), (.25, .55), (1.2, 1), (2, .55), (4.5, 0)), .2, .75); put(o, fade(creak(r, ((0, 7), (.9, 34), (1.8, 20), (3.4, 6)), hit(load('L_boulder'), 0, .05, .3, .5)), (0, 0), (.7, 1), (1.6, .8), (3.4, 0), (5, 0)), .2, .75)
    for t, s, a, b, k, g in ((.75, 1.1, 14, 44, .55, .7), (2.35, 1.2, 36, 13, .5, .75), (3.9, .9, 17, 40, .62, .62), (5.0, 1.1, 26, 9, .52, .45)): put(o, fade(tone(creak(r, ((0, a), (s, b)), plank(2, k)), 100, 3000), (0, 0), (s*.45, 1), (s, 0), (9, 0)), t, g)
    put(o, tone(hit(load('L_deadlimb'), .15, .25, .5, .7), 120, 5000), 1.15, .4); put(o, tone(hit(load('L_deadlimb'), .6, .7, .5, .8), 120, 5000), 3.05, .22)
    d = load('L_rock_cave')
    for t, a, s, k, g in ((.35, .25, 2.0, .9, .5), (1.7, .45, 1.8, .75, .28), (3.1, .3, 1.9, .85, .22), (4.6, .5, 1.7, .7, .14)): put(o, fade(peak(tone(pitch(cut(d, a, a+s*k), k), 700, 8000)), (0, 0), (.3, 1), (s, 0), (4, 0)), t, 2.8*g)
    for t in .5+np.sort(r.exponential(1.3, 26)): put(o, hit(*bit(r, *CRUMBS), .07, r.uniform(.7, 1.2)), min(t, 6), .9*np.exp(-t*.36)*r.uniform(.4, 1))
    return fade(np.tanh(peak(room(o, .6))*2), (0, 0), (.15, 1), (1.6, 1), (2.6, .75), (5, .85), (6.98, 0)), .9
@clip
def Pin_Stick():                        # through the paper and into the wood at 0.02 s
    o, w = new(.35), load('L_woodimp23'); put(o, dry(tone(hit(w, 0, .05, .14, 1.7), 220, 7000), 48), .02, 1); put(o, tone(hit(load('L_wood_sawdust'), .33, .36, .04, 1.3), 500, 12000), .02, .7); put(o, dry(tone(hit(load('F_slap'), .93, .99, .06, 1.9), 1500, 12000), 60), .02, .5); put(o, dry(tone(hit(load('F_links'), 8.9, 8.96, .05, 1.2), 3500, 14000), 50), .021, .25)
    put(o, tone(hit(load('F_picture'), .13, .18, .16, 1.2), 1500, 9000), .085, .09); return fade(np.tanh(peak(o)*1.6), (0, 0), (.019, 1), (.2, 1), (.348, 0)), .8
@clip
def Pin_Fall():                         # it slips out of the paper, and ticks on the wooden rail at 0.20 and 0.36 s
    o, m, w = new(.7), load('F_links'), load('L_woodimp23'); put(o, fade(peak(tone(cut(load('F_picture'), .10, .30, .01, .1), 1800, 10000)), (0, 0), (.02, 1), (.14, 0), (1, 0)), 0, .20)
    for t, a, k, g in ((.20, 8.9, 1.25, 1), (.36, 9.03, 1.35, .62), (.445, 5.06, 1.4, .16), (.495, 6.36, 1.5, .09), (.53, 3.09, 1.5, .05)): put(o, dry(tone(hit(m, a, a+.08, .12, k), 2500, 14000), 34), t, .55*g); put(o, dry(tone(hit(w, 0, .05, .10, 1.4*k), 350, 6500), 62), t, .8*g)
    return fade(np.tanh(peak(o)*1.4), (0, 1), (.55, 1), (.698, 0)), .7
@clip
def Thread_Pull():                      # a thread drawn tight, and at 0.80 s it gives a faint note
    r, o = np.random.default_rng(805), new(1.1); a = line(.80, (0, 0), (.12, .25), (.55, .6), (.79, 1), (.80, .1)); s = peak(tone(run(load('F_leatherstress'), 1.1, line(.80, (0, 1.2), (.80, 2.4))), 900, 9500))*a; put(o, s, 0, .55)
    put(o, peak(tone(creak(r, ((0, 70), (.4, 150), (.80, 420)), hit(load('L_wood_sawdust'), 1.12, 1.16, .02, 1.2)), 700, 9000)[:len(a)]*a), 0, .55); t = np.arange(int(.3*SR))/SR
    put(o, sum(np.sin(2*np.pi*523*h*np.sqrt(1+.0006*h*h)*t)*np.exp(-t*(7+3.2*h))*abs(np.sin(.55*h))/h for h in range(1, 12))*np.clip(t/.001, 0, 1), .80, .34); return fade(room(o, .10, 2.2, 300), (0, 1), (.95, 1), (1.098, 0)), .6
@clip
def Shovel_Take():                      # the wood leaves the wall at 0.05 s, the blade slides over stone, and it is in the hands by 0.55 s
    r, o, w = np.random.default_rng(806), new(.8), load('L_woodimp23'); put(o, dry(tone(hit(w, 0, .05, .25, .95), 95, 6000), 26), .05, .8); put(o, tone(blade(1, .8, .4), 250, 9000), .055, .42)
    put(o, fade(peak(tone(rub(grit(r, .36, 700, 9000, .006, 2), blade(3, .82, .3)), 350, 9000)), (0, 0), (.07, 1), (.22, .6), (.36, 0), (2, 0)), .10, .50); put(o, tone(blade(2, .78, .45), 250, 7000), .43, .60)
    put(o, dry(tone(hit(w, 0, .05, .18, 1.25), 150, 4000), 40), .47, .34); put(o, dry(tone(hit(load('L_deeppunch'), 0, .05, .15, .9), 90, 1800), 18), .55, .34); return fade(np.tanh(peak(o)*1.7), (0, 1), (.62, 1), (.798, 0)), .8
def heap(o, r, t, g, n, spread, k=1):   # earth that lands on earth: one soft weight, then clods and crumbs that come after it
    put(o, dry(tone(hit(load('L_bodyslam'), .10, .16, .30, .62*k), 42, 480), 9), t, .8*g); put(o, dry(tone(hit(load('L_rock_garbage'), .03, .09, .4, .52*k), 110, 3600), 16), t, 1.1*g); put(o, dry(tone(hit(load('L_snowstep'), 3.62, 3.72, .35, .55*k), 110, 3000), 13), t, .8*g)
    for d in np.sort(r.exponential(spread, n)): put(o, dry(tone(hit(*bit(r, *CRUMBS), .10, r.uniform(.45, .95)*k), 170, 6000), 28), t+.02+d, g*.85*np.exp(-d/spread*.42)*r.uniform(.3, 1))
def thrust(i):                          # the blade goes in at 0.05 s, and a boot drives it home at 0.32 s
    r, o, k = np.random.default_rng(810+i), new(.7), (1, .9, 1.09)[i]; s = ((2.82, 2.92), (3.62, 3.72), (.81, .90))[i]
    put(o, dry(tone(hit(load('L_snowstep'), *s, .32, .60*k), 130, 6500), 15), .05, .9); put(o, dry(tone(hit(load('L_rock_garbage'), .03, .09, .30, .62*k), 150, 6500), 17), .05, 1.1); put(o, dry(tone(hit(load('L_bodyslam'), .10, .16, .30, .85*k), 45, 420), 16), .05, .65); put(o, tone(blade(i, .74*k, .22), 350, 7500), .05, .34)
    put(o, dry(tone(hit(load('L_deeppunch'), 0, .05, .2, .62*k), 60, 900), 14), .32, .42); put(o, fade(peak(tone(run(load('L_rock_cave'), .3+.35*i, line(.34, (0, .75*k), (.34, .45*k))), 220, 5000)), (0, 0), (.07, 1), (.34, 0)), .31, .50); put(o, dry(tone(hit(load('F_dirtrun'), *((2.17, 2.22), (3.37, 3.42), (1.79, 1.84))[i], .25, .6*k), 120, 4500), 14), .33, .42)
    return fade(np.tanh(peak(o)*3.2), (0, 1), (.5, 1), (.698, 0)), .88
def throw(i):                           # the swing, and at 0.30 s the earth lands on the heap
    r, o, k = np.random.default_rng(820+i), new(1.0), (1, .92, 1.08)[i]; y = load('L_whooshlow7'); z = load('L_woodswish'); put(o, fade(peak(tone(pitch(cut(y, 1.2, 2.35), 3.6), 120, 2600)), (0, 0), (.10, .5), (.2, 1), (.3, 0), (2, 0)), 0, .30); put(o, tone(hit(z, *((.08, .2), (2.0, 2.1), (3.92, 4.02))[i], .16, .62*k, .03), 250, 5000), .11, .26)
    for d in np.sort(r.uniform(.02, .2, 5)): put(o, tone(hit(*bit(r, *CRUMBS), .06, r.uniform(.8, 1.2)), 500, 6000), d, .10)       # what falls off the blade on the way
    heap(o, r, .30, 1, 30, .13, k); return fade(np.tanh(peak(o)*3.0), (0, 1), (.75, 1), (.998, 0)), .88
for i in range(3): CLIPS[f'Dig_Thrust_{i+1}'] = lambda i=i: thrust(i); CLIPS[f'Dig_Throw_{i+1}'] = lambda i=i: throw(i)
@clip
def Dig_Lift():                         # roots tear and the clod comes loose at about 0.3 s
    r, o = np.random.default_rng(830), new(.6); put(o, fade(peak(tone(run(load('L_snowstep'), 2.84, line(.42, (0, .35), (.42, .7))), 100, 3800)), (0, 0), (.24, 1), (.42, 0)), .02, .8); put(o, fade(tone(creak(r, ((0, 25), (.3, 90)), hit(load('L_branch'), .41, .46, .06, .7)), 200, 4500), (0, 0), (.24, 1), (.33, 0), (2, 0)), 0, .45)
    put(o, tone(hit(load('L_rock_garbage'), .03, .09, .25, .5), 90, 3000), .30, .75); put(o, tone(blade(3, .7, .2), 300, 5000), .30, .10)
    for d in np.sort(r.exponential(.09, 14)): put(o, tone(hit(*bit(r, *CRUMBS), .07, r.uniform(.6, 1.1)), 250, 6000), .31+d, .3*np.exp(-d*6)*r.uniform(.3, 1))
    return fade(np.tanh(peak(o)*1.6), (0, 1), (.42, 1), (.598, 0)), .8
@clip
def Dig_Wood():                         # the blade meets a plank at 0.05 s and scrapes along it until 0.7 s
    r, o = np.random.default_rng(831), new(1.0); put(o, tone(hit(load('L_woodimp23'), 0, .05, .35, .72), 90, 6000), .05, 1); put(o, tone(blade(0, .8, .4), 300, 8000), .05, .5); put(o, tone(hit(load('L_rock_garbage'), .03, .09, .2, .7), 150, 4000), .05, .4); g = grit(r, .58, 300, 8500, .007, 2.5)
    put(o, fade(peak(tone(rub(g, hit(load('L_woodimp23'), 0, .05, .06, .9)), 250, 6500))+.55*peak(tone(rub(g, blade(1, .85, .25)), 900, 9000))[:len(rub(g, hit(load('L_woodimp23'), 0, .05, .06, .9)))], (0, 0), (.12, 1), (.42, .8), (.60, 0), (3, 0)), .12, .42)
    for d in r.uniform(.15, .7, 10): put(o, tone(hit(*bit(r, *CRUMBS), .06, r.uniform(.8, 1.2)), 400, 6000), d, .12)
    return fade(np.tanh(peak(o)*1.7), (0, 1), (.75, 1), (.998, 0)), .88
@clip
def Dig_Hollow():                       # it knocks on something hollow at 0.05 s, and a big dark room underneath answers
    o, w = new(1.8), new(1.8); put(w, dry(plank(2, .62, .33), 9), .05, 1); put(w, dry(tone(hit(load('L_woodimp23'), 0, .05, .4, .55), 60, 3000), 13), .05, .8); put(o, dry(tone(blade(2, .78, .35), 300, 7500), 10), .05, .42); put(w, boom(1.1, 92, 70, 9, 5), .05, .6); put(w, boom(.9, 186, 166, 9, 7), .05, .42)
    o += w; put(o, tone(room(w, 1, .72, 60, 1100)-w, 60, 1100), .070, .42); put(o, tone(room(w, 1, .72, 100, 700)-w, 100, 700), .32, .16); return fade(np.tanh(peak(o)*1.9), (0, 1), (1.2, 1), (1.798, 0)), .92
@clip
def Earth_Collapse():                   # at 0.30 s the bottom of the grave gives way. It tumbles down stone steps until 2 s, trickles, and from 2.3 s cold air comes up
    r, o, w = np.random.default_rng(833), new(3.6), new(3.6); put(o, fade(tone(creak(r, ((0, 12), (.30, 60)), plank(1, .7)), 120, 3500), (0, .1), (.29, 1), (.34, 0), (3, 0)), 0, .30)
    for t, n, a, b, s, k, g, d in ((.30, 'L_boulder', 0, .05, 1.2, .62, 1, 5), (.30, 'L_cannonball', 0, .02, 1.0, .6, .8, 6), (.30, 'L_rock_garbage', .03, .09, .8, .45, 1.2, 7), (.30, 'L_deadlimb', .15, .25, .9, .62, .9, 5)): put(o, dry(tone(hit(load(n), a, b, s, k), 40, 6500), d), t, g)
    put(o, boom(1.0, 84, 40, 5, 5), .30, .7); put(o, fade(peak(tone(pitch(cut(load('L_rock_cave'), .1, 2.1), .8), 160, 6000)), (0, 1), (.4, .7), (1.2, .25), (2.4, 0)), .32, .60)
    for i, (t, k, g) in enumerate(((.56, .72, 1), (.80, .62, .95), (1.05, .8, .9), (1.30, .6, .8), (1.58, .7, .66), (1.84, .56, .52), (2.16, .66, .26))): put(w, dry(plank(i % 4, k, .4), 9), t, 1.1*g); put(w, dry(tone(hit(load(('L_stone15', 'L_brick', 'L_boulder')[i % 3]), 0, .05, .4, .6*k+.15), 110, 5500), 11), t+.012, .75*g); heap(w, r, t+.03, .32*g, 6, .06, k+.1)
    for d in np.sort(r.exponential(.8, 60)): put(w, hit(*bit(r, *CRUMBS, *STONES), .09, r.uniform(.6, 1.2)), min(.45+d, 3.2), .50*np.exp(-d*.95)*r.uniform(.3, 1))
    o += .8*w+.32*tone(room(w, 1, .85, 70, 2600)-w, 60, 2600); a = load('L_windgust11'); put(o, fade(peak(tone(pitch(cut(a, .9, 3.2), 1.45), 150, 2600)), (0, 0), (.6, 1), (.95, .8), (1.45, 0), (3, 0)), 2.10, .30)
    return fade(np.tanh(peak(o)*2.3), (0, 1), (3.0, 1), (3.598, 0)), .94
def bone(o, t, g, k=1):                 # an empty skull, touched: hard and dry, with a small hollow note
    put(o, dry(tone(hit(load('L_guiro'), 1.94, 2.0, .05, .62*k), 350, 7000), 40), t, .55*g); put(o, dry(tone(hit(load('L_woodimp23'), 0, .05, .10, 1.9*k), 300, 6000), 60), t, .7*g); q = np.arange(int(.12*SR))/SR; put(o, sum(np.sin(2*np.pi*f*k*q)*np.exp(-q*d)*a for f, d, a in ((610, 42, 1), (1040, 60, .6), (1730, 85, .35), (2650, 120, .2)))*np.clip(q/.0006, 0, 1), t, .42*g)
def wire(o, r, t, g): put(o, tone(hit(load('F_links'), *((3.09, 3.14), (5.80, 5.86), (6.36, 6.42), (8.90, 8.96))[r.integers(4)], .05, r.uniform(1.1, 1.5)), 3000, 14000), t, g)
def cloth(s, a, k=1, lo=250, hi=7000): return peak(tone(run(load('L_iceflap'), a, np.full(int(s*SR), k)), lo, hi))
@clip
def Skull_Take():                       # off the sack: the cloth until 0.3 s, bone at 0.16 and 0.34 s, the wire in its jaw
    r, o = np.random.default_rng(840), new(.7); put(o, fade(cloth(.45, .05, .8), (0, 0), (.12, 1), (.45, 0)), 0, .24); put(o, fade(peak(tone(cut(load('L_sail'), 0, .5), 300, 6000)), (0, 0), (.1, 1), (.35, 0), (2, 0)), .04, .14); bone(o, .16, .8, 1); bone(o, .34, .45, 1.12)
    for t, g in ((.17, .22), (.22, .13), (.35, .20), (.41, .14), (.45, .08), (.52, .05)): wire(o, r, t, g)
    return fade(np.tanh(peak(o)*1.4), (0, 1), (.55, 1), (.698, 0)), .75
@clip
def Skull_Set():                        # down on the boards at 0.15 s; the jaw comes to rest after it
    r, o = np.random.default_rng(841), new(.9); put(o, fade(cloth(.2, .4, .9), (0, 0), (.1, 1), (.2, 0)), 0, .10); put(o, tone(plank(3, .85, .22), 70, 2600), .15, .85); put(o, tone(hit(load('L_woodimp23'), 0, .05, .3, .85), 90, 5000), .15, .5); bone(o, .15, 1.1, .92); bone(o, .235, .35, 1.05); bone(o, .285, .18, 1.1)
    for t, g in ((.16, .16), (.24, .14), (.30, .08), (.36, .04)): wire(o, r, t, g)
    return fade(np.tanh(peak(room(o, .28, 1.9, 120))*1.6), (0, 1), (.6, 1), (.898, 0)), .85
def bell(s, f=164, sour=1):             # one stroke of a great old bell: its true partials, each a pair that beats, and one that doesn't belong. The clapper is a recorded blow on thick iron
    t = np.arange(int(s*SR))/SR; o = np.zeros(len(t)); r = np.random.default_rng(1650)
    for k, a, d, b in ((.5, .85, .22, .23), (1, .95, .42, .41), (1.19, 1.0, .36, .62), (1.262, .52*sour, .42, .35), (1.5, .32, .8, .8), (2, .95, .62, .9), (2.51, .34, 1.1, 1.3), (2.66, .30, 1.2, 1.1), (3.01, .42, 1.4, 1.7), (3.37, .16*sour, 1.6, 2.1), (4.17, .42, 2.0, 2.2), (5.43, .34, 2.8, 2.6), (6.79, .27, 3.8, 3), (8.21, .20, 5, 3), (9.7, .15, 7, 3), (11.4, .11, 9, 3), (13.3, .08, 12, 3)):
        for e, g in ((-b/2, 1), (b/2, .72)): o += g*a*np.exp(-t*d)*np.sin(2*np.pi*(f*k+e)*t+r.uniform(0, 6.28))
    o *= np.clip(t/.0015, 0, 1); put(o, tone(hit(load('L_ironthick'), 0, .02, .30, .42), 180, 6500), 0, 4.5); put(o, tone(hit(load('L_barrel'), 4.55, 4.6, .3, .45), 70, 900), 0, 2.4); return peak(o)
@clip
def Bell_Toll():                        # the clapper strikes at 0.01 s. High above, through the floor of the belfry, in a stone church; strokes follow each other every 2 s
    o = new(7); put(o, tone(bell(6.99), 50, 4200), .01, 1); o = room(o, .40, .8, 80, 3200); return fade(np.tanh(peak(o)*1.15), (0, 1), (4, 1), (5.6, .5), (6.98, 0)), .85
WET = (('L_splat', 0, .05), ('L_splat', .10, .16), ('L_dagger', 1.27, 1.33), ('L_dagger', 3.92, 3.98), ('L_dagger', 4.71, 4.77), ('L_waterdeep', .17, .23), ('L_waterdeep', .87, .93), ('L_waterdeep', 1.12, 1.18), ('L_submerge', .02, .08), ('L_dwater', 1.0, 1.06), ('L_bubble', .13, .20), ('L_grit', 0, .04), ('L_axe', 4.83, 4.90))
@clip
def Blood_Draw():                       # it crawls over the boards and from about 7.3 s up the wall, always faster, with a sizzle under it that climbs. Cut off dead at 10.8 s
    r, o = np.random.default_rng(850), new(10.8); T, U = 0, 10.8
    while T < U-.03:
        u = T/U; put(o, tone(hit(*bit(r, *WET), r.uniform(.14, .34), r.uniform(.42, .78)+.22*u, .004), 90, 2300+2200*u), T, (.45+.75*u)*r.uniform(.35, 1)); T += r.uniform(.6, 1.4)*(.17-.115*u)
    n = len(o); x = load('L_submerge'); y = np.concatenate([loop(x, .35, 1.25, .2)]*24); c = np.clip(np.interp(np.arange(n)/SR, np.arange(0, 10.9, .05), r.uniform(.3, 1, 218)), 0, 1); put(o, peak(tone(run(y, .5, line(U, (0, .55), (U, 1.0))), 120, 1900))*c*line(U, (0, .35), (U, 1)), 0, .55)        # the thick of it, one slow slide
    f = np.interp(np.arange(n)/SR, np.arange(0, 10.9, .012), r.uniform(0, 1, 909)**3); s = sum(rms(tone(r.normal(size=n), lo, hi))*line(U, *e) for lo, hi, e in ((1200, 3800, ((0, 1), (4, 1), (8, .2), (U, .1))), (2600, 6500, ((0, .1), (4, .8), (8, 1), (U, .5))), (4800, 12000, ((0, 0), (6, .2), (9, .8), (U, 1.1)))))      # it sizzles, higher and higher
    put(o, peak(s*(.25+f))*line(U, (0, .05), (3, .14), (7.3, .42), (U, 1)), 0, .62)
    g = tone(run(load('L_ignition'), .3, line(U, (0, .5), (U, 1.05))), 60, 900); put(o, peak(g)*line(U, (0, .08), (7.3, .45), (U, 1)), 0, .5); z = np.cumsum(line(U, (0, 92), (7.3, 138), (U, 233)))/SR*2*np.pi; put(o, (np.sin(z)+.5*np.sin(2.01*z)+.3*np.sin(3.02*z+1))*line(U, (0, .02), (5, .10), (U, .55))*(.75+.25*c), 0, .32)
    return fade(np.tanh(peak(o)*2.2)*line(U, (0, .42), (7.3, .8), (U, 1)), (0, 0), (.05, 1), (10.797, 1), (10.8, 0)), .92
@clip
def Plaster_Crack():                    # single ticks from 0.1 s that become cracks, faster and faster. Cut off dead at 3.5 s
    r, o, T = np.random.default_rng(851), new(3.5), .1
    P = (('L_icecrack', 0, .05), ('L_icecrack', .40, .46), ('L_brick', .39, .44), ('L_stone15', .66, .70), ('L_stone41', .67, .72), ('L_rock_garbage', .32, .37), ('L_ice_chisel', .06, .1), ('L_ice_crow', .26, .30), ('L_deadlimb', .18, .23), ('L_wood_sawdust', 1.12, 1.16))
    while T < 3.48:
        u = T/3.5; put(o, tone(hit(*bit(r, *P), .05+.22*u, r.uniform(.75, 1.35)-.35*u), 200-80*u, 11000), T, (.18+.85*u**1.7)*r.uniform(.5, 1)); T += (.42*(1-u)**1.7+.012)*r.uniform(.6, 1.4)
    for t, k, g in ((1.55, .8, .35), (2.25, .7, .5), (2.72, .62, .62), (3.02, .6, .75), (3.25, .55, .95)): put(o, tone(hit(load('L_stone15'), 0, .05, .5, k), 70, 7000), t, g); put(o, tone(hit(load('L_boulder'), 0, .05, .5, k), 40, 900), t, .7*g)       # the wall behind the plaster gives a little
    put(o, peak(tone(run(np.tile(cut(load('L_rock_cave'), .3, 2.0, .1, .1), 3), 0, line(3.5, (0, 1.1), (3.5, .8))), 900, 9000))*line(3.5, (0, 0), (.8, .03), (2.2, .25), (3.5, 1)), 0, .5); put(o, tone(creak(r, ((0, 5), (2, 14), (3.5, 48)), hit(load('L_boulder'), 0, .05, .25, .55)), 45, 1500)[:len(o)]*line(3.5, (0, 0), (1.2, .1), (3.5, 1)), 0, .6)
    return fade(np.tanh(peak(room(o, .22, 1.8, 120))*2.4), (0, 1), (3.497, 1), (3.5, 0)), .94
@clip
def Wall_Burst():                       # the wall comes at you at 0.01 s: the loudest moment of the scene. Bricks land all round until about 3 s, then only dust
    r, o = np.random.default_rng(852), wide(5)
    for n, a, b, s, k, g, side in (('L_cannonball', 0, .02, 2.6, .62, 1, 0), ('L_imp38', 0, .02, 2.2, .8, 1, 0), ('L_stone15', 0, .05, 1.6, .55, .9, -.6), ('L_stone41', 0, .05, 1.8, .6, .9, .6), ('L_boulder', 0, .05, 1.2, .55, .9, .3), ('L_brick', 0, .05, .9, .55, .7, -.3), ('L_collapse', 0, .05, .9, .65, .8, .4), ('L_carton', 0, .1, .5, .7, .7, -.2), ('L_metalboom', 0, .1, 1.6, .62, .28, 0)): lay(o, tone(hit(load(n), a, b, s, k), 34, 14000), .01, g*(1 if k > .7 else 1.15), side)
    lay(o, boom(1.6, 112, 38, 7, 3), .01, .85); lay(o, boom(1.2, 230, 96, 9, 4.5), .01, .8)
    for t, n, k, g, side in ((.09, 'L_stone41', .72, .8, -.8), (.17, 'L_brick', .6, .8, .8), (.26, 'L_boulder', .7, .75, -.5), (.38, 'L_stone15', .7, .7, .6), (.55, 'L_collapse', .6, .6, -.2), (.78, 'L_boulder', .58, .6, .9), (1.12, 'L_stone15', .62, .42, -.9), (1.55, 'L_boulder', .66, .33, .4)): lay(o, tone(hit(load(n), 0, .05, 1, k), 70, 12000), t, 1.25*g, side)
    for d in np.sort(r.exponential(.95, 170)):
        if d < 3: lay(o, tone(hit(*bit(r, *STONES), r.uniform(.10, .28), r.uniform(.5, 1.15)), 100, 12000), .06+d, 1.25*np.exp(-d*.62)*r.uniform(.25, 1), r.uniform(-1, 1))
    for d in np.sort(r.uniform(.8, 3.0, 46)): lay(o, tone(hit(*bit(r, *STONES), r.uniform(.12, .3), r.uniform(.5, 1)), 100, 11000), d, (.75-.17*d)*r.uniform(.35, 1), r.uniform(-1, 1))      # these fall further off
    for d in np.sort(r.uniform(.4, 4.3, 90)): lay(o, hit(*bit(r, *CRUMBS), .07, r.uniform(.8, 1.4)), d, .34*np.exp(-d*.6)*r.uniform(.3, 1), r.uniform(-1, 1))
    for c, a in ((-.8, .25), (.8, .5)): lay(o, fade(peak(tone(run(np.tile(cut(load('L_rock_cave'), a, 2.2, .2, .2), 4), 0, np.full(int(4.7*SR), .85)), 700, 8500)), (0, .8), (.6, 1), (1.8, .4), (3.2, .16), (4.7, 0)), .1, .75, c)
    o = room(o, .30, 1.1, 90, 7000); o = o/np.abs(o).max(); return fade(np.tanh(o*4.6), (0, 1), (3.4, 1), (4.99, 0)), .98
@clip
def Drip():                             # a stone cellar: a drop at 0.60 s, and another at 2.70 s
    o, d = new(4), load('b_1384')
    for t, a, k, g in ((.60, 1.56, .82, 1), (2.70, 7.28, .72, .5)): put(o, tone(hit(d, a, a+.10, .30, k), 250, 9000), t, g); put(o, tone(hit(load('L_waterdeep'), .17, .23, .12, 1.5), 300, 5000), t+.004, .16*g)
    w = room(o, 1, 1.15, 250, 6500)-o; x = o+.55*w; put(x, w, .095, .22); put(x, tone(w, 300, 2600), .23, .10); return fade(x, (0, 1), (3.4, 1), (3.99, 0)), .7
@clip
def Bars_Slam():                        # he hits the bars at 0.01 s
    o = new(2.4)
    for n, a, b, s, k, g in (('L_creepy', .1, .3, 1.8, .82, 1), ('L_metalhit', .05, .2, 1.2, .72, .9), ('L_demolisher', 0, .3, 1.0, .75, .9), ('L_shield', 0, .1, .9, .6, .8), ('L_ironthick', 0, .02, .6, .5, .7), ('L_metalboom', 0, .1, 2.2, .7, .6), ('L_cannonball', 0, .02, 1.0, .7, .7), ('F_gate3', .33, .5, 2.2, .72, .8), ('L_bodyslam', .10, .16, .4, .7, .7), ('F_chainplate', 0, .1, 1.6, .8, .5)): put(o, hit(load(n), a, b, s, k), .01, g)
    put(o, boom(.9, 120, 44, 12, 5), .01, .9); c = load('F_quickchain')
    for t, a, k, g in ((.03, .33, .55, .9), (.10, 7.52, .5, .75), (.17, 13.9, .6, .5)): put(o, hit(c, a, a+.1, .6, k), t, g)
    for t, n, a, k, g in ((.13, 'L_creepy', 3.4, .9, .55), (.21, 'L_metalhit', .05, .95, .35), (.36, 'L_shield', 2.4, .75, .22)): put(o, hit(load(n), a, a+.15, .8, k), t, g)
    put(o, fade(peak(tone(run(load('F_gate2'), 2.2, np.full(int(2.2*SR), .62)), 90, 3500)), (0, 0), (.15, 1), (.8, .5), (2.1, 0), (3, 0)), .12, .28); return fade(np.tanh(peak(room(o, .25, 1.4, 90))*3.6), (0, 1), (.7, 1), (2.398, 0)), .98
@clip
def Bars_Strain():                      # one slow, enormous pull that rises. Cut off at 3.0 s
    r, o = np.random.default_rng(861), new(3); g, h = load('F_gate'), load('F_gate2'); iron = hit(load('L_ironthick'), 3.58, 3.62, .16, .42)
    put(o, peak(tone(run(g, 3.7, line(3, (0, .34), (1.6, .50), (3, .86))), 70, 5000))*line(3, (0, 0), (.25, .4), (2, .8), (3, 1)), 0, .8); put(o, peak(run(h, .2, line(3, (0, .30), (3, .62))))*line(3, (0, 0), (.8, .3), (3, 1)), 0, .6)
    put(o, tone(creak(r, ((0, 9), (1.4, 24), (3, 85)), iron), 60, 6000)[:len(o)]*line(3, (0, .15), (1.5, .5), (3, 1)), 0, .7); put(o, peak(tone(run(load('L_groan8'), 1.2, line(3, (0, .8), (3, 1.5))), 45, 1500))*line(3, (0, .1), (3, 1)), 0, .6)
    for t, k, v in ((.55, .6, .3), (1.25, .55, .38), (1.85, .7, .45), (2.3, .5, .55), (2.62, .62, .65), (2.85, .55, .75)): put(o, hit(load('L_metalhit'), .05, .2, .6, k), t, .55*v); put(o, tone(hit(*bit(r, *STONES), .25, .7), 100, 6000), t+.02, .5*v)       # the wall lets go of them, a little at a time
    return fade(np.tanh(peak(room(o, .22, 1.4, 90))*2.4), (0, 1), (2.997, 1), (3, 0)), .94
@clip
def Bars_Burst():                       # torn out of the wall at 0.01 s; they clang away over the stone floor until about 2 s
    r, o = np.random.default_rng(862), new(3.2)
    for n, a, b, s, k, g in (('L_creepy', 3.4, 3.55, 1.6, .75, 1), ('L_metalhit', .05, .2, 1.2, .8, .9), ('L_demolisher', 0, .3, 1, .7, .8), ('L_boulder', 0, .05, 1.2, .6, .9), ('L_stone15', 0, .05, 1.2, .62, .8), ('L_cannonball', 0, .02, 1.2, .65, .8), ('F_gate3', .33, .5, 1.8, .8, .6), ('L_metalboom', 0, .1, 2, .8, .45)): put(o, hit(load(n), a, b, s, k), .01, g)
    put(o, boom(1, 100, 38, 8, 4), .01, .9); I = load('L_ironthick'); T = np.array([0, 1.8, 3.59, 5.35, 7.02, 8.7, 10.34, 12.03])
    for t, i, k, g in ((.30, 1, .52, .9), (.47, 2, .62, .75), (.55, 3, .47, .7), (.74, 4, .70, .6), (.93, 5, .55, .75), (1.08, 6, .66, .5), (1.21, 7, .50, .55), (1.31, 1, .74, .36), (1.40, 2, .58, .36), (1.50, 3, .68, .27), (1.57, 4, .62, .22), (1.64, 6, .7, .17), (1.70, 7, .66, .13), (1.76, 5, .72, .1)): put(o, hit(I, T[i]-.02 if i else 0, T[i]+.03, .9, k), t, 1.6*g); put(o, tone(blade(i % 4, .55*k+.2, .6), 250, 9000), t, .8*g); put(o, dry(tone(hit(load('F_rustygate'), 2.66, 2.7, .7, 1.1*k), 200, 6000), 4), t, .5*g); put(o, tone(hit(*bit(r, *STONES), .15, .6), 60, 3000), t, .35*g)
    for d in np.sort(r.exponential(.5, 40)): put(o, hit(*bit(r, *STONES, *CRUMBS), .09, r.uniform(.6, 1.1)), min(.05+d, 2.6), .3*np.exp(-d*1.2)*r.uniform(.3, 1))
    return fade(np.tanh(peak(room(o, .24, 1.3, 90))*3.2), (0, 1), (2.2, 1), (3.198, 0)), .97
@clip
def Chains_Tear():                      # two chains: the first breaks at 0.10 s, the second at 0.65 s, and the links rain down
    c, l, q, o = load('F_chain'), load('F_links'), load('F_quickchain'), new(1.6)
    for t, k, g in ((.10, 1, .92), (.65, .88, 1)):
        put(o, fade(peak(pitch(cut(load('F_chain2'), 1.02, 1.30, .02, .004), .8*k*2.6)), (0, .1), (.09, .8), (.10, 1)), t-.10, .30); put(o, hit(load('L_metalhit'), .05, .2, .5, 1.05*k), t, g); put(o, hit(load('L_demolisher'), 0, .3, .4, 1.3*k), t, .8*g); put(o, hit(load('L_creepy'), 3.4, 3.55, .5, 1.1*k), t, .5*g); put(o, hit(c, 54.55, 54.75, .25, .62*k), t+.002, .6*g); put(o, boom(.4, 130, 60, 14, 9), t, .55*g); put(o, hit(q, *((.33, .43) if k == 1 else (7.52, 7.62)), .55, .62*k), t+.05, .5*g)
        for d, a, v in ((.16, 8.86, .5), (.24, 3.80, .36), (.31, 9.75, .40), (.40, 5.84, .28), (.50, 4.88, .2), (.62, 1.98, .15), (.72, 9.05, .1)): put(o, hit(l, a, a+.12, .24, .68*k), t+d, v*g)
    return fade(np.tanh(peak(o)*2.5), (0, 1), (1.3, 1), (1.598, 0)), .95
@clip
def Chains_Drag():                      # a loop, 4 s: broken chains drawn softly over stone and earth
    r, o = np.random.default_rng(864), new(4); a, b = load('b_0360'), load('b_0361'); link = hit(load('F_chain'), 54.55, 54.75, .12, .5); iron = dry(hit(load('L_ironthick'), 0, .02, .16, .7), 14)
    for t, x, s, e, k, g in ((0, a, .12, 1.0, .55, .34), (1.05, b, .08, 1.35, .58, .40), (2.6, a, .12, 1.1, .5, .34), (3.2, b, .35, 1.2, .62, .26)): ring(o, tone(peak(pitch(cut(x, s, e, .12, .25), k)), 250, 6500), t, g)
    y = tone(rub(grit(r, 4.8, 200, 2600, .03, 2), link), 200, 4500); ring(o, peak(turn(y, .4, 4, .3)), 0, .10); y = grit(r, 4.8, 110, 1500, .05, 1.4); ring(o, peak(turn(y, .4, 4, .3)), 0, .24)       # the links, and what they are drawn over
    for t in np.sort(r.uniform(0, 4, 38)): v = r.uniform(.15, 1); ring(o, dry(tone(hit(load('F_links'), *((3.09, 3.14), (5.80, 5.86), (6.36, 6.42), (8.90, 8.96), (5.08, 5.14))[r.integers(5)], .10, r.uniform(.42, .7)), 400, 8000), 20), t, .8*v); ring(o, tone(iron, 200, 5000), t+.004, .42*v)
    return np.tanh(peak(o)*1.5), .6
@clip
def Devil_Wake():                       # next to nothing; at 1.0 s two embers catch in the dark, a breath of fire is drawn in, and the air grows heavy
    r, o = np.random.default_rng(870), new(2.6); w = load('L_windflow'); put(o, fade(rms(tone(cut(w, 0, 2.5, .3, .3), 90, 500)), (0, 0), (.6, 1), (1, 1), (1.4, 0), (3, 0)), 0, .010); b = load('L_fireburst'); f = load('L_torch')
    for t, k in ((1.0, 1.25), (1.055, 1.05)): put(o, tone(hit(load('L_wood_sawdust'), 1.75, 1.78, .03, k), 1200, 12000), t, .42); put(o, fade(peak(tone(pitch(cut(f, .10, .7), 1.5*k), 350, 6000)), (0, 1), (.10, .5), (.3, 0), (2, 0)), t, .30)
    x = peak(tone(pitch(cut(b, 1.6, 3.1), 1.5), 260, 7500))[::-1]; put(o, fade(x, (0, .15), (.45, .8), (.62, 1), (.80, 0), (2, 0)), 1.02, .85); put(o, fade(peak(tone(pitch(cut(f, .05, 1.1), .85), 200, 4000))[::-1], (0, 0), (.6, 1), (.75, 0), (2, 0)), 1.02, .45); s = np.arange(int(1.5*SR))/SR; e = np.interp(s, (0, .45, .75, 1.45), (0, .3, 1, 0))**1.3
    put(o, sum(np.sin(2*np.pi*f0*s+p)*a for f0, a, p in ((46, .62, 0), (48.3, .45, 1), (92.4, .50, 2), (138.5, .42, 0), (185, .36, 1), (277, .24, 2), (371, .14, 0)))*e, 1.10, .42); put(o, peak(tone(run(load('L_ignition'), 2, np.full(int(1.5*SR), .8)), 80, 700))*np.interp(np.arange(int(1.5*SR))/SR, (0, .5, .8, 1.45), (0, .3, 1, 0)), 1.05, .5)
    return fade(np.tanh(peak(o)*1.5), (0, 1), (2.2, 1), (2.598, 0)), .85
def crack(o, r, t, g, k=1):             # one old joint: the crack itself, and the small ones that run after it
    put(o, dry(tone(hit(load('L_whip'), .45, .5, .05, .62*k), 200, 11000), 40), t, .7*g); put(o, dry(tone(hit(load('L_deadlimb'), .15, .25, .20, .72*k), 100, 9000), 22), t, 1.0*g); put(o, dry(tone(hit(load('L_dagger'), 3.92, 3.98, .15, .7*k), 90, 5000), 20), t+.003, .4*g)
    for d in np.cumsum(r.uniform(.008, .03, 6)): put(o, tone(hit(*bit(r, *JOINTS), .04, r.uniform(.7, 1.15)*k), 250, 9000), t+d, g*r.uniform(.2, .55))
@clip
def Devil_Rise():                       # old cloth, and joints that haven't moved for a hundred and fifty years: the back, the knees, the shoulders, and last the neck
    r, o = np.random.default_rng(871), new(4.5); s = load('L_sail')
    for t, a, l, k, g in ((0, 0, 1.3, .55, .5), (1.0, .9, 1.5, .5, .7), (2.1, .2, 1.6, .6, .75), (3.1, 1.0, 1.2, .5, .5)): put(o, fade(cloth(l, a, k, 110, 3600), (0, 0), (l*.45, 1), (l, 0)), t, .26*g); put(o, fade(peak(tone(pitch(cut(s, 0, .7), .45), 70, 1800)), (0, 0), (l*.4, 1), (l, 0), (4, 0)), t+.1, .26*g)
    for t, g, k in ((.45, .5, 1.15), (.72, .38, 1.3), (1.18, .75, .95), (1.36, .45, 1.2), (1.74, .55, 1.1), (2.05, .9, .85), (2.38, .5, 1.15), (2.62, .6, 1.0), (3.02, 1.0, .78), (3.30, .4, 1.25), (3.62, .85, .85), (3.74, .5, 1.1)): crack(o, r, t, 1.1*g, k)
    q = tone(creak(r, ((0, 14), (1.5, 30), (3.4, 12)), hit(load('L_deadlimb'), .15, .25, .08, .55)), 80, 2500); put(o, fade(q, (0, 0), (1.6, 1), (3.3, 0), (6, 0)), .4, .30); put(o, boom(.8, 70, 48, 5, 5), 2.05, .30); return fade(np.tanh(peak(room(o, .22, 1.4, 90))*2), (0, 1), (3.9, 1), (4.498, 0)), .92
def step(i):                            # one slow, heavy tread at 0.05 s: weight, earth, dead leaves, and the robe that follows
    r, o, k = np.random.default_rng(880+i), new(.9), (1, .93, 1.06)[i]; put(o, dry(tone(hit(load('L_bodyslam'), .10, .16, .40, .66*k), 50, 900), 10), .05, 1); put(o, boom(.35, 105, 58, 16, 14), .05, .5); put(o, dry(tone(hit(load('L_deeppunch'), 0, .05, .3, .6*k), 90, 2200), 14), .05, .9); put(o, dry(tone(hit(load('F_dirtrun'), *((2.17, 2.22), (3.37, 3.42), (1.79, 1.84))[i], .3, .55*k), 120, 5500), 10), .05, 1.1); put(o, dry(tone(hit(load('L_rock_garbage'), .03, .09, .3, .5*k), 120, 3500), 16), .055, .8)
    put(o, dry(tone(hit(load('L_branch'), 0, .03, .45, .75*k), 500, 9000), 8), .055, .42); x = load('L_bamboo'); put(o, fade(peak(tone(pitch(cut(x, (.05, .95, 2.75)[i], (.55, 1.6, 3.4)[i]), .9*k), 700, 8000)), (0, 0), (.08, 1), (.4, 0), (2, 0)), .08, .26)
    for d in np.sort(r.exponential(.10, 12)): put(o, dry(tone(hit(*bit(r, *JOINTS, *CRUMBS), .05, r.uniform(.8, 1.3)), 500, 9000), 30), .07+d, .32*np.exp(-d*5)*r.uniform(.3, 1))
    put(o, fade(cloth(.6, .1+.5*i, .6, 120, 3500), (0, 0), (.25, 1), (.6, 0)), .22, .26); return fade(np.tanh(peak(o)*2.8), (0, 1), (.6, 1), (.898, 0)), .9
for i in range(3): CLIPS[f'Devil_Step_{i+1}'] = lambda i=i: step(i)
@clip
def Devil_Near():                       # a loop, 6 s: he is close. Violins too near each other, and a pulse of 130 a minute, 13 beats
    r, o, n = np.random.default_rng(890), wide(6), 6*SR; t = np.arange(n)/n
    for name, k, g, side in (('V_violins_B4', 1, .8, -.7), ('V_violins_B4', 1.0595, .8, .7), ('V_violins_D5', 1.19, .5, -.3), ('V_violins_D5', 1.262, .5, .4), ('V_violins_G4', .944, .55, .9), ('V_violins_G4', 1.0, .5, -.9)):
        x = run(load(name), 1, np.full(int(7.2*SR), k)+.004*np.sin(np.arange(int(7.2*SR))/SR*2*np.pi*r.uniform(5, 7))); y = rms(tone(x, 350, 9000)); y = rms(turn(y, .9, 6, .8)); q = 13*2; y = y*(.62+.38*np.abs(np.cos(np.pi*(q*t+r.random()*.3)))**1.5)*sway(r, n, .55, 1, 5); lay(o, y, 0, g, side, True)       # they tremble twice to every beat
    x = rms(turn(tone(run(load('F_gate'), 3.6, np.full(int(7*SR), .62)), 200, 3000), .8, 6, .7)); lay(o, x, 0, .30, 0, True); o = o/np.abs(o).max(); p = wide(6); b = dry(tone(hit(load('L_bodyslam'), .10, .16, .22, .8), 80, 1400), 18)
    for i in range(13):
        for d, g in ((0, 1), (.155, .62)): lay(p, boom(.2, 120, 66, 25, 24), i*6/13+d, .8*g, 0, True); lay(p, b, i*6/13+d, .9*g, 0, True)
    return np.tanh(room(o*.85+.55*p/np.abs(p).max(), .25, 1, 200, 6000, True)*1.5), .85
@clip
def Catch_Grab():                       # a rush from 0; at 0.55 s cloth and a hand close over the ears, at 1.15 s the neck breaks, and at 1.32 s it is cut off dead
    r, o = np.random.default_rng(891), new(1.5); y = load('L_windgust11'); put(o, peak(tone(run(y, .75, line(.57, (0, 1.4), (.57, 2.6))), 90, 6000))*line(.57, (0, .05), (.35, .4), (.535, 1), (.55, .1), (.57, 0)), 0, .7); put(o, peak(tone(run(load('L_sail'), 0, np.full(int(.5*SR), .9))[::-1], 120, 7000))*line(.5, (0, 0), (.45, 1), (.5, 0)), .05, .5)
    m = new(1.5); put(m, dry(hit(load('L_deeppunch'), 0, .05, .3, .75), 9), .55, 1.3); put(m, dry(tone(hit(load('F_slap'), .93, .99, .12, .6), 150, 3500), 25), .55, .8); put(m, dry(tone(hit(load('L_bodyslam'), .10, .16, .4, .7), 50, 900), 8), .55, .7); put(m, fade(cloth(.6, .1, .7, 80, 1100), (0, 1), (.2, .5), (.6, .15)), .56, .55); put(m, tone(hit(load('L_splat'), 0, .05, .2, .7), 80, 1200), .56, .35); o += m
    for t in (.72, .87, 1.02): put(o, boom(.13, 90, 55, 20, 22), t, .5)       # the player's own heart, with everything else shut out
    x = rms(tone(r.normal(size=int(.62*SR)), 90, 330)); put(o, x*line(.62, (0, 0), (.1, 1), (.62, 1)), .56, .045); put(o, fade(tone(creak(r, ((0, 22), (.32, 95)), hit(load('L_deadlimb'), .15, .25, .05, .7)), 150, 3500), (0, 0), (.3, 1), (.34, 0), (2, 0)), .84, .30)
    crack(o, r, 1.15, 1.5, .8); put(o, tone(hit(load('L_axe'), 9.6, 9.75, .3, .8), 60, 7000), 1.153, .6); put(o, hit(load('L_icecrack'), 0, .05, .1, .8), 1.15, .7); put(o, boom(.25, 110, 50, 18, 10), 1.15, .8); return fade(np.tanh(peak(o)*2.8), (0, 1), (1.317, 1), (1.32, 0), (2, 0)), .97
@clip
def Death_Tone():                       # one toll, far away, and long cold air
    r, o = np.random.default_rng(892), wide(9); b = tone(bell(8.8, 146), 60, 1500); d = new(9); put(d, b, .12, 1); w = np.stack([room(d, 1, .62, 80, 1500), room(d, 1, .60, 80, 1500)], 1)-.55*d[:, None]; o += w/np.abs(w).max()*.8
    for side, s, k in ((-.8, 1.0, .5), (.8, 0, .46), (0, 2.2, .4)): x = run(load('L_windflow'), s, np.full(int(8.9*SR), k)); lay(o, fade(rms(tone(x, 170, 1100)), (0, 0), (2.4, 1), (5.5, .8), (8.8, 0)), .05, .050, side)
    for c in 0, 1: o[:, c] += rms(tone(r.normal(size=len(o)), 1800, 6000))*np.interp(np.arange(len(o))/SR, (0, 3, 5.5, 8.8), (0, .0075, .006, 0))
    o[:, 0] += boom(9, 49, 49, 1, .35)*.07; o[:, 1] += boom(9, 49.4, 49.4, 1, .35)*.07; return fade(np.tanh(peak(o)*1.2), (0, 1), (6.5, 1), (8.98, 0)), .8
@clip
def Lamp_Snuff():                       # the flame flutters and goes at 0.38 s
    r, o = np.random.default_rng(893), new(.8); x = peak(tone(run(load('L_firewind'), 1.0, np.full(int(.5*SR), 1.3)), 120, 5000)); f = np.abs(np.sin(2*np.pi*np.cumsum(line(.5, (0, 9), (.38, 24), (.5, 24)))/SR))**.8; put(o, x*f*line(.5, (0, .15), (.12, .7), (.34, 1), (.40, .1), (.5, 0)), 0, .9)
    y = peak(tone(pitch(cut(load('L_torch'), .1, .9), 1.7), 180, 5500)); put(o, fade(y, (0, 0), (.03, 1), (.12, .5), (.4, 0), (2, 0)), .36, .75); put(o, boom(.16, 150, 90, 14, 24), .37, .22); put(o, fade(peak(tone(cut(load('b_1486'), 2, 2.4), 2500, 9000)), (0, 0), (.05, 1), (.35, 0), (1, 0)), .42, .07); return fade(np.tanh(peak(o)*1.5), (0, 0), (.02, 1), (.6, 1), (.798, 0)), .75
@clip
def Book_Fall():                        # flat on the boards at 0.05 s; it opens, and the pages settle
    j, o = load('F_jtoss'), new(.8); put(o, dry(hit(j, 5.98, 6.02, .4, .9), 10), .05, .9); put(o, tone(hit(load('F_journal'), 7.20, 7.26, .3, .85), 70, 7000), .05, .7); put(o, dry(tone(plank(0, .8, .24), 80, 2600), 10), .05, 1); put(o, dry(tone(hit(load('L_carton'), 0, .1, .25, 1.1), 60, 800), 12), .05, .7)
    put(o, dry(tone(hit(j, 9.86, 9.90, .25, 1.05), 200, 8000), 14), .19, .26); put(o, fade(peak(tone(pitch(cut(j, 9.6, 10.1), 1.1), 900, 9000)), (0, 0), (.1, 1), (.42, 0), (2, 0)), .22, .13); return fade(np.tanh(peak(o)*1.9), (0, 1), (.5, 1), (.798, 0)), .86
@clip
def Fire_Row():                         # a row of candles catches, one after the other but all within 0.25 s
    r, o = np.random.default_rng(895), new(1.2); f, b = load('L_torch'), load('L_fireburst')
    for t, k, g in ((0, 1.35, .5), (.05, 1.15, .7), (.10, 1.45, .55), (.15, 1.0, .9), (.21, 1.25, .6)): put(o, tone(hit(load('L_wood_sawdust'), 1.75, 1.78, .02, r.uniform(1, 1.4)), 1500, 12000), t, .10); put(o, fade(peak(tone(pitch(cut(f, .08, 1.0), k), 90, 5500)), (0, 0), (.04, 1), (.2, .5), (.6, 0), (2, 0)), t, .6*g)
    put(o, fade(peak(tone(pitch(cut(b, 1.8, 3.5), 1.7), 80, 4500)), (0, 0), (.10, 1), (.35, .4), (.95, 0), (2, 0)), .03, .6); return fade(np.tanh(peak(o)*1.6), (0, 1), (.8, 1), (1.198, 0)), .8
# ---- the storage room. Bare_Foot_1 to _4: one wet bare foot on stone, at 0.01 s. PassageScare plays them where she is, so there is hardly any room in them
def bare(i):
    k = (1, .92, 1.07, .97)[i]; o = new(.42); put(o, dry(tone(hit(load('F_slap'), .93, .99, .12, .74*k), 180, 6500), 30), .01, 1); put(o, thump(.16, 125*k, 62, 26), .01, .85)        # the ball of the foot, and her weight on it
    put(o, dry(tone(hit(load('L_bodyslam'), .10, .16, .14, .9*k), 60, 700), 26), .012, .6)
    n = noise0(1890+i, .10, 900, 7000); put(o, n*np.linspace(1, 0, len(n))**2, .012, .20); n = noise0(1895+i, .07, 1400, 8000); put(o, n*np.sin(np.linspace(0, np.pi, len(n)))**2, .085+.008*i, .13)     # wet: it squelches, and comes off the stone again
    return shape(np.tanh(peak(room(o, .10, 2.0, 120))*1.8)[:int(.42*SR)], (0, 1), (.28, .8), (.418, 0)), .8
for i in range(4): CLIPS[f'Bare_Foot_{i+1}'] = lambda i=i: bare(i)
# ---- Scene 0: the house, the television, the man at the door. Everything outside is heard through a wall
def made(n): w = wave.open(f'{OUT}/{n}.wav'); x = np.frombuffer(w.readframes(w.getnframes()), '<i2')/32768.; return x.reshape(-1, w.getnchannels()).mean(1)          # one of the game's own finished sounds
def noise0(seed, s, lo, hi): return peak(tone(np.random.default_rng(seed).normal(size=int(round(s*SR))), lo, hi))
def wall(x, hi=700, air=.05): return tone(x, 30, hi)+tone(x, hi, 5000)*air          # what comes through brick and plaster
def thump(s, f0, f1, decay): t = np.arange(int(s*SR))/SR; return np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t*30))/SR)*np.exp(-t*decay)*np.clip(t/.0015, 0, 1)
def around(seed, s, a, b, n=6):         # a slow wander between a and b that ends where it began
    r = np.random.default_rng(seed); t = np.arange(int(round(s*SR)))/(s*SR); x = sum(r.normal()/k*np.sin(2*np.pi*(k*t+r.random())) for k in range(1, n+1)); x = (x-x.min())/(x.max()-x.min()); return a+(b-a)*x
def endless(seed, s, lo, hi):           # noise whose end runs into its start
    n = int(round(s*SR)); f = np.maximum(np.fft.rfftfreq(n, 1/SR), 1e-3); X = np.fft.rfft(np.random.default_rng(seed).normal(size=n))/(1+(lo/f)**4)/(1+(f/hi)**4); return peak(np.fft.irfft(X, n))
@clip
def Rain_House():                       # a loop, about 14 s: rain on the roof and against the window, from inside
    x = peak(load('L_rain')); y = seam(tone(x, 120, 6000), 1.0, 15.0, .9); n = len(y); q = n/SR; o = y/np.sqrt((y*y).mean())*.5*around(4001, q, .75, 1); o += endless(4002, q, 90, 420)*2.2*around(4003, q, .6, 1); r = np.random.default_rng(4004)
    for _ in range(170): ring(o, noise0(int(r.integers(1e9)), .03, r.uniform(500, 1400), r.uniform(2200, 5200))*np.exp(-np.arange(int(.03*SR))/SR*r.uniform(120, 260)), r.uniform(0, q), r.uniform(.15, .8))      # drops on the pane
    return np.tanh(o/5), .5
@clip
def Clock_Tick():                       # a loop of exactly 2 s: tick at 0, tock at 1 s
    c, o = load('L_clock'), new(2)
    for t, a, k, g in ((0, 1.0, .92, 1), (1, 2.0, .80, .85)): ring(o, tone(hit(c, a-.05, a+.12, .16, k), 200, 9000), t, g)
    return o, .55
@clip
def Fridge_Hum():                       # a loop, 6 s
    t = np.arange(6*SR)/SR; o = sum(a*np.sin(2*np.pi*f*t+p) for f, a, p in ((50, 1, 0), (100, .8, 1), (150, .25, 2), (200, .3, .5), (300, .12, 1.5), (401, .05, .2))); return o*around(4011, 6, .85, 1)+endless(4012, 6, 80, 900)*.35, .4
def thunder(seed, s, k):                # far off: no crack, only what rolls on behind it
    r = np.random.default_rng(seed); o = new(s); e = new(s); t = np.arange(len(o))/SR
    for _ in range(9): a = r.uniform(.1, s*.55); e += np.exp(-np.maximum(t-a, 0)*r.uniform(1.1, 2.6))*np.clip((t-a)/r.uniform(.08, .4), 0, 1)*r.uniform(.3, 1)*np.exp(-a*.35)
    o = (noise0(seed+1, s, 28, 110)[:len(o)]*1.0+noise0(seed+2, s, 90, 340)[:len(o)]*.40*k)*e; return shape(np.tanh(peak(o)*1.8), (0, 0), (.15, 1), (s-1.2, .7), (s-.002, 0))
CLIPS['Thunder_Far_1'] = lambda: (thunder(4021, 6.5, 1), .8); CLIPS['Thunder_Far_2'] = lambda: (thunder(4031, 5.5, .6), .7)
@clip
def House_Dread():                      # a loop, 16 s: hardly a sound, more a pressure. Two notes that don't agree, and air
    s = 16; t = np.arange(s*SR)/SR; w = lambda f: 2*np.pi*round(f*s)/s*t; o = .9*np.sin(w(36.7)+.5*np.sin(w(.125)))+.8*np.sin(w(38.9))+.45*np.sin(w(55.1)+.8*np.sin(w(.0625)))*around(4041, s, .1, 1)+.16*np.sin(w(116.5)+.6*np.sin(w(.1875)))*around(4042, s, 0, 1)**2+.12*np.sin(w(123.4))*around(4043, s, 0, 1)**2
    return o+endless(4044, s, 160, 520)*.55*around(4045, s, 0, 1)**2, .7
@clip
def Remote_Click(): c = load('L_click'); o = new(.16); put(o, hit(c, 1.45, 1.6, .05, 1.1), 0, 1); put(o, hit(c, 1.65, 1.8, .05, .95), .075, .6); return tone(o, 400, 9000), .5
@clip
def TV_On():                            # relay, the tube takes its charge, the whine climbs out of hearing
    o = new(1.4); b = load('L_relay'); put(o, hit(b, .15, .35, .14, .8), 0, 1); put(o, thump(.35, 130, 52, 14), .004, .9); t = np.arange(int(1.3*SR))/SR; z = np.sin(2*np.pi*50*t)+.6*np.sin(2*np.pi*100*t+1)+.35*np.sign(np.sin(2*np.pi*50*t)); put(o, peak(tone(z, 40, 1500))*np.exp(-t*3.2), .02, .5)
    f = 3000+4800*(1-np.exp(-t*4)); put(o, np.sin(2*np.pi*np.cumsum(f)/SR)*np.clip(t/.2, 0, 1)*np.exp(-t*1.6), .05, .035); put(o, noise0(4051, 1.2, 900, 8000)*line(1.2, (0, 0), (.25, .3), (1.2, 1)), .15, .22); return shape(o, (0, 1), (1.2, 1), (1.398, 0)), .8
@clip
def TV_Glitch():                        # exactly 2 s of a station that won't come in. Stops dead, for a voice to begin
    r = np.random.default_rng(4061); o = new(2.0); s, g, a, h, d = load('L_lwstatic'), load('L_glitchnoise'), load('L_walkman'), load('L_heavyglitch'), load('L_digital'); t = 0.
    while t < 1.96:
        n = min(r.choice((.05, .08, .12, .19, .27)), 2-t); k = r.integers(7); q = r.uniform(0, .5)
        x = cut(noise0(int(r.integers(1e9)), n+.02, 500, 9000), 0, n, .001, .002)*.8 if k < 3 else peak(cut(s, r.uniform(1, 25), 30, .001, .01)[:int(n*SR)]) if k < 5 else peak(cut(g, q, 1.5, .001, .01)[:int(n*SR)]) if k == 5 else peak(cut(h, q, .95, .001, .01)[:int(n*SR)])
        put(o, x, t, r.uniform(.45, 1)); t += n
    for t0, l, f0, f1 in ((.18, .22, 900, 3100), (.74, .16, 2600, 700), (1.22, .30, 400, 2300), (1.70, .14, 3300, 1500)): m = int(l*SR); put(o, np.sin(2*np.pi*np.cumsum(np.linspace(f0, f1, m))/SR)*np.hanning(m), t0, .30)
    put(o, peak(cut(a, .02, 1.2, .002, .2)), .45, .5); put(o, peak(cut(d, .1, .6, .002, .1)), 1.40, .5); return speaker(shape(np.tanh(o*1.4), (0, 1), (1.985, 1), (1.998, 0))), .75
@clip
def TV_Static(): return speaker(np.concatenate([(x := endless(4071, 5, 300, 9000)*around(4072, 5, .8, 1)), x[:SR]]))[SR//2:SR//2+5*SR], .5         # a loop, 5 s
@clip
def TV_Off(): o = new(.8); put(o, hit(load('L_relay'), .15, .35, .12, .7), 0, 1); put(o, thump(.4, 95, 40, 12), .003, .8); t = np.arange(int(.6*SR))/SR; put(o, np.sin(2*np.pi*np.cumsum(5200*np.exp(-t*5)+90)/SR)*np.exp(-t*7), .01, .18); put(o, noise0(4081, .4, 1500, 9000)*np.exp(-np.arange(int(.4*SR))/SR*14), .02, .25); return shape(o, (0, 1), (.7, 1), (.798, 0)), .75
@clip
def Van_Arrive():                       # a diesel comes up the road, stops outside and idles; the engine dies at 5.6 s, and a door shuts at 7.2 s
    d = load('L_dodge'); o = new(8.5); k = line(6.1, (0, 1.75), (1.6, 1.55), (2.7, 1.12), (3.3, 1.0), (5.55, 1.0), (5.75, .55), (6.1, .2)); e = peak(tone(run(d, 24, k), 30, 1600)); put(o, e*line(6.1, (0, .02), (1.2, .22), (2.4, .85), (3.1, .8), (3.6, .62), (5.5, .60), (5.75, .5), (5.95, .1), (6.1, 0)), 0, 1)
    put(o, noise0(4091, 3.2, 250, 2200)*line(3.2, (0, .1), (1.6, .8), (2.7, 1), (3.0, .3), (3.2, 0)), 0, .32); put(o, tone(peak(pitch(made('Car_Door_Shut'), .85)), 30, 1500), 7.2, .8); put(o, thump(.3, 90, 45, 16), 7.2, .5); return shape(wall(o, 520, .10), (0, 0), (.4, 1), (8.2, 1), (8.498, 0)), .75
@clip
def Steps_Porch():                      # four heavy steps up to the door: 0.05, 0.85, 1.62 and 2.45 s
    o = new(3.2); s, q = load('L_bodyslam'), load('L_wood_sawdust'); r = np.random.default_rng(4101)
    for t, g in ((.05, .55), (.85, .7), (1.62, .85), (2.45, 1)): put(o, tone(hit(s, .08, .13, .28, .62), 35, 600), t, g); put(o, thump(.2, 85, 50, 26), t, .6*g); put(o, tone(hit(q, 1.75, 1.78, .10, .8), 150, 1800), t+.07, .22*g); put(o, noise0(int(r.integers(1e9)), .14, 500, 2600)*np.exp(-np.arange(int(.14*SR))/SR*30), t+.02, .16*g)
    return wall(o, 650, .16), .7
HITS = ((0, .06), (.19, .27), (.42, .50), (.58, .68), (.83, .93))        # the five blows in the recording of a man pounding on a wooden door
def blow(i, k, n=.26): return hit(load('L_pound'), *HITS[i], n, k)
def leaf(o, t, g, rattle):              # one blow on the front door: the fist, the boards, and everything loose on it
    return [put(o, thump(.22, 150, 68, 20), t, .55*g), put(o, tone(hit(load('L_metalpiece'), 0, .12, .16, 1.7), 900, 7000), t+.012, .16*rattle), put(o, tone(hit(load('L_latch'), 0, .02, .12, .75), 300, 6000), t+.02, .5*rattle), put(o, tone(hit(load('L_creepy'), .1, .3, .22, 1.7), 200, 2600), t+.006, .22*rattle)]
def knuckles(o, t, g, k): put(o, tone(blow(1, 1.55*k, .10), 260, 5200), t, g); put(o, tone(noise0(int(t*1e5)+7, .03, 700, 3200)*np.exp(-np.arange(int(.03*SR))/SR*190), 500, 4000), t, .5*g); put(o, thump(.12, 240, 165, 42), t, .55*g)
@clip
def Knock_1():                          # three, polite
    o = new(1.7); [knuckles(o, t, g, k) for t, g, k in ((.004, .9, 1), (.36, .8, .97), (.72, 1, 1.02))]; return shape(o, (0, 1), (1.4, 1), (1.698, 0)), .42
@clip
def Knock_2():                          # four, firm
    o = new(1.7)
    for t, g, k in ((.004, .9, .92), (.29, .9, .9), (.58, 1, .93), (.86, 1, .88)): knuckles(o, t, g, k); leaf(o, t, .35*g, .12)
    return shape(o, (0, 1), (1.4, 1), (1.698, 0)), .60
@clip
def Knock_3():                          # five with the side of the fist
    o = new(1.8)
    for i, (t, g) in enumerate(((.004, .85), (.23, .9), (.45, .9), (.67, 1), (.88, 1))): put(o, blow(i, 1.08), t, g); leaf(o, t, .7*g, .35)
    return shape(np.tanh(peak(o)*1.6), (0, 1), (1.5, 1), (1.798, 0)), .78
def pound(times, drive, level):
    o = new(times[-1][0]+.75)
    for t, i, k, g in times: put(o, blow(i, k, .34), t, g); leaf(o, t, 1.0*g, .9)
    return shape(np.tanh(peak(o)*drive), (0, 1), (times[-1][0]+.45, 1), (times[-1][0]+.748, 0)), level
CLIPS['Pound_1'] = lambda: pound(((.004, 1, .94, .9), (.21, 2, .92, .95), (.40, 3, .95, .9), (.61, 4, .90, 1), (.80, 2, .94, .95), (1.0, 1, .88, 1)), 2.4, .90)
CLIPS['Pound_2'] = lambda: pound(((.004, 4, .86, 1), (.17, 1, .90, .9), (.33, 2, .86, 1), (.50, 3, .90, .95), (.66, 4, .84, 1), (.85, 2, .88, .95), (1.02, 1, .84, 1), (1.30, 4, .74, 1.25)), 3.6, .97)
@clip
def Latch_Open():                       # the latch at 0, then the door comes open on a dry hinge
    o = new(1.5); put(o, tone(hit(load('L_latch'), 0, .02, .30, .8), 120, 9000), 0, 1); put(o, tone(hit(load('L_latch'), 0, .02, .16, 1.3), 300, 9000), .035, .4); put(o, thump(.15, 140, 80, 30), .02, .4); c = load('L_creak'); i = 2.25; put(o, peak(run(c, i, line(1.1, (0, 1.5), (.5, 1.25), (1.1, 1.0))))*line(1.1, (0, 0), (.08, .8), (.7, .6), (1.1, 0)), .16, .5); put(o, noise0(4131, 1.1, 90, 700)*line(1.1, (0, 0), (.4, 1), (1.1, 0)), .15, .16); return shape(o, (0, 1), (1.2, 1), (1.498, 0)), .75
@clip
def Crowbar_Swing(): s = load('L_swing'); o = new(.45); m = int(.44*SR); put(o, noise0(4141, .44, 180, 1500)*np.exp(-((np.arange(m)/SR-.21)/.075)**2), 0, 1); put(o, noise0(4142, .44, 1200, 5000)*np.exp(-((np.arange(m)/SR-.235)/.045)**2), 0, .35); put(o, tone(hit(s, 0, .4, .2, .8), 100, 6000), .12, .45); return o, .8
@clip
def Blow():                             # a crowbar across the head, and the world stops: steel, bone and flesh at 0.004 s; the iron rings on in his skull
    o = new(1.3); c = load('L_crowbar')
    put(o, tone(hit(load('L_ironthick'), 0, .02, .30, .55), 350, 9000), .004, 1.1); put(o, tone(hit(c, .2, .35, .22, .9), 300, 9000), .004, .7)       # the bar
    put(o, tone(hit(load('L_branch'), 0, .06, .11, .72), 350, 5500), .010, .75); put(o, tone(hit(load('L_wood_sawdust'), 1.75, 1.78, .05, .7), 300, 5000), .006, .4)       # what gives way
    put(o, tone(hit(load('L_punchgrit'), 0, .06, .30, .9), 110, 7000), .004, .7); put(o, tone(peak(cut(load('L_shovelgore'), .42, .80, .004, .25)), 180, 5000), .03, .30)       # flesh
    put(o, thump(.30, 135, 55, 18), .004, .22)
    put(o, shape(tone(peak(cut(load('L_metalbody'), .43, 1.70, .01, .3)), 700, 6000), (0, 0), (.05, 1), (.5, .5), (1.27, 0)), .02, .34)
    return shape(np.tanh(peak(o)*2.0), (0, 1), (.8, .8), (1.298, 0)), .97
@clip
def Body_Fall():                        # knees at 0.03 s, the rest of him at 0.34 s, an arm at 0.62 s
    o = new(1.4); s = load('L_bodyslam')
    for t, k, g in ((.03, .8, .55), (.34, .58, 1), (.62, 1.1, .35)): put(o, tone(hit(s, .08, .13, .32, k), 35, 1500), t, g); put(o, thump(.3, 95*k, 42, 15), t, .7*g); put(o, tone(blow(2, .6*k+.2, .25), 50, 900), t, .4*g)
    return wall(shape(o, (0, 1), (1.1, 1), (1.398, 0)), 900, .2), .8
@clip
def Taken():                            # 7 s, heard by a man who is hardly there: dragged over boards, then gravel; the van's door slides and slams at 3.6 s; it drives away
    o = new(7); d = load('L_dodge'); r = np.random.default_rng(4161); z = load('L_garage')
    for t, l, lo, hi, g in ((.1, .75, 80, 700, .8), (1.05, .75, 80, 700, .75), (2.0, .85, 200, 1600, .6)): m = int(l*SR); put(o, noise0(int(r.integers(1e9)), l, lo, hi)*np.hanning(m)*(.6+.4*np.interp(np.arange(m), np.arange(0, m+900, 900), r.uniform(0, 1, len(np.arange(0, m+900, 900))))), t, g); put(o, thump(.2, 80, 45, 18), t+l*.9, .4)
    put(o, peak(cut(z, 9.0, 9.75, .05, .05)), 2.95, .75); put(o, hit(load('L_creepy'), .1, .3, .7, .8), 3.6, .95); put(o, thump(.5, 85, 38, 9), 3.6, .9); put(o, tone(peak(pitch(made('Car_Door_Shut'), .85)), 30, 1500), 4.15, .5)
    e = peak(tone(run(d, 9.0, line(2.9, (0, 1), (.6, 1), (1.4, 1.35), (2.0, 1.2), (2.9, 1.6))), 30, 1400)); put(o, e*line(2.9, (0, 0), (.15, .8), (1.3, .9), (2.9, 0)), 4.1, .8); f = line(7, (0, 900), (3.5, 620), (7, 220)); a, b, c = tone(o, 30, 900), tone(o, 30, 500), tone(o, 30, 240); q = np.arange(len(o))/len(o); o = a*np.clip(1-2*q, 0, 1)+b*(1-np.abs(2*q-1))+c*np.clip(2*q-1, 0, 1); return shape(o, (0, .9), (4.5, .8), (6.9, 0), (7, 0)), .72
@clip
def Sofa_Rise():                        # springs and cloth
    o = new(1.4); s = load('L_creak'); put(o, noise0(4171, 1.1, 300, 2600)*line(1.1, (0, 0), (.15, .7), (.4, .3), (.65, .9), (1.1, 0)), .05, .30); put(o, tone(peak(run(s, 6.05, line(.7, (0, .55), (.7, .75)))), 180, 2600)*line(.7, (0, 0), (.1, 1), (.7, 0)), .1, .35); put(o, thump(.25, 90, 55, 20), .62, .45); return shape(o, (0, 1), (1.2, 1), (1.398, 0)), .5
# ---- scene 3, the church. Church_Scare: something comes down (0 to 0.22 s), it is on their face, and screams until 1.42 s, coming closer at 0.66 and 1.08. Then nothing but ringing ears.
# The times are the ones of CeilingScare. A little girl howling, played slower and doubled, is the voice; an owl and an orc roughen it
@clip
def Church_Scare():
    o = new(4.6); H, E = .22, 1.42; n = int((E-H)*SR); s = np.arange(n)/SR
    put(o, peak(pitch(load('L_swing'), .55)), 0, .5); put(o, peak(cut(load('b_1400'), 10.45, 10.75, .02, .02))[::-1], .0, .35)
    v = new(E-H); g = lambda name, a, k: peak(pitch(cut(load(name), a, a+(E-H)*k+.05, .004, .02), k))
    put(v, g('b_1663', .10, .80), 0, 1.0); put(v, g('b_1662', .20, .62), 0, .85); put(v, g('b_1663', .13, 1.19), .01, .55); put(v, g('b_1400', 5.2, .74), .0, .6); put(v, g('L_orc', .1, 1.25), .0, .55)
    v = np.tanh(peak(v)*3.2)*(1+.45*np.sin(2*np.pi*67*s+2*np.sin(2*np.pi*9*s)))          # 67 beats a second: what makes a scream sound like one
    v *= np.interp(s, (0, .30, .43, .46, .72, .85, .88, 1.19, 1.2), (.95, .80, .62, 1, .85, .68, 1.1, 1.25, 0)); put(o, band(v, 160, 12000), H, .95)
    put(o, peak(cut(load('L_slasher'), 0, 1.0, .001, .4)), H, 1.0); put(o, peak(cut(load('L_paranoia'), 0, 1.15, .001, .2)), H, .8); put(o, thump(.7, 70, 34, 6), H, .9)
    for t, k in ((.66, 1.05), (1.08, .85)): put(o, peak(pitch(load('L_grit'), k)), t, .55); put(o, peak(cut(load('L_slasher'), 0, .3, .001, .15)), t, .5)
    o = np.tanh(peak(o)*2.3); o[int(E*SR):] = 0
    q = np.arange(int(3.0*SR))/SR; put(o, (np.sin(2*np.pi*3950*q)+.5*np.sin(2*np.pi*4015*q))*np.minimum(q/.02, 1)*np.exp(-q*1.5), E, .035); return o, .98
# Necklace_Laid: a chain running into a metal cup (0 to 0.8 s), and the cup rings on. Offering's Lower Time follows it
@clip
def Necklace_Laid():
    o = new(3.2); c = peak(load('b_0361')); put(o, peak(cut(c, .12, .85, .05, .25)), .05, .28); hit = peak(cut(load('L_spade'), 0, .3, .001, .2))
    def ring(f, d, g): q = np.arange(int(2.4*SR))/SR; return sum(a*np.sin(2*np.pi*f*k*q+k)*np.exp(-q*d*(.6+.5*k)) for k, a in ((1, 1), (1.006, .8), (2.71, .45), (5.18, .2)))*np.minimum(q/.001, 1)*g
    for t, g in ((.10, .3), (.22, .22), (.31, .34), (.43, .2), (.52, .3), (.66, .25), (.80, 1)): put(o, ring(1240, 1.9, g), t, .16); put(o, pitch(hit, 1.25), t, .10*g)
    return band(o, 200, 11000), .6
# ---- scene 3, Lenora's grave. Both are made only from sounds the game already has, so they need no recordings. Grave_Breath: somebody breathes out, once, slowly, close behind the player.
# Grave_Hit: they turn round and she is there (0 s). Nothing moves; then her joints give at .42, .68 and .90, she snatches at 1.10, and it is cut off dead as her hand is on their eyes at 1.26, and only the ears ring.
# Those are BehindScare's Jerks, Grab At and Stare Time. No voice in it: the scream is the church's
@clip
def Grave_Breath():
    b = made('Tomb_Scare'); x = pitch(cut(b, 1.15, 2.40, .18, .40), .80); o = new(1.7); put(o, peak(tone(x, 110, 4200)), .05, 1); put(o, noise0(1871, 1.3, 700, 3800)*line(1.3, (0, 0), (.35, .7), (.7, 1), (1.3, 0)), .1, .16); return o, .55
@clip
def Grave_Hit():
    o = new(3.3); E = 1.26; n = int(E*SR); s = np.arange(n)/SR; crack = made('Shade_Crack')
    put(o, cut(made('Shade_Snuff'), .69, .69+.9, .0005, .3), 0, 1.0); put(o, thump(.55, 92, 40, 5), 0, .7); put(o, hit(crack, .44, .56, .25, 1.15), 0, .8)
    v = np.zeros(n)
    for f, g in ((1244.5, 1), (1318.5, .95), (1396.9, .9), (1864.7, .6), (1975.5, .6), (2637, .3)):      # strings, a half-tone apart, bowed as hard as they go
        w = 2*np.pi*f*s+.35*np.sin(2*np.pi*6.3*s+f); v += g*sum(np.sin(k*w)/k for k in range(1, 7))
    v *= 1+.35*noise0(1872, E, 30, 220); v = peak(v)*np.interp(s, (0, .003, .18, .40, .90, 1.10, E), (0, 1, .7, .14, .24, .50, 1.7)); put(o, tone(v, 500, 9000), 0, .62)
    for t, k, g in ((.42, .80, .30), (.455, 1.5, .18), (.68, .92, .34), (.70, 1.7, .16), (.735, 1.25, .16), (.90, .72, .42), (.93, 1.4, .22)): put(o, hit(crack, .44, .56, .10, k), t, g)      # bones, dry and close
    for t in (.42, .68, .90): put(o, thump(.16, 70, 42, 18), t, .30)
    q = noise0(1873, E-1.02, 250, 3200); put(o, q*np.linspace(0, 1, len(q))**1.5, 1.02, 1.5)               # cloth, coming
    o = np.tanh(peak(o)*2.2); o[n-int(.003*SR):n] *= np.linspace(1, 0, int(.003*SR)); o[n:] = 0
    q = np.arange(int(1.9*SR))/SR; put(o, (np.sin(2*np.pi*3950*q)+.5*np.sin(2*np.pi*4015*q))*np.minimum(q/.02, 1)*np.exp(-q*2.2), E, .025); return o, .97
# ---- scene 4, the last tomb. Tomb_Scare was the sound of the doctor sitting up, a scare taken out on 2027-01-02. The game no longer plays it, but Grave_Breath is cut from it, so keep it. the mirror comes off the stone (0 s), somebody breathes on it (1.15 to 2.7), the torch dies (2.75), cloth and bones move in the dark, it comes back (3.6),
# and he breathes in, so hard that it is a scream (4.15 to 4.95). Then nothing; he lies down again at 5.3
def pane(f, d, g, n=1.2):               # a small piece of glass or silver that is touched
    q = np.arange(int(n*SR))/SR; return sum(a*np.sin(2*np.pi*f*k*q+k)*np.exp(-q*d*(.7+.4*k)) for k, a in ((1, 1), (1.59, .6), (2.76, .5), (4.1, .25)))*np.minimum(q/.0006, 1)*g
@clip
def Tomb_Scare():
    o = new(8.2); r = np.random.default_rng(44)
    for t, f, g in ((.03, 3100, .5), (.09, 4400, .3), (.17, 3650, .35), (.31, 5200, .16)): put(o, pane(f, 16, g), t, .05)
    put(o, noise0(441, .45, 1800, 7000)*line(.45, (0, 0), (.05, 1), (.4, .3), (.45, 0)), .02, .035)                 # silver over stone
    b = load('b_2195'); put(o, band(peak(pitch(cut(b, 1.22, 2.50, .15, .35), .82)), 90, 5200), 1.15, .34)            # out, slowly, on the glass
    c = peak(load('L_latch')); [put(o, pitch(c, k), t, g) for t, k, g in ((2.42, 2.6, .06), (2.58, 2.9, .05), (2.75, 2.2, .16), (3.60, 2.3, .16))]
    d = load('F_drag'); put(o, shape(peak(pitch(cut(d, 4.20, 5.00, .02, .1), .95)), (0, .3), (.4, 1), (.8, .5)), 2.82, .22)
    k = load('L_icecrack')
    for t, a in ((2.95, .1), (3.05, .5), (3.12, .9), (3.24, 1.3), (3.37, 1.6)): put(o, peak(pitch(cut(k, a, a+.06, .001, .03), .8)), t, r.uniform(.16, .30))      # his back, one bone after the other
    E, H = 4.95, 4.15; v = new(E-H); n = len(v); s = np.arange(n)/SR; fit = lambda x: np.interp(np.linspace(0, len(x)-1, n), np.arange(len(x)), x)
    put(v, fit(peak(cut(load('L_gasp'), .20, .72, .004, .05))), 0, .9); put(v, fit(peak(cut(load('L_wail'), 12.0, 13.1, .02, .02))[::-1]), 0, .8); put(v, fit(peak(cut(load('L_orc'), .1, 1.0, .02, .02))[::-1]), 0, .7)
    put(v, noise0(442, E-H, 500, 6000)*np.linspace(.35, 1, n), 0, .35); v = np.tanh(peak(v)*3)*(1+.5*np.sin(2*np.pi*43*s))*np.interp(s, (0, .03, .25, .78, .80), (.4, 1, .85, 1.3, 1)); put(o, band(v, 110, 9500), H, .95)
    put(o, peak(cut(load('L_paranoia'), 0, .8, .001, .2)), H, .75); put(o, peak(cut(load('L_slasher'), 0, .8, .001, .3)), H, .8); put(o, thump(.6, 58, 30, 6), H, .9)
    a = int(H*SR); o[a:] = np.tanh(peak(o[a:])*2.2); o[int(E*SR):] = 0
    put(o, band(peak(pitch(cut(d, 6.80, 7.55, .1, .3), .8)), 60, 2600), 5.3, .10); return o, .98
@clip
def Mirror_Laid():                      # silver slides into a gold cup, and its foot meets the bottom at 0.8 s. Offering's Lower Time follows it
    o = new(2.8); put(o, noise0(443, .75, 1500, 8000)*line(.75, (0, 0), (.15, .5), (.6, 1), (.75, .2)), .05, .03)
    for t, f, g in ((.22, 2900, .3), (.41, 3350, .25), (.63, 3000, .35), (.80, 1180, 1), (.803, 3240, .6), (.93, 3240, .22), (1.0, 1190, .15)): put(o, pane(f, 2.4 if f < 2000 else 9, g, 1.9), t, .17)
    put(o, peak(cut(load('L_spade'), 0, .3, .001, .2)), .80, .10); return band(o, 200, 12000), .55
@clip
def Desk_Bell():                        # one press of the bell on the reception desk. It strikes at 0.01 s, as the button is down, and rings out. Dull with age, in an empty hall
    o = new(4.5); x = load('b_2532'); i = np.argmax(np.abs(x) > .3)/SR; put(o, tone(cut(x, i-.002, i+4.4, .001, .5), 300, 7500), .008)
    return fade(np.tanh(peak(room(peak(o), .22, 1.7, 250, 4200))*2.2), (0, 1), (2.5, 1), (4.498, 0)), .8
def ending():
    for n, f in CLIPS.items():
        if not ONLY or n in ONLY.split(','): save(n, *f())
if ONLY and set(ONLY.split(',')) <= set(CLIPS): ending(); sys.exit()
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
# Shade_Crack: a neck breaking in three jerks, at 0, 0.28 and 0.46 s, with the bones grinding in between. Not used now
r = np.random.default_rng(152); o = np.zeros(int(1.5*SR)); ice, stab, whip, axe, branch = (peak(load(n)) for n in ('L_icecrack', 'L_dagger', 'L_whip', 'L_axe', 'L_branch'))
def blow(x, a, b, n):                    # the loudest hit between a and b, from just before its peak, n seconds long
    n = min(n, b-a-.01); x = x[int(a*SR):int(b*SR)]; i = max(0, int(np.argmax(np.abs(x[:len(x)-int(n*SR)])))-int(.002*SR)); return cut(peak(x[i:i+int(n*SR)]), 0, n, .0005, n*.5)
def pop(t, k, g): put(o, peak(pitch(blow(ice, *(lambda a: (a, a+.35))(r.uniform(0, 1.7)), .035), k)), t, g)       # one small joint
for t, g, k in ((0, .55, 1.15), (.28, .7, 1.0), (.46, 1.25, .78)):
    put(o, peak(pitch(blow(whip, 0, len(whip)/SR, .05), k*.8)), t, g*.8); put(o, peak(pitch(blow(stab, *((1.05, 1.5) if g < 1 else (3.9, 4.4)), .16), k)), t+.003, g*.75); put(o, peak(pitch(blow(branch, 0, .3, .14), k*1.3)), t+.006, g*.55)
    for d in np.cumsum(r.uniform(.006, .02, 5 if g < 1 else 11)): pop(t+d, r.uniform(.7, 1.2)*k, g*r.uniform(.3, .65))
for t in np.arange(.07, .27, .034): pop(t, r.uniform(1.1, 1.6), r.uniform(.10, .22))
for t in np.arange(.33, .45, .020): pop(t, r.uniform(1.0, 1.5), r.uniform(.16, .30))
put(o, peak(pitch(blow(axe, 2.3, 3.2, .45), .82)), .462, .75); t = np.arange(len(o))/SR-.46; o += np.where(t > 0, np.sin(2*np.pi*(46*t+1.6*(1-np.exp(-t*18))))*np.exp(-np.maximum(t, 0)*11), 0)*.8      # flesh and weight under the last one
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
ending()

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
ending()

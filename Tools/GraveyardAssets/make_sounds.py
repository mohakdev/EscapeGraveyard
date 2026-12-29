"""Synthesised sounds. Run: Blender -b -P make_sounds.py -- OUTDIR   (Blender is only used for its Python and numpy)"""
import numpy as np, wave, sys, os
OUT = sys.argv[sys.argv.index('--')+1]; os.makedirs(OUT, exist_ok=True); SR = 44100
def band(x, lo, hi):                    # keep only frequencies between lo and hi
    f = np.fft.rfftfreq(len(x), 1/SR); X = np.fft.rfft(x); X *= 1/(1+(lo/np.maximum(f, 1e-3))**4)/(1+(f/hi)**4); y = np.fft.irfft(X, len(x)); return y/np.abs(y).max()
def save(name, x):                      # x: samples, or (samples, 2) for stereo
    x = x/np.abs(x).max()*.85; ONLY = os.environ.get('ONLY', '')
    if ONLY and name not in ONLY.split(','): return
    with wave.open(f'{OUT}/{name}.wav', 'wb') as w: w.setnchannels(x.ndim); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
    print('sound', name, round(len(x)/SR, 2), 's')
# Stone_Grind: a heavy slab dragging, then landing. Matches SecretDoor's 5 second slide
r = np.random.default_rng(1); L = 6.5; t = np.arange(int(SR*L))/SR; n = len(t)
k = np.arange(0, L+.05, .05); judder = np.interp(t, k, r.uniform(.35, 1, len(k))); env = np.clip(t/.25, 0, 1)*np.clip((5.0-t)/.15, 0, 1)
x = (band(r.normal(size=n), 30, 110)*1.0+band(r.normal(size=n), 250, 900)*.45*judder+band(r.normal(size=n), 1800, 4200)*.12*judder**3)*env*(.6+.4*judder)
k = np.clip(t-5.0, 0, None); x += (t >= 5.0)*(np.sin(2*np.pi*46*k)*np.exp(-k*5)*1.5+band(r.normal(size=n), 60, 500)*np.exp(-k*9)*1.1)
save('Stone_Grind', x)
# Cult_Drone: seamless loop for the basement under the open grave. Low hum, far-off breath and a slow heartbeat
r = np.random.default_rng(6); L = 24; n = SR*L; t = np.arange(n)/SR; w = lambda f: 2*np.pi*round(f*L)/L*t      # whole cycles, so the ends meet
x = sum(a*np.sin(w(f)+.6*np.sin(w(m))) for f, a, m in ((41, .9, .125), (43.5, .7, .083), (61.5, .35, .167), (87, .16, .25)))
x += band(r.normal(size=n), 220, 620)*.55*np.clip(np.sin(w(1/6)), 0, 1)**2+band(r.normal(size=n), 25, 70)*.4
for b in np.arange(0, L, 2.0):
    for o, a in ((.3, 1.0), (.62, .7)): k = t-b-o; x += (k >= 0)*np.sin(2*np.pi*38*np.maximum(k, 0))*np.exp(-np.maximum(k, 0)*11)*np.clip(k/.012, 0, 1)*a*1.5
save('Cult_Drone', x)
# Wind: two stereo loops of different lengths, so together they take about 24 minutes to repeat. WindController blends them.
# All filtering is circular (FFT) and every slow movement does whole cycles, so the ends meet.
def slow(r, n, L, lo, hi, cycles):      # smooth random curve that loops: a few low harmonics, stretched to lo..hi
    t = np.arange(n)/n; x = sum(r.normal()/k**.6*np.sin(2*np.pi*(k*t+r.random())) for k in range(1, cycles+1)); x = (x-x.min())/(x.max()-x.min()); return lo+(hi-lo)*x
def howl(r, n, L, lo, hi, width):       # air whistling through railings: a narrow band of noise whose pitch slides
    f = slow(r, n, L, lo, hi, 9); f += (round(f.mean()*L)-f.mean()*L)/L; q = np.fft.fftfreq(n, 1/SR)
    z = np.fft.ifft(np.fft.fft(r.normal(size=n)+1j*r.normal(size=n))/(1+(q/width)**4)); return np.real(z/np.abs(z).max()*np.exp(2j*np.pi*np.cumsum(f)/SR))
def ear(x, r, amount=.5):               # widen: each side gets the sound plus its own slightly delayed copy
    return np.stack([x+amount*np.roll(x, int(r.uniform(300, 900))), x+amount*np.roll(x, -int(r.uniform(300, 900)))], 1)
# Wind_Bed: always there. Deep air with a soft hiss of pines far away
r = np.random.default_rng(21); L = 41; n = SR*L; g = slow(r, n, L, .45, 1, 7)
x = sum(np.stack([band(r.normal(size=n), a, b) for _ in 'LR'], 1)*(v*e)[:, None] for a, b, v, e in ((35, 120, .55, g), (110, 380, .9, g), (300, 900, .35, g**2), (1400, 4200, .07, slow(r, n, L, .3, 1, 11))))
save('Wind_Bed', x)
# Wind_Gust: fades in with each gust. Rushing air, moaning railings, dry branches
r = np.random.default_rng(34); L = 35; n = SR*L; g = slow(r, n, L, .35, 1, 12)
x = sum(np.stack([band(r.normal(size=n), a, b) for _ in 'LR'], 1)*(v*e)[:, None] for a, b, v, e in ((60, 240, .5, g), (220, 750, .9, g), (700, 1900, .28, g**2), (2300, 6500, .13, g*slow(r, n, L, .2, 1, 40))))
for lo, hi, w, v in ((255, 420, 7, .42), (430, 690, 10, .26), (800, 1180, 14, .10)): x += ear(howl(r, n, L, lo, hi, w)*slow(r, n, L, 0, 1, 10)**2*v, r)
save('Wind_Gust', x)
# Crickets: one insect per loop, mono, placed around the player by CricketChorus
def cricket(name, seed, L, hz, pulses, pulse, gap, every):     # pulse and gap in seconds; every: seconds between chirps
    r = np.random.default_rng(seed); n = int(SR*L); x = np.zeros(n); T = .15
    while T < L-.35:
        a = r.uniform(.8, 1); f0 = hz*r.uniform(.994, 1.006)
        for k in range(pulses):
            d = pulse*r.uniform(.93, 1.07); m = int(d*SR); s = int((T+k*(pulse+gap))*SR); q = np.arange(m)/SR; u = q/d
            f = f0*(1.012-.03*u); ph = 2*np.pi*np.cumsum(f)/SR; e = np.sin(np.pi*u**.75)**1.3*(.55+.45*min(1, (k+1)/2.5))     # each wing stroke droops slightly in pitch
            x[s:s+m] += a*e*(np.sin(ph)+.10*np.sin(2*ph+.7)+.03*np.sin(3*ph))
        T += pulses*(pulse+gap)+every*r.uniform(.85, 1.2)*(1 if r.random() > .08 else 2.2)
    wet = np.zeros(n)                   # faint bounce off stones and trunks
    for _ in range(26): k = r.uniform(.012, .19); wet += np.roll(x, int(k*SR))*np.exp(-k*16)*r.choice([-1, 1])*.16
    save(name, x+band(wet, 1500, 5200)*.16*np.abs(x).max())
cricket('Cricket_A', 51, 11, 4550, 4, .017, .016, .42)
cricket('Cricket_B', 52, 13, 4080, 3, .021, .019, .78)
cricket('Cricket_C', 53, 12, 4930, 24, .013, .012, .95)
# ---- things that open
def thud(t, at, hz, amp=1, decay=28): k = t-at; return (k >= 0)*np.exp(-np.maximum(k, 0)*decay)*np.clip(k/.002, 0, 1)*np.sin(2*np.pi*hz*np.maximum(k, 0))*amp
def knock(r, t, at, lo, hi, amp=1, decay=45): k = t-at; return band(r.normal(size=len(t)), lo, hi)*(k >= 0)*np.exp(-np.maximum(k, 0)*decay)*amp
def rough(r, n, step): k = np.arange(0, n+step, step); return np.interp(np.arange(n), k, r.uniform(.2, 1, len(k)))
for name, seed, lo, hi, L, hz in (('Drawer_Wood', 71, 260, 1700, .62, 130), ('Drawer_Metal', 72, 500, 4200, .75, 210)):
    r = np.random.default_rng(seed); n = int(SR*(L+.35)); t = np.arange(n)/SR; env = np.clip(t/.05, 0, 1)*np.clip((L-t)/.08, 0, 1)
    x = band(r.normal(size=n), lo, hi)*env*rough(r, n, 420)**1.6*.55+band(r.normal(size=n), 60, 240)*env*.35+knock(r, t, .01, 300, 2500, .5)+thud(t, L, hz, .9)+knock(r, t, L, 200, 2600, .8)
    if 'Metal' in name: x += sum(np.sin(2*np.pi*f*t)*np.exp(-np.maximum(t-L, 0)*13)*(t >= L)*a for f, a in ((612, .22), (1433, .14), (2310, .08)))
    save(name, x)
r = np.random.default_rng(73); L = 2.0; n = int(SR*(L+.5)); t = np.arange(n)/SR       # Tray_Roll: morgue tray on rollers, latch first
env = np.clip((t-.25)/.15, 0, 1)*np.clip((L-t)/.15, 0, 1); x = knock(r, t, .02, 500, 4500, 1)+thud(t, .02, 170, .8)+band(r.normal(size=n), 70, 420)*env*.8+band(r.normal(size=n), 900, 3600)*env*rough(r, n, 1500)**2*.45
for k in np.arange(.3, L-.1, .115): x += knock(r, t, k+r.uniform(-.01, .01), 400, 2500, .25, 70)
save('Tray_Roll', x+thud(t, L, 75, 1.2, 14)+knock(r, t, L, 200, 3000, .8)+sum(np.sin(2*np.pi*f*t)*np.exp(-np.maximum(t-L, 0)*9)*(t >= L)*.13 for f in (386, 911, 1507)))
r = np.random.default_rng(74); L = 1.15; n = int(SR*(L+.25)); x = np.zeros(n); T = .03; t = np.arange(n)/SR       # Door_Creak: a dry hinge sticking and slipping
while T < L:
    u = T/L; m = int(.035*SR); s_ = int(T*SR); q = np.arange(m)/SR; f = 480+260*np.sin(3.1*u)+r.normal(0, 14); seg_ = sum(np.sin(2*np.pi*f*h*q+r.uniform(0, 6))/h**.8 for h in (1, 2.02, 3.1, 4.3))*np.exp(-q*120); x[s_:s_+m] += seg_[:n-s_]*np.sin(np.pi*min(u*1.05, 1))**.6*r.uniform(.5, 1); T += .0075+.012*(1-np.sin(np.pi*u))+r.uniform(0, .002)
save('Door_Creak', x+knock(r, t, .0, 300, 2200, 1.6)+band(r.normal(size=n), 200, 900)*np.clip((L-t)/L, 0, 1)*.12)
r = np.random.default_rng(75); n = int(SR*.62); t = np.arange(n)/SR; env = np.clip(t/.10, 0, 1)*np.exp(-np.maximum(t-.16, 0)*9); save('Page_Turn', band(r.normal(size=n), 1200, 7500)*env*rough(r, n, 260)**2.2+band(r.normal(size=n), 250, 900)*env*.18+knock(r, t, .40, 500, 5000, .22, 40))
r = np.random.default_rng(76); n = int(SR*.6); t = np.arange(n)/SR; save('Locked_Rattle', sum(knock(r, t, a, 350, 3800, v)+thud(t, a, 190, v*.7) for a, v in ((.01, .9), (.10, .6), (.21, 1), (.29, .5))))
# ---- scene 1: waking and the front doors. The key, the breathing and the spider are real recordings: see mix_sounds.py
def ring(t, at, freqs, amp, decay): k = np.maximum(t-at, 0); return (t >= at)*np.exp(-k*decay)*sum(np.sin(2*np.pi*f*k)*a for f, a in freqs)*amp
r = np.random.default_rng(101); L = 7.0; n = int(SR*L); t = np.arange(n)/SR          # Wake_Ringing: ears ringing, a dull pressure behind it
save('Wake_Ringing', (np.sin(2*np.pi*3140*t)*.32+np.sin(2*np.pi*3147*t)*.22+np.sin(2*np.pi*5230*t)*.06+band(r.normal(size=n), 40, 160)*.7)*np.clip(t/.6, 0, 1)*np.clip((L-t)/5, 0, 1)**1.8)
r = np.random.default_rng(102); L = 1.7; n = int(SR*L); t = np.arange(n)/SR; e = sum(np.exp(-((t-a)/w)**2)*v for a, w, v in ((.25, .13, .7), (.62, .2, 1), (1.12, .16, .6)))      # Cloth_Rustle: sitting up
save('Cloth_Rustle', band(r.normal(size=n), 900, 6500)*e*rough(r, n, 330)**2+band(r.normal(size=n), 120, 500)*e*.35)
r = np.random.default_rng(105); L = 3.2; n = int(SR*(L+.7)); t = np.arange(n)/SR; x = np.zeros(n); T = .05         # Iron_Door: two heavy leaves groaning open
while T < L:
    u = T/L; m = int(.07*SR); s_ = int(T*SR); q = np.arange(m)/SR; f = 178+95*np.sin(2.6*u+.4)+r.normal(0, 5); g_ = sum(np.sin(2*np.pi*f*h*q+r.uniform(0, 6))/h**.75 for h in (1, 2.03, 2.97, 4.1, 5.4))*np.exp(-q*62); x[s_:s_+m] += g_[:n-s_]*np.sin(np.pi*min(u*1.03, 1))**.7*r.uniform(.5, 1); T += .012+.016*(1-np.sin(np.pi*u))+r.uniform(0, .004)
e = np.clip(t/.3, 0, 1)*np.clip((L-t)/.4, 0, 1)
save('Iron_Door', x+band(r.normal(size=n), 45, 210)*e*1.1+band(r.normal(size=n), 400, 1500)*e*rough(r, n, 1300)**2*.3+thud(t, L, 55, 1.6, 9)+knock(r, t, L, 150, 1800, .8, 22)+ring(t, L, ((196, .4), (437, .25), (812, .15)), .5, 5))
# ---- doors and gates pushed by hand. Each groans while it moves, then knocks as it stops: 1.8 seconds, or 3.2 for the mortuary's iron leaves, the same as their Duration in Unity
def groan(r, t, L, hz, sweep, decay, seg, step):        # a dry hinge sticking and slipping
    n = len(t); x = np.zeros(n); T = .04
    while T < L:
        u = T/L; m = int(seg*SR); s_ = int(T*SR); q = np.arange(m)/SR; f = hz+sweep*np.sin(2.8*u+.3)+r.normal(0, hz*.03); g_ = sum(np.sin(2*np.pi*f*h*q+r.uniform(0, 6))/h**.78 for h in (1, 2.03, 3.02, 4.15))*np.exp(-q*3.5/seg*decay); x[s_:s_+m] += g_[:n-s_]*np.sin(np.pi*min(u*1.03, 1))**.7*r.uniform(.45, 1); T += step*(1.9-np.sin(np.pi*u))+r.uniform(0, step*.4)
    return x
for name, seed, hz, sweep, seg, step, iron, shut in (('Gate_Open', 111, 340, 210, .055, .011, 1, 0), ('Gate_Shut', 112, 420, -170, .055, .012, 1, 1), ('Door_Open', 113, 250, 130, .045, .012, 0, 0), ('Door_Shut', 114, 290, -90, .045, .014, 0, 1), ('Iron_Shut', 115, 190, -60, .07, .013, 2, 1)):
    r = np.random.default_rng(seed); L = 3.2 if iron == 2 else 1.8; n = int(SR*(L+(1.3 if iron else .5))); t = np.arange(n)/SR; e = np.clip(t/.15, 0, 1)*np.clip((L-t)/.12, 0, 1)
    x = groan(r, t, L, hz, sweep, 1, seg, step)*(.55 if shut else .8)+band(r.normal(size=n), 60, 300)*e*.4+knock(r, t, .02, 300, 2600, .5)
    if shut: x += thud(t, L, 62 if iron == 2 else 95, 1.6, 14)+knock(r, t, L, 180, 2400, 1.2, 30)+knock(r, t, L+.07, 600, 4200, .5, 60)      # leaf, then latch
    if iron: x += ring(t, L if shut else .03, ((318, .4), (811, .28), (1467, .2), (2230, .1)) if iron == 1 else ((151, .5), (402, .3), (790, .15)), .8 if shut else .25, 4.5)
    save(name, x)
# ---- light switches
r = np.random.default_rng(121); n = int(SR*.22); t = np.arange(n)/SR; save('Switch_Click', knock(r, t, .004, 900, 6500, 1, 160)+thud(t, .004, 260, .5, 70)+knock(r, t, .034, 1400, 8000, .7, 220)+ring(t, .034, ((2900, .3), (4300, .2)), .25, 60))
r = np.random.default_rng(122); L = 1.2; n = int(SR*L); t = np.arange(n)/SR; e = np.interp(t, (0, .07, .071, .19, .191, .24, .241, .54, .541, .63, .631, .69, .70), (0, .9, .2, .2, 1, 1, .15, .15, 1, 1, .3, 1, 0))      # Lamp_Fail: mains buzz in step with FlickerLight.Fail, then the filament goes
save('Lamp_Fail', (np.sign(np.sin(2*np.pi*100*t))*.25+sum(np.sin(2*np.pi*100*h*t)/h for h in (1, 2, 3, 5, 7))*.3)*e*rough(r, n, 500)+sum(knock(r, t, a, 1500, 9000, .5, 200) for a in (.07, .24, .63))+knock(r, t, .69, 1200, 8000, 1, 120)+ring(t, .69, ((3650, .5), (5480, .35), (7900, .2)), .5, 14))
# ---- the guard room puzzle: a number wheel, the padlock springing open and landing on boards, and something under the floor
r = np.random.default_rng(131); n = int(SR*.12); t = np.arange(n)/SR; save('Padlock_Tick', knock(r, t, .003, 1600, 8500, 1, 260)+knock(r, t, .016, 900, 5000, .4, 240)+ring(t, .003, ((3400, .3), (5200, .2)), .2, 90))
r = np.random.default_rng(132); n = int(SR*.7); t = np.arange(n)/SR; save('Padlock_Open', knock(r, t, .01, 700, 5500, 1, 110)+thud(t, .01, 240, .7, 45)+knock(r, t, .07, 1200, 7500, .8, 120)+ring(t, .07, ((1240, .35), (2630, .3), (4180, .2)), .45, 13))
r = np.random.default_rng(133); n = int(SR*1.0); t = np.arange(n)/SR; save('Padlock_Drop', sum((knock(r, t, a, 250, 3800, v, 60)+thud(t, a, 118, v*.9, 26)+ring(t, a, ((1180, .3), (2470, .25), (3900, .15)), v*.35, 16)) for a, v in ((.01, 1), (.19, .5), (.29, .27), (.35, .14))))
r = np.random.default_rng(134); n = int(SR*.9); t = np.arange(n)/SR; save('Floor_Knock', thud(t, .01, 58, 1.5, 11)+thud(t, .01, 97, 1.0, 19)+knock(r, t, .01, 110, 620, 1.1, 34)+knock(r, t, .035, 300, 1500, .16, 40)+knock(r, t, .05, 60, 260, .5, 9))
# ---- scene 8, the devil's skull: the two that no recording gives. The rest of that scene is in mix_sounds.py. These run only when they are wanted, because forty voices take a while
def wanted(f):
    if os.environ.get('ONLY', f.__name__).split(',').count(f.__name__) or not os.environ.get('ONLY'): save(f.__name__, f())
def hall(x, r, secs, wet, dark=2600):   # the answer of a great stone hall, for (samples, 2): the high notes die first
    n = int(secs*SR); t = np.arange(n)/SR; m = 1 << int(np.ceil(np.log2(len(x)+n))); o = x.copy()
    for c in 0, 1:
        h = sum(band(r.normal(size=n), lo, hi)*np.exp(-t*6.9/(secs*k))*g for lo, hi, k, g in ((60, 320, 1, 1), (320, 1100, .8, .8), (1100, dark, .5, .4)))*np.clip((t-.012)/.05, 0, 1); h /= np.sqrt((h*h).sum()); o[:, c] += wet*np.fft.irfft(np.fft.rfft(x.mean(1)*.6+x[:, c]*.4, m)*np.fft.rfft(h, m), m)[:len(x)]
    return o
@wanted
def Statue_Choir():                     # out of the silence comes a drone with many voices in it: almost a chord, and wrong. Loudest at 5.5 s, gone by 11 s. They sing one open vowel and no word
    r = np.random.default_rng(900); L = 11; n = SR*L; t = np.arange(n)/SR; q = np.arange(0, L+.02, .02); o = np.zeros((n, 2)); mouth = np.interp(q, (0, 2, 5.5, 8, 11), (0, .15, 1, .35, 0))       # 0 is "oo", 1 is "ah"
    F = [a+(b-a)*mouth for a, b in ((310, 690), (760, 1180), (2350, 2650), (3300, 3400))]
    for f, many, g, late in ((73.4, 7, .85, 0), (110, 7, .85, .3), (146.8, 6, .9, .8), (174.6, 5, .75, 1.6), (207.6, 5, .75, 2.2), (226.5, 4, .52, 2.6), (311, 4, .40, 3.0), (370, 3, .22, 3.5)):       # D, A, D, F, and then what doesn't belong: A flat, an A that is too high, E flat, F sharp
        for _ in range(many):
            a, b = r.uniform(-.05, .05), r.uniform(-.045, .012); start = late+r.uniform(0, 1.2); p = f*(1+r.normal(0, .0045))*(1+a*np.interp(q, (start, start+2.6), (1, 0))+b*np.interp(q, (5.6, 9.5), (0, 1)))      # each finds the note from beside it, and loses it again after the peak
            p = p*(1+.0075*np.sin(2*np.pi*(r.uniform(4.4, 5.9)*q+r.random()))*np.interp(q, (start+1, start+3), (0, 1))+.0035*np.interp(q, np.arange(0, L+.2, .13), r.normal(size=len(np.arange(0, L+.2, .13))))); ph = 2*np.pi*np.cumsum(np.interp(t, q, p))/SR
            e = np.interp(q, (start, start+1.9, 5.5, 7.5, r.uniform(9.3, 10.6)), (0, .55, 1, .6, 0))*(1+.12*np.interp(q, np.arange(0, L+.4, .3), r.normal(size=len(np.arange(0, L+.4, .3))))); k = r.uniform(.94, 1.07); v = np.zeros(n)
            for h in range(1, int(3600/f)+1):
                w = p*h; v += np.interp(t, q, e*h**-.6*sum(A/(1+((w-c*k)/B)**2) for c, B, A in zip(F, (85, 110, 170, 260), (1, .62, .26, .12))))*np.sin(h*ph+r.uniform(0, 6.28))
            v += band(r.normal(size=n), 500, 2600)*np.interp(t, q, e*mouth)*.05; s = r.uniform(-.95, .95); o += np.stack([v*np.sqrt(.5-.45*s), v*np.sqrt(.5+.45*s)], 1)*g/np.sqrt(many)
    d = sum(a*np.sin(2*np.pi*f*t+1.5*np.sin(2*np.pi*m*t)+f) for f, a, m in ((36.7, .8, .11), (55.2, .5, .17), (73.1, 1, .07), (110.4, .55, .13), (147.5, .35, .19), (221, .2, .23)))*np.interp(t, (0, .4, 5.5, 8, 10.9), (0, .12, 1, .45, 0)); o = o/np.abs(o).max()+(d/np.abs(d).max()*.20)[:, None]
    o = hall(o, r, 3.4, .95)*np.interp(t, (0, .05, 1.2, 5.5, 7.6, 10.98), (0, .25, .42, 1, .62, 0))[:, None]; return np.tanh(o/np.abs(o).max()*1.35)
@wanted
def Devil_Drone():                      # a loop, 12 s, played from where he is: something low and uneven that is there, and breath without a mouth. No melody
    r = np.random.default_rng(901); L = 12; n = SR*L; t = np.arange(n)/SR; w = lambda f: 2*np.pi*round(f*L)/L*t; x = np.zeros(n)
    for f, a, m in ((46.5, .8, .25), (49.25, .65, .17), (70, .55, .33), (93.5, .60, .42), (99, .50, .25), (141, .55, .5), (187.5, .55, .33), (199, .42, .58), (284, .32, .67), (377, .18, .42)): x += a*np.sin(w(f)+1.4*np.sin(w(m))+f)*slow(r, n, L, .25, 1, 9)
    throat = np.clip(np.sin(w(19)+5*np.sin(w(.25))+3*np.sin(w(.75)+1)), 0, 1)**2; x += band(r.normal(size=n), 160, 560)*(.25+.75*throat)*slow(r, n, L, .1, 1, 7)*2.4       # it rattles low down, never quite evenly
    b = np.zeros(n)
    for at, l, g, lo, hi in ((.3, 2.2, .8, 380, 1500), (2.9, 2.6, 1, 260, 900), (6.2, 1.8, .7, 420, 1700), (8.3, 3.1, .95, 240, 820)): k = np.mod(t-at, L)/l; b += band(r.normal(size=n), lo, hi)*np.where(k < 1, np.sin(np.pi*np.clip(k, 0, 1)**.8)**1.5, 0)*g       # in, out, in, out
    return np.tanh((x/np.abs(x).max()+b/np.abs(b).max()*1.15)*1.1)

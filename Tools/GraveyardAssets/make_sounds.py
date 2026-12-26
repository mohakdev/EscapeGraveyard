"""Synthesised sounds. Run: Blender -b -P make_sounds.py -- OUTDIR   (Blender is only used for its Python and numpy)"""
import numpy as np, wave, sys, os
OUT = sys.argv[sys.argv.index('--')+1]; os.makedirs(OUT, exist_ok=True); SR = 44100
def band(x, lo, hi):                    # keep only frequencies between lo and hi
    f = np.fft.rfftfreq(len(x), 1/SR); X = np.fft.rfft(x); X *= 1/(1+(lo/np.maximum(f, 1e-3))**4)/(1+(f/hi)**4); y = np.fft.irfft(X, len(x)); return y/np.abs(y).max()
def save(name, x):
    x = x/np.abs(x).max()*.85
    with wave.open(f'{OUT}/{name}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
    print('sound', name, round(len(x)/SR, 2), 's')
# Stone_Grind: a heavy slab dragging, then landing. Matches SecretDoor's 5 second slide
r = np.random.default_rng(1); L = 6.5; t = np.arange(int(SR*L))/SR; n = len(t)
k = np.arange(0, L+.05, .05); judder = np.interp(t, k, r.uniform(.35, 1, len(k))); env = np.clip(t/.25, 0, 1)*np.clip((5.0-t)/.15, 0, 1)
x = (band(r.normal(size=n), 30, 110)*1.0+band(r.normal(size=n), 250, 900)*.45*judder+band(r.normal(size=n), 1800, 4200)*.12*judder**3)*env*(.6+.4*judder)
k = np.clip(t-5.0, 0, None); x += (t >= 5.0)*(np.sin(2*np.pi*46*k)*np.exp(-k*5)*1.5+band(r.normal(size=n), 60, 500)*np.exp(-k*9)*1.1)
save('Stone_Grind', x)

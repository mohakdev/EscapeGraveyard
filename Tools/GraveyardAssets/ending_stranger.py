# The stranger: a gentleman who was buried in 1874, and has kept his manners. Sitting, for the rear-view mirror; standing, for the last look back at the gate.
# Not run by itself: make_models.py loads it after ending_models.py and shares their helpers. Build only him with ONLY=stranger
# His skin is painted here too (StrangerFace_BaseColor.png and _Normal.png), by the same functions that shape the head, so every fold, vein and stitch lies exactly on the shape.
import numpy as np
from mathutils.bvhtree import BVHTree
MATS['StrangerEye'] = bpy.data.materials.new('StrangerEye'); TILE['StrangerEye'] = 1      # eyeballs and teeth: the same picture as the face, but wet

# ---------------------------------------------------------------- the head, measured from the middle of the eyes: x to his left, f forwards, u upwards
EYES_UP, HEAD_BACK = .780, .030                 # how high the eyes are above the seat, and how far the middle of the head is behind the hips
LOOK_AT = V((0, -1.35, .78))                    # what he looks at: the mirror
SKULL = np.array([(-.1245, .0040, .0700, -.0620), (-.1225, .0145, .0775, -.0510), (-.1175, .0225, .0830, -.0440), (-.1080, .0320, .0835, -.0330), (-.0960, .0415, .0802, -.0140), (-.0840, .0485, .0806, .0060), (-.0720, .0525, .0825, .0200), (-.0580, .0555, .0828, .0340),
    (-.0440, .0585, .0815, .0520), (-.0280, .0622, .0805, .0700), (-.0100, .0660, .0815, .0840), (.0100, .0690, .0850, .0930), (.0300, .0710, .0868, .0975), (.0500, .0708, .0848, .0975), (.0700, .0668, .0775, .0920), (.0880, .0570, .0640, .0790), (.1020, .0410, .0440, .0580), (.1100, .0240, .0240, .0350), (.1130, .0030, .0020, .0080)])      # height, half width, how far the front and the back are from the middle
LOW, HIGH = SKULL[0, 0], SKULL[-1, 0]
LIP_UP, LIP_LOW, CORNER, TORN = -.0708, -.0826, 1.00, 1.42       # the edges of the lips at the middle; how far round the head (radians) the teeth reach, and where the tear ends
EYE_X, EYE_R = .0320, .0122
FOLDS = [([(.0155, -.0400), (.0230, -.0452), (.0340, -.0475), (.0480, -.0455), (.0620, -.0445), (.0705, -.0510), (.0720, -.0630), (.0665, -.0780), (.0580, -.0905)], 1), ([(.0530, -.0375), (.0680, -.0370), (.0785, -.0460), (.0805, -.0610), (.0745, -.0790)], .75), ([(.0590, -.0305), (.0740, -.0290), (.0860, -.0380)], .45)]      # skin pushed aside by the smile, like brackets round the corners: (how far round from the middle of the face, height)
BROWS = [(.0125, .0262), (.0200, .0290), (.0300, .0300), (.0400, .0272), (.0500, .0205)]                    # raised, as if he had just been introduced
HAIR = [(0, .0635), (.25, .0630), (.45, .0665), (.68, .0735), (.86, .0665), (1.00, .0525), (1.10, .0365), (1.17, .0180), (1.22, .0000), (1.26, -.0200), (1.30, -.0450)]      # the hairline: (how far round, height)
TOOTH = (.915, .60, .080, .30)                  # where the teeth are painted: u, v, width, height, on a strip of the picture that his hair hides

def st_ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def st_g(x, c, w): return np.exp(-((x-c)/w)**2)
def st_curve(x, xs, ys):                        # a smooth curve through points that never swings past them
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); h = np.diff(xs); d = np.diff(ys)/h; a, b = d[:-1], d[1:]; same = a*b > 0
    k = np.concatenate([[d[0]], np.where(same, 2*a*b/np.where(same, a+b, 1), 0), [d[-1]]]); x = np.clip(x, xs[0], xs[-1]); i = np.clip(np.searchsorted(xs, x, side='right')-1, 0, len(h)-1); t = (x-xs[i])/h[i]
    return ys[i]*(1+2*t)*(1-t)**2+k[i]*h[i]*t*(1-t)**2+ys[i+1]*t*t*(3-2*t)+k[i+1]*h[i]*t*t*(t-1)
def st_noise(x, y, seed):                       # soft noise, one lump to a unit
    x, y = .80*x-.60*y, .60*x+.80*y; r = np.random.default_rng(seed).random((256, 256)); i, j = np.floor(y).astype(int), np.floor(x).astype(int); v, u = y-i, x-j; v, u = v*v*(3-2*v), u*u*(3-2*u); g = lambda a, b: r[(i+a) % 256, (j+b) % 256]
    return (g(0, 0)*(1-u)+g(0, 1)*u)*(1-v)+(g(1, 0)*(1-u)+g(1, 1)*u)*v
def st_fbm(x, y, seed, o=5): return sum(st_noise(x*2**k, y*2**k, seed+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
def st_line(x, y, pts):                         # how far from a crooked line, and how far along it (0 to 1)
    d = np.full(np.shape(x), 9.); s = np.zeros(np.shape(x)); n = len(pts)-1
    for i, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:])): t = np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2), 0, 1); e = np.hypot(x-ax-t*(bx-ax), y-ay-t*(by-ay)); s = np.where(e < d, (i+t)/n, s); d = np.minimum(d, e)
    return d, s
def st_bow(pts, n=6):                           # the same line, rounded
    P = np.array(pts); k = np.arange(len(P)); t = np.linspace(0, len(P)-1, (len(P)-1)*n+1); return list(zip(st_curve(t, k, P[:, 0]).tolist(), st_curve(t, k, P[:, 1]).tolist()))
FOLDS = [(st_bow(p), k) for p, k in FOLDS]
def st_hairy(a, u):                             # how far inside the hair a place is, in metres; less than nothing on bare skin
    A, U_ = np.array(HAIR).T; top = u-st_curve(a, A, U_); k = 3; side = (a-st_curve(u, U_[:k-1:-1], A[:k-1:-1]))*.066; return np.where(a > A[-1], .02, np.where(a < A[k], top, np.where(top > 0, np.minimum(top, np.maximum(side, 0)), np.maximum(top, np.minimum(side, 0)))))

def st_smile(p):                                # the height of the smile's middle, and half its opening, all the way round
    a = np.abs(p); end = 1-st_ss(TORN+.15, TORN+.95, a); lift = .0215*(np.minimum(a, TORN+.1)/CORNER)**2.1*(1+.05*np.sign(p))*end; lift = .036*np.tanh(lift/.036)
    h = (LIP_UP-LIP_LOW)/2*np.clip(1-(a/CORNER)**2.8, 0, 1)**.7; return (LIP_UP+LIP_LOW)/2+lift, np.maximum(h, .0009*(1-st_ss(TORN-.14, TORN, a)))
def st_height(p, m):                            # m: height at the middle of the face. Off the middle the skin is dragged up by the smile
    mid, h = st_smile(p); return np.where(m >= LIP_UP, m+(mid+h-LIP_UP)*(1-st_ss(LIP_UP, -.005, m)), np.where(m <= LIP_LOW, m+(mid-h-LIP_LOW)*st_ss(LOW, LIP_LOW, m), mid+h*(2*(m-LIP_LOW)/(LIP_UP-LIP_LOW)-1)))
def st_ring(p, u):                              # the bare skull: a point, and which way is out
    w, f, b = (st_curve(u, SKULL[:, 0], SKULL[:, k]) for k in (1, 2, 3)); c, d = (f-b)/2, (f+b)/2; s, k = np.sin(p), np.cos(p); e = 2/2.3; x, y = w*np.sign(s)*np.abs(s)**e, d*np.sign(k)*np.abs(k)**e
    nx, ny = x/w**2, y/d**2; l = np.hypot(nx, ny)+1e-9; return x, c+y, nx/l, ny/l
def st_skin(p, m, dug=1):                       # what is left of him. Returns x, f, u and the measures that the painting needs. dug=0: as if the eyes had never sunk
    p, m = np.broadcast_arrays(np.asarray(p, float), np.asarray(m, float)); u = st_height(p, m); x, f, nx, ny = st_ring(p, u); q, a = np.abs(x), np.abs(p); front = 1-st_ss(1.25, 1.75, a); mid, h = st_smile(p); dip = top = 0
    for pts, k in FOLDS: d, s = st_line(a*.060, u, pts); on = k*st_ss(0, .10, s)*(1-st_ss(.72, 1, s)); dip = np.maximum(dip, on*st_g(d, 0, .0016)); top = np.maximum(top, on*st_g(st_line((a*.060-.070)/1.10+.070-.001, (u+.056)/1.10-.056, pts)[0], 0, .0040))
    rho = np.hypot((q-EYE_X)/.0208, (u+.0005+.12*(q-EYE_X))/.0168); cheek = -.0245+.36*(q-.030); inside = (m > LIP_LOW) & (m < LIP_UP); lip = np.where(inside, 0, np.maximum(m-LIP_UP, LIP_LOW-m)); by_mouth = 1-st_ss(CORNER-.05, CORNER+.10, a); bone = st_ss(.014, .032, q)*(1-.88*st_ss(.90, 1.40, a))*(1-st_ss(1.45, 1.95, a))
    out = .0052*st_g(q, .028, .021)*st_g(u, .0190, .0074)*front+.0018*st_g(rho, 1.18, .20)*front-.0260*dug*(1-st_ss(.60, 1.02, rho))*front                                                   # brow, rim and hole of the eye
    out += .0050*st_g(u, cheek, .0100)*bone+.0038*st_g(q, .039, .013)*st_g(u, -.0335, .0095)*front-.0060*st_g(a, 1.38, .30)*st_g(u, -.048, .017)-.0036*st_g(a, 1.12, .32)*st_g(u, .023, .017)      # cheekbone, the cheek that the smile pushes up, sunken cheek, sunken temple
    out += -.0026*dip+.0024*top+.0028*st_g(lip, .0024, .0022)*by_mouth*(lip > 0)-.0034*st_g(q, 0, .021)*st_g(u, -.0955, .0056)+.0056*st_g(q, 0, .0150)*st_g(u, -.1115, .0098)-.0012*st_g(x, 0, .0024)*st_g(u, -.113, .006)-.0013*st_g(q, 0, .0022)*st_g(u, -.0615, .0045)      # folds, lips, chin, the groove under the nose
    out += .0007*(st_fbm(p*9+40, m*160+40, 11, 3)-.5)*2                                                                                                                              # nobody is even
    k = np.clip((m-LIP_LOW)/(LIP_UP-LIP_LOW), 0, 1); deep = np.minimum(k, 1-k)*2; out = out-np.where(inside, np.minimum(.0165, h*2.6)*st_ss(0, .30, deep)+.0012, 0)
    nose = st_curve(u, [-.0600, -.0560, -.0525, -.0490, -.0440, -.0380, -.0280, -.0150, -.0020, .0080, .0160, .0270], [0, .0012, .0110, .0222, .0268, .0254, .0200, .0146, .0094, .0056, .0026, 0]); wide = st_curve(u, [-.0600, -.0525, -.0440, -.0380, -.0280, -.0100, .0080, .0270], [.0188, .0174, .0154, .0138, .0122, .0118, .0136, .0165])
    t = np.abs(x-.0007*st_ss(.01, -.04, -u))/wide; fwd = nose*(.42*np.maximum(0, 1-t)+.58*(1-st_ss(0, 1, t)))+.0070*st_g(q, .0118, .0044)*st_g(u, -.0474, .0060)-.0070*st_g(q, .0066, .0026)*st_g(u, -.0540, .0026)-.0012*st_g(q, .0185, .0030)*st_g(u, -.0460, .0080)
    return x+nx*out, f+ny*out+fwd*(a < 1.2), u, dict(rho=rho, q=q, a=a, front=front, cheek=st_g(u, cheek, .0110)*bone, brow=st_g(q, .028, .024)*st_g(u, .0195, .0080)*front, dip=dip, top=top, lip=lip, inside=inside, by_mouth=by_mouth, nose=(1-st_ss(.2, 1.1, t))*st_ss(-.058, -.050, u)*st_ss(.016, .000, u), x=x, u=u)
def st_at(x, u):                                # the other way round: which p and m belong to a place on the face (above the smile's reach)
    w = st_curve(np.asarray(u, float), SKULL[:, 0], SKULL[:, 1]); return np.arcsin(np.sign(x)*np.clip(np.abs(x)/w, 0, 1)**(2.3/2)), np.asarray(u, float)
def st_find(x, u, dug=0):                       # the same, exactly: which p and m the finished skin has there, and how far forward it is
    p, m = (float(z) for z in st_at(x, u))
    for _ in range(6): X, F, U_, _k = st_skin(p, m, dug); p += (x-float(X))/.064; m += u-float(U_)
    return p, m, float(F)
def st_uv(p, m): return p/(2*pi)+.5, (m-LOW)/(HIGH-LOW)
def st_out(x, f, u): return V((float(x), HEAD_BACK-float(f), EYES_UP+float(u)))                          # from the head's own measures to the model

# ---------------------------------------------------------------- his skin
def st_paint(n):
    v, uu = np.meshgrid((np.arange(n)+.5)/n, (np.arange(n)+.5)/n, indexing='ij'); p, m = (uu-.5)*2*pi, LOW+v*(HIGH-LOW); X, F, U_, k = st_skin(p, m, 0); mix = lambda a, b, t: np.asarray(a)*(1-t[..., None])+np.asarray(b)*t[..., None]
    sx, sy = p*.075, m; fb = lambda size, seed, o=5: st_fbm(sx/size+31, sy/size+17, seed, o); q, a, rho, u, lip = k['q'], k['a'], k['rho'], k['u'], k['lip']; big, small, on, clip = fb(.055, 101, 6), fb(.006, 121, 4), ~k['inside'], lambda z: np.clip(z, 0, 1)
    c = mix((.560, .470, .365), (.690, .610, .495), clip(big*1.3-.15)); high = clip(k['cheek']*.85+k['brow']*.65+k['nose']*.80+st_g(q, 0, .02)*st_g(u, -.112, .01)*.5+st_g(q, 0, .050)*st_g(u, .045, .020)*.65+k['top']*.30); c = mix(c, (.775, .710, .600), high*(.72+.28*small))      # parchment, paler where the bone shines through
    hollow = clip(st_g(a, 1.36, .30)*st_g(u, -.049, .019)*.80+st_g(a, 1.14, .28)*st_g(u, .022, .016)*.42+(1-st_ss(.90, 1.50, rho))*.62+st_g(q, .0190, .006)*st_g(u, -.040, .014)*.38+st_g(q, 0, .024)*st_g(u, -.0955, .005)*.45)*k['front']; c = mix(c, (.270, .190, .135), hollow*.75)
    c = mix(c, (.095, .060, .047), (1-st_ss(.62, 1.06, rho))*.84); c = mix(c, (.290, .175, .130), st_g(rho, .56, .11)*.60)                                                                # sockets in shadow, raw lids
    dull = 1-.75*high; c = mix(c, (.400, .295, .205), st_ss(.52, .82, fb(.022, 141, 6))*.42*dull); c = mix(c, (.290, .200, .140), st_ss(.66, .82, fb(.0060, 151, 4))*st_ss(.50, .68, fb(.03, 155, 4))*.50*dull)
    vein = lambda size, seed, wd: 1-st_ss(0, wd, np.abs(fb(size, seed, 4)-.5)); ve = vein(.028, 161, .012)*st_ss(.42, .60, fb(.035, 165, 3))*clip(st_g(a, 1.05, .45)*st_g(u, .035, .030)+.6*st_g(q, .012, .02)*st_g(u, .045, .02)+.4*k['front']*st_g(u, -.03, .02))*st_ss(.44, .56, fb(.010, 169, 3)); c = mix(c, (.330, .300, .300), ve*.50)
    wob = (fb(.014, 167, 3)-.5)*.0040; keep = lambda s: st_ss(.40, .62, st_fbm(p*8+s, m*90+s, 171, 4)); lines = 0       # crow's feet, forehead and frown: fine, broken, and hardly any colour in them
    for i, t in enumerate((-.62, -.30, .00, .30)): dx, du = q-(EYE_X+.0185), u-.0010; along = dx*cos(t)+du*sin(t); lines = np.maximum(lines, st_g(-dx*sin(t)+du*cos(t)+wob*.6, 0, .00042)*st_ss(.0005, .004, along)*(1-st_ss(.005, .0115+.003*(i % 2), along))*.8)
    for i, z in enumerate((.0345, .0425, .0510)): lines = np.maximum(lines, st_g(u-z-.0030*np.cos(p*3.6+i*.5)-wob, 0, .00048)*(1-st_ss(.40+.15*(i % 2), .85, a))*keep(20+i*9))
    lines = np.maximum(lines, st_g(np.abs(k['x']-.0006+wob)-.0058-.10*np.maximum(0, .026-u), 0, .00060)*st_g(u, .0225, .0070)*.7); crease = st_ss(.50, .72, st_fbm(p*34+50, m*55, 173, 3)); purse = crease*st_g(lip, .0050, .0045)*k['by_mouth']*(lip > .0022)*on
    c = mix(c, (.250, .170, .120), clip(np.maximum(lines*.24, np.maximum(k['dip']*.62, purse*.22)))); crk = vein(.0095, 181, .016)*st_ss(.60, .72, fb(.024, 185, 4))*on*dull; c = mix(c, (.190, .125, .088), crk*.50)                       # dry skin that has split
    lips = (1-st_ss(.0022, .0046, lip+.0014*(fb(.005, 186, 3)-.5)))*k['by_mouth']*on; c = mix(c, mix((.375, .265, .205), (.510, .395, .315), fb(.004, 187, 3)), lips*.80); c = mix(c, (.215, .135, .105), lips*crease*.45); c = mix(c, (.110, .062, .050), (1-st_ss(.0001, .0011, lip))*(1-st_ss(TORN-.06, TORN+.02, a))*on*.90)       # thin lips, dried brown
    c = mix(c, (.215, .130, .095), st_g(np.abs(a-1.06), 0, .10)*st_ss(-.108, -.074, u)*(1-st_ss(-.062, -.048, u))*fb(.008, 191, 4)*.45); hole = 0
    for i in range(-13, 14):                    # where the undertaker's needle went in, above and below the mouth. The skin has closed over some of them
        r = random.Random(i+40); hole = np.maximum(hole, st_g(np.hypot((p-(i+r.uniform(-.16, .16))*.0985)*.062, lip-r.uniform(.0062, .0084)), 0, r.uniform(.00045, .00075))*on*(r.random() < .72)*r.uniform(.45, 1))
    c = mix(c, (.120, .075, .058), clip(hole)); c = mix(c, (.045, .028, .024), st_g(q, .0066, .0032)*st_g(u, -.0537, .0030)); c = mix(c, (.045, .026, .023), k['inside']*1.)
    c = mix(c, (.215, .155, .105), st_ss(.56, .84, fb(.016, 201, 6))*clip(st_ss(.050, .078, u)+.35*st_g(k['x'], .050, .02)*st_g(u, .035, .02)+.4*st_ss(-.09, -.12, u))*.60)              # the ground he lay in
    hair = st_ss(-.0022, .0045, st_hairy(a, u)+.005*(fb(.003, 207, 3)-.5))*st_ss(-.012, .004, u+.079-.040*st_ss(1.62, 1.90, a)+.010*(fb(.006, 205, 3)-.5)); c = mix(c, (.032, .031, .036), np.clip(hair*(1-.80*(1-st_ss(.0016, .0042, np.abs(k['x']-.0235)))*(u > .04))*.92, 0, .95))
    r = random.Random(33); brow = np.zeros((n, n))
    for i in range(420):                        # eyebrows, hair by hair
        side = 1 if i % 2 else -1; s = r.uniform(0, 1)**.9; j = min(3, int(s*4)); b0, b1 = BROWS[j], BROWS[j+1]; w = s*4-j; at = 1.05-1.75*s+r.uniform(-.25, .25); ln = r.uniform(.0045, .0078)*(1-.35*s); x0 = b0[0]+(b1[0]-b0[0])*w; u0 = b0[1]+(b1[1]-b0[1])*w+r.uniform(-.0024, .0012)*(1-.6*s); A, B_ = st_find(side*x0, u0)[:2], st_find(side*(x0+cos(at)*ln), u0+sin(at)*ln*.8)[:2]
        i0, i1 = sorted(int((z/(2*pi)+.5)*n) for z in (A[0], B_[0])); j0, j1 = sorted(int((z-LOW)/(HIGH-LOW)*n) for z in (A[1], B_[1])); W = np.s_[max(0, j0-4):j1+5, max(0, i0-4):i1+5]; d, g_ = st_line(p[W]*.066, m[W], [(A[0]*.066, A[1]), (B_[0]*.066, B_[1])]); brow[W] = np.maximum(brow[W], (1-st_ss(.00006, .00026, d))*(1-.6*g_)*r.uniform(.45, 1))
    d, s = st_line(q, u, BROWS); c = mix(c, (.180, .135, .105), (1-st_ss(.25, 1, d/(.0042-.0024*s)))*k['front']*.42); c = mix(c, (.085, .074, .070), clip(brow)*.90)
    c = c*(.90+.20*fb(.0022, 211, 2))[..., None]
    H = -.00042*lines-.00030*k['dip']-.00026*purse-.00035*crk-.0005*hole+.00024*small+.00011*fb(.0016, 221, 2)+.00018*k['top']*fb(.004, 231, 3)+.00022*ve-.00034*lips*crease+.00020*brow          # fine relief, in metres
    H = np.where(k['inside'], 0, H); P = np.stack([X, F, U_]); du = np.linalg.norm(np.gradient(P, axis=2), axis=0)+1e-7; dv = np.linalg.norm(np.gradient(P, axis=1), axis=0)+1e-7; nx, ny = -np.gradient(H, axis=1)/du, -np.gradient(H, axis=0)/dv; l = (nx*nx+ny*ny+1)**.5; nm = np.stack([nx/l, ny/l, 1/l], -1)*.5+.5
    for cu in (.043, .957):                     # the two eyeballs: clouded, a soft grey iris, the pupil no more than a pinprick
        x, y = (uu-cu)/.039, (v-.5)/.039; r = np.hypot(x, y); t = np.arctan2(y, x); rn = lambda f, s: st_fbm(np.cos(t)*f+9, np.sin(t)*f+9, s, 4); r_ = r+.035*(st_fbm(np.cos(t)*2+30, np.sin(t)*2+30, 245, 3)-.5)
        w = mix((.585, .535, .435), (.700, .660, .570), st_fbm(x*3+9, y*3+9, 241, 4)); w = mix(w, (.42, .175, .125), (1-st_ss(0, .030, np.abs(st_fbm(np.cos(t)*4+20, np.sin(t)*4+r*2+5, 251, 4)-.5)))*st_ss(.60, 1.0, r)*.55); w = mix(w, (.33, .22, .16), st_ss(.62, 1.0, r)*.65)
        ir = mix((.250, .262, .255), (.390, .405, .385), np.clip(rn(9, 261)*1.3-.15, 0, 1)); w = mix(w, ir, (1-st_ss(.36, .54, r_))*.92); w = mix(w, (.190, .190, .180), st_g(r_, .44, .06)*.50); w = mix(w, (.050, .040, .036), (1-st_ss(.085, .150, r))*.95); w = mix(w, (.69, .69, .64), (1-st_ss(.05, .60, np.hypot(x-.16, y+.10)))*.34*st_ss(.06, .15, r))      # a cataract over it
        e = r < 1.06; c = np.where(e[..., None], w, c); nm = np.where(e[..., None], np.array([.5, .5, 1.]), nm)
    tu, tv = (uu-TOOTH[0])/TOOTH[2], (v-TOOTH[1])/TOOTH[3]; e = (tu > -.03) & (tu < 1.03) & (tv > -.03) & (tv < 1.03); s = st_fbm(tu*30, tv*3, 271, 4)      # teeth, tips at the bottom, brown towards the root
    w = mix((.62, .545, .395), (.82, .770, .640), np.clip(1.3*s-.10, 0, 1)); w = mix(w, (.43, .305, .170), st_ss(.42, .82, tv+.35*(s-.5))*.80); w = mix(w, (.15, .090, .055), st_ss(.72, .95, tv+.2*(s-.5))); w = mix(w, (.27, .175, .100), (1-st_ss(0, .018, np.abs(st_fbm(tu*14, tv*2.2, 281, 4)-.5)))*.45); c = np.where(e[..., None], w, c); nm = np.where(e[..., None], np.array([.5, .5, 1.]), nm)
    for name, pic in (('StrangerFace_BaseColor', c), ('StrangerFace_Normal', nm)):
        im = bpy.data.images.new(name, n, n); im.pixels.foreach_set(np.dstack([np.clip(pic, 0, 1), np.ones((n, n))]).astype(np.float32).ravel()); im.filepath_raw = f'{TEX}/{name}.png'; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im); print('painted', name)

# ---------------------------------------------------------------- the head's parts
ROWS = [LOW, -.1228, -.1200, -.1165, -.1130, -.1095, -.1060, -.1025, -.0990, -.0957, -.0925, -.0898, -.0875, -.0855, -.0840, LIP_LOW-1e-6, LIP_LOW+1e-6, -.0815, -.0768, -.0720, LIP_UP-1e-6, LIP_UP+1e-6, -.0695, -.0681, -.0662, -.0640, -.0615, -.0590, -.0568, -.0548, -.0530, -.0512, -.0492, -.0470, -.0446, -.0420, -.0392, -.0364, -.0336, -.0308, -.0280, -.0252, -.0224, -.0196, -.0168, -.0140, -.0110, -.0080, -.0050, -.0020, .0010, .0040, .0070, .0100, .0130, .0160, .0190, .0222, .0260, .0305, .0360, .0420, .0490, .0570, .0660, .0760, .0860, .0950, .1030, .1090, HIGH]
def st_face(cols, rows):                        # the sheet of skin. cols: how many columns between the marks: middle, .60, the corner, 1.15, the end of the tear, 1.75, the back
    marks = [0, .60, CORNER, 1.15, TORN, 1.75, pi]; half = np.concatenate([np.linspace(a, b, n, endpoint=False) for a, b, n in zip(marks, marks[1:], cols)]+[[pi]]); ps = np.concatenate([-half[:0:-1], half]); P, M_ = np.meshgrid(ps, np.array(rows)); x, f, u, _ = st_skin(P, M_); tu, tv = st_uv(P, M_); nc = len(ps); nr = len(rows)
    q = lambda j, i: j*nc+i; hid = lambda j, i: (rows[j] > .080 and (abs(x[j, i]-.0235) > .010 or abs(ps[i]) > 1.9)) or (abs(ps[i]) > 1.80 and rows[j] > .004) or (rows[j] > .040 and abs(ps[i]) > 1.35)
    fs = [t for j in range(nr-1) for i in range(nc-1) if not all(hid(a, b) for a in (j, j+1) for b in (i, i+1)) for t in ([q(j, i), q(j, i+1), q(j+1, i+1)], [q(j, i), q(j+1, i+1), q(j+1, i)])]; return sheet('face', [st_out(*k) for k in zip(x.ravel(), f.ravel(), u.ravel())], fs, list(zip(tu.ravel().tolist(), tv.ravel().tolist())), 'StrangerFace')
def st_eyes(target, n=36):                      # clouded eyes, and lids drawn right back over them. Returns the lids, the eyeballs and the two points of light
    lids, balls, dots = [], [], []; skin = lambda x, u: st_find(x, u)[2]
    for sx in (-1, 1):
        front = skin(sx*EYE_X, .018)-.0130; C = st_out(sx*EYE_X, front-EYE_R, -.0005); turn = V((0, -1, 0)).rotation_difference((target-C).normalized()); up = .0074-(.0008 if sx > 0 else 0); vs, uvs, fs = [], [], []
        ball = lambda r: front-EYE_R+max(0, EYE_R**2-min(r, EYE_R*.96)**2)**.5
        for d, f_ in ((-.0004, .0003), (0, .0014), (.0013, .0020), (.0030, .0016), (.0048, .0012), (.0066, .0012), (.0084, .0012), (.0104, .0012), (.0120, -9)):
            for i in range(n):
                t = 2*pi*i/n; ex = .0127*cos(t); ez = (up if sin(t) > 0 else -.0060)*(1-abs(cos(t))**2.3)**.92+.0007*cos(t)*sx; nx, nz = ex/.0127**2, ez/.0085**2; l = math.hypot(nx, nz)+1e-6; px, pz = ex+nx/l*d, ez+nz/l*d; X_, U_ = sx*EYE_X+px, -.0005+pz
                rho = math.hypot((abs(X_)-EYE_X)/.0208, (U_+.0005+.12*(abs(X_)-EYE_X))/.0168); P_, M_, s = st_find(X_, U_); lid = ball(math.hypot(ex, ez)*.92)+max(f_, 0)-.12*max(0, d-.0013); k = float(st_ss(.66, 1.10, rho))
                vs.append(st_out(X_, s-.0012 if f_ < -1 else lid+(s+.00035-lid)*k, U_)); uvs.append(st_uv(P_, M_))
        for k in range(len(vs)//n-1):
            for i in range(n): a, b, c, d = k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i; fs += [[a, d, c], [a, c, b]]
        lids.append(sheet('lid', vs, fs, uvs, 'StrangerFace')); g, rr = 20, 9; cu = .043 if sx < 0 else .957; vs = [C+turn@V((0, -EYE_R-.0006, 0))]; uvs = [(cu, .5)]
        for j in range(rr):
            t = radians(76)*(j+1)/rr
            for i in range(g): b = 2*pi*i/g; r = EYE_R+.0006*max(0, 1-(t/.52)**2); vs.append(C+turn@V((r*sin(t)*cos(b), -r*cos(t), r*sin(t)*sin(b)))); uvs.append((cu+.039*sin(t)*cos(b), .5+.039*sin(t)*sin(b)))
        fs = [[0, 1+i, 1+(i+1) % g] for i in range(g)]+[t for j in range(rr-1) for i in range(g) for a, b, c, d in [(1+j*g+i, 1+j*g+(i+1) % g, 1+(j+1)*g+(i+1) % g, 1+(j+1)*g+i)] for t in ([a, d, c], [a, c, b])]
        balls.append(sheet('ball', vs, fs, uvs, 'StrangerEye')); r = .00045; q = [C+turn@V((0, -EYE_R-.00085, 0))]+[C+turn@V((r*cos(2*pi*i/8), -EYE_R-.00072, r*sin(2*pi*i/8))) for i in range(8)]; dots.append(sheet('dot', q, [[0, 1+i, 1+(i+1) % 8] for i in range(8)], [(.5, .5)]*9, 'Eyes'))
    return lids, balls, dots
def st_teeth(R):                                # long, narrow and uneven, shoulder to shoulder further round than any mouth goes
    vs, fs, uvs = [], [], []; k = 0
    def spot(p, u, back): x, f, nx, ny = st_ring(np.float64(p), np.float64(u)); s = min((st_skin(p, z) for z in (LIP_UP+.0024, LIP_LOW-.0024, LIP_LOW-.0060)), key=lambda z: float(z[1])*float(ny)+float(z[0])*float(nx)); return V((float(s[0])-float(nx)*back, float(s[1])-float(ny)*back, u)), V((float(nx), float(ny), 0))
    for up, widths in ((1, (.0072, .0056, .0062, .0056, .0055, .0064, .0068, .0066, .0062, .0060, .0058)), (-1, (.0048, .0050, .0058, .0054, .0054, .0064, .0066, .0064, .0062, .0060, .0058, .0056))):
        for sx in (-1, 1):
            p = .004
            for i, w in enumerate(widths):
                dp = w/(.078-.013*min(1, p/CORNER)**2); pm = sx*(p+dp/2); p += dp*1.02
                if abs(pm) > CORNER+.10: break
                mid, h = (float(z) for z in st_smile(pm)); bite = mid-.0026*min(1, h/.004); top = max(h, .002)+.0050; ln = mid+top-bite if up > 0 else bite-(mid-top); tip, tilt, inn, long = R.uniform(-.0005, .0012), R.uniform(-.0007, .0007), R.uniform(0, .0014), (i == 2)*.0011; n0 = spot(pm, mid, 0)[1]; tan = V((n0.y, -n0.x, 0)); o_ = len(vs); cu = TOOTH[0]+TOOTH[2]*((k*.137) % .82+.09)
                for t, kw, kd, in_ in ((0, .52, .8, .0012), (.45, .86, 1.05, .0001), (.88, .95, .9, .0002), (1, .76 if i != 2 else .44, .55, .0010)):
                    z = (mid+top)-(ln-tip+long)*t-.0004 if up > 0 else (mid-top)+(ln-tip+long*.6)*t+.0002; o, nn = spot(pm, z, .0036+in_+inn); hw, dd, sh = w*.475*kw, .0021*kd, tilt*(t-.5)*2
                    for a, b in ((-1, -.6), (-.94, .35), (-.42, .95), (.42, .95), (.94, .35), (1, -.6)): vs.append(st_out(*(o+tan*(a*hw+sh)+nn*(b*dd-.0010)))); uvs.append((cu+a*.05*TOOTH[2], TOOTH[1]+TOOTH[3]*(1-t)))
                fs += [[o_+j*6+i_, o_+j*6+(i_+1) % 6, o_+j*6+6+(i_+1) % 6, o_+j*6+6+i_] for j in range(3) for i_ in range(6)]+[[o_+18+i_ for i_ in range(6)]]; k += 1
    me = sheet('teeth', vs, fs, uvs, 'StrangerEye'); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); g = M()
    for up in (1, -1):                          # gums that have drawn back, dark
        rs = []
        for j in range(25): p = -CORNER*1.02+2.04*CORNER*j/24; mid, h = (float(z) for z in st_smile(p)); o, nn = spot(p, mid+up*(h-.0004), .0058); rs.append([st_out(*(o+nn*a+V((0, 0, up*b)))) for a, b in ((0, 0), (.0014, .0010), (.0014, .0036), (-.0030, .0040), (-.0030, .0004))])
        g.rings(rs, 'Leather')
    return me, soft(g.mesh('gums'), 'Leather')
def st_threads(R):                              # the stitches that kept the mouth shut. A few hold; the rest gave way
    m = M(); T = 'Feather'; at = lambda p, m_, o=.0010: (lambda s: st_out(s[0]*(1+o*12), s[1]+o, s[2]))([float(z) for z in st_skin(p, m_)[:3]])
    for sx, p in ((1, 1.14), (1, 1.30), (-1, 1.20), (-1, 1.34)): a, b = at(sx*(p-.025), LIP_UP+.0050), at(sx*(p+.025), LIP_LOW-.0050); m.tube([at(sx*(p-.025), LIP_UP+.0052, -.001), a, (a+b)/2+V((sx*.0012, -.0008, 0)), b, at(sx*(p+.025), LIP_LOW-.0052, -.001)], [.0005]*5, 4, T)
    for i in (-9, -6, -2, 3, 7, 10): p = i*.0985; up = i not in (-6, 7); a = at(p, LIP_UP+.0074 if up else LIP_LOW-.0074, .0003); ln = R.uniform(.007, .015) if up else R.uniform(.003, .007); d = V((R.uniform(-.30, .30), -.30, -1 if up else R.uniform(-1, .2))).normalized(); m.tube([a+V((0, .0015, .0004)), a+V((0, -.0006, 0)), a+d*ln*.5+V((R.uniform(-.001, .001), -.0008, 0)), a+d*ln+V((R.uniform(-.0035, .0035), .0002, 0))], [.00045, .00045, .0004, .00025], 4, T)
    return m.mesh('threads')
def st_hair(R, na=40, nl=10, nr=18, tufts=68):            # oiled flat and combed from a parting as straight as a ruler. Each comb stroke runs down across the head, a little backwards
    PART, axis = .255, .012; per = 2.3; inside = lambda x, f, u: LOW < u < HIGH and (lambda w, a, b: (abs(x)/w)**per+(abs(f-(a-b)/2)/((a+b)/2))**per < 1)(*(float(st_curve(u, SKULL[:, 0], SKULL[:, k])) for k in (1, 2, 3)))
    def scalp(phi, f, axis=axis):
        lo, hi = 0, .13
        for _ in range(16): r = (lo+hi)/2; lo, hi = (r, hi) if inside(r*sin(phi), f, axis+r*cos(phi)) else (lo, r)
        return lo
    edge_ = []
    for a, u in HAIR: x, f, _, _ = (float(z) for z in st_ring(np.float64(a), np.float64(u))); edge_.append((math.atan2(x, u-axis), f))
    line = lambda phi: float(st_curve(abs(phi), *zip(*edge_))); meshes = []; lay = [R.uniform(-1, 1) for _ in range(na+1)]
    for sx, nphi in ((1, nl), (-1, nr)):
        vs, uvs, fs = [], [], []
        for i in range(na+1):
            t = i/na; end = float(st_curve(t, [0, .12, .24, .30, .52, .64, .76, 1], [2.12, 2.16, 2.10, 1.62, 1.62, 2.40, 3.18, 3.18])); r0 = None; arc = 0; gap = .016-.050*float(st_ss(.34, .50, t)); flat = float(st_ss(.34, .52, t)); mid = axis+.026*float(st_ss(.45, .95, t))
            for j in range(nphi+1):
                k = j/nphi; phi = PART+gap+(end-PART-gap)*k if sx > 0 else PART-gap-(PART-gap+end)*k; f0 = line(phi); f = f0+(-.0972-f0)*t**1.12-.010*k*(1-t); r = scalp(phi, f, mid)*(i < na); edge = min(1, j*(end/nphi)*r/.0150+flat) if r > .01 else 0; lift = (.0012+.0046*float(st_ss(0, 1, edge))*(1-.25*k)+.0010*lay[i]*float(st_ss(0, .6, edge)))*min(1, .05+i*.40)*(1 if j < nphi else .1); arc += 0 if r0 is None else abs(phi-r0)*r; r0 = phi
                vs.append(st_out((r+lift)*sin(phi), f+lift*(.25 if f > 0 else -.25-1.1*float(st_ss(.72, 1, t))), mid+(r+lift)*cos(phi))); uvs.append((f/.055, arc/.40))
        n = nphi+1; fs = [q for i in range(na) for j in range(nphi) for a, b, c, d in [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j)] for q in (([a, b, c], [a, c, d]) if sx > 0 else ([a, c, b], [a, d, c]))]; meshes.append(sheet('hair', vs, fs, uvs, 'Feather'))
    vs, uvs, w, h = [], [], 13, 5               # and down the nape
    for j in range(h):
        for i in range(w): a = pi+(i/(w-1)*2-1)*1.15; low = -.074+.020*abs(i/(w-1)*2-1)**2.2+(.004*lay[i] if j == h-1 else 0); u = -.018+(low+.018)*j/(h-1); r = 1.09-.05*(j == h-1)+.02*lay[(i*3+j) % na]; cy = .0505-.0035*j; vs.append(V((.040*r*sin(a), cy-.0425*r*cos(a), EYES_UP+u))); uvs.append((i*.0065/.055, u/.40))
    meshes.append(sheet('nape', vs, [q for j in range(h-1) for i in range(w-1) for a, b, c, d in [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i)] for q in ([a, c, b], [a, d, c])], uvs, 'Feather')); m = M()       # side whiskers, down to the corner of the jaw
    for sx in (-1, 1):
        for i in range(tufts):
            u = R.uniform(-.086, .004); a = R.uniform(1.26+.10*(u > -.03), 1.70); s = [float(z) for z in st_skin(sx*a, u-.004)[:3]]; _, _, nx, ny = (float(z) for z in st_ring(np.float64(sx*a), np.float64(s[2]))); ln = R.uniform(.011, .019); w = R.uniform(.0014, .0025); o = V((s[0], s[1], s[2])); n_ = V((nx, ny, 0)); d = V((0, R.uniform(-.55, .10), -1)).normalized()
            m.tube([st_out(*(o-n_*.002-d*.003)), st_out(*(o+n_*R.uniform(.0014, .0034)+d*ln*.4)), st_out(*(o+n_*R.uniform(.0004, .0022)+d*ln))], [w, w*.85, .0003], 3, 'Feather')
    for i in range(9): phi = R.uniform(-1.0, -.1); f = line(phi); r = scalp(phi, f-.004); a = V(((r+.004)*sin(phi), f, axis+(r+.004)*cos(phi))); m.tube([st_out(*a), st_out(*(a+V((R.uniform(-.004, .002), .0045, -.004)))), st_out(*(a+V((R.uniform(-.009, .002), .0050, -R.uniform(.010, .020)))))], [.0009, .0007, .0002], 3, 'Feather')      # strands that came loose
    return meshes, soft(m.mesh('whiskers'), 'Feather')
def st_ears(R, n=18):                           # the worms had half of each. They wear the skin from below his eyes: dark in the hollow, pale at the rim
    out_ = []
    for sx in (-1, 1):
        o = V((sx*.0640, -.0080, -.0190)); out = V((sx*.94, .34, 0)).normalized(); fw = V((-sx*.34, .94, 0)); gone = [1-.46*max(0, sin(2*pi*i/n+(.35 if sx < 0 else -.15)))**.8*R.uniform(.55, 1.15) for i in range(n)]; vs, uvs = [], []
        for k, h, m in ((.10, -.0010, -.0100), (.34, -.0016, -.0115), (.50, .0046, -.0215), (.66, .0050, -.0230), (.78, .0022, -.0160), (.92, .0070, -.0235), (1, .0060, -.0240), (.96, .0036, -.0190), (.55, -.0040, -.0120)):
            for i in range(n): a = 2*pi*i/n; r = k*(1-(1-gone[i])*k**2); vs.append(st_out(*(o+fw*(r*.0150*cos(a))+V((0, 0, r*(.0285 if sin(a) > 0 else .0255)*sin(a)))+out*(h+.004*(1-cos(a))*k)))); uvs.append(st_uv(sx*(.36+.22*abs(((i/n+.1) % 1)*2-1)), m))
        fs = [t for j in range(8) for i in range(n) for a, b, c, d in [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i)] for t in ([a, b, c], [a, c, d])]+[list(range(n))[::-1]]; me = sheet('ear', vs, fs, uvs, 'StrangerFace'); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); out_.append(soft(me, 'StrangerFace'))
    return out_

# ---------------------------------------------------------------- what they buried him in
def st_oval(w, d, cy, z, n, fold=None, e=.88, a0=0, a1=None, off=0):      # a ring of cloth, from angle a0 to a1; 0 is the front, and it goes round by his left
    A = [a0+((a1 if a1 is not None else 2*pi)-a0)*i/(n if a1 is None else n-1) for i in range(n)]; r = []
    for i, a in enumerate(A): s, c = sin(a), cos(a); k = 1+(fold(a, z) if fold else 0); r.append(((w*k+off)*(1 if s > 0 else -1)*abs(s)**e, cy-(d*k+off)*(1 if c > 0 else -1)*abs(c)**e, z))
    return r
def st_wrap(m, rows, mat, thick=.005, n=26, fold=None, e=.88):            # cloth that is open down the front. rows: (z, half width, half depth, middle y, how wide open)
    rs = []
    for z, w, d, cy, gap in rows: a = st_oval(w, d, cy, z, n, fold, e, gap, 2*pi-gap); b = st_oval(w, d, cy, z, n, fold, e, gap, 2*pi-gap, -thick); rs.append(a+b[::-1])
    m.rings(rs, mat)
def st_neck(dy=0, dz=0, n=24):                  # thin, all cords, in the skin of his forehead
    vs, uvs = [], []; rows = ((-.010, .030, .030, .052), (-.045, .040, .042, .050), (-.075, .040, .042, .047), (-.100, .039, .042, .043), (-.125, .040, .043, .041), (-.160, .043, .046, .040), (-.200, .054, .054, .040))
    for j, (u, w, d, cy) in enumerate(rows):
        for i in range(n): a = 2*pi*i/n; k = 1+.10*max(0, cos((abs(((a+pi) % (2*pi))-pi)-.75-.35*j/6)*3.2))**3*(j > 1)+.07*max(0, cos(a))**8*(j == 4); vs.append((w*k*sin(a), cy-d*k*cos(a)+dy, EYES_UP+u+dz)); uvs.append(st_uv(.80*(abs(((i/n+.25) % 1)*2-1)*2-1), .030+.026*j/6))
    fs = [t for j in range(6) for i in range(n) for a, b, c, d in [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i)] for t in ([a, c, b], [a, d, c])]; return soft(sheet('neck', vs, fs, uvs, 'StrangerFace'), 'StrangerFace')
def st_collar(m, dy=0, dz=0):                   # a collar that was once the right size, black cravat, a pin
    m.xf = Matrix.Translation((0, dy, dz)); C = 'Cloth'; z0, z1 = EYES_UP-.195, EYES_UP-.121; st_wrap(m, [(z0, .068, .068, .036, .10), ((z0+z1)/2, .065, .066, .036, .12), (z1-.004, .064, .066, .035, .17), (z1, .064, .065, .035, .20)], C, .0024, 26, None, 1)
    for sx in (-1, 1):                          # the wings
        a = V((sx*.0125, .035-.0650, z1)); b = V((sx*.0385, .035-.0530, z1-.001)); t = V((sx*.0290, .035-.0850, z1-.0290)); n = (b-a).cross(t-a).normalized()*.0010; m.add([a+n, b+n, t+n, a-n, b-n, t-n], [[0, 1, 2], [5, 4, 3], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]], C)
    P = lambda a, z: .055*sin(a*9+z*60)*max(0, cos(a)); K = 'Rubber'; m.rings([st_oval(w, d, cy, EYES_UP+u, 24, P, .9) for u, w, d, cy in ((-.137, .008, .006, -.030), (-.141, .0165, .011, -.033), (-.153, .0215, .014, -.036), (-.166, .0180, .012, -.036), (-.180, .0230, .013, -.038), (-.205, .0370, .019, -.043), (-.232, .0420, .020, -.046), (-.258, .0420, .016, -.040), (-.285, .038, .010, -.026))], K)
    st_wrap(m, [(EYES_UP-.190, .0705, .0705, .036, .20), (EYES_UP-.172, .0705, .0705, .036, .20)], K, .003, 22, None, 1); z = EYES_UP-.221; m.rings([[(r*cos(2*pi*i/10)+.001, y, z+r*sin(2*pi*i/10)) for i in range(10)] for y, r in ((-.058, .0052), (-.0655, .0052), (-.0672, .0036), (-.0690, .0030), (-.0712, .0010))], 'Gold'); m.xf = Matrix()

def st_chest(rows, x, z):                       # where the front of a coat is, at this place. rows as in st_wrap
    r = sorted(rows); w, d, cy = (float(np.interp(z, [k[0] for k in r], [k[i] for k in r])) for i in (1, 2, 3)); s = min(.999, abs(x)/w)**(1/.88); return cy-d*(1-s*s)**.44
def st_slab(m, pts, rows, mat, lift, thick):    # a flat piece of cloth laid on that front: lapels, flaps
    a = [(x, st_chest(rows, x, z)-lift, z) for x, z in pts]; n = len(a); m.add(a+[(x, y-thick, z) for x, y, z in a], [list(range(n)), [i+n for i in reversed(range(n))]]+[[i, (i+1) % n, (i+1) % n+n, i+n] for i in range(n)], mat)
def st_sleeve(m, path, rad, mat, n=12, seed=1): # an arm or a leg in cloth: creased, most of all where it bends
    P = [V(p) for p in path]; rs = []; u = None
    for j, p in enumerate(P):
        d = (P[min(j+1, len(P)-1)]-P[max(j-1, 0)]).normalized(); u = (u-d*u.dot(d)).normalized() if u else d.cross(V((.2, .1, .97)) if abs(d.z) < .9 else V((0, 1, 0))).normalized(); w = d.cross(u); rs.append([p+(u*cos(2*pi*i/n)+w*sin(2*pi*i/n))*rad[j]*(1+.055*sin(3*2*pi*i/n+seed+j*2.1)+.035*sin(5*2*pi*i/n+j*1.3*seed)) for i in range(n)])
    m.rings(rs, mat)
def st_way(pts, n):                             # points along a rounded path: (x, y, z, radius)
    P = np.array(pts); k = np.arange(len(P)); t = np.linspace(0, len(P)-1, n); q = [st_curve(t, k, P[:, i]) for i in range(4)]; return [V((float(q[0][i]), float(q[1][i]), float(q[2][i]))) for i in range(n)], [float(q[3][i]) for i in range(n)]
def st_hand(m, wrist, along, back, sx, curl, R, long=1.12):               # bony and long. along: where the fingers point, back: out of the back of the hand, sx: which side the thumb is on
    K = 'SkinDead'; d = V(along).normalized(); n = V(back); n = (n-d*n.dot(d)).normalized(); s = d.cross(n)*sx; o = V(wrist); at = lambda a, b, c: o+d*a*long+s*b+n*c
    m.rings([[at(a, w*cos(2*pi*i/10), h*sin(2*pi*i/10)+z) for i in range(10)] for a, w, h, z in ((-.030, .019, .015, 0), (.005, .020, .014, 0), (.030, .030, .0135, .001), (.062, .037, .0115, .002), (.088, .037, .0095, .001), (.096, .030, .005, -.001))], K)
    for i, (b, ln, sp) in enumerate(((-.0275, .084, -.10), (-.0095, .100, -.03), (.0090, .104, .03), (.0265, .092, .10))):
        P = [at(.086, b, .001)]; e = d*cos(sp)+s*sin(sp); q = 0
        for part, bend_ in ((.46, .45), (.30, .9), (.24, .7)): q += curl*bend_; P.append(P[-1]+(e*cos(q)-n*sin(q))*ln*part*long)
        m.tube([at(.035, b*.70, .0085), at(.060, b*.88, .0105), at(.086, b, .0085)], [.0022, .0032, .0030], 5, K); k = [P[0], P[0].lerp(P[1], .5), P[1], P[1].lerp(P[2], .5), P[2], P[3]]; m.tube(k, [.0092, .0070, .0084, .0062, .0072, .0046], 7, K)      # cords on the back of the hand, knuckles
        f = (P[3]-P[2]).normalized(); g = (n*cos(q)+e*sin(q)).normalized(); r = f.cross(g); c = P[3]-f*.006+g*.0042; m.add([c-r*.0040-f*.004, c+r*.0040-f*.004, c+r*.0040+f*.008, c+f*.0125, c-r*.0040+f*.008, c-g*.002-f*.004], [[0, 1, 2, 3, 4], [0, 5, 1], [1, 5, 2], [2, 5, 3], [3, 5, 4], [4, 5, 0]], 'Bone')
    P = [at(.018, .026, -.002), at(.045, .050, -.006), at(.072, .058, -.012-.010*curl), at(.092, .054, -.016-.016*curl)]; m.tube(P, [.0125, .0100, .0088, .0050], 7, K)
def st_hat(m, dent=0, n=30):                    # tall silk hat, brim curled at the sides, a mourning band. Pivot in the middle of the brim
    o = len(m.v); S_ = 'BurialSuit'; ring = lambda a, b, z, up=0: [(a*sin(2*pi*i/n), -b*cos(2*pi*i/n), z+up*sin(2*pi*i/n)**2) for i in range(n)]
    m.rings([ring(.080, .096, .012), ring(.082, .098, .002), ring(.112, .130, -.004, .010), ring(.133, .150, -.002, .024), ring(.139, .156, .003, .029), ring(.136, .153, .008, .031), ring(.112, .131, .003, .012), ring(.086, .102, .008), ring(.083, .099, .020), ring(.0815, .097, .080), ring(.0835, .099, .135), ring(.0875, .103, .160), ring(.0855, .101, .166), ring(.060, .074, .1655), ring(.012, .015, .1655)], S_)
    m.rings([ring(.0850, .1010, .010), ring(.0865, .1025, .013), ring(.0850, .1010, .046), ring(.0830, .0985, .047)], 'Rubber')
    if dent:                                    # it has been under the ground too
        for i in range(o, len(m.v)): p = m.v[i]; k = dent*exp(-((p.x-.075)/.05)**2-((p.y+.02)/.055)**2-((p.z-.115)/.040)**2); m.v[i] = V((p.x-k*.030, p.y, p.z-k*.006))
def st_soil(m, spots, R):                       # crumbs of earth, each lying on whatever is under it
    under = BVHTree.FromPolygons([tuple(v) for v in m.v], m.f)
    for (x, y, z), s, k in spots:
        for _ in range(k):
            c = V((x+R.gauss(0, s), y+R.gauss(0, s), z)); r = R.uniform(.0025, .0075); turn = Euler((R.uniform(0, 3), R.uniform(0, 3), R.uniform(0, 3))).to_matrix().to_4x4(); hit = under.ray_cast(c+V((0, 0, .06)), V((0, 0, -1)), .16)
            if hit[0] is None or abs(hit[1].z) < .35: continue      # nothing there, or too steep to hold it
            m.xf = Matrix.Translation(hit[0]+V((0, 0, r*.35)))@turn; m.rings([[(r*q*cos(2*pi*i/4+h), r*q*sin(2*pi*i/4+h), r*h) for i in range(4)] for h, q in ((-.6, 1), (.6, .7))], 'Dirt')
    m.xf = Matrix()
def st_flower(m, c, out, R):                    # what is left of the flower in his buttonhole
    c, out = V(c), V(out).normalized(); up = V((0, 0, 1)); s = up.cross(out).normalized(); m.tube([c+out*.004-up*.050, c+out*.007-up*.020, c+out*.010], [.0016, .0018, .0022], 5, 'StemDead')
    for i in range(11):
        a = 2*pi*i/11*2.02; inner = i > 6; e = s*cos(a)+up*sin(a); ln = .012 if inner else R.uniform(.018, .024); drop = -up*(.004 if inner else R.uniform(.006, .013)); w = e.cross(out)*ln*.42; b = c+out*.010; t = b+e*ln+out*(.013 if inner else R.uniform(-.002, .008))+drop; h = b+e*ln*.55+out*(.012 if inner else .009); m.add([b-w*.35, b+w*.35, h+w, t+w*.35, t-w*.35, h-w, h-out*.0022], [[0, 1, 2, 5], [5, 2, 3, 4], [1, 0, 6], [2, 1, 6], [3, 2, 6], [4, 3, 6], [5, 4, 6], [0, 5, 6]], 'PetalPale' if i % 4 else 'PetalDead')
    for sx in (-1, 1): b = c-up*.016+out*.006; t = b+s*sx*.019-up*.012+out*.004; w = up*.0048; m.add([b, (b+t)/2+w+out*.003, t, (b+t)/2-w+out*.001, (b+t)/2-out*.002], [[0, 3, 2, 1], [0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], 'Leaf')
def st_split(m, path, out, wide, R, n=9):       # a seam that has come apart: the pale lining shows, with threads across it
    P = [V(p) for p in path]; out = V(out).normalized(); L, U_, C = [], [], []; cloth = BVHTree.FromPolygons([tuple(v) for v in m.v], m.f)
    def lay(q): hit = cloth.ray_cast(q+out*.07, -out, .16)[0]; return q if hit is None else hit+out*.0016      # it follows the cloth
    for i in range(n): t = i/(n-1); k = t*(len(P)-1); j = min(len(P)-2, int(k)); c = P[j].lerp(P[j+1], k-j)+out*.0012*sin(pi*t); s = (P[j+1]-P[j]).normalized().cross(out).normalized(); w = wide*sin(pi*t)**.7*R.uniform(.55, 1.15); C.append((lay(c), s, w)); L.append(lay(c-s*w)); U_.append(lay(c+s*w*R.uniform(.5, 1.1)))
    p = L+U_[::-1]; k = len(p); m.add(p+[q-out*.006 for q in p], [[i, i+1, k-2-i, k-1-i] for i in range(n-1)]+[[k+k-1-i, k+k-2-i, k+i+1, k+i] for i in range(n-1)]+[[i, (i+1) % k, (i+1) % k+k, i+k] for i in range(k)], 'Paper')
    for i, (c, s, w) in enumerate(C[1:-1]): m.tube([c-s*(w+.003)+out*.001, c+out*R.uniform(.002, .004), c+s*(w+.003)*(1 if i % 3 else .3)+out*.001-V((0, 0, .008*(i % 3 == 0)))], [.0006]*3, 3, 'Feather')

COAT = [(.606, .082, .076, .040, .74), (.585, .108, .086, .040, .66), (.562, .160, .096, .040, .52), (.536, .198, .104, .040, .44), (.495, .207, .112, .038, .36), (.420, .196, .118, .034, .28), (.330, .180, .117, .030, .20), (.240, .172, .117, .028, .11), (.150, .186, .127, .026, .14), (.060, .200, .137, .024, .32), (.012, .205, .141, .022, .48)]      # sitting: height, half width, half depth, middle, how far open
def st_sitting(R):                              # bolt upright, his hat on his knees and both hands on his hat
    m = M(); B, W_ = 'BurialSuit', 'CoatWool'; folds = lambda a, z: .016*sin(a*5+z*21)+.012*sin(a*9-z*34); st_wrap(m, COAT, B, .007, 30, folds); m.rings([st_oval(w-.012, d-.010, cy, z, 24, None) for z, w, d, cy, _ in COAT[2:]][::-1], W_)
    m.rings([st_oval(w, d, cy, z, 20) for z, w, d, cy in ((.555, .098, .078, .034), (.590, .076, .070, .037), (.600, .060, .058, .038))], 'Cloth')                                          # shirt
    at = V((0, -.285, .278)); top = at.z+.176; HANDS = {1: (V((.074, -.264, top+.016)), V((-1, -.16, -.04)).normalized(), (-.04, .06, 1), .42), -1: (V((-.066, -.252, top+.037)), V((1, -.34, -.10)).normalized(), (.10, .04, 1), .30)}      # one hand over the other
    for sx in (-1, 1):
        st_slab(m, [(sx*x, z) for x, z in ((.052, .598), (.104, .566), (.128, .541), (.098, .528), (.134, .508), (.122, .455), (.082, .355), (.030, .262), (.024, .275), (.040, .38), (.056, .48), (.060, .56))], COAT, B, .006, .005); st_slab(m, [(sx*x, z) for x, z in ((.092, .170), (.160, .180), (.162, .146), (.094, .136))], COAT, B, .005, .005)      # lapel, pocket flap
        wrist, d, back, curl = HANDS[sx]; w0 = wrist-d*.045; st_hand(m, wrist, d, back, sx, curl, R); P, r = st_way([(sx*.150, .040, .512, .040), (sx*.188, .040, .488, .054), (sx*.232, .018, .400, .052), (sx*.272, -.020, .235, .047), (sx*.256, -.085, .236, .046), (*(w0-d*.085+V((sx*.030, .040, -.055))), .041), (*w0, .0365)], 15); st_sleeve(m, P, r, B, 12, 1.3+sx*.4); m.tube([w0-d*.010, w0+d*.022], [.0325, .0315], 12, 'Cloth'); m.tube([w0+d*.0215, w0+d*.004], [.028, .027], 10, 'Rubber')
        P, r = st_way([(sx*.085, .040, .088, .098), (sx*.098, -.120, .130, .086), (sx*.104, -.300, .190, .072), (sx*.106, -.418, .226, .066), (sx*.105, -.446, .190, .064), (sx*.102, -.410, .060, .058), (sx*.098, -.360, -.125, .055)], 15); st_sleeve(m, P, r, W_, 12, 2.1-sx*.3)
        m.rings([[(sx*.098+x*w, y, -.213+z) for x, z in ((-1, 0), (1, 0), (.95, .45*h), (.55, h), (-.55, h), (-.95, .45*h))] for y, w, h in ((-.300, .030, .075), (-.340, .036, .105), (-.400, .036, .080), (-.460, .043, .052), (-.510, .038, .040), (-.532, .020, .026))], 'Leather')      # shoes
        rs = []                                  # the skirts of the coat, fallen either side of him on the seat
        for j in range(9): t = j/8; y = .150-.480*t; w = 1+.05*sin(j*1.9); z = .150+.055*t; k = [(sx*(.120+.012*t), z+.010), (sx*(.176+.006*t)*w, z-.012), (sx*(.202)*w, z-.070), (sx*(.218+.014*sin(j*1.4)), .016+.030*t*t)]; rs.append([(x, y+.01*sin(j), q) for x, q in k]+[(x-sx*.006, y+.01*sin(j), q-.005) for x, q in k[::-1]])
        m.rings(rs, B); st_split(m, [(sx*.170, .020, .564), (sx*.186, -.026, .545), (sx*.193, -.056, .505)], (sx*.62, -.55, .55), .0060, R)
    for i in range(4): z = .205+i*.052; m.rings([[(.004+r*cos(2*pi*k/10), y_+st_chest(COAT, 0, z)+.004, z+r*sin(2*pi*k/10)) for k in range(10)] for y_, r in ((.002, .0085), (-.004, .0085), (-.006, .0050))], 'Iron')      # waistcoat buttons
    m.xf = Matrix.Translation(at)@Euler((radians(-7), radians(2), radians(12))).to_matrix().to_4x4(); st_hat(m, 1); m.xf = Matrix()
    st_flower(m, (.112, st_chest(COAT, .112, .500)-.010, .500), (.42, -1, .10), R); st_soil(m, [((.150, .035, .570), .022, 16), ((-.155, .045, .568), .024, 20), ((.060, .060, .606), .012, 6), ((-.050, .100, .600), .012, 6), ((.02, -.30, .452), .030, 5)], R); return m
FROCK = [(1.640, .080, .074, .038, .74), (1.618, .106, .084, .038, .66), (1.590, .158, .094, .036, .52), (1.562, .196, .102, .034, .44), (1.500, .200, .112, .030, .34), (1.400, .186, .116, .024, .26), (1.300, .164, .110, .018, .18), (1.200, .150, .104, .014, .08), (1.120, .160, .114, .012, .10), (1.020, .184, .136, .012, .20), (.900, .206, .156, .012, .28), (.760, .226, .176, .012, .34), (.620, .244, .194, .012, .38), (.500, .256, .206, .012, .40)]
SHOULDER = V((-.186, .028, 1.532)); ON_HEAD = V((0, .028, 1.8960)); GRIP = V((-.142, -.040, 1.902))      # standing: the right shoulder, the hat when it is on, and where he takes hold of its brim
def st_standing(R):                             # seen from behind and far away, so the outline is what counts: narrow, nipped in, the skirts of the coat flaring to the knees
    m = M(); B, W_ = 'BurialSuit', 'CoatWool'
    def folds(a, z): back = max(0, -cos(a)); low = max(0, (1.12-z)/.62); return .010*sin(a*5+z*17)+low*(.050*sin(a*11)*(.35+.65*back)+.030*sin(a*6+1))-low*.10*exp(-((a-pi)/.10)**2)
    st_wrap(m, FROCK, B, .008, 46, folds); m.rings([st_oval(w-.014, d-.012, cy, z, 18) for z, w, d, cy, _ in FROCK[2:10]][::-1], W_); m.rings([st_oval(w, d, cy, z, 16) for z, w, d, cy in ((1.585, .096, .076, .030), (1.620, .074, .068, .034), (1.632, .058, .056, .036))], 'Cloth')
    for sx in (-1, 1):
        st_slab(m, [(sx*x, z) for x, z in ((.052, 1.630), (.104, 1.596), (.128, 1.570), (.098, 1.556), (.134, 1.536), (.120, 1.46), (.080, 1.33), (.024, 1.20), (.020, 1.22), (.040, 1.38), (.056, 1.50), (.060, 1.59))], FROCK, B, .006, .005)
        P, r = st_way([(sx*.080, .010, 1.02, .082), (sx*.088, .000, .80, .072), (sx*.088, -.010, .52, .058), (sx*.092, .006, .28, .050), (sx*.094, .004, .075, .052)], 9); st_sleeve(m, P, r, W_, 10, 1.7+sx*.5)
        m.rings([[(sx*.098+x*w+sx*(-.05-y)*.12, y, z) for x, z in ((-1, 0), (1, 0), (.95, .45*h), (.55, h), (-.55, h), (-.95, .45*h))] for y, w, h in ((.070, .028, .070), (.030, .036, .100), (-.040, .036, .082), (-.110, .043, .052), (-.170, .038, .040), (-.196, .020, .026))], 'Leather')
        m.rings([[(sx*.036+.0085*cos(2*pi*k/8), .012+.104*.985+.006+q, 1.195+.0085*sin(2*pi*k/8)) for k in range(8)] for q in (-.004, .003)], 'Iron')      # the two buttons at the small of the back
    P, r = st_way([(.148, .028, 1.546, .040), (.184, .030, 1.518, .053), (.222, .040, 1.420, .050), (.238, .050, 1.240, .045), (.234, .020, 1.090, .041), (.224, -.020, .945, .0365)], 12); st_sleeve(m, P, r, B, 12, 1.9); w0 = V((.224, -.020, .945)); m.tube([w0+V((0, 0, .010)), w0+V((-.002, -.004, -.022))], [.0325, .0315], 12, 'Cloth'); st_hand(m, w0+V((0, -.004, -.030)), (-.03, -.06, -1), (1, .10, 0), -1, .30, R)
    back = lambda z: (lambda r: float(np.interp(z, [k[0] for k in r], [k[2]+k[3] for k in r])))(sorted(FROCK)); st_split(m, [(.003*sin(i*1.7), back(z)+.0015, z) for i, z in enumerate((1.604, 1.55, 1.49, 1.43, 1.37, 1.31, 1.25, 1.205))], (0, 1, 0), .0085, R, 22)      # cut open down the back, the way they dress the dead
    st_soil(m, [((.140, .050, 1.592), .024, 9), ((-.140, .055, 1.592), .024, 9), ((0, .108, 1.625), .020, 5)], R); return m
def st_arm(R):                                  # his right arm, bent for good, made as it is when the hat is on his head. Measured from the shoulder
    g = GRIP-SHOULDER; ua, fa = .335, .400; ax = g.normalized(); a = (ua*ua-fa*fa+g.length_squared)/(2*g.length); out = V((-1, .16, -.10)); out = (out-ax*out.dot(ax)).normalized(); E = ax*a+out*(ua*ua-a*a)**.5; d = (g-E).normalized(); wrist = E+d*(fa-.120); m = M()
    P, r = st_way([(.042, .000, .010, .040), (0, 0, -.002, .054), (*(E*.5+V((0, 0, .004))), .051), (*(E*.94), .046), (*(E+d*.045+out*.004), .045), (*(E+d*.150), .041), (*(wrist-d*.008), .0365)], 13); st_sleeve(m, P, r, 'BurialSuit', 12, 2.4); m.tube([wrist-d*.012, wrist+d*.020], [.0325, .0315], 12, 'Cloth')
    st_hand(m, wrist+d*.026, d, V((-1, -.15, .35)), -1, .34, R); return m, E
def st_raise(s):                                # how the arm turns about the shoulder. 0: hat held to his chest, elbow down; 1: hat on his head (the way it is modelled)
    k = (1-s)**1.5; up = Matrix.Rotation(radians(114*(1-s)), 4, 'X'); return Matrix.Rotation(radians(22*k), 4, 'Z')@Matrix.Rotation(radians(72*k), 4, (up@(GRIP-SHOULDER)).normalized())@up
NOD = Matrix.Translation((0, .045, .665))@Matrix.Rotation(radians(4.2), 4, 'Y')@Matrix.Rotation(radians(2.4), 4, 'X')@Matrix.Translation((0, -.045, -.665))       # he inclines his head a little
def st_head(R, cols, rows, fine):               # everything that moves with the head
    parts = [soft(st_face(cols, rows), 'StrangerFace')]+st_ears(R); hair, whiskers = st_hair(R) if fine else st_hair(R, 24, 7, 12, 26); parts += [soft(h, 'Feather') for h in hair]+[whiskers]; dots = []
    if fine: lids, balls, dots = st_eyes(NOD.inverted()@LOOK_AT); teeth, gums = st_teeth(R); parts += [soft(l, 'StrangerFace') for l in lids]+[soft(b, 'StrangerEye') for b in balls]+[gums, soft(teeth, 'StrangerEye'), st_threads(R)]
    return parts, dots
def stranger():
    R = random.Random(1874); st_paint(2048); parts, dots = st_head(R, (16, 11, 3, 6, 3, 3), ROWS, True)
    for me in parts+dots: me.transform(NOD); me.update()
    m = st_sitting(R); st_collar(m); cloth = soft(m.mesh('c', 0), 'Feather', 'SkinDead'); body = merge('Stranger', *parts, st_neck(), cloth); export('Stranger', [obj(body), obj(merge('Stranger_Glint', *dots))])
    up = 1.832-EYES_UP; parts, _ = st_head(R, (8, 5, 2, 3, 2, 3), ROWS[:14:2]+[LIP_LOW-1e-6, LIP_LOW+1e-6, -.0768, LIP_UP-1e-6, LIP_UP+1e-6]+ROWS[23::3]+[HIGH], False)
    for me in parts: me.transform(Matrix.Translation((0, 0, up))); me.update()
    m = st_standing(R); st_collar(m, 0, up); arm, E = st_arm(R); h = M(); st_hat(h, .8); hat = h.mesh('Stranger_Standing_Hat'); a = arm.mesh('Stranger_Standing_Arm_R')
    export('Stranger_Standing', [obj(merge('Stranger_Standing_Body', *parts, st_neck(0, up, 16), soft(m.mesh('b'), 'Feather', 'SkinDead'))), obj(soft(a, 'SkinDead'), loc=SHOULDER), obj(soft(hat, 'Feather'), loc=ON_HEAD, rot=(radians(5), 0, 0))])
    for s in (0, .25, .5, .75, 1): h = st_raise(s); q = h.to_quaternion(); print(f'ARM {s}: Blender degrees', [round(math.degrees(k), 1) for k in h.to_euler()], 'Unity quaternion x y z w', [round(k, 4)+0. for k in (q.x, -q.z, q.y, q.w)], 'hat at', [round(k, 3) for k in SHOULDER+h@(ON_HEAD-SHOULDER)], 'elbow at', [round(k, 3) for k in SHOULDER+h@E])
